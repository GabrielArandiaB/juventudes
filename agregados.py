#!/usr/bin/env python3
"""Estima agregados con su precisión exacta para los indicadores de encuesta.

`resultados.csv` trae cada celda fina (departamento × área × edad × sexo). El
coeficiente de variación de un agregado, como un departamento completo, no se
puede obtener sumando celdas: depende del diseño muestral. Este script vuelve a
estimar cada indicador por Bolivia, departamento, área y sexo con los
microdatos, y guarda el resultado en `agregados.csv` junto a `resultados.csv`.

Uso:
    python agregados.py eh 2021 2022 2023 2024 2025
    python agregados.py ece 2021 2022 2023 2024 2025
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from series import INDICADORES, MODULO, calcular

NIVELES = {
    "bolivia": "bolivia",
    "departamento": "codigo_departamento",
    "area": "area",
    "sexo": "sexo",
}


def main() -> None:
    fuente, *anios = sys.argv[1:]
    for ruta in sorted(INDICADORES.glob("i*_*/calcular.py")):
        if not any(marca in ruta.read_text(encoding="utf-8") for marca in MODULO[fuente]):
            continue
        publicados = pd.read_csv(ruta.parent / "resultados.csv", usecols=["gestion"])["gestion"].unique()
        partes = []
        for anio in sorted(int(a) for a in anios):
            if anio not in publicados:
                continue
            for nivel, dimension in NIVELES.items():
                resultado = calcular(ruta, fuente, anio, dimension)
                if isinstance(resultado, str):
                    print(ruta.parent.name, anio, nivel, resultado)
                    continue
                partes.append(
                    resultado.rename(columns={dimension: "clave"}).assign(nivel=nivel)
                )
        if not partes:
            continue
        datos = pd.concat(partes, ignore_index=True)
        primeras = ["gestion", "nivel", "clave"]
        datos = datos[primeras + [c for c in datos.columns if c not in primeras]]
        datos.to_csv(ruta.parent / "agregados.csv", index=False)
        print(ruta.parent.name, len(datos))


if __name__ == "__main__":
    main()
