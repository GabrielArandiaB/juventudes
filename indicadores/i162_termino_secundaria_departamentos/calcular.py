"""Tasa de término neta de sexto de secundaria por departamento y sexo, 2012-2022 (Ministerio de Educación, vía UDAPE)."""

from pathlib import Path

import pandas as pd

from comun import BASE_DIR, cargar_municipios, escribir_resultados, validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
COLUMNAS_RESULTADO = ["gestion", "codigo_departamento", "sexo", "numerador", "denominador", "valor"]
SEXO = {"Hombres": "hombre", "Mujeres": "mujer"}


def poblacion_17() -> pd.DataFrame:
    """Población de 17 años (edad teórica de sexto de secundaria) por departamento y sexo, Censo 2024."""
    pob = pd.read_csv(BASE_DIR / "indicadores" / "i001_poblacion_joven" / "resultados.csv")
    pob = pob[(pob["gestion"] == 2024) & (pob["edad"] == 17)]
    pob["codigo_departamento"] = pob["codigo_municipio"] // 10000
    return pob.groupby(["codigo_departamento", "sexo"])["valor"].sum().rename("denominador").reset_index()


def producir() -> pd.DataFrame:
    m = cargar_municipios()
    codigos = {r.departamento: int(r.codigo_departamento) for r in m.drop_duplicates("codigo_departamento").itertuples()}
    tasa = externas.leer_ancho("udape/c070314_termino_neta_6to_secundaria.csv")
    t = tasa[tasa["k0"].isin(SEXO) & (tasa["k1"] != "Bolivia")].copy()
    t["sexo"] = t["k0"].map(SEXO)
    t["codigo_departamento"] = t["k1"].map(codigos)
    # UDAPE publica solo la tasa. Para sumar departamentos, cada uno pesa según su población
    # de 17 años del Censo 2024: numerador = tasa × población / 100.
    t = t.merge(poblacion_17(), on=["codigo_departamento", "sexo"], how="left")
    t["numerador"] = (t["valor"] * t["denominador"] / 100).round(1)
    t["valor"] = 100 * t["numerador"] / t["denominador"]
    oficial = tasa[(tasa["k0"] == "Total") & (tasa["k1"] == "Bolivia")].set_index("anio")["valor"]
    calculado = t.groupby("anio").apply(lambda g: 100 * g["numerador"].sum() / g["denominador"].sum(), include_groups=False)
    diferencia = (calculado - oficial.reindex(calculado.index)).abs()
    print("Diferencia con el total oficial de Bolivia (puntos):", diferencia.round(2).to_dict())
    if diferencia.max() > 1.0:
        raise ValueError("El total de Bolivia calculado se aleja más de un punto del oficial")
    return t.rename(columns={"anio": "gestion"})[COLUMNAS_RESULTADO]


def main() -> None:
    validar_ficha(FICHA_PATH)
    escribir_resultados(producir(), RESULTADOS_PATH, columnas=COLUMNAS_RESULTADO,
                        ordenar_por=["gestion", "codigo_departamento", "sexo"])


if __name__ == "__main__":
    main()
