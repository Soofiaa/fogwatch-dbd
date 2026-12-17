"""Fase 2: registro de códigos y tarjetas, sin red.

Agregados el 17-12-2026 tras el cierre de la fase: la Fase 2 se verificó
en pantalla, pero no tenía tests automatizados como las Fases 0 y 1.
"""
from datetime import date

from fogwatch import codigos, tarjetas
from fogwatch.codigos import Codigo

HOY = date(2026, 12, 17)


def _codigo(**cambios) -> Codigo:
    base = dict(
        codigo="PRUEBA",
        recompensa_es="100 Puntos de Sangre",
        recompensa_en="100 Bloodpoints",
        vence="2027-01-01",
        estado_codigo="reported",
        estado_recompensa="reported",
        estado_vencimiento="reported",
        fuente="NightLight",
        url="https://nightlight.gg/codes",
    )
    base.update(cambios)
    return Codigo(**base)


def test_activos_ordenados_por_vencimiento():
    lista = codigos.activos(HOY)
    assert len(lista) == 7
    vencimientos = [c.vence for c in lista]
    assert vencimientos == sorted(vencimientos)
    assert lista[0].vence == "2026-12-31"
    assert lista[-1].codigo == "ROADTRIP"


def test_vencidos_salen_de_activos():
    # El 12-01-2027 ya vencieron todos menos ROADTRIP (01-10-2027).
    lista = codigos.activos(date(2027, 1, 12))
    assert [c.codigo for c in lista] == ["ROADTRIP"]


def test_descartado_no_es_vigente_y_sin_vencimiento_si():
    assert not _codigo(estado_codigo="discarded").vigente(HOY)
    assert _codigo(vence=None).vigente(HOY)
    assert not _codigo(vence="2026-12-16").vigente(HOY)
    assert _codigo(vence="2026-12-17").vigente(HOY)


def test_buscar_ignora_mayusculas_y_espacios():
    encontrado = codigos.buscar("  scooby ")
    assert encontrado is not None
    assert encontrado.codigo == "SCOOBY"
    assert codigos.buscar("NOEXISTE") is None


def test_todos_los_codigos_traen_fuente_y_estado_por_dato():
    verificado_el, lista = codigos.cargar()
    assert verificado_el == "2026-12-17"
    for c in lista:
        assert c.fuente and c.url.startswith("https://")
        assert c.estado_codigo in {"confirmed", "reported", "unconfirmed", "discarded"}
        assert c.estado_recompensa in {"confirmed", "reported", "unconfirmed", "discarded"}
        assert c.estado_vencimiento in {"confirmed", "reported", "unconfirmed", "discarded"}
        # Los 7 semilla no se anuncian de golpe al reiniciar.
        assert c.anunciar is False


def test_tarjeta_detalle_es_con_estado_y_fuente():
    tarjeta = tarjetas.tarjeta_codigo(codigos.buscar("SCOOBY"), "es")
    texto = str(tarjeta)
    assert "SCOOBY" in texto
    assert "Amuletos" in texto
    assert "Reportado" in texto
    assert "NightLight" in tarjeta["footer"]["text"]
    assert tarjeta["url"] == "https://nightlight.gg/codes"


def test_tarjeta_detalle_en_usa_recompensa_en_ingles():
    tarjeta = tarjetas.tarjeta_codigo(codigos.buscar("DBDDY"), "en")
    texto = str(tarjeta)
    assert "200,000 Bloodpoints" in texto
    assert "Puntos de Sangre" not in texto


def test_tarjeta_lista_muestra_fuente_y_verificacion():
    verificado_el, _ = codigos.cargar()
    tarjeta = tarjetas.tarjeta_codigos(codigos.activos(HOY), "es", verificado_el)
    assert "SCOOBY" in tarjeta["description"]
    assert "NightLight" in tarjeta["footer"]["text"]
    assert "2026-12-17" in tarjeta["footer"]["text"]
