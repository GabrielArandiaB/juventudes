"""Porcentaje de jóvenes de 15 a 24 años con una cuenta financiera, Bolivia, 2011-2024 (Global Findex)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["grupo"]

GRUPOS = {"15-24": "total", "25+": "25 o más"}


def producir() -> pd.DataFrame:
    t = externas.leer_ancho("onu/FB_BNK_ACCSS.csv")
    t["grupo"] = t["k0"].map(GRUPOS)
    return t.rename(columns={"anio": "gestion"})[["gestion", "grupo", "valor"]]


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
