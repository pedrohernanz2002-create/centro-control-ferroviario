"""Métricas del agente calculadas a partir del log.

No usa Streamlit, así se puede probar con pytest; panel_metricas.py solo las dibuja.
Las líneas antiguas del log no tienen los campos nuevos (llamadas, tokens, eleccion):
se tratan como vacías y las cifras de uso del modelo solo cuentan las que sí los tienen.
"""
import pandas as pd


def _columna(df, nombre, defecto):
    """La columna con los vacíos rellenos; si no existe, una columna con el valor por defecto."""
    if nombre in df.columns:
        return df[nombre].where(df[nombre].notna(), defecto)
    return pd.Series([defecto] * len(df), index=df.index, dtype=object)


def tipo_bloqueo(motivo):
    """Nombre corto del motivo de un bloqueo de entrada, a partir del mensaje del guardrail."""
    texto = str(motivo).lower()
    if "datos personales" in texto:
        return "Datos personales"
    if "no puedo atender" in texto:
        return "Intento de saltarse las reglas"
    if "solo puedo ayudar" in texto:
        return "Fuera de ámbito"
    return "Otro"


def calcular_metricas(df):
    """Diccionario con las métricas del sistema; los porcentajes van de 0 a 100."""
    total = len(df)
    if total == 0:
        return {"preguntas": 0}

    resultado = _columna(df, "resultado", "").astype(str)
    ok = resultado == "ok"
    duracion = pd.to_numeric(_columna(df, "duracion_s", 0), errors="coerce").fillna(0)
    errores_herramienta = pd.to_numeric(_columna(df, "errores_herramienta", 0), errors="coerce").fillna(0)
    eleccion = _columna(df, "eleccion", "").astype(str)
    con_fuentes = _columna(df, "con_fuentes", False).astype(bool)

    if "llamadas_modelo" in df.columns:
        con_uso = df["llamadas_modelo"].notna()
    else:
        con_uso = pd.Series(False, index=df.index)
    llamadas = pd.to_numeric(_columna(df, "llamadas_modelo", 0), errors="coerce").fillna(0)
    tokens = (
        pd.to_numeric(_columna(df, "tokens_entrada", 0), errors="coerce").fillna(0)
        + pd.to_numeric(_columna(df, "tokens_salida", 0), errors="coerce").fillna(0)
    )

    return {
        "preguntas": total,
        "bloqueadas_pct": resultado.str.startswith("bloqueo").mean() * 100,
        "errores": int(((resultado == "error") | (errores_herramienta > 0)).sum()),
        "latencia_media_s": float(duracion[ok].mean()) if ok.any() else None,
        "latencia_max_s": float(duracion[ok].max()) if ok.any() else None,
        "preguntas_con_uso": int(con_uso.sum()),
        "llamadas_modelo": int(llamadas[con_uso].sum()),
        "tokens": int(tokens[con_uso].sum()),
        "resueltas_por_regla_pct": (eleccion[ok] == "regla").mean() * 100 if ok.any() else None,
        "con_fuentes_pct": con_fuentes[ok].mean() * 100 if ok.any() else None,
    }


def motivos_bloqueo(df):
    """Cuántos bloqueos de entrada hay de cada tipo."""
    if "motivo" not in df.columns:
        return pd.Series(dtype=int)
    bloqueadas = df[_columna(df, "resultado", "") == "bloqueo_entrada"]
    return bloqueadas["motivo"].map(tipo_bloqueo).value_counts()
