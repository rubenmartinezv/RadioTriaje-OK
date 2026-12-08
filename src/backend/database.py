"""Persistencia en SQLite (sin servidor): estudios analizados y su revisión médica."""

import math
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


def percentil(valores_ordenados: list, p: float) -> float:
    """Percentil por el método del rango más cercano (valores ya ordenados de menor a mayor)."""
    rango = max(1, math.ceil(p / 100 * len(valores_ordenados)))
    return float(valores_ordenados[rango - 1])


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

    def borrar_estudio(self, estudio_id: str) -> Optional[dict]:
        """Borra un estudio (derecho de supresión). Devuelve lo borrado para poder quitar sus imágenes."""
        estudio = self.obtener_estudio(estudio_id)
        if estudio is None:
            return None
        with self._conexion() as con:
            con.execute("DELETE FROM estudios WHERE id = ?", (estudio_id,))
        return estudio

    def estadisticas(self, umbral_positivo: float = 0.5) -> dict:
        with self._conexion() as con:
            total = con.execute("SELECT COUNT(*) FROM estudios").fetchone()[0]
            por_prioridad = {
                f["prioridad"]: f["n"]
                for f in con.execute("SELECT prioridad, COUNT(*) AS n FROM estudios GROUP BY prioridad")
            }
            fila = con.execute(
                "SELECT AVG(tiempo_ms), AVG(prob_neumonia), SUM(revisado) FROM estudios"
            ).fetchone()
            concordancia = con.execute(
                "SELECT COUNT(*), SUM(CASE WHEN (prob_neumonia >= ?) = hallazgo_confirmado THEN 1 ELSE 0 END) "
                "FROM estudios WHERE revisado = 1",
                (umbral_positivo,),
            ).fetchone()
            tiempos = [f[0] for f in con.execute("SELECT tiempo_ms FROM estudios ORDER BY tiempo_ms")]

        revisados = concordancia[0] or 0
        return {
            "total_estudios": total,
            "por_prioridad": {p: por_prioridad.get(p, 0) for p in ("CRITICO", "URGENTE", "NORMAL")},
            "pendientes": total - (fila[2] or 0),
            "revisados": revisados,
            "tiempo_medio_ms": round(fila[0], 1) if fila[0] is not None else None,
            # p95: el 5 % de los análisis más lentos tarda esto o más (la media esconde los casos lentos)
            "tiempo_p95_ms": round(percentil(tiempos, 95), 1) if tiempos else None,
            "prob_media": round(fila[1], 3) if fila[1] is not None else None,
            # % de casos revisados en los que el médico coincide con el modelo
            "concordancia_medico_modelo": round(concordancia[1] / revisados, 3) if revisados else None,
        }


def _a_dict(fila: sqlite3.Row) -> dict:
    d = dict(fila)
    d["revisado"] = bool(d["revisado"])
    if d["hallazgo_confirmado"] is not None:
        d["hallazgo_confirmado"] = bool(d["hallazgo_confirmado"])
    return d
