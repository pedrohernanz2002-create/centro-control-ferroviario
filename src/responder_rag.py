import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

SISTEMA = (
    "Eres un asistente de un centro de control ferroviario. "
    "Responde usando SOLO la información del CONTEXTO. "
    "Primero indica qué nivel de gravedad corresponde según los minutos de retraso, "
    "si el contexto define los niveles. Después enumera los pasos a seguir. "
    "Si falta información, di claramente qué parte no está en los documentos. "
    "Solo si el contexto no tiene nada relacionado, responde: "
    "'No tengo información suficiente en los documentos.' "
    "No inventes datos ni mezcles cifras de distintos apartados."
)


def responder(pregunta, solo_protocolos=True, k=6):
    """Busca fragmentos relevantes y devuelve (respuesta, lista de fuentes)."""
    cliente = chromadb.PersistentClient(path="chroma_db")
    embeddings = OllamaEmbeddingFunction(
        url="http://localhost:11434/api/embeddings",
        model_name="bge-m3",
    )
    coleccion = cliente.get_collection(name="protocolos", embedding_function=embeddings)

    # Todos los fragmentos, ordenados del más al menos parecido
    resultado = coleccion.query(query_texts=[pregunta], n_results=coleccion.count())
    pares = list(zip(resultado["documents"][0], resultado["metadatas"][0]))

    if solo_protocolos:
        pares = [(t, m) for t, m in pares if m["titulo"].startswith("Protocolo")]
    pares = pares[:k]

    contexto = ""
    for texto, meta in pares:
        contexto += f"[Fuente: {meta['titulo']} - {meta['seccion']}]\n{texto}\n\n"

    usuario = f"CONTEXTO:\n{contexto}\nPREGUNTA: {pregunta}"
    llm = ChatOllama(model="llama3.2:3b", temperature=0, num_gpu=0)
    respuesta = llm.invoke([SystemMessage(content=SISTEMA), HumanMessage(content=usuario)])

    fuentes = [f"{meta['titulo']} - {meta['seccion']}" for _, meta in pares]
    return respuesta.content, fuentes


if __name__ == "__main__":
    pregunta = "Soy operador del centro de control. ¿Qué pasos debo seguir ante un tren con 40 minutos de retraso?"
    texto, fuentes = responder(pregunta)
    print(texto)
    print("\nFuentes consultadas:")
    for f in fuentes:
        print("-", f)