#!/usr/bin/env python3
"""Inserta la barra común del Observatorio en cada página.

La barra se escribe entre los comentarios <!-- cabecera --> y
<!-- /cabecera -->. Volver a ejecutar el script actualiza todas las páginas.
"""

from pathlib import Path
import re

VISTA = Path(__file__).resolve().parent
PESTANAS = [
    ("index.html", "Inicio"),
    ("datos.html", "Datos y mapa"),
    ("panorama.html", "Por departamento"),
    ("indice.html", "Índice y prioridades"),
    ("evidencia.html", "Evidencia"),
    ("catalogo.html", "Indicadores"),
    ("descargas.html", "Datos abiertos"),
    ("acerca.html", "Metodología"),
]
# Páginas sin pestaña propia que también llevan la barra.
OTRAS = ["reporte.html"]


def cabecera(actual: str) -> str:
    enlaces = "".join(
        f'<a href="{archivo}"{" aria-current=\"page\"" if archivo == actual else ""}>{nombre}</a>'
        for archivo, nombre in PESTANAS
    )
    return (
        "<!-- cabecera -->\n"
        '<header class="obs-barra"><div class="obs-wrap">'
        '<a class="obs-marca" href="index.html"><img src="assets/logo-oscuro.svg" '
        'alt="Dirección Plurinacional de la Juventud"><span>Observatorio Plurinacional de la Juventud</span></a>'
        f'<nav class="obs-tabs" aria-label="Secciones del observatorio">{enlaces}</nav>'
        '</div><div class="obs-tri"></div></header>\n'
        '<p class="obs-actualizado" id="obs-actualizado"></p>'
        '<script src="actualizacion.js?v=20261217b" defer></script>\n'
        "<!-- /cabecera -->"
    )


for archivo in [a for a, _ in PESTANAS] + OTRAS:
    ruta = VISTA / archivo
    texto = ruta.read_text(encoding="utf-8")
    bloque = cabecera(archivo)
    if "<!-- cabecera -->" in texto:
        texto = re.sub(r"<!-- cabecera -->.*?<!-- /cabecera -->", lambda _: bloque, texto, flags=re.S)
    else:
        texto = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + bloque, texto, count=1)
    if 'href="tema.css' not in texto:
        texto = texto.replace("</head>", '  <link rel="stylesheet" href="tema.css">\n</head>', 1)
    ruta.write_text(texto, encoding="utf-8")
    print("cabecera en", archivo)
