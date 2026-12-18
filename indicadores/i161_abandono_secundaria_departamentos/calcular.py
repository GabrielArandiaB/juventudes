"""Tasa de abandono escolar en secundaria por departamento y sexo, 2000-2022 (Ministerio de Educación, vía UDAPE)."""

from pathlib import Path

import pandas as pd

from comun import cargar_municipios, escribir_resultados, validar_ficha
import externas

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
COLUMNAS_RESULTADO = ["gestion", "codigo_departamento", "sexo", "numerador", "denominador", "valor"]
SEXO = {"Hombres": "hombre", "Mujeres": "mujer"}


def codigos_departamento() -> dict[str, int]:
    m = cargar_municipios()
    return {r.departamento: int(r.codigo_departamento) for r in m.drop_duplicates("codigo_departamento").itertuples()}


def producir() -> pd.DataFrame:
    tasa = externas.leer_ancho("udape/c070304_abandono_secundaria.csv")
    matricula = externas.leer_ancho("udape/c070302_matricula_secundaria.csv")
    clave = ["k0", "k1", "anio"]
    t = tasa.merge(matricula[clave + ["valor"]].rename(columns={"valor": "matricula"}), on=clave, how="inner")
    t = t[t["k0"].isin(SEXO) & (t["k1"] != "Bolivia")]
    t["sexo"] = t["k0"].map(SEXO)
    t["codigo_departamento"] = t["k1"].map(codigos_departamento())
    if t["codigo_departamento"].isna().any():
        raise ValueError(f"Departamentos sin código: {sorted(t.loc[t['codigo_departamento'].isna(), 'k1'].unique())}")
    # UDAPE publica la tasa; la matrícula del mismo año permite sumar departamentos y sexos:
    # abandonos estimados = tasa × matrícula / 100.
    t["denominador"] = t["matricula"].astype(int)
    t["numerador"] = (t["valor"] * t["denominador"] / 100).round(1)
    t["valor"] = 100 * t["numerador"] / t["denominador"]
    oficial = tasa[(tasa["k0"] == "Total") & (tasa["k1"] == "Bolivia")].set_index("anio")["valor"]
    calculado = t.groupby("anio").apply(lambda g: 100 * g["numerador"].sum() / g["denominador"].sum(), include_groups=False)
    diferencia = (calculado - oficial.reindex(calculado.index)).abs().max()
    if diferencia > 0.15:
        raise ValueError(f"El total de Bolivia calculado se aleja del oficial en {diferencia:.2f} puntos")
    return t.rename(columns={"anio": "gestion"})[COLUMNAS_RESULTADO]


def main() -> None:
    validar_ficha(FICHA_PATH)
    escribir_resultados(producir(), RESULTADOS_PATH, columnas=COLUMNAS_RESULTADO,
                        ordenar_por=["gestion", "codigo_departamento", "sexo"])


if __name__ == "__main__":
    main()
