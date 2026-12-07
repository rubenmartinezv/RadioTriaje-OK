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

Entiendo que lo ideal es hacer el proyecto en grupo, porque así aprendemos unos de otros. De hecho, para mí ese era el aliciente, a pesar de lo que me cuesta compaginar el tiempo. Pero en nuestro caso ha sido imposible: no nos conocíamos, no hemos tenido seguimiento ni conversaciones para ver cómo iba cada uno, y eso ha sido cosa de todos. Muchos elegimos un curso online precisamente porque no podemos comprometernos con horarios fijos, y un proyecto en grupo choca un poco con eso. Quizá ayudaría tener algún punto de seguimiento con el grupo a lo largo del curso, o hitos y responsabilidades individuales más marcados.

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

Diagrama completo: [`docs/diagramas/arquitectura_final.png`](docs/diagramas/arquitectura_final.png)

## Cómo ejecutar

Requisitos: **Python 3.10 a 3.13** (PyTorch aún no funciona con 3.14), en macOS, Linux o Windows con WSL, y el modelo entrenado en `models/` (ver *Obtener el modelo*).

```bash
git clone https://github.com/rubenmartinezv/RadioTriaje-OK.git
cd RadioTriaje-OK
./run.sh            # un solo comando: crea el entorno, instala dependencias y arranca
```

Abre **http://localhost:8000**. La documentación interactiva de la API está en **http://localhost:8000/docs**.

Otras opciones:

| Comando | Qué hace |
|---|---|
| `./run.sh test` | Ejecuta los tests automáticos |
| `make run` / `make test` | Igual que lo anterior con Make |
| `docker compose up --build` | Arranca en un contenedor (requiere Docker) |

Variables de entorno (ver [`.env.example`](.env.example), sin secretos): ruta del modelo, carpeta de datos, tamaño máximo de subida y umbrales del semáforo.

### Obtener el modelo

El modelo entrenado (`radiotriaje_densenet121.pt`, ≈28 MB) está adjunto en **[Releases](https://github.com/rubenmartinezv/RadioTriaje-OK/releases)**: descárgalo y cópialo en la carpeta `models/`.

Para volver a entrenarlo: abre `src/training/RadioTriaje_Entrenamiento_Colab.ipynb` en Google Colab con GPU T4 y elige "Ejecutar todas" (≈15 min). Al terminar, descomprime `radiotriaje_entrega.zip` en la raíz del repositorio (crea `models/`, `docs/resultados/` y `data/samples/`).

## Tecnologías

Python · FastAPI · PyTorch/torchvision (DenseNet-121, transfer learning) · Grad-CAM · pydicom · Pillow/NumPy · SQLite · ReportLab · HTML/CSS/JavaScript · pytest · GitHub Actions · Docker.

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
├── run.sh · Makefile · Dockerfile · docker-compose.yml · .env.example
└── .github/workflows/  Integración continua (tests en cada push)
```

## Documentación

- [Guía de usuario](docs/GUIA_USUARIO.md)
- [Guía técnica](docs/GUIA_TECNICA.md)
- [Guía de despliegue](docs/GUIA_DESPLIEGUE.md)
- Entregables por fase en `docs/` (NF1 a NF4)

## Datos y licencias

Dataset: *Chest X-Ray Images (Pneumonia)*, Kermany et al. (2018), publicado en Kaggle bajo licencia **CC BY 4.0**. Son imágenes anonimizadas: el sistema no guarda datos personales, solo un seudónimo opcional.

## Versionado

- `main`: versión estable.
- Tag **`v1.0.0`**: entrega final (NF4).
