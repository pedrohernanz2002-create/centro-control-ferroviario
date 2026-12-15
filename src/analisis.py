UMBRAL_MEDIA = 30
UMBRAL_GRAVE = 60


def limite_anomalo(retrasos):
    q1 = retrasos.quantile(0.25)
    q3 = retrasos.quantile(0.75)
    iqr = q3 - q1
    return q3 + 1.5 * iqr


def trenes_anomalos(df):
    limite = limite_anomalo(df["delayMinutes"])
    return df[df["delayMinutes"] > limite]


def nivel_gravedad(minutos):
    if minutos >= UMBRAL_GRAVE:
        return "grave"
    elif minutos >= UMBRAL_MEDIA:
        return "media"
    else:
        return "leve"


def resumen_anomalos(df, maximo=3):
    """Texto con los trenes de retraso anómalo, del mayor al menor, con su nivel."""
    limite = limite_anomalo(df["delayMinutes"])
    anomalos = trenes_anomalos(df).sort_values("delayMinutes", ascending=False)

    if anomalos.empty:
        return f"No hay trenes con retraso anómalo ahora mismo (límite: {limite} min)."

    peor = anomalos.iloc[0]
    texto = f"Hay {len(anomalos)} trenes con retraso anómalo (límite: {limite} min).\n"
    texto += (
        f"Niveles de gravedad: leve por debajo de {UMBRAL_MEDIA} min, "
        f"media de {UMBRAL_MEDIA} a {UMBRAL_GRAVE - 1} min, grave desde {UMBRAL_GRAVE} min.\n"
    )
    texto += (
        f"Mayor retraso: tren {peor['trainCode']} "
        f"({peor['originName']} -> {peor['destinationName']}), "
        f"{peor['delayMinutes']} min, gravedad {nivel_gravedad(peor['delayMinutes'])}.\n"
    )
    texto += f"Los {min(maximo, len(anomalos))} mayores retrasos:\n"
    for _, fila in anomalos.head(maximo).iterrows():
        texto += (
            f"- Tren {fila['trainCode']} ({fila['originName']} -> {fila['destinationName']}): "
            f"{fila['delayMinutes']} min, gravedad {nivel_gravedad(fila['delayMinutes'])}\n"
        )
    return texto