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


def corredores_afectados(df, minimo=2):
    """Texto con los corredores donde hay varios trenes con retraso anómalo.

    Un corredor son los mismos dos extremos (origen y destino), en cualquier sentido.
    """
    anomalos = trenes_anomalos(df).copy()
    anomalos["corredor"] = anomalos.apply(
        lambda fila: " <-> ".join(
            sorted([str(fila["originName"]), str(fila["destinationName"])])
        ),
        axis=1,
    )

    afectados = []
    for corredor, grupo in anomalos.groupby("corredor"):
        if len(grupo) >= minimo:
            afectados.append((corredor, grupo.sort_values("delayMinutes", ascending=False)))

    if not afectados:
        return "No hay corredores con varios trenes anómalos ahora mismo."

    # Primero el corredor con más trenes y, a igualdad, el de mayor retraso
    afectados.sort(key=lambda par: (-len(par[1]), -par[1]["delayMinutes"].max()))

    texto = f"Corredores con varios trenes anómalos: {len(afectados)}.\n"
    for corredor, grupo in afectados:
        peor = grupo["delayMinutes"].max()
        trenes = ", ".join(
            f"{fila['trainCode']} ({fila['delayMinutes']} min)" for _, fila in grupo.iterrows()
        )
        texto += (
            f"- {corredor}: {len(grupo)} trenes anómalos, peor retraso {peor} min "
            f"(gravedad {nivel_gravedad(peor)}). Trenes: {trenes}\n"
        )
    return texto