# Fase 3 — Estadísticas de jugador (aprobada por Sofia el 17-12-2026)

## Objetivo

Que una persona vincule su Steam y vea sus números de Dead by Daylight
correctos, o un error que entiende.

## Fuente y límite honesto

API oficial de Steam (`ISteamUserStats/GetUserStatsForGame`, appid 381210)
con clave gratuita de Sofia en su `.env` (`STEAM_API_KEY`, nunca en el chat
ni en el código). Solo funciona con perfil y detalles de juego públicos.
Otras plataformas (PlayStation, Xbox, Epic, Switch) no tienen datos
automáticos equivalentes: no se promete paridad falsa.

## Alcance

1. `/vincular` con SteamID64, URL de perfil o nombre personalizado.
2. `/estadisticas` propias o de otra persona vinculada.
3. `/comparar` con otra persona vinculada.
4. Errores claros: sin vincular, perfil privado, sin clave configurada.

## Criterio «listo»

Sofia vincula su Steam, ve sus números reales en español y aprueba en
pantalla.

## Cierre (17-12-2026)

Sofia vinculó su Steam y vio sus estadísticas reales en pantalla
(1.463 escapes, 171.714.145 Puntos de Sangre históricos). Ajuste pedido y
hecho: el título muestra el nombre visible de Steam, no el de Discord.
Bug corregido en el camino: guardar_vinculo usaba _conexion en vez de _db.
Siguiente: Fase 4 (meta), aprobación separada.
