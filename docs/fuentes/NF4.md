<div class="portada">
<p class="modulo">C088 · Proyecto de Inteligencia Artificial y Big Data · NF4</p>
<h1>RadioTriaje-AI</h1>
<p class="lema">Pulido, despliegue y presentación</p>
<table class="datos-portada">
<tr><td>Grupo</td><td>8</td></tr>
<tr><td>Integrantes</td><td>Rubén Martínez Vizcaino · Jaime Blanco Carrasco<br>Miguel Carlos Martín González · Alejandro Quesada Martínez</td></tr>
<tr><td>Fecha</td><td>{{ fecha }}</td></tr>
<tr><td>Repositorio</td><td>{{ repo_url }}</td></tr>
<tr><td>Versión final</td><td>tag <b>v1.0.0</b></td></tr>
<tr><td>Presentación</td><td>En directo el 10/12/2026 (no hay vídeo alternativo)</td></tr>
</table>
</div>

# 1. Estado final del producto

**Lo que hace ya todo:** subir radiografías PNG, JPG o DICOM, sacar la probabilidad de neumonía con DenseNet-121, el mapa de calor Grad-CAM, el semáforo, la lista de trabajo ordenada, la revisión del médico, el preinforme PDF, un panel de indicadores y la API documentada.

{% if m %}
**Cómo funciona el modelo** (test oficial: {{ m.test_umbral_0_5.n }} imágenes que el modelo no ha visto nunca):

| Umbral | Acierto | Sensibilidad | Especificidad | AUC-ROC |
|---|---|---|---|---|
| 0,50 (Urgente o más) | {{ pct(m.test_umbral_0_5.accuracy) }} | {{ pct(m.test_umbral_0_5.sensibilidad) }} | {{ pct(m.test_umbral_0_5.especificidad) }} | {{ "%.3f"|format(m.test_umbral_0_5.auc_roc) }} |
| 0,80 (Crítico) | {{ pct(m.test_umbral_0_8.accuracy) }} | {{ pct(m.test_umbral_0_8.sensibilidad) }} | {{ pct(m.test_umbral_0_8.especificidad) }} | — |

La sensibilidad es el % de neumonías que detecta, y la especificidad el % de normales que acierta.
{% endif %}

| | Comparado con NF3 (v0.9.0) |
|---|---|
| **Qué he mejorado** | La web tiene un panel de indicadores, guardo logs, se puede vigilar cómo va el modelo, el contenedor es más seguro y la documentación está completa |
| **Qué he optimizado** | La imagen de Docker usa PyTorch solo para CPU (pesa menos); las dependencias solo se instalan si cambian; un índice en la base de datos para que la lista salga rápido |
| **Qué he automatizado** | Arrancar con un comando (`./run.sh`), Docker Compose, tests solos en cada subida a GitHub y el entrenamiento con un clic |
| **Qué sigue sin estar** | Solo neumonía, datos de niños, sin usuarios ni contraseñas, umbrales sin validar con médicos |

# 2. Mejoras implementadas

| Parte | Qué he hecho |
|---|---|
| **Web (UI/UX)** | Panel de indicadores (total, críticos, urgentes, normales, pendientes, tiempo medio y concordancia). Arriba se ve si el modelo está cargado. Filtro "solo pendientes". El botón pone "Analizando…" mientras trabaja. Al abrir un estudio ya revisado se ve la decisión del médico en lugar de los botones. Los errores se explican en español. Se puede usar con teclado y con lector de pantalla |
| **Rendimiento** | El modelo se carga una sola vez al arrancar y analiza en un hilo aparte, así la web no se queda congelada. Tarda menos de un segundo por imagen en CPU |
| **Organización del código** | Un archivo para cada cosa, toda la configuración en un sitio (`config.py`) y la web separada en HTML, CSS y JS |
| **Seguridad básica** | Compruebo que el archivo sea de verdad una imagen (no me fío solo de la extensión); límite de tamaño; el seudónimo solo admite ciertos caracteres; las imágenes se guardan con un nombre aleatorio; las consultas a la base de datos van con parámetros; en Docker no se ejecuta como root; no hay contraseñas ni claves en el repositorio |
| **Validaciones** | Archivo vacío, roto, de un formato que no toca, imagen de menos de 64 px, DICOM comprimido o sin contraste y comentarios de más de 500 caracteres |
| **Compatibilidad** | Al probarlo en un Mac Intel salieron dos problemas reales: PyTorch no funciona con Python 3.14 y la versión de PyTorch para Intel choca con NumPy 2. Ahora `run.sh` elige una versión de Python compatible y la inferencia ya no depende de esa combinación |
| **Gestión de errores** | Cada error devuelve su código (400, 404, 413, 503, 500) con un mensaje que se entiende. Si falta el modelo la web arranca igual y avisa. Si el modelo falla, queda apuntado en el log |

# 3. Automatización

- **Con un solo comando:** `./run.sh` crea el entorno de Python, instala todo (solo la primera vez o si algo cambia), copia la configuración, comprueba que esté el modelo, arranca el servidor y abre el navegador.
- **Scripts que he hecho:**

| Archivo | Para qué sirve |
|---|---|
| `run.sh` | Arrancar (`./run.sh`) y pasar los tests (`./run.sh test`) |
| `Makefile` | Atajos: `make run`, `make test`, `make docker`, `make clean` |
| `Dockerfile` + `docker-compose.yml` | Levantarlo en un contenedor con `docker compose up --build`; los datos se guardan en un volumen y Docker comprueba solo si está vivo |
| `.github/workflows/tests.yml` | GitHub pasa todos los tests cada vez que subo algo |
| `src/training/RadioTriaje_Entrenamiento_Colab.ipynb` | Entrenar y evaluar el modelo dándole a "Ejecutar todas" |
| `scripts/generar_documentos.py` | Genera estos PDF a partir de los textos en Markdown |

# 4. Despliegue

**No lo he subido a un servidor público, y lo he decidido así por esto:**

1. **Son datos de salud.** Las radiografías son datos especialmente protegidos por el RGPD. Algo así tendría que estar dentro de la red del hospital, no en una web abierta a todo el mundo.
2. **Memoria.** PyTorch con el modelo necesita alrededor de 1,5 GB de RAM, y los planes gratis (Render, Railway) dan 512 MB.
3. **Ya está preparado.** Con Docker se puede llevar sin cambiar nada a cualquier servidor que tenga Docker.

**Si se quisiera desplegar** (lo explico en `docs/GUIA_DESPLIEGUE.md`): un servidor de 2 CPU y 4 GB de RAM con Docker Compose, y delante algo que ponga HTTPS (Caddy o Nginx). Costaría entre unos 5 €/mes (Hetzner) y 30 €/mes (AWS). Limitaciones: sin GPU (en torno a 1 segundo por imagen) y una sola máquina, porque SQLite no sirve para repartir la carga entre varias.

# 5. Monitorización / MLOps

| Qué | Cómo lo he hecho |
|---|---|
| **Métricas** | En `/api/estadisticas` y en el panel de la web: cuántos estudios hay, cuántos de cada color, pendientes, cuánto tarda de media y la **concordancia médico-modelo**, que es el % de veces que el médico está de acuerdo con el modelo. Si baja, es señal de que el modelo empieza a fallar |
| **Logs** | En `storage/logs/app.log` y en la consola. Una línea por cada análisis (id, prioridad, probabilidad, tiempo y versión del modelo) y otra por cada revisión |
| **Salud** | `/api/health` dice si el modelo está cargado, qué versión es y sus métricas. Docker lo consulta solo |
| **Versión del modelo** | El archivo del modelo lleva su versión (`densenet121-neumonia-AAAA-MM-DD`) y sus métricas. Cada estudio guarda la versión que lo analizó, así se sabe qué modelo decidió qué |
| **Reentrenar** | De momento a mano: se vuelve a ejecutar el notebook y se cambia el archivo. Mi propuesta sería reentrenar si la concordancia baja del 80 % en 100 revisiones seguidas, usando las revisiones de los médicos como etiquetas nuevas |

# 6. Arquitectura final

![Arquitectura final](../diagramas/arquitectura_final.png)

Comparado con NF3, lo nuevo es la parte de **automatización y despliegue**: el script de arranque, Docker, los tests en GitHub y la monitorización. El núcleo de la aplicación no he tenido que cambiarlo, lo que me dice que el diseño de NF2 estaba bien planteado.

# 7. Documentación final

| Documento | Qué tiene |
|---|---|
| `README.md` | Qué es, quién lo ha hecho, arquitectura, cómo ejecutarlo, tecnologías y estructura |
| `docs/GUIA_USUARIO.md` | Cómo analizar una radiografía, entender el semáforo y el mapa de calor, revisar, sacar el PDF y qué hacer si sale un error |
| `docs/GUIA_TECNICA.md` | Los módulos, la API, el modelo, el Grad-CAM, la monitorización, los tests y la seguridad |
| `docs/GUIA_DESPLIEGUE.md` | Cómo arrancarlo en local, con Docker o en un servidor, y lo que costaría |
| `docs/resultados/` | Las métricas, la matriz de confusión y las gráficas del entrenamiento |
| `docs/NF1…NF4` | Las entregas de cada fase |

**Cómo ejecutarlo (instrucciones definitivas):**

```bash
git clone {{ repo_url }}.git
cd {{ repo_name }}
./run.sh                 # → http://localhost:8000
# Con Docker:   docker compose up --build
# Tests:        ./run.sh test
```

{{ captura("web_resultado.png", "Versión final: análisis con el panel de indicadores") }}

# 8. Presentación y defensa en directo

Así voy a organizar la presentación (10-12 minutos más o menos):

| Parte | Qué cuento |
|---|---|
| 1. Problema y solución | Urgencias saturadas y cómo ayuda ordenar las radiografías |
| 2. Equipo y reparto | Lo que ha pasado con el grupo y qué ha hecho cada uno |
| 3. Datos y modelo | El dataset, el desbalance, DenseNet-121, los resultados y el Grad-CAM |
| 4. Arquitectura | Las partes y por qué elegí cada cosa (SQLite, FastAPI, CPU) |
| 5. Demo en directo | `./run.sh` → una radiografía normal y otra con neumonía → lista de trabajo → revisión → PDF → `/docs` |
| 6. Mejoras de NF3 a NF4 | Un comando, Docker, tests automáticos y monitorización |
| 7. Limitaciones | Lo que falta y lo que haría después |

# 9. Repositorio final

- Código ordenado por módulos, con 26 tests automáticos que GitHub pasa solo.
- Automatización: `run.sh`, `Makefile`, Docker y Compose.
- README y toda la documentación actualizados.
- **Tag final `v1.0.0`**. Lo que hay en el repositorio es lo mismo que enseño en la presentación.

# 10. Limitaciones y reflexión final

- **Lo que creo que está bien:** funciona de principio a fin, se ve en qué se fija el modelo, se puede repetir todo (un comando para arrancar y un clic para entrenar) y cada estudio queda registrado con la versión del modelo que lo analizó.
- **Lo que no está bien todavía:** solo hace neumonía y no las tres patologías que pusimos en NF1. Los datos son de niños de un solo hospital, así que los resultados no se pueden extrapolar a adultos. El mapa de calor es orientativo. No hay usuarios. Los umbrales los he elegido yo. En las pruebas, una de las cuatro radiografías normales de ejemplo (`normal_1`) salió como crítica (99,6 %): es un falso positivo real, el médico lo descarta y queda reflejado en la concordancia. {% if m %}En validación salía un 99 % de acierto y en test un {{ pct(m.test_umbral_0_5.accuracy) }}: la validación la saqué de las mismas carpetas que el entrenamiento, mientras que el test es un conjunto aparte, así que la cifra que vale es la del test. La especificidad ({{ pct(m.test_umbral_0_5.especificidad) }}) es más baja que la sensibilidad ({{ pct(m.test_umbral_0_5.sensibilidad) }}): el modelo prefiere dar alguna falsa alarma antes que dejarse un caso. Para un triaje me parece aceptable, pero genera revisiones que no harían falta.{% endif %}
- **Sobre el equipo:** empezamos cuatro (Jaime, Miguel Carlos, Alejandro y yo). Miguel Carlos hizo la NF1 y después he tenido que continuar yo solo, porque los demás dejaron de responder. Por eso desde NF2 recorté el alcance y preferí un producto pequeño, pero que funcione entero y que pueda defender.
- **Una reflexión:** en un curso online cada uno organiza su tiempo a su manera, y eso hace difícil sostener un proyecto en grupo. Quizá funcionaría mejor con hitos y responsabilidades individuales más marcados.
- **Qué haría después:** entrenar con datos de adultos (NIH ChestX-ray14, PadChest) y con más patologías, ajustar los umbrales con médicos, añadir usuarios y conectarlo con el PACS del hospital.
