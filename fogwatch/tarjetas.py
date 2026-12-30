"""Tarjetas de aviso (embeds) en el idioma completo del servidor.

Estado en texto, no solo en color. Fuente siempre al pie.
"""
from __future__ import annotations

from datetime import datetime

from . import codigos, i18n
from .fuentes import Aviso, Estado

COLOR_POR_ESTADO = {
    Estado.CONFIRMADO: 0x3E7C4F,
    Estado.REPORTADO: 0xB8860B,
    Estado.SIN_CONFIRMAR: 0x7A1F2B,
    Estado.DESCARTADO: 0x555555,
}


COLOR_IDENTIDAD = 0x241D33


def tarjeta_ayuda(idioma: str) -> dict:
    return {
        "title": i18n.texto(idioma, "help.title"),
        "description": i18n.texto(idioma, "help.body"),
        "color": COLOR_IDENTIDAD,
        "fields": [
            {
                "name": i18n.texto(idioma, "help.commands_title"),
                "value": i18n.texto(idioma, "help.commands"),
                "inline": False,
            },
            {
                "name": i18n.texto(idioma, "help.promise_title"),
                "value": i18n.texto(idioma, "help.promise"),
                "inline": False,
            },
        ],
        "footer": {"text": i18n.texto(idioma, "help.footer")},
    }


def tarjeta_fuentes(idioma: str) -> dict:
    campos = []
    for estado in Estado:
        campos.append(
            {
                "name": i18n.texto(idioma, f"status.{estado.value}"),
                "value": i18n.texto(idioma, f"sources.{estado.value}"),
                "inline": False,
            }
        )
    return {
        "title": i18n.texto(idioma, "sources.title"),
        "description": i18n.texto(idioma, "sources.body"),
        "color": COLOR_IDENTIDAD,
        "fields": campos,
        "footer": {"text": i18n.texto(idioma, "sources.footer")},
    }


def tarjeta_prueba(idioma: str) -> dict:
    return {
        "title": i18n.texto(idioma, "test.title"),
        "description": i18n.texto(idioma, "test.body"),
        "color": COLOR_IDENTIDAD,
        "footer": {"text": i18n.texto(idioma, "test.footer")},
    }


def tarjeta_aviso(aviso: Aviso, idioma: str, publicado: datetime) -> dict:
    campos = []
    for dato in aviso.datos:
        estado = i18n.texto(idioma, f"status.{dato.estado.value}")
        campos.append(
            {
                "name": dato.campo,
                "value": f"{dato.valor}\n{i18n.texto(idioma, 'card.status')}: {estado}",
                "inline": False,
            }
        )
    fuentes = sorted({d.fuente.nombre for d in aviso.datos})
    peor = min(
        (d.estado for d in aviso.datos),
        key=lambda e: list(Estado).index(e),
        default=Estado.SIN_CONFIRMAR,
    )
    return {
        "title": aviso.titulo,
        "color": COLOR_POR_ESTADO[peor],
        "fields": campos,
        "footer": {
            "text": (
                f"{i18n.texto(idioma, 'card.source')}: {', '.join(fuentes)} · "
                f"{i18n.texto(idioma, 'card.published')}: "
                f"{publicado.strftime('%Y-%m-%d %H:%M %Z')}"
            )
        },
    }


def _recortar(texto: str, limite: int = 1024) -> str:
    return texto if len(texto) <= limite else texto[: limite - 1] + "…"


def tarjeta_parche(parche, idioma: str) -> dict:
    from . import glosario
    from .parches import FUENTE_NOMBRE, correcciones, es_evento

    def loc(t: str) -> str:
        return glosario.localizar(t) if idioma == "es" else t

    campos = []
    if parche.plataformas:
        campos.append({
            "name": i18n.texto(idioma, "patch.platforms"),
            "value": parche.plataformas,
            "inline": False,
        })
    balance, eventos, conocidos = [], [], []
    en_bugfixes = False
    for s in parche.secciones:
        if s.nivel == 2:
            en_bugfixes = "bug fix" in s.titulo.lower() or "correcci" in s.titulo.lower()
            if "known issue" in s.titulo.lower() or "problemas conocidos" in s.titulo.lower():
                conocidos.extend(s.lineas)
            continue
        if en_bugfixes:
            continue
        destino = eventos if es_evento(s) else balance
        destino.append(f"**{loc(s.titulo)}**")
        destino.extend(f"• {loc(linea)}" for linea in s.lineas)
    if balance:
        campos.append({
            "name": i18n.texto(idioma, "patch.balance"),
            "value": _recortar("\n".join(balance)),
            "inline": False,
        })
    if eventos:
        campos.append({
            "name": i18n.texto(idioma, "patch.events"),
            "value": _recortar("\n".join(eventos)),
            "inline": False,
        })
    conteo = correcciones(parche)
    if conteo:
        total = sum(conteo.values())
        detalle = " · ".join(f"{loc(k)}: {v}" for k, v in conteo.items())
        campos.append({
            "name": f"{i18n.texto(idioma, 'patch.fixes')} ({total})",
            "value": _recortar(detalle),
            "inline": False,
        })
    if conocidos:
        campos.append({
            "name": i18n.texto(idioma, "patch.known"),
            "value": _recortar("\n".join(f"• {loc(c)}" for c in conocidos)),
            "inline": False,
        })
    return {
        "title": i18n.texto(idioma, "patch.title").format(version=parche.version),
        "url": parche.url,
        "description": i18n.texto(idioma, "patch.summary_note"),
        "color": COLOR_IDENTIDAD,
        "fields": campos[:25],
        "footer": {
            "text": (
                f"{i18n.texto(idioma, 'patch.source')}: {FUENTE_NOMBRE} · "
                f"{i18n.texto(idioma, 'patch.updated')}: {parche.editado[:16].replace('T', ' ')} UTC"
            )
        },
    }


def tarjeta_eventos(parche, idioma: str) -> dict:
    from . import glosario
    from .parches import FUENTE_NOMBRE, es_evento

    def loc(t: str) -> str:
        return glosario.localizar(t) if idioma == "es" else t

    lineas = []
    for s in parche.secciones:
        if es_evento(s):
            lineas.append(f"**{loc(s.titulo)}**")
            lineas.extend(f"• {loc(linea)}" for linea in s.lineas)
    return {
        "title": i18n.texto(idioma, "events.title"),
        "url": parche.url,
        "description": _recortar("\n".join(lineas), 4096)
        if lineas
        else i18n.texto(idioma, "events.none"),
        "color": COLOR_IDENTIDAD,
        "footer": {"text": f"{i18n.texto(idioma, 'patch.source')}: {FUENTE_NOMBRE}"},
    }


def tarjeta_codigos(lista, idioma: str, verificado_el: str) -> dict:
    lineas = []
    for c in lista:
        vence = (
            f"{i18n.texto(idioma, 'codes.expires')} {codigos.formatear_fecha(c.vence)}"
            if c.vence
            else i18n.texto(idioma, "codes.no_expiry")
        )
        lineas.append(f"`{c.codigo}` — {c.recompensa(idioma)} ({vence})")
    return {
        "title": i18n.texto(idioma, "codes.title"),
        "description": _recortar("\n".join(lineas), 4096)
        if lineas
        else i18n.texto(idioma, "codes.none"),
        "color": COLOR_IDENTIDAD,
        "footer": {
            "text": (
                f"{i18n.texto(idioma, 'card.source')}: NightLight · "
                f"{i18n.texto(idioma, 'codes.verified')} {codigos.formatear_fecha(verificado_el)}"
            )
        },
    }


def tarjeta_codigo(c, idioma: str, titulo_clave: str = "codes.detail_title", foto: str = "image") -> dict:
    def estado(clave: str) -> str:
        return i18n.texto(idioma, f"status.{clave}")

    campos = [
        {
            "name": i18n.texto(idioma, "codes.reward"),
            "value": f"{c.recompensa(idioma)}\n{i18n.texto(idioma, 'card.status')}: {estado(c.estado_recompensa)}",
            "inline": False,
        },
        {
            "name": i18n.texto(idioma, "codes.expiry"),
            "value": f"{codigos.formatear_fecha(c.vence) if c.vence else i18n.texto(idioma, 'codes.no_expiry')}\n{i18n.texto(idioma, 'card.status')}: {estado(c.estado_vencimiento)}",
            "inline": False,
        },
    ]
    titulo = i18n.texto(idioma, titulo_clave)
    if "{codigo}" in titulo:
        titulo = titulo.format(codigo=c.codigo)
    tarjeta = {
        "title": titulo,
        "url": c.url,
        "description": f"`{c.codigo}`\n{i18n.texto(idioma, 'codes.redeem')}",
        "color": COLOR_IDENTIDAD,
        "fields": campos,
        "footer": {
            "text": (
                f"{i18n.texto(idioma, 'card.source')}: {c.fuente} · "
                f"{i18n.texto(idioma, 'card.status')}: {estado(c.estado_codigo)}"
            )
        },
    }
    if getattr(c, "imagen", None):
        tarjeta[foto] = {"url": c.imagen}
    return tarjeta


def _numero(valor: float, idioma: str) -> str:
    entero = int(round(valor))
    return f"{entero:,}".replace(",", "." if idioma == "es" else ",")


def tarjeta_estadisticas(nombre: str, stats: dict, idioma: str) -> dict:
    def linea(clave: str, stat: str) -> str:
        return f"{i18n.texto(idioma, clave)}: **{_numero(stats.get(stat, 0), idioma)}**"

    superviviente = "\n".join(
        [
            linea("stats.escapes", "DBD_Escape"),
            linea("stats.hatch", "DBD_EscapeThroughHatch"),
            linea("stats.generators", "DBD_GeneratorPct_float"),
            linea("stats.heals", "DBD_HealPct_float"),
            linea("stats.skillchecks", "DBD_SkillCheckSuccess"),
            linea("stats.unhooks", "DBD_UnhookOrHeal"),
        ]
    )
    asesino = "\n".join(
        [
            linea("stats.sacrifices", "DBD_SacrificedCampers"),
            linea("stats.kills", "DBD_KilledCampers"),
        ]
    )
    return {
        "title": i18n.texto(idioma, "stats.title").format(nombre=nombre),
        "description": linea("stats.bloodpoints", "DBD_BloodwebPoints"),
        "color": COLOR_IDENTIDAD,
        "fields": [
            {"name": i18n.texto(idioma, "stats.survivor"), "value": superviviente, "inline": True},
            {"name": i18n.texto(idioma, "stats.killer"), "value": asesino, "inline": True},
        ],
        "footer": {"text": i18n.texto(idioma, "stats.source")},
    }


def tarjeta_meta(idioma: str) -> dict:
    import json as _json
    from pathlib import Path as _Path

    ruta = _Path(__file__).resolve().parent.parent / "data" / "meta.json"
    datos = _json.loads(ruta.read_text(encoding="utf-8"))
    sufijo = "es" if idioma == "es" else "en"

    def bloque(clave: str, titulo_clave: str) -> dict:
        b = datos[clave]
        lineas = [
            f"{d[f'etiqueta_{sufijo}']}: **{d['valor'] if idioma == 'es' else d['valor_en']}**"
            for d in b["datos"]
        ]
        lineas.append(f"{i18n.texto(idioma, 'meta.period')}: {b['periodo']}")
        lineas.append(f"{i18n.texto(idioma, 'meta.sample')}: {b[f'muestra_{sufijo}']}")
        lineas.append(f"{i18n.texto(idioma, 'card.source')}: {b[f'fuente_{sufijo}']}")
        return {
            "name": i18n.texto(idioma, titulo_clave),
            "value": "\n".join(lineas),
            "inline": False,
        }

    return {
        "title": i18n.texto(idioma, "meta.title"),
        "description": datos[f"nota_{sufijo}"],
        "color": COLOR_IDENTIDAD,
        "fields": [
            bloque("oficial", "meta.official"),
            bloque("comunitario", "meta.community"),
        ],
        "footer": {
            "text": f"{i18n.texto(idioma, 'meta.verified')} {datos['verificado_el']}"
        },
    }


def tarjetas_codigos(lista, idioma: str, verificado_el: str) -> list[dict]:
    """Una tarjeta por código, cada una con su foto si tiene (Discord: máx. 10 embeds)."""
    if not lista:
        return [tarjeta_codigos(lista, idioma, verificado_el)]
    cabecera = {
        "title": i18n.texto(idioma, "codes.title"),
        "description": i18n.texto(idioma, "codes.redeem"),
        "color": COLOR_IDENTIDAD,
        "footer": {"text": f"{i18n.texto(idioma, 'card.source')}: NightLight · {i18n.texto(idioma, 'codes.verified')} {verificado_el}"},
    }
    return [cabecera] + [tarjeta_codigo(c, idioma) for c in lista[:9]]
