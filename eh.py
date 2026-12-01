"""Lectura y armonización común para la Encuesta de Hogares.

La gestión se elige con la variable de entorno OBSERVATORIO_GESTION_EH
(2025 por omisión). Para años anteriores, `armonizacion_eh.py` traduce los
nombres y códigos de cada año a los de la EH 2025, de modo que los indicadores
no cambian su código.
"""

import os
from collections.abc import Iterable

import pandas as pd

from armonizacion_eh import ANIOS
from comun import cargar_configuracion, ruta_fuente


GESTION = int(os.environ.get("OBSERVATORIO_GESTION_EH", "2025"))
_EQUIVALENCIAS = ANIOS[GESTION]


class VariableNoComparable(KeyError):
    """La variable no existe o no es comparable en la gestión pedida."""


def _archivo(modulo: str) -> str:
    if _EQUIVALENCIAS["archivos"].get(modulo, "") is None:
        raise VariableNoComparable(f"El módulo {modulo} no es comparable en {GESTION}.")
    return f"EH{GESTION}_{modulo}.parquet"


def _leer(modulo: str, columnas: Iterable[str]) -> pd.DataFrame:
    """Lee columnas con nombres de 2025 y devuelve valores recodificados a 2025."""

    columnas = list(dict.fromkeys(columnas))
    peso = _EQUIVALENCIAS["pesos"].get(modulo)
    nombre_peso = "ponderador" if modulo == "Discriminacion" else "factor"
    origen = {}
    for columna in columnas:
        if columna == nombre_peso and peso:
            origen[columna] = peso
            continue
        equivalente = _EQUIVALENCIAS["variables"].get(columna, columna)
        if equivalente is None:
            raise VariableNoComparable(f"{columna} no es comparable en {GESTION}.")
        origen[columna] = equivalente
    ruta = ruta_fuente(cargar_configuracion(), f"eh{GESTION}", _archivo(modulo))
    datos = pd.read_parquet(ruta, columns=list(dict.fromkeys(origen.values())))
    datos = pd.DataFrame({nuevo: datos[viejo] for nuevo, viejo in origen.items()})
    for columna, mapa in _EQUIVALENCIAS["recodificar"].items():
        if columna in datos:
            datos[columna] = datos[columna].replace(mapa)
    if modulo == "Discriminacion" and peso and "ponderador" in datos:
        # Los ponderadores reajustados son factores de expansión. Se normalizan
        # para que sumen el número de casos, como el ponderador de 2025.
        datos["ponderador"] = datos["ponderador"] * len(datos) / datos["ponderador"].sum()
    return datos
MAPA_AREA = {1: "urbana", 2: "rural"}
MAPA_SEXO = {1: "hombre", 2: "mujer"}
DIMENSIONES_JOVENES = os.environ.get(
    "OBSERVATORIO_DIMENSIONES", "codigo_departamento,area,edad,sexo"
).split(",")
# OBSERVATORIO_DIMENSIONES permite estimar agregados (por ejemplo "bolivia" o
# "codigo_departamento") con el coeficiente de variación exacto del diseño.
COLUMNAS_DISENO = ["factor", "estrato", "upm"]


def cargar_personas(columnas: Iterable[str] = ()) -> pd.DataFrame:
    """Lee jóvenes de la EH y armoniza territorio, edad, sexo y diseño."""

    columnas_base = [
        "depto",
        "area",
        "s01a_02",
        "s01a_03",
        *COLUMNAS_DISENO,
    ]
    return (
        _leer("Persona", [*columnas_base, *columnas])
        .loc[lambda datos: datos["s01a_03"].between(16, 28)]
        .assign(
            bolivia="bolivia",
            codigo_departamento=lambda datos: datos["depto"]
            .astype("int64")
            .astype("string"),
            area=lambda datos: datos["area"].map(MAPA_AREA),
            edad=lambda datos: datos["s01a_03"],
            sexo=lambda datos: datos["s01a_02"].map(MAPA_SEXO),
            estrato=lambda datos: datos["estrato"].astype("string"),
            upm=lambda datos: datos["upm"].astype("string"),
        )
    )


def convertir_a_meses(cantidad: pd.Series, unidad: pd.Series) -> pd.Series:
    """Convierte semanas, meses y años a una duración común en meses."""

    return (
        cantidad.where(unidad.eq(4))
        .fillna(cantidad.where(unidad.eq(2)).div(52 / 12))
        .fillna(cantidad.where(unidad.eq(8)).mul(12))
    )


def clasificar_duracion(meses: pd.Series) -> pd.Series:
    """Agrupa una duración mensual en cinco tramos legibles."""

    return pd.cut(
        meses,
        bins=[0, 1, 3, 6, 12, float("inf")],
        labels=[
            "hasta_1_mes",
            "mas_1_hasta_3_meses",
            "mas_3_hasta_6_meses",
            "mas_6_hasta_12_meses",
            "mas_de_12_meses",
        ],
        include_lowest=True,
    ).astype("string")


def cargar_personas_con_hogar(
    archivo_hogar: str,
    *,
    columnas_persona: Iterable[str] = (),
    columnas_hogar: Iterable[str] = (),
) -> pd.DataFrame:
    """Une jóvenes con una tabla de hogar mediante el folio."""

    modulo = archivo_hogar.removesuffix(".parquet").split("_", 1)[1]
    personas = cargar_personas(["folio", *columnas_persona])
    hogar = _leer(modulo, ["folio", *columnas_hogar])
    return personas.merge(hogar, on="folio", how="inner", validate="many_to_one")


def cargar_discriminacion(columnas: Iterable[str] = ()) -> pd.DataFrame:
    """Lee el módulo aplicado a una persona seleccionada de cada hogar."""

    seleccion = _leer(
        "Discriminacion",
        ["folio", "nro", "depto", "area", "ponderador", "estrato", "upm", *columnas],
    )
    personas = _leer("Persona", ["folio", "nro", "s01a_02", "s01a_03"])
    return (
        seleccion.merge(
            personas, on=["folio", "nro"], how="inner", validate="one_to_one"
        )
        .loc[lambda d: d["s01a_03"].between(16, 28)]
        .assign(
            bolivia="bolivia",
            codigo_departamento=lambda d: d["depto"].astype("int64").astype("string"),
            area=lambda d: d["area"].map(MAPA_AREA),
            edad=lambda d: d["s01a_03"].astype("int64"),
            sexo=lambda d: d["s01a_02"].map(MAPA_SEXO),
            factor=lambda d: d["ponderador"],
            estrato=lambda d: d["estrato"].astype("string"),
            upm=lambda d: d["upm"].astype("string"),
        )
    )
