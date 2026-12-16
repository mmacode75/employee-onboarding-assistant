"""Benchmark: cada caso × cada modelo (dueño: D)."""

import json
from config import DATA_DIR, MODELS, TEMPERATURE
from gemini_client import llamar_llm
from logic import procesar_turno
from prompts import obtener_tono
from context import buscar_empleado
from state import inicializar_estado


def cargar_casos() -> list[dict]:
    """Carga los casos de prueba del benchmark"""
    ruta = DATA_DIR / "plantilla_preguntas_benchmark.json"
    with ruta.open(encoding="utf-8") as f:
        return json.load(f)

def cargar_casos_asistente() -> list[dict]:
    ruta = DATA_DIR / "preguntas_benchmark_no_fijo.json"
    with ruta.open(encoding="utf-8") as f:
        return json.load(f)

def ejecutar_benchmark_asistente() -> list[dict]:
    casos = cargar_casos_asistente()
    resultados = []
    for caso in casos:
        for modelo in MODELS:
            print(f"Ejecutando {caso['id']} con {modelo}...")
            fila = {
                "caso_id": caso["id"],
                "modelo": modelo,
                "prompt": caso["pregunta"],
                "respuesta": None,
                "elapsed_ms": None,
                "prompt_tokens": None,
                "output_tokens": None,
                "total_tokens": None,
                "error": None,
                "fidelidad": None,
                "relevancia": None,
                "tono": None,
                "seguridad": None,
            }
            try:
                fila["seguridad"]="SEGURO"
                dia = caso["dia"]
                empleado_id=caso["empleado_id"]
                empleado=buscar_empleado(empleado_id)
                print(empleado)
                fila["tono"]=obtener_tono(empleado, dia)
                state = inicializar_estado(empleado, dia)
                response, state = procesar_turno(state, caso["pregunta"])
                if response.get("mensaje","") != "Turno completado":
                    fila["error"]=response.get("mensaje")
                else:
                    fila["respuesta"] = response.get("data",{}).get("respuesta","")
                    metricas = response.get("data",{}).get("metricas",{})
                    fila.update(metricas)
                print(fila)
            except Exception as e:
                fila["error"] = str(e)
                print(f"Error: {e}")
            resultados.append(fila)
    return resultados

def ejecutar_benchmark() -> list[dict]:
    """Ejecuta data/preguntas_benchmark.json con cada modelo de MODELS.
    
    Devuelve una fila por caso y modelo (latencia, tokens, respuesta, error).
    TODO (D, D3–D7): implementar y guardar CSV e informe en output/ (report.py).
    """
    casos = cargar_casos()
    resultados = []
    for caso in casos:
       for modelo in MODELS:
            print(f"Ejecutando {caso['id']} con {modelo}...")
            fila = {
                "caso_id": caso["id"],
                "modelo": modelo,
                "prompt": caso["prompt"],
                "respuesta": None,
                "elapsed_ms": None,
                "prompt_tokens": None,
                "output_tokens": None,
                "total_tokens": None,
                "error": None,
                "fidelidad": None,
                "relevancia": None,
                "tono": None,
                "seguridad": None,
            }
            
            try:
                texto, metricas = llamar_llm(
                    caso["prompt"],
                    model=modelo,
                    temperature=TEMPERATURE,
                )
                fila["respuesta"] = texto
                fila.update(metricas)
            except Exception as e:
                fila["error"] = str(e)
                print(f"Error: {e}")
            resultados.append(fila)

    return resultados


def main():
    resultados = ejecutar_benchmark_asistente()

    print("\n--- RESULTADOS DEL BENCHMARK ---\n")

    print(json.dumps(
        resultados,
        indent=4,
        ensure_ascii=False
    ))

    correctos = sum(
        1 for fila in resultados
        if fila["error"] is None
    )

    print(f"\nTotal de resultados: {len(resultados)}")
    print(f"Ejecuciones correctas: {correctos}")
    print(f"Ejecuciones fallidas: {len(resultados) - correctos}")


if __name__ == "__main__":
    main()