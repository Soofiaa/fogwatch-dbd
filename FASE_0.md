# Fase 0 — Base pública y bilingüe (aprobada por Sofia el 17-12-2026)

## Objetivo

Que Fogwatch nazca público y bilingüe de verdad: cualquier servidor puede
configurarlo en su idioma y recibir una tarjeta de prueba correcta. Sin esta
base, todo lo demás habría que rehacerlo.

## Alcance exacto

1. **Esqueleto del bot** en Python + discord.py, arranque local con token desde
   `.env` (`.env.example` sin valores reales). Si falta el token, error claro
   en consola, sin traceback críptico.
2. **Configuración por servidor** en SQLite:
   - idioma (`es` / `en`),
   - canal de avisos,
   - categorías activas (actualizaciones, eventos, códigos, estadísticas),
   - rol opcional a mencionar (nunca `@everyone` por defecto).
   Migraciones simples con tabla de versión de esquema.
3. **Comandos slash bilingües** (nombre y descripción localizados ES/EN):
   - `/configurar` — `/settings`: solo administradores; cambia idioma, canal,
     categorías y rol; responde en el idioma elegido.
   - `/probar` — `/test`: envía la tarjeta de prueba al canal configurado (o
     avisa con claridad si aún no hay canal).
   - `/ayuda` — `/help`: qué hace Fogwatch, comandos y nota de no afiliación.
   - `/fuentes` — `/sources`: de dónde saldrán los datos y qué significa
     confirmado / reportado / sin confirmar / descartado.
4. **Sistema de idiomas:** `es.json` y `en.json` con las mismas claves; test que
   falla si falta una traducción. Español latinoamericano, sin mezclar inglés.
5. **Glosario es-LatAm** (`glosario.json`): EN → nombre latino verificado, con
   campo de fuente. Semilla inicial solo con términos verificados:
   Dead Hard → Fajador; Endurance → Resistencia; The Terrifier → El Terrifier;
   Bag of Toys → Bolsa de juguetes. Deadliness, Flail y Duct Tape quedan con
   estado «traducción pendiente». Búsqueda acepta ambos idiomas.
6. **Modelo de fuentes y avisos** (solo modelo y tests, sin publicar nada):
   - fuente: nombre, tipo (oficial / comunidad verificada), URL;
   - dato con estado por campo: confirmado / reportado / sin confirmar /
     descartado;
   - clave de deduplicación para no anunciar dos veces lo mismo.
7. **Tarjeta de prueba** (embed): título, estado en texto, fuente al pie con
   quién publicó y hace cuánto, fecha con zona horaria. En español completa o
   en inglés completa, según el servidor.
8. **README** con: qué es, nota de no afiliación, cómo crear la app en el
   Discord Developer Portal, permisos mínimos del bot, cómo correr en local y
   cómo correr los tests.

## Fuera de alcance (no hacer)

- Notas de parche, códigos, eventos reales, estadísticas (Fases 1–4).
- Scraping o llamadas a NightLight, Steam o redes sociales.
- Repo remoto, despliegue, servidor Debian, directorios de bots.
- Builds aleatorias y enciclopedia de perks.
- Overlay de OBS (idea separada y estacionada).

## Criterio «listo»

- `pytest` pasa completo sin token ni red, con la salida cruda en el reporte.
- Un servidor nuevo se configura solo con `/configurar` y recibe su tarjeta de
  prueba en su idioma con `/probar` (prueba en vivo de Sofia con su token).
- Cambiar el idioma cambia la tarjeta completa, sin restos del otro idioma.
- Ningún secreto en el código; `.env` ignorado por git.
- `RESULTADO_FASE0.md` con archivos creados, comandos corridos, salida de
  tests y pendientes honestos.

## Entrega

Sin commit ni remoto salvo que Sofia lo pida. Dejar el trabajo en la carpeta
para revisión de Lu con evidencia.

## Cierre (17-12-2026)

Fase 0 aprobada y cerrada por Sofia tras prueba en pantalla en su servidor:
avatar del gancho subido, /ayuda y /fuentes con textos de identidad,
/configurar con categorías y rol opcional y resumen, /probar con tarjeta
«Fogwatch está vigilando». Siguiente: Fase 1 (actualizaciones y eventos),
que requiere aprobación separada.
