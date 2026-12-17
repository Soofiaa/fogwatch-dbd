"""Códigos de canje (Fase 2).

Registro curado en data/codigos.json con fuente y estado por dato.
No se scrapea ningún tracker: los términos de NightLight prohíben la
recolección automatizada sin consentimiento escrito.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "data" / "codigos.json"


@dataclass
class Codigo:
    codigo: str
    recompensa_es: str
    recompensa_en: str
    vence: str | None
    estado_codigo: str
    estado_recompensa: str
    estado_vencimiento: str
    fuente: str
    url: str
    anunciar: bool = True
    imagen: str | None = None

    def recompensa(self, idioma: str) -> str:
        return self.recompensa_es if idioma == "es" else self.recompensa_en

    def vigente(self, hoy: date | None = None) -> bool:
        if self.estado_codigo == "discarded":
            return False
        if not self.vence:
            return True
        return date.fromisoformat(self.vence) >= (hoy or date.today())

    @property
    def clave(self) -> str:
        return f"codigo:{self.codigo}"


def cargar() -> tuple[str, list[Codigo]]:
    datos = json.loads(RUTA.read_text(encoding="utf-8"))
    return datos.get("verificado_el", ""), [Codigo(**c) for c in datos["codigos"]]


def activos(hoy: date | None = None) -> list[Codigo]:
    _, lista = cargar()
    return sorted(
        (c for c in lista if c.vigente(hoy)),
        key=lambda c: c.vence or "9999-12-31",
    )


def buscar(codigo: str) -> Codigo | None:
    _, lista = cargar()
    for c in lista:
        if c.codigo.casefold() == codigo.strip().casefold():
            return c
    return None
