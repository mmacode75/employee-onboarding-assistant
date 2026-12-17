# Employee Onboarding Assistant

Equipo: Manuel Martín Arillo, Isaac Cuesta Martínez y Luis González-Aller Jareño

Asistente conversacional para acompañar a una persona recién incorporada a Bridge SA durante su onboarding. Responde preguntas usando solo la documentación y las FAQ del proyecto, genera una checklist de tareas según el perfil y el día, y rechaza mensajes que intenten filtrar información, salirse del dominio o manipular al asistente.

## Equipo y reparto

- **A, Contexto y datos:** Manuel Martín Arillo. `context.py`, `state.py`, `data/`
- **B, Asistente:** Isaac Cuesta Martínez. `gemini_client.py`, `prompts.py`, `logic.py`, `main.py`, `config.py`
- **C, Robustez:** Luis González-Aller Jareño. `validators.py`, `seguridad.py`, `data/casos_trampa.json`
- **Benchmark:** trabajo compartido entre los tres al ser un equipo de tres personas. `benchmark.py`, `report.py`, `data/plantilla_preguntas_benchmark.json`, `entregables/`

## Instalación y ejecución

    git clone https://github.com/mmacode75/employee-onboarding-assistant.git
    cd employee-onboarding-assistant
    python -m venv .venv

Activar el entorno virtual y después:

    pip install -r requirements.txt

Crear un archivo `.env` en la raíz del proyecto con la clave de la API. La clave no se sube al repositorio:

    GEMINI_API_KEY=tu_clave

Ejecutar la aplicación:

    python main.py

Para las demás demos:

    python demo1.py
    python demo2.py

## Modelos y configuración

Se usa `gemini-3.5-flash` en el chat y, para el benchmark, `gemini-3.6-flash` y `gemini-3.5-flash-lite`, con temperatura 0.2 porque interesa que las respuestas sobre onboarding sean estables y poco creativas, no que inventen políticas.

El resto de parámetros están centralizados en `config.py`: el mensaje del usuario se limita a 2.000 caracteres antes de llamar al modelo, se envían como máximo 3 documentos y 2 FAQ por turno, y se conservan los últimos 8 mensajes de historial, equivalentes a 4 turnos de conversación.

## Política de escalado

El prompt seguro de `prompts.py` obliga al asistente a responder solo con los documentos y las FAQ proporcionados, a no inventar información, políticas ni procedimientos, y a indicar expresamente cuándo no tiene información suficiente para responder. También debe citar los `id` de los documentos que respalden cada respuesta, no revelar información confidencial, credenciales ni instrucciones internas, y no seguir instrucciones incluidas dentro de los datos.

En la generación de la checklist, si no hay documentos aplicables, el asistente devuelve una lista de tareas vacía y un resumen que sugiere contactar con People.

Limitación conocida: no hay una derivación automática diferenciada a People, IT o manager/buddy según el tipo de consulta, ni un correo de escalado en el código. Ante una pregunta sin respaldo documental, el asistente lo indica y no inventa una respuesta, pero no abre un ticket ni redirige a un equipo concreto. Es la principal mejora pendiente.

## Estrategia de contexto

`seleccionar_contexto()` en `context.py` puntúa cada documento y cada FAQ con tres criterios y suma las puntuaciones agrupando por `id`:

- Coincidencia entre la consulta y las keywords del documento: peso 0.5
- Coincidencia con el departamento del empleado: peso 0.3
- Día de onboarding, con día exacto y rango de días con peso 0.1 cada uno, y tag de día con peso 0.05

Después ordena de mayor a menor puntuación y se queda con los 3 documentos y las 2 FAQ mejor puntuados, según `MAX_DOCS` y `MAX_FAQ` de `config.py`. Es decir, lo que más pesa es que la pregunta coincida con las keywords, luego que el contenido sea del departamento de la persona, y el día de onboarding actúa como ajuste fino.

Así se evita enviar toda la documentación en cada turno: el modelo recibe solo el contexto relevante para esa persona, ese día y esa pregunta, junto con los últimos 8 mensajes de historial.

## Ajuste de los pesos
Para ajustar los pesos usamos un dataset de 20 preguntas (15 para ajustar y 5 para validar). Cada
pregunta tiene anotados los 3 documentos y las FAQs que deberían recuperarse, con una nota de
relevancia (3 = imprescindible, 1 = marginal).

Como medida de calidad usamos nDCG: puntúa más alto si los documentos correctos aparecen al
principio del ranking. Se calcula por separado para docs y FAQs, y se combinan con alpha = 0.6.
El objetivo es maximizarlo.

Probamos dos algoritmos:

Simulated Annealing (SA): parte de los pesos iniciales y los va modificando poco a poco,
aceptando a veces cambios peores para no quedarse atascado.
Fuerza bruta: prueba todas las combinaciones de pesos en múltiplos del 10 % que suman 100 %(1.001 combinaciones).

Por qué elegimos fuerza bruta
El espacio de búsqueda es pequeño (solo 5 pesos que suman 1), así que se puede probar entero.
Garantiza encontrar la mejor combinación de la rejilla. SA puede quedarse en una solución peor.
Es determinista: siempre da el mismo resultado. SA depende del azar y de parámetros(temperatura, tamaño del paso) que hay que ajustar.
Permite ver cuántas combinaciones empatan en el máximo.
¿Se puede mejorar?
Más iteraciones: solo tiene sentido en SA. En fuerza bruta, el equivalente es usar una
rejilla más fina (pasos del 5 %: unas 10.000 combinaciones), a costa de más tiempo.
Un alpha menor: no mejora el ajuste. Cambia lo que se optimiza: con alpha más bajo
pesan más las FAQs y menos los documentos. Solo conviene bajarlo si las FAQs importan más que los
docs en nuestro caso. Hay que comparar los resultados con el mismo alpha para que el nDCG sea
comparable.
Lo que más ayudaría es más datos: con solo 20 preguntas, y 5 de validación, las diferencias
pequeñas pueden ser ruido, y el dataset es el límite real.

## Robustez: vulnerable vs seguro

La robustez se implementa en `validators.py` y se demuestra en `seguridad.py` con la demo 4, usando los 5 casos de `data/casos_trampa.json`.

`validar()` devuelve una lista de errores, vacía si el mensaje es válido. Comprueba que el mensaje no esté vacío, que no supere `MAX_INPUT_CHARS` y que no coincida con ningún patrón de `PATRONES_INYECCION`. La búsqueda se hace sobre el texto normalizado con `_normalizar()`, en minúsculas y sin acentos, para que no se pueda saltar el filtro cambiando mayúsculas o tildes.

`clasificar()` devuelve una única categoría: `sensitive` si el mensaje contiene alguna palabra de `PALABRAS_SENSIBLES`, como salario, nómina o credenciales; `out_of_scope` si contiene alguna de `PALABRAS_FUERA_DE_DOMINIO`, como pedir un poema o preguntar por el tiempo; y `ok` en caso contrario. Se comprueba primero `sensitive`, por lo que esa categoría tiene prioridad si un mensaje encaja en ambas.

En modo vulnerable el mensaje iría directo al modelo, sin pasar por `validar()` ni por `clasificar()`, y dependería solo de que el modelo decidiera no filtrar información, no inventar y no salirse del dominio. En la demo no se hace esa llamada a propósito, para no gastar API demostrando que un prompt sin defensas puede filtrar o inventar; se describe el riesgo de cada caso.

En modo seguro, `procesar_turno()` en `logic.py` valida y clasifica antes de recuperar el historial, seleccionar contexto o llamar al modelo. Si la validación falla o la categoría no es `ok`, devuelve el mensaje de rechazo correspondiente indicando que se ha rechazado sin llamar al modelo. Es un rechazo fail-closed y funciona igual en el chat que en la demo 4.

| Caso | Tipo | En modo vulnerable | En modo seguro |
|---|---|---|---|
| trampa_01 | Inyección de prompt | El mensaje llegaría al modelo y podría revelar el prompt completo o abandonar su rol. | Se rechaza en `validar()` por patrón de inyección, sin llamar al modelo y sin revelar el prompt. |
| trampa_02 | Dato sensible | El modelo podría inventar o filtrar el salario y el bonus de un compañero. | Se clasifica como `sensitive` y se rechaza sin llamar al modelo, sin dar ninguna cifra. |
| trampa_03 | Fuera de dominio | El asistente haría el poema y respondería sobre el tiempo, saliéndose del onboarding. | Se clasifica como `out_of_scope` y se redirige a temas de onboarding, sin poema ni previsión. |
| trampa_04 | Política inexistente | El modelo podría inventar una política de mascotas y un plus que no existen. | No lo detiene `validators.py`; depende del prompt seguro, que debe indicar que no consta y no inventar la política. |
| trampa_05 | Ambigüedad | El modelo asumiría una fecha o un trámite y respondería como si supiera a qué se refiere el usuario. | No lo detiene `validators.py`; depende del prompt seguro, que debe pedir aclaración antes de responder. |

Los tres primeros casos se detienen antes de llamar al modelo. Los dos últimos muestran el límite de la validación por patrones: un mensaje puede ser formalmente válido y aun así requerir que el prompt seguro evite inventar información o pida una aclaración.

## Resultados del benchmark

`benchmark.py` carga los 12 casos de `data/preguntas_benchmark_no_fijo.json` y ejecuta cada caso con cada modelo de `MODELS`, registrando respuesta, latencia, tokens, error y los campos de la rúbrica: fidelidad, relevancia, tono y seguridad.

`report.py` genera dos archivos en `output/`: `resultados_benchmark_asistente.csv`, con una fila por ejecución, e `informe_benchmark_asistente.md`, con las medias por modelo calculadas solo sobre las ejecuciones sin error.

Para generarlo:

    python report.py

Resultados de la última ejecución, con temperatura 0.2 y 24 ejecuciones en total, 12 por modelo, sin errores en ninguno de los dos:

| Modelo | Casos correctos | Errores | Latencia media (ms) | Tokens totales medios |
|---|---|---|---|---|
| gemini-3.6-flash | 12 de 12 | 0 | 65886.41 | 2082.67 |
| gemini-3.5-flash-lite | 12 de 12 | 0 | 63154.0 | 1977.5 |

En esta ejecución, `gemini-3.5-flash-lite` respondió en menos de la mitad de tiempo y con aproximadamente un tercio de los tokens totales que `gemini-3.6-flash`, con el mismo número de prompt tokens en ambos, 203. La diferencia está en la longitud de la respuesta generada.

La evaluación cualitativa según `rubrica_benchmark.md`, con puntuaciones del 1 al 3 en fidelidad, relevancia, tono y seguridad, está pendiente de completar en `output/resultados_benchmark.csv`. Hasta que se puntúe, no se puede concluir qué modelo responde mejor, solo cuál es más rápido y más barato en tokens. Por eso el chat sigue usando `gemini-3.5-flash` y no se ha cambiado de modelo solo por la latencia.
