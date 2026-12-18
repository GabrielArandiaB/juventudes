"""Porcentaje de jóvenes de 15 a 24 años sin ingresos propios, Bolivia, 2000-2025 (CEPAL)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["grupo", "sexo", "area"]

GRUPOS = {"15 a 24": "total", "25 a 34": "25 a 34", "total": "toda la población", "Total (15 y más)": "15 o más"}


def combinar(t: pd.DataFrame, k_sexo: str, k_area: str) -> pd.DataFrame:
    t = t.copy()
    t["sexo"] = t[k_sexo].map(externas.SEXO)
    t["area"] = t[k_area].map(externas.AREA)
    return t


def producir() -> pd.DataFrame:
    t = combinar(externas.leer_ancho("cepal/3343_sin_ingresos.csv"), "k1", "k2")
    t["grupo"] = t["k0"].replace({"Total (15 y más)": "15 o más", "total": "15 o más"}).map(lambda g: GRUPOS.get(g, g))
    return t.rename(columns={"anio": "gestion"})[["gestion", "grupo", "sexo", "area", "valor"]]


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
