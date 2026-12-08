"""Configuración leída de variables de entorno (ver .env.example)."""

import os
from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]


def _env_float(nombre: str, defecto: float) -> float:
    try:
        return float(os.getenv(nombre, defecto))
    except ValueError:
        return defecto


@dataclass
class Settings:
    model_path: Path = field(
        default_factory=lambda: Path(
            os.getenv("RT_MODEL_PATH", BASE_DIR / "models" / "radiotriaje_densenet121.pt")
        )
    )
    storage_dir: Path = field(
        default_factory=lambda: Path(os.getenv("RT_STORAGE_DIR", BASE_DIR / "storage"))
    )
    max_upload_mb: float = field(default_factory=lambda: _env_float("RT_MAX_UPLOAD_MB", 20))
    umbral_critico: float = field(default_factory=lambda: _env_float("RT_UMBRAL_CRITICO", 0.80))
    umbral_urgente: float = field(default_factory=lambda: _env_float("RT_UMBRAL_URGENTE", 0.50))
    # SLO de la concordancia médico-modelo: por debajo de este valor el panel avisa
    concordancia_minima: float = field(default_factory=lambda: _env_float("RT_CONCORDANCIA_MINIMA", 0.80))
    # Con menos revisiones el porcentaje no es fiable y no se avisa
    revisiones_minimas: float = field(default_factory=lambda: _env_float("RT_REVISIONES_MINIMAS", 5))

    @property
    def db_path(self) -> Path:
        return self.storage_dir / "radiotriaje.db"

    @property
    def media_dir(self) -> Path:
        return self.storage_dir / "media"

    @property
    def log_dir(self) -> Path:
        return self.storage_dir / "logs"

    def preparar_directorios(self) -> None:
        for d in (self.storage_dir, self.media_dir, self.log_dir):
            d.mkdir(parents=True, exist_ok=True)
