import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("data/processed/estaciones_limpio.csv", dtype={"CODIGO": str, "CP": str})
print(df.head())
plt.scatter(df["LONGITUD"], df["LATITUD"], s=5)
plt.title("Estaciones de Renfe")
plt.xlabel("Longitud")
plt.ylabel("Latitud")
plt.savefig("outputs/mapa_estaciones.png", dpi = 150)
plt.show()
