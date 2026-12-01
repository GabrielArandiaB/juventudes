# Fuentes y bases de población

El observatorio combina un censo y tres encuestas. Cada una mide a la juventud en un momento distinto y con una población de referencia distinta. Este documento explica qué se puede comparar y qué no.

## Fuentes

| Fuente | Periodo de referencia | Tipo | Nivel territorial más fino | Jóvenes de 16 a 28 años (total que suma la fuente) |
|---|---|---|---|---|
| Censo de Población y Vivienda 2024 | Marzo de 2024 | Enumeración completa | Municipio | 2.627.109 |
| Encuesta de Demografía y Salud (EDSA) 2023 | 2023 | Muestra de hogares | Departamento | 2.536.565 (−3,4% frente al censo) |
| Encuesta de Hogares (EH) 2025 | Segundo semestre de 2025 | Muestra de hogares | Departamento | 2.402.222 (−8,6% frente al censo) |
| Encuesta Continua de Empleo (ECE) 4T-2025 | Octubre a diciembre de 2025 | Muestra de hogares, trimestral | Departamento | Se usa para indicadores de ocupados y desocupados |

Los totales de las encuestas son la suma de sus factores de expansión en el indicador con la base más amplia (`i096` en la EDSA, `i031` en la EH). Difieren del censo porque cada encuesta expande su muestra con proyecciones de población propias.

## Reglas para combinar fuentes

1. **Usar porcentajes, no totales, de las encuestas.** Para estimar cuántas personas están en una situación, multiplicar el porcentaje de la encuesta por la población del censo 2024 del mismo territorio y grupo. Así lo hacen los reportes departamentales.
2. **No sumar ni restar indicadores de fuentes distintas.** Por ejemplo, el desempleo de la ECE y la asistencia escolar del censo no describen a las mismas personas ni el mismo momento.
3. **Las encuestas no tienen dato municipal.** Un municipio solo puede citar el valor de su departamento y debe decirlo.
4. **Revisar la precisión antes de comparar.** Un valor de encuesta con cv mayor a 30% o con menos de 30 casos no se usa para comparar territorios ni para decidir. La página muestra esa etiqueta en cada indicador.
5. **Fechas distintas.** El censo es de marzo de 2024, la EDSA de 2023 y la EH y la ECE de 2025. Si se presentan juntos, indicar el año de cada cifra.

## Criterios de precisión

| Etiqueta | Criterio |
|---|---|
| Confiable | cv de hasta 15% y al menos 30 casos |
| Usar con cautela | cv entre 15% y 30% |
| No confiable | cv mayor a 30% |
| Muestra insuficiente | menos de 30 casos en la muestra |

`resultados.csv` trae el cv de cada celda fina (departamento × área × edad × sexo), pero el cv de un agregado, como un departamento completo, no se obtiene sumando celdas: depende del diseño muestral. Para la Encuesta de Hogares y la ECE, `agregados.py` vuelve a estimar cada indicador por Bolivia, departamento, área y sexo con los microdatos y el diseño (estrato y UPM), y guarda el resultado en `agregados.csv`. Para la EDSA, cuyos microdatos no se volvieron a procesar, el cv se aproxima con un efecto de diseño de 2,5, el percentil 75 del observado en los agregados exactos de la EH y la ECE. La edad por tramos también es aproximada.

Al comparar ambos métodos se vio que una aproximación simple subestima mucho el error en algunos indicadores. Por ejemplo, en el uso de internet de La Paz el cv exacto es 2,9% y una aproximación con efecto de diseño 2 daba 1,3%.

## Rango de edad

Los indicadores cubren de 16 a 28 años, la definición de la Ley 342 de la Juventud. Para comparar con estadísticas internacionales (15 a 24 años, Naciones Unidas), la página permite ver el tramo de 16 a 24. La edad 15 no está en los resultados actuales; incluirla requiere recalcular desde los microdatos.
