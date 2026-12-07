"""Inferencia con DenseNet-121 y explicabilidad con Grad-CAM."""

import logging
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np

from .preprocessing import IMG_SIZE, preparar_para_modelo

log = logging.getLogger("radiotriaje.inference")


@dataclass
class Prediccion:
    prob_neumonia: float
    heatmap: np.ndarray  # (224, 224) con valores entre 0 y 1
    modelo_version: str


class Predictor(Protocol):
    version: str

    def predecir(self, gris: np.ndarray) -> Prediccion: ...


class ModeloNoDisponible(RuntimeError):
    """No se encuentra el fichero del modelo entrenado."""


class TorchPredictor:
    """Carga el checkpoint generado por src/training/train.py."""

    def __init__(self, ruta_modelo: Path):
        ruta_modelo = Path(ruta_modelo)
        if not ruta_modelo.exists():
            raise ModeloNoDisponible(
                f"No existe {ruta_modelo}. Entrena el modelo (src/training) y copia el .pt en models/"
            )
        import torch
        import torchvision

        self._torch = torch
        try:
            ckpt = torch.load(ruta_modelo, map_location="cpu", weights_only=True)
        except TypeError:  # versiones antiguas de torch sin weights_only
            ckpt = torch.load(ruta_modelo, map_location="cpu")

        clases = list(ckpt["classes"])
        modelo = torchvision.models.densenet121(weights=None)
        modelo.classifier = torch.nn.Linear(modelo.classifier.in_features, len(clases))
        modelo.load_state_dict(ckpt["state_dict"])
        modelo.eval()
        for p in modelo.parameters():  # no entrenamos: congelamos pesos
            p.requires_grad_(False)

        self.modelo = modelo
        self.idx_positivo = clases.index("PNEUMONIA")
        self.version = str(ckpt.get("version", "densenet121"))
        self.metricas = ckpt.get("metrics", {})
        self._lock = threading.Lock()
        log.info("Modelo cargado: %s (clases=%s)", self.version, clases)

    def predecir(self, gris: np.ndarray) -> Prediccion:
        torch = self._torch
        F = torch.nn.functional
        # Se evita torch.from_numpy: algunas combinaciones de PyTorch y NumPy (p. ej. Mac Intel) no son compatibles
        entrada = preparar_para_modelo(gris)
        x = torch.frombuffer(bytearray(entrada.tobytes()), dtype=torch.float32).reshape(1, *entrada.shape)
        x.requires_grad_(True)  # para poder calcular gradientes hasta las activaciones

        with self._lock, torch.enable_grad():
            # Mismo cálculo que DenseNet.forward, pero guardando el mapa de activaciones.
            activaciones = F.relu(self.modelo.features(x))
            activaciones.retain_grad()
            pooled = F.adaptive_avg_pool2d(activaciones, 1).flatten(1)
            logits = self.modelo.classifier(pooled)
            prob = torch.softmax(logits, dim=1)[0, self.idx_positivo].item()
            logits[0, self.idx_positivo].backward()

            # Grad-CAM: peso de cada canal = media de su gradiente.
            pesos = activaciones.grad.mean(dim=(2, 3), keepdim=True)
            cam = F.relu((pesos * activaciones).sum(dim=1, keepdim=True))
            cam = F.interpolate(cam, size=(IMG_SIZE, IMG_SIZE), mode="bilinear", align_corners=False)
            cam = cam[0, 0].detach()
            cam = cam / (cam.max() + 1e-8)

        heatmap = np.asarray(cam.tolist(), dtype=np.float32)
        return Prediccion(prob_neumonia=float(prob), heatmap=heatmap, modelo_version=self.version)


def cargar_predictor(ruta_modelo: Path):
    """Intenta cargar el modelo. Si no existe, devuelve None y la API avisa con un 503."""
    try:
        return TorchPredictor(ruta_modelo)
    except ModeloNoDisponible as exc:
        log.warning("%s", exc)
        return None
