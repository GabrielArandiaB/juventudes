"""Nuevas usuarias de métodos anticonceptivos de 15 a 19 años por cada 10.000 mujeres de esa edad (SNIS)."""

from pathlib import Path

import pandas as pd

from comun import escribir_resultados, validar_codigos_municipales, validar_ficha
import snis

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
COLUMNAS_RESULTADO = ["gestion", "codigo_municipio", "numerador", "denominador", "valor"]
ESCALA = 10_000


def producir() -> pd.DataFrame:
    datos = snis.leer("servicios/anticoncepcion_prevencion_cancer/usuarias_anticoncepcion_2015_2025")
    datos = datos[(datos["usuaria"] == "nueva") & (datos["edad_grupo"] == "15-19")]
    casos = datos.groupby(["gestion", "codigo_municipio"])["cantidad"].sum()
    poblacion = snis.poblacion_15_19()
    poblacion = poblacion[poblacion["sexo"] == "mujer"].drop(columns="sexo")
    sin_municipio = set(casos.index.get_level_values("codigo_municipio")) - set(poblacion["codigo_municipio"])
    if sin_municipio:
        raise ValueError(f"Casos en municipios sin población: {sorted(sin_municipio)}")
    gestiones = sorted(casos.index.get_level_values("gestion").unique())
    # Todas las combinaciones de año y municipio: un municipio sin registros cuenta con cero casos.
    base = pd.concat([poblacion.assign(gestion=g) for g in gestiones], ignore_index=True)
    claves = [c for c in COLUMNAS_RESULTADO if c not in ("numerador", "denominador", "valor")]
    resultado = base.merge(casos.rename("numerador").reset_index(), on=claves, how="left")
    resultado["numerador"] = resultado["numerador"].fillna(0).astype(int)
    resultado = resultado.rename(columns={"poblacion": "denominador"})
    resultado["valor"] = ESCALA * resultado["numerador"] / resultado["denominador"]
    return resultado[COLUMNAS_RESULTADO]


def main() -> None:
    validar_ficha(FICHA_PATH)
    resultados = producir()
    validar_codigos_municipales(resultados, "codigo_municipio")
    escribir_resultados(resultados, RESULTADOS_PATH, columnas=COLUMNAS_RESULTADO,
                        ordenar_por=[c for c in COLUMNAS_RESULTADO if c in ("gestion", "codigo_municipio", "sexo")])


if __name__ == "__main__":
    main()
