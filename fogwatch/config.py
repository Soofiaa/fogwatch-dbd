"""Configuración por servidor en SQLite.

Idioma, canal de avisos, categorías activas y rol opcional a mencionar.
Nunca @everyone por defecto: el rol parte vacío.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

SCHEMA_VERSION = 1
CATEGORIAS = ("updates", "events", "codes", "stats")


@dataclass
class ConfigServidor:
    guild_id: int
    idioma: str = "es"
    canal_id: int | None = None
    categorias: tuple[str, ...] = CATEGORIAS
    rol_id: int | None = None


class AlmacenConfig:
    def __init__(self, ruta: str | Path = ":memory:") -> None:
        self._db = sqlite3.connect(str(ruta))
        self._migrar()

    def _migrar(self) -> None:
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS esquema (version INTEGER NOT NULL)"
        )
        fila = self._db.execute("SELECT version FROM esquema").fetchone()
        version = fila[0] if fila else 0
        if version < 1:
            self._db.execute(
                """CREATE TABLE IF NOT EXISTS servidores (
                    guild_id INTEGER PRIMARY KEY,
                    idioma TEXT NOT NULL DEFAULT 'es',
                    canal_id INTEGER,
                    categorias TEXT NOT NULL,
                    rol_id INTEGER
                )"""
            )
            self._db.execute("DELETE FROM esquema")
            self._db.execute(
                "INSERT INTO esquema (version) VALUES (?)", (SCHEMA_VERSION,)
            )
            self._db.commit()

    def obtener(self, guild_id: int) -> ConfigServidor:
        fila = self._db.execute(
            "SELECT idioma, canal_id, categorias, rol_id FROM servidores "
            "WHERE guild_id = ?",
            (guild_id,),
        ).fetchone()
        if fila is None:
            return ConfigServidor(guild_id=guild_id)
        idioma, canal_id, categorias, rol_id = fila
        return ConfigServidor(
            guild_id=guild_id,
            idioma=idioma,
            canal_id=canal_id,
            categorias=tuple(c for c in categorias.split(",") if c),
            rol_id=rol_id,
        )

    def guardar(self, config: ConfigServidor) -> ConfigServidor:
        if config.idioma not in ("es", "en"):
            raise ValueError(f"Idioma no soportado: {config.idioma!r}")
        invalidas = [c for c in config.categorias if c not in CATEGORIAS]
        if invalidas:
            raise ValueError(f"Categorías no válidas: {invalidas}")
        self._db.execute(
            """INSERT INTO servidores (guild_id, idioma, canal_id, categorias, rol_id)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(guild_id) DO UPDATE SET
                 idioma = excluded.idioma,
                 canal_id = excluded.canal_id,
                 categorias = excluded.categorias,
                 rol_id = excluded.rol_id""",
            (
                config.guild_id,
                config.idioma,
                config.canal_id,
                ",".join(config.categorias),
                config.rol_id,
            ),
        )
        self._db.commit()
        return config


# --- Registro de avisos enviados (sin duplicados, Fase 1) ---
def _crear_tabla_avisos(almacen: AlmacenConfig) -> None:
    almacen._db.execute(
        """CREATE TABLE IF NOT EXISTS avisos (
            guild_id INTEGER NOT NULL,
            clave TEXT NOT NULL,
            PRIMARY KEY (guild_id, clave)
        )"""
    )
    almacen._db.commit()


def aviso_ya_enviado(almacen: AlmacenConfig, guild_id: int, clave: str) -> bool:
    _crear_tabla_avisos(almacen)
    fila = almacen._db.execute(
        "SELECT 1 FROM avisos WHERE guild_id = ? AND clave = ?",
        (guild_id, clave),
    ).fetchone()
    return fila is not None


def registrar_aviso(almacen: AlmacenConfig, guild_id: int, clave: str) -> None:
    _crear_tabla_avisos(almacen)
    almacen._db.execute(
        "INSERT OR IGNORE INTO avisos (guild_id, clave) VALUES (?, ?)",
        (guild_id, clave),
    )
    almacen._db.commit()


def _crear_tabla_vinculos(almacen: AlmacenConfig) -> None:
    with almacen._db:
        almacen._db.execute(
            """CREATE TABLE IF NOT EXISTS vinculos (
                   usuario_id INTEGER PRIMARY KEY,
                   steamid TEXT NOT NULL
               )"""
        )


def guardar_vinculo(almacen: AlmacenConfig, usuario_id: int, steamid: str) -> None:
    _crear_tabla_vinculos(almacen)
    with almacen._db:
        almacen._db.execute(
            "INSERT OR REPLACE INTO vinculos (usuario_id, steamid) VALUES (?, ?)",
            (usuario_id, steamid),
        )


def obtener_vinculo(almacen: AlmacenConfig, usuario_id: int) -> str | None:
    _crear_tabla_vinculos(almacen)
    fila = almacen._db.execute(
        "SELECT steamid FROM vinculos WHERE usuario_id = ?", (usuario_id,)
    ).fetchone()
    return fila[0] if fila else None


def borrar_servidor(almacen: AlmacenConfig, guild_id: int) -> None:
    """Al expulsar el bot, los ajustes del servidor se borran de inmediato."""
    _crear_tabla_avisos(almacen)
    almacen._db.execute("DELETE FROM servidores WHERE guild_id = ?", (guild_id,))
    almacen._db.execute("DELETE FROM avisos WHERE guild_id = ?", (guild_id,))
    almacen._db.commit()


# --- Mensaje de bienvenida enviado (para borrarlo al re-presentarse) ---
def _crear_tabla_bienvenida(almacen: AlmacenConfig) -> None:
    almacen._db.execute(
        """CREATE TABLE IF NOT EXISTS bienvenida_mensajes (
            guild_id INTEGER PRIMARY KEY,
            canal_id INTEGER NOT NULL,
            mensaje_id INTEGER NOT NULL
        )"""
    )
    almacen._db.commit()


def guardar_bienvenida(almacen, guild_id, canal_id, mensaje_id) -> None:
    _crear_tabla_bienvenida(almacen)
    almacen._db.execute(
        "INSERT INTO bienvenida_mensajes VALUES (?,?,?) "
        "ON CONFLICT(guild_id) DO UPDATE SET canal_id=excluded.canal_id, mensaje_id=excluded.mensaje_id",
        (guild_id, canal_id, mensaje_id))
    almacen._db.commit()


def obtener_bienvenida(almacen, guild_id):
    _crear_tabla_bienvenida(almacen)
    fila = almacen._db.execute(
        "SELECT canal_id, mensaje_id FROM bienvenida_mensajes WHERE guild_id=?",
        (guild_id,)).fetchone()
    return fila if fila else None
