<div class="portada">
<p class="modulo">C088 · Proyecto de Inteligencia Artificial y Big Data · NF2</p>
<h1>RadioTriaje-AI</h1>
<p class="lema">Documentación y diseño técnico</p>
<p>Sistema para priorizar radiografías de tórax en Urgencias<br>con una red neuronal y mapas de calor (Grad-CAM)</p>
<table class="datos-portada">
<tr><td>Grupo</td><td>8</td></tr>
<tr><td>Integrantes</td><td>Rubén Martínez Vizcaino · Jaime Blanco Carrasco<br>Miguel Carlos Martín González · Alejandro Quesada Martínez</td></tr>
<tr><td>Docente</td><td>José Miguel Ruiz Guevara</td></tr>
<tr><td>Repositorio</td><td>{{ repo_url }}</td></tr>
<tr><td>Fecha</td><td>{{ fecha }}</td></tr>
</table>
</div>

# 1. Proyecto e integrantes

**Nombre del proyecto:** RadioTriaje-AI, un sistema de triaje de radiografías de tórax para Urgencias.

| Integrante | Rol principal | Qué hace |
|---|---|---|
| Rubén Martínez Vizcaino | Data, ML, backend y frontend | Diseño técnico, datos, entrenamiento, API, web, automatización y documentación |
| Jaime Blanco Carrasco | Fase 2 (asignado al principio) | Dejó de responder y su trabajo no llegó al repositorio |
| Miguel Carlos Martín González | Idea y viabilidad | Propuesta inicial y viabilidad (NF1) y búsqueda de datasets |
| Alejandro Quesada Martínez | — | Sin aportación |

> Partimos de la base de Miguel Carlos (NF1). Después, él y Alejandro dejaron de responder. Jaime se encargó de esta fase, pero también dejó de contestar y a pocos días de la entrega no había nada en el repositorio, así que la he hecho yo. Por eso he planteado el diseño de forma que una sola persona lo pueda sacar adelante: menos alcance, pero terminado y funcionando.

# 2. Resumen ejecutivo

En Urgencias las radiografías de tórax se van leyendo más o menos por orden de llegada, y una neumonía puede quedarse esperando detrás de casos que no tienen nada. Lo que propongo es una aplicación web que, nada más subir la radiografía, calcula la probabilidad de neumonía con una red neuronal (DenseNet-121) y le pone un **semáforo**: crítico, urgente o normal. Con eso ordena la lista de trabajo para que lo más grave se vea antes. Además enseña un **mapa de calor (Grad-CAM)** con la zona en la que se ha fijado la red, para que el médico pueda comprobar si tiene sentido, y saca un **preinforme en PDF**. La decisión final siempre la toma el médico, que confirma o descarta el resultado. Lo que aporta es que los casos graves se miran antes, con una herramienta ligera que no necesita GPU para funcionar y que se arranca con un comando.

# 3. Descripción funcional

**Qué hace la aplicación, paso a paso:**

1. El usuario sube una radiografía de tórax (PNG, JPG o DICOM).
2. La aplicación comprueba que el archivo es correcto (que de verdad es una imagen, que no pesa demasiado y que no es diminuta).
3. La imagen se prepara para el modelo: escala de grises, 224×224 y normalizada.
4. El modelo da la probabilidad de neumonía y el mapa de calor.
5. Se le asigna la prioridad: **Crítico** si pasa del 80 %, **Urgente** entre el 50 y el 80 % y **Normal** por debajo del 50 %. Estos valores se pueden cambiar.
6. El estudio se guarda y aparece en la lista de trabajo, en su sitio según la prioridad.
7. El médico lo revisa, confirma o descarta el hallazgo y puede descargar el PDF.
8. Arriba de la web se ven unos indicadores: cuántos estudios hay, cuántos de cada color, cuántos están pendientes, etc.

**Flujo general:**

`Subir → Comprobar → Preparar imagen → Modelo + mapa de calor → Semáforo → Guardar → Lista de trabajo → Revisión del médico → PDF`

**Casos de uso principales**

| Caso | Quién | Qué hace |
|---|---|---|
| CU1 · Analizar radiografía | Médico de Urgencias | Sube la imagen con un seudónimo y ve la prioridad, el porcentaje y el mapa de calor |
| CU2 · Ver la lista de trabajo | Radiólogo | Ve los pendientes ordenados, primero los críticos |
| CU3 · Revisar un estudio | Radiólogo o médico | Confirma o descarta y deja un comentario |
| CU4 · Descargar el preinforme | Médico | Descarga un PDF con todo |
| CU5 · Ver indicadores | Jefe de servicio | Ve cuántos estudios hay, los tiempos y cuánto coincide el médico con el modelo |

**Qué puede y qué no puede hacer**

- ✅ Ordenar radiografías de tórax frontales según la sospecha de neumonía y enseñar en qué se fija.
- ❌ No diagnostica ni sustituye al radiólogo, no detecta otras enfermedades, no se conecta al sistema del hospital (PACS/HIS) y no guarda historias clínicas.

# 4. Alcance definitivo (IN / OUT)

**Entra (mínimo obligatorio)**

- Subir PNG, JPG y DICOM sin comprimir, con sus comprobaciones.
- Clasificación **neumonía / normal** con DenseNet-121 (transfer learning).
- Mapa de calor Grad-CAM encima de la imagen.
- Semáforo con umbrales que se pueden cambiar.
- Lista de trabajo guardada en base de datos (SQLite) y revisión del médico.
- API documentada (Swagger) y una web sencilla.
- Preinforme en PDF.

**Entra si da tiempo (opcional)**

- Indicadores de uso (tiempo medio, concordancia médico-modelo).
- Docker y arranque con un solo comando.
- Tests automáticos en GitHub Actions.

**No entra**

- **Neumotórax y derrame pleural**, que estaban en NF1. Los quito porque necesitan datasets mucho más grandes (NIH, RSNA), de varios GB, y más tiempo de entrenamiento del que tengo.
- El dataset PadChest (casi 1 TB).
- Conectarlo con el PACS/HIS del hospital.
- Usuarios y contraseñas (lo dejo apuntado para una versión real).
- Ponerlo en un hospital de verdad y validarlo con médicos.

# 5. Arquitectura del sistema

![Arquitectura](../diagramas/arquitectura.png)

He separado el sistema en partes que no dependen unas de otras:

| Parte | Qué es |
|---|---|
| **Frontend** | Una página web con HTML, CSS y JavaScript, sin frameworks. La sirve el mismo backend y solo habla con él a través de la API. |
| **Backend** | Hecho con FastAPI. Cada cosa va en su archivo: las rutas (`main.py`), preparar la imagen, el modelo, el semáforo, el PDF y la base de datos. Así es fácil de probar y de cambiar. |
| **Base de datos** | SQLite, que es un archivo y no necesita servidor. Guarda los estudios y la revisión. Las imágenes se guardan en una carpeta (`storage/media`). |
| **Servicio ML** | `inference.py` carga el modelo al arrancar y para cada imagen devuelve la probabilidad y el mapa de calor. Va en CPU (menos de un segundo por imagen). |
| **Pipeline de datos** | El entrenamiento va aparte, en Google Colab: descargar los datos → separar entrenamiento, validación y test → entrenar → evaluar → guardar el modelo con sus métricas. Cuando la app está funcionando, cada imagen pasa por: comprobar → gris → 224×224 → normalizar. |
| **Dashboard** | Los indicadores salen en la propia web y los da la ruta `/api/estadisticas`. |
| **Otros** | Generar el PDF (ReportLab) y los logs. |

# 6. Tecnologías elegidas

| Tecnología | Para qué | Por qué | Lo que descarté |
|---|---|---|---|
| Python | Todo el proyecto | Es lo que más hemos usado en el curso y tiene todo para IA y web | — |
| PyTorch + torchvision | El modelo | Trae DenseNet-121 ya entrenada y me deja sacar el Grad-CAM fácil | TensorFlow: más lío para instalarlo en Mac |
| DenseNet-121 | La red | Es la que se usa en radiografías de tórax (CheXNet) y no es muy pesada | ResNet-50: más grande sin mejorar mucho |
| FastAPI | La API | Rápida, valida los datos sola y genera la documentación (Swagger) | Flask: hay que hacerlo todo a mano |
| pydicom | Leer DICOM | Es la librería estándar | SimpleITK: demasiado para lo que necesito |
| Pillow y NumPy | Imágenes | Ligeras y suficientes | OpenCV: muy grande para esto |
| SQLite | Base de datos | No hay que instalar nada | PostgreSQL: necesita un servidor aparte |
| ReportLab | PDF | Funciona sin instalar nada más | WeasyPrint: da problemas al instalarlo |
| HTML/CSS/JS | Web | No hace falta compilar nada | React: demasiado para una sola pantalla |
| pytest + GitHub Actions | Tests | Fácil y gratis | — |
| Google Colab | Entrenar | Da GPU gratis | Entrenar en mi portátil: tardaría horas |
| Docker | Llevarlo a otra máquina | Funciona igual en todas partes | — |

Respecto a NF1, quito **MONAI** y **DuckDB**, que estaban en el `requirements.txt` del principio. Para una sola patología y pocos datos no hacen falta y solo complican.

# 7. Modelo de datos

![Modelo de datos](../diagramas/modelo_datos.png)

Solo hace falta una tabla, **`estudios`**, con clave primaria `id`:

| Campo | Tipo | Qué guarda |
|---|---|---|
| `id` (PK) | TEXT | Un código aleatorio de 12 caracteres |
| `paciente_ref` | TEXT | Un seudónimo (letras, números, `-` y `_`). **Nunca** el nombre |
| `fichero_nombre`, `formato` | TEXT | Nombre del archivo y su tipo (PNG/JPG/DICOM) |
| `fecha_subida` | TEXT | Fecha y hora |
| `prob_neumonia` | REAL | Lo que da el modelo, de 0 a 1 |
| `prioridad`, `orden_prioridad` | TEXT, INTEGER | CRITICO/URGENTE/NORMAL y su número (1, 2, 3) para ordenar |
| `modelo_version` | TEXT | Qué versión del modelo lo analizó |
| `tiempo_ms` | REAL | Cuánto tardó |
| `imagen_path`, `heatmap_path` | TEXT | Dónde están las dos imágenes |
| `revisado`, `hallazgo_confirmado`, `comentario`, `fecha_revision` | — | La revisión del médico |

**Relaciones:** cada estudio apunta a la versión del modelo que lo analizó (un modelo, muchos estudios) y tiene dos imágenes, la original y la del mapa de calor. He puesto un índice en `(revisado, orden_prioridad, fecha_subida)` para que la lista de trabajo salga rápido.

**Diccionario del dataset:**

| Variable | Tipo | Valores |
|---|---|---|
| imagen | JPEG en gris, unos 1000-2000 px | Radiografía de tórax frontal de niños |
| clase (la carpeta) | categórica | `NORMAL` o `PNEUMONIA` |
| partición | categórica | `train`, `val`, `test` |

# 8. Datos

| | |
|---|---|
| Fuente | *Chest X-Ray Images (Pneumonia)*, Kermany et al. (2018), en Kaggle |
| Licencia | **CC BY 4.0**: se puede usar citando la fuente |
| Tipo | Imágenes JPEG |
| Volumen | 5.856 imágenes, unos 1,2 GB. Entrenamiento: 5.216 (1.341 normales y 3.875 neumonías). Validación: 16. Test: 624 |
| Actualización | No se actualiza. En un uso real, cada estudio revisado podría servir para reentrenar |
| Calidad | Buena resolución y etiquetado por médicos, pero la validación original solo tiene 16 imágenes, así que aparto un 10 % del entrenamiento para validar |
| ¿Real o simulado? | **Datos reales ya anonimizados**. En la demo uso imágenes del test |

**Problemas que pueden tener los datos:**

- **Desbalance:** hay casi 3 neumonías por cada normal. Lo compenso dando más peso a la clase normal al entrenar y mirando la sensibilidad y la especificidad, no solo el acierto.
- **Sesgo:** son niños de 1 a 5 años de un solo hospital de China. En adultos o con otras máquinas puede funcionar peor. Lo dejo dicho como limitación.
- **Que el modelo "haga trampa":** podría fijarse en letras o marcas de la imagen en vez de en el pulmón. El mapa de calor sirve para pillarlo.
- **Etiquetas con errores:** se sabe que el dataset tiene alguna mal etiquetada. Evalúo en el test oficial sin tocarlo.

# 9. Ética, legalidad y accesibilidad

- **Datos personales (PII):** el dataset no tiene. En la aplicación **no se guardan nombres**, solo un seudónimo que solo admite ciertos caracteres. De los DICOM solo leo la imagen; los datos del paciente que van dentro no se guardan.
- **RGPD:** las imágenes médicas son datos de salud, que son una categoría especial (art. 9). Para usarlo de verdad haría falta una evaluación de impacto, tener los datos en el hospital, etc. En el proyecto guardo solo lo justo y uso seudónimos.
- **Regulación sanitaria:** un programa así sería un producto sanitario y, por la ley europea de IA (AI Act), de alto riesgo. Por eso lo presento como prototipo para la asignatura, y la web avisa de que no diagnostica.
- **Sesgos:** al ser datos de niños de un solo hospital lo dejo documentado. Para el desbalance uso pesos. Para que se vea en qué se fija, el Grad-CAM. Y siempre revisa un médico, y se mide cuánto coinciden médico y modelo.
- **Accesibilidad:** todos los campos tienen su etiqueta, las imágenes tienen texto alternativo, el resultado se anuncia a los lectores de pantalla, se puede manejar con el teclado y el semáforo pone también el texto (no solo el color).

# 10. Backlog inicial

| # | Historia de usuario | Criterio de aceptación |
|---|---|---|
| HU1 | Como médico quiero subir una radiografía PNG/JPG para que la analice | Responde en menos de 3 s con el porcentaje y la prioridad; si el archivo no vale, sale un mensaje claro |
| HU2 | Como médico quiero poder subir un DICOM | Lee DICOM sin comprimir; si viene comprimido, avisa |
| HU3 | Como médico quiero ver un semáforo | Crítico desde 0,80, urgente desde 0,50 y normal por debajo; los umbrales se pueden cambiar |
| HU4 | Como radiólogo quiero ver en qué se fija el modelo | Sale el mapa de calor al lado de la imagen |
| HU5 | Como radiólogo quiero una lista de trabajo ordenada | Primero pendientes, luego por prioridad y antigüedad; filtro "solo pendientes" |
| HU6 | Como radiólogo quiero confirmar o descartar | Se guarda la decisión, el comentario y la fecha, y el caso deja de estar pendiente |
| HU7 | Como médico quiero un preinforme en PDF | El PDF lleva los datos, el semáforo, las imágenes, la revisión y el aviso de que no es un diagnóstico |
| HU8 | Como jefe de servicio quiero ver indicadores | Total, cuántos de cada color, pendientes, tiempo medio y concordancia |
| HU9 | Como responsable de datos quiero que no se guarden datos personales | El seudónimo solo admite letras, números, `-` y `_` (máx. 40) |
| HU10 | Como técnico quiero arrancarlo con un comando | `./run.sh` lo instala y lo arranca; `docker compose up` también |
| HU11 | Como técnico quiero saber si el modelo está cargado | `/api/health` lo dice; si no hay modelo, la API devuelve 503 |
| HU12 | Como quien entrena el modelo quiero poder repetirlo | Semilla fija; el script guarda el modelo, las métricas, las gráficas y unas muestras |

# 11. Plan de trabajo

![Plan de trabajo](../diagramas/plan_trabajo.png)

| Hito | Fecha | Depende de |
|---|---|---|
| H1 · Diseño técnico cerrado (NF2) | 7 dic | NF1 |
| H2 · Modelo entrenado y evaluado | 8 dic | Notebook y GPU de Colab |
| H3 · Producto funcionando en local (NF3) | 8 dic | H1 y H2 |
| H4 · Automatización, documentación y tag v1.0.0 | 9 dic | H3 |
| H5 · Presentación en directo | 10 dic | H4 |

**Reparto:** las partes técnicas (datos, modelo, backend, web) las hago yo, Rubén. Miguel Carlos hizo la propuesta y la viabilidad de NF1. Jaime y Alejandro no han participado en estas fases.

**Riesgos del plan:** que Colab no me dé GPU (lo intento más tarde o entreno menos épocas), problemas instalando cosas en el Mac (tengo Docker como alternativa) y falta de tiempo (por eso ya he recortado a una sola patología).

# 12. Estrategia de desarrollo

- **Ramas en Git:** `main` siempre tiene una versión que funciona. Lo nuevo se hace en ramas `feature/...` o `docs/...` y se une a `main` cuando pasan los tests. Cada entrega lleva un tag (`v0.9.0`, `v1.0.0`).
- **Cómo junto el código:** commits pequeños con mensajes del tipo `feat:`, `fix:`, `docs:`, `test:`.
- **Cómo compruebo que funciona:** una historia está terminada cuando cumple su criterio de aceptación y lo pruebo en la web con las imágenes de ejemplo.
- **Tests:** con pytest. Pruebo el semáforo, la carga de imágenes, la base de datos y el PDF. Para la API uso un modelo "falso", así no hace falta el modelo real ni GPU. GitHub Actions los pasa solo en cada subida.

# 13. Riesgos técnicos

| Riesgo | Impacto | Probabilidad | Qué hago |
|---|---|---|---|
| El modelo no da buenos resultados | Alto | Media | Transfer learning, pesos por clase y aumentado de datos; enseño la sensibilidad y la especificidad tal cual salgan |
| No tener GPU para entrenar | Alto | Baja | Colab o Kaggle; menos épocas si hace falta |
| El mapa de calor no se entiende bien | Medio | Media | Lo presento como ayuda visual, no como diagnóstico |
| No funciona igual en adultos | Alto | Alta | Lo dejo como limitación; el siguiente paso sería usar datos de adultos |
| PyTorch da problemas al instalar | Medio | Media | Script de arranque y Docker |
| DICOM comprimidos que no se leen | Bajo | Media | Mensaje claro; PNG/JPG siempre funcionan |
| Que el equipo no esté | Alto | Alta (ya ha pasado) | Alcance reducido para poder hacerlo una persona |

# 14. Repositorio

{{ repo_url }}

```text
{{ repo_name }}/
├── docs/          entregas NF1-NF4, diagramas (arquitectura.png), guías y resultados
├── src/           backend/, frontend/, training/
├── data/          samples/ (imágenes de ejemplo)
├── environment/   requirements*.txt
├── tests/
├── README.md
└── .gitignore
```

El `README.md` tiene la descripción, los integrantes, la arquitectura resumida, cómo ejecutarlo y las tecnologías.
