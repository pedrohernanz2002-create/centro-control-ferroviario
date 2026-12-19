import pandas as pd
import streamlit as st

from datos_trenes import obtener_flota, edad_datos_s
from analisis import (
    trenes_anomalos,
    limite_anomalo,
    nivel_gravedad,
    tabla_corredores,
    UMBRAL_GRAVE,
)
from agente import preguntar_agente
from estaciones import cargar_estaciones, dentro_de_espana
from panel_metricas import mostrar_metricas

COLORES = {"leve": "#1f77b4", "media": "#ff9800", "grave": "#d62728"}
NOMBRES_CORREDORES = {
    "corredor": "Corredor",
    "trenes": "Trenes anómalos",
    "peor_retraso": "Peor retraso (min)",
    "gravedad": "Gravedad",
    "detalle": "Trenes (retraso)",
}

st.set_page_config(page_title="Centro de control ferroviario", layout="wide")

st.title("Centro de control ferroviario")
st.caption("Datos: Renfe, ADIF y RadarDeTrenes")

df = obtener_flota()
limite = limite_anomalo(df["delayMinutes"])
anomalos = trenes_anomalos(df).sort_values("delayMinutes", ascending=False)

col1, col2, col3 = st.columns(3)
col1.metric("Trenes en circulación", len(df))
col2.metric("Con retraso anómalo", len(anomalos))
col3.metric("Límite de anomalía (min)", round(limite, 1))

st.caption("Calidad del dato")
d1, d2, d3 = st.columns(3)
desactualizados = int(df["stale"].fillna(False).astype(bool).sum())
sin_coordenadas = int(df[["latitude", "longitude"]].isna().any(axis=1).sum())
d1.metric("Posición desactualizada", desactualizados)
d2.metric("Sin coordenadas", sin_coordenadas)
d3.metric("Datos descargados hace (s)", round(edad_datos_s()))

st.subheader("Alertas")
graves = anomalos[anomalos["delayMinutes"] >= UMBRAL_GRAVE]
if graves.empty:
    st.success("No hay retrasos graves.")
else:
    for _, tren in graves.iterrows():
        st.error(
            f"Tren {tren['trainCode']} ({tren['originName']} → {tren['destinationName']}): "
            f"{tren['delayMinutes']} min, gravedad {nivel_gravedad(tren['delayMinutes'])}"
        )

st.subheader("Incidencias que afectan a varios servicios")
corredores = tabla_corredores(df)
if corredores.empty:
    st.success("No hay corredores con varios trenes con retraso anómalo.")
else:
    st.warning(
        f"Corredores con varios trenes con retraso anómalo: {len(corredores)}. "
        "Posible incidencia que afecta a varios servicios."
    )
    st.dataframe(corredores.rename(columns=NOMBRES_CORREDORES), hide_index=True)
st.caption("Corredor: trenes con los mismos dos extremos (origen y destino), en cualquier sentido.")

st.subheader("Trenes con retraso anómalo")
columnas = ["trainCode", "originName", "destinationName", "delayMinutes", "nextStationName"]
st.dataframe(anomalos[columnas], hide_index=True)

st.subheader("Mapa de trenes y estaciones")
posiciones = df.dropna(subset=["latitude", "longitude"])
# Solo los trenes dentro de España (rectángulo aproximado) para que el mapa no se aleje
en_espana = posiciones[dentro_de_espana(posiciones["latitude"], posiciones["longitude"])].copy()
en_espana["color"] = en_espana["delayMinutes"].fillna(0).map(
    lambda minutos: COLORES[nivel_gravedad(minutos)]
)
en_espana["size"] = 5000
estaciones = cargar_estaciones()
# Las estaciones primero, para que los trenes se pinten encima
capas = pd.concat(
    [estaciones[["latitude", "longitude", "color", "size"]],
     en_espana[["latitude", "longitude", "color", "size"]]],
    ignore_index=True,
)
st.map(capas, latitude="latitude", longitude="longitude", color="color", size="size", zoom=5)
st.caption(
    f"Gris: estaciones ({len(estaciones)}). Trenes: azul, leve (menos de 30 min) · "
    f"naranja, media (30-59) · rojo, grave (60 o más). "
    f"Trenes fuera del mapa: {len(df) - len(en_espana)}."
)

st.subheader("Pregunta al asistente")
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for mensaje in st.session_state.mensajes:
    with st.chat_message(mensaje["rol"]):
        st.write(mensaje["texto"])

pregunta = st.chat_input("Escribe tu pregunta sobre trenes, retrasos o protocolos")
if pregunta:
    with st.chat_message("user"):
        st.write(pregunta)
    with st.chat_message("assistant"):
        with st.spinner("Consultando..."):
            respuesta = preguntar_agente(pregunta)
        st.write(respuesta)
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta})
    st.session_state.mensajes.append({"rol": "assistant", "texto": respuesta})

mostrar_metricas()