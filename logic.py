"""Orquestación: turno de chat y checklist (dueño: B).

STUB del día 1: el flujo completo ya funciona con los stubs de los demás
módulos. Mantened las firmas de procesar_turno y generar_checklist.
"""

from context import seleccionar_contexto
from gemini_client import llamar_llm
from validators import clasificar, validar
from prompts import construir_prompt_chat, construir_prompt_checklist
from state import recuperar, inicializar_estado, anadir_mensaje, anadir_mensajes, actualizar_dia

import json
import re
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
    historial = state.get("messages",[])
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)

    prompt = construir_prompt_chat(empleado, dia, historial, mensaje, docs, faq)

    try:
        texto, metricas = llamar_llm(prompt)
    except Exception as e:
        return respuesta_error(
        "Error al llamar al modelo",
        [str(e)]
    ), state
    
    state, _ = anadir_mensaje({"role": "user", "text": mensaje}, state)
   
    state, _ = anadir_mensaje({"role": "assistant", "text": texto}, state)


    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    ), state

def procesar_turno_D1(state: dict, mensaje: str) -> tuple[dict, dict]:
    """Demo 1: sin historial, sin seguridad, sin día y con prompt mínimo."""
    empleado = state.get("empleado", {})
    docs, _ = seleccionar_contexto(mensaje, empleado, -1)   # -1 = día no relevante

    contexto = "\n".join(f"[{d['id']}] {d['cuerpo']}" for d in docs)
    prompt = (
        "Responde a la pregunta usando solo estos documentos.\n\n"
        f"{contexto}\n\n"
        f"Pregunta: {mensaje}"
    )

    try:
        texto, metricas = llamar_llm(prompt)
    except Exception as e:
        return respuesta_error("Error al llamar al modelo", [str(e)]), state

    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    ), state

def procesar_turno_D2(state: dict, mensaje: str) -> tuple[dict, dict]:
    """Demo 2: prompt con <empleado>, <docs>, <historial> y <pregunta>, con día. Sin seguridad."""
    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    historial = recuperar(state)
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)

    prompt = construir_prompt_chat(empleado, dia, historial, mensaje, docs, faq)

    try:
        texto, metricas = llamar_llm(prompt)
    except Exception as e:
        return respuesta_error("Error al llamar al modelo", [str(e)]), state

    state, _ = anadir_mensaje({"role": "user", "text": mensaje}, state)
    state, _ = anadir_mensaje({"role": "assistant", "text": texto}, state)

    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    ), state

def validar_checklist(salida: str | dict, docs: list[dict]) -> bool:
    try:
        data = json.loads(salida) if isinstance(salida, str) else salida
        if set(data) != {"tareas", "mensaje_resumen"}:
            return False
        if not isinstance(data["mensaje_resumen"], str) or not data["mensaje_resumen"].strip():
            return False
        ids_docs = {d["id"] for d in docs}
        for t in data["tareas"]:
            if set(t) != {"id", "titulo", "completada", "fuente_doc"}:
                return False
            if not re.fullmatch(r"t\d{2}", t["id"]):
                return False
            if not isinstance(t["titulo"], str) or not t["titulo"].strip():
                return False
            if type(t["completada"]) is not bool:
                return False
            if t["fuente_doc"] not in ids_docs:
                return False
        return True
    except (TypeError, ValueError, KeyError, AttributeError):
        return False

    try:
        texto, metricas = llamar_llm(prompt=prompt, json_mode=True)
    except Exception as e:
            return respuesta_error(
            "Error al generar el checklist",
            [str(e)]
        )
        

def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1–5).

    TODO (B, D4): pedir el JSON al modelo (json_mode=True), parsearlo y validarlo.
    STUB: checklist fijo con el formato del enunciado.
    """
    docs, faqs = seleccionar_contexto(f"Que tengo que hacer en mi dia {dia}", empleado, dia)
    prompt = construir_prompt_checklist(empleado, dia, docs)
    
    texto, metricas = llamar_llm(prompt = prompt, json_mode= True)
    if validar_checklist(texto, docs):
        return respuesta_ok(
        "Checklist generado",
        {"checklist": json.loads(texto), "docs_usados": [doc.get("id","") for doc in docs], "metricas": metricas},
    )
    return respuesta_error("Error", ["mal formato"])
  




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

"""
def main():
    from context import buscar_empleado

    casos = [
        ("emp_01", 1),
        ("emp_02", 3),
        ("emp_03", 5),
        ("emp_04", 2),
        ("emp_05", 4),
        ("emp_01", 0),
        ("emp_01", 6),
        ("emp_99", 1),
    ]

    for empleado_id, dia in casos:
        print(f"\n--- Empleado: {empleado_id} | Día: {dia} ---")

        try:
            empleado = buscar_empleado(empleado_id)
            resultado = generar_checklist(empleado, dia)
            print(json.dumps(resultado, indent=4, ensure_ascii=False))

        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
"""