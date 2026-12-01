# Series de tiempo de las encuestas

Desde la versión 2026.11.0, los indicadores de la Encuesta de Hogares (EH) y de la Encuesta Continua de Empleo del cuarto trimestre (ECE 4T) tienen datos de 2021 a 2025. Este documento explica cómo se calcularon y cuándo un año falta.

## Cómo se calculan

1. Los microdatos se descargan del Archivo Nacional de Datos del INE (ANDA, anda.ine.gob.bo; requiere una cuenta gratuita y una solicitud por base) y, para la ECE, de la página de metadatos y microdatos del INE. `herramientas/convertir_microdatos.py` los convierte a parquet con los nombres de archivo de la versión vigente (`EH{año}_Persona.parquet`, `ECE_4T{año}.parquet`). Las carpetas se declaran en `config.local.toml` como `eh2021`, `eh2022`, …, `ece_4t2021`, …
2. `eh.py` y `ece.py` leen la gestión de las variables de entorno `OBSERVATORIO_GESTION_EH` y `OBSERVATORIO_GESTION_ECE` (2025 por omisión).
3. `armonizacion_eh.py` y `armonizacion_ece.py` traducen, para cada año, los nombres y códigos de las preguntas a los de 2025. El código de cada indicador no cambia.
4. `series.py` recalcula primero la gestión vigente y la compara celda por celda con `resultados.csv`. **Solo si coincide exactamente** agrega los años anteriores. Así una serie se publica únicamente cuando el mismo código reproduce la cifra vigente.

```bash
python herramientas/convertir_microdatos.py ~/microdatos_ine ~/microdatos_parquet
python series.py eh 2021 2022 2023 2024 2025
python series.py ece 2021 2022 2023 2024 2025
python agregados.py eh 2021 2022 2023 2024 2025
python agregados.py ece 2021 2022 2023 2024 2025
python vista/construir_calidad.py
```

`series_eh.json` y `series_ece.json` registran, para cada indicador, qué años se agregaron y por qué se omitió cada año faltante.

## Factores de expansión

El INE publicó, en las bases de 2021 a 2024, factores de expansión reajustados con las proyecciones de población revisión 2025 (`Factor_Rev2025` y `ponderador_Rev2025` en la EH; `fact_trim_act` en la ECE). Son los mismos que usa la EH 2025. Las series usan esos factores para que todos los años se expandan a la misma base de población.

Por eso, algunas cifras de 2021 a 2024 difieren en décimas de las publicadas originalmente por el INE. Por ejemplo, la pobreza moderada de toda la población en 2024 es 37,7% con el factor original (la cifra oficial) y 38,1% con el factor reajustado.

## Validación

| Comprobación | Resultado |
|---|---|
| Recalcular 2025 con el código del observatorio | Idéntico en los 28 indicadores de la EH y en los 23 de la ECE |
| Pobreza moderada y extrema de toda la población con el factor original (EH) | 2021: 36,4% y 11,1%; 2024: 37,7% y 12,9%. Coinciden con las cifras oficiales del INE (36,4% y 11,1% en 2021; 37,7% y 12,8% en 2024) |
| Desocupación urbana, 14 años o más (ECE 4T) | 2023: 3,9%; 2024: 3,3%; 2025: 2,3%. Coinciden con las cifras oficiales del INE |
| Etiquetas de preguntas y de respuestas | Revisadas año por año contra los diccionarios del INE (`armonizacion_eh.py`) |

## Años que faltan y por qué

| Indicadores | Años omitidos | Motivo |
|---|---|---|
| Razones para no matricularse (i023 a i026) | 2021, 2022 | En 2021 las razones incluían categorías de la pandemia; en 2022 no se preguntó |
| Interrupción del año educativo (i027) | 2021 | Razones con categorías de la pandemia |
| Frecuencia de uso de internet (i032) | 2021 | Otras categorías de frecuencia |
| Inseguridad alimentaria y hambre (i092, i093), continuidad del agua (i088) | 2021 | Otra escala de inseguridad alimentaria y otra numeración del módulo de vivienda |
| Victimización (i140) | 2021, 2022 | En 2021 la lista de delitos tenía 14 categorías distintas; en 2022 no tenía la categoría de agresiones y la victimización salía en la mitad que en 2023 |
| Sanción por discriminación (i138), denuncia de delitos (i141) | 2022 | No se preguntó en la boleta reducida de 2022 |
| Seguro de salud, aporte a la jubilación, vacaciones y aguinaldo (i063 a i066) | 2021 | No se preguntó en el cuarto trimestre de 2021 |
| Medio de recepción de remesas (i094) | 2021 a 2024 | Pregunta nueva en 2025 |
| Carga del alquiler (i085), gasto en salud (i103), ingreso laboral mensual y por hora (i074, i075), ingreso según educación (i077) | 2021 a 2024 | Montos en bolivianos corrientes: compararlos requiere deflactar por el IPC. Pendiente. La brecha de ingresos por sexo (i076) sí tiene serie porque es un porcentaje |

## Cambios de definición

- **Victimización (i140).** El cálculo anterior contaba los códigos 1 a 6 de la EH 2025, que incluyen la violencia familiar (6) y excluyen "otros hechos delictivos" (7), aunque la definición dice "u otro hecho delictivo". Ahora cuenta 1 a 5 y 7. La violencia familiar se excluye porque solo se pregunta desde 2025 y rompería la serie. El valor de Bolivia en 2025 pasa de 14,5% a 14,3%.
- **Motivos de discriminación (i136).** El orden de las letras de la pregunta cambió en 2023 (por ejemplo, "a" era orientación sexual en 2021 y 2022 y es color de piel desde 2023). La armonización asigna cada motivo por su etiqueta, no por su letra.
- **Victimización 2023-2024.** Los códigos de "otros hechos" y "ninguno" se recodifican a los de 2025.
- **Discriminación 2025.** La pregunta pasó de "¿ha sido discriminado por…?" a "¿ha sufrido actos de racismo y/o discriminación por…?". El porcentaje total casi no cambió (13,3% en 2024 y 12,5% en 2025), pero el peso de algunos motivos sí (religión y condición económica bajan; color de piel sube). Conviene leer el cambio de motivos entre 2024 y 2025 con cautela.
- **Interrupción del año educativo (i027).** La categoría "vacación o receso" depende del mes de la entrevista: en 2025 sube a 33%, frente a 14% a 18% en años anteriores. No indica abandono.
- **Muestras pequeñas.** Algunos indicadores se calculan sobre pocos casos (por ejemplo, sanción por discriminación en 2021: 37 denuncias en toda la muestra). La página marca esos valores como "muestra insuficiente".
- **Razón para no buscar trabajo (ECE).** En 2021 a 2023 había una categoría "por la pandemia"; se suma a "otra razón".

## Pendiente

- EDSA 2016 frente a EDSA 2023: los microdatos ya están descargados, pero los cuestionarios difieren mucho y la armonización de los 45 indicadores de salud requiere revisión pregunta por pregunta.
- Censo 2012 frente a Censo 2024: el INE publica los microdatos del censo en una plataforma externa (REDATAM), que hay que gestionar aparte.
- Años 2016 a 2020 de la EH y la ECE.
