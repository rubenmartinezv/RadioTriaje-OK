import io

import numpy as np
import pytest
from PIL import Image


@pytest.fixture
def radiografia_png() -> bytes:
    """Imagen sintética en escala de grises (simula una radiografía)."""
    rng = np.random.default_rng(0)
    arr = (rng.random((256, 256)) * 255).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return buf.getvalue()


class PredictorFalso:
    """Sustituye al modelo real en los tests de la API (no necesita PyTorch)."""

    version = "modelo-falso-test"
    metricas = {}

    def __init__(self, prob: float = 0.9):
        self.prob = prob

    def predecir(self, gris):
        from src.backend.inference import Prediccion

        return Prediccion(prob_neumonia=self.prob, heatmap=np.linspace(0, 1, 224 * 224).reshape(224, 224),
                          modelo_version=self.version)


@pytest.fixture
def predictor_falso():
    return PredictorFalso
