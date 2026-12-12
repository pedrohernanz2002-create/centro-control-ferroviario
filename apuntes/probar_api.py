#Llamada al servidor
import requests

url = "https://radardetrenes.com/api/v1/fleet"
respuesta = requests.get(url, params={"type": "ld"}, timeout=10) #El ld es para obtener solo los trenes de larga distancia
print(respuesta.status_code) 
#Apertura del paquete
datos = respuesta.json()
print(datos["count"])
print(datos["trains"][0])
#Pasar a tabala los datos mas significativos
import pandas as pd

df = pd.DataFrame(datos["trains"])
print(df.shape)
print(df[["trainCode", "originName", "destinationName", "delayMinutes"]].head())
print(df.sort_values("delayMinutes", ascending=False)[["trainCode", "originName", "destinationName", "delayMinutes"]].head()) #Trenes con mayor retraso

#Calculo de trenes con mas de 15 minutos de retraso (retraso significativo)
retrasados = df[df["delayMinutes"] > 15]
print(len(retrasados))
print (round((len(retrasados)/datos["count"])*100, 1)) #porcentaje de trenes con mas de 15 minutos de retraso

