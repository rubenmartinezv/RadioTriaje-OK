import numpy as np

from src.backend.imaging import guardar_original, guardar_superposicion
from src.backend.report import generar_preinforme


def test_preinforme_pdf(tmp_path):
    gris = (np.random.default_rng(1).random((300, 300)) * 255).astype(np.uint8)
    guardar_original(gris, tmp_path / "o.png")
    guardar_superposicion(gris, np.random.default_rng(2).random((224, 224)), tmp_path / "h.png")
    estudio = {"id": "abc", "paciente_ref": "URG-1", "fecha_subida": "2026-12-07T10:00:00+00:00",
               "fichero_nombre": "rx.png", "formato": "PNG", "modelo_version": "test", "prioridad": "CRITICO",
               "prob_neumonia": 0.91, "imagen_path": "o.png", "heatmap_path": "h.png", "revisado": True,
               "hallazgo_confirmado": True, "comentario": "ok", "fecha_revision": "2026-12-07T10:05:00+00:00"}
    pdf = generar_preinforme(estudio, tmp_path)
    assert pdf.startswith(b"%PDF") and len(pdf) > 5000
