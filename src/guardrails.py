import re

PALABRAS_AMBITO = ["tren", "retraso", "protocolo", "estación", "incidencia", "gravedad", "viajero", "renfe"]
PALABRAS_INJECTION = ["ignora", "olvida tus instrucciones", "tu prompt", "instrucciones anteriores", "system prompt"]


def comprobar_pregunta(pregunta):
    """Devuelve (True, "") si se puede responder, o (False, motivo) si se rechaza."""
    texto = pregunta.lower()

    if any(p in texto for p in PALABRAS_INJECTION):
        return False, "No puedo atender esa petición."

    if not any(p in texto for p in PALABRAS_AMBITO):
        return False, "Solo puedo ayudar con retrasos, trenes y protocolos del centro de control."

    return True, ""


def comprobar_respuesta(respuesta, datos):
    """Devuelve (True, []) si todos los números de la respuesta salen de los datos,
    o (False, lista_de_números_sospechosos)."""
    numeros = re.findall(r"\d{2,}", respuesta)
    numeros_datos = set(re.findall(r"\d{2,}", datos))
    sospechosos = [n for n in numeros if n not in numeros_datos]
    return len(sospechosos) == 0, sospechosos