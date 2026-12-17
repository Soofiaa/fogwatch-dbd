"""Tests de la Fase 0: corren sin token y sin red."""
from datetime import datetime, timezone

import pytest

from fogwatch import glosario, i18n, tarjetas
from fogwatch.bot import COMANDOS, token_desde_entorno
from fogwatch.config import AlmacenConfig, ConfigServidor
from fogwatch.fuentes import Aviso, Dato, Estado, Fuente, TipoFuente


def test_paridad_de_idiomas():
    assert i18n.claves("es") == i18n.claves("en")


def test_tarjeta_prueba_completa_en_espanol():
    tarjeta = tarjetas.tarjeta_prueba("es")
    assert "prueba" in tarjeta["title"]
    assert "test" not in tarjeta["title"].casefold()


def test_tarjeta_prueba_en_ingles():
    assert "test card" in tarjetas.tarjeta_prueba("en")["title"]


def test_glosario_nombres_latinos_verificados():
    assert glosario.nombre_es("Dead Hard") == "Fajador"
    assert glosario.nombre_es("Endurance") == "Resistencia"
    assert glosario.nombre_es("Bag of Toys") == "Bolsa de juguetes"


def test_glosario_pendiente_no_inventa():
    assert glosario.nombre_es("Deadliness") == "Deadliness (traducción pendiente)"
    assert glosario.nombre_es("Algo Nuevo") == "Algo Nuevo (traducción pendiente)"


def test_glosario_busca_en_ambos_idiomas():
    assert glosario.buscar("Fajador")["en"] == "Dead Hard"
    assert glosario.buscar("dead hard")["es_latam"] == "Fajador"


def test_config_por_defecto_sin_everyone():
    config = AlmacenConfig().obtener(123)
    assert config.idioma == "es"
    assert config.canal_id is None
    assert config.rol_id is None  # nunca @everyone por defecto


def test_config_guardar_y_leer():
    almacen = AlmacenConfig()
    almacen.guardar(
        ConfigServidor(guild_id=7, idioma="en", canal_id=99, categorias=("codes",))
    )
    leida = almacen.obtener(7)
    assert (leida.idioma, leida.canal_id, leida.categorias) == ("en", 99, ("codes",))


def test_config_rechaza_idioma_y_categoria_invalidos():
    almacen = AlmacenConfig()
    with pytest.raises(ValueError):
        almacen.guardar(ConfigServidor(guild_id=1, idioma="pt"))
    with pytest.raises(ValueError):
        almacen.guardar(ConfigServidor(guild_id=1, categorias=("inventada",)))


def _aviso(estado_codigo=Estado.CONFIRMADO):
    fuente = Fuente(
        "Behaviour Interactive",
        TipoFuente.OFICIAL,
        "https://support.deadbydaylight.com",
    )
    return Aviso(
        categoria="codes",
        titulo="Código nuevo",
        datos=[
            Dato("Código", "EJEMPLO", estado_codigo, fuente),
            Dato("Vencimiento", "31-12-2026", Estado.REPORTADO, fuente),
        ],
    )


def test_estado_por_dato_en_la_tarjeta():
    tarjeta = tarjetas.tarjeta_aviso(
        _aviso(), "es", datetime(2026, 12, 17, tzinfo=timezone.utc)
    )
    valores = [c["value"] for c in tarjeta["fields"]]
    assert any("Confirmado" in v for v in valores)
    assert any("Reportado" in v for v in valores)
    assert "Behaviour Interactive" in tarjeta["footer"]["text"]


def test_deduplicacion_estable():
    assert _aviso().clave_deduplicacion() == _aviso().clave_deduplicacion()


def test_sin_fuente_no_hay_aviso():
    with pytest.raises(ValueError):
        Fuente("", TipoFuente.OFICIAL, "https://example.com")
    with pytest.raises(ValueError):
        Fuente("Alguien", TipoFuente.OFICIAL, "sin-url")


def test_comandos_bilingues_y_configurar_solo_admin():
    assert set(COMANDOS) == {"configurar", "probar", "ayuda", "fuentes"}
    for comando in COMANDOS.values():
        assert comando["en"] and comando["descripcion_es"] and comando["descripcion_en"]
    assert COMANDOS["configurar"]["solo_admin"] is True


def test_sin_token_error_claro(monkeypatch):
    monkeypatch.delenv("DISCORD_TOKEN", raising=False)
    with pytest.raises(SystemExit, match="DISCORD_TOKEN"):
        token_desde_entorno()
