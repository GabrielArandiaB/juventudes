"""Porcentaje de jóvenes de 15 a 24 años que no estudian ni están ocupados, por motivo, Bolivia, 2000-2025 (CEPAL)."""

from pathlib import Path

import pandas as pd

from comun import validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
DIMENSIONES = ["motivo", "pertenencia", "grupo", "sexo", "area"]

MOTIVOS = {"total", "desempleo", "cuidados", "otras"}


def producir() -> pd.DataFrame:
    m = externas.leer_ancho("cepal/3469_nini_motivo.csv")
    m["grupo"] = m["k0"].replace({"15 a 24": "total"})
    m["motivo"] = m["k1"]
    m["sexo"] = m["k2"].map(externas.SEXO)
    m["area"] = m["k3"].map(externas.AREA)
    m["pertenencia"] = "total"
    e = externas.leer_ancho("cepal/5699_nini_etnia.csv")
    e = e[e["k0"] != "total"]  # el total ya está en la tabla por motivo
    e["pertenencia"] = e["k0"].replace({"indigena": "indígena", "no_indigena": "no indígena"})
    e["sexo"] = e["k1"].map(externas.SEXO)
    e["area"] = e["k2"].map(externas.AREA)
    e["grupo"], e["motivo"] = "total", "total"
    t = pd.concat([m, e], ignore_index=True).rename(columns={"anio": "gestion"})
    assert set(t["motivo"]) <= MOTIVOS
    return t[["gestion", "motivo", "pertenencia", "grupo", "sexo", "area", "valor"]]


def main() -> None:
    validar_ficha(FICHA_PATH)
    externas.escribir_nacional(producir(), RESULTADOS_PATH, DIMENSIONES)


if __name__ == "__main__":
    main()
