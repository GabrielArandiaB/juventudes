#!/usr/bin/env python3
"""Gráficos estáticos de los indicadores para informes en Word o PDF.

Genera imágenes PNG (o SVG) con el estilo de los reportes de la Dirección
Plurinacional de la Juventud, a partir de los mismos datos que muestra el
sitio (`vista/datos/resumen.json` y `vista/datos/calidad.json`), así que las
cifras coinciden siempre con las publicadas.

Para cada indicador puede hacer cuatro gráficos:

- departamentos: los 9 departamentos frente a Bolivia, en verde si están mejor
  y en rojo si están peor; en gris las cifras de encuesta poco precisas.
- brechas: mujeres y hombres, área urbana y rural.
- serie: evolución 2021–2025 con su rango probable (solo encuestas).
- mapa: los 343 municipios (solo indicadores del Censo).

Uso:
    python herramientas/graficos.py i038_no_estudian_ni_trabajan
    python herramientas/graficos.py i038 i078 --salida graficos --formato svg
    python herramientas/graficos.py --todos --salida vista/datos/abiertos/graficos
    python herramientas/graficos.py i038 --sin-titulo   # para informes con su propio título

Los gráficos llevan título y fuente para poder usarse solos. Con
`--sin-titulo` se omiten, para documentos que numeran sus gráficos
("Gráfico N° 1: …") y escriben la fuente debajo.

Requiere pandas y matplotlib. Usa la letra Lato si está instalada
(en Ubuntu: `apt install fonts-lato`); si no, la letra de matplotlib.
"""

from __future__ import annotations

import argparse
import json
import math
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "vista" / "datos"
INDICADORES = BASE / "indicadores"

TINTA = "#1f2a52"
TEXTO = "#2b2f38"
SUAVE = "#5d6270"
FONDO_PISTA = "#eceef2"
GRIS = "#b9bdc6"
VERDE = "#2f8f6b"
ROJO = "#c4492f"
MUJER = "#c4492f"
HOMBRE = "#1f2a52"
URBANA = "#1f2a52"
RURAL = "#d99a1c"
TRICOLOR = ["#d7261e", "#f5c400", "#1f9a3a"]
CONFIABLES = {"confiable", "precaucion", None}


def fmt(v: float, d: int = 1) -> str:
    return f"{v:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def estilo() -> None:
    familia = "DejaVu Sans"
    nombres = {f.name for f in font_manager.fontManager.ttflist}
    if "Lato" not in nombres:
        for ruta in font_manager.findSystemFonts():
            if "Lato" in Path(ruta).name:
                font_manager.fontManager.addfont(ruta)
        nombres = {f.name for f in font_manager.fontManager.ttflist}
    if "Lato" in nombres:
        familia = "Lato"
    plt.rcParams.update({
        "font.family": familia, "font.size": 9.5,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#9aa0ab",
        "axes.labelcolor": TEXTO, "xtick.color": "#4a4f5a", "ytick.color": "#4a4f5a",
        "savefig.dpi": 220, "savefig.bbox": "tight", "savefig.pad_inches": 0.12,
        "figure.facecolor": "white",
    })


# ---------------------------------------------------------------- datos

@dataclass
class Indicador:
    slug: str
    nombre: str
    polaridad: int
    fuente: str
    anio: int
    encuesta: bool
    bolivia: float
    dep: dict[str, tuple[float, bool]]
    mun: dict[str, float] | None
    sexo: dict[str, tuple[float, bool]] = field(default_factory=dict)
    area: dict[str, tuple[float, bool]] = field(default_factory=dict)
    serie: list[tuple[int, float, float | None, bool]] = field(default_factory=list)
    u: str = "%"
    nacional: bool = False
    credito: str | None = None
    medida_ficha: str | None = None

    def v(self, x: float, d: int = 1) -> str:
        return f"{fmt(x, d)}%" if self.u == "%" else f"{fmt(x, d)}"

    @property
    def medida(self) -> str:
        if self.medida_ficha:
            return self.medida_ficha
        return "Porcentaje" if self.u == "%" else "Atenciones por cada 10.000 adolescentes de 15 a 19 años"

    @property
    def unidad_cambio(self) -> str:
        return "puntos" if self.u == "%" else self.u.strip()


class Datos:
    def __init__(self) -> None:
        self.resumen = json.loads((DATOS / "resumen.json").read_text(encoding="utf-8"))
        self.calidad = json.loads((DATOS / "calidad.json").read_text(encoding="utf-8"))["indicadores"]
        self.deps = self.resumen["departamentos"]
        self.por_slug = {i["slug"]: i for i in self.resumen["indicadores"]}

    def buscar(self, texto: str) -> str:
        if texto in self.por_slug:
            return texto
        candidatos = [s for s in self.por_slug if s.startswith(texto.lower() + "_") or s.split("_")[0] == texto.lower()]
        if len(candidatos) != 1:
            raise SystemExit(f"No encontré un indicador para «{texto}». Usa el código (i038) o el nombre de la carpeta.")
        return candidatos[0]

    def indicador(self, slug: str) -> Indicador:
        r = self.por_slug[slug]
        ind = Indicador(
            slug=slug, nombre=r["nombre"], polaridad=int(r["polaridad"] or 0), fuente=r["fuente"], anio=int(r["anio"]),
            encuesta=bool(r["encuesta"]), bolivia=r["bolivia"],
            dep={c: (d["v"], d["ok"]) for c, d in r["dep"].items()}, mun=r.get("mun"), u=r.get("u", "%").strip() or "%",
            nacional=bool(r.get("nacional")), credito=r.get("credito"), medida_ficha=r.get("medida"),
        )
        if ind.u != "%":
            ind.u = " " + ind.u
        cal = self.calidad.get(slug, {})
        grupos = (cal.get("encuesta") or {}).get("grupos", {}).get("_", {})
        if ind.nacional:
            self._brechas_nacionales(ind)
        elif grupos:
            for dim in ("sexo", "area"):
                getattr(ind, dim).update({k: (x["valor"], x["nivel"] in CONFIABLES) for k, x in grupos.get(dim, {}).items()
                                          if x.get("valor") is not None})
        else:
            self._brechas_censo(ind)
        for anio, d in sorted((cal.get("serie") or {}).get("_", {}).items()):
            b = d.get("bolivia")
            if b and b.get("valor") is not None and b.get("nivel") != "insuficiente":
                ind.serie.append((int(anio), b["valor"], b.get("cv"), b["nivel"] in CONFIABLES))
        return ind

    @staticmethod
    def _brechas_nacionales(ind: Indicador) -> None:
        """Último año de una serie nacional: valores por sexo y por área, con lo demás en total."""
        tabla = pd.read_csv(INDICADORES / ind.slug / "resultados.csv")
        tabla = tabla[tabla["gestion"] == ind.anio]
        dims = [c for c in tabla.columns if c not in {"gestion", "numerador", "denominador", "valor"}]
        for dim in ("sexo", "area"):
            if dim not in dims:
                continue
            otras = [c for c in dims if c != dim]
            sub = tabla[(tabla[otras].astype(str) == "total").all(axis=1)] if otras else tabla
            getattr(ind, dim).update({k: (float(v), True) for k, v in zip(sub[dim], sub["valor"]) if k != "total"})

    @staticmethod
    def _brechas_censo(ind: Indicador) -> None:
        ruta = INDICADORES / ind.slug / "resultados.csv"
        tabla = pd.read_csv(ruta, low_memory=False)
        if not {"numerador", "denominador"} <= set(tabla.columns):
            return
        tabla = tabla[tabla["gestion"] == tabla["gestion"].max()]
        factor = 100 if ind.u == "%" else 10_000
        for dim in ("sexo", "area"):
            if dim in tabla:
                g = tabla.groupby(dim)[["numerador", "denominador"]].sum()
                getattr(ind, dim).update({k: (factor * f.numerador / f.denominador, True) for k, f in g.iterrows() if f.denominador > 0})


# ---------------------------------------------------------------- piezas comunes

def envolver(t: str, n: int) -> str:
    return "\n".join(textwrap.wrap(t, n))


def encabezado(fig, ind: Indicador, subtitulo: str, titulo: bool) -> None:
    """Título y subtítulo encima del gráfico, alineados con el borde izquierdo de la figura."""
    fig.tight_layout()
    if not titulo:
        return
    ax = fig.axes[0]
    lineas_s = textwrap.wrap(subtitulo, 105)
    lineas_t = textwrap.wrap(ind.nombre, 62)
    base = 14 + (8 if ax.get_legend() is None else 8)
    ax.annotate("\n".join(lineas_s), xy=(0.01, 1), xycoords=("figure fraction", "axes fraction"), xytext=(0, base),
                textcoords="offset points", ha="left", va="bottom", fontsize=8.5, color=SUAVE, linespacing=1.3,
                annotation_clip=False)
    ax.annotate("\n".join(lineas_t), xy=(0.01, 1), xycoords=("figure fraction", "axes fraction"),
                xytext=(0, base + 12.5 * len(lineas_s) + 6), textcoords="offset points", ha="left", va="bottom",
                fontsize=12, fontweight="bold", color=TEXTO, linespacing=1.15, annotation_clip=False)


def pie(fig, ind: Indicador, titulo: bool, extra: str = "") -> None:
    if not titulo:
        return
    origen = ind.credito or ("del Ministerio de Salud y Deportes" if ind.fuente.startswith("SNIS") else "del INE")
    texto = f"Fuente: Observatorio Plurinacional de la Juventud, con datos {origen} ({ind.fuente}).{(' ' + extra) if extra else ''}"
    fig.text(0.01, -0.02, envolver(texto, 120), ha="left", va="top", fontsize=7.5, color=SUAVE, style="italic")
    for k, c in enumerate(TRICOLOR):
        fig.add_artist(plt.Line2D([0.01 + k * 0.06, 0.07 + k * 0.06], [-0.005, -0.005], color=c, lw=3,
                                  transform=fig.transFigure, clip_on=False))


def color_de(ind: Indicador, v: float, ok: bool = True) -> str:
    if not ok:
        return GRIS
    if not ind.polaridad or abs(v - ind.bolivia) < 0.5:
        return TINTA
    return VERDE if (v > ind.bolivia) == (ind.polaridad > 0) else ROJO


# ---------------------------------------------------------------- gráficos

def grafico_departamentos(d: Datos, ind: Indicador, ruta: Path, titulo: bool = True) -> Path | None:
    filas = [(d.deps[c], v, ok) for c, (v, ok) in ind.dep.items() if v is not None]
    if len(filas) < 3:
        return None
    filas.sort(key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    maximo = max(max(v for _, v, _ in filas), ind.bolivia)
    for k, (nombre, v, ok) in enumerate(filas):
        ax.barh(k, v, color=color_de(ind, v, ok), height=0.68, hatch=None if ok else "////", edgecolor="white" if ok else "#8d929c", lw=0)
        ax.text(v + maximo * 0.012, k, ind.v(v) + ("" if ok else " *"), va="center", fontsize=8.5,
                color=TEXTO, fontweight="bold" if ok else "normal")
    ax.axvline(ind.bolivia, color=TEXTO, lw=1, ls=(0, (4, 3)))
    ax.text(ind.bolivia, len(filas) - 0.35, f" Bolivia {ind.v(ind.bolivia)}", fontsize=8.5, color=TEXTO, va="bottom")
    ax.set_yticks(range(len(filas)), [f[0] for f in filas], fontsize=9)
    ax.set_xlim(0, maximo * 1.16)
    ax.set_ylim(-0.6, len(filas) + 0.2)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 5, 10]))
    ax.xaxis.set_major_formatter(lambda x, _: ind.v(x, 0))
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    leyenda = ("Verde: mejor que Bolivia; rojo: peor; azul: casi igual (menos de medio punto)."
               if ind.polaridad else "Indicador descriptivo.")
    nota = " * Cifra de encuesta poco precisa: usar con cautela o no usar." if any(not ok for *_, ok in filas) else ""
    encabezado(fig, ind, f"{ind.medida} por departamento, {ind.anio}. {leyenda}", titulo)
    pie(fig, ind, titulo, nota.strip())
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


def grafico_brechas(d: Datos, ind: Indicador, ruta: Path, titulo: bool = True) -> Path | None:
    grupos = []
    if {"mujer", "hombre"} <= set(ind.sexo):
        grupos.append(("Sexo", [("Mujeres", *ind.sexo["mujer"], MUJER), ("Hombres", *ind.sexo["hombre"], HOMBRE)]))
    if {"urbana", "rural"} <= set(ind.area):
        grupos.append(("Área", [("Urbana", *ind.area["urbana"], URBANA), ("Rural", *ind.area["rural"], RURAL)]))
    if not grupos:
        return None
    filas = [(g, n, v, ok, c) for g, items in grupos for n, v, ok, c in items]
    fig, ax = plt.subplots(figsize=(6.4, 0.5 * len(filas) + 1.1))
    maximo = max(max(f[2] for f in filas), ind.bolivia)
    y = []
    pos = 0
    for gi, (g, items) in enumerate(grupos):
        for n, v, ok, c in items:
            ax.barh(pos, v, color=c if ok else GRIS, height=0.62)
            ax.text(v + maximo * 0.012, pos, ind.v(v) + ("" if ok else " *"), va="center", fontsize=8.5,
                    color=TEXTO, fontweight="bold")
            y.append((pos, n))
            pos += 1
        pos += 0.6
    ax.axvline(ind.bolivia, color=TEXTO, lw=1, ls=(0, (4, 3)))
    ax.text(ind.bolivia, -0.75, f" Bolivia {ind.v(ind.bolivia)}", fontsize=8.5, color=TEXTO, va="center")
    ax.set_yticks([p for p, _ in y], [n for _, n in y], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, maximo * 1.18)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 5, 10]))
    ax.xaxis.set_major_formatter(lambda x, _: ind.v(x, 0))
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    textos = []
    for g, items in grupos:
        a, b = items[0], items[1]
        if a[2] and b[2]:
            textos.append(f"{a[0].lower()} {fmt(abs(a[1] - b[1]))} {ind.unidad_cambio} {'más' if a[1] > b[1] else 'menos'} que {b[0].lower()}")
    encabezado(fig, ind, f"Brechas por sexo y área, {ind.anio}" + (f": {'; '.join(textos)}." if textos else "."), titulo)
    pie(fig, ind, titulo, "* Cifra de encuesta poco precisa." if any(not f[3] for f in filas) else "")
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


def grafico_serie(d: Datos, ind: Indicador, ruta: Path, titulo: bool = True) -> Path | None:
    if len(ind.serie) < 2:
        return None
    anios = [s[0] for s in ind.serie]
    vals = np.array([s[1] for s in ind.serie])
    cvs = np.array([s[2] if s[2] is not None else np.nan for s in ind.serie])
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    if not np.isnan(cvs).all():
        err = 1.96 * np.nan_to_num(cvs) * vals
        ax.fill_between(anios, vals - err, vals + err, color=TINTA, alpha=0.12, lw=0, label="Rango probable (95%)")
    ax.plot(anios, vals, color=TINTA, lw=2.2, marker="o", ms=6 if len(anios) <= 10 else 3.5, zorder=3, label="Bolivia")
    largos = len(ind.serie) > 10
    marcados = {anios[0], anios[-1], anios[int(np.argmax(vals))], anios[int(np.argmin(vals))]} if largos else set(anios)
    for a, v, _, ok in ind.serie:
        if a in marcados:
            ax.text(a, v + (vals.max() - vals.min() + 1) * 0.06, ind.v(v), ha="center", fontsize=8.5, color=TEXTO,
                    fontweight="bold" if ok else "normal")
    if largos:
        ax.xaxis.set_major_locator(MaxNLocator(nbins=8, integer=True))
    else:
        ax.set_xticks(anios, [str(a) for a in anios])
    bajo, alto = vals.min(), vals.max()
    margen = max((alto - bajo) * 0.6, 3)
    ax.set_ylim(max(0, bajo - margen), min(100, alto + margen) if ind.u == "%" else alto + margen)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
    ax.yaxis.set_major_formatter(lambda x, _: ind.v(x, 0))
    ax.grid(axis="y", color=FONDO_PISTA, lw=0.8)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    cambio = vals[-1] - vals[0]
    encabezado(fig, ind, f"{ind.medida}. Bolivia, {anios[0]}–{anios[-1]}: {'subió' if cambio > 0 else 'bajó'} {fmt(abs(cambio))} {ind.unidad_cambio}.", titulo)
    pie(fig, ind, titulo, "El rango probable muestra el margen de error de la encuesta." if not np.isnan(cvs).all()
        else "Serie publicada por la fuente; ver la ficha técnica." if ind.nacional or not ind.fuente.startswith("SNIS")
        else "Registro administrativo: cuenta atenciones en establecimientos de salud.")
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


def _topo(nombre: str) -> list[tuple[int, list[np.ndarray]]]:
    """Decodifica un TopoJSON del sitio en polígonos (código, anillos)."""
    topo = json.loads((DATOS / nombre).read_text(encoding="utf-8"))
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcos = []
    for arco in topo["arcs"]:
        a = np.cumsum(np.array(arco, dtype=float), axis=0)
        arcos.append(np.column_stack([a[:, 0] * sx + tx, a[:, 1] * sy + ty]))

    def anillo(indices: list[int]) -> np.ndarray:
        partes = []
        for i in indices:
            p = arcos[i] if i >= 0 else arcos[~i][::-1]
            partes.append(p if not partes else p[1:])
        return np.vstack(partes)

    salida = []
    for g in list(topo["objects"].values())[0]["geometries"]:
        props = g.get("properties", {})
        codigo = int(props.get("codigo", props.get("departamento", 0)))
        poligonos = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        salida.append((codigo, [anillo(a) for pol in poligonos for a in pol[:1]]))
    return salida


def grafico_mapa(d: Datos, ind: Indicador, ruta: Path, titulo: bool = True) -> Path | None:
    if not ind.mun:
        return None
    municipios, departamentos = _topo("municipios_mini.topo.json"), _topo("departamentos.json")
    valores = np.array(list(ind.mun.values()))
    lo, hi = np.percentile(valores, 3), np.percentile(valores, 97)
    if ind.polaridad:
        colores = [VERDE, "#f1efe7", ROJO] if ind.polaridad < 0 else [ROJO, "#f1efe7", VERDE]
        cmap = LinearSegmentedColormap.from_list("j", colores)
        norma = TwoSlopeNorm(vcenter=ind.bolivia, vmin=min(lo, ind.bolivia - 0.1), vmax=max(hi, ind.bolivia + 0.1))
    else:
        cmap = LinearSegmentedColormap.from_list("j", ["#e6ebf6", "#8796bd", TINTA])
        norma = matplotlib.colors.Normalize(vmin=lo, vmax=hi)
    formas, cols = [], []
    for codigo, anillos in municipios:
        v = ind.mun.get(str(codigo))
        for a in anillos:
            formas.append(a)
            cols.append(cmap(norma(v)) if v is not None else "#dcdfe5")
    fig, ax = plt.subplots(figsize=(6.0, 6.2))
    ax.add_collection(PolyCollection(formas, facecolors=cols, edgecolors="white", linewidths=0.25))
    ax.add_collection(PolyCollection([a for _, aa in departamentos for a in aa], facecolors="none", edgecolors=TEXTO, linewidths=0.7))
    ax.autoscale_view()
    ax.set_aspect(1 / math.cos(math.radians(16.5)))
    ax.axis("off")
    barra = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norma, cmap=cmap), ax=ax, orientation="horizontal",
                         fraction=0.035, pad=0.02, shrink=0.7)
    marcas = [norma.vmin, ind.bolivia, norma.vmax] if ind.polaridad else list(np.linspace(norma.vmin, norma.vmax, 4))
    barra.set_ticks(marcas)
    barra.ax.xaxis.set_major_formatter(lambda x, _: ind.v(x, 1 if abs(x - ind.bolivia) < 1e-6 else 0))
    barra.ax.tick_params(labelsize=8)
    barra.outline.set_visible(False)
    if ind.polaridad:
        barra.ax.axvline(ind.bolivia, color=TEXTO, lw=1.2)
    leyenda = ("En verde, municipios mejor que Bolivia; en rojo, peor. " if ind.polaridad else "") + \
              f"Bolivia: {ind.v(ind.bolivia)}. En gris, sin dato suficiente."
    encabezado(fig, ind, f"{ind.medida} por municipio, {'Censo 2024' if not ind.fuente.startswith('SNIS') else ind.fuente}. {leyenda}", titulo)
    pie(fig, ind, titulo, "Municipios con al menos 50 casos o personas en el denominador."
        + (" El municipio es el del establecimiento que atendió." if ind.fuente.startswith("SNIS") else ""))
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


GRAFICOS = {"departamentos": grafico_departamentos, "brechas": grafico_brechas, "serie": grafico_serie, "mapa": grafico_mapa}


def generar(d: Datos, slug: str, salida: Path, formato: str = "png", titulo: bool = True,
            tipos: list[str] | None = None) -> dict[str, Path]:
    salida.mkdir(parents=True, exist_ok=True)
    ind = d.indicador(slug)
    hechos = {}
    for tipo in tipos or list(GRAFICOS):
        r = GRAFICOS[tipo](d, ind, salida / f"{slug}_{tipo}.{formato}", titulo)
        if r:
            hechos[tipo] = r
    return hechos


def main() -> None:
    p = argparse.ArgumentParser(description="Gráficos de indicadores para informes.")
    p.add_argument("indicadores", nargs="*", help="códigos (i038) o nombres de carpeta")
    p.add_argument("--todos", action="store_true", help="todos los indicadores que muestra el sitio")
    p.add_argument("--salida", default="graficos", help="carpeta de salida (por defecto: graficos)")
    p.add_argument("--formato", choices=["png", "svg"], default="png")
    p.add_argument("--tipos", nargs="+", choices=list(GRAFICOS), help="solo estos gráficos")
    p.add_argument("--sin-titulo", action="store_true", help="sin título ni fuente dentro de la imagen")
    a = p.parse_args()
    estilo()
    d = Datos()
    slugs = list(d.por_slug) if a.todos else [d.buscar(x) for x in a.indicadores]
    if not slugs:
        p.error("indica al menos un indicador o usa --todos")
    total = 0
    for s in slugs:
        total += len(generar(d, s, Path(a.salida), a.formato, not a.sin_titulo, a.tipos))
    print(f"{total} gráficos de {len(slugs)} indicadores en {a.salida}/")


if __name__ == "__main__":
    main()
