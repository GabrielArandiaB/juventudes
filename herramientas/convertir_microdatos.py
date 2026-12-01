#!/usr/bin/env python3
"""Convierte los .sav del INE a parquet con los nombres que espera el observatorio.

Uso:
    python herramientas/convertir_microdatos.py CARPETA_CON_SAV CARPETA_SALIDA

Busca EH{año}_*.sav y ECE_4T{año}.sav dentro de CARPETA_CON_SAV y escribe
CARPETA_SALIDA/eh{año}/EH{año}_Persona.parquet, ..., y
CARPETA_SALIDA/ece_4t{año}/ECE_4T{año}.parquet. Luego declare esas carpetas en
config.local.toml (eh2021 = ".../eh2021", etc.).

Requiere pyreadstat y pyarrow. Los microdatos no deben subirse al repositorio.
"""

import re
import sys
from pathlib import Path

import pyreadstat


def nombre_eh(anio: int, archivo: Path) -> str:
    base = re.sub(rf"^EH{anio}_", "", archivo.stem.replace(" ", "_"))
    base = {"Personas": "Persona", "Vivienda": "Vivienda_1"}.get(base, base)
    return f"EH{anio}_{base}.parquet"


def convertir(origen: Path, destino: Path) -> None:
    if destino.exists():
        return
    try:
        datos, _ = pyreadstat.read_sav(str(origen))
    except Exception:
        datos, _ = pyreadstat.read_sav(str(origen), encoding="latin1")
    destino.parent.mkdir(parents=True, exist_ok=True)
    datos.to_parquet(destino, index=False)
    print(destino, datos.shape)


def main() -> None:
    raiz, salida = Path(sys.argv[1]), Path(sys.argv[2])
    for sav in raiz.rglob("*.sav"):
        if m := re.match(r"EH(\d{4})_", sav.name):
            anio = int(m.group(1))
            convertir(sav, salida / f"eh{anio}" / nombre_eh(anio, sav))
        elif m := re.match(r"ECE_4T(\d{4})\.sav$", sav.name):
            anio = int(m.group(1))
            convertir(sav, salida / f"ece_4t{anio}" / f"ECE_4T{anio}.parquet")


if __name__ == "__main__":
    main()
