"""Series de fuentes externas guardadas en `fuentes_externas/`.

Son tablas publicadas por organismos del Estado y multilaterales (UDAPE, OIT,
CEPAL, UNESCO, ONU), descargadas tal como las publica cada fuente y guardadas
en formato ancho: una fila por serie y una columna por año. La columna
`serie` junta las desagregaciones separadas por `|` (por ejemplo
`F|Y15-19` o `P|15 a 24|T|N`). Las líneas que empiezan con `#` son notas
de la descarga. `herramientas/descargar_externas.py` explica de dónde sale
cada archivo y los vuelve a descargar.

Los indicadores de nivel nacional escriben una fila por año y combinación de
desagregaciones, con `total` en las columnas que no se desagregan:

    gestion, grupo, sexo, area, ..., valor

Así el sitio puede dibujar la serie de Bolivia (la fila con todo en `total`)
y, al lado, las líneas por sexo, área u otra desagregación.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from comun import BASE_DIR

CARPETA = BASE_DIR / "fuentes_externas"
SEXO = {"T": "total", "F": "mujer", "M": "hombre", "BOTHSEX": "total", "FEMALE": "mujer", "MALE": "hombre"}
AREA = {"N": "total", "U": "urbana", "R": "rural"}


def leer_ancho(relativa: str) -> pd.DataFrame:
    """Devuelve la tabla en formato largo: serie, k0, k1, ..., anio, valor."""

    tabla = pd.read_csv(CARPETA / relativa, comment="#", dtype={"serie": str})
    largo = tabla.melt(id_vars="serie", var_name="anio", value_name="valor").dropna(subset=["valor"])
    largo["anio"] = largo["anio"].astype(str).str[:4].astype(int)
    largo["valor"] = largo["valor"].astype(float)
    partes = largo["serie"].str.split("|", expand=True)
    for i in partes.columns:
        largo[f"k{i}"] = partes[i]
    return largo.reset_index(drop=True)


def escribir_nacional(datos: pd.DataFrame, ruta: Path, dimensiones: list[str], decimales: int = 2) -> None:
    """Escribe una tabla nacional con las columnas en orden y una fila total por año.

    `dimensiones` son las columnas de desagregación, en el orden en que se
    muestran. Las que faltan se llenan con `total`.
    """

    datos = datos.copy()
    for d in dimensiones:
        if d not in datos:
            datos[d] = "total"
        datos[d] = datos[d].fillna("total").astype(str)
    medidas = [c for c in ("numerador", "denominador") if c in datos]
    columnas = ["gestion", *dimensiones, *medidas, "valor"]
    sobrantes = [c for c in datos.columns if c not in columnas]
    if sobrantes:
        raise ValueError(f"Columnas no esperadas: {sobrantes}")
    datos = datos[columnas]
    if datos.duplicated(subset=["gestion", *dimensiones]).any():
        raise ValueError("Hay filas repetidas para el mismo año y desagregación")
    totales = datos[(datos[dimensiones] == "total").all(axis=1)]
    sin_total = sorted(set(datos["gestion"]) - set(totales["gestion"]))
    if sin_total:
        raise ValueError(f"Faltan las filas de Bolivia (todo en total) para los años {sin_total}")
    datos["valor"] = datos["valor"].round(decimales)
    for c in medidas:
        datos[c] = datos[c].round(1)
    datos = datos.sort_values(["gestion", *dimensiones]).reset_index(drop=True)
    temporal = ruta.with_suffix(".tmp")
    datos.to_csv(temporal, index=False)
    temporal.replace(ruta)
