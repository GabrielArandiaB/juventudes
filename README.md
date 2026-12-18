# Observatorio Plurinacional de la Juventud

Sitio del Observatorio Plurinacional de la Juventud, de la Dirección Plurinacional de la Juventud. Reúne en un solo lugar los datos oficiales (indicadores, mapa por municipio y departamento, series 2021–2025) y la evidencia de estudios sobre la juventud.

Este proyecto reúne indicadores sobre las condiciones de vida de las personas jóvenes de 16 a 28 años en Bolivia.

Su objetivo es facilitar el análisis de la situación de las juventudes y aportar evidencia para diseñar políticas públicas. Cada indicador reúne su definición, el código que lo produce y una tabla de resultados.

## Alcance actual

Los indicadores utilizan estas fuentes:

- Censo de Población y Vivienda 2024.
- Encuesta de Demografía y Salud 2023.
- Encuesta de Hogares 2021 a 2025.
- Encuesta Continua de Empleo del cuarto trimestre de 2021 a 2025.
- Indicadores ODS de los Censos 2012 y 2024 publicados por el INE, recopilados en [mauforonda/ods-cpv](https://github.com/mauforonda/ods-cpv).
- Registro de Unidades Educativas y Sistema de Información Educativa del Ministerio de Educación, recopilados en [mauforonda/unidades_educativas_bolivia](https://github.com/mauforonda/unidades_educativas_bolivia).
- Candidaturas y resultados electorales del Órgano Electoral Plurinacional, recopilados en [mauforonda/elecciones2025](https://github.com/mauforonda/elecciones2025).
- Registros del Sistema Nacional de Información en Salud (SNIS) de 2015 a 2025, ordenados por Mauricio Foronda en [mauforonda/snis](https://github.com/mauforonda/snis) y leídos con `snis.py`. Son registros administrativos de atenciones, no encuestas.
- Dossier de Estadísticas Sociales y Económicas de UDAPE (datos del Ministerio de Educación por departamento, 2000 a 2022).
- Series nacionales de la OIT (ILOSTAT), la CEPAL (CEPALSTAT), la UNESCO (UIS) y la base mundial de los ODS (ONUSIDA, Banco Mundial), de 2000 a 2025, guardadas en `fuentes_externas/` y leídas con `externas.py`. `fuentes_externas/README.md` es el mapeo completo de fuentes: lo que se usa y lo que se encontró y quedó fuera.

Los indicadores de la Encuesta de Hogares y de la Encuesta Continua de Empleo tienen series de 2021 a 2025 cuando la pregunta es comparable entre años. `docs/series.md` explica la armonización, la validación y los años que faltan. `docs/fuentes_y_bases.md` explica cómo combinar las fuentes. `CHANGELOG.md` registra cada versión y `CITATION.cff` dice cómo citar los datos.

Los microdatos del INE no se incluyen en este repositorio: sus términos de uso prohíben redistribuirlos. Solo se publican resultados agregados.

## Estructura

```text
indicadores/        Indicadores, fichas y resultados
diccionarios/       Definiciones compartidas
comun.py            Operaciones generales
armonizacion_eh.py  Equivalencias entre años de la EH
armonizacion_ece.py Equivalencias entre años de la ECE
series.py           Cálculo y validación de series de tiempo
docs/               Fuentes, bases de población y series
cpv.py              Lectura y armonización del censo
edsa.py             Lectura y armonización de la EDSA
eh.py               Lectura y armonización de la EH
ece.py              Lectura y armonización de la ECE
snis.py             Lectura de los registros del SNIS (salud)
ods_cpv.py          Indicadores ODS de los Censos 2012 y 2024 por municipio
rue.py              Unidades educativas, matrícula y abandono (Ministerio de Educación)
encuestas.py        Operaciones comunes para encuestas
vista/              Sitio del observatorio: inicio, datos y mapa, por departamento,
                    evidencia, todos los indicadores y metodología
validar.py          Controles de calidad que se ejecutan antes de cada publicación
cifras_congeladas.json Huellas de los resultados de la versión vigente
config.example.toml Plantilla de rutas a las fuentes
```

`indicadores/` tiene una organización plana. Los módulos de la raíz reúnen definiciones y operaciones compartidas entre indicadores.

## Estructura de un indicador

Cada indicador tiene una carpeta identificada por su código y nombre:

```text
indicadores/i001_poblacion_joven/
├── calcular.py
├── ficha.json
└── resultados.csv
```

- `calcular.py` lee las fuentes y produce el resultado.
- `ficha.json` describe el objetivo, la definición, la población, el método y los campos.
- `resultados.csv` contiene la tabla publicada.

### Ficha del indicador

`ficha.json` contiene los metadatos necesarios para interpretar el resultado:

| Campo | Contenido |
|---|---|
| `codigo` | Identificador del indicador. |
| `nombre` | Nombre breve. |
| `objetivo` | Pregunta o necesidad que atiende. |
| `definicion_conceptual` | Significado de la medida. |
| `poblacion_objetivo` | Personas u hogares incluidos. |
| `descripcion_operativa` | Forma general de construir la medida. |
| `unidad_medida` | Unidad en que se expresa el resultado. |
| `fuente` | Base y tablas utilizadas. |
| `desagregaciones` | Dimensiones disponibles en la tabla. |
| `temas` | Temas asociados mediante sus claves. |
| `espacios_politica` | Espacios de política asociados mediante sus claves. |
| `campos` | Nombre y descripción de cada columna de `resultados.csv`. |
| `metodo` | Variables, reglas y operaciones aplicadas. |

## Diccionarios comunes

`diccionarios/` reúne definiciones utilizadas por varios indicadores:

| Archivo | Contenido |
|---|---|
| `municipios.csv` | Códigos y nombres de municipios y departamentos vigentes en 2024. |
| `area.csv` | Equivalencias de área urbana y rural entre fuentes. |
| `sexo.csv` | Equivalencias de sexo entre fuentes. |
| `temas.json` | Temas usados para describir y reunir indicadores. |
| `espacios_politica.json` | Ámbitos de política pública relacionados con los indicadores. |

Las fichas guardan las claves de `temas.json` y `espacios_politica.json`. Cada entrada de estos diccionarios contiene un nombre y una descripción.

## Uso local

Instala los paquetes requeridos:

```bash
python -m pip install -r requirements.txt
```

Copia la plantilla de configuración y completa las rutas a las fuentes:

```bash
cp config.example.toml config.local.toml
```

Ejecuta un indicador desde la raíz del observatorio:

```bash
python -m indicadores.i001_poblacion_joven.calcular
```

La ejecución valida la ficha y reemplaza `resultados.csv` con la tabla calculada.

## Controles de calidad

`python validar.py` revisa todos los indicadores y los datos del sitio. Se ejecuta antes de cada publicación: si un control falla, la publicación se detiene.

Cuando una cifra cambia a propósito (datos nuevos o una corrección), hay que subir la versión en `CHANGELOG.md`, explicar el cambio y ejecutar `python validar.py --congelar` para guardar las huellas de la nueva versión. Sin ese paso, el control "cifras congeladas" detiene la publicación.

## Gráficos para informes

`herramientas/graficos.py` hace gráficos estáticos de cualquier indicador para usar en documentos de Word o PDF, con las mismas cifras que muestra el sitio:

```bash
python herramientas/graficos.py i038 i078            # PNG en la carpeta graficos/
python herramientas/graficos.py i038 --formato svg   # SVG, para editar o ampliar sin perder calidad
python herramientas/graficos.py i038 --sin-titulo    # sin título ni fuente, para informes que los ponen aparte
python herramientas/graficos.py i038 --tipos mapa    # solo uno de los tipos: departamentos, brechas, serie o mapa
```

Necesita pandas y matplotlib. Usa la letra Lato si está instalada. En cada publicación se generan todos los gráficos y se ofrecen en la página de Datos abiertos.

## Aviso de publicaciones del INE

El workflow «Vigilar publicaciones del INE» (`.github/workflows/vigilar_ine.yml`) corre cada lunes. `herramientas/vigilar_ine.py` revisa el catálogo de documentos del INE y su Archivo Nacional de Datos, y si hay algo nuevo sobre la Encuesta de Hogares, la Encuesta Continua de Empleo, la EDSA, los censos o la pobreza, abre un issue en el repositorio. Lo ya visto queda en `herramientas/ine_visto.json`. También se puede correr a mano desde la pestaña Actions.

## Revisión de fuentes externas

El workflow «Revisar fuentes externas» (`.github/workflows/revisar_externas.yml`) corre el día 3 de cada mes. `herramientas/descargar_externas.py --revisar` vuelve a descargar las series de la OIT, la CEPAL, la UNESCO, la ONU y UDAPE y las compara con las de `fuentes_externas/`; si alguna cambió, abre un issue. Para actualizarlas: `python herramientas/descargar_externas.py`, volver a calcular los indicadores (`PYTHONPATH=. python indicadores/<carpeta>/calcular.py`), subir la versión y congelar las cifras.
