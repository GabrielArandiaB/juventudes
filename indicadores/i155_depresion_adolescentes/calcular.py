"""Tasa de atenciones de adolescentes de 15 a 19 años por episodios depresivos, por cada 10.000."""

from pathlib import Path

import pandas as pd

from comun import cargar_municipios, escribir_resultados, validar_codigos_municipales, validar_ficha
import snis

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
COLUMNAS_RESULTADO = ["gestion", "codigo_municipio", "sexo", "numerador", "denominador", "valor"]
ESCALA = 10_000


def producir() -> pd.DataFrame:
    datos = snis.leer("vigilancia/casos/depresion")
    # Desde 2020: entre 2015 y 2018 la banda de 15 a 19 años salta de un año a otro de forma
    # inverosímil (por ejemplo, la ansiedad pasa de 2.435 casos nuevos en 2016 a 961 en 2017).
    datos = datos[(datos["caso"] == "nuevo") & (datos["gestion"] >= 2020)]
    casos = datos[datos["edad_grupo"] == "15-19"].groupby(["gestion", "codigo_municipio", "sexo"])["casos"].sum()
    # Todas las combinaciones de año, municipio y sexo: un municipio sin registros cuenta con cero casos.
    poblacion = snis.poblacion_15_19()
    gestiones = sorted(datos["gestion"].unique())
    base = pd.concat([poblacion.assign(gestion=g) for g in gestiones], ignore_index=True)
    resultado = base.merge(casos.rename("numerador").reset_index(), on=["gestion", "codigo_municipio", "sexo"], how="left")
    resultado["numerador"] = resultado["numerador"].fillna(0).astype(int)
    resultado = resultado.rename(columns={"poblacion": "denominador"})
    resultado["valor"] = ESCALA * resultado["numerador"] / resultado["denominador"]
    sin_municipio = set(casos.index.get_level_values("codigo_municipio")) - set(poblacion["codigo_municipio"])
    if sin_municipio:
        raise ValueError(f"Casos en municipios sin población: {sorted(sin_municipio)}")
    return resultado


def main() -> None:
    validar_ficha(FICHA_PATH)
    resultados = producir()
    validar_codigos_municipales(resultados, "codigo_municipio")
    escribir_resultados(resultados, RESULTADOS_PATH, columnas=COLUMNAS_RESULTADO,
                        ordenar_por=["gestion", "codigo_municipio", "sexo"])


if __name__ == "__main__":
    main()
