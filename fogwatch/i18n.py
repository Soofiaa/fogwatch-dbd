"""Idiomas de Fogwatch: tarjeta completa en el idioma del servidor.

Español = español latinoamericano completo, sin inglés entre paréntesis.
Inglés solo para servidores que eligen inglés.
"""
from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
IDIOMAS = ("es", "en")


def cargar(idioma: str) -> dict[str, str]:
    if idioma not in IDIOMAS:
        raise ValueError(f"Idioma no soportado: {idioma!r}. Opciones: {IDIOMAS}")
    ruta = DATA_DIR / f"{idioma}.json"
    return json.loads(ruta.read_text(encoding="utf-8"))


def texto(idioma: str, clave: str) -> str:
    textos = cargar(idioma)
    if clave not in textos:
        raise KeyError(f"Falta la clave {clave!r} en {idioma}.json")
    return textos[clave]


def claves(idioma: str) -> set[str]:
    return set(cargar(idioma))
