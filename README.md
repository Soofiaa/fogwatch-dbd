# Fogwatch DBD

Bot público de Discord para Dead by Daylight: actualizaciones, eventos,
códigos y estadísticas, con fuente visible y estado confirmado / reportado /
sin confirmar por dato. En español latinoamericano e inglés, según el
servidor.

**Bot de comunidad, no afiliado a Behaviour Interactive.**
*Community bot, not affiliated with Behaviour Interactive.*

## Estado

Fases 0 a 2 cerradas el 17-12-2026: base pública y bilingüe
(`/configurar`, `/probar`, `/ayuda`, `/fuentes`), parches y eventos desde las
notas oficiales de Behaviour en el idioma del servidor (`/actualizacion`,
`/parche`, `/eventos`) y códigos con fuente y estado por dato (`/codigos`,
`/codigo`). Estadísticas de jugador y del juego llegan en las Fases 3 y 4;
el lanzamiento público es la Fase 5.

## Correr en local

1. Crea la aplicación en el
   [Discord Developer Portal](https://discord.com/developers/applications),
   agrega un bot y copia su token. Permisos mínimos: ver canal, enviar
   mensajes, insertar enlaces y usar comandos de aplicación.
2. Crea un archivo `.env` local (nunca lo subas a git):

   ```text
   DISCORD_TOKEN=tu-token-aqui
   ```

3. Instala dependencias y corre:

   ```powershell
   pip install -r requirements.txt
   python -m fogwatch.bot
   ```

## Tests

```powershell
pip install pytest
python -m pytest -q
```

Los tests corren sin token y sin red.
