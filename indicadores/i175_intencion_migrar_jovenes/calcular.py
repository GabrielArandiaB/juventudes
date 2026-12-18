"""Porcentaje de jóvenes de 18 a 29 años que pensaron en emigrar, Bolivia, 2002-2024 (Latinobarómetro)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["grupo"]

GRUPOS = {"18 a 29": "total", "30 a 44": "30 a 44", "45 a 59": "45 a 59", "60 y más": "60 o más", "total": "todas las edades"}


def producir() -> pd.DataFrame:
    t = externas.leer_ancho("cepal/3267_pensado_migrar.csv")
    t["grupo"] = t["k0"].map(GRUPOS)
    return t.rename(columns={"anio": "gestion"})[["gestion", "grupo", "valor"]]


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
