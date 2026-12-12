import requests
import pandas as pd


def obtener_flota():
    url = "https://radardetrenes.com/api/v1/fleet"
    respuesta = requests.get(url, params={"type": "ld"}, timeout=10) 
    respuesta.raise_for_status()
    datos = respuesta.json()
    df = pd.DataFrame(datos["trains"])
    return df

from datetime import datetime

def guardar_captura(df):
    ahora = datetime.now().strftime("%Y-%m-%d_%H-%M")
    ruta = f"data/raw/flota_{ahora}.csv"
    df.to_csv(ruta, index=False)
    return ruta