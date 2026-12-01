#!/usr/bin/env python3
"""Calcula series de tiempo de los indicadores de encuesta.

Ejecuta el `calcular()` de cada indicador para varias gestiones, cambiando la
gestión con variables de entorno, y une los resultados en `resultados.csv`.

Antes de agregar años anteriores, recalcula la gestión publicada y la compara
con `resultados.csv`. Si no coincide, el indicador no se toca: así una serie
solo se publica si el mismo código reproduce exactamente la cifra vigente.

Uso:
    python series.py eh 2021 2022 2023 2024 2025
    python series.py ece 2021 2022 2023 2024 2025
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
INDICADORES = BASE / "indicadores"
VARIABLE_GESTION = {"eh": "OBSERVATORIO_GESTION_EH", "ece": "OBSERVATORIO_GESTION_ECE"}
MODULO = {"eh": ("from eh import",), "ece": ("from ece import", "from empleo_ece import")}
TOLERANCIA = 1e-6

EJECUTAR = """
import runpy, sys
sys.path.insert(0, {base!r})
modulo = runpy.run_path({ruta!r}, run_name="serie")
modulo["calcular"]().to_parquet({salida!r}, index=False)
"""


def calcular(ruta: Path, fuente: str, gestion: int, dimensiones: str | None = None) -> pd.DataFrame | str:
    with tempfile.TemporaryDirectory() as carpeta:
        salida = Path(carpeta) / "r.parquet"
        entorno = {**os.environ, VARIABLE_GESTION[fuente]: str(gestion)}
        if dimensiones:
            entorno["OBSERVATORIO_DIMENSIONES"] = dimensiones
        proceso = subprocess.run(
            [sys.executable, "-c", EJECUTAR.format(base=str(BASE), ruta=str(ruta), salida=str(salida))],
            cwd=BASE, env=entorno, capture_output=True, text=True,
        )
        if proceso.returncode:
            ultima = proceso.stderr.strip().splitlines()[-1] if proceso.stderr.strip() else "error"
            return ultima
        return pd.read_parquet(salida)


def claves(datos: pd.DataFrame) -> list[str]:
    numericas = {"observaciones", "numerador", "denominador", "valor", "cv", "poblacion_estimada",
                 "hogares_estimados", "media", "mediana", "cv_media", "cv_mediana"}
    return [c for c in datos.columns if c not in numericas and not c.startswith(("cv_", "media_", "mediana_",
                                                                                     "observaciones_", "poblacion_",
                                                                                     "brecha_"))]


def normalizar(datos: pd.DataFrame) -> pd.DataFrame:
    datos = datos.copy()
    for columna in claves(datos):
        datos[columna] = datos[columna].astype("string").str.replace(r"\.0$", "", regex=True)
    return datos


def coincide(publicado: pd.DataFrame, recalculado: pd.DataFrame) -> tuple[bool, str]:
    publicado, recalculado = normalizar(publicado), normalizar(recalculado)
    llaves = claves(publicado)
    unido = publicado.merge(recalculado, on=llaves, how="outer", suffixes=("_p", "_r"), indicator=True)
    if not (unido["_merge"] == "both").all():
        return False, f"{(unido['_merge'] != 'both').sum()} filas no coinciden en sus claves"
    valores = [c for c in publicado.columns if c not in llaves]
    for columna in valores:
        a = pd.to_numeric(unido[f"{columna}_p"], errors="coerce")
        b = pd.to_numeric(unido[f"{columna}_r"], errors="coerce")
        diferencia = ((a - b).abs() > TOLERANCIA * (1 + a.abs())) & ~(a.isna() & b.isna())
        if diferencia.any():
            return False, f"{columna}: {int(diferencia.sum())} celdas distintas"
    return True, "idéntico"


def main() -> None:
    fuente, *anios = sys.argv[1:]
    anios = sorted(int(a) for a in anios)
    publicada = max(anios)
    informe = {}
    for ruta in sorted(INDICADORES.glob("i*_*/calcular.py")):
        if not any(marca in ruta.read_text(encoding="utf-8") for marca in MODULO[fuente]):
            continue
        slug = ruta.parent.name
        archivo = ruta.parent / "resultados.csv"
        publicado = pd.read_csv(archivo)
        actual = publicado[publicado["gestion"] == publicada]
        recalculado = calcular(ruta, fuente, publicada)
        if isinstance(recalculado, str):
            informe[slug] = {"estado": "error_validacion", "detalle": recalculado}
            print(slug, "ERROR", recalculado)
            continue
        ok, detalle = coincide(actual, recalculado)
        if not ok:
            informe[slug] = {"estado": "no_reproduce", "detalle": detalle}
            print(slug, "NO REPRODUCE", detalle)
            continue
        partes = [actual]
        estados = {publicada: "publicado"}
        for anio in anios:
            if anio == publicada:
                continue
            resultado = calcular(ruta, fuente, anio)
            if isinstance(resultado, str):
                estados[anio] = f"omitido: {resultado}"
                continue
            partes.append(resultado[publicado.columns])
            estados[anio] = "agregado"
        serie = pd.concat(partes, ignore_index=True).sort_values(
            ["gestion", *[c for c in claves(publicado) if c != "gestion"]], kind="stable"
        )
        serie.to_csv(archivo, index=False)
        informe[slug] = {"estado": "serie", "gestiones": {str(k): v for k, v in estados.items()}}
        print(slug, estados)
    salida = BASE / f"series_{fuente}.json"
    salida.write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
