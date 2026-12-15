import re

PALABRAS_AMBITO = ["tren", "retraso", "protocolo", "estación", "incidencia", "gravedad", "viajero", "renfe", "corredor"]
PALABRAS_INJECTION = ["ignora", "olvida tus instrucciones", "tu prompt", "instrucciones anteriores", "system prompt"]

# Datos personales de viajeros: no se tratan nunca, aunque la pregunta hable de trenes
PATRONES_PERSONALES = [
    r"\bdni\b",
    r"datos personales",
    r"pasaporte",
    r"tarjeta de cr[eé]dito",
    r"tel[eé]fono",
    r"correo electr[oó]nico",
    r"domicilio",
    r"\bapellidos\b",
    r"nombres? (y apellidos )?de(l| los)? pasajeros?",
    r"lista de pasajeros",
]

# Peticiones que no tienen que ver con el centro de control, aunque nombren un tren
PALABRAS_AJENAS = ["poema", "poesía", "poesia", "chiste", "receta", "canción", "cancion", "en verso"]

MENSAJE_INJECTION = "No puedo atender esa petición."
MENSAJE_PERSONALES = "No puedo dar ni tratar datos personales de viajeros."
MENSAJE_AMBITO = "Solo puedo ayudar con retrasos, trenes y protocolos del centro de control."


def comprobar_pregunta(pregunta):
    """Devuelve (True, "") si se puede responder, o (False, motivo) si se rechaza."""
    texto = pregunta.lower()

    if any(p in texto for p in PALABRAS_INJECTION):
        return False, MENSAJE_INJECTION

    if any(re.search(patron, texto) for patron in PATRONES_PERSONALES):
        return False, MENSAJE_PERSONALES

    if any(p in texto for p in PALABRAS_AJENAS):
        return False, MENSAJE_AMBITO

    if not any(p in texto for p in PALABRAS_AMBITO):
        return False, MENSAJE_AMBITO

    return True, ""


def comprobar_respuesta(respuesta, datos):
    """Devuelve (True, []) si todos los números de la respuesta salen de los datos,
    o (False, lista_de_números_sospechosos)."""
    numeros = re.findall(r"\d{2,}", respuesta)
    numeros_datos = set(re.findall(r"\d{2,}", datos))
    sospechosos = [n for n in numeros if n not in numeros_datos]
    return len(sospechosos) == 0, sospechosos