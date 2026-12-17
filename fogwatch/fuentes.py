"""Modelo de fuentes y avisos.

Cada dato lleva su estado por campo (confirmado / reportado / sin
confirmar / descartado) y su fuente visible. Sin fuente, no hay aviso.
La clave de deduplicación evita anunciar dos veces lo mismo.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from enum import Enum


class Estado(Enum):
    CONFIRMADO = "confirmed"
    REPORTADO = "reported"
    SIN_CONFIRMAR = "unconfirmed"
    DESCARTADO = "discarded"


class TipoFuente(Enum):
    OFICIAL = "oficial"
    COMUNIDAD_VERIFICADA = "comunidad verificada"


@dataclass(frozen=True)
class Fuente:
    nombre: str
    tipo: TipoFuente
    url: str

    def __post_init__(self) -> None:
        if not self.nombre.strip():
            raise ValueError("La fuente necesita nombre: sin fuente, no hay aviso.")
        if not self.url.startswith(("https://", "http://")):
            raise ValueError("La fuente necesita una URL válida.")


@dataclass
class Dato:
    """Un dato de un aviso, con su propia certeza."""

    campo: str
    valor: str
    estado: Estado
    fuente: Fuente


@dataclass
class Aviso:
    categoria: str  # updates | events | codes | stats
    titulo: str
    datos: list[Dato] = field(default_factory=list)

    def clave_deduplicacion(self) -> str:
        base = "|".join(
            [self.categoria, self.titulo.casefold()]
            + [f"{d.campo}={d.valor.casefold()}" for d in self.datos]
        )
        return hashlib.sha256(base.encode("utf-8")).hexdigest()[:16]
