"""Equivalencias entre rondas del cuarto trimestre de la Encuesta Continua de Empleo.

Los indicadores usan los nombres y códigos de la ECE 4T-2025. Las rondas 2021 a
2024 tienen los mismos nombres de variable y los factores de expansión ya
reajustados por el INE a las proyecciones revisión 2025 (`fact_trim_act`).
Solo cambian algunas categorías, que se recodifican aquí. Una variable asignada
a `None` no es comparable ese año y el indicador que la usa se omite.
"""

# En 2021-2023, s2_06 (razón para no buscar trabajo) tenía 12 "por la pandemia"
# y 13 "por otras causas". En 2025, 12 es "por otras causas". La pandemia se
# suma a "otra razón".
_RAZON_SIN_PANDEMIA = {"s2_06": {13: 12}}

ANIOS = {
    2025: {"variables": {}, "recodificar": {}},
    2024: {"variables": {}, "recodificar": {}},
    2023: {"variables": {}, "recodificar": _RAZON_SIN_PANDEMIA},
    2022: {"variables": {}, "recodificar": _RAZON_SIN_PANDEMIA},
    2021: {
        # Seguro de salud, vacaciones, aguinaldo y aporte actual a la AFP no se
        # preguntaron en el 4T-2021.
        "variables": {"s2_36a": None, "s2_36b": None, "s2_36c": None, "s2_64a": None},
        "recodificar": _RAZON_SIN_PANDEMIA,
    },
}
