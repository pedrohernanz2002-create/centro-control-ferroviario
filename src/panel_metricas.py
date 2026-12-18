import pandas as pd
import streamlit as st

from monitorizacion import RUTA_LOG
from metricas import calcular_metricas, motivos_bloqueo


def _cifra(valor, formato):
    """Texto de una métrica, o «sin datos» si no se puede calcular."""
    return "sin datos" if valor is None else formato.format(valor)


def mostrar_metricas():
    st.subheader("Monitorización del agente")

    if not RUTA_LOG.exists():
        st.caption("Todavía no hay preguntas registradas.")
        return

    df = pd.read_json(RUTA_LOG, lines=True)
    m = calcular_metricas(df)
    if m["preguntas"] == 0:
        st.caption("Todavía no hay preguntas registradas.")
        return

    # Peticiones, latencia y errores
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Preguntas", m["preguntas"])
    c2.metric("Bloqueadas", f"{m['bloqueadas_pct']:.0f} %")
    c3.metric("Con error", m["errores"])
    c4.metric("Tiempo medio (respondidas)", _cifra(m["latencia_media_s"], "{:.1f} s"))

    # Uso del modelo
    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Tiempo máximo (respondidas)", _cifra(m["latencia_max_s"], "{:.1f} s"))
    c6.metric("Llamadas al modelo", m["llamadas_modelo"])
    c7.metric("Tokens del modelo", m["tokens"])
    c8.metric("Resueltas por regla", _cifra(m["resueltas_por_regla_pct"], "{:.0f} %"))
    st.caption(
        f"Llamadas y tokens: {m['preguntas_con_uso']} preguntas registradas desde que se mide "
        f"el uso del modelo. Respuestas con fuentes: {_cifra(m['con_fuentes_pct'], '{:.0f} %')}."
    )

    st.caption("Resultado de cada pregunta")
    st.bar_chart(df["resultado"].value_counts())

    motivos = motivos_bloqueo(df)
    if not motivos.empty:
        st.caption("Motivos de bloqueo")
        st.bar_chart(motivos)

    herramientas = df["herramientas"].explode().dropna().value_counts()
    if not herramientas.empty:
        st.caption("Herramientas usadas por el agente")
        st.bar_chart(herramientas)
