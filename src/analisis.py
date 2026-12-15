def limite_anomalo(retrasos):
    q1 = retrasos.quantile(0.25)
    q3 = retrasos.quantile(0.75)
    iqr = q3 - q1
    return q3 + 1.5 * iqr
def trenes_anomalos(df):
    limite = limite_anomalo(df["delayMinutes"]) 
    return df[df["delayMinutes"] > limite]  #Trenes con un retraso anomalo
def nivel_gravedad(minutos):
    if minutos >= 60:
        return "grave"
    elif minutos >= 30:
        return "media"
    else:
        return "leve"