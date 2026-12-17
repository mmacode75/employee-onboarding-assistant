"""Estado de sesión: empleado, día de onboarding e historial (dueño: A)."""

import copy
from config import VALID_MESSAGE_KEYS, MAX_HISTORY

def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """TODO (A, D3): helpers para añadir mensajes y recuperar los últimos MAX_HISTORY."""
    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }

import copy

def validar_mensaje(mensaje: dict) -> bool:
    if not isinstance(mensaje, dict):
        return False
    if not set(mensaje) <= set(VALID_MESSAGE_KEYS):
        return False
    return bool(mensaje.get("role")) and bool(mensaje.get("text"))


def anadir_mensaje(mensaje: dict, state: dict) -> tuple[dict, bool]:
    return anadir_mensajes([mensaje], state)


def anadir_mensajes(mensajes: list[dict], state: dict) -> tuple[dict, bool]:
    new_state = copy.deepcopy(state)
    if not all(validar_mensaje(m) for m in mensajes):
        print("El formato del mensaje no es el esperado para el state")
        return new_state, False
    new_state.setdefault("messages", []).extend(copy.deepcopy(m) for m in mensajes)
    return new_state, True

def recuperar(state: dict) -> list[dict]:
    if len(state.get("messages",[])) < MAX_HISTORY:
        return copy.deepcopy(state.get("messages",[]))
    return copy.deepcopy(state.get("messages")[-MAX_HISTORY:])

def actualizar_dia(state: dict) -> dict:
    new_state=copy.deepcopy(state)
    new_state["dia_onboarding"]=new_state.get("dia_onboarding",0)+1
    return new_state
