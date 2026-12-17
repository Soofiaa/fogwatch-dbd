"""Glosario EN -> español latinoamericano del juego.

Regla: solo nombres latinos verificados. Si no hay versión latina
verificada, se marca «traducción pendiente»; nunca se inventa ni se usa
español de España. La búsqueda acepta ambos idiomas.
"""
from __future__ import annotations

import json
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "data" / "glosario.json"


def entradas() -> list[dict]:
    return json.loads(RUTA.read_text(encoding="utf-8"))


def nombre_es(termino_en: str) -> str:
    """Nombre latino verificado, o el inglés marcado como pendiente."""
    for e in entradas():
        if e["en"].casefold() == termino_en.casefold():
            if e["estado"] == "verificado" and e["es_latam"]:
                return e["es_latam"]
            return f"{e['en']} (traducción pendiente)"
    return f"{termino_en} (traducción pendiente)"


def buscar(consulta: str) -> dict | None:
    """Busca por nombre en inglés o en español latinoamericano."""
    q = consulta.casefold()
    for e in entradas():
        if e["en"].casefold() == q:
            return e
        if e["es_latam"] and e["es_latam"].casefold() == q:
            return e
    return None


def localizar(texto: str) -> str:
    """Reemplaza nombres verificados por su nombre latino del juego."""
    for e in sorted(entradas(), key=lambda x: -len(x["en"])):
        if e["estado"] == "verificado" and e["es_latam"]:
            texto = texto.replace(e["en"], e["es_latam"])
            texto = texto.replace(f" ({e['es_latam']})", "")
    return texto
