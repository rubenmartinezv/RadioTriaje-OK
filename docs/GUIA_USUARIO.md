# Guía de usuario · RadioTriaje-AI

Para el médico de Urgencias o el radiólogo que usa la aplicación.

## 1. Entrar
Abre **http://localhost:8000** (o la dirección que te indique el servicio de informática). Arriba a la derecha debe aparecer **"Modelo activo"** en verde. Si pone "Modelo no cargado", avisa a soporte.

## 2. Analizar una radiografía
1. En **"1. Analizar radiografía"**, pulsa *Seleccionar archivo* y elige la imagen (PNG, JPG o DICOM, máx. 20 MB).
2. Opcional: escribe una **referencia del paciente** (seudónimo, p. ej. `URG-0042`). **No escribas nombres ni datos personales**: el sistema solo admite letras, números, guiones y guion bajo.
3. Pulsa **Analizar**. En 1-2 segundos aparece el resultado.

## 3. Interpretar el resultado
- **Semáforo**:
  - 🔴 **Crítico** (probabilidad ≥ 80 %): revisar con prioridad.
  - 🟠 **Urgente** (50–80 %): revisión preferente.
  - 🟢 **Normal** (< 50 %): sin hallazgos prioritarios según el modelo.
- **Probabilidad de neumonía**: la estimación del modelo.
- **Mapa Grad-CAM**: en rojo, las zonas de la imagen que más han influido en la predicción. Sirve para comprobar si el modelo "mira" el pulmón y no otras cosas (marcas, cables, bordes).

> El resultado es orientativo. **No sustituye la lectura del radiólogo.**

## 4. Revisar y cerrar el caso
- **Confirmar hallazgo** o **Descartar hallazgo**: registra tu decisión (con comentario opcional). El caso deja de estar pendiente.
- **Descargar preinforme PDF**: documento con los datos del análisis, las imágenes y tu revisión.

## 5. Lista de trabajo e indicadores
- La **lista de trabajo** ordena los estudios: primero los críticos, después los urgentes y por último los normales, y dentro de cada grupo los más antiguos primero. Marca *Solo pendientes* para ver lo que falta por revisar.
- Los **indicadores** de arriba muestran el total de estudios, cuántos hay de cada prioridad, los pendientes, el tiempo medio de análisis y la **concordancia médico-modelo** (el % de revisiones en las que el médico coincide con el modelo).

## Problemas frecuentes
| Mensaje | Qué hacer |
|---|---|
| "Formato no admitido" | Usa PNG, JPG o DICOM |
| "Imagen demasiado pequeña" | La imagen debe medir al menos 64×64 píxeles |
| "El fichero supera 20 MB" | Exporta la imagen con menor resolución |
| "DICOM no válido o con compresión no soportada" | Exporta el estudio como DICOM sin comprimir o como PNG |
| "Modelo no disponible" | Avisa a soporte: falta el fichero del modelo |
