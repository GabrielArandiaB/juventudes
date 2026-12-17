#!/usr/bin/env python3
"""Edad de las candidaturas y de las autoridades electas a la Asamblea Legislativa.

Usa las listas de candidaturas de 2014, 2019 y 2025 del Órgano Electoral
Plurinacional y los resultados de 2025, recopilados por Mauricio Foronda en
https://github.com/mauforonda/elecciones2025 (carpeta candidaturas/datos).
Escribe vista/datos/participacion.json, que usa la página Índice y prioridades.

Solo cuenta a la Asamblea Legislativa (diputaciones y senadurías), titulares.
Juventud: 18 a 28 años (la Ley 342 empieza a los 16, pero no se puede ser
candidato antes de los 18).
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
URL = "https://raw.githubusercontent.com/mauforonda/elecciones2025/main/candidaturas/datos/"
CACHE = Path.home() / ".cache" / "observatorio" / "elecciones"
FECHAS = {2014: "2014-10-12", 2019: "2019-10-20", 2025: "2025-08-17"}


def leer(nombre: str) -> Path:
    ruta = CACHE / nombre
    if not ruta.exists():
        ruta.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL + nombre, ruta)
    return ruta


def candidaturas(anio: int) -> pd.DataFrame:
    d = pd.read_parquet(leer(f"{anio}.parquet"))
    if "fecha_nacimiento" in d and anio != 2014:
        nac = pd.to_datetime(d["fecha_nacimiento"], errors="coerce")
        d["edad"] = ((pd.Timestamp(FECHAS[anio]) - nac).dt.days / 365.25) // 1
    d["edad"] = pd.to_numeric(d["edad"], errors="coerce")
    d["sexo"] = d.get("genero", d.get("sexo"))
    tipo = d["candidatura"].str.lower().str.replace(r"\s+", " ", regex=True)
    d["asamblea"] = tipo.str.contains("diputad|senador")
    d["titular"] = d["titularidad"].str.upper().str.startswith("TITULAR")
    return d[d["asamblea"] & d["titular"]].copy()


def resumen(d: pd.DataFrame) -> dict:
    return {
        "total": int(len(d)),
        "jovenes_18_28": int((d["edad"] <= 28).sum()),
        "pct_18_28": round(100 * (d["edad"] <= 28).mean(), 1),
        "pct_menos_35": round(100 * (d["edad"] < 35).mean(), 1),
        "edad_mediana": float(d["edad"].median()),
        "mujeres_pct_entre_jovenes": round(100 * (d.loc[d["edad"] <= 28, "sexo"] == "F").mean(), 1) if (d["edad"] <= 28).any() else None,
    }


def main() -> None:
    salida = {"fuente": "Órgano Electoral Plurinacional, listas de candidaturas 2014, 2019 y 2025 y resultados 2025. "
                        "Datos recopilados por M. Foronda (github.com/mauforonda/elecciones2025).",
              "nota": "Asamblea Legislativa Plurinacional (diputaciones y senadurías), solo titulares. Edad el día de la elección.",
              "candidaturas": {}, "electos_2025": None}
    for anio in FECHAS:
        salida["candidaturas"][str(anio)] = resumen(candidaturas(anio))
    c = candidaturas(2025)
    ganadores = pd.read_csv(leer("ganadores.csv"), dtype=str)
    electos = c.merge(ganadores, on="nro_documento")
    electos = electos[electos["ganador"].str.lower() == "true"]
    salida["electos_2025"] = resumen(electos)
    ruta = BASE / "vista" / "datos" / "participacion.json"
    ruta.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(salida, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
