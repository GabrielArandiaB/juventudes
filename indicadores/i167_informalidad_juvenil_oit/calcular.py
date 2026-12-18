"""Porcentaje de jóvenes ocupados de 15 a 29 años con empleo informal, Bolivia, 2008-2025 (OIT)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["grupo", "sexo"]

GRUPOS = {"Y15-19": "15 a 19", "Y20-24": "20 a 24", "Y25-29": "25 a 29"}


def niveles(archivo: str) -> pd.DataFrame:
    """Miles de personas por sexo, tramo de edad y año (OIT, microdatos armonizados)."""
    t = externas.leer_ancho(f"oit/{archivo}")
    t["sexo"] = t["k0"].map(externas.SEXO)
    return t.pivot_table(index=["anio", "sexo"], columns="k1", values="valor")


def tasa(num: pd.DataFrame, den: pd.DataFrame, desde: int) -> pd.DataFrame:
    """Tasa por tramo, para 15 a 29 (total) y para 30 años o más, con numerador y denominador en personas."""
    num, den = num.loc[num.index.get_level_values("anio") >= desde], den
    filas = []
    for (anio, sexo), n in num.iterrows():
        if (anio, sexo) not in den.index:
            continue
        d = den.loc[(anio, sexo)]
        jov_n, jov_d = n[list(GRUPOS)].sum(), d[list(GRUPOS)].sum()
        piezas = {g: (n[k], d[k]) for k, g in GRUPOS.items()}
        piezas["total"] = (jov_n, jov_d)
        piezas["30 o más"] = (n["YGE15"] - jov_n, d["YGE15"] - jov_d)
        for grupo, (a, b) in piezas.items():
            filas.append({"gestion": anio, "grupo": grupo, "sexo": sexo,
                          "numerador": 1000 * a, "denominador": 1000 * b, "valor": 100 * a / b})
    return pd.DataFrame(filas)


def producir() -> pd.DataFrame:
    return tasa(niveles("EMP_NIFL_SEX_AGE_NB_A.csv"), niveles("EMP_TEMP_SEX_AGE_NB_A.csv"), desde=2008)


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
