import json
import sys

from benchmark import ejecutar_benchmark
from context import buscar_empleado, cargar_docs, cargar_faq
from logic import generar_checklist, procesar_turno_D1
from seguridad import demo_robustez
from state import inicializar_estado
from aux_functions import mostrar, unpack_datos, elegir_empleado

"""Demo 1 sin dia, sin historial, sin seguridad y sin prompt estructurado solo contexto y consulta"""

def main():
    empleado = elegir_empleado()
    if not empleado:
        return
    estado = inicializar_estado(empleado)
    print(f"\nChat de onboarding con {empleado['nombre']}. Escribe /salir para terminar.")

    while True:
        try:
            msg = input("\nTú: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not msg:
            continue
        if msg == "/salir":
            break
        resp, estado = procesar_turno_D1(estado, msg)
        mostrar(resp)

    print("\nHasta luego.")


if __name__ == "__main__":
    main()

