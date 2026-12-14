"""Constantes del asistente (dueño: B). Los cambios se piden por PR a B."""

from pathlib import Path

MODEL = "gemini-3.6-flash"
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
KEYWORD_MATCH_WEIGHT=2.1
MATCH_DEPARTAMENTO=1.4
MATCH_EXACT_DAY=1.0
MATCH_TAG_DAY=0.7
MATCH_DAY_RANGE=0.5
