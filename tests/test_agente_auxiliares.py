import pytest

from agente import _es_negativa, _con_fuentes, MARCA_FUENTES


@pytest.mark.parametrize("texto", [
    "No tengo información sobre el protocolo.",
    "Lo siento, no puedo ayudarte con eso.",
    "NO TENGO INFORMACIÓN sobre niveles",
])
def test_detecta_las_negativas(texto):
    assert _es_negativa(texto)


@pytest.mark.parametrize("texto", [
    "Un retraso de 10 minutos tiene gravedad leve.",
    "Debes avisar a la persona responsable del turno.",
])
def test_no_confunde_una_respuesta_normal_con_una_negativa(texto):
    assert not _es_negativa(texto)


def test_sin_marca_de_fuentes_el_texto_no_cambia():
    texto = "Un retraso de 30 minutos tiene gravedad media."
    assert _con_fuentes(texto) == texto


def test_una_negativa_pierde_las_fuentes():
    texto = f"No tengo información sobre el protocolo.\n\n{MARCA_FUENTES}\n- Documento A"
    resultado = _con_fuentes(texto)
    assert MARCA_FUENTES not in resultado
    assert resultado == "No tengo información sobre el protocolo."


def test_una_respuesta_normal_deja_linea_en_blanco_antes_de_las_fuentes():
    texto = f"Comprueba que el dato es reciente.\n\n{MARCA_FUENTES}\n- Documento A\n- Documento B"
    esperado = f"Comprueba que el dato es reciente.\n\n{MARCA_FUENTES}\n\n- Documento A\n- Documento B"
    assert _con_fuentes(texto) == esperado