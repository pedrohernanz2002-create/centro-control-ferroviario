from langchain_core.tools import tool
from datos_trenes import obtener_flota
from analisis import nivel_gravedad, resumen_anomalos
from responder_rag import responder


@tool
def consultar_trenes_anomalos() -> str:
    """Devuelve la situación actual: los trenes con retraso anómalo ordenados
    del mayor al menor retraso, con origen, destino, minutos y nivel de gravedad
    ya calculado, e indica cuál es el peor. Úsala siempre que pregunten por
    trenes con retraso, por el peor tren o por la situación de la red."""
    df = obtener_flota()
    return resumen_anomalos(df)


@tool
def clasificar_retraso(minutos: int) -> str:
    """Clasifica un retraso como leve, media o grave según el protocolo.
    Úsala SOLO si la persona escribe un número de minutos en su pregunta
    (por ejemplo: '¿qué nivel es un retraso de 45 minutos?'). Los trenes de
    consultar_trenes_anomalos ya traen su nivel: no la uses para ellos."""
    return nivel_gravedad(minutos)


@tool
def buscar_protocolo(pregunta: str) -> str:
    """Consulta los protocolos de actuación y devuelve los pasos a seguir,
    con sus fuentes. Úsala cuando pregunten qué hacer ante un retraso o una incidencia."""
    respuesta, fuentes = responder(pregunta)
    return respuesta + "\nFuentes: " + "; ".join(fuentes)