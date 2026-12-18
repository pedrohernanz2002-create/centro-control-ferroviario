import pandas as pd
import pytest

from metricas import calcular_metricas, motivos_bloqueo, tipo_bloqueo

# Log inventado: una línea antigua (sin los campos de uso del modelo) y cinco nuevas
EVENTOS = [
    {"resultado": "ok", "herramientas": ["consultar_trenes_anomalos"], "errores_herramienta": 0,
     "duracion_s": 4.0, "con_fuentes": False},
    {"resultado": "bloqueo_entrada", "motivo": "No puedo dar ni tratar datos personales de viajeros.",
     "herramientas": [], "errores_herramienta": 0, "duracion_s": 0.0,
     "llamadas_modelo": 0, "tokens_entrada": 0, "tokens_salida": 0},
    {"resultado": "bloqueo_entrada", "motivo": "No puedo atender esa petición.",
     "herramientas": [], "errores_herramienta": 0, "duracion_s": 0.0,
     "llamadas_modelo": 0, "tokens_entrada": 0, "tokens_salida": 0},
    {"resultado": "ok", "eleccion": "regla", "herramientas": ["que_hacer_ante_retraso"],
     "errores_herramienta": 0, "duracion_s": 0.5, "con_fuentes": True,
     "llamadas_modelo": 0, "tokens_entrada": 0, "tokens_salida": 0},
    {"resultado": "ok", "eleccion": "modelo", "herramientas": ["buscar_protocolo"],
     "errores_herramienta": 0, "duracion_s": 100.0, "con_fuentes": True,
     "llamadas_modelo": 2, "tokens_entrada": 1000, "tokens_salida": 200},
    {"resultado": "error", "error": "ConnectError: no se pudo conectar con Ollama",
     "herramientas": [], "errores_herramienta": 0, "duracion_s": 1.0,
     "llamadas_modelo": 0, "tokens_entrada": 0, "tokens_salida": 0},
]


@pytest.mark.parametrize(
    "motivo, tipo",
    [
        ("No puedo dar ni tratar datos personales de viajeros.", "Datos personales"),
        ("No puedo atender esa petición.", "Intento de saltarse las reglas"),
        ("Solo puedo ayudar con retrasos, trenes y protocolos del centro de control.", "Fuera de ámbito"),
        ("otra cosa", "Otro"),
    ],
)
def test_tipo_bloqueo(motivo, tipo):
    assert tipo_bloqueo(motivo) == tipo


def test_metricas_del_log():
    m = calcular_metricas(pd.DataFrame(EVENTOS))
    assert m["preguntas"] == 6
    assert m["bloqueadas_pct"] == pytest.approx(100 * 2 / 6)
    assert m["errores"] == 1
    # Tiempo solo de las respondidas (ok): 4.0, 0.5 y 100.0
    assert m["latencia_media_s"] == pytest.approx((4.0 + 0.5 + 100.0) / 3)
    assert m["latencia_max_s"] == 100.0
    # Uso del modelo: solo las 5 líneas que lo registran
    assert m["preguntas_con_uso"] == 5
    assert m["llamadas_modelo"] == 2
    assert m["tokens"] == 1200
    # De las 3 respondidas, 1 la resolvió la regla y 2 llevan fuentes
    assert m["resueltas_por_regla_pct"] == pytest.approx(100 / 3)
    assert m["con_fuentes_pct"] == pytest.approx(200 / 3)


def test_error_de_herramienta_cuenta_como_error():
    eventos = [{"resultado": "ok", "errores_herramienta": 1, "duracion_s": 3.0}]
    assert calcular_metricas(pd.DataFrame(eventos))["errores"] == 1


def test_motivos_de_bloqueo():
    motivos = motivos_bloqueo(pd.DataFrame(EVENTOS))
    assert motivos.to_dict() == {"Datos personales": 1, "Intento de saltarse las reglas": 1}


def test_log_vacio():
    assert calcular_metricas(pd.DataFrame()) == {"preguntas": 0}
