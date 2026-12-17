"""Vigilancia del Bluesky oficial de Behaviour para códigos nuevos.

API pública sin clave. Solo posts del autor oficial; un código detectado
queda confirmado porque lo publicó Behaviour, con su foto oficial.
"""
from __future__ import annotations

import json
import re
import urllib.request
from datetime import date

from .codigos import Codigo, guardar_detectado

AUTOR = "deadbydaylight.com"
URL = (
    "https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed"
    f"?actor={AUTOR}&limit=30&filter=posts_no_replies"
)
PATRON = re.compile(r"\bcode\s+([A-Z0-9]{4,30})\b", re.IGNORECASE)
MESES = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"])}


def _vencimiento(texto: str, publicado: date) -> str | None:
    m = re.search(r"before\s+(\w+)\s+(\d{1,2})(?:st|nd|rd|th)?", texto, re.I)
    if not m or m.group(1).lower() not in MESES:
        return None
    mes, dia = MESES[m.group(1).lower()], int(m.group(2))
    anio = publicado.year + (1 if (mes, dia) < (publicado.month, publicado.day) else 0)
    return date(anio, mes, dia).isoformat()


def detectar() -> list[Codigo]:
    """Lee el feed oficial y guarda códigos nuevos. Devuelve los nuevos."""
    req = urllib.request.Request(URL, headers={"User-Agent": "FogwatchDBD/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        datos = json.load(resp)
    nuevos = []
    for item in datos.get("feed", []):
        post = item.get("post", {})
        if post.get("author", {}).get("handle") != AUTOR:
            continue
        texto = post.get("record", {}).get("text", "")
        m = PATRON.search(texto)
        if not m:
            continue
        codigo = m.group(1).upper()
        if codigo in {"REDEEM", "ENTER"}:
            continue
        imagen = None
        for img in post.get("embed", {}).get("images", []):
            imagen = img.get("fullsize") or img.get("thumb")
            break
        publicado = date.fromisoformat(post["record"]["createdAt"][:10])
        rkey = post["uri"].rsplit("/", 1)[-1]
        c = Codigo(
            codigo=codigo,
            recompensa_es="Publicado por Behaviour en su Bluesky oficial. Revisa la foto y el enlace para el detalle.",
            recompensa_en="Posted by Behaviour on its official Bluesky. See the photo and link for details.",
            vence=_vencimiento(texto, publicado),
            estado_codigo="confirmed",
            estado_recompensa="confirmed",
            estado_vencimiento="confirmed" if _vencimiento(texto, publicado) else "unconfirmed",
            fuente="Behaviour · Bluesky oficial",
            url=f"https://bsky.app/profile/{AUTOR}/post/{rkey}",
            anunciar=True,
            imagen=imagen,
        )
        if guardar_detectado(c):
            nuevos.append(c)
    return nuevos
