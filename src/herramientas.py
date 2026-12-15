from langchain_core.tools import tool

from datos_trenes import obtener_flota
from analisis import resumen_anomalos, nivel_gravedad
from responder_rag import responder


@tool
def consultar_trenes_anomalos() -> str:
    """Consulta en directo los trenes con retraso anómalo (datos de la API) y devuelve
    un resumen con el peor tren y los mayores retrasos, cada uno con su gravedad.
    Úsala cuando pregunten qué trenes van con retraso o cuál es el peor."""
    df = obtener_flota()
    return resumen_anomalos(df)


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
    """Úsala SOLO cuando el usuario escriba cuántos minutos de retraso lleva un tren
    y pregunte qué nivel tiene o qué debe hacer. Calcula el nivel de gravedad y
    devuelve también los pasos del protocolo para ese nivel."""
    nivel = nivel_gravedad(minutos)
    pregunta = (
        f"Soy operador del centro de control. Un tren lleva {minutos} minutos "
        f"de retraso, de nivel {nivel}. ¿Qué debo hacer?"
    )
    protocolo = buscar_protocolo.invoke({"pregunta": pregunta})
    return f"Nivel de gravedad: {nivel}.\n{protocolo}"