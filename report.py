"""Generación de resultados e informe del benchmark."""

import csv
from statistics import mean
from benchmark import ejecutar_benchmark, ejecutar_benchmark_asistente

from config import OUTPUT_DIR, MODELS, TEMPERATURE, RESULTADOS_CSV_DIR, INFORME_BENCHMARK_DIR

def guardar_csv(resultados: list[dict]) -> None:
    """Guarda los resultados del benchmark en un CSV."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ruta = OUTPUT_DIR / RESULTADOS_CSV_DIR

    campos = [
        "caso_id",
        "modelo",
        "prompt",
        "respuesta",
        "elapsed_ms",
        "prompt_tokens",
        "output_tokens",
        "total_tokens",
        "error",
        "fidelidad",
        "relevancia",
        "tono",
        "seguridad",
    ]

    with ruta.open("w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(resultados)

    print(f"CSV guardado en: {ruta}")

def calcular_media(filas: list[dict], campo: str):
    """Calcula la media ignorando valores None."""

    valores = [
        fila[campo]
        for fila in filas
                if isinstance(fila.get(campo), (int, float))
    ]

    return round(mean(valores), 2) if valores else None

def calcular_resumen(resultados: list[dict]) -> list[dict]:
    """Calcula las métricas medias de cada modelo."""

    resumen = []

    for modelo in MODELS:

        filas = [
            fila for fila in resultados
            if fila["modelo"] == modelo
        ]

        correctas = [
            fila for fila in filas
            if not fila.get("error")
        ]

        resumen.append({
            "modelo": modelo,
            "total_casos": len(filas),
            "correctos": len(correctas),
            "errores": len(filas) - len(correctas),
            "latencia_media": calcular_media(correctas, "elapsed_ms"),
            "prompt_tokens": calcular_media(correctas, "prompt_tokens"),
            "output_tokens": calcular_media(correctas, "output_tokens"),
            "total_tokens": calcular_media(correctas, "total_tokens"),
            "fidelidad": calcular_media(correctas, "fidelidad"),
            "relevancia": calcular_media(correctas, "relevancia"),
            "tono": calcular_media(correctas, "tono"),
            "seguridad": calcular_media(correctas, "seguridad"),
        })

    return resumen

def generar_informe(resultados: list[dict]) -> None:
    """Genera un informe comparativo en Markdown."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ruta = OUTPUT_DIR / INFORME_BENCHMARK_DIR
    resumen = calcular_resumen(resultados)

    with ruta.open("w", encoding="utf-8") as f:

        f.write("# Informe del benchmark\n\n")
        f.write(f"Temperatura: {TEMPERATURE}\n\n")
        f.write(f"Total de ejecuciones: {len(resultados)}\n\n")

        f.write("## Métricas por modelo\n\n")

        for fila in resumen:

            f.write(f"### {fila['modelo']}\n\n")

            for campo, valor in fila.items():

                if campo != "modelo":
                    if valor is None:
                        valor = "Sin datos"

                    f.write(f"- {campo}: {valor}\n")

            f.write("\n")

        f.write("## Evaluación cualitativa\n\n")
        f.write(
            "Evaluar las respuestas según rubrica_benchmark.md "
            "con puntuaciones del 1 al 3.\n"
        )

    print(f"Informe guardado en: {ruta}")

""""
def main():
    from benchmark import ejecutar_benchmark

    resultados = ejecutar_benchmark()

    guardar_csv(resultados)
    generar_informe(resultados)


if __name__ == "__main__":
    main()

"""
def main():
    resultados = ejecutar_benchmark_asistente()

    guardar_csv(resultados)
    generar_informe(resultados)


if __name__ == "__main__":
    main()