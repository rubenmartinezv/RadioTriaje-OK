"""Tests de la API completa con un modelo falso (requiere fastapi y httpx)."""

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from src.backend.config import Settings  # noqa: E402
from src.backend.main import create_app  # noqa: E402


@pytest.fixture
def cliente(tmp_path, predictor_falso):
    settings = Settings(model_path=tmp_path / "no.pt", storage_dir=tmp_path / "storage", max_upload_mb=1)
    with TestClient(create_app(settings, predictor=predictor_falso(0.92))) as c:
        yield c


def test_health(cliente):
    r = cliente.get("/api/health")
    assert r.status_code == 200 and r.json()["modelo_cargado"] is True


def test_flujo_completo(cliente, radiografia_png):
    r = cliente.post("/api/estudios", files={"fichero": ("rx.png", radiografia_png, "image/png")},
                     data={"paciente_ref": "URG-0001"})
    assert r.status_code == 201, r.text
    estudio = r.json()
    assert estudio["prioridad"] == "CRITICO"
    assert cliente.get(f"/media/{estudio['heatmap_path']}").status_code == 200

    assert cliente.get("/api/estudios").json()[0]["id"] == estudio["id"]
    r = cliente.put(f"/api/estudios/{estudio['id']}/revision", json={"hallazgo_confirmado": True, "comentario": "ok"})
    assert r.json()["revisado"] is True

    pdf = cliente.get(f"/api/estudios/{estudio['id']}/informe")
    assert pdf.headers["content-type"] == "application/pdf"
    assert cliente.get("/api/estadisticas").json()["total_estudios"] == 1
    assert cliente.get("/").status_code == 200


def test_validaciones(cliente, radiografia_png):
    assert cliente.post("/api/estudios", files={"fichero": ("x.png", b"basura", "image/png")}).status_code == 400
    r = cliente.post("/api/estudios", files={"fichero": ("rx.png", radiografia_png, "image/png")},
                     data={"paciente_ref": "Juan Pérez"})
    assert r.status_code == 400
    grande = b"0" * (1024 * 1024 + 10)
    assert cliente.post("/api/estudios", files={"fichero": ("g.png", grande, "image/png")}).status_code == 413
    assert cliente.get("/api/estudios/noexiste").status_code == 404


def test_sin_modelo_devuelve_503(tmp_path, radiografia_png):
    settings = Settings(model_path=tmp_path / "no.pt", storage_dir=tmp_path / "s")
    with TestClient(create_app(settings)) as c:
        assert c.get("/api/health").json()["modelo_cargado"] is False
        r = c.post("/api/estudios", files={"fichero": ("rx.png", radiografia_png, "image/png")})
        assert r.status_code == 503


def test_borrar_estudio(cliente, radiografia_png):
    estudio = cliente.post("/api/estudios", files={"fichero": ("rx.png", radiografia_png, "image/png")},
                           data={"paciente_ref": "URG-0002"}).json()
    assert cliente.get(f"/media/{estudio['imagen_path']}").status_code == 200

    r = cliente.delete(f"/api/estudios/{estudio['id']}")
    assert r.status_code == 200 and r.json()["borrado"] == estudio["id"]
    assert cliente.get(f"/api/estudios/{estudio['id']}").status_code == 404
    assert cliente.get(f"/media/{estudio['imagen_path']}").status_code == 404
    assert cliente.delete(f"/api/estudios/{estudio['id']}").status_code == 404
    assert cliente.get("/api/estadisticas").json()["total_estudios"] == 0


def test_alerta_de_concordancia(tmp_path, predictor_falso, radiografia_png):
    settings = Settings(model_path=tmp_path / "no.pt", storage_dir=tmp_path / "storage",
                        concordancia_minima=0.8, revisiones_minimas=2)
    with TestClient(create_app(settings, predictor=predictor_falso(0.92))) as c:
        ids = [c.post("/api/estudios", files={"fichero": ("rx.png", radiografia_png, "image/png")}).json()["id"]
               for _ in range(2)]
        c.put(f"/api/estudios/{ids[0]}/revision", json={"hallazgo_confirmado": True, "comentario": ""})
        assert c.get("/api/estadisticas").json()["alerta_concordancia"] is False  # 1 revisión: aún no avisa
        c.put(f"/api/estudios/{ids[1]}/revision", json={"hallazgo_confirmado": False, "comentario": ""})
        stats = c.get("/api/estadisticas").json()
        assert stats["concordancia_medico_modelo"] == 0.5 and stats["alerta_concordancia"] is True
