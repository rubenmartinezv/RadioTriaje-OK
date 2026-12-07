# Modelo entrenado

Aquí va `radiotriaje_densenet121.pt` (≈28 MB). No se guarda en git por su tamaño:
descárgalo de la sección **Releases** del repositorio (https://github.com/rubenmartinezv/RadioTriaje-OK/releases)
y cópialo en esta carpeta.

También se puede volver a generar con `src/training/RadioTriaje_Entrenamiento_Colab.ipynb`.

El fichero contiene los pesos (`state_dict`), las clases (`NORMAL`, `PNEUMONIA`),
la versión y las métricas de test. Las métricas completas están en `docs/resultados/metrics.json`.
