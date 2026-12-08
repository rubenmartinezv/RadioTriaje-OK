# Guía técnica · RadioTriaje-AI v1.0.0

## Componentes

| Módulo | Responsabilidad |
|---|---|
| `src/backend/main.py` | App FastAPI (`create_app`), rutas REST, validación de subidas, logs y servidor de la web |
| `src/backend/config.py` | Configuración por variables de entorno (`Settings`) |
| `src/backend/preprocessing.py` | Lectura de PNG/JPG/DICOM, validaciones y normalización a 3×224×224 |
| `src/backend/inference.py` | Carga del checkpoint, predicción y Grad-CAM |
| `src/backend/triage.py` | Semáforo por umbrales configurables |
| `src/backend/imaging.py` | Guardado de la imagen y de la superposición Grad-CAM |
| `src/backend/database.py` | SQLite: alta de estudios, lista de trabajo, revisión médica y estadísticas |
| `src/backend/report.py` | Preinforme PDF (ReportLab) |
| `src/frontend/` | Interfaz web en HTML, CSS y JavaScript sin frameworks |
| `src/training/train.py` | Entrenamiento y evaluación (DenseNet-121, transfer learning) |
| `tests/` | Tests unitarios y de API (pytest) |

## API REST

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/health` | Estado, versión del modelo, métricas y umbrales |
| POST | `/api/estudios` | Multipart: `fichero` y `paciente_ref` (opcional). Analiza y guarda (201) |
| GET | `/api/estudios?solo_pendientes=true` | Lista de trabajo ordenada por prioridad |
| GET | `/api/estudios/{id}` | Detalle de un estudio |
| PUT | `/api/estudios/{id}/revision` | JSON `{hallazgo_confirmado, comentario}` |
| DELETE | `/api/estudios/{id}` | Borra el estudio y sus imágenes (derecho de supresión, RGPD) |
| GET | `/api/estudios/{id}/informe` | Preinforme PDF |
| GET | `/api/estadisticas` | KPIs: totales, prioridades, tiempo medio y p95, concordancia y alerta de concordancia |

Documentación interactiva (Swagger): `/docs`.

Códigos de error: `400` (imagen o seudónimo no válidos), `404` (no existe), `413` (fichero demasiado grande), `503` (modelo no cargado), `500` (fallo de inferencia, registrado en el log).

## Modelo

- **Arquitectura**: DenseNet-121 preentrenada en ImageNet. Se sustituye el clasificador por una capa lineal de 2 salidas (NORMAL, PNEUMONIA) y se hace fine-tuning de toda la red.
- **Entrenamiento**: Adam (lr 1e-4), 5 épocas, batch 32, entropía cruzada **ponderada** por el desbalance de clases y aumentado de datos leve (rotación, traslación, brillo y contraste). Se reserva un 10 % estratificado de train como validación y se guarda el mejor modelo según el AUC de validación.
- **Evaluación**: conjunto de test oficial (624 imágenes). Las métricas están en `docs/resultados/metrics.json`.
- **Grad-CAM**: activaciones de la última capa convolucional (`features` + ReLU, 7×7×1024). El peso de cada canal es la media del gradiente de la clase PNEUMONIA. El mapa se reescala a 224×224 y se normaliza entre 0 y 1.
- **Versionado**: el checkpoint incluye `version` (`densenet121-neumonia-AAAA-MM-DD`), las clases y las métricas. Cada estudio guarda la versión del modelo que lo analizó.

## Monitorización

- **Logs**: `storage/logs/app.log` (rotativo, 1 MB × 3). Una línea por análisis con el id, la prioridad, la probabilidad, el tiempo en ms y la versión del modelo, y una por cada revisión.
- **Métricas en producción** (`/api/estadisticas`): volumen, reparto por prioridad, latencia media y **p95** (la media esconde los análisis lentos) y **concordancia médico-modelo**, que sirve como señal de *drift*: si baja del mínimo (`RT_CONCORDANCIA_MINIMA`, 80 % por defecto, con al menos `RT_REVISIONES_MINIMAS` revisiones) el panel muestra un aviso y queda en el log.
- **Reentrenamiento**: manual. Se vuelve a ejecutar `train.py` y se sustituye el `.pt` (la nueva versión queda reflejada en cada estudio).

## Tests

`./run.sh test` ejecuta 29 tests: semáforo, carga y validación de imágenes (también DICOM), base de datos, PDF, la API completa con un modelo simulado y la inferencia y Grad-CAM reales con una DenseNet de pesos aleatorios. GitHub Actions los ejecuta en cada *push* (`.github/workflows/tests.yml`).

## Seguridad básica

- Validación del tipo real del fichero (no solo de la extensión), de su tamaño máximo y de sus dimensiones mínimas.
- El seudónimo se valida con una lista blanca de caracteres, lo que impide meter nombres o código.
- Los ficheros se guardan con un identificador aleatorio, nunca con el nombre que envía el usuario.
- Consultas SQL parametrizadas y escape de HTML en la interfaz.
- El contenedor Docker se ejecuta con un usuario sin privilegios.
- No hay secretos en el repositorio (`.env` ignorado; `.env.example` sin datos sensibles).
