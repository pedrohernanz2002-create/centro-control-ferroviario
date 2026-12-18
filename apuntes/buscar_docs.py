import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

cliente = chromadb.PersistentClient(path="chroma_db")
embeddings = OllamaEmbeddingFunction(
    url="http://localhost:11434/api/embeddings",
    model_name="bge-m3",
)

coleccion = cliente.get_collection(name="protocolos", embedding_function=embeddings)

pregunta = "¿Qué debo hacer si un tren lleva 40 minutos de retraso?"
resultado = coleccion.query(query_texts=[pregunta], n_results=3)

textos = resultado["documents"][0]
metadatos = resultado["metadatas"][0]

for texto, meta in zip(textos, metadatos):
    print("Fuente:", meta["titulo"], "-", meta["seccion"])
    print(texto[:150])
    print("---")