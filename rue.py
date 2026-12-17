"""Registro de Unidades Educativas (RUE) y Sistema de Información Educativa (SIE).

Datos públicos del Ministerio de Educación, descargados cada semana por
Mauricio Foronda en https://github.com/mauforonda/unidades_educativas_bolivia
(unidades.csv con coordenadas, matricula.csv y flujo.csv de la gestión vigente).

Si `config.local.toml` declara la fuente `rue` (carpeta con esos CSV), se leen de
ahí; si no, se descargan y quedan en `~/.cache/observatorio/rue/`. Los datos de la
gestión vigente son preliminares: cambian durante el año escolar.

El RUE no trae el código de municipio, así que cada unidad se ubica en su
municipio con las coordenadas de su local y los límites municipales del sitio.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from comun import BASE_DIR, cargar_configuracion

URL = "https://raw.githubusercontent.com/mauforonda/unidades_educativas_bolivia/master/"
CACHE = Path.home() / ".cache" / "observatorio" / "rue"


def leer(nombre: str, descargar_de_nuevo: bool = False) -> pd.DataFrame:
    ruta = None
    try:
        raiz = cargar_configuracion().get("fuentes", {}).get("rue")
        if raiz and (Path(raiz).expanduser() / nombre).exists():
            ruta = Path(raiz).expanduser() / nombre
    except FileNotFoundError:
        pass
    if ruta is None:
        ruta = CACHE / nombre
        if descargar_de_nuevo or not ruta.exists():
            ruta.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(URL + nombre, ruta)
    return pd.read_csv(ruta)


def _municipios() -> list[tuple[int, object]]:
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    topo = json.loads((BASE_DIR / "vista" / "datos" / "municipios_mini.topo.json").read_text(encoding="utf-8"))
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcos = []
    for arco in topo["arcs"]:
        a = np.cumsum(np.array(arco, dtype=float), axis=0)
        arcos.append(np.column_stack([a[:, 0] * sx + tx, a[:, 1] * sy + ty]))

    def anillo(indices):
        partes = []
        for i in indices:
            p = arcos[i] if i >= 0 else arcos[~i][::-1]
            partes.append(p if not partes else p[1:])
        return np.vstack(partes)

    salida = []
    for g in topo["objects"]["municipios"]["geometries"]:
        poligonos = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        formas = [Polygon(anillo(pol[0]), [anillo(h) for h in pol[1:]]) for pol in poligonos]
        salida.append((int(g["properties"]["codigo"]), unary_union([f.buffer(0) for f in formas])))
    return salida


def ubicar_unidades(unidades: pd.DataFrame) -> pd.Series:
    """Código de municipio de cada unidad según las coordenadas de su local."""
    from shapely import STRtree, points

    muni = _municipios()
    arbol = STRtree([g for _, g in muni])
    con_coord = unidades.dropna(subset=["longitud", "latitud"])
    pts = points(con_coord["longitud"].to_numpy(), con_coord["latitud"].to_numpy())
    idx_pt, idx_geo = arbol.query(pts, predicate="within")
    codigo = pd.Series(pd.NA, index=con_coord.index, dtype="Int64")
    codigo.iloc[idx_pt] = [muni[i][0] for i in idx_geo]
    # Puntos que caen justo fuera por la simplificación de los límites: el municipio más cercano.
    faltan = np.where(codigo.isna())[0]
    if len(faltan):
        cercanos = arbol.nearest(pts[faltan])
        codigo.iloc[faltan] = [muni[i][0] for i in cercanos]
    return codigo.reindex(unidades.index)
