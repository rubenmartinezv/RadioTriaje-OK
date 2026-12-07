<div class="portada">
<p class="modulo">C088 · Proyecto de Inteligencia Artificial y Big Data · NF1</p>
<h1>RadioTriaje-AI</h1>
<p class="lema">Presentación, alineación y viabilidad del proyecto</p>
<table class="datos-portada">
<tr><td>Grupo</td><td>8</td></tr>
<tr><td>Integrantes</td><td>Rubén Martínez Vizcaino · Jaime Blanco Carrasco<br>Miguel Carlos Martín González · Alejandro Quesada Martínez</td></tr>
<tr><td>Redacción original</td><td>Miguel Carlos Martín González</td></tr>
<tr><td>Docente</td><td>José Miguel Ruiz Guevara</td></tr>
<tr><td>Fecha</td><td>Septiembre de 2026</td></tr>
</table>
</div>

# TITULO PROVISIONAL DEL PROYECTO

RadioTriaje-AI Sistema de priorización y triaje radiológico torácico de Urgencias para arquitecturas sanitarias ligeras.

# ELEVATOR PITCH

En las urgencias hospitalarias, el retraso en la entrega de los informes radiológicos retrasa el tratamiento y la atención del paciente contribuyendo, junto con otros factores, al colapso permanente que se vive en la urgencias de este país.

Esta aplicación ofrece un sistema de soporte a la decisión clínica y triaje para el análisis de estudios radiológicos, clasificando el nivel de urgencia asistencial aportando una reducción del tiempo de respuesta.

# EL TEMA Y EL PROBLEMA

- **Qué pasa hoy (situación actual):** los servicios de sufren de saturación generalizada en este país. Uno de los puntos críticos de esta situación es la saturación del trabajo que padecen los radiólogos acumulando decenas de pacientes en espera.
- **Qué duele (impacto):** Las patologías torácicas agudas con riesgo vital, se encolan en la misma categoría que las demás sin dar más preferencia que las sospechas que pueda tener el doctor que ha atendido previamente al paciente. Esta demoras degeneran en tratamientos tardíos más complicados, o algo peor, que se podrían haber evitado.
- **Por qué es importante (valor):** Proporciona una herramienta al Doct@r de urgencias que le permite volver a triar al paciente en los momentos posteriores a la prueba radiológica. No sustituye al radiólogo pero si permite reordenar las prioridades de atención algo vital en este entorno.

# OBJETIVO PRINCIPAL DEL PROYECTO

Construir un sistema integral de traje radiológico asistido por IA que permita priorizar automáticamente radiografías en los servicios de urgencias contribuyendo a la reducción del tiempo de espera de los pacientes.

# ALCANCE INICIAL (IN / OUT)

- **Alcance IN**
    - Ingesta y procesamiento de imágenes de tórax en estandar médico DICOM con aplicación de contrastes y formatos estandar de imágenes.
    - Clasificación de patologías mediante Grad-CAM , lo que permite verificar la zona anatómica en la que la IA se fija.
    - “Semáforo” asistencial de triaje (critico, urgente, normal).
    - Interfaz web ligera con preinforme exportable a PDF.
- **Alcance OUT**
    - No es una herramienta de diagnostico autónomo, no tiene la intención de sustituir el criterio clínico humano ni emite diagnósticos sin supervisión clínica
    - No incluye integración con PACS ni HIS hospitalarias ( es inviable en el entorno actual) , se simulará la recepción de imágenes y los historiales clínicos de los pacientes
    - Se descartan patologías de alta complejidad que requieran pruebas de TAC/TC y patologías secundarías. .

# USUARIOS / PARTES INTERESADAS

- **Quién lo usa:**
    - Médico de urgencias: Prioriza su trabajo en tiempo real agilizando sus toma de decisiones.
    - Radiólogo: El preinforme y la señalización de zonas sospechosas, que puede confirmar o descartar, le ayuda en la redacción del informe definitivo
- **Quién decide:**
    - Jefaturas Médicas: Que deciden que protocolos asistenciales se observan en el flujo hospitalario de los pacientes.
    - Facultativos responsable del paciente: La decisión ultima siempre recae de forma exclusiva sobre el médico.
- **Quién se beneficia:**
    - El paciente (sobre todo el crítico) al recibir un diagnostico previo más temprano.
    - El personal sanitario: elimina actuaciones innecesarias y tardías en aquello pacientes que puedan empeorar durante las esperas que antes existían , rebajando su carga emocional en el trabajo.
- **Quién podría ser afectado:**
    - Pacientes con patologías no urgentes verían, previsiblemente, retrasada su posición en la cola de atención.

# PROPUESTA DE SOLUCIÓN

- Módulo de ingesta y prepocesamiento de imágenes DICOM
- Motor de Deep Learning . Red convolucional basada en DenseNet-121 adaptada mediante transfer learning para patologías agudas, con una estimación de probabilidad multiclase y asignación de preferencias.
- Modulo de explicabilidad (Grad-CAM): Mapa de calor en la zonas que influyeron en la decisión.
- Modulo de persistencia y analítica con una BBDD relacional y un registro en formatos analíticos columnares (parquet posiblemente).
- Interfaz de usuario Web : con visor y generador de informes.

# DATOS

Aunque es el dataset ideal se descarta el uso de BIMCV-PadChest de la Univesidad de Alicante por su enorme tamaño (1 terabyte). En su lugar se proponen fuentes publicas con licencias abiertas ya anonimizadas conforme a los estandares HIPPA Y RGPD.

- NIH ChestXray14. Radiografías frontales con multietiqueta. ( subconjunto de 2,5 GB aprox.).
- RSNA Radiografías de torax en formato DICOM (aprox 3.7 GB).
- Chext X-Ray Images Formato jpeg ya clasificadas ( 1,2 GB aprox).

# VIABILIDAD TÉCNICA

Las partes más accesibles serán la configuración del entorno de trabajo y la construcción del API-REST. Por otro lado las más complejas serán resolver los desbalances presentes en los dataset y la calibración del Grad-Cam.

Se usarán, o se intentará, el ecosistema de python junto con las librerías necesarias y FastAPi como framework backend y por supuesto HTML, javaScript y css.

El principal problema es la falta de recursos de computación lo que me ha llevado a ser realista y reducir las expectativas que tenia así como asumir la imposibilidad de hacer uso de dataset de tamaño desproporcionado. Otro problema que creo que encontraré será la capacidad que logre conseguir con el modelo dado la disparidad de las imágenes con las que trabajaré.

# RIESGOS PRINCIPALES

Falta de tiempo es el principal factor que me encontraré, iré modularizando el proyecto y las mejoras que tenía pensadas se quedarán para el “por si acaso”.

La falta de recursos técnicos es irresoluble dado que no puedo permitirme pagar la computación necesaria para los que tenia pensado entrenar inicialmente.

Mala calidad o desbalance excesivo en los dataset, se intentara corregir con Cross-Entropy y técnicas de Data-Augmentation.

# REPARTO DE ROLES Y RESPONSABILIDADES

| Rol | Responsabilidad | Tareas | Encargado |
|---|---|---|---|
| Ingeniero de datos | Adquisición, procesamiento y estructuración del datset. | Notebook EDA y pipeline de lectura DICOM. | Por asignar. |
| Machine Learning | Diseño de la arquitectura del DL y entrenamiento. | Adaptación de DenseNet-121 (tranfer learning) fine tuning, metricas y Grad-CAM. | por asignar. |
| Platform | Backend, servicios o container si se requiere. | Implementación de API REST, controles de acceso y configuración de entorno reproducible. | por asignar. |
| Interfaz y métricas | Experiencia de usuario, trazabilidad y KPIs | Interfaz web con visor de control y tablas de auditoria. | por asignar. |

# Repositorio Git actual (de carácter temporal)

https://github.com/tetecohete11/RadioTriaje-AI

# PRÓXIMOS PASOS ( a partir del dia 27 de octubre en mi caso)

- Creación del repositorio en Github definitivo dadas las circunstancias actuales.
- Adquisición y selección de los datos finales.
- Preprocesamiento de los datos escogidos (EDA) con creación del notebook correspondiente.
- Comienzo del entrenamiento del modelo.
- Documentación continua de los pasos seguidos.

# ACUERDO DE TRABAJO:

No ha existido respuesta a la comunicación por el canal oficial. a fecha de 20-09-2026; por lo tanto no existe canal oficial de comunicación más allá del de la institución . Obviamente no hay acuerdo de trabajo.

A pesar de todo sigo abierto a nuevas propuestas e ideas para este proyecto u otro que quieran hacer

Mi disponibilidad es a partir del día 27 de Octubre de 18 a 22 horas los 7 días de la semana.
