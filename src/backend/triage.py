"""Semáforo de triaje: convierte la probabilidad del modelo en una prioridad."""

from dataclasses import dataclass

# Orden en la lista de trabajo: primero los críticos.
ORDEN = {"CRITICO": 1, "URGENTE": 2, "NORMAL": 3}

DESCRIPCION = {
    "CRITICO": "Probabilidad alta de neumonía. Revisar con prioridad.",
    "URGENTE": "Hallazgo posible. Revisión preferente.",
    "NORMAL": "Sin hallazgos prioritarios según el modelo.",
}


@dataclass(frozen=True)
class Triaje:
    prioridad: str
    orden: int
    descripcion: str


def clasificar(prob_neumonia: float, umbral_critico: float = 0.80, umbral_urgente: float = 0.50) -> Triaje:
    """Asigna la prioridad según dos umbrales configurables."""
    if not 0.0 <= prob_neumonia <= 1.0:
        raise ValueError("La probabilidad debe estar entre 0 y 1")
    if umbral_urgente > umbral_critico:
        raise ValueError("El umbral urgente no puede ser mayor que el crítico")

    if prob_neumonia >= umbral_critico:
        prioridad = "CRITICO"
    elif prob_neumonia >= umbral_urgente:
        prioridad = "URGENTE"
    else:
        prioridad = "NORMAL"
    return Triaje(prioridad, ORDEN[prioridad], DESCRIPCION[prioridad])
