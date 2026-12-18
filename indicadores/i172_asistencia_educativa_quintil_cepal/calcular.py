"""Porcentaje de jóvenes de 20 a 24 años que asisten a un centro educativo, por quintil de ingreso, Bolivia, 2000-2025 (CEPAL)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["quintil", "area", "grupo"]

QUINTILES = {"Q1": "Q1", "Q2": "Q2", "Q3": "Q3", "Q4": "Q4", "Q5": "Q5", "total": "total"}


def producir() -> pd.DataFrame:
    t = externas.leer_ancho("cepal/143_asistencia_quintil.csv")
    t["grupo"] = t["k0"].replace({"20 a 24": "total"})
    t["quintil"] = t["k1"].map(QUINTILES)
    t["area"] = t["k2"].map(externas.AREA)
    # Para 13 a 19 años solo se guarda el total por área, como comparación.
    t = t[(t["grupo"] == "total") | (t["quintil"] == "total")]
    return t.rename(columns={"anio": "gestion"})[["gestion", "quintil", "area", "grupo", "valor"]]


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
