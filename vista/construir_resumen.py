#!/usr/bin/env python3
"""Prepara los datos de la portada: indicadores en breve y mapa 3D.

Lee `datos/panorama.json` y `datos/calidad.json` (generados por
`construir_calidad.py`), las frases en lenguaje simple de
`diccionarios/frases.csv` y, para los indicadores del censo, los valores por
municipio. Escribe `datos/resumen.json`.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
VISTA = Path(__file__).resolve().parent
DATOS = VISTA / "datos"
INDICADORES = BASE / "indicadores"
DICCIONARIOS = BASE / "diccionarios"
MIN_DENOMINADOR_MUNICIPAL = 50
CONFIABLES = {"confiable", "precaucion", None}


def fuente_corta(texto: str) -> str:
    if texto.startswith("Censos de Población y Vivienda 2012 y 2024"):
        return "Censos 2012 y 2024 (INE, ODS)"
    if texto.startswith("Ministerio de Educación"):
        return "Ministerio de Educación, SIE 2026 (preliminar)"
    texto = texto.split(".")[0]
    reemplazos = {
        "Censo de Población y Vivienda": "Censo",
        "Encuesta de Demografía y Salud": "EDSA",
        "Encuesta de Hogares": "Encuesta de Hogares",
        "Encuesta Continua de Empleo, cuarto trimestre de": "Encuesta de Empleo",
    }
    for largo, corto in reemplazos.items():
        texto = texto.replace(largo, corto)
    return texto


def main() -> None:
    panorama = json.loads((DATOS / "panorama.json").read_text(encoding="utf-8"))["indicadores"]
    calidad = json.loads((DATOS / "calidad.json").read_text(encoding="utf-8"))["indicadores"]
    frases = pd.read_csv(DICCIONARIOS / "frases.csv").set_index("slug")["frase"].to_dict()
    temas = json.loads((DICCIONARIOS / "temas.json").read_text(encoding="utf-8"))
    municipios = pd.read_csv(DICCIONARIOS / "municipios.csv")

    poblacion = pd.read_csv(INDICADORES / "i001_poblacion_joven" / "resultados.csv")
    poblacion_mun = poblacion.groupby("codigo_municipio")["valor"].sum()

    indicadores = []
    for item in panorama:
        slug = item["slug"]
        if slug not in frases or "revisar_calculo" in item["avisos"]:
            continue
        departamentos = {
            codigo: {"v": dato["valor"], "ok": dato.get("nivel") in CONFIABLES}
            for codigo, dato in item["departamentos"].items()
            if dato["valor"] is not None
        }
        municipal = None
        factor = item.get("escala", 100)
        if not item["encuesta"]:
            datos = pd.read_csv(INDICADORES / slug / "resultados.csv")
            if "codigo_municipio" in datos:
                datos = datos[datos["gestion"] == datos["gestion"].max()]
                g = datos.groupby("codigo_municipio")[["numerador", "denominador"]].sum()
                g = g[g["denominador"] >= MIN_DENOMINADOR_MUNICIPAL]
                municipal = {str(int(c)): round(factor * f.numerador / f.denominador, 1) for c, f in g.iterrows()}
        serie = None
        bloque = calidad.get(slug, {}).get("serie", {}).get("_")
        if bloque:
            serie = [
                {"anio": int(anio), "v": d["bolivia"]["valor"], "ok": d["bolivia"]["nivel"] in CONFIABLES}
                for anio, d in sorted(bloque.items())
                if d.get("bolivia") and d["bolivia"]["nivel"] != "insuficiente"
            ]
        indicadores.append({
            "slug": slug,
            "nombre": item["nombre"],
            "frase": frases[slug],
            "temas": item["temas"],
            "polaridad": item["polaridad"],
            "u": item.get("unidad_corta") or ("%" if factor == 100 else " por 10.000"),
            "registro": item.get("registro", False),
            "nacional": item.get("nacional", False),
            "fuente": (f"SNIS {item['gestion']}" if item.get("registro")
                       else f"{item['fuente_corta']}, {item['gestion']}" if item.get("fuente_corta")
                       else fuente_corta(item["fuente"])),
            "credito": item.get("credito"),
            "medida": item.get("unidad_medida"),
            "anio": item["gestion"],
            "encuesta": item["encuesta"],
            "bolivia": item["bolivia"],
            "dep": departamentos,
            "mun": municipal,
            "brechas": item["brechas"],
            "cambio": item.get("cambio"),
            "serie": serie,
            "avisos": item["avisos"],
        })

    salida = {
        "temas": [{"id": k, "nombre": v["nombre"]} for k, v in temas.items()],
        "departamentos": {str(r.codigo_departamento): r.departamento
                          for r in municipios.drop_duplicates("codigo_departamento").itertuples()},
        "municipios": {str(r.codigo_municipio): [r.municipio, int(r.codigo_departamento),
                                                 int(poblacion_mun.get(r.codigo_municipio, 0))]
                       for r in municipios.itertuples()},
        "indicadores": indicadores,
    }
    (DATOS / "resumen.json").write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(indicadores)} indicadores en breve; "
          f"{sum(1 for i in indicadores if i['mun'])} con datos por municipio")


if __name__ == "__main__":
    main()
