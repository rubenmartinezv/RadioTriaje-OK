# RadioTriage-AI

> **Sistema de Priorización y Triaje Radiológico Torácico de Urgencias mediante Deep Learning Explicable (Grad-CAM) y Arquitectura Sanitaria Ligera**

---

##  Objetivo del Proyecto

El objetivo principal de **RadioTriage-AI** es diseñar, implementar y validar un sistema de soporte a la decisión clínica y triaje asistencial automatizado para los Servicios de Urgencias hospitalarios.

A través del análisis de radiografías de tórax (en estándar médico **DICOM** e imágenes digitales convencionales), el sistema:
1. Detecta y clasifica la probabilidad de patologías agudas de alto impacto (*Neumotórax, Derrame Pleural, Consolidación / Neumonía*).
2. Asigna un nivel de prioridad de triaje mediante un semáforo clínico ( Crítico,  Urgente,  Normal) para reordenar la lista de trabajo y reducir los tiempos de atención en casos potencialmente letales.
3. Proporciona explicabilidad visual mediante mapas térmicos de activación convolucional (**Grad-CAM**), permitiendo al personal médico verificar la región anatómica responsable de la sospecha diagnóstica.

---

##  Miembros del Equipo
* Profesor **José Miguel Ruíz Guevara**
* **Miguel Carlos Martín González**  
  * *Correo electrónico:* `tete11cohete@gmail.com`  
  * *Rol en el proyecto:En este momento y dada la falta de comunicación asumiré de momento todos los roles
    * Coordinación general y desarrollo modular de las áreas de **Data Engineering**, **Machine Learning**, **Platform Engineering** y **BI / Especialidad Clínica**.
* **Alejandro Quesada Martínez**
* **Jaime Blanco Carrasco**
* **Rubén Martínez Vizcaino**
---

##  Organización del Repositorio y Metodología

El proyecto se desarrollará a lo largo del semestre conforme a los cuatro núcleos formativos del módulo:
* **Fase 0 (NF1):** Presentación y viabilidad del proyecto *(Septiembre 2026)*.
* **Fase 1 (NF2):** Documentación técnica, diseño de arquitectura y preprocesamiento de datos *(Octubre 2026)*.
* **Fase 2 (NF3):** Pipeline de entrenamiento supervisado (Transfer Learning) y producto funcional *(Noviembre 2026)*.
* **Fase 3 (NF4):** Despliegue, contenedorización y defensa académica *(Diciembre 2026)*.

### Estructura de Directorios

```text
RadioTriage-AI/
├── docs/             # Documentación técnica, memorias y entregables de cada fase
├── src/              # Código fuente modular (ingesta, modelos, explicabilidad, API)
├── data/             # Directorio para muestras de datos y validación (.gitkeep)
├── environment/      # Definición de dependencias y entornos reproducibles
├── README.md         # Descripción general y guía del repositorio
└── .gitignore        # Exclusión de datos pesados, binarios y entornos virtuales
```

### Reglas de Trabajo Colaborativo y Control de Versiones

1. **Gestión de ramas:** La rama principal `main` contendrá exclusivamente versiones estables y validadas de los entregables. Los desarrollos se realizarán en ramas funcionales (`feature/`, `docs/`, `data/`).
2. **Trazabilidad mediante Issues y Pull Requests:** Toda incorporación de código o documentación estará respaldada por un *Issue* previo y se integrará mediante *Pull Request (PR)* con registro de decisiones técnicas.
3. **Reproducibilidad:** Las dependencias del proyecto se declaran de forma estricta en el directorio `environment/`.
