"""Guardado de la imagen original y de la superposición del mapa de calor."""

from pathlib import Path

import numpy as np
from PIL import Image

LADO_MAXIMO = 1024


def _colormap_jet(valores: np.ndarray) -> np.ndarray:
    """Mapa de color tipo 'jet' (azul → rojo) sin depender de matplotlib."""
    v = np.clip(valores, 0, 1)
    r = np.clip(1.5 - np.abs(4 * v - 3), 0, 1)
    g = np.clip(1.5 - np.abs(4 * v - 2), 0, 1)
    b = np.clip(1.5 - np.abs(4 * v - 1), 0, 1)
    return (np.stack([r, g, b], axis=-1) * 255).astype(np.uint8)


def guardar_original(gris: np.ndarray, destino: Path) -> Path:
    img = Image.fromarray(gris.astype(np.uint8))
    img.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, format="PNG")
    return destino


def guardar_superposicion(gris: np.ndarray, heatmap: np.ndarray, destino: Path, alfa: float = 0.4) -> Path:
    """Superpone el mapa Grad-CAM (224x224) sobre la radiografía."""
    base = Image.fromarray(gris.astype(np.uint8)).convert("RGB")
    base.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
    calor = Image.fromarray(_colormap_jet(heatmap)).resize(base.size, Image.BILINEAR)
    mezcla = Image.blend(base, calor, alfa)
    destino.parent.mkdir(parents=True, exist_ok=True)
    mezcla.save(destino, format="PNG")
    return destino
