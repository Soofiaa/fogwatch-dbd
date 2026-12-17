# Fase 1 — Actualizaciones y eventos (aprobada por Sofia el 17-12-2026)

## Objetivo

Que Fogwatch anuncie parches reales de Behaviour una sola vez, bien resumidos
en español latinoamericano e inglés, con fuente y fecha de actualización.

## Alcance

1. Lectura de notas oficiales desde la API pública del soporte de Behaviour
   (sección de notas de parche), sin scraping frágil de HTML de página.
2. Tarjeta detallada de parche: balance con antes → después, eventos,
   correcciones agrupadas con conteo por categoría, problemas conocidos
   siempre visibles, plataformas y fecha de actualización de las notas.
3. Comandos `/actualizacion`, `/parche` y `/eventos` (EN: `/update`,
   `/patch`, `/events`).
4. Revisión periódica: parche nuevo o notas editadas se anuncian una sola
   vez por servidor, respetando categorías activas y rol opcional.
   Sin duplicados: registro de avisos enviados por servidor y versión.
5. Resumen declarado como resumen de Fogwatch, no texto oficial. Fuente
   oficial enlazada siempre.

## Criterio «listo»

Un parche real se anuncia una sola vez, bien resumido en ambos idiomas,
con fuente y fecha de actualización, verificado en pantalla por Sofia.

## Fuera de alcance

Códigos (Fase 2), estadísticas (Fases 3 y 4), repo remoto, despliegue,
servidor y lanzamiento público.

## Cierre (17-12-2026)

Fase 1 aprobada y cerrada por Sofia tras prueba en pantalla: /eventos y
tarjeta de parche 10.3.2 en español completo desde las notas oficiales de
Behaviour en español (no traducción propia), anuncio automático una sola
vez por servidor e idioma. Glosario verificado ampliado: Letalidad, Mayal,
Cinta Adhesiva, Frío en los Huesos, Mezcla de Caos. Siguiente: Fase 2
(códigos), que requiere aprobación separada.
