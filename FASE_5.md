# Fase 5 — Lanzamiento público (preparación aprobada por Sofia el 17-12-2026)

Preparar no es lanzar. Cada paso con consecuencias necesita aprobación
explícita de Sofia por separado.

## Preparado por Lu

- `Dockerfile` + `docker-compose.yml`: contenedor con reinicio automático,
  base SQLite en volumen `./datos`, secretos solo desde `.env` del servidor.
- Interruptor `FOGWATCH_PUBLIC=1`: sincronización global de comandos.
  Sin él, el bot sigue en modo prueba (sincronización por servidor).
- `LISTADO.md`: textos de directorio en español e inglés, con nota de no
  afiliación a Behaviour Interactive.

## Pasos del lanzamiento (cada uno con aprobación de Sofia)

1. Repo en GitHub (¿público o privado?) y primer push.
2. Despliegue en el servidor Debian: clonar, `.env` con token y clave de
   Steam creados por Sofia en el servidor, `docker compose up -d`, verificar
   en vivo que conecta y anuncia sin duplicar. Apagar la copia del PC para
   que no haya dos instancias.
3. Developer Portal: activar **Public Bot** y enlace de instalación.
4. Directorios (top.gg y similares) con los textos de `LISTADO.md`.
5. Soporte básico: servidor o canal de soporte y qué hacer si un dato
   resulta falso (marcar descartado, no borrar el aviso).

## Criterio «listo»

Alguien que no conoce a Sofia lo instala, lo configura en su idioma y
entiende qué hace sin preguntarle.
