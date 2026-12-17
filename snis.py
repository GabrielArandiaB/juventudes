"""Lectura de los registros del Sistema Nacional de Información en Salud (SNIS).

Los datos vienen de los tableros del SNIS del Ministerio de Salud y Deportes,
descargados y ordenados por Mauricio Foronda en
https://github.com/mauforonda/snis (un archivo Parquet por variable, por mes o
semana y por municipio).

Si `config.local.toml` declara la fuente `snis` (la carpeta `datos/` de una
copia local de ese repositorio), se lee de ahí. Si no, cada archivo se descarga
una vez desde GitHub y se guarda en `~/.cache/observatorio/snis/`.

Son registros administrativos: cuentan personas atendidas en establecimientos
de salud, no cuántas personas viven una situación. Dependen de la cobertura y
del registro de cada establecimiento.
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

import pandas as pd

from comun import BASE_DIR, cargar_configuracion

URL_BASE = "https://raw.githubusercontent.com/mauforonda/snis/main/datos/"
CACHE = Path.home() / ".cache" / "observatorio" / "snis"
FUENTE = ("Sistema Nacional de Información en Salud (SNIS), Ministerio de Salud y Deportes, "
          "datos ordenados por M. Foronda (github.com/mauforonda/snis).")

# Códigos del SNIS que difieren del diccionario de municipios de 2024.
EQUIVALENCIAS = {
    "22004": "20404",  # Humanata (código antiguo, 2010-2011)
    "80502": "80901",  # Gobierno Indígena Autónomo TIM / TIOC Territorio Indígena Multiétnico
}


def _ruta_local(relativa: str) -> Path | None:
    try:
        configuracion = cargar_configuracion()
    except FileNotFoundError:
        return None
    raiz = configuracion.get("fuentes", {}).get("snis")
    if not raiz:
        return None
    ruta = Path(raiz).expanduser() / relativa / "datos.parquet"
    return ruta if ruta.exists() else None


def leer(relativa: str) -> pd.DataFrame:
    """Lee un dataset del SNIS, por ejemplo `vigilancia/casos/depresion`."""

    ruta = _ruta_local(relativa)
    if ruta is None:
        ruta = CACHE / relativa / "datos.parquet"
        if not ruta.exists():
            ruta.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(URL_BASE + relativa + "/datos.parquet", ruta)
    datos = pd.read_parquet(ruta)
    codigo = datos["municipio_codigo"].astype(str).str.lstrip("0")
    datos["codigo_municipio"] = codigo.replace(EQUIVALENCIAS).astype(int)
    return datos


def poblacion_15_19() -> pd.DataFrame:
    """Población de 15 a 19 años por municipio y sexo, según el Censo 2024.

    El Observatorio tiene la población por edad simple de 16 a 28 años
    (indicador i001). La de 15 años se aproxima con la de 16, porque las
    cohortes de edades vecinas tienen casi el mismo tamaño.
    """

    pob = pd.read_csv(BASE_DIR / "indicadores" / "i001_poblacion_joven" / "resultados.csv")
    pob = pob[(pob["gestion"] == 2024) & pob["edad"].between(16, 19)]
    por_edad = pob.groupby(["codigo_municipio", "sexo", "edad"])["valor"].sum().unstack("edad", fill_value=0)
    total = por_edad.sum(axis=1) + por_edad[16]
    return total.rename("poblacion").reset_index()
