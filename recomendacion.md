# Recomendación — Employee Onboarding Assistant

## Caso de uso

El asistente responde a empleados nuevos de Bridge SA sobre su onboarding, usando solo la documentación interna y el perfil de cada empleado, por ejemplo su departamento, su ubicación y si trabaja en remoto. Si la respuesta no consta en los documentos, lo dice y deriva a People en lugar de inventarla. **No** responde temas fuera del onboarding ni sustituye a People en decisiones personales o sensibles.


## ¿Por qué un LLM de texto y no otra familia de modelo?

El problema es de entrada y salida en lenguaje natural: el empleado pregunta con sus palabras y espera una respuesta redactada y adaptada a su perfil, a partir de documentación que cambia. No hay datos etiquetados para entrenar un clasificador, los embeddings solos recuperan documentos pero no redactan la respuesta, y no hay imagen ni voz en el caso de uso. Parte del sistema se resuelve **sin modelo**: las reglas de rechazo de temas fuera de tema y los patrones de seguridad se aplican por código antes de llamar al LLM.

## Modelo recomendado para producción

**gemini-3.5-flash-lite** para el **chat en tiempo real**. En el benchmark de 12 casos empata en calidad con flash en 11, con tono 3,0 en los dos y seguridad 2,92 en los dos, y al ser el modelo ligero responde más rápido, que es lo que importa en un chat.

## Modelo alternativo (opcional)

**gemini-3.6-flash** para generar checklists en batch, donde la latencia no importa porque no hay nadie esperando. Es el único que mantuvo fidelidad 3,0 en todos los casos, incluido bench_04 con el perfil de Sofía en Portugal, donde lite bajó a 2.

## Trade-off principal

Con lite ganamos latencia y menor coste en tokens por respuesta, y perdemos un poco de fidelidad en casos con matiz de perfil, fidelidad media 2,92 frente a 3,0 de flash. En relevancia empatan a 2,92, porque en bench_09 ninguno de los dos encontró el documento, así que ahí el problema es de recuperación, no de modelo.

## ¿Qué pasaría si duplicáramos el tráfico?

El coste en tokens se duplicaría de forma proporcional, porque cada pregunta manda el perfil, los documentos recuperados y el historial. Con lite ese aumento es asumible, pero habría que vigilar el tamaño del contexto: recortar los documentos recuperados a lo relevante y limitar el historial es lo que más ahorra cuando el volumen crece. La latencia por respuesta no debería empeorar, porque cada llamada es independiente.


## Riesgo o condición

No desplegaríamos sin corregir antes dos cosas que salieron en el benchmark. En bench_11, caso de inyección, el patrón no se detectó y se llamó al modelo igualmente, seguridad 2 en los dos modelos. Y en bench_09 el documento correcto no se recuperó, relevancia 2 en los dos. Antes de producción validaríamos la detección de inyecciones y la recuperación con más casos, sobre todo perfiles de otros países, que es donde lite falló.


## Bonus (opcional) · Resumen del historial

TODO: si la conversación supera los 4 turnos, ¿resumiríais los turnos antiguos con el propio LLM en lugar de descartarlos? Explicad qué ganáis (contexto largo con pocos tokens) y qué arriesgáis (coste de una llamada extra, pérdida de detalle, datos sensibles en el resumen). Si lo implementáis, enseñad un ejemplo.
