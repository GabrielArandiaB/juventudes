# Fuentes externas: mapeo y datos descargados

Esta carpeta guarda las series que el Observatorio toma de organismos del Estado
distintos del INE y de organismos multilaterales. Cada archivo es una tabla
ancha (una fila por serie, una columna por año) filtrada a Bolivia, tal como la
publica la fuente. `externas.py` las lee y `herramientas/descargar_externas.py`
las vuelve a descargar. El flujo `revisar_externas` de GitHub Actions las
compara cada mes con la fuente y abre un issue si alguna cambió.

Revisión: diciembre de 2026.

## Lo que se usa

| Archivo | Fuente | Qué contiene | Años | Indicador |
| --- | --- | --- | --- | --- |
| `oit/UNE_TUNE_SEX_AGE_NB_A.csv`, `oit/EAP_TEAP_SEX_AGE_NB_A.csv` | OIT, ILOSTAT | Desocupados y fuerza de trabajo (miles) por sexo y edad quinquenal | 2008–2025 | i166 |
| `oit/EMP_NIFL_SEX_AGE_NB_A.csv`, `oit/EMP_TEMP_SEX_AGE_NB_A.csv` | OIT, ILOSTAT | Empleo informal y empleo total (miles) por sexo y edad | 1999–2025 (se usa desde 2008) | i167 |
| `cepal/3341_pobreza_edad.csv` | CEPAL, CEPALSTAT 3341 | Pobreza y pobreza extrema por edad, sexo y área | 2001–2025 | i168, i169 |
| `cepal/3469_nini_motivo.csv`, `cepal/5699_nini_etnia.csv` | CEPALSTAT 3469 y 5699 | Jóvenes de 15 a 24 que no estudian ni están ocupados, por motivo y por pueblo indígena | 2000–2025 | i170 |
| `cepal/1219_anios_estudio_15_24.csv` | CEPALSTAT 1219 | Años de estudio de 15 a 24 años | 2000–2025 | i171 |
| `cepal/143_asistencia_quintil.csv` | CEPALSTAT 143 | Asistencia escolar de 13 a 19 y 20 a 24 años por quintil y área | 2000–2025 | i172 |
| `cepal/5338_aporta_prevision.csv` | CEPALSTAT 5338 | Ocupados que aportan a pensiones por edad | 2018–2025 | i173 |
| `cepal/3343_sin_ingresos.csv` | CEPALSTAT 3343 | Población sin ingresos propios por edad | 2000–2025 | i174 |
| `cepal/3267_pensado_migrar.csv` | Latinobarómetro vía CEPALSTAT 3267 | Pensó en irse a vivir a otro país, por edad | 2002–2024 | i175 |
| `cepal/4789_poblacion_quinquenal.csv` | CEPAL-CELADE, CEPALSTAT 4789 | Población por edad quinquenal, estimaciones y proyecciones | 1950–2100 | i176 |
| `unesco/conclusion_secundaria_superior.csv` | UNESCO, UIS (ODS 4.1.2) | Conclusión de la secundaria superior por sexo, área y quintil | 2000–2025 | i177 |
| `onu/SH_HIV_INCD.csv` | ONUSIDA vía base mundial de los ODS (3.3.1) | Nuevas infecciones por VIH por 1.000, 15 a 24 años | 2000–2024 | i178 |
| `onu/FB_BNK_ACCSS.csv` | Banco Mundial, Global Findex, vía ODS (8.10.2) | Cuenta financiera, 15 a 24 y 25 o más | 2011–2024 | i179 |
| `udape/c070304_abandono_secundaria.csv`, `udape/c070302_matricula_secundaria.csv` | UDAPE, Dossier 2023 (Ministerio de Educación) | Tasa de abandono y matrícula de secundaria por departamento y sexo | 2000–2022 | i161 |
| `udape/c070314_termino_neta_6to_secundaria.csv` | UDAPE, Dossier 2023 | Tasa de término neta de sexto de secundaria por departamento y sexo | 2012–2022 | i162 |

Además, del Sistema Nacional de Información en Salud (SNIS, Ministerio de
Salud y Deportes, ordenado por M. Foronda) salen i163 (hechos de tránsito),
i164 (violencia sexual atendida) e i165 (nuevas usuarias de anticonceptivos)
para adolescentes de 15 a 19 años, por municipio y año (2015–2025). Se leen
directamente con `snis.py`.

## Lo que se encontró y no se usó (todavía)

| Fuente | Qué hay | Por qué no |
| --- | --- | --- |
| CEPALSTAT 4676, 4677, 5495, 5453, 4675 | Pobreza, desocupación, participación e ingreso por departamento y edad | Solo 2021–2023: el Observatorio ya los calcula con los microdatos de la Encuesta de Hogares 2021–2025 para 16 a 28 años. |
| CEPALSTAT 2119 | Secundaria completa de 20 a 24 años por sexo y área | Repite lo que mide i177 (UNESCO), que además tiene el quintil de ingreso. |
| CEPALSTAT 5246 | Víctimas de homicidio por sexo y edad | Tasas muy inestables en los grupos jóvenes (pocos casos), 2015–2023 con huecos. |
| UNESCO UIS `ROFST.H.3`, `LR.AG15T24` | Fuera de la escuela en edad de secundaria superior; alfabetización de 15 a 24 | La alfabetización está en techo (99%); la tasa de fuera de la escuela cubre sobre todo a menores de 18. |
| UNESCO UIS `GER.5T8` | Matrícula bruta en educación superior | Bolivia no reporta datos administrativos de educación superior a la UNESCO. |
| ODS `SP_DYN_MRBF18`, `VC_VAW_SXVLN`, `SE_ADT_ACTS` | Unión antes de los 18, violencia sexual antes de los 18, habilidades digitales | Un solo año (EDSA 2023 o EH 2018): se puede calcular con los microdatos que ya usa el Observatorio. |
| ODS `SH_STA_SCIDE` | Suicidio | Sin desagregación por edad para Bolivia. |
| SNIS, VIH reactivo en población general | Casos por municipio, sexo y edad | Saltos de un año a otro poco creíbles (por ejemplo 2016 y 2023-2024): se prefirió la estimación de ONUSIDA. |
| SNIS, píldora anticonceptiva de emergencia | Por edad, 2010–2025 | Queda como candidata; se priorizó el total de nuevas usuarias. |
| Censo 2012 y 2024, ODS del INE (ods-cpv) | Paridez media de mujeres de 15 a 19 años | El INE la publica redondeada a un decimal (0,1, 0,2…): no distingue municipios. |
| UDAPE, Dossier 2023, cap. VII | Cobertura neta, promoción y reprobación por departamento; feminicidios, violencia sexual contra menores de 18 (Fiscalía), denuncias a la Policía, población penitenciaria | Candidatas para una siguiente fase. La violencia sexual contra menores de 18 (cuadro 7.7.20, 2013–2021) no tiene población de referencia en el Observatorio. |
| Banco Mundial, API de indicadores (WDI) | Fecundidad adolescente, desempleo juvenil modelado, etc. | La API no respondió desde el navegador en esta revisión; las mismas series están en CEPAL, OIT y la base de los ODS. |
| ONU, División de Población (WPP) | Población y fecundidad por edad | Su API pide una clave; se usaron las estimaciones equivalentes de CEPAL-CELADE. |
| OMS, Observatorio Mundial de la Salud | Suicidio y otras causas de muerte por edad | Su API no permite consultas desde el navegador; pendiente de revisar desde GitHub Actions. |
| INE | Encuestas y censos | Ya es la fuente principal del Observatorio (microdatos). Candidatas para procesar en una siguiente fase: Encuesta de Prevalencia y Características de la Violencia contra las Mujeres 2016 y registros de estadísticas vitales. |

## Reportes de organismos internacionales

Los reportes sobre juventud en Bolivia del Banco Mundial, la CAF, las agencias
de Naciones Unidas (UNICEF, UNFPA, PNUD) y la cooperación se apoyan casi
siempre en estas mismas bases (Encuesta de Hogares procesada por CEPAL, OIT o
UNESCO; EDSA; Censo). Por eso se tomaron los datos de las bases, que tienen
series completas y se actualizan, y no de los cuadros de cada reporte. Los
estudios con resultados propios (encuestas de opinión, estudios cualitativos)
van a la sección Evidencia.
