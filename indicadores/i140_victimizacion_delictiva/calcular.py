"""Calcula la victimización delictiva durante los últimos 12 meses."""

from pathlib import Path
from comun import escribir_resultados, validar_ficha
from eh import DIMENSIONES_JOVENES, GESTION, cargar_discriminacion
from encuestas import estimar_porcentaje

BASE_INDICADOR = Path(__file__).resolve().parent
FICHA_PATH = BASE_INDICADOR / "ficha.json"
RESULTADOS_PATH = BASE_INDICADOR / "resultados.csv"
PRIMER_DELITO = "s09b_02a"
# 1 robo en vía pública, 2 robo en vivienda o negocio, 3 robo de vehículo,
# 4 estafa, 5 agresiones por personas ajenas a la familia, 7 otros hechos.
# La violencia familiar (6) solo se pregunta desde 2025 y se excluye para
# que la serie sea comparable; 8 es "ninguno".
DELITOS = [1, 2, 3, 4, 5, 7]
COLUMNAS_RESULTADO = [
    "gestion",
    *DIMENSIONES_JOVENES,
    "observaciones",
    "numerador",
    "denominador",
    "valor",
    "cv",
]


def calcular():
    return estimar_porcentaje(
        cargar_discriminacion([PRIMER_DELITO]),
        caso=lambda d: d[PRIMER_DELITO].isin(DELITOS),
        valido=lambda d: d[PRIMER_DELITO].isin(range(1, 9)),
        dimensiones=DIMENSIONES_JOVENES,
        gestion=GESTION,
    )


def main() -> None:
    validar_ficha(FICHA_PATH)
    escribir_resultados(
        calcular(),
        RESULTADOS_PATH,
        columnas=COLUMNAS_RESULTADO,
        ordenar_por=DIMENSIONES_JOVENES,
    )


if __name__ == "__main__":
    main()
