"""Porcentaje de la población de 15 a 29 años, Bolivia, 1950-2100 (estimaciones y proyecciones de la CEPAL)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["grupo"]

TRAMOS = {"15-19": "15 a 19", "20-24": "20 a 24", "25-29": "25 a 29"}


def producir() -> pd.DataFrame:
    t = externas.leer_ancho("cepal/4789_poblacion_quinquenal.csv")
    total = t.groupby("anio")["valor"].sum()
    filas = []
    for anio, grupo in t[t["k0"].isin(TRAMOS)].groupby("anio"):
        piezas = {TRAMOS[k]: v for k, v in zip(grupo["k0"], grupo["valor"])}
        piezas["total"] = sum(piezas.values())
        for nombre, v in piezas.items():
            filas.append({"gestion": anio, "grupo": nombre, "numerador": 1000 * v, "denominador": 1000 * total[anio],
                          "valor": 100 * v / total[anio]})
    return pd.DataFrame(filas)


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
