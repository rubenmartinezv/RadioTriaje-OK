"""Persistencia en SQLite (sin servidor): estudios analizados y su revisión médica."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

ESQUEMA = """
CREATE TABLE IF NOT EXISTS estudios (
    id                 TEXT PRIMARY KEY,
    paciente_ref       TEXT NOT NULL,
    fichero_nombre     TEXT NOT NULL,
    formato            TEXT NOT NULL,
    fecha_subida       TEXT NOT NULL,
    prob_neumonia      REAL NOT NULL,
    prioridad          TEXT NOT NULL CHECK (prioridad IN ('CRITICO','URGENTE','NORMAL')),
    orden_prioridad    INTEGER NOT NULL,
    modelo_version     TEXT NOT NULL,
    tiempo_ms          REAL NOT NULL,
    imagen_path        TEXT NOT NULL,
    heatmap_path       TEXT NOT NULL,
    revisado           INTEGER NOT NULL DEFAULT 0,
    hallazgo_confirmado INTEGER,
    comentario         TEXT,
    fecha_revision     TEXT
);
CREATE INDEX IF NOT EXISTS idx_estudios_cola ON estudios (revisado, orden_prioridad, fecha_subida);
"""


def ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Database:
    def __init__(self, ruta: Path):
        self.ruta = Path(ruta)
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self._conexion() as con:
            con.executescript(ESQUEMA)

    @contextmanager
    def _conexion(self):
        con = sqlite3.connect(self.ruta)
        con.row_factory = sqlite3.Row
        try:
            yield con
            con.commit()
        finally:
            con.close()

    def insertar_estudio(self, estudio: dict) -> dict:
        columnas = ", ".join(estudio)
        marcas = ", ".join("?" for _ in estudio)
        with self._conexion() as con:
            con.execute(f"INSERT INTO estudios ({columnas}) VALUES ({marcas})", tuple(estudio.values()))
        return self.obtener_estudio(estudio["id"])

    def obtener_estudio(self, estudio_id: str) -> Optional[dict]:
        with self._conexion() as con:
            fila = con.execute("SELECT * FROM estudios WHERE id = ?", (estudio_id,)).fetchone()
        return _a_dict(fila) if fila else None

    def listar_estudios(self, solo_pendientes: bool = False, limite: int = 200) -> list[dict]:
        """Lista de trabajo: pendientes primero, después por prioridad y antigüedad."""
        sql = "SELECT * FROM estudios"
        if solo_pendientes:
            sql += " WHERE revisado = 0"
        sql += " ORDER BY revisado ASC, orden_prioridad ASC, fecha_subida ASC LIMIT ?"
        with self._conexion() as con:
            return [_a_dict(f) for f in con.execute(sql, (limite,)).fetchall()]

    def registrar_revision(self, estudio_id: str, hallazgo_confirmado: bool, comentario: str) -> Optional[dict]:
        with self._conexion() as con:
            cur = con.execute(
                "UPDATE estudios SET revisado = 1, hallazgo_confirmado = ?, comentario = ?, fecha_revision = ? "
                "WHERE id = ?",
                (int(hallazgo_confirmado), comentario, ahora(), estudio_id),
            )
            if cur.rowcount == 0:
                return None
        return self.obtener_estudio(estudio_id)


def _a_dict(fila: sqlite3.Row) -> dict:
    d = dict(fila)
    d["revisado"] = bool(d["revisado"])
    if d["hallazgo_confirmado"] is not None:
        d["hallazgo_confirmado"] = bool(d["hallazgo_confirmado"])
    return d
