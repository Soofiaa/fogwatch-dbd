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
    assert "17-12-2026" in tarjeta["footer"]["text"]


def test_formatear_fecha_dd_mm_aaaa():
    assert codigos.formatear_fecha("2026-12-31") == "31-12-2026"
    assert codigos.formatear_fecha("2027-01-01") == "01-01-2027"
    assert codigos.formatear_fecha(None) == "—"
    assert codigos.formatear_fecha("") == "—"
    # Fecha inválida: se devuelve tal cual, no se inventa.
    assert codigos.formatear_fecha("pronto") == "pronto"


def test_tarjetas_muestran_fechas_dd_mm_aaaa():
    detalle = tarjetas.tarjeta_codigo(codigos.buscar("DBDDY"), "es")
    texto = str(detalle)
    assert "31-12-2026" in texto
    assert "2026-12-31" not in texto
    lista = tarjetas.tarjeta_codigos(codigos.activos(HOY), "es", "2026-12-17")
    assert "vence 31-12-2026" in lista["description"]
    assert "2026-12-31" not in lista["description"]


def test_por_vencer_agrupa_los_de_dos_dias_o_menos():
    # El 30-12-2026 vencen pronto los del 31-12 y el del 01-01.
    grupo = codigos.por_vencer(codigos.activos(date(2026, 12, 30)), date(2026, 12, 30))
    assert [c.codigo for c in grupo] == [
        "DBDDY",
        "DBDXHH",
        "DBDXHS",
        "SANTACLOWNBNR",
        "HARTSHORNE",
    ]
    # SCOOBY (11-01) y ROADTRIP quedan fuera; sin vencimiento tampoco entra.
    assert codigos.por_vencer([_codigo(vence=None)], HOY) == []
    assert codigos.por_vencer([_codigo(vence="2026-12-19")], HOY)[0].codigo == "PRUEBA"
    assert codigos.por_vencer([_codigo(vence="2026-12-20")], HOY) == []
    assert codigos.por_vencer([_codigo(vence="2026-12-16")], HOY) == []
    assert codigos.por_vencer([_codigo(estado_codigo="discarded")], HOY) == []


def test_vista_por_vencer_separa_sangre_y_recompensas():
    from fogwatch import bot

    hoy = date(2026, 12, 30)
    grupo = codigos.por_vencer(codigos.activos(hoy), hoy)
    vista = bot.vista_por_vencer(grupo, "es")
    textos = []
    for item in vista.children:
        textos.append(getattr(item, "content", ""))
        textos += [getattr(sub, "content", "") for sub in getattr(item, "children", [])]
    texto = "\n".join(textos)
    assert "### 🩸 Puntos de Sangre" in texto
    assert "### 🎁 Recompensas" in texto
    # Los de sangre van en su sección, antes que las recompensas.
    assert texto.index("DBDDY") < texto.index("### 🎁")
    assert texto.index("SANTACLOWNBNR") > texto.index("### 🎁")
    assert "vence 31-12-2026" in texto
    # Grupo solo de sangre: sin sección de recompensas.
    solo_sangre = bot.vista_por_vencer([c for c in grupo if codigos.es_sangre(c)], "en")
    textos_en = "\n".join(
        getattr(item, "content", "")
        + "\n".join(getattr(s, "content", "") for s in getattr(item, "children", []))
        for item in solo_sangre.children
    )
    assert "### 🩸 Bloodpoints" in textos_en
    assert "Rewards" not in textos_en


def test_clave_grupo_cambia_si_entra_un_codigo_nuevo():
    hoy = date(2026, 12, 30)
    grupo = codigos.por_vencer(codigos.activos(hoy), hoy)
    clave = codigos.clave_grupo(grupo, "es")
    assert clave == codigos.clave_grupo(list(reversed(grupo)), "es")
    assert clave != codigos.clave_grupo(grupo, "en")
    assert clave != codigos.clave_grupo(grupo + [_codigo(codigo="NUEVO")], "es")
