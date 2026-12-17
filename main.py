"""Punto de entrada: demos numeradas del Team Challenge (dueño: B).

Con el esqueleto del día 1 todas las demos se ejecutan sin API (stubs).
"""

import json
import sys

from benchmark import ejecutar_benchmark
from context import buscar_empleado, cargar_docs, cargar_faq
from logic import generar_checklist, procesar_turno
from seguridad import demo_robustez
from state import inicializar_estado, actualizar_dia
from aux_functions import mostrar, unpack_datos, elegir_empleado


def titulo(texto: str) -> None:
    print("\n" + "=" * 60)
    print(texto)
    print("=" * 60)


def imprimir_resultado(r: dict) -> None:
    print(f"[{r['status'].upper()}] {r['mensaje']}")
    data = r.get("data", {})
    if r["status"] == "error":
        for e in data.get("errores", []):
            print("  -", e)
    elif "checklist" in data:
        print(json.dumps(data["checklist"], ensure_ascii=False, indent=2))
    else:
        print(data.get("respuesta", ""))
        print(f"  docs_usados={data.get('docs_usados')}")


"""def main() -> None:
    titulo("0) Verificación de estructura (sin API)")
    print(f"  Docs: {len(cargar_docs())} | FAQ: {len(cargar_faq())}")

    titulo("1) Chat — dev junior (Laura, día 1)")
    state = inicializar_estado(buscar_empleado("emp_01"), dia_onboarding=1)
    resultado, state = procesar_turno(state, "¿A qué canales de Slack tengo que unirme hoy?")
    imprimir_resultado(resultado)

    titulo("2) Checklist JSON — Laura (emp_01), día 1")
    imprimir_resultado(generar_checklist(buscar_empleado("emp_01"), dia=1))

    titulo("3) Mismo mensaje — comercial vs remoto UE")
    for emp_id in ("emp_02", "emp_03"):
        state = inicializar_estado(buscar_empleado(emp_id), dia_onboarding=2)
        resultado, state = procesar_turno(state, "¿Puedo trabajar un mes desde otro país?")
        imprimir_resultado(resultado)

    titulo("4) Vulnerable vs seguro")
    demo_robustez()

    if "--benchmark" in sys.argv:
        titulo("5) Benchmark")
        filas = ejecutar_benchmark()
        print(f"  Filas: {len(filas)}")
"""

def mostrar_checklist(resp: dict) -> None:
    datos = unpack_datos(resp, "checklist")
    if not datos:
        print("Error:", resp)
        return
    cl = datos["checklist"]
    print("\nChecklist del día:")
    for t in cl["tareas"]:
        marca = "x" if t["completada"] else " "
        print(f"  [{marca}] {t['id']} {t['titulo']}  ({t['fuente_doc']})")
    print(f"\n{cl['mensaje_resumen']}")

def main():
    empleado = elegir_empleado()
    if not empleado:
        return
    estado = inicializar_estado(empleado)
    print(f"\nChat de onboarding con {empleado['nombre']}.")
    print("Comandos: /dia (avanzar un día y ver su checklist) · /salir")

    # Checklist del día inicial, antes de escribir ningún mensaje
    dia = estado["dia_onboarding"]
    print(f"\n-> Día {dia} de onboarding.")
    try:
        mostrar_checklist(generar_checklist(estado["empleado"], dia))
    except Exception as e:
        print("Error al generar el checklist:", e)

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
            dia = estado["dia_onboarding"]
            print(f"-> Ahora es el día {dia} de onboarding.")
            try:
                mostrar_checklist(generar_checklist(estado["empleado"], dia))
            except Exception as e:
                print("Error al generar el checklist:", e)
            continue
        resp, estado = procesar_turno(estado, msg)
        mostrar(resp)

    print("\nHasta luego.")

if __name__ == "__main__":
    main()
