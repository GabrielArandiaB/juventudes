"""Equivalencias entre rondas de la Encuesta de Hogares (EH).

El código de los indicadores usa los nombres y códigos de la EH 2025. Este
módulo dice, para cada año anterior, qué variable del año corresponde a cada
variable de 2025 y cómo recodificar sus valores para que signifiquen lo mismo.

Reglas:

- Una variable que no aparece en `variables` se lee con el mismo nombre.
- Una variable asignada a `None` no es comparable ese año: el indicador que la
  necesita no se calcula para ese año.
- Los factores de expansión de 2021 a 2024 son los reajustados por el INE con
  las proyecciones de población revisión 2025 (`Factor_Rev2025` y
  `ponderador_Rev2025`), los mismos que usa la EH 2025. Así los porcentajes de
  todos los años se expanden a la misma base de población.

Las equivalencias se verificaron comparando etiquetas de pregunta y de valores
de los diccionarios del INE de cada año.
"""

from __future__ import annotations

# Orden de los motivos de discriminación en 2021 y 2022:
# a orientación, b edad, c sexo, d color de piel, e pertenencia NPIOC,
# f idioma, g vestimenta, h procedencia, i discapacidad, j religión,
# k condición económica, l otro.
# En 2023 a 2025: a color de piel, b pertenencia, c procedencia, d orientación,
# e edad, f sexo, g idioma, h vestimenta, i a l igual.
_MOTIVOS_2021_2022 = {"a": "d", "b": "e", "c": "h", "d": "a", "e": "b", "f": "c",
                      "g": "f", "h": "g", "i": "i", "j": "j", "k": "k", "l": "l"}

_NO_COMPARABLES_SIN_ALQUILER = {"s06a_02b": None}

ANIOS: dict[int, dict] = {
    2025: {
        "archivos": {},
        "pesos": {},
        "variables": {},
        "recodificar": {},
    },
    2024: {
        "archivos": {},
        "pesos": {"Persona": "Factor_Rev2025", "Discriminacion": "ponderador_Rev2025",
                  "Seguridad_Alimentaria": "Factor_Rev2025", "Vivienda_1": "Factor_Rev2025"},
        "variables": {"s05c_09aa": None, **_NO_COMPARABLES_SIN_ALQUILER},
        "recodificar": {
            # 2023-2024: 6 otros hechos, 7 ninguno. En 2025: 6 violencia familiar,
            # 7 otros hechos, 8 ninguno.
            "s09b_02a": {6: 7, 7: 8},
        },
    },
    2023: {
        "archivos": {},
        "pesos": {"Persona": "Factor_Rev2025", "Discriminacion": "ponderador_Rev2025",
                  "Seguridad_Alimentaria": "Factor_Rev2025", "Vivienda_1": "Factor_Rev2025"},
        "variables": {"s05c_09aa": None, **_NO_COMPARABLES_SIN_ALQUILER},
        "recodificar": {"s09b_02a": {6: 7, 7: 8}},
    },
    2022: {
        "archivos": {},
        "pesos": {"Persona": "Factor_Rev2025", "Discriminacion": "ponderador_Rev2025",
                  "Seguridad_Alimentaria": "Factor_Rev2025", "Vivienda_1": "Factor_Rev2025"},
        "variables": {
            # Boleta reducida de 2022: otra numeración en educación y TIC.
            "s03b_10": "s03b_08",
            "s03b_11": "s03b_09",
            "s03c_13": "s03c_11",
            "s03c_13a": "s03c_11a",
            "s03c_15a": "s03c_13a",
            "s03c_16a": "s03c_14a",
            "s03c_16b": "s03c_14b",
            # No se preguntó en 2022.
            "s03a_05": None,
            "s02a_03a": None, "s02a_03b": None, "s02a_03c": None,
            "s02a_03d": None, "s02a_03e": None,
            "s05c_09aa": None,
            "s09a_04": None,
            "s09b_03": None,
            # La lista de delitos de 2022 no tenía agresiones y daba la mitad de
            # victimización que 2023: no se considera comparable.
            "s09b_02a": None,
            # La confianza en la policía es s09b_03 en 2022.
            "s09b_04": "s09b_03",
            **{f"s09a_01{nuevo}": f"s09a_01{viejo}" for nuevo, viejo in _MOTIVOS_2021_2022.items()},
            **_NO_COMPARABLES_SIN_ALQUILER,
        },
        "recodificar": {},
    },
    2021: {
        "archivos": {"Seguridad_Alimentaria": None, "Vivienda_1": None},
        "pesos": {"Persona": "Factor_Rev2025", "Discriminacion": "ponderador_Rev2025"},
        "variables": {
            # Remesas: s05c_08 en 2021.
            "s05c_07": "s05c_08",
            # Razones con categorías de pandemia: no comparables.
            "s03a_05": None,
            "s03b_11": None,
            # Frecuencia de internet con otras categorías.
            "s03c_16b": None,
            "s05c_09aa": None,
            # Módulo de discriminación y seguridad ciudadana en la sección 10.
            **{f"s09a_01{nuevo}": f"s10a_01{viejo}" for nuevo, viejo in _MOTIVOS_2021_2022.items()},
            "s09a_02": "s10a_02",
            "s09a_04": "s10a_04",
            "s09b_01": "s10b_01",
            # La lista de delitos de 2021 tiene 14 categorías distintas.
            "s09b_02a": None,
            "s09b_03": "s10b_03",
            "s09b_04": "s10b_04",
        },
        "recodificar": {},
    },
}


def anios_disponibles() -> list[int]:
    return sorted(ANIOS)
