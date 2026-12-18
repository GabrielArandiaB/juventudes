"""Nuevas infecciones por VIH por cada 100.000 jóvenes de 15 a 24 años no infectados, Bolivia, 2000-2024 (ONUSIDA)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["grupo", "sexo"]

GRUPOS = {"15-24": "total", "ALLAGE": "todas las edades"}


def producir() -> pd.DataFrame:
    t = externas.leer_ancho("onu/SH_HIV_INCD.csv")
    t["grupo"] = t["k0"].map(GRUPOS)
    t["sexo"] = t["k1"].map(externas.SEXO)
    t["valor"] = 100 * t["valor"]  # de «por 1.000» a «por 100.000»
    return t.rename(columns={"anio": "gestion"})[["gestion", "grupo", "sexo", "valor"]]


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
