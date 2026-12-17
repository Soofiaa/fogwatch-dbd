# Fogwatch DBD — reglas del proyecto

Bot público de Discord para Dead by Daylight, en español latinoamericano e inglés.
Nombre visible: **Fogwatch DBD**. Nombre corto: **Fogwatch**.
Bot de comunidad, **no afiliado a Behaviour Interactive**. Esa nota va en el perfil,
en `/ayuda` / `/help` y en el README, en ambos idiomas.

## Reparto de trabajo

- Lu construye el bot y muestra el progreso por hitos (decisión de Sofia, 2026-12-17).
- Sofia aprueba cada fase y prueba en pantalla. Ninguna fase se cierra solo con el
  reporte de Lu.

## Reglas que no se negocian

1. **Solo la fase aprobada.** Fases 0–4 cerradas con aprobación de Sofia el
   17-12-2026 (base bilingüe, parches/eventos, códigos, estadísticas de
   jugador, meta). Fase 5: preparación aprobada el 17-12-2026; cada paso
   del lanzamiento (repo, despliegue, bot público, directorios) necesita
   aprobación explícita por separado.
2. **Sin repo remoto, sin despliegue, sin servidor** hasta que Sofia lo apruebe
   por separado. Trabajo local.
3. **Ningún secreto en el código ni en git.** El token de Discord vive solo en
   `.env` local, ignorado por git. Nunca imprimirlo en logs ni reportes.
4. **Tarjeta completa en el idioma del servidor.** Español = español
   latinoamericano completo (título, botones, fechas, explicación y nombres del
   juego), sin inglés entre paréntesis. Inglés solo para servidores en inglés.
5. **Nombres del juego en español:** solo el nombre latinoamericano real del
   juego (Fajador, Resistencia, El Terrifier, Bolsa de juguetes). Nunca
   traducción literal ni español de España. Si un nombre no tiene versión latina
   verificada, se marca «traducción pendiente»; no se inventa.
6. **Fuente siempre visible** y estado confirmado / reportado / sin confirmar /
   descartado **por dato**, en texto y no solo en color.
7. **Sin `@everyone` por defecto** y sin avisos duplicados.
8. **Evidencia real:** cada cierre de fase trae comandos ejecutados, salida
   cruda de tests y lista de archivos. Nada se declara «verificado» sin haberlo
   corrido.

## Stack de la Fase 0

- Python 3.12+ con `discord.py` (comandos slash con localización ES/EN).
- SQLite local (stdlib `sqlite3`) para configuración por servidor.
- Textos en archivos de idioma `es.json` / `en.json` con paridad obligatoria.
- Tests con `pytest`, sin necesitar token ni conexión a Discord.

## Identidad del sitio (2026-12-17, pedido de Sofia)
- El sitio de Fogwatch DBD tiene identidad propia en TODAS sus páginas (portada, manual, privacidad, términos): horror editorial negro/rojo/serif (variante C).
- Athena conserva su identidad neón estadio. No copiar el diseño de un bot al otro; estructura similar sí, identidad visual no.
