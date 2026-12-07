"""Carga y validación de radiografías (PNG, JPG o DICOM) y preparación para el modelo."""

import io
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

IMG_SIZE = 224
# Normalización de ImageNet (la misma que en el entrenamiento).
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)

EXTENSIONES = {".png", ".jpg", ".jpeg", ".dcm", ".dicom"}
TAMANO_MINIMO = 64


class ImagenInvalida(ValueError):
    """La imagen subida no se puede usar."""


def es_dicom(data: bytes, filename: str = "") -> bool:
    return data[128:132] == b"DICM" or Path(filename).suffix.lower() in {".dcm", ".dicom"}


def cargar_imagen(data: bytes, filename: str = "") -> np.ndarray:
    """Devuelve la imagen en escala de grises como uint8 (alto x ancho)."""
    if not data:
        raise ImagenInvalida("El fichero está vacío")
    ext = Path(filename).suffix.lower()
    if ext and ext not in EXTENSIONES:
        raise ImagenInvalida(f"Formato no admitido: {ext}. Usa PNG, JPG o DICOM")

    gris = _cargar_dicom(data) if es_dicom(data, filename) else _cargar_estandar(data)

    alto, ancho = gris.shape
    if alto < TAMANO_MINIMO or ancho < TAMANO_MINIMO:
        raise ImagenInvalida(f"Imagen demasiado pequeña ({ancho}x{alto})")
    return gris


def _cargar_estandar(data: bytes) -> np.ndarray:
    try:
        img = Image.open(io.BytesIO(data))
        formato = img.format
        img.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise ImagenInvalida("No es una imagen válida") from exc
    if formato not in {"PNG", "JPEG"}:
        raise ImagenInvalida(f"Formato no admitido: {formato}. Usa PNG, JPG o DICOM")
    return np.asarray(img.convert("L"), dtype=np.uint8)


def _cargar_dicom(data: bytes) -> np.ndarray:
    try:
        import pydicom
    except ImportError as exc:  # pragma: no cover
        raise ImagenInvalida("Falta la librería pydicom para leer DICOM") from exc
    try:
        ds = pydicom.dcmread(io.BytesIO(data), force=True)
        arr = ds.pixel_array.astype(np.float32)
    except Exception as exc:
        raise ImagenInvalida("DICOM no válido o con compresión no soportada") from exc

    if arr.ndim == 3:  # varios fotogramas o color: nos quedamos con el primero / gris
        arr = arr[0] if arr.shape[-1] not in (3, 4) else arr[..., :3].mean(axis=-1)
    if arr.ndim != 2:
        raise ImagenInvalida("DICOM con dimensiones no soportadas")

    minimo, maximo = float(arr.min()), float(arr.max())
    if maximo <= minimo:
        raise ImagenInvalida("DICOM sin contraste (imagen plana)")
    arr = (arr - minimo) / (maximo - minimo)
    if str(getattr(ds, "PhotometricInterpretation", "")).upper() == "MONOCHROME1":
        arr = 1.0 - arr  # en MONOCHROME1 el blanco y el negro van invertidos
    return (arr * 255).astype(np.uint8)


def preparar_para_modelo(gris: np.ndarray) -> np.ndarray:
    """Redimensiona a 224x224, replica a 3 canales y normaliza. Devuelve (3, 224, 224)."""
    img = Image.fromarray(gris.astype(np.uint8)).resize((IMG_SIZE, IMG_SIZE), Image.BILINEAR)
    x = np.asarray(img, dtype=np.float32) / 255.0
    x = np.repeat(x[None, :, :], 3, axis=0)
    return ((x - MEAN) / STD).astype(np.float32)
