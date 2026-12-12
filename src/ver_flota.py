from datos_trenes import obtener_flota
from analisis import limite_anomalo , trenes_anomalos
from datos_trenes import obtener_flota, guardar_captura

df = obtener_flota() 
print(guardar_captura(df))
limite = limite_anomalo(df["delayMinutes"])
print(limite)
anomalos = trenes_anomalos(df) #De analisis.py
print(len(anomalos))
print(anomalos[["trainCode", "originName", "destinationName", "delayMinutes"]])