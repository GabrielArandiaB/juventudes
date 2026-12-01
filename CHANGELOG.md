# Cambios

Las versiones usan el formato `AAAA.MM.n`. Cada versión congela los resultados publicados: si una cifra cambia, cambia la versión y se explica aquí.

## 2026.11.0 (30 de noviembre de 2026)

### Agregado

- **Series de tiempo 2021–2025** para los 28 indicadores de la Encuesta de Hogares y los de la Encuesta Continua de Empleo (cuarto trimestre), con los factores de expansión reajustados por el INE (revisión 2025). Antes de agregar años anteriores, el código recalcula 2025 y solo continúa si reproduce exactamente la cifra publicada. Ver `docs/series.md`.
- `armonizacion_eh.py` y `armonizacion_ece.py`: equivalencias de preguntas y códigos entre años. `series.py`: cálculo y validación de las series.
- La página muestra la evolución de cada indicador con su rango probable y dice si el cambio supera el margen de error. El panorama por departamento incluye el cambio entre el primer y el último año.
- `agregados.py` y `agregados.csv`: estimaciones de Bolivia, departamento, área y sexo con el coeficiente de variación exacto del diseño muestral, para la EH y la ECE de 2021 a 2025.
- Precisión de las encuestas en la página: cada indicador de encuesta muestra el valor de Bolivia, de cada departamento, área, sexo y tramo de edad con su rango probable al 95% y una etiqueta de confiabilidad (confiable, usar con cautela, no confiable, muestra insuficiente). En la tabla de resultados, los cv mayores a 0,30 se marcan en rojo.
- Selector de edad (16–28, 16–24, 25–28, 16–18, 19–24) para los gráficos de todos los indicadores que tienen la edad desagregada. El tramo 16–24 permite comparar con la definición de Naciones Unidas (15–24), salvo por la edad 15, que los cálculos actuales no incluyen.
- Avisos automáticos por indicador: valores en techo o piso, pares redundantes y posibles errores de cálculo.
- Página "Panorama para decidir": por departamento, los indicadores ordenados según cuánto se alejan del promedio de Bolivia, con brechas rural–urbana y mujeres–hombres.
- Página "Fuentes, versión y cita", `CITATION.cff` y este registro de cambios.
- `docs/fuentes_y_bases.md`: periodo, población y totales de cada fuente, y cómo combinarlas.
- El repositorio de datos se declara en `vista/index.html` (`<meta name="repositorio">`), para que una copia institucional lea sus propios archivos.

### Corregido

- `i140_victimizacion_delictiva` excluía "otros hechos delictivos" (código 7) aunque su definición los incluye, e incluía la violencia familiar, que solo se pregunta desde 2025. Ahora cuenta los códigos 1 a 5 y 7. Bolivia 2025: de 14,5% a 14,3%.

### Problemas detectados (sin corregir todavía)

- `i101_falta_atencion_problema_salud` vale 100% en todas las celdas: el numerador coincide con el denominador. El filtro de `HS03_0035_V` debe revisarse con los microdatos de la EDSA 2023. Hasta entonces, la página lo marca como "Revisar cálculo" y el panorama lo excluye.
