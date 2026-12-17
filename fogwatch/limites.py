"""Límite de peticiones: que Fogwatch no se caiga por spam.

Ventana deslizante por persona y grupo de comandos. Si alguien supera el
límite, el bot responde con calma cuánto esperar en vez de seguir
preguntando a Discord, Behaviour o Steam.
"""
from __future__ import annotations

import time
from collections import defaultdict, deque

# grupo -> (máximo de usos, ventana en segundos)
LIMITES = {
    "general": (20, 60),
    "pesado": (5, 60),  # comandos que consultan servicios externos
    "admin": (3, 60),  # publicar tarjetas / configurar
}
PESADOS = {"actualizacion", "parche", "eventos", "vincular", "estadisticas", "comparar"}
ADMIN = {"probar", "configurar"}


def grupo_de(comando: str) -> str:
    if comando in PESADOS:
        return "pesado"
    if comando in ADMIN:
        return "admin"
    return "general"


class Limitador:
    def __init__(self) -> None:
        self._usos: dict[tuple[int, str], deque[float]] = defaultdict(deque)

    def permitir(
        self, usuario_id: int, comando: str, ahora: float | None = None
    ) -> float:
        """0 si puede seguir; si no, segundos que debe esperar."""
        ahora = time.monotonic() if ahora is None else ahora
        grupo = grupo_de(comando)
        maximo, ventana = LIMITES[grupo]
        cola = self._usos[(usuario_id, grupo)]
        while cola and cola[0] <= ahora - ventana:
            cola.popleft()
        if len(cola) >= maximo:
            return max(1.0, ventana - (ahora - cola[0]))
        cola.append(ahora)
        return 0.0
