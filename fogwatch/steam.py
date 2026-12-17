"""Estadísticas de jugador vía API oficial de Steam (Fase 3).

Clave en STEAM_API_KEY (.env local, nunca en código ni chat).
Solo perfiles con detalles de juego públicos.
"""
from __future__ import annotations

import json
import time
import os
import re
import urllib.parse
import urllib.request

APPID_DBD = 381210
BASE = "https://api.steampowered.com"


class ErrorSteam(Exception):
    pass


def _get(ruta: str, parametros: dict) -> dict:
    clave = os.environ.get("STEAM_API_KEY", "").strip()
    if not clave:
        raise ErrorSteam("sin_clave")
    parametros = {**parametros, "key": clave, "format": "json"}
    url = f"{BASE}/{ruta}?" + urllib.parse.urlencode(parametros)
    peticion = urllib.request.Request(
        url, headers={"User-Agent": "FogwatchDBD/0.3 (bot de comunidad)"}
    )
    try:
        with urllib.request.urlopen(peticion, timeout=8) as respuesta:
            return json.loads(respuesta.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        if error.code in (400, 403):
            raise ErrorSteam("perfil_privado") from error
        raise ErrorSteam("api") from error
    except Exception as error:
        raise ErrorSteam("api") from error


def resolver_steamid(entrada: str) -> str:
    """Acepta SteamID64, URL /profiles/…, URL /id/… o nombre personalizado."""
    texto = entrada.strip().rstrip("/")
    coincidencia = re.search(r"(\d{17})", texto)
    if coincidencia:
        return coincidencia.group(1)
    nombre = texto.split("/")[-1]
    datos = _get("ISteamUser/ResolveVanityURL/v1/", {"vanityurl": nombre})
    respuesta = datos.get("response", {})
    if respuesta.get("success") != 1 or not respuesta.get("steamid"):
        raise ErrorSteam("no_encontrado")
    return respuesta["steamid"]


_cache_stats: dict[str, tuple[float, dict]] = {}


def obtener_estadisticas(steamid: str) -> dict[str, float]:
    guardado = _cache_stats.get(steamid)
    if guardado and time.monotonic() - guardado[0] < 300:
        return guardado[1]
    datos = _get(
        "ISteamUserStats/GetUserStatsForGame/v2/",
        {"appid": APPID_DBD, "steamid": steamid},
    )
    jugador = datos.get("playerstats", {})
    stats = jugador.get("stats")
    if not stats:
        raise ErrorSteam("perfil_privado")
    resultado = {s["name"]: s["value"] for s in stats}
    _cache_stats[steamid] = (time.monotonic(), resultado)
    return resultado


def obtener_nombre(steamid: str) -> str | None:
    """Nombre visible de Steam (personaname); None si no se puede leer."""
    try:
        datos = _get(
            "ISteamUser/GetPlayerSummaries/v2/", {"steamids": steamid}
        )
    except ErrorSteam:
        return None
    jugadores = datos.get("response", {}).get("players", [])
    if not jugadores:
        return None
    return jugadores[0].get("personaname") or None
