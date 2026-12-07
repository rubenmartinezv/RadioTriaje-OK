"""Genera los PDF de NF2, NF3 y NF4 a partir de docs/fuentes/*.md.

Uso:  python scripts/generar_documentos.py [--repo URL]
Necesita: jinja2, markdown y Google Chrome/Chromium (para imprimir a PDF).
Rellena automáticamente las métricas (docs/resultados/metrics.json) y las capturas (docs/capturas/*.png).
"""

import argparse
import json
import os
import shutil
import subprocess
from datetime import date
from pathlib import Path

import jinja2
import markdown

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / "docs"
FUENTES = DOCS / "fuentes"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
         "octubre", "noviembre", "diciembre"]
EXCLUIR = {".git", ".venv", "storage", "__pycache__", ".pytest_cache", "fuentes", "capturas", ".github"}

DOCUMENTOS = {
    "NF1": ["NF1_Presentacion_alineacion_viabilidad.pdf"],
    "NF2": ["NF2_Documentacion_y_Diseno_Tecnico.pdf"],
    "NF3": ["NF3_Producto_Funcional_Local_y_Repositorio.pdf"],
    "NF4": ["NF4_Pulido_Despliegue_y_Presentacion.pdf"],
}

CSS = """
@page { size: A4; margin: 2cm 2cm 2.2cm 2cm; }
body { font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1E2B28; }
h1 { color: #0B4F43; font-size: 17pt; border-bottom: 2px solid #13866F; padding-bottom: 4px; margin-top: 22px; break-after: avoid; }
h2 { color: #13866F; font-size: 13pt; break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 14px; font-size: 9.5pt; break-inside: auto; }
tr { break-inside: avoid; }
th { background: #0B4F43; color: white; text-align: left; padding: 5px 7px; }
td { border-bottom: 1px solid #CFE3DB; padding: 4px 7px; vertical-align: top; }
tr:nth-child(even) td { background: #EEF7F3; }
code { font-family: Menlo, Consolas, monospace; font-size: 9pt; background: #E4F2EC; padding: 1px 3px; border-radius: 3px; }
pre { background: #0E2A24; color: #e6edf5; padding: 10px 12px; border-radius: 6px; font-size: 8.5pt; line-height: 1.35; break-inside: avoid; white-space: pre-wrap; }
pre code { background: none; color: inherit; padding: 0; }
img { max-width: 100%; }
p > img { display: block; margin: 8px auto; max-height: 13cm; }
blockquote { border-left: 4px solid #ef8f00; background: #fff7ea; margin: 10px 0; padding: 6px 12px; }
figure { margin: 10px 0; text-align: center; break-inside: avoid; }
figure img { max-height: 11cm; border: 1px solid #CFE3DB; border-radius: 4px; }
figcaption { font-size: 9pt; color: #55665F; margin-top: 3px; }
.dos { display: flex; gap: 12px; } .dos figure { flex: 1; }
.pendiente { border: 2px dashed #ef8f00; background: #fff7ea; padding: 26px; text-align: center; color: #8a5a00; border-radius: 6px; margin: 10px 0; }
.portada { height: 24cm; display: flex; flex-direction: column; justify-content: center; text-align: center; break-after: page; }
.portada h1 { font-size: 34pt; border: none; margin: 10px 0; }
.portada .modulo { color: #55665F; font-size: 11pt; }
.portada .lema { font-size: 18pt; color: #13866F; margin: 0 0 14px; }
.datos-portada { width: 75%; margin: 30px auto 0; font-size: 11pt; }
.datos-portada td:first-child { font-weight: bold; width: 35%; }
"""


def arbol(directorio: Path, prefijo: str = "") -> list[str]:
    entradas = sorted(
        [p for p in directorio.iterdir() if p.name not in EXCLUIR and not p.name.startswith("._")
         and not (p.name.startswith(".") and p.name not in {".gitignore", ".env.example", ".dockerignore"})],
        key=lambda p: (p.is_file(), p.name.lower()),
    )
    lineas = []
    for i, p in enumerate(entradas):
        ultimo = i == len(entradas) - 1
        conector = "└── " if ultimo else "├── "
        if p.is_dir() and p.name == "samples":
            lineas.append(f"{prefijo}{conector}samples/  ({len(list(p.glob('*')))} radiografías de ejemplo)")
            continue
        lineas.append(f"{prefijo}{conector}{p.name}{'/' if p.is_dir() else ''}")
        if p.is_dir():
            lineas += arbol(p, prefijo + ("    " if ultimo else "│   "))
    return lineas


def buscar_chrome() -> str:
    for nombre in ("google-chrome", "chromium", "chromium-browser",
                   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if shutil.which(nombre) or Path(nombre).exists():
            return shutil.which(nombre) or nombre
    raise SystemExit("No encuentro Google Chrome/Chromium para generar los PDF")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=os.getenv("RT_REPO_URL", "https://github.com/rubenmartinezv/RadioTriaje-OK"))
    args = parser.parse_args()

    metricas_path = DOCS / "resultados" / "metrics.json"
    m = json.loads(metricas_path.read_text()) if metricas_path.exists() else None
    hoy = date.today()
    capturas = {p.name: p.resolve().as_uri() for p in (DOCS / "capturas").glob("*.png")}

    def captura(nombre: str, pie: str) -> str:
        if nombre in capturas:
            return f'<figure><img src="{capturas[nombre]}"><figcaption>{pie}</figcaption></figure>'
        return f'<div class="pendiente">Captura pendiente: <b>{pie}</b><br><small>docs/capturas/{nombre}</small></div>'

    resultados = {}
    for clave, fichero in (("matriz", "matriz_confusion.png"), ("curvas", "curvas_entrenamiento.png")):
        ruta = DOCS / "resultados" / fichero
        resultados[clave] = ruta.resolve().as_uri() if ruta.exists() else None

    contexto = {
        "fecha": f"{hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}",
        "repo_url": args.repo.rstrip("/"),
        "repo_name": args.repo.rstrip("/").split("/")[-1],
        "m": m,
        "pct": lambda v: f"{v * 100:.1f} %".replace(".", ","),
        "captura": captura,
        "capturas": {k: True for k in capturas} | {"tests.png": "tests.png" in capturas},
        "resultados": resultados,
        "arbol": f"{args.repo.rstrip('/').split('/')[-1]}/\n" + "\n".join(arbol(RAIZ)),
    }
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(FUENTES), undefined=jinja2.ChainableUndefined)
    chrome = buscar_chrome()

    for nombre, salidas in DOCUMENTOS.items():
        if not (FUENTES / f"{nombre}.md").exists():
            continue
        texto = env.get_template(f"{nombre}.md").render(**contexto)
        texto = texto.replace("- [x] ", "- ☑ ")
        cuerpo = markdown.markdown(texto, extensions=["tables", "fenced_code", "md_in_html"])
        html = f"<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{cuerpo}</body></html>"
        tmp = FUENTES / f"_{nombre}.html"
        tmp.write_text(html, encoding="utf-8")
        pdf = DOCS / salidas[0]
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", tmp.resolve().as_uri()], check=True, capture_output=True)
        tmp.unlink()
        print(f"✔ {pdf.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
