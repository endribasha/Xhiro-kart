/* =====================================================================
   XHIRO KART · Modalità TV: i telefoni fanno da joystick (fino a 4).
   Lo stesso file fa da TV e da controller: con ?pad=CODICE diventa il joystick.
   Connessione: PeerJS (servizio gratuito per il primo contatto, poi i comandi
   viaggiano diretti dal telefono alla TV con WebRTC).
   ===================================================================== */
(function () {
  var QS = new URLSearchParams(location.search);
  var PAD_CODE = (QS.get('pad') || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 4);
  var PREFIX = 'xhirokart-tv-';
  var COLORS = ['#e41e20', '#3fa7ff', '#ffc93c', '#5dd39e'];
  var CNAMES = ['Rosso', 'Blu', 'Giallo', 'Verde'];
  var LETTERS = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
  var PH = QS.get('peerhost'); // solo per prove con un server PeerJS proprio: ?peerhost=host:porta
  var peerOpts = function () { var o = { debug: 0 }; if (PH) { var a = PH.split(':'); o.host = a[0]; o.port = +(a[1] || 9000); o.path = '/'; o.secure = location.protocol === 'https:' && a[0] !== 'localhost'; } return o; };
  var css = function (t) { var s = document.createElement('style'); s.textContent = t; document.head.appendChild(s); };
  var el = function (tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  if (PAD_CODE) { window.__XKPAD = true; document.addEventListener('DOMContentLoaded', function () { startPad(PAD_CODE); }); if (document.readyState !== 'loading') setTimeout(function () { startPad(PAD_CODE); }, 0); return; }

  /* ================================ TV ================================ */
  var core = null, peer = null, code = '', status = '', lobbyEl = null, hudEl = null;
  var pads = [null, null, null, null];          // posti 0..3
  var byClient = {};                             // id telefono -> posto
  var mp = { active: false, cityIdx: 0, humans: [], race: null, ctrls: [], finishedSet: new Set(), lastSt: 0, mapCv: null, portraits: [] };

  css([
    '#mpLobby.xon,#mpLobby.xon *{pointer-events:auto!important}',
    '#mpLobby{position:fixed;inset:0;z-index:60;display:none;background:radial-gradient(120% 90% at 30% 20%,#2a3f7a,#141833 70%);color:#fff;font-family:Fredoka,system-ui,sans-serif;padding:3.5vh 4vw;box-sizing:border-box}',
    '#mpLobby.xon{display:grid;grid-template-columns:minmax(0,38%) 1fr;gap:3vw;align-items:center}',
    '#mpLobby h1{font:400 clamp(28px,5vw,64px)/1 "Luckiest Guy",Fredoka,sans-serif;margin:0 0 1vh;color:#ffc93c;text-shadow:0 4px 0 #8a2a1a}',
    '#mpLobby .qrbox{background:#fff;border-radius:22px;padding:2.2vh;box-shadow:0 10px 0 rgba(0,0,0,.25);text-align:center;color:#1a1a1a}',
    '#mpLobby .qrbox svg{width:100%;height:auto;display:block}',
    '#mpLobby .code{font:400 clamp(30px,5vw,60px)/1 "Luckiest Guy",Fredoka;letter-spacing:.18em;margin-top:1.2vh;color:#e41e20}',
    '#mpLobby .url{font:600 clamp(11px,1.2vw,15px) Fredoka;opacity:.65;word-break:break-all;margin-top:.6vh}',
    '#mpLobby .how{font:600 clamp(14px,1.6vw,22px)/1.35 Fredoka;margin:1.5vh 0;opacity:.92}',
    '#mpLobby .slots{display:grid;grid-template-columns:1fr 1fr;gap:1.6vh 1.4vw}',
    '#mpLobby .slot{background:rgba(255,255,255,.08);border-radius:18px;padding:1.4vh 1.2vw;display:flex;gap:1vw;align-items:center;min-height:11vh;border:3px solid transparent}',
    '#mpLobby .slot.xon{background:rgba(255,255,255,.16)}',
    '#mpLobby .slot img{width:9vh;height:9vh;border-radius:14px;background:#ffffff22;object-fit:cover}',
    '#mpLobby .slot .ph{width:9vh;height:9vh;border-radius:14px;background:#ffffff14;display:grid;place-items:center;font-size:4vh;opacity:.5}',
    '#mpLobby .slot b{display:block;font:700 clamp(15px,1.8vw,24px) Fredoka}',
    '#mpLobby .slot small{display:block;font:600 clamp(12px,1.3vw,17px) Fredoka;opacity:.8}',
    '#mpLobby .mrow{display:flex;gap:1vw;align-items:center;margin-top:2vh;flex-wrap:wrap}',
    '#mpLobby .mcity{font:700 clamp(16px,2vw,26px) Fredoka;background:rgba(0,0,0,.25);border-radius:999px;padding:1vh 1.6vw}',
    '#mpLobby button{font:700 clamp(15px,1.7vw,22px) Fredoka;border:0;border-radius:999px;padding:1.3vh 2vw;cursor:pointer;background:#ffffff22;color:#fff}',
    '#mpLobby button.go{background:#ffc93c;color:#2a1f3d;box-shadow:0 5px 0 #b7794a}',
    '#mpLobby button:disabled{opacity:.4;cursor:default}',
    '#mpLobby button:focus-visible{outline:3px solid #fff;outline-offset:3px}',
    '#mpLobby .st{font:600 clamp(12px,1.3vw,16px) Fredoka;opacity:.75;margin-top:1.4vh}',
    'body.mp-split #pos,body.mp-split #lap,body.mp-split #time,body.mp-split #best,body.mp-split #map,body.mp-split #wrong,body.mp-split #speedfx{display:none!important}',
    'body.mp-split #ui .pad, body.mp-split #ui .touch{display:none!important}',
    '#mpHud{position:fixed;inset:0;pointer-events:none;z-index:5;display:none;font-family:Fredoka,sans-serif}',
    'body.mp-split #mpHud{display:block}',
    '#mpHud .v{position:absolute;box-sizing:border-box;border:3px solid rgba(0,0,0,.55)}',
    '#mpHud .mtag{position:absolute;left:10px;top:8px;display:flex;align-items:center;gap:8px;color:#fff;text-shadow:0 2px 0 #0008}',
    '#mpHud .mrk{font:400 clamp(26px,4.2vh,54px)/1 "Luckiest Guy",Fredoka;-webkit-text-stroke:2px #1a1a1a}',
    '#mpHud .nm{font:700 clamp(12px,1.9vh,20px)/1.15 Fredoka}',
    '#mpHud .nm small{display:block;font-weight:600;opacity:.85}',
    '#mpHud .it{position:absolute;right:10px;top:8px;background:#000a;color:#fff;border-radius:12px;padding:4px 10px;font:700 clamp(11px,1.7vh,18px) Fredoka}',
    '#mpHud .fin{position:absolute;inset:0;display:none;place-items:center;font:400 clamp(30px,7vh,80px) "Luckiest Guy";color:#ffc93c;-webkit-text-stroke:2px #1a1a1a;text-shadow:0 4px 0 #0007}',
    '#mpHud .mapq{position:absolute;background:#141833;display:flex;gap:2%;padding:2%;box-sizing:border-box;color:#fff}',
    '#mpHud .mapq canvas{height:100%;aspect-ratio:1}',
    '#mpHud .mapq ol{margin:0;padding-left:1.4em;font:700 clamp(11px,1.9vh,20px)/1.45 Fredoka;flex:1;overflow:hidden}',
    '#mpTvBtn{margin-top:10px}'
  ].join('\n'));

  function newCode() { var c = ''; for (var i = 0; i < 4; i++) c += LETTERS[Math.floor(Math.random() * LETTERS.length)]; return c; }
  function padURL() { // il telefono apre una pagina leggera (pad/), non tutto il gioco da 20 MB
    var q = '?pad=' + code + (PH ? '&peerhost=' + encodeURIComponent(PH) : '');
    if (/^https?:$/.test(location.protocol) && !/claude|anthropic/.test(location.hostname) && !QS.has('samepage')) return new URL('pad/' + q, location.href).href;
    return location.origin + location.pathname + q;
  }
  function captain() { for (var i = 0; i < 4; i++) if (pads[i] && pads[i].on) return i; return -1; }
  function send(slot, msg) { var p = pads[slot]; if (p && p.on && p.conn && p.conn.open) try { p.conn.send(msg); } catch (e) { } }
  function cities() { return core.ZM.map(function (c) { return { id: c.id, name: c.name }; }); }
  function chars() {
    var taken = {}; pads.forEach(function (p, i) { if (p && p.ch != null) taken[p.ch] = i; });
    return core.ZB.map(function (c, i) { return { n: c.name, l: !!c.locked, t: taken[i] != null ? taken[i] : -1, c: c.col && c.col[0] }; });
  }
  function lobbyState() {
    return { t: 'lobby', cap: captain(), city: mp.cityIdx, cities: cities(), chars: chars(),
      players: pads.map(function (p, i) { return p ? { slot: i, on: p.on, ch: p.ch } : null; }) };
  }
  function broadcast(msgFn) { for (var i = 0; i < 4; i++) if (pads[i] && pads[i].on) send(i, msgFn(i)); }
  function pushLobby() { var st = lobbyState(); broadcast(function (i) { return Object.assign({ me: i, color: COLORS[i] }, st); }); renderLobby(); }

  function makePortraits() { // ritratti piccoli da mandare ai telefoni
    if (mp.portraits.length) return Promise.resolve(mp.portraits);
    var src = core.portraits || [];
    return Promise.all(core.ZB.map(function (c, i) {
      return new Promise(function (res) {
        if (!src[i]) return res('');
        var im = new Image(); im.onload = function () {
          try { var cv = document.createElement('canvas'); cv.width = cv.height = 96; cv.getContext('2d').drawImage(im, 0, 0, 96, 96); res(cv.toDataURL('image/webp', 0.75)); } catch (e) { res(''); }
        }; im.onerror = function () { res(''); }; im.src = src[i];
      });
    })).then(function (a) { mp.portraits = a; return a; });
  }

  function openPeer() {
    if (peer && !peer.destroyed) return;
    if (!window.Peer) { setStatus('Connessione non disponibile in questo browser.'); return; }
    code = code || newCode(); setStatus('Collegamento al servizio…');
    peer = new window.Peer(PREFIX + code, peerOpts());
    peer.on('open', function () { setStatus('Pronto: inquadra il QR con il telefono'); renderLobby(true); });
    peer.on('error', function (e) {
      if (e && e.type === 'unavailable-id') { try { peer.destroy(); } catch (x) { } peer = null; code = newCode(); openPeer(); return; }
      if (e && (e.type === 'network' || e.type === 'server-error' || e.type === 'socket-error')) setStatus('Servizio di connessione non raggiungibile. Controlla internet e riprova.');
    });
    peer.on('disconnected', function () { try { peer.reconnect(); } catch (x) { } });
    peer.on('connection', onConn);
  }

  function onConn(conn) {
    conn.on('data', function (m) {
      if (!m || typeof m !== 'object') return;
      var slot = conn.__slot;
      if (m.t === 'hi') {
        var s = byClient[m.id];
        if (s == null || (pads[s] && pads[s].on && pads[s].conn !== conn)) { s = -1; for (var i = 0; i < 4; i++) if (!pads[i]) { s = i; break; } }
        if (s < 0) { try { conn.send({ t: 'full' }); } catch (e) { } return; }
        byClient[m.id] = s; conn.__slot = s;
        var old = pads[s];
        pads[s] = { conn: conn, on: true, id: m.id, ch: old ? old.ch : null, s: 0, b: false, h: false, ic: old ? old.ic : 0, uc: old ? old.uc : 0, hopE: false, itemE: false, supE: false };
        if (old && old.ic != null && m.ic != null) { pads[s].ic = m.ic; pads[s].uc = m.uc; }
        makePortraits().then(function (pp) { send(s, { t: 'pics', p: pp }); });
        pushLobby();
        if (mp.race && core.Z !== 'title') send(s, { t: 'race' });
        return;
      }
      if (slot == null || !pads[slot]) return;
      var p = pads[slot];
      if (m.t === 'i') {
        p.t = performance.now(); p.s = Math.max(-1, Math.min(1, +m.s || 0)); p.b = !!m.b;
        if (m.h && !p.h) p.hopE = true; p.h = !!m.h;
        if (m.ic > p.ic) p.itemE = true; p.ic = m.ic | 0;
        if (m.uc > p.uc) p.supE = true; p.uc = m.uc | 0;
      } else if (m.t === 'pick') {
        var ch = m.ch | 0, c = core.ZB[ch];
        if (!c || c.locked) return;
        for (var j = 0; j < 4; j++) if (j !== slot && pads[j] && pads[j].ch === ch) return;
        p.ch = ch; pushLobby();
      } else if (m.t === 'city' && slot === captain()) {
        mp.cityIdx = ((m.i | 0) % core.ZM.length + core.ZM.length) % core.ZM.length; pushLobby();
      } else if (m.t === 'start' && slot === captain()) { startRace();
      } else if (m.t === 'again' && slot === captain()) { startRace();
      } else if (m.t === 'lobby' && slot === captain()) { backToLobby(); }
    });
    conn.on('close', function () { var s = conn.__slot; if (s != null && pads[s] && pads[s].conn === conn) { pads[s].on = false; pushLobby(); } });
    conn.on('error', function () { });
  }

  function setStatus(t) { status = t; var e = lobbyEl && lobbyEl.querySelector('.st'); if (e) e.textContent = t; }

  function buildLobby() {
    lobbyEl = el('div', '', ''); lobbyEl.id = 'mpLobby'; lobbyEl.setAttribute('role', 'dialog'); lobbyEl.setAttribute('aria-label', 'Gioca in TV');
    lobbyEl.innerHTML = '<div><div class="qrbox"><div class="qr"></div><div class="code"></div><div class="url"></div></div></div>' +
      '<div><h1>Gioca in TV</h1><div class="how">1. Inquadra il QR con il telefono (o apri l\'indirizzo e scrivi il codice).<br>2. Scegli il pilota sul telefono.<br>3. Il primo giocatore sceglie la pista e preme VIA.</div>' +
      '<div class="slots"></div><div class="mrow"><button class="cprev" aria-label="Pista precedente">◀</button><span class="mcity"></span><button class="cnext" aria-label="Pista successiva">▶</button>' +
      '<button class="go">Via!</button><button class="exit">Gioca da solo</button></div><div class="st"></div></div>';
    document.body.appendChild(lobbyEl);
    lobbyEl.querySelector('.cprev').onclick = function () { mp.cityIdx = (mp.cityIdx + core.ZM.length - 1) % core.ZM.length; pushLobby(); };
    lobbyEl.querySelector('.cnext').onclick = function () { mp.cityIdx = (mp.cityIdx + 1) % core.ZM.length; pushLobby(); };
    lobbyEl.querySelector('.go').onclick = startRace;
    lobbyEl.querySelector('.exit').onclick = closeLobby;
    addEventListener('keydown', function (e) {
      if (!lobbyEl.classList.contains('xon')) return;
      if (e.code === 'ArrowLeft') lobbyEl.querySelector('.cprev').click();
      else if (e.code === 'ArrowRight') lobbyEl.querySelector('.cnext').click();
      else if (e.code === 'Enter') { e.preventDefault(); startRace(); }
      else if (e.code === 'Escape' || e.code === 'Backspace') closeLobby();
      e.stopPropagation();
    }, true);
  }

  function renderLobby(qrToo) {
    if (!lobbyEl) return;
    if (qrToo || !lobbyEl.querySelector('.qr svg')) {
      try { var q = window.qrcode(0, 'M'); q.addData(padURL()); q.make(); lobbyEl.querySelector('.qr').innerHTML = q.createSvgTag({ cellSize: 6, margin: 2, scalable: true }); } catch (e) { }
      lobbyEl.querySelector('.code').textContent = code; lobbyEl.querySelector('.url').textContent = padURL();
    }
    var cap = captain(), html = '';
    for (var i = 0; i < 4; i++) {
      var p = pads[i], c = p && p.ch != null ? core.ZB[p.ch] : null;
      html += '<div class="slot' + (p && p.on ? ' xon' : '') + '" style="border-color:' + (p && p.on ? COLORS[i] : 'transparent') + '">' +
        (c && core.portraits[p.ch] ? '<img alt="" src="' + core.portraits[p.ch] + '">' : '<div class="ph">' + (p ? '🎮' : '📱') + '</div>') +
        '<div><b style="color:' + COLORS[i] + '">Giocatore ' + (i + 1) + (i === cap ? ' · capo' : '') + '</b><small>' +
        (!p ? 'Libero: inquadra il QR' : !p.on ? 'Disconnesso: riapri il QR per rientrare' : c ? esc(c.name) : 'Sceglie il pilota…') + '</small></div></div>';
    }
    lobbyEl.querySelector('.slots').innerHTML = html;
    lobbyEl.querySelector('.mcity').textContent = core.ZM[mp.cityIdx].name;
    lobbyEl.querySelector('.go').disabled = !canStart();
  }
  function connected() { var a = []; for (var i = 0; i < 4; i++) if (pads[i] && pads[i].on) a.push(i); return a; }
  function canStart() { var c = connected(); return c.length > 0 && c.every(function (i) { return pads[i].ch != null; }); }

  function openLobby() {
    if (!core) return;
    if (!lobbyEl) buildLobby();
    mp.active = true; mp.race = null; clearSplit();
    var cur = core.city && core.ZM.findIndex(function (c) { return c.id === core.city.id; }); if (cur >= 0) mp.cityIdx = cur;
    lobbyEl.classList.add('xon'); window.__xkPause = true; openPeer(); renderLobby(true); pushLobby();
    setTimeout(function () { var g = lobbyEl.querySelector('.go'); g && g.focus(); }, 50);
  }
  function closeLobby() { window.__xkPause = false; lobbyEl && lobbyEl.classList.remove('xon'); mp.active = false; mp.race = null; clearSplit(); }

  function startRace() {
    if (!canStart()) return;
    var slots = connected(), roster = slots.map(function (i) { return pads[i].ch; });
    var pool = core.ZB.map(function (c, i) { return i; }).filter(function (i) { return roster.indexOf(i) < 0 && !core.ZB[i].locked; });
    for (var k = pool.length - 1; k > 0; k--) { var r = Math.floor(Math.random() * (k + 1)), t = pool[k]; pool[k] = pool[r]; pool[r] = t; }
    while (roster.length < 8 && pool.length) roster.push(pool.shift());
    mp.race = { slots: slots, roster: roster, humans: slots.length };
    mp.finishedSet = new Set();
    lobbyEl && lobbyEl.classList.remove('xon'); window.__xkPause = false;
    broadcast(function () { return { t: 'race' }; });
    core.start('gara', roster[0], core.diff || 'normale', core.ZM[mp.cityIdx].id);
  }
  function backToLobby() { mp.race = null; clearSplit(); try { core.menu(); } catch (e) { } openLobby(); }

  /* ---------- riquadri ---------- */
  function layout(n) {
    if (n === 2) return [[0, 0.5, 1, 0.5], [0, 0, 1, 0.5]];
    if (n === 3) return [[0, 0.5, 0.5, 0.5], [0.5, 0.5, 0.5, 0.5], [0, 0, 0.5, 0.5]];
    return [[0, 0.5, 0.5, 0.5], [0.5, 0.5, 0.5, 0.5], [0, 0, 0.5, 0.5], [0.5, 0, 0.5, 0.5]];
  }
  function setupSplit(H) {
    var n = H.players.length; if (n < 2) { clearSplit(); return; }
    var L = layout(n), A = core.A, W = innerWidth, Hh = innerHeight;
    while (mp.ctrls.length < n - 1) { var cam = A.cam.clone(); mp.ctrls.push({ cam: cam, c: core.W3(cam, null) }); }
    window.__xkViews = [];
    for (var k = 0; k < n; k++) {
      var v = L[k], cam2 = k === 0 ? A.cam : mp.ctrls[k - 1].cam, ctl = k === 0 ? core.D : mp.ctrls[k - 1].c;
      ctl.setFov((v[2] * W) / (v[3] * Hh));
      if (k > 0) { ctl.setTrack(core.C); ctl.mode = 'chase'; ctl.snapBehind(H.players[k]); }
      window.__xkViews.push({ cam: cam2, x: v[0], y: v[1], w: v[2], h: v[3] });
    }
    document.body.classList.add('mp-split');
    A.R.shadowMap.enabled = false; A.R.setPixelRatio(Math.min(devicePixelRatio || 1, n > 2 ? 1 : 1.25));
    buildHud(n, L);
  }
  function clearSplit() {
    if (!window.__xkViews) return;
    window.__xkViews = null; document.body.classList.remove('mp-split');
    try { core.A.applyQuality(); core.D.setFov(innerWidth / innerHeight); } catch (e) { }
  }
  function buildHud(n, L) {
    if (!hudEl) { hudEl = el('div'); hudEl.id = 'mpHud'; document.body.appendChild(hudEl); }
    var h = '';
    for (var k = 0; k < n; k++) {
      var v = L[k], slot = mp.race.slots[k];
      h += '<div class="v" style="left:' + v[0] * 100 + '%;top:' + (1 - v[1] - v[3]) * 100 + '%;width:' + v[2] * 100 + '%;height:' + v[3] * 100 + '%;border-color:' + COLORS[slot] + '">' +
        '<div class="mtag"><span class="mrk" style="color:' + COLORS[slot] + '"></span><span class="nm"></span></div><div class="it"></div><div class="fin"></div></div>';
    }
    if (n === 3) h += '<div class="mapq" style="left:50%;top:50%;width:50%;height:50%"><canvas width="300" height="300" aria-label="Mappa della pista"></canvas><ol></ol></div>';
    hudEl.innerHTML = h; mp.mapCv = hudEl.querySelector('canvas');
  }
  function drawHud(H) {
    if (!hudEl || !mp.race) return;
    var vs = hudEl.querySelectorAll('.v'), laps = core.hg.laps;
    H.players.forEach(function (p, k) {
      var v = vs[k]; if (!v) return;
      v.querySelector('.mrk').textContent = p.rank + '°';
      v.querySelector('.nm').innerHTML = esc(p.def.name) + '<small>GIRO ' + Math.min(laps, Math.max(1, p.lap)) + '/' + laps + ' · byrek ' + Math.min(10, p.byrek || 0) + '/10</small>';
      var it = p.item && core.items[p.item] ? core.items[p.item].name + (p.itemN > 1 ? ' ×' + p.itemN : '') : '';
      var ie = v.querySelector('.it'); ie.textContent = it; ie.style.display = it ? '' : 'none';
      var f = v.querySelector('.fin'); f.style.display = p.finished ? 'grid' : 'none'; if (p.finished) f.textContent = p.rank + '° ARRIVATO';
    });
    if (mp.mapCv) {
      var T = core.C, g = mp.mapCv.getContext('2d'), x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
      for (var i = 0; i < T.N; i += 4) { x0 = Math.min(x0, T.PX[i]); x1 = Math.max(x1, T.PX[i]); z0 = Math.min(z0, T.PZ[i]); z1 = Math.max(z1, T.PZ[i]); }
      var sc = 260 / Math.max(x1 - x0, z1 - z0), ox = 150 - (x0 + x1) / 2 * sc, oz = 150 - (z0 + z1) / 2 * sc;
      g.clearRect(0, 0, 300, 300); g.lineWidth = 14; g.strokeStyle = '#ffffff30'; g.lineJoin = 'round'; g.beginPath();
      for (i = 0; i <= T.N; i += 3) { var q = i % T.N; i ? g.lineTo(ox + T.PX[q] * sc, oz + T.PZ[q] * sc) : g.moveTo(ox + T.PX[q] * sc, oz + T.PZ[q] * sc); }
      g.closePath(); g.stroke();
      H.karts.forEach(function (kk) { var hi = H.players.indexOf(kk); g.fillStyle = hi >= 0 ? COLORS[mp.race.slots[hi]] : '#ffffffaa'; g.beginPath(); g.arc(ox + kk.pos.x * sc, oz + kk.pos.z * sc, hi >= 0 ? 9 : 5, 0, 7); g.fill(); if (hi >= 0) { g.lineWidth = 2; g.strokeStyle = '#1a1a1a'; g.stroke(); } });
      hudEl.querySelector('.mapq ol').innerHTML = H.byRank.map(function (kk) { var hi = H.players.indexOf(kk); return '<li style="color:' + (hi >= 0 ? COLORS[mp.race.slots[hi]] : '#fffc') + '">' + esc(kk.def.name) + '</li>'; }).join('');
    }
  }

  /* ---------- ganci chiamati dal gioco ---------- */
  window.__mp = {
    ready: function (c) {
      core = c;
      var bTT = document.getElementById('bTT');
      if (bTT && !document.getElementById('mpTvBtn')) {
        var b = el('button', bTT.className, '📺 Gioca in TV'); b.id = 'mpTvBtn'; b.type = 'button';
        b.onclick = function () { openLobby(); };
        bTT.parentNode.insertBefore(b, bTT.nextSibling);
      }
      if (QS.has('tv')) setTimeout(openLobby, 400);
      if (QS.get('mptest')) setTimeout(function () { // prova senza rete: N telefoni finti
        var n = Math.max(1, Math.min(4, +QS.get('mptest'))); if (!lobbyEl) buildLobby(); mp.active = true;
        for (var i = 0; i < n; i++) pads[i] = { conn: null, on: true, id: 'f' + i, ch: [0, 4, 5, 13][i] === 0 ? 2 : [2, 4, 5, 13][i], s: 0, b: false, h: false, ic: 0, uc: 0 };
        mp.cityIdx = Math.max(0, core.ZM.findIndex(function (c) { return c.id === (QS.get('city') || 'berat'); }));
        startRace();
      }, 500);
    },
    opts: function () { return mp.active && mp.race ? { roster: mp.race.roster.slice(), humans: mp.race.humans, slots: [4, 5, 6, 7, 0, 1, 2, 3] } : null; },
    split: function () { return !!(mp.active && mp.race && mp.race.humans > 1); },
    onStart: function (H) { if (mp.active && mp.race) { mp.finishedSet = new Set(); setupSplit(H); } else clearSplit(); },
    onTrack: function (T) { mp.ctrls.forEach(function (o) { o.c.setTrack(T); }); },
    inputs: function (H, first) {
      if (!mp.active || !mp.race || !H.players) return;
      H.players.forEach(function (kart, k) {
        var p = pads[mp.race.slots[k]], live = p && p.on;
        if (kart.finished) return;
        kart.isPlayer = !!live;           // telefono staccato: guida l'IA finché non rientra
        if (!live) return;
        var I = kart.input, stale = p.t && performance.now() - p.t > 1200; I.steer = stale ? 0 : p.s; I.brake = !stale && p.b; I.hop = !stale && p.h;
        if (first) { I.hopP = p.hopE; I.item = p.itemE; I.sup = p.supE; p.hopE = p.itemE = p.supE = false; } else { I.hopP = I.item = I.sup = false; }
      });
    },
    cams: function (dt, alpha, Z) {
      if (!mp.active || !mp.race) return;
      var H = core.H; if (!H || !H.players) return;
      if (Z === 'title') { clearSplit(); return; }
      if (window.__xkViews) {
        H.players.forEach(function (kart, k) { if (k === 0) return; var o = mp.ctrls[k - 1]; if (!o) return; if (Z === 'race' || Z === 'finish' || Z === 'intro') o.c.mode = 'chase'; o.c.update(dt, kart, alpha); });
      }
      var now = performance.now();
      if (now - mp.lastSt > 250) {
        mp.lastSt = now; drawHud(H);
        H.players.forEach(function (kart, k) {
          send(mp.race.slots[k], { t: 'st', r: kart.rank, n: H.karts.length, l: Math.max(1, Math.min(core.hg.laps, kart.lap)), L: core.hg.laps, it: kart.item && core.items[kart.item] ? core.items[kart.item].name : '', itn: kart.itemN || 0, by: kart.byrek || 0, fin: !!kart.finished, ph: Z, nm: kart.def.name });
        });
        if (Z === 'results' && !mp.race.told) { mp.race.told = true; broadcast(function () { return { t: 'res' }; }); }
      }
    },
    onEvent: function (type, a, b) {
      if (!mp.active || !mp.race || !core.H || !core.H.players) return;
      var k = core.H.players.indexOf(a); if (k < 0) return;
      var slot = mp.race.slots[k];
      if (type === 'k:hit') send(slot, { t: 'bz', ms: [60, 40, 120] });
      else if (type === 'k:wall' && b > 8) send(slot, { t: 'bz', ms: [30] });
      else if (type === 'gotItem') send(slot, { t: 'bz', ms: [15] });
    },
    finished: function (kart) {
      var H = core.H; if (H.players.indexOf(kart) >= 0) mp.finishedSet.add(kart);
      return H.players.every(function (p) { return p.finished; });
    },
    lobby: openLobby
  };

  /* ============================ TELEFONO ============================ */
  function startPad(code) {
    if (startPad.done) return; startPad.done = true;
    var ld = document.getElementById('loading'); if (ld) ld.style.display = 'none';
    ['c', 'vig', 'ui', 'rotate'].forEach(function (id) { var e = document.getElementById(id); if (e) e.style.display = 'none'; });
    css([
      'html,body{background:#141833;overscroll-behavior:none}',
      '#pad,#pad *{pointer-events:auto!important}',
      '#pad{position:fixed;inset:0;z-index:100;color:#fff;font-family:Fredoka,system-ui,sans-serif;user-select:none;-webkit-user-select:none;touch-action:none;display:flex;flex-direction:column}',
      '#pad .mbar{display:flex;align-items:center;gap:10px;padding:max(8px,env(safe-area-inset-top)) 14px 8px;background:#0006}',
      '#pad .dot{width:18px;height:18px;border-radius:50%;flex:none;box-shadow:0 0 0 3px #0005}',
      '#pad .ttl{font:700 17px Fredoka;flex:1}',
      '#pad .scr{flex:1;overflow:auto;padding:12px 14px;display:none;touch-action:pan-y}',
      '#pad .scr.xon{display:block}',
      '#pad h2{font:400 26px "Luckiest Guy",Fredoka;color:#ffc93c;margin:6px 0 10px}',
      '#pad .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:10px}',
      '#pad .ch{background:#ffffff14;border:3px solid transparent;border-radius:14px;padding:6px;text-align:center;font:700 13px/1.15 Fredoka;color:#fff}',
      '#pad .ch img{width:100%;aspect-ratio:1;border-radius:10px;background:#ffffff18;display:block;margin-bottom:4px;object-fit:cover}',
      '#pad .ch.mme{border-color:var(--me)}',
      '#pad .ch:disabled{opacity:.35}',
      '#pad .big{font:700 22px Fredoka;border:0;border-radius:999px;padding:14px 26px;background:#ffc93c;color:#2a1f3d;box-shadow:0 5px 0 #b7794a;margin:6px 6px 6px 0}',
      '#pad .sec{background:#ffffff22;color:#fff;box-shadow:none}',
      '#pad select{font:700 18px Fredoka;padding:10px;border-radius:12px;max-width:100%}',
      '#pad .msg{font:600 18px/1.4 Fredoka;opacity:.9;margin:10px 0}',
      '#pad .ctl{flex:1;display:none;position:relative}',
      '#pad .ctl.xon{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:10px max(10px,env(safe-area-inset-right)) max(10px,env(safe-area-inset-bottom)) max(10px,env(safe-area-inset-left))}',
      '#pad .lft{display:grid;grid-template-columns:1fr 1fr;gap:10px}',
      '#pad .rgt{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr 1fr;gap:10px}',
      '#pad .k{border:0;border-radius:22px;background:#ffffff1c;color:#fff;font:700 clamp(16px,4.5vmin,30px) Fredoka;display:grid;place-items:center;box-shadow:inset 0 -6px 0 #0004}',
      '#pad .k.dn{background:var(--me);color:#1a1a1a;transform:translateY(2px)}',
      '#pad .k.hop{grid-row:span 3;font-size:clamp(20px,6vmin,40px)}',
      '#pad .tilt{grid-column:span 2;display:none;place-items:center;border-radius:22px;background:#ffffff10;position:relative;overflow:hidden}',
      '#pad.tiltmode .tilt{display:grid}#pad.tiltmode .lft .k{display:none}',
      '#pad .tilt i{position:absolute;top:10%;bottom:10%;width:14px;border-radius:7px;background:var(--me);left:50%}',
      '#pad .tilt span{font:700 16px Fredoka;opacity:.8;position:absolute;bottom:8px}',
      '#pad .minfo{font:700 15px Fredoka;opacity:.95}',
      '#pad .rot{position:fixed;inset:0;background:#141833;display:none;place-items:center;text-align:center;font:700 20px Fredoka;padding:30px;z-index:3}',
      '@media (orientation:portrait){#pad.racing .rot{display:grid}}'
    ].join('\n'));
    var root = el('div'); root.id = 'pad'; document.body.appendChild(root);
    root.innerHTML = '<div class="mbar"><span class="dot"></span><span class="ttl">Xhiro Kart · joystick</span><span class="minfo"></span><button class="big sec mode" style="padding:6px 12px;font-size:14px;margin:0">Tasti</button></div>' +
      '<div class="scr conn xon"><h2>Collegamento…</h2><div class="msg">Codice TV: <b>' + code + '</b></div><button class="big retry" style="display:none">Riprova</button></div>' +
      '<div class="scr lobby"><h2>Scegli il pilota</h2><div class="cap"></div><div class="grid"></div></div>' +
      '<div class="scr mres"><h2>Arrivo!</h2><div class="msg rmsg"></div><div class="rbtn"></div></div>' +
      '<div class="ctl"><div class="lft"><button class="k l" aria-label="Sinistra">◀</button><button class="k r" aria-label="Destra">▶</button><div class="tilt"><i></i><span>Inclina il telefono come un volante · <u class="ctr">centra</u></span></div></div>' +
      '<div class="rgt"><button class="k hop">SALTA</button><button class="k item">OGGETTO</button><button class="k msup">SUPER</button><button class="k brk">FRENO</button></div></div>' +
      '<div class="rot">Gira il telefono in orizzontale per guidare</div>';
    var $ = function (s) { return root.querySelector(s); };
    var id = null; try { id = localStorage.getItem('xkpad-id'); if (!id) { id = Math.random().toString(36).slice(2, 10); localStorage.setItem('xkpad-id', id); } } catch (e) { id = Math.random().toString(36).slice(2, 10); }
    var conn = null, pk = null, me = -1, color = '#fff', pics = [], lobby = null, st = {}, tilt = false, zero = null, tiltV = 0;
    var S = { s: 0, b: false, h: false, ic: 0, uc: 0 }, keys = { l: false, r: false, b: false }, lastSent = '', lastT = 0;
    function show(name) { root.querySelectorAll('.scr').forEach(function (e) { e.classList.toggle('xon', e.classList.contains(name)); }); $('.ctl').classList.toggle('xon', name === 'ctl'); root.classList.toggle('racing', name === 'ctl'); }
    function connect() {
      $('.conn h2').textContent = 'Collegamento…'; $('.retry').style.display = 'none';
      if (!window.Peer) { $('.conn h2').textContent = 'Browser non compatibile'; return; }
      try { if (pk) pk.destroy(); } catch (e) { }
      clearTimeout(connect.tm); connect.tm = setTimeout(function () { if (!lobby) lost('La TV non risponde. Controlla che sulla TV si veda il QR con il codice ' + code + ' e riprova.'); }, 15000);
      pk = new window.Peer(peerOpts());
      pk.on('open', function () {
        conn = pk.connect(PREFIX + code, { reliable: true });
        conn.on('open', function () { conn.send({ t: 'hi', id: id, ic: S.ic, uc: S.uc }); });
        conn.on('data', onMsg);
        conn.on('close', function () { lost('La TV si è scollegata'); });
      });
      pk.on('error', function (e) { lost(e && e.type === 'peer-unavailable' ? 'TV non trovata: controlla il codice sulla TV' : 'Connessione non riuscita'); });
    }
    function lost(t) { clearTimeout(connect.tm); show('conn'); $('.conn h2').textContent = t; $('.retry').style.display = ''; }
    $('.retry').onclick = connect;
    function onMsg(m) {
      if (!m || typeof m !== 'object') return;
      if (m.t === 'full') { lost('La TV ha già 4 giocatori'); return; }
      if (m.t === 'pics') { pics = m.p || []; if (lobby) drawLobby(); return; }
      if (m.t === 'lobby') { lobby = m; me = m.me; color = m.color; root.style.setProperty('--me', color); $('.dot').style.background = color; $('.ttl').textContent = 'Giocatore ' + (me + 1) + (m.cap === me ? ' · capo' : ''); drawLobby(); if (!$('.ctl').classList.contains('xon') || st.ph === 'title') show('lobby'); return; }
      if (m.t === 'race') { show('ctl'); wake(); return; }
      if (m.t === 'res') { show('mres'); drawRes(); return; }
      if (m.t === 'st') { st = m; $('.minfo').textContent = (m.ph === 'race' || m.ph === 'finish' || m.ph === 'intro') ? m.r + '°/' + m.n + ' · giro ' + m.l + '/' + m.L + (m.it ? ' · ' + m.it + (m.itn > 1 ? ' ×' + m.itn : '') : '') : ''; $('.msup').textContent = m.by >= 10 ? 'SUPER!' : 'SUPER ' + Math.min(10, m.by) + '/10'; $('.item').textContent = m.it ? m.it.toUpperCase() : 'OGGETTO'; return; }
      if (m.t === 'bz') { try { navigator.vibrate && navigator.vibrate(m.ms); } catch (e) { } }
    }
    function drawLobby() {
      var L = lobby, mine = L.players[me] && L.players[me].ch, cap = L.cap === me, h = '';
      L.chars.forEach(function (c, i) {
        var takenOther = c.t >= 0 && c.t !== me;
        h += '<button class="ch' + (i === mine ? ' mme' : '') + '" data-i="' + i + '"' + (c.l || takenOther ? ' disabled' : '') + '>' + (pics[i] ? '<img alt="" src="' + pics[i] + '">' : '<img alt="">') + esc(c.n) + (c.l ? '<br>🔒' : takenOther ? '<br>G' + (c.t + 1) : '') + '</button>';
      });
      $('.lobby .grid').innerHTML = h;
      root.querySelectorAll('.lobby .ch').forEach(function (b) { b.onclick = function () { conn && conn.send({ t: 'pick', ch: +b.dataset.i }); }; });
      var cp = $('.lobby .cap');
      if (cap) {
        var all = L.players.filter(function (p) { return p && p.on; }), ok = all.every(function (p) { return p.ch != null; });
        cp.innerHTML = '<div class="msg">Sei il capo: scegli la pista e parti quando tutti hanno il pilota.</div><select class="csel" aria-label="Pista">' + L.cities.map(function (c, i) { return '<option value="' + i + '"' + (i === L.city ? ' selected' : '') + '>' + esc(c.name) + '</option>'; }).join('') + '</select> <button class="big go"' + (ok ? '' : ' disabled') + '>VIA!</button>';
        cp.querySelector('.csel').onchange = function (e) { conn.send({ t: 'city', i: +e.target.value }); };
        cp.querySelector('.go').onclick = function () { goFull(); conn.send({ t: 'start' }); };
      } else cp.innerHTML = '<div class="msg">Pista: <b>' + esc(L.cities[L.city].name) + '</b> · parte il Giocatore ' + (L.cap + 1) + '</div>';
    }
    function drawRes() {
      $('.rmsg').textContent = st.r ? 'Sei arrivato ' + st.r + '° su ' + st.n + '.' : '';
      $('.rbtn').innerHTML = lobby && lobby.cap === me ? '<button class="big again">Rivincita</button><button class="big sec lob">Cambia pista o piloti</button>' : '<div class="msg">Aspetta il Giocatore ' + ((lobby ? lobby.cap : 0) + 1) + ': sceglie se rifare la gara.</div>';
      var a = $('.again'), b = $('.lob'); if (a) a.onclick = function () { conn.send({ t: 'again' }); }; if (b) b.onclick = function () { conn.send({ t: 'lobby' }); };
    }
    function goFull() { try { var d = document.documentElement; d.requestFullscreen && d.requestFullscreen().then(function () { try { screen.orientation.lock('landscape').catch(function () { }); } catch (e) { } }).catch(function () { }); } catch (e) { } }
    var wl = null; function wake() { try { if (navigator.wakeLock && !wl) navigator.wakeLock.request('screen').then(function (w) { wl = w; w.addEventListener('release', function () { wl = null; }); }).catch(function () { }); } catch (e) { } }
    document.addEventListener('visibilitychange', function () { if (!document.hidden && $('.ctl').classList.contains('xon')) wake(); });
    // tasti: pressione tenuta con il dito, anche scivolando da un tasto all'altro
    var held = {};
    function hold(name, on) {
      var b = $('.' + name); if (!b) return; b.classList.toggle('dn', on);
      if (name === 'l') keys.l = on; else if (name === 'r') keys.r = on; else if (name === 'hop') S.h = on; else if (name === 'brk') keys.b = on;
      else if (on && name === 'item') S.ic++; else if (on && name === 'msup') S.uc++;
      if (on) { try { navigator.vibrate && navigator.vibrate(8); } catch (e) { } }
      tick(true);
    }
    function which(x, y) { var e = document.elementFromPoint(x, y); while (e && e !== root) { if (e.classList && e.classList.contains('k')) { var n = ['l', 'r', 'hop', 'item', 'msup', 'brk'].filter(function (c) { return e.classList.contains(c); })[0]; return n; } e = e.parentNode; } return null; }
    function onTouch(ev) {
      if (!$('.ctl').classList.contains('xon')) return;
      ev.preventDefault(); var now = {};
      for (var i = 0; i < ev.touches.length; i++) { var n = which(ev.touches[i].clientX, ev.touches[i].clientY); if (n) now[n] = true; }
      ['l', 'r', 'hop', 'item', 'msup', 'brk'].forEach(function (n) { if (!!now[n] !== !!held[n]) hold(n, !!now[n]); }); held = now;
    }
    ['touchstart', 'touchmove', 'touchend', 'touchcancel'].forEach(function (t) { $('.ctl').addEventListener(t, onTouch, { passive: false }); });
    // mouse (prove da PC)
    $('.ctl').addEventListener('mousedown', function (e) { var n = which(e.clientX, e.clientY); if (n) { held[n] = true; hold(n, true); } });
    addEventListener('blur', function () { Object.keys(held).forEach(function (n) { if (held[n]) hold(n, false); }); held = {}; });
    addEventListener('mouseup', function () { Object.keys(held).forEach(function (n) { if (held[n]) hold(n, false); }); held = {}; });
    // inclinazione
    function onTilt(e) {
      var ang = (screen.orientation && screen.orientation.angle) || window.orientation || 0, b = e.beta || 0, g = e.gamma || 0;
      var v = ang === 90 ? b : (ang === -90 || ang === 270) ? -b : g;
      if (zero === null) zero = v;
      tiltV = Math.max(-1, Math.min(1, (v - zero) / 24)); if (Math.abs(tiltV) < 0.06) tiltV = 0;
      $('.tilt i').style.transform = 'translateX(' + (tiltV * 40) + 'vw) translateX(-50%)';
      if (tilt) tick();
    }
    $('.ctr').onclick = function () { zero = null; };
    $('.mode').onclick = function () {
      var go = function () { tilt = !tilt; root.classList.toggle('tiltmode', tilt); $('.mode').textContent = tilt ? 'Inclina' : 'Tasti'; zero = null; };
      if (!tilt && window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission === 'function') DeviceOrientationEvent.requestPermission().then(function (r) { if (r === 'granted') go(); }).catch(function () { });
      else go();
    };
    addEventListener('deviceorientation', onTilt);
    function tick(force) {
      S.s = tilt ? tiltV : (keys.l ? -1 : 0) + (keys.r ? 1 : 0);
      S.b = !!keys.b;
      var msg = { t: 'i', s: +S.s.toFixed(2), b: S.b, h: S.h, ic: S.ic, uc: S.uc }, k = JSON.stringify(msg), now = performance.now();
      if (conn && conn.open && (force || k !== lastSent || now - lastT > 200)) { try { conn.send(msg); lastSent = k; lastT = now; } catch (e) { } }
    }
    setInterval(tick, 33);
    root.addEventListener('click', function () { goFull(); }, { once: true });
    connect();
  }
})();
