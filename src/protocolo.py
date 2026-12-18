import re

import chromadb

import configuracion

TITULO_PROTOCOLO = "Protocolo de actuación ante un retraso grande (documento ficticio)"
MARCA_FUENTES = "Fuentes consultadas:"

# Qué apartados se muestran según el nivel: número de sección -> apartados
APARTADOS = {
    "leve": {"2": ["2.1"], "3": ["3.1", "3.2", "3.3", "3.4"], "5": ["5.1"]},
    "media": {"2": ["2.2"], "3": ["3.1", "3.2", "3.3", "3.4"], "5": ["5.2", "5.3"]},
    "grave": {
        "2": ["2.3"],
        "3": ["3.1", "3.2", "3.3", "3.4"],
        "4": ["4.1", "4.2"],
        "5": ["5.3"],
    },
}


def cargar_secciones():
    """Lee de la base vectorial las secciones del protocolo: {"3. Pasos...": texto}."""
    cliente = chromadb.PersistentClient(path=configuracion.RUTA_CHROMA)
    coleccion = cliente.get_collection("protocolos")
    resultado = coleccion.get(where={"titulo": TITULO_PROTOCOLO})
    return {m["seccion"]: d for d, m in zip(resultado["documents"], resultado["metadatas"])}


def pasos_por_nivel(nivel, secciones=None):
    """Devuelve, copiados tal cual del protocolo, los apartados que tocan para el nivel,
    con la lista de las secciones usadas como fuentes."""
    if secciones is None:
        secciones = cargar_secciones()

    elegidos = APARTADOS[nivel]
    bloques = []
    fuentes = []
    for clave, texto in sorted(secciones.items()):
        numero = clave.split(".")[0]
        if numero not in elegidos:
            continue
        lineas = []
        for linea in texto.splitlines():
            coincide = re.match(r"^(\d+\.\d+)\.\s*(.*)$", linea.strip())
            if coincide and coincide.group(1) in elegidos[numero]:
                lineas.append(f"- {coincide.group(1)}. {coincide.group(2)}")
        if lineas:
            bloques.append(clave + "\n" + "\n".join(lineas))
            fuentes.append(f"{TITULO_PROTOCOLO} - {clave}")

    if not bloques:
        return "No tengo información suficiente en los documentos."

    lista = "\n".join(f"- {fuente}" for fuente in fuentes)
    return "\n".join(bloques) + f"\n\n{MARCA_FUENTES}\n{lista}"