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

A día de hoy la aplicación hace todo lo que me propuse: subes una radiografía (PNG, JPG o DICOM), el modelo te dice qué probabilidad hay de neumonía, le pone un color de semáforo, te enseña el mapa de calor, la mete en la lista de trabajo en su sitio, el médico la puede confirmar o descartar y se puede sacar un PDF. Además, arriba hay unos indicadores para ver cómo va todo.

{% if m %}
**Cómo funciona el modelo.** Lo he probado con las {{ m.test_umbral_0_5.n }} imágenes de test, que el modelo no había visto nunca al entrenar:

| Umbral | Acierto | Sensibilidad | Especificidad | AUC-ROC |
|---|---|---|---|---|
| 0,50 (Urgente o más) | {{ pct(m.test_umbral_0_5.accuracy) }} | {{ pct(m.test_umbral_0_5.sensibilidad) }} | {{ pct(m.test_umbral_0_5.especificidad) }} | {{ "%.3f"|format(m.test_umbral_0_5.auc_roc) }} |
| 0,80 (Crítico) | {{ pct(m.test_umbral_0_8.accuracy) }} | {{ pct(m.test_umbral_0_8.sensibilidad) }} | {{ pct(m.test_umbral_0_8.especificidad) }} | — |

Para que se entienda: la sensibilidad es cuántas neumonías pilla de las que hay, y la especificidad cuántas normales dice bien que son normales. De 390 neumonías solo se le escapan 3, que para un triaje es lo que más me importaba.
{% endif %}

Comparado con lo que tenía en la NF3 (v0.9.0):

| | |
|---|---|
| **Lo que he mejorado** | La web tiene un panel con indicadores, se guardan logs, se puede ver si el modelo va bien o no, el Docker es más seguro y la documentación está completa |
| **Lo que he optimizado** | El Docker usa PyTorch solo para CPU, que pesa bastante menos; las dependencias solo se instalan si cambian; y la lista de trabajo sale rápido gracias a un índice en la base de datos |
| **Lo que he automatizado** | Se arranca todo con un comando (`./run.sh`), también con Docker, GitHub pasa los tests solo cada vez que subo algo y el modelo se entrena con un clic |
| **Lo que sigue faltando** | Solo detecta neumonía, los datos son de niños, no hay usuarios ni contraseñas y los umbrales no los ha revisado un médico |

# 2. Mejoras implementadas

| Parte | Qué he hecho |
|---|---|
| **Web (UI/UX)** | He puesto un panel con los números importantes (total, críticos, urgentes, normales, pendientes, tiempo medio y concordancia). Arriba se ve si el modelo está cargado. Hay un filtro para ver solo los pendientes. Mientras analiza, el botón pone "Analizando…". Si abres un estudio que ya está revisado, te sale lo que decidió el médico en vez de los botones. Los errores salen explicados en español. Y se puede usar con el teclado y con lector de pantalla |
| **Rendimiento** | El modelo se carga una vez al arrancar y no en cada análisis. Además, analiza en segundo plano, así la web no se queda pillada. En mi Mac tarda unos 300 ms por imagen, sin GPU |
| **Organización del código** | Cada cosa tiene su archivo, la configuración está toda en un sitio (`config.py`) y la web está separada en HTML, CSS y JS |
| **Seguridad básica** | Miro que el archivo sea de verdad una imagen y no me fío solo de la extensión. Hay un tamaño máximo. El seudónimo solo deja letras, números y guiones. Las imágenes se guardan con un nombre aleatorio. Las consultas a la base de datos van con parámetros. En Docker no se ejecuta como administrador. Y no hay contraseñas ni claves en el repositorio |
| **Validaciones** | Si el archivo está vacío, roto, es de otro formato, es una imagen muy pequeña (menos de 64 px), un DICOM comprimido o sin contraste, o el comentario es demasiado largo, la aplicación avisa y no se rompe |
| **Compatibilidad** | Al probarlo en mi Mac (que es Intel) me salieron dos problemas de verdad: PyTorch no funciona con Python 3.14, y la versión de PyTorch para Intel no se lleva bien con NumPy 2. Lo he arreglado: ahora `run.sh` busca solo una versión de Python que funcione y el código ya no depende de esa combinación |
| **Gestión de errores** | Cada error devuelve su código (400, 404, 413, 503 o 500) con un mensaje que se entiende. Si falta el modelo, la web arranca igual y te avisa. Si el modelo falla, se queda apuntado en el log |

# 3. Automatización

- **Con un solo comando:** con `./run.sh` se crea el entorno de Python, se instala todo (solo la primera vez o si algo cambia), se copia la configuración, se comprueba que está el modelo, se arranca el servidor y se abre el navegador.
- **Los scripts que he hecho:**

| Archivo | Para qué sirve |
|---|---|
| `run.sh` | Arrancar la aplicación (`./run.sh`) o pasar los tests (`./run.sh test`) |
| `Makefile` | Atajos: `make run`, `make test`, `make docker` y `make clean` |
| `Dockerfile` + `docker-compose.yml` | Levantarlo en un contenedor con `docker compose up --build`. Los datos se guardan en un volumen y Docker comprueba solo si la aplicación sigue viva |
| `.github/workflows/tests.yml` | GitHub pasa todos los tests cada vez que subo algo |
| `src/training/RadioTriaje_Entrenamiento_Colab.ipynb` | Entrenar y evaluar el modelo en Colab dándole a "Ejecutar todas" |
| `scripts/generar_documentos.py` | Hacer estos PDF a partir de los textos en Markdown |

# 4. Despliegue

**No lo he subido a un servidor público, y ha sido a propósito.** Los motivos son estos:

1. **Son datos de salud.** Las radiografías son datos especialmente protegidos por el RGPD. Algo así tendría que estar dentro de la red del hospital, no en una web que pueda ver cualquiera.
2. **Memoria.** PyTorch con el modelo necesita sobre 1,5 GB de RAM, y los planes gratis (Render, Railway) dan 512 MB, así que no cabe.
3. **Ya está preparado.** Con Docker se puede llevar tal cual a cualquier servidor que tenga Docker.

**Si se quisiera desplegar**, lo tengo explicado en `docs/GUIA_DESPLIEGUE.md`. Haría falta un servidor de 2 CPU y 4 GB de RAM con Docker Compose, y delante algo que ponga HTTPS (Caddy o Nginx). Costaría más o menos entre 5 €/mes (Hetzner) y 30 €/mes (AWS). Las limitaciones serían que no hay GPU (en torno a un segundo por imagen) y que sería una sola máquina, porque SQLite no sirve para repartir el trabajo entre varias.

# 5. Monitorización / MLOps

| Qué | Cómo lo he hecho |
|---|---|
| **Métricas** | En `/api/estadisticas` y en el panel de la web: cuántos estudios hay, cuántos de cada color, cuántos faltan por revisar, cuánto tarda de media y la **concordancia médico-modelo**, que es el porcentaje de veces que el médico está de acuerdo con el modelo. Si esa cifra baja, es la señal de que el modelo empieza a fallar |
| **Logs** | Se guardan en `storage/logs/app.log` y salen también por la consola. Hay una línea por cada análisis (id, prioridad, probabilidad, tiempo y versión del modelo) y otra por cada revisión |
| **Salud** | `/api/health` dice si el modelo está cargado, qué versión es y sus métricas. Docker lo consulta solo |
| **Versión del modelo** | El archivo del modelo lleva su versión (`densenet121-neumonia-AAAA-MM-DD`) y sus métricas. Cada estudio guarda con qué versión se analizó, así siempre se sabe qué modelo decidió qué |
| **Reentrenar** | De momento a mano: se vuelve a ejecutar el notebook y se cambia el archivo. Mi idea sería reentrenar si la concordancia baja del 80 % en 100 revisiones seguidas, usando lo que dicen los médicos como etiquetas nuevas |

# 6. Arquitectura final

![Arquitectura final](../diagramas/arquitectura_final.png)

Lo nuevo respecto a la NF3 es toda la parte de **automatización y despliegue**: el script para arrancar, Docker, los tests en GitHub y la monitorización. El núcleo de la aplicación no lo he tenido que tocar, y eso me dice que el diseño de la NF2 estaba bien pensado.

# 7. Documentación final

| Documento | Qué hay |
|---|---|
| `README.md` | Qué es, quién lo ha hecho, la arquitectura, cómo se ejecuta, las tecnologías y cómo está organizado |
| `docs/GUIA_USUARIO.md` | Cómo analizar una radiografía, entender el semáforo y el mapa de calor, revisar, sacar el PDF y qué hacer si sale un error |
| `docs/GUIA_TECNICA.md` | Los módulos, la API, el modelo, el Grad-CAM, la monitorización, los tests y la seguridad |
| `docs/GUIA_DESPLIEGUE.md` | Cómo arrancarlo en local, con Docker o en un servidor, y lo que costaría |
| `docs/resultados/` | Las métricas, la matriz de confusión y las gráficas del entrenamiento |
| `docs/NF1…NF4` | Las entregas de cada fase |

**Cómo se ejecuta (instrucciones definitivas):**

```bash
git clone {{ repo_url }}.git
cd {{ repo_name }}
# descargar radiotriaje_densenet121.pt de Releases y copiarlo en models/
./run.sh                 # → http://localhost:8000
# Con Docker:   docker compose up --build
# Tests:        ./run.sh test
```

{{ captura("web_resultado.png", "Versión final: análisis de una radiografía con el panel de indicadores") }}

# 8. Presentación y defensa en directo

La presentación la voy a organizar así (unos 10-12 minutos):

| Parte | Qué cuento |
|---|---|
| 1. Problema y solución | Que las urgencias están saturadas y cómo ayuda ordenar las radiografías |
| 2. Equipo y reparto | Lo que ha pasado con el grupo y qué ha hecho cada uno |
| 3. Datos y modelo | El dataset, el desbalance, DenseNet-121, los resultados y el Grad-CAM |
| 4. Arquitectura | Las partes y por qué elegí cada cosa (SQLite, FastAPI, CPU) |
| 5. Demo en directo | `./run.sh` → una radiografía normal y otra con neumonía → lista de trabajo → revisión → PDF → `/docs` |
| 6. Mejoras de NF3 a NF4 | Un comando, Docker, tests automáticos y monitorización |
| 7. Limitaciones | Lo que falta y lo que haría después |

# 9. Repositorio final

- El código está ordenado por módulos y tiene 26 tests automáticos que GitHub pasa solo.
- Para arrancarlo: `run.sh`, `Makefile`, Docker y Compose.
- El README y toda la documentación están al día.
- **Tag final `v1.0.0`**, con el modelo adjunto en la release. Lo que hay en el repositorio es lo mismo que enseño en la presentación.

# 10. Limitaciones y reflexión final

- **Lo que creo que está bien:** funciona entero de principio a fin, se ve en qué se fija el modelo, se puede repetir todo (un comando para arrancar y un clic para entrenar) y cada estudio queda apuntado con la versión del modelo que lo analizó.
- **Lo que todavía no está bien:** solo hace neumonía, y en la NF1 pusimos tres patologías. Los datos son de niños de un solo hospital, así que los resultados no valen para adultos. El mapa de calor es orientativo. No hay usuarios. Y los umbrales los he puesto yo. En las pruebas, una de las cuatro radiografías normales de ejemplo (`normal_1`) salió como crítica, con un 99,6 %. Es un falso positivo de verdad: el médico lo descarta y eso se ve en la concordancia. {% if m %}En validación me salía un 99 % de acierto y en test un {{ pct(m.test_umbral_0_5.accuracy) }}, pero la validación la saqué de las mismas carpetas que el entrenamiento y el test es un conjunto aparte, así que la cifra que vale es la del test. La especificidad ({{ pct(m.test_umbral_0_5.especificidad) }}) es más baja que la sensibilidad ({{ pct(m.test_umbral_0_5.sensibilidad) }}), o sea, el modelo prefiere dar alguna falsa alarma antes que dejarse un caso. Para un triaje me parece bien, aunque genera revisiones que no harían falta.{% endif %}
- **Sobre el equipo:** empezamos cuatro (Jaime, Miguel Carlos, Alejandro y yo). Miguel Carlos hizo la NF1 y después he tenido que seguir yo solo, porque los demás dejaron de responder. Por eso desde la NF2 recorté el alcance y preferí hacer algo más pequeño, pero que funcione entero y que pueda defender.
- **Una reflexión:** en un curso online cada uno organiza su tiempo como puede, y eso hace difícil sacar adelante un proyecto en grupo. Quizá funcionaría mejor con entregas y responsabilidades más individuales.
- **Qué haría después:** entrenar con datos de adultos (NIH ChestX-ray14, PadChest) y con más patologías, ajustar los umbrales con médicos, añadir usuarios y conectarlo con el PACS del hospital.
