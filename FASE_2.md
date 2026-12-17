# Fase 2 — Códigos (aprobada por Sofia el 17-12-2026)

## Objetivo

Anunciar códigos de Dead by Daylight con fuente y estado por dato, sin
presentar rumores como hechos.

## Fuente y límite honesto

No hay lista oficial única. NightLight (tracker comunitario) prohíbe en sus
términos la recolección automatizada de su sitio sin consentimiento escrito,
y su API pública no documenta un endpoint de códigos. Por eso Fogwatch NO
scrapea NightLight: los códigos viven en `data/codigos.json`, curados con
fuente y fecha de verificación por código, cruzando trackers y canales
oficiales. Cuando exista permiso/API o canal oficial automatizable, se
conecta sin cambiar las tarjetas.

## Alcance

1. Registro de códigos con estado por dato: código, recompensa y
   vencimiento (confirmado / reportado / sin confirmar / descartado).
2. Comandos `/codigos` (activos con vencimiento) y `/codigo` (detalle de
   uno, con cómo canjear).
3. Anuncio automático de códigos nuevos una sola vez por servidor,
   respetando categoría y rol opcional.
4. Recordatorios 48 h y 6 h antes del vencimiento, una vez cada uno.
5. Código vencido o falso: se marca descartado/vencido, no se borra.

## Criterio «listo»

Ningún código se anuncia sin fuente, la tarjeta muestra estado por dato y
vencimiento con origen, verificado en pantalla por Sofia.

## Cierre (17-12-2026)

Fase 2 aprobada y cerrada por Sofia tras prueba en pantalla («todo bien»).
Siguiente: Fase 3 (estadísticas de jugador, Steam primero), aprobación
separada. Requerirá una clave de API de Steam de Sofia en su .env.
