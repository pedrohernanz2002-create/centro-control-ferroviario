import time

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from herramientas import consultar_trenes_anomalos, clasificar_retraso, buscar_protocolo
from guardrails import comprobar_pregunta, comprobar_respuesta
from monitorizacion import registrar

HERRAMIENTAS = [consultar_trenes_anomalos, clasificar_retraso, buscar_protocolo]
POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}
MAX_ITER = 5
MARCA_FUENTES = "Fuentes consultadas:"

SISTEMA = (
    "Eres un asistente de un centro de control ferroviario. "
    "Usa las herramientas para obtener datos y protocolos; no inventes cifras. "
    "Usa una sola herramienta en cada paso y espera su resultado antes de elegir la siguiente. "
    "Cuando una herramienta devuelva datos, básate en ellos y copia las cifras tal cual. "
    "No expliques los niveles con tus palabras: usa los de los datos. "
    "Si una herramienta devuelve un error o no hay datos, dilo. "
    "Responde en español y de forma breve."
)


def _ejecutar(pregunta, evento):
    # Guardrail de entrada: antes de llamar al modelo
    permitida, motivo = comprobar_pregunta(pregunta)
    if not permitida:
        print(f"[guardrail] pregunta rechazada: {motivo}")
        evento["resultado"] = "bloqueo_entrada"
        evento["motivo"] = motivo
        return motivo

    llm = ChatOllama(
        model="llama3.2:3b", temperature=0, num_gpu=0, num_ctx=4096
    ).bind_tools(HERRAMIENTAS)
    mensajes = [SystemMessage(content=SISTEMA), HumanMessage(content=pregunta)]
    datos = pregunta  # todo lo que respalda las cifras de la respuesta
    fuentes = ""  # las fuentes las añade el código, no el modelo

    for paso in range(MAX_ITER):
        respuesta = llm.invoke(mensajes)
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
            evento["con_fuentes"] = bool(fuentes)
            if fuentes:
                return f"{respuesta.content}\n\n{MARCA_FUENTES}\n\n{fuentes}"
            return respuesta.content

        for n, llamada in enumerate(respuesta.tool_calls):
            if n > 0:
                print(f"[no ejecutada] {llamada['name']} {llamada['args']}")
                resultado = "No ejecutada: usa una sola herramienta por paso y espera su resultado."
            elif llamada["name"] not in POR_NOMBRE:
                print(f"[no permitida] {llamada['name']}")
                resultado = "Herramienta no permitida."
            else:
                print(f"[herramienta] {llamada['name']} {llamada['args']}")
                evento["herramientas"].append(llamada["name"])
                try:
                    resultado = POR_NOMBRE[llamada["name"]].invoke(llamada["args"])
                except Exception as error:
                    evento["errores_herramienta"] += 1
                    resultado = f"Error al ejecutar la herramienta: {error}"
            resultado = str(resultado)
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
    respuesta = _ejecutar(pregunta, evento)
    evento["duracion_s"] = round(time.perf_counter() - inicio, 1)
    registrar(evento)
    return respuesta


if __name__ == "__main__":
    print(preguntar_agente("¿Qué trenes van con retraso y qué nivel de gravedad tiene el peor?"))