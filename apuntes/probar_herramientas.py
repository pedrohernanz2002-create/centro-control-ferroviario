import sys
sys.path.append("src")

from herramientas import consultar_trenes_anomalos, clasificar_retraso

print(consultar_trenes_anomalos.invoke({}))
print(clasificar_retraso.invoke({"minutos": 75}))