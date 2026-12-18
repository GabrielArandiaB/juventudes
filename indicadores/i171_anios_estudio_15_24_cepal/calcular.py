"""Años de estudio promedio de las personas de 15 a 24 años, Bolivia, 2000-2025 (CEPAL)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["sexo", "area"]

def producir() -> pd.DataFrame:
    t = externas.leer_ancho("cepal/1219_anios_estudio_15_24.csv")
    t["sexo"] = t["k0"].map(externas.SEXO)
    t["area"] = t["k1"].map(externas.AREA)
    return t.rename(columns={"anio": "gestion"})[["gestion", "sexo", "area", "valor"]]


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
