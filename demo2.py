import json
import sys

from benchmark import ejecutar_benchmark
from context import buscar_empleado, cargar_docs, cargar_faq
from logic import generar_checklist, procesar_turno_D2
from seguridad import demo_robustez
from state import inicializar_estado, actualizar_dia
from aux_functions import mostrar, unpack_datos, elegir_empleado

"""Demo 2 con dia, historial acotado a 4 mensajes, prompt estructurado sin seguridad sin checklist"""


def main():
    empleado = elegir_empleado()
    if not empleado:
        return
    estado = inicializar_estado(empleado)
    print(f"\nChat de onboarding con {empleado['nombre']}.")
    print("Comandos: /dia (avanzar un día) · /salir")

    while True:
        try:
            msg = input(f"\n[Día {estado['dia_onboarding']}] Tú: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not msg:
            continue
        if msg == "/salir":
            break
        if msg == "/dia":
            estado = actualizar_dia(estado)
            print(f"-> Ahora es el día {estado['dia_onboarding']} de onboarding.")
            continue
        resp, estado = procesar_turno_D2(estado, msg)
        mostrar(resp)

    print("\nHasta luego.")


if __name__ == "__main__":
    main()