"""Abandono escolar en unidades educativas de secundaria, gestión vigente (preliminar)."""

from pathlib import Path

import pandas as pd

from comun import escribir_resultados, validar_codigos_municipales, validar_ficha
import rue

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
COLUMNAS_RESULTADO = ["gestion", "codigo_municipio", "numerador", "denominador", "valor"]
UMBRAL_SECUNDARIA = 0.9


def producir() -> pd.DataFrame:
    unidades = rue.leer("unidades.csv")
    matricula = rue.leer("matricula.csv")
    flujo = rue.leer("flujo.csv")
    # Unidades de secundaria: al menos 90% de sus estudiantes efectivos están en secundaria.
    por_nivel = matricula.pivot_table(index=["gestion", "rue"], columns="nivel", values="estudiantes",
                                      aggfunc="sum", fill_value=0)
    proporcion = por_nivel.get("secundaria", 0) / por_nivel.sum(axis=1)
    secundaria = proporcion[proporcion >= UMBRAL_SECUNDARIA].reset_index()[["gestion", "rue"]]
    unidades["codigo_municipio"] = rue.ubicar_unidades(unidades)
    datos = (flujo.merge(secundaria, on=["gestion", "rue"])
             .merge(unidades[["rue", "codigo_municipio"]], on="rue", how="left")
             .dropna(subset=["codigo_municipio"]))
    resultado = (datos.groupby(["gestion", "codigo_municipio"])
                 .agg(numerador=("abandono", "sum"), denominador=("inscritos", "sum")).reset_index())
    resultado = resultado[resultado["denominador"] > 0]
    resultado["codigo_municipio"] = resultado["codigo_municipio"].astype(int)
    resultado["valor"] = 100 * resultado["numerador"] / resultado["denominador"]
    return resultado


def main() -> None:
    validar_ficha(FICHA_PATH)
    resultados = producir()
    validar_codigos_municipales(resultados, "codigo_municipio")
    escribir_resultados(resultados, RESULTADOS_PATH, columnas=COLUMNAS_RESULTADO, ordenar_por=["gestion", "codigo_municipio"])


if __name__ == "__main__":
    main()
