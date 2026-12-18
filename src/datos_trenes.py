import time
from datetime import datetime

import pandas as pd
import requests

import configuracion

URL = configuracion.URL_FLOTA
SEGUNDOS_CACHE = configuracion.SEGUNDOS_CACHE

# Memoria compartida por todo el programa (panel y agente)
_cache = {"momento": None, "df": None}


def obtener_flota():
    """Devuelve la flota en directo. Reutiliza la última descarga si es reciente
    (menos de SEGUNDOS_CACHE segundos; 60 por defecto)."""
    ahora = time.time()
    if _cache["df"] is not None and ahora - _cache["momento"] < SEGUNDOS_CACHE:
        return _cache["df"].copy()

    respuesta = requests.get(URL, params={"type": "ld"}, timeout=10)
    respuesta.raise_for_status()
    df = pd.DataFrame(respuesta.json()["trains"])

    _cache["momento"] = ahora
    _cache["df"] = df
    return df.copy()


def edad_datos_s():
    """Segundos desde la última descarga (0 si aún no hay ninguna)."""
    if _cache["momento"] is None:
        return 0
    return time.time() - _cache["momento"]


def guardar_captura(df):
    """Guarda la flota en la carpeta de capturas (data/raw por defecto)."""
    ahora = datetime.now().strftime("%Y-%m-%d_%H-%M")
    ruta = configuracion.CARPETA_CAPTURAS / f"flota_{ahora}.csv"
    df.to_csv(ruta, index=False)
    return str(ruta)