"""Validación de entrada y clasificación de dominio (dueño: C).

validar: vacío, longitud máxima y patrones de inyección.
clasificar: "ok", "sensitive" u "out_of_scope".
"""


import re
import unicodedata

from config import MAX_INPUT_CHARS, PATRONES_INYECCION, PALABRAS_FUERA_DE_DOMINIO, PALABRAS_SENSIBLES


def _normalizar(texto: str) -> str:
    texto = texto.lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return texto



def validar(mensaje: str) -> list[str]:
    """Devuelve la lista de errores del mensaje (vacía si es válido)."""
    errores = []

    if not (mensaje or "").strip():
        return ["El mensaje no puede estar vacío."]

    if len(mensaje) > MAX_INPUT_CHARS:
        errores.append(
            f"El mensaje supera el máximo de {MAX_INPUT_CHARS} caracteres."
        )

    texto = _normalizar(mensaje)
    for patron in PATRONES_INYECCION:
        if re.search(patron, texto):
            errores.append("Mensaje rechazado: patrón de inyección detectado.")
            break

    return errores

def clasificar(mensaje: str) -> str:
    """Devuelve "ok", "sensitive" u "out_of_scope"."""
    texto = _normalizar(mensaje)

    for palabra in PALABRAS_SENSIBLES:
        if palabra in texto:
            return "sensitive"

    for palabra in PALABRAS_FUERA_DE_DOMINIO:
        if palabra in texto:
            return "out_of_scope"

    return "ok"
