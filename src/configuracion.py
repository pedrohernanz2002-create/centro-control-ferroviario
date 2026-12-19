"""Configuración del proyecto, en un único sitio.

Los valores se cambian sin tocar el código: con variables de entorno o con un
archivo .env en la carpeta del proyecto (la plantilla es .env.example).
Si no se define nada, se usan los valores por defecto de este archivo.
No hay secretos: Ollama funciona en local y la API de RadarDeTrenes no pide clave.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Carpeta del proyecto: así las rutas no dependen de desde dónde se lance el programa
RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")


def leer_entero(nombre, defecto):
    """Lee una variable de entorno numérica; si no es un número, avisa al arrancar."""
    valor = os.getenv(nombre, str(defecto))
    try:
        return int(valor)
    except ValueError:
        raise ValueError(f"{nombre} debe ser un número entero y vale {valor!r}") from None


# Ollama (modelos en local)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODELO_LLM = os.getenv("MODELO_LLM", "llama3.2:3b")
MODELO_EMBEDDINGS = os.getenv("MODELO_EMBEDDINGS", "bge-m3")
NUM_GPU = leer_entero("NUM_GPU", 0)  # 0 = solo CPU (con la GPU, Ollama fallaba)
NUM_CTX = leer_entero("NUM_CTX", 4096)  # ventana de contexto del agente

# Rutas, relativas a la carpeta del proyecto
RUTA_CHROMA = str(RAIZ / os.getenv("RUTA_CHROMA", "chroma_db"))
CARPETA_DOCS = RAIZ / os.getenv("CARPETA_DOCS", "docs")
CARPETA_CAPTURAS = RAIZ / os.getenv("CARPETA_CAPTURAS", "data/raw")
RUTA_ESTACIONES = RAIZ / os.getenv("RUTA_ESTACIONES", "data/processed/estaciones_limpio.csv")

# Datos en directo
URL_FLOTA = os.getenv("URL_FLOTA", "https://radardetrenes.com/api/v1/fleet")
SEGUNDOS_CACHE = leer_entero("SEGUNDOS_CACHE", 60)  # la API admite 10 peticiones por minuto
