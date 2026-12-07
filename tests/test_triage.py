import pytest

from src.backend.triage import clasificar


@pytest.mark.parametrize("prob,esperado", [(0.95, "CRITICO"), (0.80, "CRITICO"), (0.79, "URGENTE"),
                                           (0.50, "URGENTE"), (0.49, "NORMAL"), (0.0, "NORMAL")])
def test_semaforo(prob, esperado):
    assert clasificar(prob).prioridad == esperado


def test_orden_critico_primero():
    assert clasificar(0.9).orden < clasificar(0.6).orden < clasificar(0.1).orden


def test_probabilidad_fuera_de_rango():
    with pytest.raises(ValueError):
        clasificar(1.5)


def test_umbrales_incoherentes():
    with pytest.raises(ValueError):
        clasificar(0.5, umbral_critico=0.4, umbral_urgente=0.6)
