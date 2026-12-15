from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions

DOCS = Path("docs")


def trocear(texto):
    """Divide un documento en trozos, uno por cada sección que empieza por '## '."""
    lineas = texto.splitlines()
    titulo = lineas[0].lstrip("# ").strip()
    fuente = next((l.split(":", 1)[1].strip() for l in lineas if l.startswith("- Fuente:")), "")
    trozos = []
    for bloque in texto.split("\n## ")[1:]:
        seccion, _, cuerpo = bloque.partition("\n")
        trozos.append({"titulo": titulo, "fuente": fuente,
                       "seccion": seccion.strip(), "texto": cuerpo.strip()})
    return trozos


ids, textos, metadatos = [], [], []
for ruta in sorted(DOCS.glob("*.md")):
    for i, t in enumerate(trocear(ruta.read_text(encoding="utf-8"))):
        ids.append(f"{ruta.name}#{i}")
        textos.append(f"{t['seccion']}\n{t['texto']}")
        metadatos.append({"titulo": t["titulo"], "archivo": ruta.name,
                          "seccion": t["seccion"], "fuente": t["fuente"]})

cliente = chromadb.PersistentClient(path="chroma_db")
embeddings = embedding_functions.OllamaEmbeddingFunction(
    url="http://localhost:11434/api/embeddings", model_name="bge-m3")
coleccion = cliente.get_or_create_collection(
    "protocolos", embedding_function=embeddings, metadata={"hnsw:space": "cosine"})

coleccion.upsert(ids=ids, documents=textos, metadatas=metadatos)
print(f"Fragmentos guardados: {coleccion.count()}")