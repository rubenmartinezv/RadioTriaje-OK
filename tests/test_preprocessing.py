import io

import numpy as np
import pytest
from PIL import Image

from src.backend.preprocessing import ImagenInvalida, cargar_imagen, preparar_para_modelo


def test_carga_png(radiografia_png):
    gris = cargar_imagen(radiografia_png, "rx.png")
    assert gris.shape == (256, 256) and gris.dtype == np.uint8


def test_carga_jpg_color_se_convierte_a_gris():
    buf = io.BytesIO()
    Image.new("RGB", (300, 200), (120, 30, 200)).save(buf, format="JPEG")
    assert cargar_imagen(buf.getvalue(), "rx.jpg").shape == (200, 300)


def test_entrada_modelo_normalizada(radiografia_png):
    x = preparar_para_modelo(cargar_imagen(radiografia_png, "rx.png"))
    assert x.shape == (3, 224, 224) and x.dtype == np.float32
    assert -3 < x.mean() < 3


@pytest.mark.parametrize("datos,nombre", [(b"", "rx.png"), (b"esto no es una imagen", "rx.png"),
                                          (b"123", "virus.exe")])
def test_ficheros_invalidos(datos, nombre):
    with pytest.raises(ImagenInvalida):
        cargar_imagen(datos, nombre)


def test_imagen_demasiado_pequena():
    buf = io.BytesIO()
    Image.new("L", (20, 20)).save(buf, format="PNG")
    with pytest.raises(ImagenInvalida):
        cargar_imagen(buf.getvalue(), "mini.png")


def test_formato_no_admitido():
    buf = io.BytesIO()
    Image.new("L", (100, 100)).save(buf, format="GIF")
    with pytest.raises(ImagenInvalida):
        cargar_imagen(buf.getvalue(), "")


def test_dicom():
    pydicom = pytest.importorskip("pydicom")
    from pydicom.dataset import FileDataset, FileMetaDataset
    from pydicom.uid import ExplicitVRLittleEndian, generate_uid

    meta = FileMetaDataset()
    meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.1.1"
    meta.MediaStorageSOPInstanceUID = generate_uid()
    meta.TransferSyntaxUID = ExplicitVRLittleEndian
    ds = FileDataset("rx.dcm", {}, file_meta=meta, preamble=b"\0" * 128)
    arr = (np.arange(128 * 128).reshape(128, 128) % 4096).astype(np.uint16)
    ds.Rows, ds.Columns = arr.shape
    ds.SamplesPerPixel, ds.PhotometricInterpretation = 1, "MONOCHROME2"
    ds.BitsAllocated, ds.BitsStored, ds.HighBit, ds.PixelRepresentation = 16, 12, 11, 0
    ds.PixelData = arr.tobytes()
    buf = io.BytesIO()
    try:  # pydicom 3.x
        ds.save_as(buf, enforce_file_format=True)
    except TypeError:  # pydicom 2.x
        ds.is_little_endian, ds.is_implicit_VR = True, False
        ds.save_as(buf, write_like_original=False)
    gris = cargar_imagen(buf.getvalue(), "rx.dcm")
    assert gris.shape == (128, 128) and gris.max() == 255
