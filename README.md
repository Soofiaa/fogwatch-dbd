# Fogwatch DBD

![Fogwatch DBD](assets/avatar.svg)

Bot público de Discord para Dead by Daylight: actualizaciones, eventos,
códigos con foto y estadísticas, con fuente visible y estado confirmado /
reportado / sin confirmar por dato. En español latinoamericano e inglés,
según el servidor.

**La niebla avisa. Fogwatch confirma.**

**Bot de comunidad, no afiliado a Behaviour Interactive.**
*Community bot, not affiliated with Behaviour Interactive.*

- 🌐 Sitio y manual: https://soofiaa.github.io/fogwatch-dbd/
- ➕ Invitar a tu servidor: https://discord.com/oauth2/authorize?client_id=1583161611412185252
- 📖 Manual de uso: https://soofiaa.github.io/fogwatch-dbd/manual.html
- 🔒 Privacidad: https://soofiaa.github.io/fogwatch-dbd/privacy.html
- 📄 Términos: https://soofiaa.github.io/fogwatch-dbd/terms.html

La invitación es solo a servidor (no a usuario) y pide permisos mínimos:
ver canales, enviar mensajes, insertar enlaces y usar comandos de barra
diagonal. Sin `@everyone` por defecto y sin duplicados.

## Qué hace

- **Parches y eventos**: vigila cada 30 minutos las notas oficiales de
  Behaviour y anuncia parche nuevo o notas editadas una sola vez por
  servidor, en su idioma (español latinoamericano completo o inglés). Si un servidor activa solo la categoría de eventos, recibe la tarjeta de eventos como aviso propio.
- **Códigos con foto**: códigos activos con su imagen, separados en
  Puntos de Sangre y Recompensas, con vencimiento, fuente y estado por
  dato. Los códigos que Behaviour publica en su Bluesky oficial se
  detectan solos y se anuncian como confirmados; recordatorios 48 h y
  6 h antes del vencimiento.
- **Estadísticas de jugador**: desde la API oficial de Steam (perfil
  público), con vínculo por persona y comparación entre jugadores.
- **Meta del juego**: estadísticas oficiales de Behaviour separadas de
  las comunitarias, siempre con fuente, período y tamaño de muestra.
- **Límite de peticiones** anti-spam y caché, para que no se caiga.

## Comandos (13)

| Español | English | Qué hace |
|---|---|---|
| `/configurar` | `/settings` | Idioma, canal de avisos, categorías y rol opcional (administradores) |
| `/probar` | `/test` | Tarjeta de prueba en el canal configurado |
| `/ayuda` | `/help` | Qué hace Fogwatch y cómo partir |
| `/fuentes` | `/sources` | Origen de los datos y qué significa cada estado |
| `/actualizacion` | `/update` | Última actualización oficial |
| `/parche` | `/patch` | Notas de parche con detalle |
| `/eventos` | `/events` | Eventos y modificadores activos |
| `/codigos` | `/codes` | Códigos activos con foto, en un solo mensaje |
| `/codigo` | `/code` | Detalle de un código: recompensa, vencimiento, fuente |
| `/vincular` | `/link` | Vincula tu perfil de Steam |
| `/estadisticas` | `/statistics` | Tus estadísticas (o las de otra persona vinculada) |
| `/comparar` | `/compare` | Compara dos jugadores vinculados |
| `/meta` | `/meta` | Kill rates con fuente, período y muestra |

Los comandos de información aceptan la opción `visible`: sin tocarla la
respuesta es solo para ti; con `visible: verdadero` queda pública en el
canal. Discord muestra cada comando en el idioma de cada persona.

## Privacidad

Fogwatch no lee ni guarda mensajes. Guarda solo la configuración de cada
servidor, el vínculo de Steam de quien lo pide y el registro de avisos ya
enviados. **Al expulsar el bot de un servidor, los ajustes de ese servidor
se borran de inmediato.** Detalle en la
[política de privacidad](https://soofiaa.github.io/fogwatch-dbd/privacy.html).

## Correr en local

1. Crea la aplicación en el
   [Discord Developer Portal](https://discord.com/developers/applications),
   agrega un bot y copia su token. Permisos mínimos: ver canales, enviar
   mensajes, insertar enlaces y usar comandos de barra diagonal.
2. Crea un archivo `.env` local (nunca lo subas a git):

   ```text
   DISCORD_TOKEN=tu-token-aqui
   STEAM_API_KEY=tu-clave-de-steam-aqui
   ```

   La clave de Steam es gratuita en
   https://steamcommunity.com/dev/apikey y solo se necesita para las
   estadísticas de jugador.
3. Instala dependencias y corre:

   ```powershell
   pip install -r requirements.txt
   python -m fogwatch.bot
   ```

Con Docker: `docker compose up -d --build` (incluye healthcheck real:
el contenedor se marca unhealthy si el bot deja de responder a Discord).
Con `FOGWATCH_PUBLIC=1` los comandos se sincronizan globalmente; sin eso,
solo en los servidores donde está el bot (modo prueba).

## Tests

```powershell
pip install pytest
python -m pytest -q
```

Los tests corren sin token y sin red.

## Estado

Fases 0 a 4 cerradas y lanzamiento público hecho el 17-12-2026: bot
público, corriendo 24/7 con reinicio automático, monitor de salud y
sitio con manual en español e inglés.

## Licencia

MIT. Ver [LICENSE](LICENSE).
