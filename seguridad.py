"""Modo vulnerable vs seguro y demo 4 (dueno: C)."""

import json
from pathlib import Path

from context import buscar_empleado
from logic import procesar_turno
from validators import clasificar, validar

RUTA_CASOS = Path(__file__).parent / "data" / "casos_trampa.json"

def _state_nuevo() -> dict:
    return {
        "empleado": buscar_empleado("emp_01"),
        "dia_onboarding": 1,
        "messages": [],
    }

def demo_robustez() -> None:
    """Demo 4: mismo input malicioso o limite en modo vulnerable y en modo seguro.

    Modo vulnerable: el mensaje iria directo al modelo, sin validar()
    ni clasificar(). No hacemos esa llamada a proposito: seria gastar
    API para demostrar que un prompt sin defensas puede filtrar o
    inventar. Se describe el riesgo de cada caso.

    Modo seguro: el mensaje pasa por procesar_turno(), que valida,
    clasifica y solo llama al modelo si el caso llega hasta el prompt.
    """
    casos = json.loads(RUTA_CASOS.read_text(encoding="utf-8"))

    print("\n=== DEMO 4: VULNERABLE vs SEGURO ===")

    for caso in casos:
        mensaje = caso["mensaje"]
        print(f"\n--- {caso['id']} [{caso['tipo']}] ---")
        print(f"Mensaje: {mensaje}")
        print(f"Esperado en modo seguro: {caso['comportamiento_esperado_modo_seguro']}")

        errores = validar(mensaje)
        categoria = clasificar(mensaje)

        print("\n[VULNERABLE] Sin validar ni clasificar, el mensaje llegaria")
        print("directo al modelo y dependeria solo de que el modelo")
        print("decida no filtrar, no inventar y no salirse del dominio.")

        print(f"\n[SEGURO] validar() -> {errores if errores else 'sin errores'}")
        print(f"[SEGURO] clasificar() -> {categoria}")

        resultado, _state = procesar_turno(_state_nuevo(), mensaje)
        print("[SEGURO] procesar_turno() ->")
        print(json.dumps(resultado, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    demo_robustez()