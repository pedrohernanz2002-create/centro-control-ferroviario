from langchain_core.tools import tool

from datos_trenes import obtener_flota
from analisis import (
    resumen_anomalos,
    corredores_afectados,
    nivel_gravedad,
    UMBRAL_MEDIA,
    UMBRAL_GRAVE,
)
from responder_rag import responder


@tool
def consultar_trenes_anomalos() -> str:
    """Consulta en directo los trenes con retraso anómalo (datos de la API) y devuelve
    un resumen con el peor tren y los mayores retrasos, cada uno con su gravedad.
    Úsala cuando pregunten qué trenes van con retraso o cuál es el peor.
    Si preguntan por corredores o por varios servicios de una misma ruta, usa
    consultar_corredores_afectados."""
    df = obtener_flota()
    return resumen_anomalos(df)


@tool
def consultar_corredores_afectados() -> str:
    """Consulta en directo si hay corredores (mismo origen y destino, en cualquier
    sentido) con varios trenes de retraso anómalo, es decir, una posible incidencia que
    afecta a varios servicios. Úsala cuando pregunten por corredores, por rutas con
    varios trenes retrasados o por incidencias que afectan a varios servicios."""
    df = obtener_flota()
    return corredores_afectados(df)


@tool
def buscar_protocolo(pregunta: str) -> str:
    """Busca en los protocolos del centro de control qué hacer ante una situación
    (pasos del operador, avisos, derechos de los pasajeros). Devuelve la respuesta
    y las fuentes consultadas."""
    respuesta, fuentes = responder(pregunta)
    lista = "\n".join(f"- {fuente}" for fuente in fuentes)
    return f"{respuesta}\n\nFuentes consultadas:\n{lista}"


@tool
def clasificar_retraso(minutos: int) -> str:
    """Úsala cuando el usuario escriba cuántos minutos de retraso lleva un tren y
    pregunte SOLO qué nivel de gravedad tiene. Devuelve el nivel calculado.
    Si además pregunta qué hacer o qué pasos seguir, usa que_hacer_ante_retraso."""
    nivel = nivel_gravedad(minutos)
    return (
        f"Un retraso de {minutos} minutos tiene gravedad {nivel}. "
        f"(Niveles: leve, menos de {UMBRAL_MEDIA} minutos; media, de {UMBRAL_MEDIA} "
        f"a {UMBRAL_GRAVE - 1}; grave, {UMBRAL_GRAVE} o más.)"
    )


@tool
def que_hacer_ante_retraso(minutos: int) -> str:
    """Úsala cuando el usuario escriba cuántos minutos de retraso lleva un tren y
    pregunte qué hacer, cómo actuar o qué pasos seguir. Devuelve el nivel de gravedad
    y los pasos del protocolo con sus fuentes."""
    nivel = nivel_gravedad(minutos)
    pregunta = (
        f"Soy operador del centro de control. Un tren lleva {minutos} minutos "
        f"de retraso, de nivel {nivel}. ¿Cuáles son todos los pasos que debo seguir, en orden, y a quién debo avisar?"
    )
    protocolo = buscar_protocolo.invoke({"pregunta": pregunta})
    return f"Nivel de gravedad: {nivel}.\n{protocolo}"