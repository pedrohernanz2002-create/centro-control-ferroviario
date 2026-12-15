import json
from datetime import datetime
from pathlib import Path

RUTA_LOG = Path("logs/agente.jsonl")


def registrar(evento):
    """Añade un evento (diccionario) como una línea JSON al archivo de logs."""
    RUTA_LOG.parent.mkdir(exist_ok=True)
    evento["momento"] = datetime.now().isoformat(timespec="seconds")
    with open(RUTA_LOG, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(evento, ensure_ascii=False) + "\n")