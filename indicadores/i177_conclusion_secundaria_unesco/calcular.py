"""Tasa de conclusión de la secundaria superior (ODS 4.1.2), Bolivia, 2000-2025 (UNESCO)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["quintil", "sexo", "area"]

CODIGOS = {"CR.3": {}, "CR.3.F": {"sexo": "mujer"}, "CR.3.M": {"sexo": "hombre"}, "CR.3.RUR": {"area": "rural"},
           "CR.3.URB": {"area": "urbana"}, "CR.3.Q1": {"quintil": "Q1"}, "CR.3.Q5": {"quintil": "Q5"}}


def producir() -> pd.DataFrame:
    t = externas.leer_ancho("unesco/conclusion_secundaria_superior.csv")
    t = t[t["k0"].isin(CODIGOS)]
    for col in ("quintil", "sexo", "area"):
        t[col] = t["k0"].map(lambda c: CODIGOS[c].get(col, "total"))
    return t.rename(columns={"anio": "gestion"})[["gestion", "quintil", "sexo", "area", "valor"]]


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
