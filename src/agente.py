import time

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

import configuracion
from herramientas import (
    consultar_trenes_anomalos,
    consultar_corredores_afectados,
    clasificar_retraso,
    que_hacer_ante_retraso,
    buscar_protocolo,
)
from guardrails import comprobar_pregunta, comprobar_respuesta
from monitorizacion import ContadorModelo, registrar
from reglas import minutos_para_protocolo

HERRAMIENTAS = [
    consultar_trenes_anomalos,
    consultar_corredores_afectados,
    clasificar_retraso,
    que_hacer_ante_retraso,
    buscar_protocolo,
]
POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}
# Herramientas cuyo resultado ya es la respuesta final: el modelo no la reescribe
DIRECTAS = {"clasificar_retraso", "que_hacer_ante_retraso", "consultar_corredores_afectados", "consultar_trenes_anomalos"}
MAX_ITER = 5
MARCA_FUENTES = "Fuentes consultadas:"
MENSAJE_ERROR = (
    "No he podido responder por un error del sistema. "
    "Comprueba que Ollama está en marcha y vuelve a intentarlo."
)

SISTEMA = (
    "Eres un asistente de un centro de control ferroviario. "
    "Usa las herramientas para obtener datos y protocolos; no inventes cifras. "
    "Usa una sola herramienta en cada paso y espera su resultado antes de elegir la siguiente. "
    "Cuando una herramienta devuelva datos, básate en ellos y copia las cifras tal cual. "
    "No expliques los niveles con tus palabras: usa los de los datos. "
    "Si una herramienta devuelve un error o no hay datos, dilo. "
    "Responde en español y de forma breve."
)


def _es_negativa(texto):
    """True si el texto dice que no hay información (no tiene sentido citar fuentes)."""
    texto = texto.lower()
    return "no tengo información" in texto or "lo siento" in texto


def _con_fuentes(texto):
    """Deja las fuentes con formato de lista, salvo que el texto sea una negativa."""
    if MARCA_FUENTES not in texto:
        return texto
    cuerpo, fuentes = texto.split(MARCA_FUENTES, 1)
    if _es_negativa(cuerpo):
        return cuerpo.strip()
    return f"{cuerpo.strip()}\n\n{MARCA_FUENTES}\n\n{fuentes.strip()}"


def _respuesta_directa(resultado, evento):
    """Cierra el evento y devuelve el resultado de la herramienta como respuesta final."""
    final = _con_fuentes(resultado)
    evento["resultado"] = "ok"
    evento["respuesta_directa"] = True
    evento["negativa"] = _es_negativa(final)
    evento["con_fuentes"] = MARCA_FUENTES in final
    return final


def _ejecutar(pregunta, evento, config=None):
    """Responde a la pregunta y apunta en evento lo que ha pasado. config lleva el
    contador de uso del modelo, que LangChain avisa en cada llamada al modelo."""
    config = config or {}

    # Guardrail de entrada: antes de llamar al modelo
    permitida, motivo = comprobar_pregunta(pregunta)
    if not permitida:
        print(f"[guardrail] pregunta rechazada: {motivo}")
        evento["resultado"] = "bloqueo_entrada"
        evento["motivo"] = motivo
        return motivo

    # Regla en código: si da los minutos y pide cómo actuar, no hace falta el modelo
    minutos = minutos_para_protocolo(pregunta)
    if minutos is not None:
        nombre = que_hacer_ante_retraso.name
        print(f"[regla] {nombre} {{'minutos': {minutos}}}")
        evento["herramientas"].append(nombre)
        evento["eleccion"] = "regla"
        try:
            resultado = str(que_hacer_ante_retraso.invoke({"minutos": minutos}, config=config))
            return _respuesta_directa(resultado, evento)
        except Exception as fallo:
            # Si la herramienta falla, se sigue por el camino normal, con el modelo
            print(f"[error] {nombre}: {fallo}")
            evento["errores_herramienta"] += 1

    llm = ChatOllama(
        model=configuracion.MODELO_LLM,
        base_url=configuracion.OLLAMA_URL,
        temperature=0,
        num_gpu=configuracion.NUM_GPU,
        num_ctx=configuracion.NUM_CTX,
    ).bind_tools(HERRAMIENTAS)
    mensajes = [SystemMessage(content=SISTEMA), HumanMessage(content=pregunta)]
    datos = pregunta  # todo lo que respalda las cifras de la respuesta
    fuentes = ""  # las fuentes las añade el código, no el modelo

    for paso in range(MAX_ITER):
        respuesta = llm.invoke(mensajes, config=config)
        mensajes.append(respuesta)

        if not respuesta.tool_calls:
            # Guardrail de salida: las cifras deben salir de los datos
            correcta, sospechosos = comprobar_respuesta(respuesta.content, datos)
            if not correcta:
                print(f"[guardrail] cifras no respaldadas: {sospechosos}")
                evento["resultado"] = "bloqueo_salida"
                evento["cifras_sospechosas"] = sospechosos
                return "No puedo confirmar algunas cifras de la respuesta. Consulta los datos directamente."
            evento["resultado"] = "ok"
            negativa = _es_negativa(respuesta.content)
            con_fuentes = bool(fuentes) and not negativa
            evento["negativa"] = negativa
            evento["con_fuentes"] = con_fuentes
            if con_fuentes:
                return f"{respuesta.content}\n\n{MARCA_FUENTES}\n\n{fuentes}"
            return respuesta.content

        for n, llamada in enumerate(respuesta.tool_calls):
            error = False
            if n > 0:
                print(f"[no ejecutada] {llamada['name']} {llamada['args']}")
                resultado = "No ejecutada: usa una sola herramienta por paso y espera su resultado."
            elif llamada["name"] not in POR_NOMBRE:
                print(f"[no permitida] {llamada['name']}")
                resultado = "Herramienta no permitida."
            else:
                print(f"[herramienta] {llamada['name']} {llamada['args']}")
                evento["herramientas"].append(llamada["name"])
                evento["eleccion"] = "modelo"
                try:
                    resultado = POR_NOMBRE[llamada["name"]].invoke(llamada["args"], config=config)
                except Exception as fallo:
                    evento["errores_herramienta"] += 1
                    error = True
                    resultado = f"Error al ejecutar la herramienta: {fallo}"
            resultado = str(resultado)

            # Respuesta directa: el resultado de la herramienta ya es la respuesta
            if n == 0 and llamada["name"] in DIRECTAS and not error:
                return _respuesta_directa(resultado, evento)

            if MARCA_FUENTES in resultado:
                fuentes = resultado.split(MARCA_FUENTES)[-1].strip()
            datos += "\n" + resultado
            mensajes.append(ToolMessage(content=resultado, tool_call_id=llamada["id"]))

    evento["resultado"] = "max_pasos"
    return "He alcanzado el máximo de pasos sin poder responder."


def preguntar_agente(pregunta):
    inicio = time.perf_counter()
    evento = {
        "pregunta": pregunta[:200],
        "resultado": "",
        "herramientas": [],
        "errores_herramienta": 0,
    }
    contador = ContadorModelo()
    try:
        respuesta = _ejecutar(pregunta, evento, config={"callbacks": [contador]})
    except Exception as fallo:
        # Por ejemplo, Ollama parado: se registra el error y se avisa, sin tumbar la web
        print(f"[error] {type(fallo).__name__}: {fallo}")
        evento["resultado"] = "error"
        evento["error"] = f"{type(fallo).__name__}: {fallo}"[:200]
        respuesta = MENSAJE_ERROR
    evento.update(contador.como_evento())
    evento["duracion_s"] = round(time.perf_counter() - inicio, 1)
    registrar(evento)
    return respuesta


if __name__ == "__main__":
    print(preguntar_agente("¿Qué trenes van con retraso y qué nivel de gravedad tiene el peor?"))
