"""Notas de parche oficiales de Behaviour (Fase 1).

Fuente: API pública del centro de ayuda de Dead by Daylight. Se lee la
sección de notas de parche; cada artículo trae título, fechas de creación
y edición, URL oficial y cuerpo HTML estructurado (h2/h3/h4 + listas).
"""
from __future__ import annotations

import json
import re
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser

SECCION_PARCHES = 6713961045524
def _api(idioma: str) -> str:
    locale = "es" if idioma == "es" else "en-us"
    return (
        f"https://support.deadbydaylight.com/api/v2/help_center/{locale}"
        f"/sections/{SECCION_PARCHES}/articles.json"
        "?sort_by=created_at&sort_order=desc&per_page=5"
    )
FUENTE_NOMBRE = "Behaviour Interactive (soporte oficial)"


@dataclass
class Seccion:
    titulo: str
    nivel: int
    lineas: list[str] = field(default_factory=list)


@dataclass
class Parche:
    articulo_id: int
    version: str
    titulo: str
    url: str
    creado: str
    editado: str
    plataformas: str
    secciones: list[Seccion]

    @property
    def clave(self) -> str:
        return f"parche:{self.articulo_id}:{self.editado}"


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.secciones: list[Seccion] = []
        self._actual: Seccion | None = None
        self._captura: str | None = None
        self._buffer: list[str] = []
        self._en_li = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("div", "p") and self._en_li == 0 and not self._captura:
            self._captura = tag
            self._buffer = []
        elif tag in ("h2", "h3", "h4"):
            self._captura = tag
            self._buffer = []
        elif tag == "li":
            if self._en_li == 0:
                self._captura = "li"
                self._buffer = []
            self._en_li += 1
        elif tag == "br" and self._captura:
            self._buffer.append(" ")

    def handle_endtag(self, tag):
        if tag in ("div", "p") and self._captura == tag and self._en_li == 0:
            texto = " ".join("".join(self._buffer).split())
            self._captura = None
            if not texto:
                return
            # Encabezado corto sin punto final; si no, línea de contenido.
            if len(texto) <= 60 and not texto.endswith((".", "!", "?", ":")):
                nivel = 2 if texto.lower() in (
                    "contenido", "content", "corrección de errores",
                    "bug fixes", "problemas conocidos", "known issues",
                ) else 3
                self._actual = Seccion(titulo=texto, nivel=nivel)
                self.secciones.append(self._actual)
            elif self._actual is not None:
                self._actual.lineas.append(texto)
        elif tag in ("h2", "h3", "h4") and self._captura == tag:
            titulo = " ".join("".join(self._buffer).split())
            if titulo:
                self._actual = Seccion(titulo=titulo, nivel=int(tag[1]))
                self.secciones.append(self._actual)
            self._captura = None
        elif tag == "li":
            self._en_li -= 1
            if self._en_li == 0 and self._captura == "li":
                linea = " ".join("".join(self._buffer).split())
                if linea and self._actual is not None:
                    self._actual.lineas.append(linea)
                self._captura = None

    def handle_data(self, data):
        if self._captura:
            self._buffer.append(data)


def _plataformas(html: str) -> str:
    m = re.search(r"For Players On:.*?</td>\s*<td[^>]*>(.*?)</td>", html, re.S)
    if not m:
        return ""
    texto = re.sub(r"<[^>]+>", " ", m.group(1))
    texto = " ".join(texto.split())
    return texto.split("*")[0].strip().rstrip(",")


def parsear_articulo(articulo: dict) -> Parche:
    titulo = articulo.get("title", "")
    m = re.match(r"\s*([\d.]+)", titulo)
    parser = _Parser()
    parser.feed(articulo.get("body") or "")
    return Parche(
        articulo_id=articulo["id"],
        version=m.group(1) if m else titulo,
        titulo=titulo,
        url=articulo.get("html_url", ""),
        creado=articulo.get("created_at", ""),
        editado=articulo.get("edited_at") or articulo.get("updated_at", ""),
        plataformas=_plataformas(articulo.get("body") or ""),
        secciones=[s for s in parser.secciones if s.lineas or s.nivel == 2],
    )


def obtener_parches(limite: int = 5, idioma: str = "en") -> list[Parche]:
    peticion = urllib.request.Request(
        _api(idioma), headers={"User-Agent": "FogwatchDBD/0.1 (bot de comunidad)"}
    )
    with urllib.request.urlopen(peticion, timeout=20) as respuesta:
        datos = json.loads(respuesta.read().decode("utf-8"))
    parches = []
    for articulo in datos.get("articles", []):
        titulo = (articulo.get("title") or "").lower()
        if "patch notes" in titulo or "parche" in titulo:
            parches.append(parsear_articulo(articulo))
    return parches[:limite]


def es_evento(seccion: Seccion) -> bool:
    t = seccion.titulo.lower()
    return any(x in t for x in ("event", "modifier", "evento", "modificador"))


def correcciones(parche: Parche) -> dict[str, int]:
    """Conteo de correcciones por categoría (secciones bajo Bug Fixes)."""
    conteo: dict[str, int] = {}
    en_bugfixes = False
    for s in parche.secciones:
        if s.nivel == 2:
            en_bugfixes = "bug fix" in s.titulo.lower() or "correcci" in s.titulo.lower()
        elif en_bugfixes and s.nivel == 3:
            conteo[s.titulo] = len(s.lineas)
    return conteo
