from src.backend.database import Database, ahora


def _estudio(i, prob, prioridad, orden):
    return {"id": f"e{i}", "paciente_ref": f"P{i}", "fichero_nombre": "rx.png", "formato": "PNG",
            "fecha_subida": ahora(), "prob_neumonia": prob, "prioridad": prioridad, "orden_prioridad": orden,
            "modelo_version": "test", "tiempo_ms": 100.0, "imagen_path": "a.png", "heatmap_path": "b.png"}


def test_lista_de_trabajo_ordenada_y_revision(tmp_path):
    db = Database(tmp_path / "t.db")
    db.insertar_estudio(_estudio(1, 0.2, "NORMAL", 3))
    db.insertar_estudio(_estudio(2, 0.9, "CRITICO", 1))
    db.insertar_estudio(_estudio(3, 0.6, "URGENTE", 2))
    assert [e["prioridad"] for e in db.listar_estudios()] == ["CRITICO", "URGENTE", "NORMAL"]

    revisado = db.registrar_revision("e2", True, "Condensación en LID")
    assert revisado["revisado"] and revisado["hallazgo_confirmado"]
    assert [e["id"] for e in db.listar_estudios(solo_pendientes=True)] == ["e3", "e1"]
    assert db.registrar_revision("no-existe", True, "") is None

    stats = db.estadisticas()
    assert stats["total_estudios"] == 3 and stats["pendientes"] == 2
    assert stats["por_prioridad"] == {"CRITICO": 1, "URGENTE": 1, "NORMAL": 1}
    assert stats["concordancia_medico_modelo"] == 1.0
