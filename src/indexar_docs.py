import chromadb
from chromadb.utils import embedding_functions

import configuracion

DOCS = configuracion.CARPETA_DOCS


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

cliente = chromadb.PersistentClient(path=configuracion.RUTA_CHROMA)
embeddings = embedding_functions.OllamaEmbeddingFunction(
    url=f"{configuracion.OLLAMA_URL}/api/embeddings",
    model_name=configuracion.MODELO_EMBEDDINGS,
)
coleccion = cliente.get_or_create_collection(
    "protocolos", embedding_function=embeddings, metadata={"hnsw:space": "cosine"})

coleccion.upsert(ids=ids, documents=textos, metadatas=metadatos)
print(f"Fragmentos guardados: {coleccion.count()}")