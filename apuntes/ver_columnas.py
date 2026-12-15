import sys
sys.path.append("src")

from datos_trenes import obtener_flota

df = obtener_flota()
print(list(df.columns))