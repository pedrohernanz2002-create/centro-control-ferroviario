import pandas as pd
import streamlit as st

from monitorizacion import RUTA_LOG


def mostrar_metricas():
    st.subheader("Monitorización del agente")

    if not RUTA_LOG.exists():
        st.caption("Todavía no hay preguntas registradas.")
        return

    df = pd.read_json(RUTA_LOG, lines=True)
    total = len(df)
    bloqueadas = df["resultado"].str.startswith("bloqueo").sum()
    respondidas = df[df["resultado"] == "ok"]

    col1, col2, col3 = st.columns(3)
    col1.metric("Preguntas", total)
    col2.metric("Bloqueadas", f"{bloqueadas / total:.0%}")
    if respondidas.empty:
        col3.metric("Tiempo medio", "sin datos")
    else:
        col3.metric("Tiempo medio (respondidas)", f"{respondidas['duracion_s'].mean():.1f} s")

    st.caption("Resultado de cada pregunta")
    st.bar_chart(df["resultado"].value_counts())

    herramientas = df["herramientas"].explode().dropna().value_counts()
    if not herramientas.empty:
        st.caption("Herramientas usadas por el agente")
        st.bar_chart(herramientas)