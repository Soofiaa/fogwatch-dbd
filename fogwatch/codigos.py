"""Códigos de canje (Fase 2).

Registro curado en data/codigos.json con fuente y estado por dato.
No se scrapea ningún tracker: los términos de NightLight prohíben la
recolección automatizada sin consentimiento escrito.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import date, timedelta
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


def formatear_fecha(iso: str | None) -> str:
    """Fecha ISO (2026-12-31) -> dd-mm-aaaa (31-12-2026), como la lee Sofia.

    Sin fecha devuelve «—»; si el texto no es una fecha ISO válida se
    devuelve tal cual, nunca se inventa ni se esconde el dato.
    """
    if not iso:
        return "—"
    try:
        return date.fromisoformat(iso).strftime("%d-%m-%Y")
    except ValueError:
        return iso


def es_sangre(c: Codigo) -> bool:
    """¿La recompensa es Puntos de Sangre? (mismo criterio que /codigos)."""
    return "blood" in (c.recompensa_en or "").lower() or "sangre" in (
        c.recompensa_es or ""
    ).lower()


def por_vencer(
    lista: list[Codigo], hoy: date | None = None, dias: int = 2
) -> list[Codigo]:
    """Códigos vigentes que vencen en `dias` días o menos, por vencimiento."""
    hoy = hoy or date.today()
    limite = hoy + timedelta(days=dias)
    grupo = []
    for c in lista:
        if not c.vence or not c.vigente(hoy):
            continue
        try:
            vence = date.fromisoformat(c.vence)
        except ValueError:
            continue
        if vence <= limite:
            grupo.append(c)
    return sorted(grupo, key=lambda c: (c.vence, c.codigo))


def clave_grupo(grupo: list[Codigo], idioma: str) -> str:
    """Clave de deduplicación del aviso agrupado: códigos incluidos + idioma.

    Si mañana entra un código nuevo al grupo, la clave cambia y se manda
    un aviso nuevo con la lista actualizada; el mismo grupo no se repite.
    """
    codigos_grupo = ",".join(sorted(c.codigo for c in grupo))
    return f"codigos-por-vencer:{codigos_grupo}:{idioma}"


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
