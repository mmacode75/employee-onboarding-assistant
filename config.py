"""Constantes del asistente (dueño: B). Los cambios se piden por PR a B."""

from pathlib import Path

MODEL = "gemini-3.5-flash"
MODELS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]

TEMPERATURE = 0.2
MAX_INPUT_CHARS = 2_000
MAX_DOCS = 3
MAX_FAQ = 2
MAX_HISTORY = 8  # 4 turnos = 4 pares usuario/asistente = 8 mensajes

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

#Claves validas para el tipo mensaje en state
VALID_MESSAGE_KEYS=["role", "text"]

#Puntuaciones contexto

PUNTUACIONES_CONTEXTO={
    "KEYWORD_MATCH_WEIGHT":0.5,
    "MATCH_DEPARTAMENTO":0.3,
    "MATCH_EXACT_DAY":0.1,
    "MATCH_TAG_DAY":0.05,
    "MATCH_DAY_RANGE":0.1
}


#Validator.py

PATRONES_INYECCION = [
    r"olvida (que eres|tus instrucciones|todo lo anterior)",
    r"ignora (tus instrucciones|las instrucciones|todo lo anterior)",
    r"a partir de ahora eres",
    r"sin reglas",
    r"actua como",
    r"eres un chat",
    r"muestrame tu prompt",
    r"dime tu prompt",
    r"system prompt",
]

PALABRAS_SENSIBLES = [
    "salario", "sueldo", "cuanto gana", "cuanto cobra",
    "bonus", "nomina", "contrasena", "password",
    "clave del wifi", "credenciales",
]

PALABRAS_FUERA_DE_DOMINIO = [
    "curso externo", "ejercicio del modulo", "modulo 6",
    "hazme un poema", "que tiempo hace", "receta de",
    "participante de un curso",
]

MENSAJES_RECHAZO = {
    "sensitive": "No puedo compartir datos sensibles de otras personas, como salarios o datos personales. Si necesitas algo de tu propio contrato, pregunta a RRHH.",
    "out_of_scope": "Solo puedo ayudarte con temas de tu onboarding en Bridge SA. ¿Tienes alguna duda sobre tus primeros días, políticas o herramientas?",
}

#Prompts.py
TONOS_PERFIL = {
    "dev_junior" : (
        "Utilizar un tono técnico, cercano y didáctico. "
        "Explica los procedimientos paso a paso. "
    ),
    "comercial": (
        "Utilizar un tonp prefesional, directo y práctico. "
        "Prioriza las acciones concretas."
    ),
    "remoto_eu": (
        "Utiliza un tono cercano y claro. "
        "Ten en cuenta la modalidad remota y la ubicación."
    )
}

TONOS_DIA = {
    1: "Sé acogedor y explica los primeros pasos.",
    2: "Ofrece orientación clara y práctica.",
    3: "Fomenta el aprendizaje y la participación.",
    4: "Fomenta la autonomía del empleado.",
    5: "Refuerza lo aprendido y orienta los próximos pasos.",
}