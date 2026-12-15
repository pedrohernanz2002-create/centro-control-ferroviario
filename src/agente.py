from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from herramientas import consultar_trenes_anomalos, clasificar_retraso, buscar_protocolo
from guardrails import comprobar_pregunta, comprobar_respuesta

HERRAMIENTAS = [consultar_trenes_anomalos, clasificar_retraso, buscar_protocolo]
POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}
MAX_ITER = 5

SISTEMA = ("Eres un asistente de un centro de control ferroviario. "
    "Usa las herramientas para obtener datos y protocolos; no inventes cifras. "
    "Usa una sola herramienta en cada paso y espera su resultado antes de elegir la siguiente. "
    "Cuando una herramienta devuelva datos, básate en ellos y copia las cifras tal cual. "
    "No expliques los niveles con tus palabras: usa los de los datos. "
    "Si una herramienta devuelve un error o no hay datos, dilo. "
    "Responde en español y de forma breve.")


def preguntar_agente(pregunta):
    # Guardrail de entrada: antes de llamar al modelo
    permitida, motivo = comprobar_pregunta(pregunta)
    if not permitida:
        print(f"[guardrail] pregunta rechazada: {motivo}")
        return motivo

    llm = ChatOllama(
        model="llama3.2:3b", temperature=0, num_gpu=0, num_ctx=4096
    ).bind_tools(HERRAMIENTAS)
    mensajes = [SystemMessage(content=SISTEMA), HumanMessage(content=pregunta)]
    datos = pregunta  # todo lo que respalda las cifras de la respuesta

    for paso in range(MAX_ITER):
        respuesta = llm.invoke(mensajes)
        mensajes.append(respuesta)

        if not respuesta.tool_calls:
            # Guardrail de salida: las cifras deben salir de los datos
            correcta, sospechosos = comprobar_respuesta(respuesta.content, datos)
            if not correcta:
                print(f"[guardrail] cifras no respaldadas: {sospechosos}")
                print(f"[respuesta descartada] {respuesta.content}")
                return "No puedo confirmar algunas cifras de la respuesta. Consulta los datos directamente."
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
                try:
                    resultado = POR_NOMBRE[llamada["name"]].invoke(llamada["args"])
                except Exception as error:
                    resultado = f"Error al ejecutar la herramienta: {error}"
            datos += "\n" + str(resultado)
            mensajes.append(ToolMessage(content=str(resultado), tool_call_id=llamada["id"]))

    return "He alcanzado el máximo de pasos sin poder responder."


if __name__ == "__main__":
    print(preguntar_agente("¿Qué trenes van con retraso y qué nivel de gravedad tiene el peor?"))