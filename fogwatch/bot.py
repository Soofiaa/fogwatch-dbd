"""Arranque del bot y comandos slash de la Fase 0.

El token vive solo en la variable de entorno DISCORD_TOKEN (archivo .env
local, ignorado por git). Nunca se imprime.
"""
from __future__ import annotations

import asyncio
import os

try:
    import discord
    from discord import app_commands
except ImportError:  # los tests de lógica corren sin discord.py
    discord = None
    app_commands = None

from . import bluesky, codigos, i18n, limites, parches, steam, tarjetas
from .config import (
    guardar_vinculo,
    obtener_vinculo,
    CATEGORIAS,
    AlmacenConfig,
    ConfigServidor,
    aviso_ya_enviado,
    borrar_servidor,
    registrar_aviso,
    guardar_bienvenida,
    obtener_bienvenida,
)

# Nombre y descripción de cada comando en ambos idiomas: Discord muestra
# el comando en el idioma de cada persona.
COMANDOS = {
    "configurar": {
        "en": "settings",
        "descripcion_es": "Configura idioma, canal y avisos de Fogwatch",
        "descripcion_en": "Set Fogwatch language, channel and alerts",
        "solo_admin": True,
    },
    "ayuda": {
        "en": "help",
        "descripcion_es": "Qué hace Fogwatch DBD y sus comandos",
        "descripcion_en": "What Fogwatch DBD does and its commands",
        "solo_admin": False,
    },
    "actualizacion": {
        "en": "update",
        "descripcion_es": "La actualización más reciente de Dead by Daylight",
        "descripcion_en": "The latest Dead by Daylight update",
        "solo_admin": False,
    },
    "parche": {
        "en": "patch",
        "descripcion_es": "Notas del parche más reciente, con detalle",
        "descripcion_en": "Latest patch notes, in detail",
        "solo_admin": False,
    },
    "eventos": {
        "en": "events",
        "descripcion_es": "Eventos vigentes y próximos del juego",
        "descripcion_en": "Current and upcoming in-game events",
        "solo_admin": False,
    },
    "codigos": {
        "en": "codes",
        "descripcion_es": "Códigos activos de Dead by Daylight",
        "descripcion_en": "Active Dead by Daylight codes",
        "solo_admin": False,
    },
    "codigo": {
        "en": "code",
        "descripcion_es": "Detalle de un código: recompensa, vencimiento y fuente",
        "descripcion_en": "Code detail: reward, expiry and source",
        "solo_admin": False,
    },
    "vincular": {
        "en": "link",
        "descripcion_es": "Vincula tu cuenta de Steam para ver tus datos",
        "descripcion_en": "Link your Steam account to see your stats",
        "solo_admin": False,
    },
    "datos": {
        "en": "stats",
        "descripcion_es": "Tus datos de Steam de Dead by Daylight",
        "descripcion_en": "Your Dead by Daylight Steam stats",
        "solo_admin": False,
    },
    "comparar": {
        "en": "compare",
        "descripcion_es": "Compara tus datos con otra persona vinculada",
        "descripcion_en": "Compare your stats with another linked person",
        "solo_admin": False,
    },
    "meta": {
        "en": "meta",
        "descripcion_es": "Meta del juego con fuente, período y muestra",
        "descripcion_en": "Game meta with source, period and sample",
        "solo_admin": False,
    },
    "fuentes": {
        "en": "sources",
        "descripcion_es": "De dónde salen los datos y qué significa cada estado",
        "descripcion_en": "Where the data comes from and what each status means",
        "solo_admin": False,
    },
}


if app_commands is not None:
    class TraductorComandos(app_commands.Translator):
        """Nombres y descripciones en inglés según COMANDOS.

        El nombre base y la descripción base van en español; Discord
        pide la traducción al sincronizar y muestra cada comando en el
        idioma de la persona (p. ej. /datos en español, /stats en
        inglés). Sin traducción, Discord usa el texto base.
        """

        async def translate(self, string, locale, context):
            codigo = str(getattr(locale, "value", locale)).lower()
            if not codigo.startswith("en"):
                return None
            texto = str(string)
            ubicacion = getattr(context, "location", None)
            if ubicacion == app_commands.TranslationContextLocation.command_name:
                for nombre, datos in COMANDOS.items():
                    if texto == nombre:
                        return datos["en"]
            if ubicacion == app_commands.TranslationContextLocation.command_description:
                for datos in COMANDOS.values():
                    if texto == datos["descripcion_es"]:
                        return datos["descripcion_en"]
            if ubicacion == app_commands.TranslationContextLocation.parameter_name:
                return {"compartir": "share"}.get(texto)
            if ubicacion == app_commands.TranslationContextLocation.parameter_description:
                return {
                    "¿Mostrar tus datos en el canal? No por defecto":
                        "Show your stats in the channel? No by default",
                }.get(texto)
            return None


def cargar_env(ruta: str = ".env") -> None:
    """Carga variables desde un .env local, sin pisar las ya definidas."""
    try:
        lineas = open(ruta, encoding="utf-8").read().splitlines()
    except FileNotFoundError:
        return
    for linea in lineas:
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip())


def token_desde_entorno() -> str:
    cargar_env()
    token = os.environ.get("DISCORD_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "Falta DISCORD_TOKEN. Crea un archivo .env local con "
            "DISCORD_TOKEN=tu-token (ver .env.example y el README). "
            "Nunca compartas ese token."
        )
    return token


def vista_por_vencer(grupo, idioma: str):
    """Aviso agrupado «Códigos que vencen pronto» (decisión de Sofia).

    Un solo mensaje, separado en Puntos de Sangre (imagen chica al lado)
    y Recompensas (galería), como /codigos. Orden por vencimiento dentro
    de cada grupo y fechas dd-mm-aaaa.
    """
    vista = discord.ui.LayoutView(timeout=None)
    vista.add_item(
        discord.ui.TextDisplay(f"## {i18n.texto(idioma, 'codes.expiring_soon')}")
    )
    sangre = [c for c in grupo if codigos.es_sangre(c)]
    otros = [c for c in grupo if c not in sangre]
    for titulo, subgrupo in (
        ("🩸 Puntos de Sangre" if idioma == "es" else "🩸 Bloodpoints", sangre),
        ("🎁 Recompensas" if idioma == "es" else "🎁 Rewards", otros),
    ):
        if not subgrupo:
            continue
        lineas = [f"### {titulo}"] + [
            f"`{c.codigo}` · {c.recompensa(idioma)} · "
            f"{i18n.texto(idioma, 'codes.expires')} "
            f"{codigos.formatear_fecha(c.vence)}"
            for c in subgrupo
        ]
        fotos = [c for c in subgrupo if c.imagen]
        if subgrupo is sangre and fotos:
            # Ícono chico al lado del texto, no galería grande.
            seccion = discord.ui.Section(accessory=discord.ui.Thumbnail(fotos[0].imagen))
            seccion.add_item(discord.ui.TextDisplay("\n".join(lineas)))
            vista.add_item(seccion)
            continue
        vista.add_item(discord.ui.TextDisplay("\n".join(lineas)))
        if fotos:
            galeria = discord.ui.MediaGallery()
            for c in fotos[:10]:
                galeria.add_item(media=c.imagen, description=c.codigo)
            vista.add_item(galeria)
    fuentes = ", ".join(sorted({c.fuente for c in grupo}))
    vista.add_item(
        discord.ui.TextDisplay(
            f"{i18n.texto(idioma, 'codes.redeem')}\n"
            f"{i18n.texto(idioma, 'card.source')}: {fuentes}"
        )
    )
    return vista


def crear_bot(almacen: AlmacenConfig | None = None):
    """Crea el cliente de discord.py con los comandos de la Fase 0."""
    if discord is None:
        raise SystemExit(
            "Falta discord.py. Instala las dependencias con "
            "pip install -r requirements.txt"
        )
    almacen = almacen or AlmacenConfig(
        os.environ.get("FOGWATCH_DB", "fogwatch.sqlite3")
    )
    intents = discord.Intents.default()
    cliente = discord.Client(intents=intents)
    arbol = app_commands.CommandTree(cliente)
    cliente.arbol = arbol
    limitador = limites.Limitador()

    async def _revisar_limite(interaccion: discord.Interaction) -> bool:
        nombre = interaccion.command.name if interaccion.command else ""
        espera = limitador.permitir(interaccion.user.id, nombre)
        if espera:
            idioma = idioma_de(interaccion.guild_id)
            await interaccion.response.send_message(
                i18n.texto(idioma, "limits.cooldown").format(
                    segundos=int(espera) + 1
                ),
                ephemeral=True,
            )
            return False
        return True

    arbol.interaction_check = _revisar_limite

    def idioma_de(guild_id: int | None) -> str:
        if guild_id is None:
            return "es"
        return almacen.obtener(guild_id).idioma


    # --- Bienvenida con botón «Configurar» (persistente) ---
    # El botón lo ven todos, pero el panel solo se abre a administradores.
    def _es_admin(interaccion) -> bool:
        permisos = getattr(interaccion.user, "guild_permissions", None)
        return bool(permisos and permisos.administrator)


    def idioma_persona(interaccion) -> str:
        """Idioma de quien toca el botón, según su Discord.

        Inglés o español según su locale; cualquier otro idioma usa el
        idioma configurado del servidor. Independiente del idioma de
        avisos que se elige en el panel.
        """
        locale = str(getattr(interaccion, "locale", "") or "").lower()
        if locale.startswith("en"):
            return "en"
        if locale.startswith("es"):
            return "es"
        return idioma_de(interaccion.guild_id)

    def _aviso_no_admin(idioma: str) -> str:
        return ("Only a server administrator can do this. 🙂"
                if idioma == "en" else
                "Esto lo puede hacer un administrador del servidor. 🙂")

    def _texto_panel(idioma: str) -> str:
        if idioma == "en":
            return ("**Set up Fogwatch** (just once)\n"
                    "1. Pick the language.\n"
                    "2. Pick the channel for announcements.\n"
                    "Done: all announcements arrive there, nothing else to pick.")
        return ("**Configura Fogwatch** (una sola vez)\n"
                "1. Elige el idioma.\n"
                "2. Elige el canal donde quieres los avisos.\n"
                "Y listo: llegan todos los avisos a ese canal, sin elegir nada más.")

    class PanelConfig(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)

        @discord.ui.select(
            custom_id="fogwatch_panel_idioma",
            placeholder="Idioma / Language",
            options=[
                discord.SelectOption(label="Español", value="es"),
                discord.SelectOption(label="English", value="en"),
            ],
        )
        async def elegir_idioma(self, interaccion, select):
            if not _es_admin(interaccion):
                await interaccion.response.send_message(
                    _aviso_no_admin(idioma_persona(interaccion)),
                    ephemeral=True)
                return
            config = almacen.obtener(interaccion.guild_id)
            config.idioma = select.values[0]
            almacen.guardar(config)
            await interaccion.response.edit_message(
                content=_texto_panel(idioma_persona(interaccion)), view=self)

        @discord.ui.select(
            custom_id="fogwatch_panel_canal",
            placeholder="Canal de avisos / Announcements channel",
            cls=discord.ui.ChannelSelect,
            channel_types=[discord.ChannelType.text],
        )
        async def elegir_canal(self, interaccion, select):
            if not _es_admin(interaccion):
                await interaccion.response.send_message(
                    _aviso_no_admin(idioma_persona(interaccion)),
                    ephemeral=True)
                return
            config = almacen.obtener(interaccion.guild_id)
            config.canal_id = select.values[0].id
            config.categorias = CATEGORIAS  # todos los avisos, sin elegir
            almacen.guardar(config)
            if idioma_persona(interaccion) == "en":
                mensaje = f"✅ Done: announcements will arrive in <#{config.canal_id}>."
            else:
                mensaje = f"✅ Listo: los avisos llegarán a <#{config.canal_id}>."
            await interaccion.response.edit_message(content=mensaje, view=None)

    class Bienvenida(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)

        @discord.ui.button(label="Configurar / Set up",
                           style=discord.ButtonStyle.primary,
                           custom_id="fogwatch_configurar")
        async def configurar_boton(self, interaccion, boton):
            idioma = idioma_persona(interaccion)
            if not _es_admin(interaccion):
                await interaccion.response.send_message(
                    _aviso_no_admin(idioma), ephemeral=True)
                return
            await interaccion.response.send_message(
                _texto_panel(idioma), view=PanelConfig(), ephemeral=True)

    cliente.add_view(Bienvenida())
    cliente.add_view(PanelConfig())

    @arbol.command(name="ayuda", description=COMANDOS["ayuda"]["descripcion_es"])
    async def ayuda(interaccion: discord.Interaction) -> None:
        idioma = idioma_de(interaccion.guild_id)
        embed = discord.Embed.from_dict(tarjetas.tarjeta_ayuda(idioma))
        await interaccion.response.send_message(embed=embed, ephemeral=True)

    @arbol.command(name="fuentes", description=COMANDOS["fuentes"]["descripcion_es"])
    async def fuentes(interaccion: discord.Interaction) -> None:
        idioma = idioma_de(interaccion.guild_id)
        embed = discord.Embed.from_dict(tarjetas.tarjeta_fuentes(idioma))
        await interaccion.response.send_message(embed=embed)

    _cache_parches: dict[str, tuple[float, list]] = {}

    async def _obtener_parches(idioma: str) -> list:
        import time as _time

        guardado = _cache_parches.get(idioma)
        if guardado and _time.monotonic() - guardado[0] < 600:
            return guardado[1]
        lista = await asyncio.to_thread(parches.obtener_parches, 5, idioma)
        _cache_parches[idioma] = (_time.monotonic(), lista)
        return lista

    async def _parche_actual(interaccion, constructor) -> None:
        idioma = idioma_de(interaccion.guild_id)
        await interaccion.response.defer()
        try:
            lista = await _obtener_parches(idioma)
        except Exception:
            await interaccion.followup.send(
                i18n.texto(idioma, "patch.error"), ephemeral=True
            )
            return
        if not lista:
            await interaccion.followup.send(
                i18n.texto(idioma, "patch.none"), ephemeral=True
            )
            return
        embed = discord.Embed.from_dict(constructor(lista[0], idioma))
        await interaccion.followup.send(embed=embed)

    @arbol.command(
        name="actualizacion",
        description=COMANDOS["actualizacion"]["descripcion_es"],
    )
    async def actualizacion(interaccion: discord.Interaction) -> None:
        await _parche_actual(interaccion, tarjetas.tarjeta_parche)

    @arbol.command(name="parche", description=COMANDOS["parche"]["descripcion_es"])
    async def parche(interaccion: discord.Interaction) -> None:
        await _parche_actual(interaccion, tarjetas.tarjeta_parche)

    @arbol.command(
        name="eventos", description=COMANDOS["eventos"]["descripcion_es"]
    )
    async def eventos(interaccion: discord.Interaction) -> None:
        await _parche_actual(interaccion, tarjetas.tarjeta_eventos)

    @arbol.command(name="codigos", description=COMANDOS["codigos"]["descripcion_es"])
    async def codigos_cmd(interaccion: discord.Interaction) -> None:
        idioma = idioma_de(interaccion.guild_id)
        verificado, _ = codigos.cargar()
        activos = codigos.activos()
        vista = discord.ui.LayoutView(timeout=None)
        sangre = [c for c in activos if codigos.es_sangre(c)]
        otros = [c for c in activos if c not in sangre]
        cabecera = [f"## {i18n.texto(idioma, 'codes.title')}", i18n.texto(idioma, "codes.redeem")]
        vista.add_item(discord.ui.TextDisplay("\n".join(cabecera)))
        for titulo, grupo in (
            ("🩸 Puntos de Sangre" if idioma == "es" else "🩸 Bloodpoints", sangre),
            ("🎁 Recompensas" if idioma == "es" else "🎁 Rewards", otros),
        ):
            if not grupo:
                continue
            lineas = [f"### {titulo}"] + [
                f"`{c.codigo}` · {c.recompensa(idioma)} · {codigos.formatear_fecha(c.vence)}" for c in grupo
            ]
            fotos = [c for c in grupo if c.imagen]
            if grupo is sangre and fotos:
                # Ícono chico al lado del texto, no galería grande.
                seccion = discord.ui.Section(accessory=discord.ui.Thumbnail(fotos[0].imagen))
                seccion.add_item(discord.ui.TextDisplay("\n".join(lineas)))
                vista.add_item(seccion)
                continue
            vista.add_item(discord.ui.TextDisplay("\n".join(lineas)))
            if fotos:
                galeria = discord.ui.MediaGallery()
                for c in fotos[:10]:
                    galeria.add_item(media=c.imagen, description=c.codigo)
                vista.add_item(galeria)
        vista.add_item(discord.ui.TextDisplay(
            f"{i18n.texto(idioma, 'card.source')}: NightLight · {i18n.texto(idioma, 'codes.verified')} {codigos.formatear_fecha(verificado)}"
        ))
        await interaccion.response.send_message(view=vista)

    @arbol.command(name="codigo", description=COMANDOS["codigo"]["descripcion_es"])
    async def codigo_cmd(interaccion: discord.Interaction, codigo: str) -> None:
        idioma = idioma_de(interaccion.guild_id)
        encontrado = codigos.buscar(codigo)
        if encontrado is None:
            await interaccion.response.send_message(
                i18n.texto(idioma, "codes.not_found"), ephemeral=True
            )
            return
        embed = discord.Embed.from_dict(tarjetas.tarjeta_codigo(encontrado, idioma))
        await interaccion.response.send_message(embed=embed)

    def _error_steam(idioma: str, error: steam.ErrorSteam) -> str:
        claves = {
            "sin_clave": "stats.no_key",
            "perfil_privado": "stats.private",
            "no_encontrado": "stats.not_found",
        }
        return i18n.texto(idioma, claves.get(str(error), "stats.error"))

    @arbol.command(name="vincular", description=COMANDOS["vincular"]["descripcion_es"])
    async def vincular_cmd(interaccion: discord.Interaction, perfil: str) -> None:
        idioma = idioma_de(interaccion.guild_id)
        await interaccion.response.defer(ephemeral=True)
        try:
            steamid = await asyncio.to_thread(steam.resolver_steamid, perfil)
        except steam.ErrorSteam as error:
            print(f"Fogwatch: error vinculando Steam: {error}")
            await interaccion.followup.send(_error_steam(idioma, error), ephemeral=True)
            return
        guardar_vinculo(almacen, interaccion.user.id, steamid)
        await interaccion.followup.send(i18n.texto(idioma, "stats.linked"), ephemeral=True)

    @arbol.command(name="datos", description=COMANDOS["datos"]["descripcion_es"])
    @app_commands.describe(
        compartir="¿Mostrar tus datos en el canal? No por defecto"
    )
    async def datos_cmd(
        interaccion: discord.Interaction,
        usuario: discord.Member | None = None,
        compartir: bool = False,
    ) -> None:
        idioma = idioma_de(interaccion.guild_id)
        objetivo = usuario or interaccion.user
        steamid = obtener_vinculo(almacen, objetivo.id)
        if steamid is None:
            await interaccion.response.send_message(
                i18n.texto(idioma, "stats.not_linked"), ephemeral=True
            )
            return
        # Privado por defecto; compartir solo publica los datos propios.
        publico = compartir and objetivo.id == interaccion.user.id
        await interaccion.response.defer(ephemeral=not publico)
        try:
            stats = await asyncio.to_thread(steam.obtener_estadisticas, steamid)
            nombre_steam = await asyncio.to_thread(steam.obtener_nombre, steamid)
        except steam.ErrorSteam as error:
            await interaccion.followup.send(_error_steam(idioma, error), ephemeral=True)
            return
        embed = discord.Embed.from_dict(
            tarjetas.tarjeta_estadisticas(nombre_steam or objetivo.display_name, stats, idioma)
        )
        await interaccion.followup.send(embed=embed, ephemeral=not publico)

    @arbol.command(name="comparar", description=COMANDOS["comparar"]["descripcion_es"])
    async def comparar_cmd(
        interaccion: discord.Interaction, usuario: discord.Member
    ) -> None:
        idioma = idioma_de(interaccion.guild_id)
        propio = obtener_vinculo(almacen, interaccion.user.id)
        ajeno = obtener_vinculo(almacen, usuario.id)
        if propio is None or ajeno is None:
            await interaccion.response.send_message(
                i18n.texto(idioma, "stats.not_linked"), ephemeral=True
            )
            return
        await interaccion.response.defer(ephemeral=True)
        try:
            stats_a = await asyncio.to_thread(steam.obtener_estadisticas, propio)
            stats_b = await asyncio.to_thread(steam.obtener_estadisticas, ajeno)
            nombre_a = await asyncio.to_thread(steam.obtener_nombre, propio)
            nombre_b = await asyncio.to_thread(steam.obtener_nombre, ajeno)
        except steam.ErrorSteam as error:
            await interaccion.followup.send(_error_steam(idioma, error), ephemeral=True)
            return
        for nombre, stats in (
            (nombre_a or interaccion.user.display_name, stats_a),
            (nombre_b or usuario.display_name, stats_b),
        ):
            embed = discord.Embed.from_dict(
                tarjetas.tarjeta_estadisticas(nombre, stats, idioma)
            )
            await interaccion.followup.send(embed=embed, ephemeral=True)

    @arbol.command(name="meta", description=COMANDOS["meta"]["descripcion_es"])
    async def meta_cmd(interaccion: discord.Interaction) -> None:
        idioma = idioma_de(interaccion.guild_id)
        embed = discord.Embed.from_dict(tarjetas.tarjeta_meta(idioma))
        await interaccion.response.send_message(embed=embed)

    @arbol.command(
        name="configurar", description=COMANDOS["configurar"]["descripcion_es"]
    )
    @app_commands.default_permissions(administrator=True)
    async def configurar(
        interaccion: discord.Interaction,
        idioma: str,
        canal: discord.TextChannel,
        actualizaciones: bool | None = None,
        eventos: bool | None = None,
        codigos: bool | None = None,
        estadisticas: bool | None = None,
        rol: discord.Role | None = None,
    ) -> None:
        if idioma not in i18n.IDIOMAS:
            await interaccion.response.send_message(
                "Idioma no válido: usa es o en.", ephemeral=True
            )
            return
        config = almacen.obtener(interaccion.guild_id or 0)
        config.idioma = idioma
        config.canal_id = canal.id
        # Solo cambia las categorías que el administrador tocó; el resto
        # conserva su valor. El rol es opcional y nunca es @everyone.
        cambios = {
            "updates": actualizaciones,
            "events": eventos,
            "codes": codigos,
            "stats": estadisticas,
        }
        activas = set(config.categorias)
        for categoria, valor in cambios.items():
            if valor is True:
                activas.add(categoria)
            elif valor is False:
                activas.discard(categoria)
        config.categorias = tuple(c for c in CATEGORIAS if c in activas)
        if rol is not None:
            config.rol_id = rol.id
        almacen.guardar(config)
        categorias_txt = ", ".join(
            i18n.texto(idioma, f"category.{c}") for c in config.categorias
        ) or i18n.texto(idioma, "settings.no_categories")
        rol_txt = (
            f"<@&{config.rol_id}>"
            if config.rol_id
            else i18n.texto(idioma, "settings.none")
        )
        plantilla = i18n.texto(idioma, "settings.saved_detail")
        mensaje = plantilla.format(
            idioma=idioma,
            language=idioma,
            canal=canal.mention,
            channel=canal.mention,
            categorias=categorias_txt,
            categories=categorias_txt,
            rol=rol_txt,
            role=rol_txt,
        )
        await interaccion.response.send_message(mensaje, ephemeral=True)

    @cliente.event
    async def on_guild_remove(guild: discord.Guild) -> None:
        borrar_servidor(almacen, guild.id)

    async def _presentarse(guild: discord.Guild) -> None:
        # Presentación al entrar, como Athena: en el canal de sistema o
        # el primero donde pueda escribir. Bilingüe, español primero
        # porque es el idioma por defecto del servidor.
        mensaje = (
            "🌫️ **¡Hola! Soy Fogwatch DBD** 👋\n"
            "Aviso las novedades de **Dead by Daylight**: códigos, cambios del juego y eventos.\n\n"
            "**Comandos para cualquiera:**\n"
            "• `/codigos` — códigos disponibles\n"
            "• `/parche` — últimos cambios del juego\n"
            "• `/eventos` — eventos activos y próximos\n"
            "• `/datos` — tus datos de Steam\n"
            "• `/ayuda` — cómo usar el bot\n\n"
            "Si administras el servidor, toca **Configurar / Set up** y elige idioma y canal: llegan todos los avisos, sin elegir nada más.\n"
            "Mi página: https://soofiaa.github.io/fogwatch-dbd/\n\n"
            "**Hi! I am Fogwatch DBD** 👋\n"
            "I post **Dead by Daylight** news: codes, game changes and events.\n\n"
            "**Commands for everyone:**\n"
            "• `/codes` — available codes\n"
            "• `/patch` — latest game changes\n"
            "• `/events` — active and upcoming events\n"
            "• `/stats` — your Steam stats\n"
            "• `/help` — how to use the bot\n\n"
            "If you run this server, tap **Configurar / Set up** and pick a language and channel: all announcements arrive there.\n"
            "My page: https://soofiaa.github.io/fogwatch-dbd/"
        )
        try:
            canal = guild.system_channel
            if canal is None or not canal.permissions_for(guild.me).send_messages:
                canal = next(
                    (c for c in guild.text_channels
                     if c.permissions_for(guild.me).send_messages), None)
            if canal is not None:
                # Borrar bienvenidas anteriores propias en este canal:
                # primero la guardada por ID, luego búsqueda en historial.
                borradas = 0
                guardada = obtener_bienvenida(almacen, guild.id)
                if guardada and guardada[0] == canal.id:
                    try:
                        anterior = await canal.fetch_message(guardada[1])
                        await anterior.delete(); borradas += 1
                    except Exception:
                        pass
                try:
                    async for m in canal.history(limit=100):
                        if m.author.id != cliente.user.id:
                            continue
                        texto = m.content or ""
                        ids = [c.custom_id for fila in m.components for c in fila.children]
                        if ("Soy Fogwatch DBD" in texto or "I am Fogwatch DBD" in texto
                                or "fogwatch_configurar" in ids):
                            try:
                                await m.delete(); borradas += 1
                            except Exception:
                                pass
                except Exception as error:
                    print(f"Bienvenida {guild.name}: no pude revisar historial: {error}", flush=True)
                print(f"Bienvenida {guild.name}: anteriores borradas={borradas}", flush=True)
                enviada = await canal.send(mensaje, view=Bienvenida())
                guardar_bienvenida(almacen, guild.id, canal.id, enviada.id)
                registrar_aviso(almacen, guild.id, "bienvenida")
                print(f"Bienvenida {guild.name}: nueva enviada id={enviada.id}", flush=True)
        except Exception as error:
            print(f"No pude enviar la bienvenida: {error}", flush=True)

    @cliente.event
    async def on_guild_join(guild: discord.Guild) -> None:
        await _presentarse(guild)

    @cliente.event
    async def on_ready() -> None:
        # Latido y vigilancia primero: si la sincronización de comandos
        # se demora (límite de Discord), el bot igual se reporta sano.
        if not getattr(cliente, "_vigilancia_parches", False):
            cliente._vigilancia_parches = True
            asyncio.create_task(_vigilar_parches())
            asyncio.create_task(_latido())
        print(f"Fogwatch DBD conectado como {cliente.user}", flush=True)
        # Presentarse una sola vez también en los servidores donde ya
        # estaba antes de que existiera el mensaje de bienvenida.
        for guild in cliente.guilds:
            if not aviso_ya_enviado(almacen, guild.id, "bienvenida"):
                await _presentarse(guild)
        # Nombres/descripciones en inglés al sincronizar (COMANDOS).
        await arbol.set_translator(TraductorComandos())
        # Sincronización por servidor: los comandos aparecen al instante.
        # La sincronización global de Discord puede tardar hasta una hora.
        if os.environ.get("FOGWATCH_PUBLIC", "").strip() == "1":
            # Lanzamiento público: comandos globales para todos los
            # servidores. La propagación puede tardar hasta una hora.
            # Limpiar los comandos por servidor de la etapa de pruebas:
            # si quedan, cada comando aparece dos veces en ese servidor.
            try:
                for guild in cliente.guilds:
                    arbol.clear_commands(guild=guild)
                    await asyncio.wait_for(arbol.sync(guild=guild), timeout=30)
                await asyncio.wait_for(arbol.sync(), timeout=30)
                print("Comandos sincronizados (globales, sin duplicados)", flush=True)
            except Exception as error:
                print(f"Sincronización de comandos: {error}", flush=True)
        else:
            # Pruebas: sincronización por servidor, aparece al instante.
            for guild in cliente.guilds:
                arbol.copy_global_to(guild=guild)
                await arbol.sync(guild=guild)
            arbol.clear_commands(guild=None)
            await arbol.sync()


    async def _latido() -> None:
        """Healthcheck real: escribe «sigo vivo» solo si Discord responde.

        Docker revisa la antigüedad del archivo; si el bot se pega o se
        desconecta, el archivo envejece y Kuma marca caído aunque el
        contenedor siga corriendo.
        """
        ruta = os.environ.get("FOGWATCH_LATIDO", "/tmp/fogwatch-vivo")
        while True:
            try:
                if cliente.is_ready() and not cliente.is_closed():
                    with open(ruta, "w", encoding="utf-8") as archivo:
                        archivo.write("vivo")
            except Exception:
                pass
            await asyncio.sleep(30)

    async def _vigilar_parches() -> None:
        """Cada 30 min: parche nuevo o editado se anuncia una sola vez."""
        while True:
            try:
                por_idioma = {}
                for idioma in ("es", "en"):
                    lista = await _obtener_parches(idioma)
                    if lista:
                        por_idioma[idioma] = lista[0]
                if por_idioma:
                    actual = por_idioma.get("en") or next(iter(por_idioma.values()))
                    for guild in cliente.guilds:
                        config = almacen.obtener(guild.id)
                        if config.canal_id is None:
                            continue
                        parche_local = por_idioma.get(config.idioma, actual)
                        # Eventos: aviso propio si la categoría está activa
                        # y la de actualizaciones no (si ambas, van en la
                        # tarjeta del parche y no se duplican).
                        if "events" in config.categorias and "updates" not in config.categorias:
                            clave_ev = f"{parche_local.clave}:events:{config.idioma}"
                            canal_ev = cliente.get_channel(config.canal_id)
                            if canal_ev is not None and not aviso_ya_enviado(almacen, guild.id, clave_ev):
                                embed_ev = discord.Embed.from_dict(
                                    tarjetas.tarjeta_eventos(parche_local, config.idioma)
                                )
                                if embed_ev.description:
                                    contenido_ev = f"<@&{config.rol_id}>" if config.rol_id else None
                                    await canal_ev.send(content=contenido_ev, embed=embed_ev)
                                    registrar_aviso(almacen, guild.id, clave_ev)
                            continue
                        if "updates" not in config.categorias:
                            continue
                        clave_local = f"{parche_local.clave}:{config.idioma}"
                        if aviso_ya_enviado(almacen, guild.id, clave_local):
                            continue
                        canal = cliente.get_channel(config.canal_id)
                        if canal is None:
                            continue
                        embed = discord.Embed.from_dict(
                            tarjetas.tarjeta_parche(parche_local, config.idioma)
                        )
                        contenido = (
                            f"<@&{config.rol_id}>" if config.rol_id else None
                        )
                        await canal.send(content=contenido, embed=embed)
                        registrar_aviso(almacen, guild.id, clave_local)
                # Códigos oficiales nuevos desde el Bluesky de Behaviour.
                try:
                    await asyncio.to_thread(bluesky.detectar)
                except Exception as error:
                    print(f"Vigilancia Bluesky: {error}")
                # Códigos: anuncio de nuevos (individual) y aviso agrupado
                # «Códigos que vencen pronto» (vencen en 2 días o menos).
                activos = codigos.activos()
                grupo = codigos.por_vencer(activos)
                for guild in cliente.guilds:
                    config = almacen.obtener(guild.id)
                    if config.canal_id is None or "codes" not in config.categorias:
                        continue
                    canal = cliente.get_channel(config.canal_id)
                    if canal is None:
                        continue
                    contenido = f"<@&{config.rol_id}>" if config.rol_id else None
                    for c in activos:
                        if not c.anunciar:
                            continue
                        clave_local = f"{c.clave}:{config.idioma}"
                        if aviso_ya_enviado(almacen, guild.id, clave_local):
                            continue
                        embed = discord.Embed.from_dict(
                            tarjetas.tarjeta_codigo(c, config.idioma, "codes.new")
                        )
                        await canal.send(content=contenido, embed=embed)
                        registrar_aviso(almacen, guild.id, clave_local)
                    if grupo:
                        clave_grupo = codigos.clave_grupo(grupo, config.idioma)
                        if not aviso_ya_enviado(almacen, guild.id, clave_grupo):
                            await canal.send(
                                content=contenido,
                                view=vista_por_vencer(grupo, config.idioma),
                            )
                            registrar_aviso(almacen, guild.id, clave_grupo)
            except Exception as error:  # la vigilancia nunca tumba el bot
                print(f"Vigilancia de parches: {error}")
            await asyncio.sleep(30 * 60)

    return cliente


def main() -> None:
    token = token_desde_entorno()
    crear_bot().run(token)


if __name__ == "__main__":
    main()
