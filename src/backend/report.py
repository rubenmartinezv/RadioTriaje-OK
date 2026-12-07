"""Generación del preinforme en PDF con ReportLab."""

import io
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

COLORES = {"CRITICO": colors.HexColor("#C62828"), "URGENTE": colors.HexColor("#EF8F00"), "NORMAL": colors.HexColor("#2E7D32")}
ETIQUETA = {"CRITICO": "CRÍTICO", "URGENTE": "URGENTE", "NORMAL": "NORMAL"}
AVISO = (
    "Preinforme generado automáticamente como apoyo al triaje. NO es un diagnóstico: "
    "la decisión clínica corresponde siempre al facultativo."
)


def generar_preinforme(estudio: dict, media_dir: Path) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    ancho, alto = A4
    x0, y = 2 * cm, alto - 2.2 * cm

    c.setTitle(f"Preinforme {estudio['id']}")
    c.setFont("Helvetica-Bold", 16)
    c.drawString(x0, y, "RadioTriaje-AI · Preinforme de triaje radiológico")
    y -= 0.9 * cm
    c.setFont("Helvetica", 10)
    datos = [
        ("Estudio", estudio["id"]),
        ("Referencia paciente (seudónimo)", estudio["paciente_ref"]),
        ("Fecha de análisis (UTC)", estudio["fecha_subida"]),
        ("Fichero", f"{estudio['fichero_nombre']} ({estudio['formato']})"),
        ("Modelo", estudio["modelo_version"]),
    ]
    for etiqueta, valor in datos:
        c.drawString(x0, y, f"{etiqueta}: {valor}")
        y -= 0.5 * cm

    # Semáforo
    y -= 0.4 * cm
    c.setFillColor(COLORES[estudio["prioridad"]])
    c.roundRect(x0, y - 0.3 * cm, 5 * cm, 1 * cm, 6, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(x0 + 2.5 * cm, y, ETIQUETA[estudio["prioridad"]])
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 11)
    c.drawString(x0 + 5.6 * cm, y, f"Probabilidad de neumonía: {estudio['prob_neumonia'] * 100:.1f} %")
    y -= 1.2 * cm

    # Imágenes
    lado = 8 * cm
    for i, (clave, titulo) in enumerate((("imagen_path", "Radiografía"), ("heatmap_path", "Mapa Grad-CAM"))):
        ruta = media_dir / estudio[clave]
        xi = x0 + i * (lado + 1 * cm)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(xi, y, titulo)
        if ruta.exists():
            c.drawImage(str(ruta), xi, y - lado - 0.3 * cm, width=lado, height=lado, preserveAspectRatio=True, anchor="n")
    y -= lado + 1.2 * cm

    # Revisión médica
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x0, y, "Revisión del facultativo")
    y -= 0.6 * cm
    c.setFont("Helvetica", 10)
    if estudio["revisado"]:
        hallazgo = "Confirmado" if estudio["hallazgo_confirmado"] else "Descartado"
        c.drawString(x0, y, f"Hallazgo: {hallazgo}  ·  Fecha: {estudio['fecha_revision']}")
        y -= 0.5 * cm
        c.drawString(x0, y, f"Comentario: {(estudio.get('comentario') or '-')[:110]}")
    else:
        c.drawString(x0, y, "Pendiente de revisión.")

    # Aviso legal
    c.setFont("Helvetica-Oblique", 8)
    c.setFillColor(colors.HexColor("#555555"))
    c.drawString(x0, 1.5 * cm, AVISO[:120])
    c.drawString(x0, 1.1 * cm, AVISO[120:])
    c.showPage()
    c.save()
    return buffer.getvalue()
