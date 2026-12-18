#!/usr/bin/env python3
"""Controles de calidad de los datos del Observatorio.

Se ejecuta antes de cada publicación. Si algún control falla, el script termina
con error y la publicación se detiene: el sitio sigue mostrando la versión
anterior hasta que se corrija.

Controles:
1. Cada indicador tiene su ficha completa y su tabla de resultados, y la ficha
   describe todas las columnas de la tabla.
2. Los códigos (año, municipio, departamento, área, sexo y edad) existen en los
   diccionarios y no hay filas repetidas.
3. Los porcentajes están entre 0 y 100, el numerador no supera al denominador
   y el valor es igual a numerador / denominador × 100.
4. Los recuentos, la población estimada y los coeficientes de variación no son
   negativos, y las tasas por 10.000 son numerador / denominador × 10.000.
5. La población joven del Censo 2024 suma 2.627.109 personas en 343 municipios
   y 9 departamentos.
6. Ninguna tabla de resultados cambió sin subir la versión en CHANGELOG.md
   (cada versión congela las cifras en `cifras_congeladas.json`).
7. Los datos del sitio (resúmenes, Índice de Progreso de la Juventud,
   prioridades y calendario) son coherentes con los indicadores.

Uso:
    python validar.py            # revisa; termina con error si algo falla
    python validar.py --congelar # al publicar una versión nueva: guarda las huellas de las cifras
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
INDICADORES = BASE / "indicadores"
DICCIONARIOS = BASE / "diccionarios"
DATOS_SITIO = BASE / "vista" / "datos"
CONGELADAS = BASE / "cifras_congeladas.json"
INFORME = DATOS_SITIO / "validacion.json"

POBLACION_CENSO = 2_627_109
GESTIONES = set(range(2000, 2027))
GESTIONES_NACIONALES = set(range(1950, 2101))  # series largas de organismos internacionales, con proyecciones
EDADES = set(range(15, 30))
CAMPOS_FICHA = ["codigo", "nombre", "definicion_conceptual", "poblacion_objetivo", "unidad_medida", "fuente", "campos"]
NO_NEGATIVOS = ["numerador", "denominador", "observaciones", "poblacion_estimada", "hogares_estimados",
                "poblacion_mujeres", "poblacion_hombres", "observaciones_mujeres", "observaciones_hombres"]
TOLERANCIA = 0.01  # puntos porcentuales


class Revision:
    def __init__(self) -> None:
        self.errores: list[str] = []
        self.controles: dict[str, int] = {}

    def control(self, nombre: str) -> None:
        self.controles[nombre] = self.controles.get(nombre, 0) + 1

    def error(self, donde: str, texto: str) -> None:
        self.errores.append(f"{donde}: {texto}")


def version_changelog() -> str:
    m = re.search(r"^## (\d{4}\.\d{2}\.\d+)", (BASE / "CHANGELOG.md").read_text(encoding="utf-8"), flags=re.M)
    if not m:
        raise SystemExit("No encontré la versión en CHANGELOG.md")
    return m.group(1)


def huella(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def es_porcentaje(ficha: dict) -> bool:
    # "Porcentaje del ingreso" (alquiler / ingreso) es una razón y puede pasar de 100.
    return ficha.get("unidad_medida", "") in {"Porcentaje", "Porcentaje de respuestas múltiples"}


def revisar_indicador(carpeta: Path, r: Revision, municipios: set[int], areas: set[str], sexos: set[str]) -> None:
    slug = carpeta.name
    ruta_ficha, ruta_res = carpeta / "ficha.json", carpeta / "resultados.csv"
    if not ruta_ficha.exists() or not ruta_res.exists():
        r.error(slug, "falta ficha.json o resultados.csv")
        return
    ficha = json.loads(ruta_ficha.read_text(encoding="utf-8"))
    tabla = pd.read_csv(ruta_res, low_memory=False)

    # 1. Ficha completa y columnas documentadas
    r.control("ficha completa")
    faltan = [c for c in CAMPOS_FICHA if not ficha.get(c)]
    if faltan:
        r.error(slug, f"a la ficha le faltan los campos {', '.join(faltan)}")
    r.control("columnas documentadas")
    sin_doc = [c for c in tabla.columns if c not in (ficha.get("campos") or {})]
    if sin_doc:
        r.error(slug, f"columnas sin descripción en la ficha: {', '.join(sin_doc)}")
    if tabla.empty:
        r.error(slug, "la tabla de resultados está vacía")
        return

    # 2. Códigos válidos y sin filas repetidas
    r.control("códigos válidos")
    rango = GESTIONES_NACIONALES if ficha.get("nivel") == "nacional" else GESTIONES
    if "gestion" in tabla and not set(tabla["gestion"].dropna().astype(int)) <= rango:
        r.error(slug, f"años fuera de rango: {sorted(set(tabla['gestion'].dropna().astype(int)) - rango)}")
    if ficha.get("nivel") == "nacional":
        r.control("series nacionales con el total de Bolivia")
        dims = [c for c in tabla.columns if c not in {"gestion", "numerador", "denominador", "valor"}]
        con_total = set(tabla[(tabla[dims].astype(str) == "total").all(axis=1)]["gestion"]) if dims else set(tabla["gestion"])
        if con_total != set(tabla["gestion"]):
            r.error(slug, f"años sin la fila de Bolivia (todo en total): {sorted(set(tabla['gestion']) - con_total)[:5]}")
    if "codigo_municipio" in tabla:
        malos = set(tabla["codigo_municipio"].dropna().astype(int)) - municipios
        if malos:
            r.error(slug, f"códigos de municipio inexistentes: {sorted(malos)[:5]}")
    if "codigo_departamento" in tabla:
        malos = set(tabla["codigo_departamento"].dropna().astype(int)) - set(range(1, 10))
        if malos:
            r.error(slug, f"códigos de departamento inexistentes: {sorted(malos)}")
    if "area" in tabla:
        malos = set(tabla["area"].dropna().astype(str)) - areas
        if malos:
            r.error(slug, f"valores de área no reconocidos: {sorted(malos)}")
    if "sexo" in tabla:
        malos = set(tabla["sexo"].dropna().astype(str)) - sexos
        if malos:
            r.error(slug, f"valores de sexo no reconocidos: {sorted(malos)}")
    if "edad" in tabla:
        edades = pd.to_numeric(tabla["edad"], errors="coerce").dropna().astype(int)
        if not set(edades) <= EDADES:
            r.error(slug, f"edades fuera de rango: {sorted(set(edades) - EDADES)[:5]}")
    r.control("sin filas repetidas")
    medidas = {"numerador", "denominador", "valor", "cv", "observaciones", "poblacion_estimada", "hogares_estimados",
               "media", "cv_media", "mediana", "cv_mediana"}
    claves = [c for c in tabla.columns if c not in medidas and not c.startswith(("cv", "media_", "mediana_", "brecha",
                                                                                    "poblacion_", "observaciones_"))
              and not c.endswith("_promedio")]
    repetidas = int(tabla.duplicated(subset=claves).sum())
    if repetidas:
        r.error(slug, f"{repetidas} filas repetidas para las mismas desagregaciones ({', '.join(claves)})")

    # 3. Porcentajes coherentes
    if es_porcentaje(ficha) and "valor" in tabla:
        r.control("porcentajes entre 0 y 100")
        v = pd.to_numeric(tabla["valor"], errors="coerce")
        fuera = tabla[(v < -TOLERANCIA) | (v > 100 + TOLERANCIA)]
        if len(fuera):
            r.error(slug, f"{len(fuera)} porcentajes fuera de 0 a 100 (por ejemplo {v[fuera.index[0]]:.2f})")
        if {"numerador", "denominador"} <= set(tabla.columns):
            r.control("numerador y denominador coherentes")
            num = pd.to_numeric(tabla["numerador"], errors="coerce")
            den = pd.to_numeric(tabla["denominador"], errors="coerce")
            ok = num.notna() & den.notna() & v.notna()
            if (num[ok] > den[ok] * (1 + 1e-9)).any():
                r.error(slug, f"{int((num[ok] > den[ok] * (1 + 1e-9)).sum())} filas con numerador mayor que el denominador")
            con_den = ok & (den > 0)
            dif = (v[con_den] - 100 * num[con_den] / den[con_den]).abs()
            if (dif > TOLERANCIA).any():
                r.error(slug, f"{int((dif > TOLERANCIA).sum())} filas donde el valor no es numerador / denominador × 100 "
                              f"(diferencia máxima {dif.max():.3f} puntos)")
            if (ok & (den == 0)).any():
                r.error(slug, "hay valores calculados con denominador cero")

    # 3b. Tasas por 10.000 (registros administrativos): valor = numerador / denominador × escala
    if ficha.get("escala") and ficha["escala"] != 100 and {"numerador", "denominador", "valor"} <= set(tabla.columns):
        r.control("tasas coherentes")
        num, den, v = (pd.to_numeric(tabla[c], errors="coerce") for c in ("numerador", "denominador", "valor"))
        ok = den > 0
        dif = (v[ok] - ficha["escala"] * num[ok] / den[ok]).abs()
        if (dif > TOLERANCIA).any():
            r.error(slug, f"{int((dif > TOLERANCIA).sum())} filas donde el valor no es numerador / denominador × {ficha['escala']}")
        if (den <= 0).any():
            r.error(slug, "hay tasas con población cero o negativa")

    # 4. Recuentos y coeficientes de variación no negativos
    r.control("recuentos y cv no negativos")
    for col in [c for c in tabla.columns if c in NO_NEGATIVOS or c == "cv" or c.startswith("cv_")]:
        neg = (pd.to_numeric(tabla[col], errors="coerce") < 0).sum()
        if neg:
            r.error(slug, f"{int(neg)} valores negativos en la columna {col}")


def revisar_censo(r: Revision, municipios: pd.DataFrame) -> None:
    r.control("población del Censo 2024")
    pob = pd.read_csv(INDICADORES / "i001_poblacion_joven" / "resultados.csv")
    pob = pob[pob["gestion"] == 2024]
    total = int(round(pob["valor"].sum()))
    if total != POBLACION_CENSO:
        r.error("i001_poblacion_joven", f"la población joven suma {total:,} y no {POBLACION_CENSO:,}".replace(",", "."))
    if pob["codigo_municipio"].nunique() != 343:
        r.error("i001_poblacion_joven", f"tiene {pob['codigo_municipio'].nunique()} municipios y no 343")
    if len(municipios) != 343 or municipios["codigo_departamento"].nunique() != 9:
        r.error("diccionarios/municipios.csv", "debe tener 343 municipios en 9 departamentos")


def revisar_congeladas(r: Revision, version: str, carpetas: list[Path]) -> None:
    r.control("cifras congeladas por versión")
    if not CONGELADAS.exists():
        r.error("cifras_congeladas.json", "no existe; ejecuta `python validar.py --congelar`")
        return
    guardado = json.loads(CONGELADAS.read_text(encoding="utf-8"))
    actuales = {c.name: huella(c / "resultados.csv") for c in carpetas}
    if guardado["version"] != version:
        r.error("cifras_congeladas.json", f"corresponde a la versión {guardado['version']} y CHANGELOG.md dice {version}; "
                                          "ejecuta `python validar.py --congelar` al publicar la versión nueva")
        return
    cambiados = sorted(s for s, h in actuales.items() if guardado["huellas"].get(s) != h)
    nuevos = sorted(set(actuales) - set(guardado["huellas"]))
    quitados = sorted(set(guardado["huellas"]) - set(actuales))
    if cambiados or quitados:
        r.error("cifras", f"cambiaron sin subir la versión {version}: {', '.join((cambiados + quitados)[:8])}"
                          f"{' y otros' if len(cambiados + quitados) > 8 else ''}. Sube la versión en CHANGELOG.md, "
                          "explica el cambio y ejecuta `python validar.py --congelar`")
    elif nuevos:
        r.error("cifras", f"indicadores nuevos sin registrar en la versión: {', '.join(nuevos)}")


def revisar_sitio(r: Revision, slugs: set[str]) -> None:
    r.control("datos del sitio coherentes")
    resumen = json.loads((DATOS_SITIO / "resumen.json").read_text(encoding="utf-8"))
    panorama = {i["slug"]: i for i in json.loads((DATOS_SITIO / "panorama.json").read_text(encoding="utf-8"))["indicadores"]}
    for ind in resumen["indicadores"]:
        if ind["slug"] not in slugs:
            r.error("datos/resumen.json", f"menciona un indicador inexistente: {ind['slug']}")
        elif ind["slug"] in panorama and abs((panorama[ind["slug"]]["bolivia"] or 0) - (ind["bolivia"] or 0)) > TOLERANCIA:
            r.error("datos/resumen.json", f"el valor de Bolivia de {ind['slug']} no coincide con datos/panorama.json")
    for s in panorama:
        if s not in slugs:
            r.error("datos/panorama.json", f"menciona un indicador inexistente: {s}")

    ipj = json.loads((DATOS_SITIO / "ipj.json").read_text(encoding="utf-8"))
    if len(ipj["departamentos"]) != 9 or len(ipj["dep"]["ipj"]) != 9 or len(ipj["dep"]["comp"]) != 9:
        r.error("datos/ipj.json", "debe tener los 9 departamentos")
    puntajes = [x for par in ipj["dep"]["ipj"] + [ipj["nac"]["ipj"]] for x in par] + \
               [x for fila in ipj["dep"]["comp"] + ipj["dep"]["dim"] for x in fila]
    if any(not 0 <= x <= 100 for x in puntajes):
        r.error("datos/ipj.json", "hay puntajes fuera de 0 a 100")
    if any(len(fila) != len(ipj["comp"]) for fila in ipj["dep"]["comp"]):
        r.error("datos/ipj.json", "cada departamento debe tener los 12 componentes")

    prioridades = json.loads((DATOS_SITIO / "prioridades.json").read_text(encoding="utf-8"))
    claves_ipj = {x["k"] for x in ipj["indicadores"]}
    for p in prioridades:
        for s in p["ind"]:
            if s not in slugs:
                r.error("datos/prioridades.json", f"«{p['t']}» enlaza un indicador inexistente: {s}")
        for k in p["ipj"]:
            if k not in claves_ipj:
                r.error("datos/prioridades.json", f"«{p['t']}» usa un indicador del índice inexistente: {k}")

    participacion = DATOS_SITIO / "participacion.json"
    if participacion.exists():
        part = json.loads(participacion.read_text(encoding="utf-8"))
        for anio, x in part["candidaturas"].items():
            if not 0 <= x["jovenes_18_28"] <= x["total"]:
                r.error("datos/participacion.json", f"candidaturas {anio}: jóvenes fuera de rango")

    calendario = json.loads((DATOS_SITIO / "calendario.json").read_text(encoding="utf-8"))
    for f in calendario["fuentes"]:
        if not all(f.get(c) for c in ["fuente", "ultimo_dato", "nivel", "frecuencia", "proxima"]):
            r.error("datos/calendario.json", f"fila incompleta: {f.get('fuente', '?')}")


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument("--congelar", action="store_true", help="guarda las huellas de las cifras de la versión actual")
    opciones = args.parse_args()

    version = version_changelog()
    carpetas = sorted(p for p in INDICADORES.iterdir() if p.is_dir() and re.match(r"i\d{3}_", p.name))

    if opciones.congelar:
        CONGELADAS.write_text(json.dumps({"version": version, "huellas": {c.name: huella(c / "resultados.csv") for c in carpetas}},
                                         ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"Cifras de {len(carpetas)} indicadores congeladas para la versión {version}.")

    r = Revision()
    municipios = pd.read_csv(DICCIONARIOS / "municipios.csv")
    areas = set(pd.read_csv(DICCIONARIOS / "area.csv")["area"].astype(str)) | {"total"}
    sexos = set(pd.read_csv(DICCIONARIOS / "sexo.csv")["sexo"].astype(str)) | {"total"}
    for carpeta in carpetas:
        revisar_indicador(carpeta, r, set(municipios["codigo_municipio"].astype(int)), areas, sexos)
    revisar_censo(r, municipios)
    revisar_congeladas(r, version, carpetas)
    revisar_sitio(r, {c.name for c in carpetas})

    total = sum(r.controles.values())
    INFORME.write_text(json.dumps({
        "fecha": datetime.now(timezone.utc).date().isoformat(),
        "version": version,
        "indicadores": len(carpetas),
        "controles": total,
        "por_tipo": r.controles,
        "errores": len(r.errores),
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    if r.errores:
        print(f"Se encontraron {len(r.errores)} problemas en {total} controles:\n")
        for e in r.errores:
            print(f"- {e}")
        print("\nLa publicación se detiene hasta corregirlos.")
        sys.exit(1)
    print(f"Datos correctos: {total} controles superados en {len(carpetas)} indicadores (versión {version}).")


if __name__ == "__main__":
    main()
