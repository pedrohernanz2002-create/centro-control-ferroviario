"""Estaciones del CSV limpio de Renfe Data, preparadas para el mapa."""
import pandas as pd

import configuracion

# Rectángulo aproximado de España; lo usa también el mapa de trenes
LATITUD_MIN, LATITUD_MAX = 35, 45
LONGITUD_MIN, LONGITUD_MAX = -10, 5
# Gris claro y semitransparente (los dos últimos caracteres son la opacidad)
COLOR_ESTACION = "#b0b0b066"
TAMANO_ESTACION = 800


def dentro_de_espana(latitudes, longitudes):
    """Verdadero para cada punto dentro del rectángulo de España."""
    return latitudes.between(LATITUD_MIN, LATITUD_MAX) & longitudes.between(
        LONGITUD_MIN, LONGITUD_MAX
    )


def cargar_estaciones(ruta=None):
    """Devuelve las estaciones de España con las columnas que usa st.map."""
    df = pd.read_csv(ruta or configuracion.RUTA_ESTACIONES, dtype={"CODIGO": str, "CP": str})
    df = df.dropna(subset=["LATITUD", "LONGITUD"])
    df = df[dentro_de_espana(df["LATITUD"], df["LONGITUD"])]
    estaciones = df.rename(columns={"LATITUD": "latitude", "LONGITUD": "longitude"})
    estaciones = estaciones[["CODIGO", "DESCRIPCION", "latitude", "longitude"]].copy()
    estaciones["color"] = COLOR_ESTACION
    estaciones["size"] = TAMANO_ESTACION
    return estaciones.reset_index(drop=True)