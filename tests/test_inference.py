"""Comprueba la inferencia y Grad-CAM con un DenseNet-121 de pesos aleatorios (requiere torch)."""

import numpy as np
import pytest

torch = pytest.importorskip("torch")
torchvision = pytest.importorskip("torchvision")

from src.backend.inference import TorchPredictor, cargar_predictor  # noqa: E402


def test_prediccion_y_gradcam(tmp_path):
    modelo = torchvision.models.densenet121(weights=None)
    modelo.classifier = torch.nn.Linear(modelo.classifier.in_features, 2)
    ruta = tmp_path / "m.pt"
    torch.save({"state_dict": modelo.state_dict(), "classes": ["NORMAL", "PNEUMONIA"], "version": "test"}, ruta)

    predictor = TorchPredictor(ruta)
    gris = (np.random.default_rng(0).random((300, 280)) * 255).astype(np.uint8)
    pred = predictor.predecir(gris)
    assert 0.0 <= pred.prob_neumonia <= 1.0
    assert pred.heatmap.shape == (224, 224)
    assert pred.heatmap.min() >= 0 and pred.heatmap.max() <= 1.0 + 1e-6


def test_modelo_inexistente(tmp_path):
    assert cargar_predictor(tmp_path / "no.pt") is None
