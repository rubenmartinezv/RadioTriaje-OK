"""API REST de RadioTriaje-AI (FastAPI) y servidor de la interfaz web.

Arranque:  uvicorn src.backend.main:app --port 8000
"""

import logging
import re
import time
import uuid
from contextlib import asynccontextmanager
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import __version__
from .config import Settings
from .database import Database, ahora
from .imaging import guardar_original, guardar_superposicion
from .inference import cargar_predictor
from .preprocessing import ImagenInvalida, cargar_imagen, es_dicom
from .report import generar_preinforme
from .triage import DESCRIPCION, clasificar

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"
PACIENTE_REF_VALIDA = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
log = logging.getLogger("radiotriaje")


class Revision(BaseModel):
    hallazgo_confirmado: bool
    comentario: str = Field(default="", max_length=500)


def _configurar_logs(settings: Settings) -> None:
    raiz = logging.getLogger("radiotriaje")
    if raiz.handlers:
        return
    raiz.setLevel(logging.INFO)
    formato = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    consola = logging.StreamHandler()
    consola.setFormatter(formato)
    fichero = RotatingFileHandler(settings.log_dir / "app.log", maxBytes=1_000_000, backupCount=3)
    fichero.setFormatter(formato)
    raiz.addHandler(consola)
    raiz.addHandler(fichero)


def create_app(settings: Optional[Settings] = None, predictor=None) -> FastAPI:
    settings = settings or Settings()
    settings.preparar_directorios()
    _configurar_logs(settings)
    db = Database(settings.db_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if app.state.predictor is None:
            app.state.predictor = cargar_predictor(settings.model_path)
        yield

    app = FastAPI(
        title="RadioTriaje-AI",
        version=__version__,
        description="Triaje de radiografías de tórax con DenseNet-121 y Grad-CAM. Herramienta de apoyo, no diagnóstica.",
        lifespan=lifespan,
    )
    app.state.predictor = predictor

    def _estudio_o_404(estudio_id: str) -> dict:
        estudio = db.obtener_estudio(estudio_id)
        if estudio is None:
            raise HTTPException(status_code=404, detail="Estudio no encontrado")
        return estudio

    @app.get("/api/health")
    def health():
        p = app.state.predictor
        return {
            "estado": "ok",
            "version": __version__,
            "modelo_cargado": p is not None,
            "modelo_version": getattr(p, "version", None),
            "metricas_modelo": getattr(p, "metricas", None),
            "umbrales": {"critico": settings.umbral_critico, "urgente": settings.umbral_urgente},
        }

    @app.post("/api/estudios", status_code=201)
    async def crear_estudio(fichero: UploadFile = File(...), paciente_ref: str = Form("")):
        predictor = app.state.predictor
        if predictor is None:
            raise HTTPException(status_code=503, detail="Modelo no disponible. Copia el fichero .pt en models/")

        paciente_ref = paciente_ref.strip() or f"ANON-{uuid.uuid4().hex[:6].upper()}"
        if not PACIENTE_REF_VALIDA.match(paciente_ref):
            raise HTTPException(
                status_code=400,
                detail="La referencia del paciente solo admite letras, números, '-' y '_' (máx. 40). No uses nombres reales.",
            )

        limite = int(settings.max_upload_mb * 1024 * 1024)
        data = await fichero.read(limite + 1)
        if len(data) > limite:
            raise HTTPException(status_code=413, detail=f"El fichero supera {settings.max_upload_mb:g} MB")

        nombre = Path(fichero.filename or "imagen").name
        try:
            gris = cargar_imagen(data, nombre)
        except ImagenInvalida as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        inicio = time.perf_counter()
        try:
            pred = await run_in_threadpool(predictor.predecir, gris)
        except Exception as exc:
            log.exception("Error en la inferencia")
            raise HTTPException(status_code=500, detail="Error interno al analizar la imagen") from exc
        tiempo_ms = (time.perf_counter() - inicio) * 1000

        triaje = clasificar(pred.prob_neumonia, settings.umbral_critico, settings.umbral_urgente)
        estudio_id = uuid.uuid4().hex[:12]
        imagen_rel, heatmap_rel = f"{estudio_id}_original.png", f"{estudio_id}_gradcam.png"
        guardar_original(gris, settings.media_dir / imagen_rel)
        guardar_superposicion(gris, pred.heatmap, settings.media_dir / heatmap_rel)

        estudio = db.insertar_estudio(
            {
                "id": estudio_id,
                "paciente_ref": paciente_ref,
                "fichero_nombre": nombre[:120],
                "formato": "DICOM" if es_dicom(data, nombre) else Path(nombre).suffix.upper().lstrip(".") or "IMG",
                "fecha_subida": ahora(),
                "prob_neumonia": round(pred.prob_neumonia, 4),
                "prioridad": triaje.prioridad,
                "orden_prioridad": triaje.orden,
                "modelo_version": pred.modelo_version,
                "tiempo_ms": round(tiempo_ms, 1),
                "imagen_path": imagen_rel,
                "heatmap_path": heatmap_rel,
            }
        )
        log.info(
            "estudio=%s prioridad=%s prob=%.3f tiempo_ms=%.0f modelo=%s",
            estudio_id, triaje.prioridad, pred.prob_neumonia, tiempo_ms, pred.modelo_version,
        )
        return {**estudio, "descripcion": triaje.descripcion}

    @app.get("/api/estudios")
    def listar_estudios(solo_pendientes: bool = False):
        return db.listar_estudios(solo_pendientes=solo_pendientes)

    @app.get("/api/estudios/{estudio_id}")
    def obtener_estudio(estudio_id: str):
        estudio = _estudio_o_404(estudio_id)
        return {**estudio, "descripcion": DESCRIPCION[estudio["prioridad"]]}

    @app.put("/api/estudios/{estudio_id}/revision")
    def revisar_estudio(estudio_id: str, revision: Revision):
        _estudio_o_404(estudio_id)
        estudio = db.registrar_revision(estudio_id, revision.hallazgo_confirmado, revision.comentario.strip())
        log.info("revision estudio=%s confirmado=%s", estudio_id, revision.hallazgo_confirmado)
        return estudio

    @app.delete("/api/estudios/{estudio_id}")
    def borrar_estudio(estudio_id: str):
        """Derecho de supresión (RGPD): borra el estudio y sus imágenes."""
        estudio = db.borrar_estudio(estudio_id)
        if estudio is None:
            raise HTTPException(status_code=404, detail="Estudio no encontrado")
        for ruta in (estudio["imagen_path"], estudio["heatmap_path"]):
            fichero = (settings.media_dir / ruta).resolve()
            if fichero.is_relative_to(settings.media_dir.resolve()):
                fichero.unlink(missing_ok=True)
        log.info("borrado estudio=%s", estudio_id)
        return {"borrado": estudio_id}

    @app.get("/api/estudios/{estudio_id}/informe")
    def informe(estudio_id: str):
        estudio = _estudio_o_404(estudio_id)
        pdf = generar_preinforme(estudio, settings.media_dir)
        return Response(
            content=pdf,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="preinforme_{estudio_id}.pdf"'},
        )

    @app.get("/api/estadisticas")
    def estadisticas():
        stats = db.estadisticas(umbral_positivo=settings.umbral_urgente)
        concordancia = stats["concordancia_medico_modelo"]
        # Alerta tipo SLO: solo con revisiones suficientes para que el porcentaje signifique algo
        stats["concordancia_minima"] = settings.concordancia_minima
        stats["alerta_concordancia"] = (
            concordancia is not None
            and stats["revisados"] >= settings.revisiones_minimas
            and concordancia < settings.concordancia_minima
        )
        if stats["alerta_concordancia"]:
            log.warning("concordancia %.3f por debajo del mínimo %.2f", concordancia, settings.concordancia_minima)
        return stats

    app.mount("/media", StaticFiles(directory=settings.media_dir), name="media")
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(FRONTEND_DIR / "index.html")

    return app


app = create_app()
