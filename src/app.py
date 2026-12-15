import streamlit as st

from datos_trenes import obtener_flota
from analisis import trenes_anomalos, limite_anomalo, nivel_gravedad, UMBRAL_GRAVE
from agente import preguntar_agente
from panel_metricas import mostrar_metricas

st.set_page_config(page_title="Centro de control ferroviario", layout="wide")


@st.cache_data(ttl=60)
def cargar_flota():
    return obtener_flota()


st.title("Centro de control ferroviario")
st.caption("Datos: Renfe, ADIF y RadarDeTrenes")

df = cargar_flota()
limite = limite_anomalo(df["delayMinutes"])
anomalos = trenes_anomalos(df).sort_values("delayMinutes", ascending=False)

col1, col2, col3 = st.columns(3)
col1.metric("Trenes en circulación", len(df))
col2.metric("Con retraso anómalo", len(anomalos))
col3.metric("Límite de anomalía (min)", round(limite, 1))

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

st.subheader("Trenes con retraso anómalo")
columnas = ["trainCode", "originName", "destinationName", "delayMinutes", "nextStationName"]
st.dataframe(anomalos[columnas], hide_index=True)

st.subheader("Mapa de trenes")
posiciones = df.dropna(subset=["latitude", "longitude"])
st.map(posiciones, latitude="latitude", longitude="longitude")

st.subheader("Pregunta al asistente")
pregunta = st.chat_input("Escribe tu pregunta sobre trenes, retrasos o protocolos")
if pregunta:
    with st.chat_message("user"):
        st.write(pregunta)
    with st.chat_message("assistant"):
        with st.spinner("Consultando..."):
            respuesta = preguntar_agente(pregunta)
        st.write(respuesta)

mostrar_metricas()
