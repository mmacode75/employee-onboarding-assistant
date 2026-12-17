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

RESULTADOS_CSV_DIR = "resultados_benchmark_asistente.csv"
INFORME_BENCHMARK_DIR = "informe_benchmark_asistente.md"

#Claves validas para el tipo mensaje en state
VALID_MESSAGE_KEYS=["role", "text"]

#Puntuaciones contexto
PUNTUACIONES_CONTEXTO={
    "KEYWORD_MATCH_WEIGHT":0.55,
    "MATCH_DEPARTAMENTO":0.104,
    "MATCH_EXACT_DAY":0.032,
    "MATCH_TAG_DAY":0.074,
    "MATCH_DAY_RANGE":0.202
}

STOP_WORDS={
    # artículos
    "el", "la", "los", "las", "un", "una", "unos", "unas", "lo", "al", "del",
    # preposiciones
    "a", "ante", "bajo", "con", "contra", "de", "desde", "durante", "en", "entre",
    "hacia", "hasta", "para", "por", "según", "sin", "sobre", "tras",
    # conjunciones
    "y", "e", "o", "u", "ni", "pero", "sino", "aunque", "que", "porque", "pues",
    "si", "como", "cuando", "mientras",
    # pronombres
    "yo", "tú", "tu", "él", "ella", "nosotros", "nosotras", "vosotros", "ellos", "ellas",
    "me", "te", "se", "nos", "os", "le", "les", "mi", "mis", "tus", "su", "sus",
    "nuestro", "nuestra", "nuestros", "nuestras", "mío", "mía", "tuyo", "suyo",
    "este", "esta", "esto", "estos", "estas", "ese", "esa", "eso", "esos", "esas",
    "aquel", "aquella", "aquello", "algo", "alguien", "alguno", "alguna", "algunos",
    "algunas", "ninguno", "ninguna", "nada", "nadie", "todo", "toda", "todos", "todas",
    "otro", "otra", "otros", "otras", "mismo", "misma", "cual", "cuales", "quien", "quienes",
    # interrogativos (quedan vacíos de contenido en una pregunta)
    "qué", "que", "cómo", "como", "cuándo", "cuando", "dónde", "donde", "cuál", "cuáles",
    "quién", "quiénes", "cuánto", "cuánta", "cuántos", "cuántas", "por qué", "porqué",
    # adverbios frecuentes
    "no", "sí", "ya", "muy", "más", "menos", "tan", "tanto", "también", "tampoco",
    "solo", "sólo", "aquí", "ahí", "allí", "ahora", "luego", "después", "antes",
    "siempre", "nunca", "bien", "mal", "así", "casi", "además", "entonces", "aún", "todavía",
    # verbos auxiliares y muy comunes
    "ser", "soy", "eres", "es", "somos", "sois", "son", "era", "fue", "sido", "sea",
    "estar", "estoy", "estás", "está", "estamos", "están", "estaba", "estado",
    "haber", "he", "has", "ha", "hemos", "han", "había", "hay", "habrá",
    "tener", "tengo", "tienes", "tiene", "tenemos", "tienen", "tenía",
    "hacer", "hago", "haces", "hace", "hacemos", "hacen",
    "ir", "voy", "vas", "va", "vamos", "van",
    "poder", "puedo", "puedes", "puede", "podemos", "pueden",
    "deber", "debo", "debes", "debe", "debemos", "deben",
    "querer", "quiero", "quieres", "quiere", "queremos", "quieren",
    "necesitar", "necesito", "necesitas", "necesita",
    "saber", "sé", "sabes", "sabe",
    # cuantificadores
    "mucho", "mucha", "muchos", "muchas", "poco", "poca", "pocos", "pocas",
    "varios", "varias", "cada", "cualquier", "demás",
    # muletillas de conversación
    "hola", "gracias", "favor", "vale", "bueno", "oye", "etc",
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