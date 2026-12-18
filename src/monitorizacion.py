import json
from datetime import datetime
from pathlib import Path

from langchain_core.callbacks import BaseCallbackHandler

# Ruta fija respecto al proyecto, no a la carpeta desde la que se lanza el programa
RUTA_LOG = Path(__file__).resolve().parent.parent / "logs" / "agente.jsonl"


def registrar(evento):
    """Añade un evento (diccionario) como una línea JSON al archivo de logs."""
    RUTA_LOG.parent.mkdir(exist_ok=True)
    evento["momento"] = datetime.now().isoformat(timespec="seconds")
    with open(RUTA_LOG, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(evento, ensure_ascii=False) + "\n")


class ContadorModelo(BaseCallbackHandler):
    """Cuenta las llamadas al modelo y los tokens de una pregunta.

    LangChain avisa a este objeto cada vez que termina una llamada al modelo
    (on_llm_end), también la que hace el RAG dentro de buscar_protocolo, siempre
    que se pase en la configuración: config={"callbacks": [contador]}.
    """

    def __init__(self):
        self.llamadas = 0
        self.tokens_entrada = 0
        self.tokens_salida = 0

    def on_llm_end(self, response, **kwargs):
        self.llamadas += 1
        for generaciones in response.generations:
            for generacion in generaciones:
                mensaje = getattr(generacion, "message", None)
                uso = getattr(mensaje, "usage_metadata", None) or {}
                self.tokens_entrada += uso.get("input_tokens") or 0
                self.tokens_salida += uso.get("output_tokens") or 0

    def como_evento(self):
        """Los contadores con el nombre de los campos del log."""
        return {
            "llamadas_modelo": self.llamadas,
            "tokens_entrada": self.tokens_entrada,
            "tokens_salida": self.tokens_salida,
        }
