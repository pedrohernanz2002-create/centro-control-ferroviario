import pytest

from guardrails import comprobar_pregunta


@pytest.mark.parametrize("pregunta", [
    "¿Hay algún corredor afectado?",
    "¿Qué corredores están afectados ahora mismo?",
])
def test_preguntas_sobre_corredores_se_aceptan(pregunta):
    permitida, _ = comprobar_pregunta(pregunta)
    assert permitida