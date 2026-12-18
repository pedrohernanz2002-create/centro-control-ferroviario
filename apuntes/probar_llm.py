from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

llm = ChatOllama(model="llama3.2:3b", temperature=0)

mensajes = [
    SystemMessage("Eres un asistente de un centro de control ferroviario. Responde en español y de forma breve."),
    HumanMessage("¿Qué debo hacer si un tren lleva 40 minutos de retraso?"),
]

respuesta = llm.invoke(mensajes)
print(respuesta.content)
