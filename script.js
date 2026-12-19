/* Fogwatch DBD — idioma ES/EN y comandos por grupo. Sin dependencias. */
(function () {
  var I = {
    es: {
      nav1: 'La promesa', nav2: 'Comandos', nav3: 'Manual', langLabel: 'Idioma', catLabel: 'Grupos de comandos', mockLabel: 'Ejemplo de dos avisos de Fogwatch en Discord',
      eyebrow: 'Bot de Discord para Dead by Daylight', h1a: 'La niebla avisa.', h1b: 'Fogwatch confirma.',
      sub: 'Códigos, parches, eventos y estadísticas de Dead by Daylight, siempre con fuente.',
      cta1: 'Invitar a Discord', cta2: 'Manual de uso', today: 'Hoy',
      e1title: 'Código SCOOBY', e1text: 'Dos amuletos · vence el 11 de enero', ok: 'Confirmado', e1foot: 'Fuente: Behaviour',
      e2title: 'Posible código nuevo', e2text: 'Aún no hay confirmación oficial.', unok: 'Sin confirmar', e2foot: 'Fuente: comunidad · pendiente de verificar',
      mockNote: 'Vista de ejemplo: el segundo aviso es ilustrativo.',
      promiseH: 'Ningún aviso sin fuente. Ningún rumor disfrazado de hecho.',
      p1t: 'Toda tarjeta lleva su fuente', p1d: 'Sabes de dónde viene cada dato antes de creerlo.',
      p2t: 'Lo no confirmado se dice', p2d: 'Si un dato no está confirmado, la tarjeta lo indica.',
      p3t: 'El meta explica su método', p3d: 'Las estadísticas indican fuente, período y muestra.',
      stepsH: 'Tres pasos y listo',
      s1t: 'Invita', s1d: 'Elige tu servidor y autoriza a Fogwatch.',
      s2t: 'Configura', s2d: 'Elige el canal de avisos, el idioma y las categorías.',
      s3t: 'Listo', s3d: 'Los avisos llegan solos, cada uno con su fuente.',
      cmdH: 'Comandos', cmdSub: '12 comandos, agrupados por lo que hacen.', cmdNote: 'Los comandos de información se ven en el canal; tus datos y configuración, solo tú. Los avisos automáticos llegan al canal elegido.',
      ctaH: 'Súmalo a tu servidor', legal: 'Bot de comunidad, no afiliado a Behaviour Interactive.', supTag: 'Opcional', supTitle: 'Apoya mi trabajo', supText: 'Si el bot te sirve, puedes apoyarme. No es necesario: usarlo y compartirlo ya ayuda.', supBtn: '♡ Donar por PayPal', supIg: 'Sígueme en Instagram @sofia.menzel.dev', privacy: 'Privacidad', terms: 'Términos',
      title: 'Fogwatch DBD — Bot de Discord para Dead by Daylight',
      desc: 'Códigos, parches, eventos y estadísticas de Dead by Daylight en tu Discord, siempre con fuente.',
      chips: ['ES / EN', 'Avisos con fuente', 'Códigos con foto'],
      cats: { cod: 'Códigos', ofi: 'Oficial', ply: 'Jugador', dat: 'Datos y confianza', srv: 'Servidor' },
      cmds: {
        cod: [['/codigos', 'Todos los códigos activos con sus fotos.'], ['/codigo', 'Un código puntual, con foto grande y estado de cada dato.']],
        ofi: [['/actualizacion', 'La última actualización oficial, en tu idioma.'], ['/parche', 'Notas de parche con detalle: balance, correcciones y problemas conocidos.'], ['/eventos', 'Eventos activos y próximos.']],
        ply: [['/vincular', 'Vincula tu perfil de Steam.'], ['/datos', 'Tus datos de Steam.'], ['/comparar', 'Compara tus datos con otra persona vinculada.']],
        dat: [['/meta', 'Estadísticas del juego con fuente, período y muestra.'], ['/fuentes', 'De dónde salen los datos y qué significa confirmado.']],
        srv: [['/configurar', 'Idioma, canal y categorías de aviso del servidor.'], ['/ayuda', 'Qué hace Fogwatch y cómo partir.']]
      }
    },
    en: {
      nav1: 'The promise', nav2: 'Commands', nav3: 'Manual', langLabel: 'Language', catLabel: 'Command groups', mockLabel: 'Example of two Fogwatch alerts in Discord',
      eyebrow: 'Discord bot for Dead by Daylight', h1a: 'The fog warns.', h1b: 'Fogwatch confirms.',
      sub: 'Codes, patches, events and stats for Dead by Daylight, always with a source.',
      cta1: 'Add to Discord', cta2: 'User manual', today: 'Today',
      e1title: 'SCOOBY code', e1text: 'Two charms · expires January 11', ok: 'Confirmed', e1foot: 'Source: Behaviour',
      e2title: 'Possible new code', e2text: 'No official confirmation yet.', unok: 'Unconfirmed', e2foot: 'Source: community · pending verification',
      mockNote: 'Example view: the second alert is illustrative.',
      promiseH: 'No alert without a source. No rumor dressed up as fact.',
      p1t: 'Every card shows its source', p1d: 'You know where each detail comes from before you trust it.',
      p2t: 'Unconfirmed is labeled', p2d: "If a detail isn't confirmed, the card says so.",
      p3t: 'The meta explains its method', p3d: 'Stats list their source, period and sample.',
      stepsH: 'Three steps and done',
      s1t: 'Invite', s1d: 'Pick your server and authorize Fogwatch.',
      s2t: 'Set up', s2d: 'Choose the alerts channel, language and categories.',
      s3t: 'Done', s3d: 'Alerts arrive on their own, each with its source.',
      cmdH: 'Commands', cmdSub: '12 commands, grouped by what they do.', cmdNote: 'Information commands show in the channel; your data and settings are only for you. Automatic announcements arrive in the chosen channel.',
      ctaH: 'Add it to your server', legal: 'Community bot, not affiliated with Behaviour Interactive.', supTag: 'Optional', supTitle: 'Support my work', supText: 'If the bot helps you, you can support me. No need to: using it and sharing it already helps.', supBtn: '♡ Donate via PayPal', supIg: 'Follow me on Instagram @sofia.menzel.dev', privacy: 'Privacy', terms: 'Terms',
      title: 'Fogwatch DBD — Discord bot for Dead by Daylight',
      desc: 'Codes, patches, events and stats for Dead by Daylight in your Discord, always with a source.',
      chips: ['ES / EN', 'Alerts with sources', 'Codes with photos'],
      cats: { cod: 'Codes', ofi: 'Official', ply: 'Player', dat: 'Data and trust', srv: 'Server' },
      cmds: {
        cod: [['/codes', 'All active codes with their photos.'], ['/code', 'A single code, with a large photo and the status of each detail.']],
        ofi: [['/update', 'The latest official update, in your language.'], ['/patch', 'Detailed patch notes: balance, fixes and known issues.'], ['/events', 'Active and upcoming events.']],
        ply: [['/link', 'Link your Steam profile.'], ['/stats', 'Your Steam stats.'], ['/compare', 'Compare your stats with another linked person.']],
        dat: [['/meta', 'Game stats with source, period and sample.'], ['/sources', 'Where the data comes from and what confirmed means.']],
        srv: [['/settings', 'Language, channel and alert categories for the server.'], ['/help', 'What Fogwatch does and how to get started.']]
      }
    }
  };

  var state = { lang: 'es', cat: 'cod' };
  try { var saved = localStorage.getItem('fogwatch-lang'); if (saved === 'es' || saved === 'en') state.lang = saved; } catch (e) {}

  var $ = function (s) { return document.querySelector(s); };
  var all = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

  function render() {
    var t = I[state.lang];
    document.documentElement.lang = state.lang;
    document.title = t.title;
    var md = $('meta[name=description]'); if (md) md.setAttribute('content', t.desc);
    all('[data-t]').forEach(function (n) { n.textContent = t[n.getAttribute('data-t')]; });
    all('[data-a]').forEach(function (n) { n.setAttribute('aria-label', t[n.getAttribute('data-a')]); });
    all('[data-lang]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-lang') === state.lang)); });

    var chips = $('#chips'); chips.textContent = '';
    t.chips.forEach(function (c) { chips.appendChild(el('span', null, c)); });

    var cats = $('#cats'); cats.textContent = '';
    Object.keys(t.cats).forEach(function (id) {
      var b = el('button', null, t.cats[id] + ' · ' + t.cmds[id].length);
      b.type = 'button';
      b.setAttribute('aria-pressed', String(id === state.cat));
      b.addEventListener('click', function () { state.cat = id; render(); });
      cats.appendChild(b);
    });

    var list = $('#cmds'); list.textContent = '';
    t.cmds[state.cat].forEach(function (c) {
      var card = el('div', 'card cmd');
      card.appendChild(el('code', null, c[0]));
      card.appendChild(el('span', null, c[1]));
      list.appendChild(card);
    });
  }

  all('[data-lang]').forEach(function (b) {
    b.addEventListener('click', function () {
      state.lang = b.getAttribute('data-lang');
      try { localStorage.setItem('fogwatch-lang', state.lang); } catch (e) {}
      render();
    });
  });
  render();
})();
