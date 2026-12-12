import requests
import pandas as pd

def obtener_flota():
    url = "https://radardetrenes.com/api/v1/fleet"
    respuesta = requests.get(url, params={"type": "ld"}, timeout=10) 
    respuesta.raise_for_status()
    datos = respuesta.json()
    df = pd.DataFrame(datos["trains"])
    return df
