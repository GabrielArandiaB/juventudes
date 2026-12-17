"""Porcentaje de personas de 15 a 24 años con primaria completa, Censos 2012 y 2024."""

from pathlib import Path

import pandas as pd

from comun import BASE_DIR, escribir_resultados, validar_codigos_municipales, validar_ficha
import ods_cpv

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
COLUMNAS_RESULTADO = ["gestion", "codigo_municipio", "numerador", "denominador", "valor"]
INDICADOR = "Porcentaje de población de 15 a 24 años de edad que completó primaria e índice de paridad."


def poblacion_15_24() -> pd.Series:
    """Población de 15 a 24 años del Censo 2024 por municipio (15 años aproximado con 16)."""
    pob = pd.read_csv(BASE_DIR / "indicadores" / "i001_poblacion_joven" / "resultados.csv")
    pob = pob[(pob["gestion"] == 2024) & pob["edad"].between(16, 24)]
    total = pob.groupby("codigo_municipio")["valor"].sum()
    dieciseis = pob[pob["edad"] == 16].groupby("codigo_municipio")["valor"].sum()
    return (total + dieciseis).rename("denominador")


def producir() -> pd.DataFrame:
    datos = ods_cpv.leer()
    datos = datos[datos["indicador"] == INDICADOR]
    if len(datos) != 343:
        raise ValueError(f"Se esperaban 343 municipios y hay {len(datos)}")
    largo = datos.melt(id_vars="codigo_municipio", value_vars=["2012", "2024"], var_name="gestion", value_name="valor")
    largo["gestion"] = largo["gestion"].astype(int)
    largo = largo.merge(poblacion_15_24().reset_index(), on="codigo_municipio", how="left")
    # El INE publica solo el porcentaje. Para sumar municipios, cada uno pesa según su
    # población de 15 a 24 años de 2024: numerador = valor × denominador / 100.
    largo["numerador"] = largo["valor"] * largo["denominador"] / 100
    return largo


def main() -> None:
    validar_ficha(FICHA_PATH)
    resultados = producir()
    validar_codigos_municipales(resultados, "codigo_municipio")
    escribir_resultados(resultados, RESULTADOS_PATH, columnas=COLUMNAS_RESULTADO, ordenar_por=["gestion", "codigo_municipio"])


if __name__ == "__main__":
    main()
