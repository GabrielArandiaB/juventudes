#!/usr/bin/env python3
"""Avisa cuando el INE publica o actualiza datos que usa el Observatorio.

Revisa dos fuentes:

1. El catálogo de documentos del INE que Mauricio Foronda actualiza a diario
   (github.com/mauforonda/catalogo-ine): tablas y boletines de la Encuesta de
   Hogares, la Encuesta Continua de Empleo, la EDSA, los censos y la pobreza.
2. El Archivo Nacional de Datos del INE (ANDA), donde se publican los
   microdatos: busca encuestas de la gestión actual o la anterior.

Compara con lo que ya vio (herramientas/ine_visto.json). Si encuentra algo
nuevo, escribe un resumen en avisos_ine.md y actualiza ine_visto.json. El
workflow «Vigilar publicaciones del INE» abre un issue en GitHub con ese
resumen.

Uso:
    python herramientas/vigilar_ine.py            # revisa y escribe avisos_ine.md si hay novedades
    python herramientas/vigilar_ine.py --iniciar  # guarda el estado actual sin avisar
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import urllib.request
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ESTADO = BASE / "herramientas" / "ine_visto.json"
AVISOS = BASE / "avisos_ine.md"
CATALOGO = "https://raw.githubusercontent.com/mauforonda/catalogo-ine/master/catalogo.csv"
ANDA = "https://anda.ine.gob.bo/index.php/api/catalog/search?ps=100&page={}"
RELEVANTE = re.compile(r"hogares|continua de empleo|indicadores de empleo|demograf|edsa|censo|pobreza|juvent|j[oó]ven", re.I)
ENCUESTAS = re.compile(r"encuesta de hogares|continua de empleo|demograf[ií]a y salud|censo", re.I)


def descargar(url: str, timeout: int = 60) -> str:
    pedido = urllib.request.Request(url, headers={"User-Agent": "observatorio-juventud/1.0"})
    with urllib.request.urlopen(pedido, timeout=timeout) as r:
        return r.read().decode("utf-8")


def documentos() -> dict[str, dict]:
    filas = csv.DictReader(io.StringIO(descargar(CATALOGO)))
    return {f["link"]: {"nombre": f["nombre"], "pagina": f["pagina"], "modificado": f["modificado"]}
            for f in filas if RELEVANTE.search(f"{f['nombre']} {f['pagina']}")}


def microdatos() -> dict[str, dict] | None:
    filas = []
    try:
        for pagina in range(1, 11):
            lote = json.loads(descargar(ANDA.format(pagina), timeout=30)).get("result", {}).get("rows", [])
            if not lote:
                break
            filas += lote
    except Exception as error:  # el ANDA a veces no responde; no debe frenar el resto
        print(f"No se pudo consultar el ANDA: {error}")
        return None
    recientes = {str(date.today().year - 1), str(date.today().year)}
    salida = {}
    for f in filas:
        titulo = f.get("title", "")
        anios = {str(f.get("year_start")), str(f.get("year_end"))} | set(re.findall(r"20\d\d", f"{titulo} {f.get('idno', '')}"))
        if ENCUESTAS.search(titulo) and anios & recientes:
            salida[str(f.get("idno") or f.get("id"))] = {"titulo": titulo, "anio": f.get("year_end")}
    return salida


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--iniciar", action="store_true")
    a = p.parse_args()
    previo = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {"documentos": {}, "microdatos": {}}
    docs = documentos()
    micro = microdatos()
    nuevos = [d for l, d in docs.items() if l not in previo["documentos"]]
    nuevos_l = [l for l in docs if l not in previo["documentos"]]
    cambiados = [(l, d) for l, d in docs.items() if l in previo["documentos"] and d["modificado"]
                 and d["modificado"] != previo["documentos"][l].get("modificado")]
    micro_nuevos = [] if micro is None else [(k, v) for k, v in micro.items() if k not in previo["microdatos"]]

    estado = {"revisado": date.today().isoformat(), "documentos": docs,
              "microdatos": {**previo["microdatos"], **(micro or {})}}
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    if a.iniciar:
        print(f"Estado inicial: {len(docs)} documentos y {len(micro or {})} encuestas en el ANDA.")
        return
    if not (nuevos or cambiados or micro_nuevos):
        print("Sin novedades.")
        AVISOS.unlink(missing_ok=True)
        return
    lineas = ["El INE publicó o actualizó datos que pueden servir al Observatorio.", ""]
    if micro_nuevos:
        lineas += ["## Microdatos nuevos en el ANDA", ""] + [f"- {v['titulo']} ({k})" for k, v in micro_nuevos] + [""]
        lineas += ["Si es una Encuesta de Hogares, una Encuesta Continua de Empleo del cuarto trimestre, una EDSA o un censo, "
                   "toca descargarla, recalcular los indicadores, subir la versión y actualizar el calendario.", ""]
    if nuevos:
        lineas += ["## Documentos nuevos", ""] + [f"- [{d['nombre']}]({l}) · {d['pagina']}" for l, d in zip(nuevos_l, nuevos)][:60] + [""]
    if cambiados:
        lineas += ["## Documentos actualizados", ""] + [f"- [{d['nombre']}]({l}) · {d['modificado'][:10]}" for l, d in cambiados][:60] + [""]
    lineas += ["Fuente: catálogo del INE mantenido por M. Foronda (github.com/mauforonda/catalogo-ine) y ANDA del INE."]
    AVISOS.write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
