"""Orquestación: turno de chat y checklist (dueño: B).

STUB del día 1: el flujo completo ya funciona con los stubs de los demás
módulos. Mantened las firmas de procesar_turno y generar_checklist.
"""

from context import seleccionar_contexto
from gemini_client import llamar_llm
from validators import clasificar, validar
from prompts import construir_prompt_chat
from state import recuperar, inicializar_estado, anadir_mensaje, anadir_mensajes, actualizar_dia
from config import MENSAJES_RECHAZO

def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}


def procesar_turno(state: dict, mensaje: str) -> tuple[dict, dict]:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo.

    TODO (B, D3): prompt con <empleado>, <docs>, <historial> y <pregunta>,
    tono según el perfil y día de onboarding; historial acotado a 4 turnos.
    """
    errores = validar(mensaje)
    if errores:
        return respuesta_error("Input rechazado", errores), state

    categoria = clasificar(mensaje)
    if categoria != "ok":
        texto_rechazo = MENSAJES_RECHAZO.get(
            categoria,
            "No puedo procesar ese mensaje. Prueba a reformularlo como una duda de onboarding.",
        )
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": texto_rechazo,
                "docs_usados": [],
                "metricas": None,
            },
        ), state
    
    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    historial = recuperar(state)
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)

    prompt = construir_prompt_chat(empleado, dia, historial, mensaje, docs, faq)
    texto, metricas = llamar_llm(prompt)
    
    state, _ = anadir_mensaje({"role": "user", "text": mensaje}, state)
   
    state, _ = anadir_mensaje({"role": "assistant", "text": texto}, state)


    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    ), state


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1–5).

    TODO (B, D4): pedir el JSON al modelo (json_mode=True), parsearlo y validarlo.
    STUB: checklist fijo con el formato del enunciado.
    """
    checklist = {
        "empleado_id": empleado.get("id"),
        "dia": dia,
        "tareas": [
            {
                "id": "t01",
                "titulo": "[stub] Unirse a los canales obligatorios de Slack",
                "completada": False,
                "fuente_doc": "doc_it_02",
            }
        ],
        "mensaje_resumen": "[stub] Checklist de prueba",
    }
    return respuesta_ok(
        "Checklist generado (stub)",
        {"checklist": checklist, "docs_usados": ["doc_it_02"], "metricas": None},
    )


def main():
    import json
    from context import buscar_empleado

    state = {
        "empleado": buscar_empleado("emp_01"),
        "dia_onboarding": 1,
        "messages": []
    }

    mensaje = input("Introduce tu pregunta: ")

    resultado, state = procesar_turno(state, mensaje)

    print("\n--- RESULTADO ---\n")
    print(json.dumps(resultado, indent=4, ensure_ascii=False))

    print("\n--- HISTORIAL ---\n")
    print(recuperar(state))


if __name__ == "__main__":
    main()