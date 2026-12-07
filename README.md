# RadioTriaje-AI

> Sistema de priorización (triaje) de radiografías de tórax en Urgencias con Deep Learning explicable (DenseNet-121 + Grad-CAM).

RadioTriaje-AI analiza una radiografía de tórax (PNG, JPG o DICOM), estima la **probabilidad de neumonía**, le asigna un **semáforo de prioridad** (🔴 Crítico · 🟠 Urgente · 🟢 Normal), muestra un **mapa de calor Grad-CAM** con las zonas que más pesan en la decisión y ordena una **lista de trabajo** para que los casos más graves se revisen antes. Genera además un **preinforme en PDF**.

⚠️ Es una herramienta de **apoyo**: no diagnostica. La decisión final corresponde siempre al facultativo, que confirma o descarta cada hallazgo.

## Integrantes

Grupo 8: Jaime Blanco Carrasco, Miguel Carlos Martín González, Rubén Martínez Vizcaino y Alejandro Quesada Martínez.

| Integrante | Aportación |
|---|---|
| Miguel Carlos Martín González | NF1: idea, viabilidad y repositorio inicial |
| Jaime Blanco Carrasco | Se encargó inicialmente de la NF2; no hay trabajo suyo en el repositorio |
| Alejandro Quesada Martínez | Sin aportación |
| Rubén Martínez Vizcaino | NF2, NF3 y NF4: diseño técnico, datos, modelo, aplicación, automatización, documentación y presentación |

Docente: José Miguel Ruiz Guevara · Curso de Especialización en IA y Big Data

### Cómo ha ido el trabajo en equipo

Partimos de la base que preparó Miguel Carlos en la NF1 ([tetecohete11/RadioTriaje-AI](https://github.com/tetecohete11/RadioTriaje-AI)), que he importado a este repositorio. Después, Miguel Carlos y Alejandro dejaron de responder, aunque intenté contactar con ellos, incluso por teléfono.

Jaime al principio no dio señales, pero luego apareció, hablamos y se encargó de la siguiente fase. Parecía que todo iba bien, hasta que también dejó de contestarme. Al acercarse la fecha de entrega fui a revisar el repositorio en el que supuestamente había continuado y vi que no estaba el trabajo. A falta de pocos días no había nada hecho, así que tuve que continuar el proyecto yo solo desde la NF2.

Por eso el alcance se recortó a una sola patología (neumonía), para poder terminar un producto completo y que funcione. Espero que se tenga en cuenta esta situación en la evaluación.

### Ayudas utilizadas

Me he apoyado en la teoría de Sistemas de Big Data y Big Data Aplicado, y en las asignaturas de la primera evaluación: Modelos de Inteligencia Artificial, Programación de Inteligencia Artificial y Sistemas de Aprendizaje Automático. También he contado con el apoyo de asistentes de IA durante el desarrollo y la documentación.

### Una reflexión sobre el trabajo en grupo

Muchos elegimos un curso online porque no podemos comprometernos con horarios fijos y necesitamos organizar nuestro tiempo por nuestra cuenta. Un proyecto en grupo choca un poco con eso: cada uno avanza a un ritmo distinto y es difícil mantener la continuidad. Lo comento como sugerencia: quizá en este formato funcionaría mejor un proyecto individual, o grupos con hitos y responsabilidades individuales más marcados.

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

Requisitos: **Python 3.10+** y el modelo entrenado en `models/` (ver *Obtener el modelo*).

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

El modelo entrenado (`radiotriaje_densenet121.pt`, ≈28 MB) está adjunto en **[Releases](https://github.com/rubenmartinezv/RadioTriaje-OK/releases)**: descárgalo y cópialo en la carpeta `models/`.

Para volver a entrenarlo: abre `src/training/RadioTriaje_Entrenamiento_Colab.ipynb` en Google Colab con GPU T4 y elige "Ejecutar todas" (≈15 min). Al terminar, descomprime `radiotriaje_entrega.zip` en la raíz del repositorio (crea `models/`, `docs/resultados/` y `data/samples/`).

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
