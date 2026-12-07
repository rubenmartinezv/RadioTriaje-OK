# RadioTriaje-AI

> Sistema de priorización (triaje) de radiografías de tórax en Urgencias con Deep Learning explicable (DenseNet-121 + Grad-CAM).

RadioTriaje-AI analiza una radiografía de tórax (PNG, JPG o DICOM), estima la **probabilidad de neumonía**, le asigna un **semáforo de prioridad** (🔴 Crítico · 🟠 Urgente · 🟢 Normal), muestra un **mapa de calor Grad-CAM** con las zonas que más pesan en la decisión y ordena una **lista de trabajo** para que los casos más graves se revisen antes. Genera además un **preinforme en PDF**.

⚠️ Es una herramienta de **apoyo**: no diagnostica. La decisión final corresponde siempre al facultativo, que confirma o descarta cada hallazgo.

## Integrantes

| Integrante | Aportación |
|---|---|
| Miguel Carlos Martín González | NF1: propuesta, viabilidad y selección inicial de datos |
| Rubén Martínez Vizcaino | NF2–NF4: diseño técnico, implementación, automatización, documentación y presentación |

Docente: José Miguel Ruiz Guevara · Curso de Especialización en IA y Big Data · Grupo 8

> Este repositorio continúa el original del grupo ([tetecohete11/RadioTriaje-AI](https://github.com/tetecohete11/RadioTriaje-AI)), del que se ha importado la entrega de NF1.

## Arquitectura (resumen)

```
Navegador (HTML/CSS/JS) ──HTTP──► FastAPI (src/backend/main.py)
                                   ├─ preprocessing.py  carga y valida PNG/JPG/DICOM
                                   ├─ inference.py      DenseNet-121 + Grad-CAM (PyTorch)
                                   ├─ triage.py         semáforo por umbrales
                                   ├─ report.py         preinforme PDF
                                   └─ database.py ────► SQLite (storage/radiotriaje.db) + imágenes
Entrenamiento offline: src/training (Google Colab, GPU) ──► models/radiotriaje_densenet121.pt
```

Diagrama completo: [`docs/diagramas/arquitectura.png`](docs/diagramas/arquitectura.png)

## Cómo ejecutar

Requisitos: **Python 3.10+** y el modelo entrenado en `models/`.

```bash
git clone https://github.com/rubenmartinezv/RadioTriaje-OK.git
cd RadioTriaje-OK
python3 -m venv .venv
source .venv/bin/activate
pip install -r environment/requirements-dev.txt
python -m pytest                       # tests
uvicorn src.backend.main:app --port 8000
```

Abre **http://localhost:8000**. La API documentada está en **http://localhost:8000/docs**.

Variables de entorno: ver [`.env.example`](.env.example) (sin secretos).

### Obtener el modelo

El modelo se entrena en Google Colab con GPU (≈20 min): abre `src/training/RadioTriaje_Entrenamiento_Colab.ipynb` en Colab, elige GPU T4 y ejecuta todo. Descomprime el `radiotriaje_entrega.zip` resultante en la raíz del repositorio. Así se crean `models/`, `docs/resultados/` y `data/samples/` (radiografías de ejemplo para probar).

## Tecnologías

Python · FastAPI · PyTorch/torchvision (DenseNet-121, transfer learning) · Grad-CAM · pydicom · Pillow/NumPy · SQLite · ReportLab · HTML/CSS/JavaScript · pytest.

## Estructura del repositorio

```text
RadioTriaje-OK/
├── src/
│   ├── backend/        API, preprocesado, inferencia, triaje, BD e informes
│   ├── frontend/       Interfaz web (index.html, app.js, styles.css)
│   └── training/       Entrenamiento (train.py y notebook de Colab)
├── tests/              Tests automáticos (pytest)
├── models/             Modelo entrenado (.pt)
├── data/samples/       Radiografías de ejemplo para la demo
├── docs/               Entregables NF1–NF4, guías, diagramas y resultados
├── environment/        requirements*.txt
└── .env.example
```

## Documentación

- Entregables por fase en `docs/`

## Datos y licencias

Dataset: *Chest X-Ray Images (Pneumonia)*, Kermany et al. (2018), publicado en Kaggle bajo licencia **CC BY 4.0**. Son imágenes anonimizadas: el sistema no guarda datos personales, solo un seudónimo opcional.

## Versionado

- `main`: versión estable.
- Tag **`v0.9.0`**: producto funcional (NF3).
