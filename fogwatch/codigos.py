"""Códigos de canje (Fase 2).

Registro curado en data/codigos.json con fuente y estado por dato.
No se scrapea ningún tracker: los términos de NightLight prohíben la
recolección automatizada sin consentimiento escrito.
"""
from __future__ import annotations

import json
import os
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
    base = [Codigo(**c) for c in datos["codigos"]]
    conocidos = {c.codigo for c in base}
    return datos.get("verificado_el", ""), base + [c for c in _detectados() if c.codigo not in conocidos]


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


RUTA_DETECTADOS = Path(os.environ.get("FOGWATCH_DETECTADOS", Path(__file__).resolve().parent.parent / "datos" / "codigos_detectados.json"))


def _detectados() -> list[Codigo]:
    try:
        datos = json.loads(RUTA_DETECTADOS.read_text(encoding="utf-8"))
    except Exception:
        return []
    return [Codigo(**c) for c in datos]


def guardar_detectado(c: Codigo) -> bool:
    """Guarda un código detectado si no existe ya en ningún registro."""
    _, lista = cargar()
    if any(x.codigo == c.codigo for x in lista):
        return False
    RUTA_DETECTADOS.parent.mkdir(parents=True, exist_ok=True)
    datos = [x.__dict__ for x in _detectados()] + [c.__dict__]
    RUTA_DETECTADOS.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    return True
