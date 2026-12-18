import json

from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, LLMResult

import monitorizacion
from monitorizacion import ContadorModelo, registrar


def resultado_modelo(entrada=None, salida=None):
    """Lo que LangChain pasa al contador al terminar una llamada al modelo."""
    uso = None
    if entrada is not None:
        uso = {"input_tokens": entrada, "output_tokens": salida, "total_tokens": entrada + salida}
    mensaje = AIMessage(content="respuesta", usage_metadata=uso)
    return LLMResult(generations=[[ChatGeneration(message=mensaje)]])


def test_contador_suma_llamadas_y_tokens():
    contador = ContadorModelo()
    contador.on_llm_end(resultado_modelo(100, 20))
    contador.on_llm_end(resultado_modelo(900, 180))
    assert contador.como_evento() == {"llamadas_modelo": 2, "tokens_entrada": 1000, "tokens_salida": 200}


def test_contador_sin_tokens_cuenta_la_llamada():
    contador = ContadorModelo()
    contador.on_llm_end(resultado_modelo())
    assert contador.como_evento() == {"llamadas_modelo": 1, "tokens_entrada": 0, "tokens_salida": 0}


def test_registrar_escribe_una_linea_json(tmp_path, monkeypatch):
    ruta = tmp_path / "logs" / "prueba.jsonl"
    monkeypatch.setattr(monitorizacion, "RUTA_LOG", ruta)
    registrar({"pregunta": "¿Qué trenes van con retraso?", "resultado": "ok"})
    evento = json.loads(ruta.read_text(encoding="utf-8").strip())
    assert evento["pregunta"] == "¿Qué trenes van con retraso?"
    assert "momento" in evento
