"""Fase 3: vinculación Steam y tarjeta de estadísticas, sin red.

La llamada real a Steam se reemplaza por respuestas fijas: estos tests
cubren el parseo de perfiles y los errores, no la API en vivo.
"""
import pytest

from fogwatch import steam, tarjetas

STEAMID = "76561198000000000"


def test_resolver_acepta_steamid64_y_url_profiles_sin_red(monkeypatch):
    def _sin_red(*_args, **_kwargs):
        raise AssertionError("no debería llamar a Steam")

    monkeypatch.setattr(steam, "_get", _sin_red)
    assert steam.resolver_steamid(STEAMID) == STEAMID
    assert steam.resolver_steamid(f"https://steamcommunity.com/profiles/{STEAMID}/") == STEAMID


def test_resolver_nombre_personalizado_y_url_id(monkeypatch):
    llamadas = []

    def _get_falso(ruta, parametros):
        llamadas.append((ruta, parametros))
        return {"response": {"success": 1, "steamid": STEAMID}}

    monkeypatch.setattr(steam, "_get", _get_falso)
    assert steam.resolver_steamid("MsMoonlightBae") == STEAMID
    assert steam.resolver_steamid("https://steamcommunity.com/id/MsMoonlightBae/") == STEAMID
    assert all(p == {"vanityurl": "MsMoonlightBae"} for _r, p in llamadas)


def test_resolver_no_encontrado(monkeypatch):
    monkeypatch.setattr(steam, "_get", lambda *_a, **_k: {"response": {"success": 42}})
    with pytest.raises(steam.ErrorSteam, match="no_encontrado"):
        steam.resolver_steamid("noexiste123")


def test_sin_clave_es_error_claro(monkeypatch):
    monkeypatch.delenv("STEAM_API_KEY", raising=False)
    with pytest.raises(steam.ErrorSteam, match="sin_clave"):
        steam._get("ISteamUser/ResolveVanityURL/v1/", {"vanityurl": "x"})


def test_estadisticas_parsea_y_perfil_privado(monkeypatch):
    monkeypatch.setattr(
        steam,
        "_get",
        lambda *_a, **_k: {
            "playerstats": {"stats": [{"name": "DBD_Escape", "value": 12}]}
        },
    )
    assert steam.obtener_estadisticas(STEAMID) == {"DBD_Escape": 12}

    monkeypatch.setattr(steam, "_get", lambda *_a, **_k: {"playerstats": {}})
    with pytest.raises(steam.ErrorSteam, match="perfil_privado"):
        steam.obtener_estadisticas(STEAMID)


def test_tarjeta_estadisticas_es_y_en_con_fuente():
    stats = {"DBD_Escape": 1234, "DBD_BloodwebPoints": 5678901}
    es = tarjetas.tarjeta_estadisticas("Sofia", stats, "es")
    en = tarjetas.tarjeta_estadisticas("Sofia", stats, "en")
    assert "1.234" in str(es)
    assert "1,234" in str(en)
    assert "Steam" in es["footer"]["text"]
    assert "Steam" in en["footer"]["text"]
