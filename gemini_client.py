"""Cliente del LLM (dueño: B).

STUB del día 1: devuelve datos de prueba sin llamar a la API, para que el resto
del equipo pueda trabajar desde el primer día. Mantened la firma.
"""
import os
import time
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import MODEL, TEMPERATURE, BASE_DIR
load_dotenv(BASE_DIR / ".env")

def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas).

    metricas: {"elapsed_ms", "prompt_tokens", "output_tokens", "total_tokens"}.
    Con json_mode=True el texto debe ser un JSON válido.

    TODO (B, D2): sustituir el stub por la llamada real a Gemini (google-genai),
    con la clave cargada desde .env y midiendo latencia y tokens.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("No se ha encontrado GEMINI_API_KEY en .env")
    
    configuracion = types.GenerateContentConfig(
        temperature = temperature,
        response_mime_type = (
            "application/json" if json_mode else "text/plain"
        ),
    )
    with genai.Client(api_key = api_key) as client:
        inicio = time.perf_counter()
    
        respuesta = client.models.generate_content(
        model = model,
        contents = prompt, 
        config=configuracion,
    )
        elapsed_ms = round(
            (time.perf_counter() - inicio) * 1000, 2
        )
    uso = respuesta.usage_metadata
    metricas = {
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": (
            uso.prompt_token_count if uso else None
        ),
        "output_tokens": (
            uso.candidates_token_count if uso else None
        ),
        "total_tokens": (
            uso.total_token_count if uso else None
        ),
    }
    texto = respuesta.text

    if not texto:
        raise ValueError("Gemini ha devuelto una respuesta vacía")

    if json_mode:
        json.loads(texto)

    return texto, metricas