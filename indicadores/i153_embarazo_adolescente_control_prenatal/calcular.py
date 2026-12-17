"""Porcentaje de embarazadas que inician control prenatal y tienen menos de 20 años."""

from pathlib import Path

import pandas as pd

from comun import escribir_resultados, validar_codigos_municipales, validar_ficha
import snis

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
COLUMNAS_RESULTADO = ["gestion", "codigo_municipio", "numerador", "denominador", "valor"]
MENORES_DE_20 = {"<10", "10-14", "<15", "15-19"}


def producir() -> pd.DataFrame:
    viejo = snis.leer("servicios/salud_materna_neonatal/consulta_prenatal_2001_2023")
    nuevo = snis.leer("servicios/salud_materna_neonatal/consulta_prenatal_2024_2025")
    datos = pd.concat([viejo[viejo["gestion"] >= 2015], nuevo], ignore_index=True)
    # Solo primeras consultas: cada embarazada se cuenta una vez, cuando inicia su control prenatal.
    datos = datos[datos["momento"].astype(str).str.startswith("nueva")].copy()
    datos["menor_20"] = datos["edad_grupo"].isin(MENORES_DE_20)
    g = datos.groupby(["gestion", "codigo_municipio"])
    resultado = pd.DataFrame({
        "numerador": g.apply(lambda x: x.loc[x["menor_20"], "cantidad"].sum(), include_groups=False),
        "denominador": g["cantidad"].sum(),
    }).reset_index()
    resultado = resultado[resultado["denominador"] > 0]
    resultado["valor"] = 100 * resultado["numerador"] / resultado["denominador"]
    return resultado


def main() -> None:
    validar_ficha(FICHA_PATH)
    resultados = producir()
    validar_codigos_municipales(resultados, "codigo_municipio")
    escribir_resultados(resultados, RESULTADOS_PATH, columnas=COLUMNAS_RESULTADO,
                        ordenar_por=["gestion", "codigo_municipio"])


if __name__ == "__main__":
    main()
