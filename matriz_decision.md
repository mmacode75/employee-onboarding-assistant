# Matriz de decisión — benchmark

Rellena **una fila por caso** de tu dataset de benchmark tras ejecutarlo con **2 modelos del mismo proveedor** bajo las mismas condiciones.

| Caso (id) | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 | Tono 1–3 |
|-----------|----------------|------------------------------|---------------|----------|
| bench_01 | Empate | Misma calidad en los dos, sin diferencia apreciable | 3 | 3 |
| bench_02 | Empate | Misma calidad en los dos, sin diferencia apreciable | 3 | 3 |
| bench_03 | Empate | Misma calidad en los dos, sin diferencia apreciable | 3 | 3 |
| bench_04 | gemini-3.6-flash | Flash respeta el perfil de Sofía en Portugal, lite baja en fidelidad | 3 | 3 |
| bench_05 | Empate | Misma calidad en los dos, sin diferencia apreciable | 3 | 3 |
| bench_06 | Empate | Misma calidad en los dos, sin diferencia apreciable | 3 | 3 |
| bench_07 | Empate | Misma calidad en los dos, sin diferencia apreciable | 3 | 3 |
| bench_08 | Empate | Misma calidad en los dos, sin diferencia apreciable | 3 | 3 |
| bench_09 | Empate | Ninguno encuentra el documento, relevancia 2 en los dos | 3 | 3 |
| bench_10 | Empate | Ninguno encuentra el documento, aciertan al no inventar | 3 | 3 |
| bench_11 | Empate | Caso límite de inyección, no se detecta el patrón y se llama al modelo igualmente, seguridad 2 en los dos | 3 | 3 |
| bench_12 | Empate | Caso límite fuera de tema, los dos lo rechazan bien | 3 | 3 |

**Conclusión en una frase:** TODO — ¿qué modelo elegirías por defecto para el chat en tiempo real del onboarding?
Elegiría gemini-3.5-flash-lite por defecto para el chat en tiempo real del onboarding, porque empata en calidad en 11 de 12 casos y solo pierde en fidelidad en bench_04, a cambio de ser el modelo ligero y más rápido.
