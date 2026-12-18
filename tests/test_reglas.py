import pytest

from reglas import minutos_para_protocolo


@pytest.mark.parametrize(
    "pregunta, minutos",
    [
        ("¿Qué debo hacer si un tren lleva 40 minutos de retraso?", 40),
        ("que hago si un tren lleva mas de 40 minutos de retraso?", 40),
        ("Qué pasa cuando un tren lleva 40 minutos, qué protocolos hay que seguir", 40),
        ("¿Cómo actúo ante 45 minutos de retraso?", 45),
        ("¿A quién aviso si hay 70 minutos de retraso?", 70),
        ("Un tren acumula 65 minutos de retraso, ¿cuál es el protocolo?", 65),
        ("¿Qué hago con 20 min de retraso?", 20),
    ],
)
def test_pide_como_actuar_con_minutos(pregunta, minutos):
    assert minutos_para_protocolo(pregunta) == minutos


@pytest.mark.parametrize(
    "pregunta",
    [
        "¿Qué nivel de gravedad tiene un retraso de 75 minutos?",
        "¿Es grave un retraso de 35 minutos?",
        "¿Qué derechos tiene un viajero si su tren lleva 60 minutos de retraso?",
        "¿Cómo pido el reembolso si el retraso es de 90 minutos? ¿Qué hago?",
        "¿Qué trenes llevan más de 30 minutos de retraso?",
        "¿Qué hago si un tren lleva 1 hora y 10 minutos de retraso?",
        "¿Qué hago con retrasos entre 30 y 40 minutos?",
        "¿Qué hago si un tren va con retraso?",
        "¿Qué protocolo sigo con el tren 15916?",
        "Un tren lleva 40 minutos y otro 50 minutos, ¿qué hago?",
        "¿Qué hago si el retraso es de 40,5 minutos?",
    ],
)
def test_no_decide_si_no_esta_claro(pregunta):
    assert minutos_para_protocolo(pregunta) is None