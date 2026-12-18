#!/usr/bin/env python3
"""Prepara los datos abiertos y la fecha de actualización del sitio.

Se ejecuta al publicar, después de `construir_resumen.py`. Escribe en
`vista/datos/`:

- `version.json`: versión de los datos (la primera de CHANGELOG.md), fecha de
  esa versión y fecha de la última publicación del sitio.
- `abiertos/`: un CSV y una ficha por indicador, tablas resumen por
  departamento y por municipio, el Índice de Progreso de la Juventud, un libro
  de Excel con todo lo resumido y un ZIP con el paquete completo.
- `abiertos/catalogo.json`: la lista de archivos que muestra la página
  "Datos abiertos", con su tamaño.

Nada de esto se guarda en el repositorio: se genera de nuevo en cada
publicación a partir de los resultados de cada indicador.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "herramientas"))
import graficos  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
VISTA = BASE / "vista"
DATOS = VISTA / "datos"
SALIDA = DATOS / "abiertos"
INDICADORES = BASE / "indicadores"
DICCIONARIOS = BASE / "diccionarios"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
LICENCIA = "Creative Commons Atribución 4.0 Internacional (CC BY 4.0)"


def fecha_texto(fecha: datetime) -> str:
    return f"{fecha.day} de {MESES[fecha.month - 1]} de {fecha.year}"


def version_actual() -> dict:
    cambios = (BASE / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(r"^## (\d{4}\.\d{2}\.\d+) \((\d{1,2}) de (\w+) de (\d{4})\)", cambios, flags=re.M)
    if not m:
        raise SystemExit("No encontré la versión en CHANGELOG.md")
    datos = datetime(int(m.group(4)), MESES.index(m.group(3).lower()) + 1, int(m.group(2)))
    try:
        sitio = subprocess.run(["git", "log", "-1", "--format=%cI"], cwd=BASE, capture_output=True,
                               text=True, check=True).stdout.strip()
        sitio = datetime.fromisoformat(sitio)
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        sitio = datetime.now(timezone.utc)
    return {
        "version": m.group(1),
        "fecha_datos": datos.date().isoformat(),
        "fecha_datos_texto": fecha_texto(datos),
        "fecha_sitio": sitio.date().isoformat(),
        "fecha_sitio_texto": fecha_texto(sitio),
        "commit": os.environ.get("GITHUB_SHA", "")[:7],
    }


def leeme(version: dict) -> str:
    return f"""Observatorio Plurinacional de la Juventud: datos abiertos
Versión {version['version']} ({version['fecha_datos_texto']})

Indicadores sobre las personas jóvenes de 16 a 28 años en Bolivia, calculados por el
Observatorio Plurinacional de la Juventud (Dirección Plurinacional de la Juventud) con
datos del Instituto Nacional de Estadística (INE): Censo de Población y Vivienda 2024,
Encuesta de Demografía y Salud 2023, Encuesta de Hogares 2021 a 2025 y Encuesta
Continua de Empleo del cuarto trimestre de 2021 a 2025.

Contenido
- indicadores/<codigo>.csv: tabla completa de resultados de cada indicador.
- indicadores/<codigo>.json: ficha técnica (definición, población, método y campos).
- resumen_departamental.csv: valor de Bolivia y de cada departamento, último año.
- resumen_municipal.csv: indicadores del Censo 2024 por municipio (porcentaje).
- indice_progreso_juventud.csv: Índice de Progreso de la Juventud 2020 y 2024 por
  departamento (Save the Children Bolivia e IISEC-UCB, jóvenes de 18 a 28 años).
- diccionarios/: códigos de municipios, áreas, sexo y temas.

Notas
- Los microdatos del INE no se incluyen: solo resultados agregados.
- Las cifras de encuesta tienen margen de error. Las fichas y la página
  "Metodología" explican cómo leer la precisión (coeficiente de variación).
- Los porcentajes de municipio se calculan con al menos 50 personas en el denominador.

Licencia: {LICENCIA}. Puedes copiar, redistribuir y adaptar los datos citando la fuente.
Cómo citar: Dirección Plurinacional de la Juventud y Foronda, M. (2026). Observatorio
Plurinacional de la Juventud: indicadores de personas de 16 a 28 años (versión
{version['version']}). Datos del INE. Consultado el [fecha].
"""


def tamano(ruta: Path) -> str:
    b = ruta.stat().st_size
    if b < 1024 * 1024:
        return f"{max(1, round(b / 1024))} KB"
    return f"{b / 1024 / 1024:.1f} MB".replace(".", ",")


def main() -> None:
    version = version_actual()
    (DATOS / "version.json").write_text(json.dumps(version, ensure_ascii=False, indent=1), encoding="utf-8")

    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    (SALIDA / "indicadores").mkdir(parents=True)

    resumen = json.loads((DATOS / "resumen.json").read_text(encoding="utf-8"))
    panorama = json.loads((DATOS / "panorama.json").read_text(encoding="utf-8"))["indicadores"]
    ipj = json.loads((DATOS / "ipj.json").read_text(encoding="utf-8"))
    temas = json.loads((DICCIONARIOS / "temas.json").read_text(encoding="utf-8"))
    municipios = pd.read_csv(DICCIONARIOS / "municipios.csv")
    deps = municipios.drop_duplicates("codigo_departamento").set_index("codigo_departamento")["departamento"].to_dict()

    # Un CSV y una ficha por indicador
    catalogo = []
    for carpeta in sorted(p for p in INDICADORES.iterdir() if (p / "resultados.csv").exists()):
        ficha = json.loads((carpeta / "ficha.json").read_text(encoding="utf-8"))
        shutil.copyfile(carpeta / "resultados.csv", SALIDA / "indicadores" / f"{carpeta.name}.csv")
        shutil.copyfile(carpeta / "ficha.json", SALIDA / "indicadores" / f"{carpeta.name}.json")
        catalogo.append({
            "slug": carpeta.name,
            "codigo": ficha.get("codigo", ""),
            "nombre": ficha.get("nombre", carpeta.name),
            "tema": temas.get((ficha.get("temas") or [""])[0], {}).get("nombre", ""),
            "fuente": ficha.get("fuente", ""),
            "unidad": ficha.get("unidad_medida", ""),
            "definicion": ficha.get("definicion_conceptual", ""),
            "csv": f"datos/abiertos/indicadores/{carpeta.name}.csv",
            "ficha": f"datos/abiertos/indicadores/{carpeta.name}.json",
            "tamano": tamano(carpeta / "resultados.csv"),
        })

    # Resumen por departamento (último año de cada indicador)
    filas = []
    for item in panorama:
        fila = {
            "codigo": item["slug"].split("_")[0].upper(),
            "indicador": item["nombre"],
            "slug": item["slug"],
            "tema": temas.get((item["temas"] or [""])[0], {}).get("nombre", ""),
            "fuente": item["fuente"],
            "anio": item["gestion"],
            "polaridad": {1: "más alto es mejor", -1: "más alto es peor"}.get(item["polaridad"], "descriptivo"),
            "Bolivia": item["bolivia"],
        }
        for codigo, nombre in deps.items():
            dato = item["departamentos"].get(str(codigo), {})
            fila[nombre] = dato.get("valor")
            fila[f"{nombre} (precisión)"] = dato.get("nivel", "" if item.get("nacional") or not dato
                                                     else "censo" if not item["encuesta"] else "")
        filas.append(fila)
    dep = pd.DataFrame(filas)
    dep.to_csv(SALIDA / "resumen_departamental.csv", index=False, encoding="utf-8-sig")

    # Resumen por municipio (indicadores del censo)
    censo = [i for i in resumen["indicadores"] if i.get("mun")]
    mun = municipios[["codigo_municipio", "municipio", "codigo_departamento", "departamento"]].copy()
    mun["jovenes_16_28"] = mun["codigo_municipio"].astype(str).map(lambda c: resumen["municipios"].get(c, [0, 0, 0])[2])
    for ind in censo:
        mun[ind["nombre"]] = mun["codigo_municipio"].astype(str).map(ind["mun"])
    mun.to_csv(SALIDA / "resumen_municipal.csv", index=False, encoding="utf-8-sig")

    # Índice de Progreso de la Juventud
    filas = []
    for j, nombre in enumerate(["Bolivia"] + ipj["departamentos"]):
        if j == 0:
            base = {"territorio": nombre, "ipj_2020": ipj["nac"]["ipj"][0], "ipj_2024": ipj["nac"]["ipj"][1]}
            base.update({f"{d} 2024": ipj["nac"]["dim"][k][1] for k, d in enumerate(ipj["dimn"])})
            base.update({f"{c} 2024": ipj["nac"]["comp"][k][1] for k, c in enumerate(ipj["comp"])})
        else:
            i = j - 1
            base = {"territorio": nombre, "ipj_2020": ipj["dep"]["ipj"][i][0], "ipj_2024": ipj["dep"]["ipj"][i][1]}
            base.update({f"{d} 2024": ipj["dep"]["dim"][i][k] for k, d in enumerate(ipj["dimn"])})
            base.update({f"{c} 2024": ipj["dep"]["comp"][i][k] for k, c in enumerate(ipj["comp"])})
        filas.append(base)
    ipj_df = pd.DataFrame(filas)
    ipj_df.to_csv(SALIDA / "indice_progreso_juventud.csv", index=False, encoding="utf-8-sig")
    ipj_ind = pd.DataFrame([{
        "indicador": x["n"], "unidad": x["u"], "fuente": x["fuente"], "anio_base": x["anio_base"],
        "Bolivia_base": x["base"], "Bolivia_2024": x["nac"], **dict(zip(ipj["departamentos"], x["dep"]))
    } for x in ipj["indicadores"]])

    # Libro de Excel con lo resumido
    cat_df = pd.DataFrame(catalogo)[["codigo", "nombre", "tema", "fuente", "unidad", "definicion", "slug"]]
    with pd.ExcelWriter(SALIDA / "observatorio_juventud_resumen.xlsx", engine="openpyxl") as libro:
        pd.DataFrame({"Observatorio Plurinacional de la Juventud": leeme(version).splitlines()}).to_excel(libro, sheet_name="Léeme", index=False)
        cat_df.to_excel(libro, sheet_name="Catálogo", index=False)
        dep.to_excel(libro, sheet_name="Por departamento", index=False)
        mun.to_excel(libro, sheet_name="Por municipio (Censo)", index=False)
        ipj_df.to_excel(libro, sheet_name="Índice de Progreso", index=False)
        ipj_ind.to_excel(libro, sheet_name="Indicadores del Índice", index=False)
        for hoja in libro.book.worksheets:
            hoja.freeze_panes = "B2" if hoja.title != "Léeme" else None
            for col in hoja.columns:
                ancho = max(len(str(c.value or "")) for c in col[:60])
                hoja.column_dimensions[col[0].column_letter].width = min(max(10, ancho + 2), 60)

    # Paquete completo
    texto = leeme(version)
    (SALIDA / "LEEME.txt").write_text(texto, encoding="utf-8")
    zip_nombre = f"observatorio_juventud_datos_{version['version']}.zip"
    with zipfile.ZipFile(SALIDA / zip_nombre, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("LEEME.txt", texto)
        for nombre in ["resumen_departamental.csv", "resumen_municipal.csv", "indice_progreso_juventud.csv"]:
            z.write(SALIDA / nombre, nombre)
        for archivo in sorted((SALIDA / "indicadores").iterdir()):
            z.write(archivo, f"indicadores/{archivo.name}")
        for archivo in sorted(DICCIONARIOS.iterdir()):
            z.write(archivo, f"diccionarios/{archivo.name}")

    # Gráficos para informes (PNG), uno por tipo e indicador
    graficos.estilo()
    datos_graf = graficos.Datos()
    nombres_tipo = {"departamentos": "por departamento", "brechas": "brechas", "serie": "evolución", "mapa": "mapa municipal"}
    por_slug = {c["slug"]: c for c in catalogo}
    carpeta_graf = SALIDA / "graficos"
    n_graf = 0
    with zipfile.ZipFile(SALIDA / "graficos_observatorio_juventud.zip", "w", zipfile.ZIP_STORED) as zg:
        for slug in datos_graf.por_slug:
            hechos = graficos.generar(datos_graf, slug, carpeta_graf)
            por_slug[slug]["graficos"] = [{"tipo": nombres_tipo[t], "archivo": f"datos/abiertos/graficos/{r.name}"} for t, r in hechos.items()]
            for r in hechos.values():
                zg.write(r, r.name)
            n_graf += len(hechos)

    paquetes = [
        {"id": "zip", "titulo": "Paquete completo", "detalle": "Todos los indicadores con sus fichas, las tablas resumen, el Índice de Progreso de la Juventud y los diccionarios de códigos.", "archivo": f"datos/abiertos/{zip_nombre}", "formato": "ZIP"},
        {"id": "xlsx", "titulo": "Resumen en Excel", "detalle": "Un libro con el catálogo, los valores por departamento y por municipio y el Índice de Progreso de la Juventud.", "archivo": "datos/abiertos/observatorio_juventud_resumen.xlsx", "formato": "Excel"},
        {"id": "dep", "titulo": "Resumen por departamento", "detalle": "Valor de Bolivia y de cada departamento en el último año, con la precisión de las cifras de encuesta.", "archivo": "datos/abiertos/resumen_departamental.csv", "formato": "CSV"},
        {"id": "mun", "titulo": "Resumen por municipio", "detalle": "Indicadores del Censo 2024 para los 343 municipios, con el número de jóvenes.", "archivo": "datos/abiertos/resumen_municipal.csv", "formato": "CSV"},
        {"id": "graficos", "titulo": "Gráficos para informes", "detalle": f"{n_graf} gráficos en PNG listos para Word o PDF: departamentos, brechas, evolución y mapa municipal de cada indicador, con título y fuente.", "archivo": "datos/abiertos/graficos_observatorio_juventud.zip", "formato": "ZIP"},
        {"id": "ipj", "titulo": "Índice de Progreso de la Juventud", "detalle": "Puntaje 2020 y 2024, dimensiones y componentes de Bolivia y cada departamento.", "archivo": "datos/abiertos/indice_progreso_juventud.csv", "formato": "CSV"},
    ]
    for p in paquetes:
        p["tamano"] = tamano(VISTA / p["archivo"])
    (SALIDA / "catalogo.json").write_text(json.dumps({"version": version, "licencia": LICENCIA, "paquetes": paquetes,
                                                      "indicadores": catalogo}, ensure_ascii=False), encoding="utf-8")
    print(f"versión {version['version']}; {len(catalogo)} indicadores; {n_graf} gráficos; paquete de {tamano(SALIDA / zip_nombre)}")


if __name__ == "__main__":
    main()
