"""Indicadores de los ODS por municipio con los Censos 2012 y 2024.

El INE publica estos indicadores en https://fichas.ine.gob.bo/#/web/ods-cpv.
Mauricio Foronda los descargó en https://github.com/mauforonda/ods-cpv
(datos.csv: una fila por indicador y municipio, con el valor de 2012 y 2024).

Si `config.local.toml` declara la fuente `ods_cpv` (carpeta con datos.csv), se
lee de ahí; si no, el archivo se descarga una vez y queda en
`~/.cache/observatorio/ods_cpv/`.
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

import pandas as pd

from comun import cargar_configuracion

URL = "https://raw.githubusercontent.com/mauforonda/ods-cpv/main/datos.csv"
CACHE = Path.home() / ".cache" / "observatorio" / "ods_cpv" / "datos.csv"


def leer() -> pd.DataFrame:
    ruta = None
    try:
        raiz = cargar_configuracion().get("fuentes", {}).get("ods_cpv")
        if raiz and (Path(raiz).expanduser() / "datos.csv").exists():
            ruta = Path(raiz).expanduser() / "datos.csv"
    except FileNotFoundError:
        pass
    if ruta is None:
        ruta = CACHE
        if not ruta.exists():
            ruta.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(URL, ruta)
    datos = pd.read_csv(ruta, dtype={"id_municipio": str})
    datos["codigo_municipio"] = datos["id_municipio"].str.lstrip("0").astype(int)
    return datos
