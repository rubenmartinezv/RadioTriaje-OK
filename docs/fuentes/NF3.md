<div class="portada">
<p class="modulo">C088 · Proyecto de Inteligencia Artificial y Big Data · NF3</p>
<h1>RadioTriaje-AI</h1>
<p class="lema">Producto funcional en local y repositorio reproducible</p>
<table class="datos-portada">
<tr><td>Grupo</td><td>8</td></tr>
<tr><td>Integrantes</td><td>Rubén Martínez Vizcaino · Jaime Blanco Carrasco<br>Miguel Carlos Martín González · Alejandro Quesada Martínez</td></tr>
<tr><td>Fecha</td><td>{{ fecha }}</td></tr>
<tr><td>Repositorio</td><td>{{ repo_url }}</td></tr>
<tr><td>Versión evaluable</td><td>tag <b>v0.9.0</b> (producto funcional NF3)</td></tr>
</table>
</div>

# 1. Estado actual del producto

En resumen, la aplicación ya funciona en local de principio a fin: subes una radiografía, el modelo la analiza, le pone su color de semáforo y se queda en la lista de trabajo. Esto es lo que hay:

**Lo que está terminado y funciona**

- Subir radiografías PNG, JPG o DICOM, con comprobaciones (que sea una imagen de verdad, que no pese demasiado y que no sea diminuta).
- Saber si hay neumonía o no con DenseNet-121, que he ajustado con transfer learning.
- El mapa de calor Grad-CAM encima de la radiografía.
- El semáforo (Crítico / Urgente / Normal), con umbrales que se pueden cambiar.
- La lista de trabajo, guardada en SQLite y ordenada por prioridad.
- Que el médico confirme o descarte, con un comentario.
- Descargar el preinforme en PDF.
- La API, con su documentación en `/docs` (Swagger).
- Tests automáticos con pytest.

**Lo que funciona a medias**

- DICOM: solo los que no van comprimidos.
- Para arrancarlo hay que hacer varios pasos a mano (entorno virtual + `uvicorn`).

**Lo que dejo para NF4**

- Arrancarlo con un solo comando, Docker y que GitHub pase los tests solo.
- Un panel con indicadores (tiempos, cuánto coincide el médico con el modelo) y guardar los logs en un archivo.
- Las guías de usuario, técnica y de despliegue.

{% if m %}
**Resultados del modelo (test, {{ m.test_umbral_0_5.n }} imágenes, umbral 0,5)**

| Accuracy | Sensibilidad | Especificidad | Precisión | AUC-ROC |
|---|---|---|---|---|
| {{ pct(m.test_umbral_0_5.accuracy) }} | {{ pct(m.test_umbral_0_5.sensibilidad) }} | {{ pct(m.test_umbral_0_5.especificidad) }} | {{ pct(m.test_umbral_0_5.precision) }} | {{ "%.3f"|format(m.test_umbral_0_5.auc_roc) }} |
{% endif %}

# 2. Guía de ejecución local

**Qué hace falta:** Python 3.10 a 3.13 (PyTorch todavía no funciona con 3.14), `git`, unos 3 GB libres (por PyTorch) y el modelo `radiotriaje_densenet121.pt`, que se descarga de la sección [Releases](https://github.com/rubenmartinezv/RadioTriaje-OK/releases) del repositorio y se copia en la carpeta `models/`.

**Pasos (Mac o Linux):**

```bash
git clone {{ repo_url }}.git
cd {{ repo_name }}
git checkout v0.9.0
# antes: descarga radiotriaje_densenet121.pt de Releases y cópialo en models/
python3 -m venv .venv
source .venv/bin/activate
pip install -r environment/requirements-dev.txt
cp .env.example .env          # opcional: valores por defecto
python -m pytest              # comprobación: todos los tests en verde
uvicorn src.backend.main:app --port 8000
```

Después se abre **http://localhost:8000** para la aplicación o **http://localhost:8000/docs** para ver la API.

**Variables de entorno** (están en `.env.example`, no hay nada secreto):

| Variable | Por defecto | Uso |
|---|---|---|
| `RT_MODEL_PATH` | `models/radiotriaje_densenet121.pt` | Checkpoint del modelo |
| `RT_STORAGE_DIR` | `storage` | Base de datos e imágenes generadas |
| `RT_MAX_UPLOAD_MB` | `20` | Tamaño máximo de subida |
| `RT_UMBRAL_CRITICO` / `RT_UMBRAL_URGENTE` | `0.80` / `0.50` | Umbrales del semáforo |

**Orden de arranque:** aquí no hay que arrancar varias cosas, es un solo programa. Cuando arranca, crea la carpeta `storage/` y la base de datos si no existen, carga el modelo y pone la API y la web en el mismo puerto. Si no encuentra el modelo arranca igualmente, pero `/api/health` dice `modelo_cargado: false` y al intentar analizar da un error 503.

**Volver a entrenar el modelo (opcional):** yo lo hice en Google Colab porque en mi portátil tardaría horas. Se abre `src/training/RadioTriaje_Entrenamiento_Colab.ipynb` con la GPU T4 activada y se le da a *Ejecutar todas*. Tarda unos 11 minutos. Al acabar se descarga `radiotriaje_entrega.zip` y se descomprime en la carpeta del repositorio.

# 3. Evidencias funcionales

Estas capturas las hice en mi Mac con la aplicación funcionando y el modelo entrenado. La primera radiografía es una neumonía y sale en rojo; en la lista se ven también las normales en verde y la revisión del médico.

{{ captura("web_resultado.png", "Frontend: análisis de una radiografía con semáforo, probabilidad y Grad-CAM") }}

{{ captura("web_lista.png", "Lista de trabajo ordenada por prioridad y revisión médica") }}

{{ captura("swagger.png", "Backend activo: documentación de la API en /docs") }}

{{ captura("terminal.png", "Servidor Uvicorn arrancado con el modelo cargado") }}

{{ captura("preinforme.png", "Preinforme PDF generado") }}

{{ captura("tests.png", "Resultado de los tests automáticos") }}

{% if resultados.matriz %}
<div class="dos">
<figure><img src="{{ resultados.matriz }}"><figcaption>Matriz de confusión en test</figcaption></figure>
<figure><img src="{{ resultados.curvas }}"><figcaption>Curvas de entrenamiento</figcaption></figure>
</div>
{% endif %}

# 4. Arquitectura real implementada

![Arquitectura implementada](../diagramas/arquitectura.png)

Lo que he programado **es lo mismo que diseñé en la NF2**: una web sencilla, la API en FastAPI separada por módulos, el modelo DenseNet-121 con Grad-CAM, SQLite con una carpeta para las imágenes y el entrenamiento aparte en Colab. Al ponerme a programarlo tuve que decidir algunas cosas más:

- La app se crea con una función `create_app(settings, predictor)`. Así en los tests le puedo pasar un modelo "falso" y no hace falta el real.
- El modelo se ejecuta en un hilo aparte, así la API no se queda bloqueada mientras analiza, y con un candado para que no le lleguen dos imágenes a la vez.
- El Grad-CAM lo calculo yo directamente con la última capa de la red (7×7×1024), sin usar librerías extra.
- Las imágenes se guardan con un nombre aleatorio, no con el que tenía el archivo.

# 5. Índice de código (estructura real)

Así está organizado el repositorio de verdad:

```text
{{ arbol }}
```

# 6. Explicación por módulo

**Backend (`src/backend/`)**

- `main.py`: es el punto de entrada. Crea la app, tiene las rutas `/api/*`, comprueba lo que se sube (tamaño, seudónimo), coordina todo el análisis y sirve la web y las imágenes.
- `config.py`: la configuración, que se lee de las variables de entorno.
- `preprocessing.py`: lee PNG/JPG (con Pillow) y DICOM (con pydicom), comprueba la imagen y la deja en 3×224×224 normalizada, igual que en el entrenamiento.
- `inference.py`: carga el modelo y devuelve la probabilidad y el mapa de calor. Si no encuentra el modelo, no se rompe.
- `triage.py`: la función `clasificar(prob)`, que según el porcentaje devuelve la prioridad.
- `imaging.py`: guarda la imagen original y la del mapa de calor encima (los colores los hago con NumPy).
- `database.py`: todo lo de la base de datos: guardar estudios, la lista de trabajo y la revisión.
- `report.py`: hace el PDF con ReportLab.

**Frontend (`src/frontend/`)**

- `index.html`: la página (formulario, resultado y lista de trabajo).
- `app.js`: llama a la API, pinta el resultado y la lista y enseña los errores.
- `styles.css`: los estilos y los colores del semáforo.

**Entrenamiento (`src/training/`)**

- `train.py`: descarga el dataset, aparta un 10 % para validar, entrena la DenseNet-121, la evalúa con el test y guarda el modelo, las métricas, las gráficas y unas imágenes de ejemplo.
- `RadioTriaje_Entrenamiento_Colab.ipynb`: lo mismo, pero preparado para Colab.

**Tests (`tests/`)**: prueban el semáforo, la carga de imágenes (también DICOM), la base de datos, el PDF, la API entera con un modelo falso y el modelo real con pesos aleatorios.

**La parte que más me costó entender: el Grad-CAM** (`inference.py`). Lo que hace es mirar la última capa de la red, ver qué canales empujan más hacia "neumonía" y con eso pintar el mapa de calor:

```python
activaciones = F.relu(self.modelo.features(x))      # 1×1024×7×7
activaciones.retain_grad()
logits = self.modelo.classifier(F.adaptive_avg_pool2d(activaciones, 1).flatten(1))
prob = torch.softmax(logits, dim=1)[0, self.idx_positivo].item()
logits[0, self.idx_positivo].backward()
pesos = activaciones.grad.mean(dim=(2, 3), keepdim=True)   # importancia de cada canal
cam = F.relu((pesos * activaciones).sum(dim=1, keepdim=True))
```

# 7. Repositorio versionado y reproducible

| Evidencia | Dónde |
|---|---|
| Repositorio y tag de entrega | {{ repo_url }} · tag **`v0.9.0`** |
| README con requisitos, configuración y comandos | `README.md` |
| Dependencias | `environment/requirements.txt`, `requirements-dev.txt`, `requirements-train.txt` |
| Variables de entorno de ejemplo sin secretos | `.env.example` |
| Pruebas automatizadas | `tests/` → `python -m pytest`{% if capturas["tests.png"] %} (captura en el apartado 3){% endif %} |
| Estructura y módulos | Apartados 5 y 6 |
| Datos y artefactos | Dataset CC BY 4.0, descargado por el script (no se sube: 1,2 GB). El modelo (≈28 MB) va adjunto a la release del tag en GitHub (supera el tamaño cómodo para git). Las 8 imágenes de ejemplo están versionadas en `data/samples/` |

# 8. Limitaciones actuales

Prefiero dejar claro lo que todavía no está bien:

- **Solo detecta neumonía.** Neumotórax y derrame, que estaban en NF1, se han quedado fuera.
- **Los datos son de niños de un solo hospital.** No sé cómo funcionaría con adultos o con otras máquinas.
- En el dataset la neumonía bacteriana y la vírica van juntas, y hay alguna etiqueta mal.
- El mapa de calor es de poca resolución (7×7 ampliado): señala la zona, no la lesión exacta.
- No lee DICOM comprimidos.
- No hay usuarios ni contraseñas. Cualquiera que tenga la dirección puede usarla.
- Los umbrales del semáforo (0,8 y 0,5) los he puesto yo, no los ha validado un médico.
- Hay que arrancarlo a mano (lo arreglo en NF4).

# 9. Lista de comprobación de reproducibilidad

- [x] Repositorio accesible: {{ repo_url }}
- [x] Tag exacto e inmutable: `v0.9.0`
- [x] README actualizado con requisitos y comandos
- [x] Fichero de dependencias y `.env.example`
- [x] Tests automatizados que se pueden ejecutar con un comando
- [x] Modelo y datos de ejemplo versionados o referenciados con su licencia
- [x] La documentación corresponde al tag indicado
