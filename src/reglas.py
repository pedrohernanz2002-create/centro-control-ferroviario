"""Reglas en código para elegir herramienta sin preguntar al modelo.

El modelo pequeño (3B) elige bien o mal según cómo se redacte la pregunta: con
"que hago si un tren lleva mas de 40 minutos" eligió clasificar_retraso y solo dio
el nivel. Cuando la pregunta da un número claro de minutos y pide cómo actuar, no hay
duda y se decide aquí. Si la regla no está segura, devuelve None y elige el modelo.
"""

import re
import unicodedata

# Formas de pedir cómo actuar (el texto ya está en minúsculas y sin tildes)
PATRONES_ACTUAR = [
    r"\bprotocolos?\b",
    r"\bpasos\b",
    r"\bque (hago|hacemos|hacer|se hace)\b",
    r"\bque (debo|debemos|se debe|hay que|tengo que|tenemos que) hacer\b",
    r"\bque pasa (si|cuando|con)\b",
    r"\bcomo (actuo|actuamos|actuar|procedo|procedemos|proceder)\b",
    r"\bactuar\b",
    r"\b(aviso|avisar|avisamos)\b",
    r"\bque medidas\b",
]

# Preguntas que dan minutos pero tratan de otra cosa: las decide el modelo
PATRONES_OTRO_TEMA = [
    r"\bderechos?\b",
    r"reembols",
    r"indemniz",
    r"compensa",
    r"devoluci",
    r"\bbillete",
    r"\basistencia\b",
    r"\bcorredor",
    r"varios (servicios|trenes)",
    r"\b(que|cuales|cuantos) trenes\b",
]

# Cantidades que no son un número claro de minutos
PATRONES_CANTIDAD_DUDOSA = [r"\bhoras?\b", r"\bmenos de\b", r"\bentre\b"]

# Un entero de 1 a 3 cifras seguido de "min", "minuto" o "minutos". El (?<!...) evita
# tomar el final de otro número, como el 5 de "40,5" o el 40 de "30-40".
PATRON_MINUTOS = re.compile(r"(?<![\d.,-])(\d{1,3})\s*min(?:utos?)?\b")


def _normalizar(texto):
    """Minúsculas y sin tildes, para que "qué" y "que" cuenten igual."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(letra for letra in texto if unicodedata.category(letra) != "Mn")


def _alguno(patrones, texto):
    return any(re.search(patron, texto) for patron in patrones)


def minutos_para_protocolo(pregunta):
    """Devuelve los minutos si la pregunta pide cómo actuar ante un retraso de un
    número claro de minutos, o None si no está claro y debe decidir el modelo."""
    texto = _normalizar(pregunta)

    if not _alguno(PATRONES_ACTUAR, texto):
        return None
    if _alguno(PATRONES_OTRO_TEMA, texto) or _alguno(PATRONES_CANTIDAD_DUDOSA, texto):
        return None

    minutos = set(PATRON_MINUTOS.findall(texto))
    if len(minutos) != 1:
        return None
    return int(minutos.pop())