/* =====================================================================
   XHIRO KART · Modalità TV: i telefoni fanno da joystick (fino a 4).
   Lo stesso file fa da TV e da joystick: con ?pad=CODICE, o nella pagina pad/ (l'app "Xhiro Pad" da installare
   sul telefono), diventa il joystick.
   Collegamento: PeerJS solo per il primo contatto, poi WebRTC diretto dal telefono alla TV, con due canali:
   - quello "affidabile" di PeerJS per i menu (pilota, pista, via), lo stato della gara e le vibrazioni;
   - uno "veloce" negoziato a parte sulla stessa connessione (non ordinato, senza ritrasmissioni) per la guida:
     10 byte con un numero di sequenza, 60 volte al secondo e subito a ogni tocco. Un pacchetto perso non ferma
     quelli dopo (sul canale affidabile un pacchetto perso li bloccava tutti fino alla ritrasmissione: comandi a scatti),
     e il flusso costante tiene sveglia la Wi-Fi del telefono (in risparmio energetico aggiunge 100–300 ms).
   Ping ogni mezzo secondo: il ritardo si vede sul telefono e sulla TV; senza risposta per 3,5 s il telefono si
   ricollega da solo, e torna nello stesso posto. La TV tiene lo stesso codice (salvato), così l'app la ritrova.
   ===================================================================== */
(function () {
  var QS = new URLSearchParams(location.search);
  var PAD_CODE = (QS.get('pad') || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 4);
  var PAD_PAGE = !!window.__XKPADPAGE;          // pagina pad/ (app del telefono): joystick anche senza codice
  var PREFIX = 'xhirokart-tv-';
  var PROTO = 2;                                 // 2: canale veloce, contatore dei salti, ping
  var FAST_ID = 50;                              // id del canale veloce (negoziato: uguale sui due lati)
  var COLORS = ['#e41e20', '#3fa7ff', '#ffc93c', '#5dd39e'];
  var LETTERS = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
  var PH = QS.get('peerhost'); // solo per prove con un server PeerJS proprio: ?peerhost=host:porta
  // STUN di Google e Cloudflare per trovare la strada tra le reti; TURN di PeerJS se proprio non c'è (rete del telefono, Wi-Fi ospiti)
  var ICE = [{ urls: 'stun:stun.l.google.com:19302' }, { urls: 'stun:stun.cloudflare.com:3478' },
    { urls: ['turn:eu-0.turn.peerjs.com:3478', 'turn:us-0.turn.peerjs.com:3478'], username: 'peerjs', credential: 'peerjsp' }];
  var peerOpts = function () { var o = { debug: 0, config: { iceServers: ICE } }; if (PH) { var a = PH.split(':'); o.host = a[0]; o.port = +(a[1] || 9000); o.path = '/'; o.secure = location.protocol === 'https:' && a[0] !== 'localhost'; } return o; };
  var css = function (t) { var s = document.createElement('style'); s.textContent = t; document.head.appendChild(s); };
  var el = function (tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var now = function () { return performance.now(); };
  var validCode = function (c) { return typeof c === 'string' && c.length === 4 && c.split('').every(function (x) { return LETTERS.indexOf(x) >= 0; }); };
  function fastChannel(conn, onData) { // canale veloce sulla stessa connessione WebRTC di PeerJS
    try {
      var pc = conn.peerConnection; if (!pc || !pc.createDataChannel) return null;
      var ch = pc.createDataChannel('xk-fast', { negotiated: true, id: FAST_ID, ordered: false, maxRetransmits: 0 });
      ch.binaryType = 'arraybuffer';
      ch.onmessage = function (e) { if (e.data instanceof ArrayBuffer) onData(new Uint8Array(e.data)); };
      return ch;
    } catch (e) { return null; }
  }
  var fastOpen = function (ch) { return !!ch && ch.readyState === 'open'; };
  var netClass = function (ms) { return ms < 45 ? 'ok' : ms < 110 ? 'mid' : 'bad'; };

  if (PAD_CODE || PAD_PAGE) { window.__XKPAD = true; var go0 = function () { startPad(PAD_CODE); }; if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go0); else setTimeout(go0, 0); return; }

  /* ================================ TV ================================ */
  var core = null, peer = null, code = '', status = '', lobbyEl = null, hudEl = null, netEl = null;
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
    '#mpLobby .qwait{width:min(34vh,30vw);aspect-ratio:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2vh;font:700 2.6vh Fredoka,sans-serif;color:#1a1a1a99}',
    '#mpLobby .qwait i{width:6vh;height:6vh;border-radius:50%;border:.8vh solid #1a1a1a22;border-top-color:#ffc93c;animation:xkspin .8s linear infinite}@keyframes xkspin{to{transform:rotate(360deg)}}',
    '#mpLobby .code{font:400 clamp(30px,5vw,60px)/1 "Luckiest Guy",Fredoka;letter-spacing:.18em;margin-top:1.2vh;color:#e41e20}',
    '#mpLobby .url{font:600 clamp(11px,1.2vw,15px) Fredoka;opacity:.65;word-break:break-all;margin-top:.6vh}',
    '#mpLobby .how{font:600 clamp(14px,1.6vw,22px)/1.35 Fredoka;margin:1.5vh 0;opacity:.92}',
    '#mpLobby .how small{display:block;font-size:.78em;opacity:.8;margin-top:.6vh}',
    '#mpLobby .slots{display:grid;grid-template-columns:1fr 1fr;gap:1.6vh 1.4vw}',
    '#mpLobby .slot{background:rgba(255,255,255,.08);border-radius:18px;padding:1.4vh 1.2vw;display:flex;gap:1vw;align-items:center;min-height:11vh;border:3px solid transparent}',
    '#mpLobby .slot.xon{background:rgba(255,255,255,.16)}',
    '#mpLobby .slot img{width:9vh;height:9vh;border-radius:14px;background:#ffffff22;object-fit:cover}',
    '#mpLobby .slot .ph{width:9vh;height:9vh;border-radius:14px;background:#ffffff14;display:grid;place-items:center;font-size:4vh;opacity:.5}',
    '#mpLobby .slot b{display:block;font:700 clamp(15px,1.8vw,24px) Fredoka}',
    '#mpLobby .slot small{display:block;font:600 clamp(12px,1.3vw,17px) Fredoka;opacity:.8}',
    '#mpLobby .q,#mpNet .q{display:inline-block;font:700 clamp(11px,1.1vw,15px) Fredoka;border-radius:999px;padding:.1em .6em;margin-left:.3em;background:#0005}',
    '.q.ok{color:#7dffb0}.q.mid{color:#ffd76a}.q.bad{color:#ff7a6a}',
    '#mpLobby .mrow{display:flex;gap:1vw;align-items:center;margin-top:2vh;flex-wrap:wrap}',
    '#mpLobby .mcity{font:700 clamp(16px,2vw,26px) Fredoka;background:rgba(0,0,0,.25) 50% 0/cover;border-radius:16px;width:clamp(150px,19vw,330px);aspect-ratio:2.1;display:flex;align-items:flex-end;justify-content:center;padding:0 0 .8vh;box-sizing:border-box;text-shadow:0 2px 4px #000}',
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
    '#mpNet{position:fixed;left:50%;top:max(10px,2vh);transform:translateX(-50%);z-index:40;pointer-events:none;display:none;flex-direction:column;gap:6px;align-items:center;font:700 clamp(13px,1.6vw,20px) Fredoka,sans-serif;color:#fff}',
    '#mpNet div{background:#000b;border-radius:999px;padding:.35em 1em;box-shadow:0 3px 0 #0006}',
    '#mpTvBtn{margin-top:10px}'
  ].join('\n'));

  function newCode() { var c = ''; for (var i = 0; i < 4; i++) c += LETTERS[Math.floor(Math.random() * LETTERS.length)]; return c; }
  // la TV tiene lo stesso codice da una volta all'altra: l'app del telefono la ritrova senza inquadrare il QR
  function savedCode() { try { var c = localStorage.getItem('xhiro-tvcode') || ''; return validCode(c) ? c : ''; } catch (e) { return ''; } }
  function keepCode(c) { try { localStorage.setItem('xhiro-tvcode', c); } catch (e) { } }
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
    return { t: 'lobby', v: PROTO, code: code, cap: captain(), city: mp.cityIdx, cities: cities(), chars: chars(),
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

  // ---------- servizio di collegamento (serve solo ai telefoni nuovi: quelli già collegati giocano anche se cade) ----------
  // il codice e il QR compaiono solo quando la TV è davvero registrata sul servizio (ready): prima un telefono troverebbe «la TV non risponde»
  var retryT = 0, retryN = 0, ready = false, noRtc = '';
  function openPeer() {
    if (peer && !peer.destroyed) return;
    if (!window.Peer || !window.RTCPeerConnection) { noRtc = 'Il browser di questa TV non permette il collegamento con i telefoni. Apri il gioco con Chrome (Android TV, Fire TV) o da un PC collegato alla TV.'; setStatus(noRtc); renderLobby(true); return; }
    code = code || savedCode() || newCode(); setStatus('Collegamento al servizio…');
    var me = peer = new window.Peer(PREFIX + code, peerOpts());
    me.on('open', function () { if (peer !== me) return; retryN = 0; ready = true; keepCode(code); setStatus('Pronto: inquadra il QR con il telefono'); renderLobby(true); pushLobby(); });
    me.on('error', function (e) {
      if (peer !== me) return;
      var t = e && e.type;
      if (t === 'unavailable-id') { try { me.destroy(); } catch (x) { } peer = null; code = newCode(); openPeer(); return; }
      if (t === 'peer-unavailable') return;
      if (t === 'browser-incompatible') { noRtc = 'Il browser di questa TV non permette il collegamento con i telefoni. Apri il gioco con Chrome (Android TV, Fire TV) o da un PC collegato alla TV.'; ready = false; setStatus(noRtc); renderLobby(true); return; }
      ready = false; setStatus('Servizio di collegamento non raggiungibile: riprovo…'); renderLobby(true); retryPeer();
    });
    me.on('disconnected', function () { if (peer === me) { ready = false; setStatus('Collegamento al servizio perso: riprovo…'); renderLobby(true); retryPeer(); } });
    me.on('connection', onConn);
  }
  function retryPeer() {
    clearTimeout(retryT);
    retryT = setTimeout(function () {
      if (!peer || peer.destroyed) { peer = null; openPeer(); return; }
      if (peer.disconnected) try { peer.reconnect(); } catch (x) { }
    }, Math.min(15000, 800 * Math.pow(2, retryN++)));
  }
  addEventListener('online', function () { if (peer && (peer.disconnected || peer.destroyed)) { retryN = 0; retryPeer(); } });

  // ---------- comandi dal telefono ----------
  // contatori delle pressioni (salto, oggetto, super): se un pacchetto si perde, quello dopo porta lo stesso la pressione
  function bump(p, k, v, byte) {
    var d = byte ? (v - p[k]) & 255 : v - p[k];
    if (byte && d >= 128) d = 0;              // pacchetto vecchio: niente
    if (d > 0) { p[k] += d; return true; }
    if (!byte && d < 0) p[k] = v;             // il telefono ha ricominciato da capo
    return false;
  }
  function applyInput(p, s, b, h, hc, ic, uc, byte) {
    p.t = p.seen = now(); p.s = Math.max(-1, Math.min(1, +s || 0)); p.b = !!b; p.h = !!h;
    if (bump(p, 'hc', hc, byte)) p.hopE = true;
    if (bump(p, 'ic', ic, byte)) p.itemE = true;
    if (bump(p, 'uc', uc, byte)) p.supE = true;
  }
  function onFast(conn, u) {
    if (u[0] === 2 && u.length >= 2) { // ping: risposta immediata sullo stesso canale
      if (fastOpen(conn.__fast)) try { conn.__fast.send(new Uint8Array([3, u[1]])); } catch (e) { }
      var ps = conn.__slot != null ? pads[conn.__slot] : null; if (ps && ps.conn === conn && u.length >= 4) { ps.rtt = u[2] | (u[3] << 8); ps.seen = now(); }
      return;
    }
    if (u[0] !== 1 || u.length < 10) return;
    var p = conn.__slot != null ? pads[conn.__slot] : null; if (!p || p.conn !== conn) return;
    var seq = u[1] | (u[2] << 8);
    if (p.seq >= 0 && ((seq - p.seq) & 0xffff) >= 0x8000) return; // arrivato dopo uno più nuovo: si scarta
    p.seq = seq; p.fast = true; p.n = (p.n || 0) + 1; p.rtt = u[8] | (u[9] << 8);
    applyInput(p, (u[3] > 127 ? u[3] - 256 : u[3]) / 100, u[4] & 1, u[4] & 2, u[5], u[6], u[7], true);
  }
  function freeSlot() {
    for (var i = 0; i < 4; i++) if (!pads[i]) return i;
    for (i = 0; i < 4; i++) if (!pads[i].on) { delete byClient[pads[i].id]; return i; } // posto di un telefono andato via
    return -1;
  }
  function onConn(conn) {
    conn.__fast = fastChannel(conn, function (u) { onFast(conn, u); });
    conn.on('data', function (m) {
      if (!m || typeof m !== 'object') return;
      var slot = conn.__slot;
      if (m.t === 'hi') {
        var s = byClient[m.id], old = s != null ? pads[s] : null;
        // stesso telefono ma un'altra scheda ancora viva: posto nuovo; altrimenti (ricollegamento, app riaperta) lo stesso posto
        if (old && old.on && old.conn && old.conn !== conn && m.tab && old.tab && old.tab !== m.tab && now() - (old.seen || 0) < 3000) s = null;
        if (s == null) s = freeSlot();
        if (s < 0) { try { conn.send({ t: 'full' }); } catch (e) { } return; }
        old = pads[s];
        byClient[m.id] = s; conn.__slot = s;
        pads[s] = { conn: conn, on: true, id: m.id, tab: m.tab, v: m.v | 0, ch: old ? old.ch : null, s: 0, b: false, h: false,
          hc: m.hc | 0, ic: m.ic | 0, uc: m.uc | 0, hopE: false, itemE: false, supE: false, seq: -1, t: 0, seen: now(), rtt: old && old.id === m.id ? old.rtt : 0 };
        if (old && old.conn && old.conn !== conn) try { old.conn.close(); } catch (e) { }
        makePortraits().then(function (pp) { send(s, { t: 'pics', p: pp }); });
        pushLobby();
        if (mp.race && core.Z !== 'title') send(s, { t: 'race' });
        return;
      }
      if (slot == null || !pads[slot] || pads[slot].conn !== conn) return;
      var p = pads[slot]; p.seen = now();
      if (m.t === 'i') { // comandi sul canale affidabile: telefoni vecchi o canale veloce non disponibile
        if (m.hc == null) { if (m.h && !p.h) p.hopE = true; applyInput(p, m.s, m.b, m.h, p.hc, m.ic | 0, m.uc | 0, false); }
        else applyInput(p, m.s, m.b, m.h, m.hc | 0, m.ic | 0, m.uc | 0, false);
        if (m.q != null) p.rtt = m.q | 0;
      } else if (m.t === 'p') { send(slot, { t: 'q', n: m.n }); if (m.r != null) p.rtt = m.r | 0;
      } else if (m.t === 'pick') {
        var ch = m.ch | 0, c = core.ZB[ch];
        if (!c || c.locked) return;
        for (var j = 0; j < 4; j++) if (j !== slot && pads[j] && pads[j].ch === ch) return;
        p.ch = ch; core.carica(ch); rivali(pads.filter(function (x) { return x && x.ch != null; }).map(function (x) { return x.ch; })).forEach(core.anticipa); pushLobby();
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
      '<div><h1>Gioca in TV</h1><div class="how">1. Inquadra il QR con il telefono (o apri l\'indirizzo e scrivi il codice).<br>2. Scegli il pilota sul telefono.<br>3. Il primo giocatore sceglie la pista e preme VIA.' +
      '<small>Sul telefono puoi installare il joystick come app: la prossima volta ritrova da solo questa TV (il codice resta lo stesso).</small></div>' +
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
    setInterval(function () { if (lobbyEl.classList.contains('xon')) renderLobby(); }, 1000); // ritardo dei telefoni aggiornato
  }
  function netBadge(p) {
    if (!p || !p.on || !p.rtt) return '';
    return '<span class="q ' + netClass(p.rtt) + '">● ' + p.rtt + ' ms</span>';
  }

  function renderLobby(qrToo) {
    if (!lobbyEl) return;
    if (!ready) {
      lobbyEl.querySelector('.qr').innerHTML = '<div class="qwait">' + (noRtc ? '⚠️' : '<i></i>Collegamento…') + '</div>';
      lobbyEl.querySelector('.code').textContent = '····'; lobbyEl.querySelector('.url').textContent = '';
    } else if (qrToo || !lobbyEl.querySelector('.qr svg')) {
      try { var q = window.qrcode(0, 'M'); q.addData(padURL()); q.make(); lobbyEl.querySelector('.qr').innerHTML = q.createSvgTag({ cellSize: 6, margin: 2, scalable: true }); } catch (e) { }
      lobbyEl.querySelector('.code').textContent = code; lobbyEl.querySelector('.url').textContent = padURL();
    }
    var cap = captain(), html = '';
    for (var i = 0; i < 4; i++) {
      var p = pads[i], c = p && p.ch != null ? core.ZB[p.ch] : null;
      html += '<div class="slot' + (p && p.on ? ' xon' : '') + '" style="border-color:' + (p && p.on ? COLORS[i] : 'transparent') + '">' +
        (c && core.portraits[p.ch] ? '<img alt="" src="' + core.portraits[p.ch] + '">' : '<div class="ph">' + (p ? '🎮' : '📱') + '</div>') +
        '<div><b style="color:' + COLORS[i] + '">Giocatore ' + (i + 1) + (i === cap ? ' · capo' : '') + '</b><small>' +
        (!p ? 'Libero: inquadra il QR' : !p.on ? 'Disconnesso: riapri il QR per rientrare' : c ? esc(c.name) : 'Sceglie il pilota…') + netBadge(p) + '</small></div></div>';
    }
    lobbyEl.querySelector('.slots').innerHTML = html;
    var mc = lobbyEl.querySelector('.mcity'), z = core.ZM[mp.cityIdx]; mc.textContent = z.name;
    if (core.citta && core.citta[z.id]) mc.style.backgroundImage = 'linear-gradient(rgba(10,16,22,.05) 45%,rgba(10,16,22,.75)),url(' + core.citta[z.id] + ')', mc.style.backgroundPosition = '50% 0,' + (core.cittaX[z.id] || 50) + '% 0';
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

  // avversari: sorteggiati già nella lobby, così la TV li scarica mentre si sceglie; a ogni gara un sorteggio nuovo
  function rivali(presi) {
    if (!mp.mazzo) {
      mp.mazzo = core.ZB.map(function (c, i) { return i; });
      for (var k = mp.mazzo.length - 1; k > 0; k--) { var r = Math.floor(Math.random() * (k + 1)), t = mp.mazzo[k]; mp.mazzo[k] = mp.mazzo[r]; mp.mazzo[r] = t; }
    }
    return mp.mazzo.filter(function (i) { return presi.indexOf(i) < 0 && !core.ZB[i].locked; }).slice(0, Math.max(0, 8 - presi.length));
  }
  function startRace() {
    if (!canStart()) return;
    var slots = connected(), roster = slots.map(function (i) { return pads[i].ch; });
    roster = roster.concat(rivali(roster)); mp.mazzo = null;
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
  // avvisi sulla TV quando un telefono ha problemi di collegamento (segnale debole, telefono muto: guida il computer)
  function drawNet(H) {
    if (!netEl) { netEl = el('div'); netEl.id = 'mpNet'; netEl.setAttribute('aria-live', 'polite'); document.body.appendChild(netEl); }
    var h = '', t = now();
    if (mp.race && H && H.players) H.players.forEach(function (kart, k) {
      var slot = mp.race.slots[k], p = pads[slot]; if (kart.finished) return;
      var age = p && p.t ? t - p.t : 1e9, who = '<b style="color:' + COLORS[slot] + '">Giocatore ' + (slot + 1) + '</b>';
      if (!p || !p.on || age >= 1500) h += '<div>📵 ' + who + ': telefono scollegato, guida il computer</div>';
      else if (age > 250 || (p.rtt && p.rtt >= 150)) h += '<div>📶 ' + who + ': segnale debole' + (p.rtt ? ' <span class="q bad">' + p.rtt + ' ms</span>' : '') + '</div>';
    });
    netEl.innerHTML = h; netEl.style.display = h ? 'flex' : 'none';
  }

  /* ---------- ganci chiamati dal gioco ---------- */
  window.__mp = {
    get active() { return mp.active; },   // partita con i telefoni-joystick: niente pubblicità a schermo intero
    ready: function (c) {
      core = c;
      var bTT = document.getElementById('bTT');
      if (bTT && !document.getElementById('mpTvBtn')) {
        var b = el('button', bTT.className, '📺 <span>Gioca in TV</span>'); b.id = 'mpTvBtn'; b.type = 'button';
        b.onclick = function () { openLobby(); };
        bTT.parentNode.insertBefore(b, bTT.nextSibling);
      }
      if (QS.has('tv')) setTimeout(openLobby, 400);
      if (QS.get('mptest')) setTimeout(function () { // prova senza rete: N telefoni finti
        var n = Math.max(1, Math.min(4, +QS.get('mptest'))); if (!lobbyEl) buildLobby(); mp.active = true;
        for (var i = 0; i < n; i++) pads[i] = { conn: null, on: true, id: 'f' + i, ch: [2, 4, 5, 13][i], s: 0, b: false, h: false, hc: 0, ic: 0, uc: 0, t: 1e12, seq: -1 };
        mp.cityIdx = Math.max(0, core.ZM.findIndex(function (c) { return c.id === (QS.get('city') || 'berat'); }));
        startRace();
      }, 500);
    },
    opts: function () { return mp.active && mp.race ? { roster: mp.race.roster.slice(), humans: mp.race.humans, slots: [4, 5, 6, 7, 0, 1, 2, 3] } : null; },
    // un kart non si è scaricato: la partenza ha scelto altri piloti (stesso ordine: prima i giocatori)
    cambia: function (sq) { if (!mp.race) return; mp.race.roster = sq.slice(); mp.race.slots.forEach(function (s, k) { if (pads[s]) pads[s].ch = sq[k]; }); },
    annulla: function () { backToLobby(); },
    split: function () { return !!(mp.active && mp.race && mp.race.humans > 1); },
    onStart: function (H) { if (mp.active && mp.race) { mp.finishedSet = new Set(); setupSplit(H); } else clearSplit(); },
    onTrack: function (T) { mp.ctrls.forEach(function (o) { o.c.setTrack(T); }); },
    inputs: function (H, first) {
      if (!mp.active || !mp.race || !H.players) return;
      var t = now();
      H.players.forEach(function (kart, k) {
        var p = pads[mp.race.slots[k]];
        if (kart.finished) return;
        var age = p && p.t ? t - p.t : 1e9, live = !!(p && p.on && age < 1500);
        kart.isPlayer = live;           // telefono staccato o muto da 1,5 s: guida l'IA finché non torna
        if (!live) { if (p) p.hopE = p.itemE = p.supE = false; return; }
        var I = kart.input, fresh = age < 400; // buco breve: si tiene l'ultimo comando; più lungo: dritto e niente freno
        I.steer = fresh ? p.s : 0; I.brake = fresh && p.b; I.hop = fresh && p.h;
        if (first) { I.hopP = p.hopE; I.item = p.itemE; I.sup = p.supE; p.hopE = p.itemE = p.supE = false; } else { I.hopP = I.item = I.sup = false; }
      });
    },
    cams: function (dt, alpha, Z) {
      if (!mp.active || !mp.race) return;
      var H = core.H; if (!H || !H.players) return;
      if (Z === 'title') { clearSplit(); if (netEl) netEl.style.display = 'none'; return; }
      if (window.__xkViews) {
        H.players.forEach(function (kart, k) { if (k === 0) return; var o = mp.ctrls[k - 1]; if (!o) return; if (Z === 'race' || Z === 'finish' || Z === 'intro') o.c.mode = 'chase'; o.c.update(dt, kart, alpha); });
      }
      var t = now();
      if (t - mp.lastSt > 250) {
        mp.lastSt = t; drawHud(H);
        if (Z === 'race' || Z === 'finish') drawNet(H); else if (netEl) netEl.style.display = 'none';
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
    lobby: openLobby,
    // per le prove e per guardare dalla console della TV: stato dei telefoni (ritardo, canale veloce, ultimo comando)
    debug: { pads: function () { var t = now(); return pads.map(function (p, i) { return p && { slot: i, on: p.on, fast: !!p.fast, n: p.n || 0, rtt: p.rtt, age: p.t ? Math.round(t - p.t) : null, s: p.s, b: p.b, h: p.h, hc: p.hc, ic: p.ic, uc: p.uc, ch: p.ch, v: p.v }; }); },
      kick: function (i) { var p = pads[i]; if (p && p.conn) try { p.conn.close(); } catch (e) { } }, code: function () { return code; } }
  };

  /* ============================ TELEFONO (app Xhiro Pad) ============================ */
  function startPad(code0) {
    if (startPad.done) return; startPad.done = true;
    var ld = document.getElementById('loading'); if (ld) ld.style.display = 'none';
    ['c', 'vig', 'ui', 'rotate'].forEach(function (id) { var e = document.getElementById(id); if (e) e.style.display = 'none'; });
    css([
      'html,body{background:#141833;overscroll-behavior:none;margin:0;height:100%}',
      '#pad,#pad *{pointer-events:auto!important;box-sizing:border-box}',
      '#pad{position:fixed;inset:0;z-index:100;color:#fff;font-family:Fredoka,system-ui,sans-serif;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;touch-action:none;display:flex;flex-direction:column;background:radial-gradient(130% 100% at 20% 0%,#25306a,#141833 65%)}',
      '#pad .mbar{display:flex;align-items:center;gap:10px;padding:max(6px,env(safe-area-inset-top)) max(12px,env(safe-area-inset-right)) 6px max(12px,env(safe-area-inset-left));background:#0005;min-height:44px}',
      '#pad .dot{width:16px;height:16px;border-radius:50%;flex:none;background:#fff3;box-shadow:0 0 0 3px #0005}',
      '#pad .ttl{font:700 16px Fredoka;white-space:nowrap}',
      '#pad .minfo{font:700 15px Fredoka;flex:1;text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '#pad .net{font:700 13px Fredoka;border-radius:999px;padding:3px 9px;background:#0006;white-space:nowrap;display:none}',
      '#pad .net.ok{color:#7dffb0}#pad .net.mid{color:#ffd76a}#pad .net.bad{color:#ff7a6a}',
      '#pad .mode{font:700 14px Fredoka;border:0;border-radius:999px;padding:7px 12px;background:#ffffff22;color:#fff;display:none}',
      '#pad.racing .mode{display:block}',
      '#pad .scr{flex:1;overflow:auto;padding:14px max(16px,env(safe-area-inset-right)) max(14px,env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));display:none;touch-action:pan-y}',
      '#pad .scr.xon{display:block}',
      '#pad h2{font:400 clamp(22px,6vmin,30px)/1.1 "Luckiest Guy",Fredoka;color:#ffc93c;margin:4px 0 10px;letter-spacing:.02em}',
      '#pad .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(86px,1fr));gap:10px}',
      '#pad .ch{background:#ffffff14;border:3px solid transparent;border-radius:14px;padding:6px;text-align:center;font:700 13px/1.15 Fredoka;color:#fff}',
      '#pad .ch img{width:100%;aspect-ratio:1;border-radius:10px;background:#ffffff18;display:block;margin-bottom:4px;object-fit:cover}',
      '#pad .ch.mme{border-color:var(--me);background:#ffffff26}',
      '#pad .ch:disabled{opacity:.35}',
      '#pad .big{font:700 20px Fredoka;border:0;border-radius:999px;padding:13px 24px;background:#ffc93c;color:#2a1f3d;box-shadow:0 5px 0 #b7794a;margin:6px 8px 6px 0}',
      '#pad .big:active{transform:translateY(3px);box-shadow:0 2px 0 #b7794a}',
      '#pad .sec{background:#ffffff22;color:#fff;box-shadow:none}#pad .sec:active{box-shadow:none}',
      '#pad .big:disabled{opacity:.4}',
      '#pad select{font:700 18px Fredoka;padding:10px;border-radius:12px;max-width:100%}',
      '#pad .msg{font:600 17px/1.4 Fredoka;opacity:.92;margin:8px 0}',
      '#pad .err{font:700 16px/1.35 Fredoka;color:#ffb3a6;margin:6px 0 2px;min-height:0}',
      '#pad .crow{display:flex;flex-wrap:wrap;align-items:center;gap:0;margin:8px 0}',
      '#pad .cin{font:400 34px/1 "Luckiest Guy",Fredoka;letter-spacing:.28em;text-transform:uppercase;text-align:center;width:6.6em;padding:12px 6px 8px 14px;border-radius:16px;border:3px solid #ffffff44;background:#0006;color:#fff;margin:6px 10px 6px 0;user-select:text;-webkit-user-select:text;touch-action:auto}',
      '#pad .cin:focus{outline:none;border-color:#ffc93c}',
      '#pad .inst{font:600 14px/1.4 Fredoka;opacity:.8;margin-top:12px}',
      '#pad .busy{display:none;text-align:center;padding-top:8vh}#pad .conn.busyon .busy{display:block}#pad .conn.busyon .form{display:none}',
      '#pad .spin{width:46px;height:46px;border-radius:50%;border:5px solid #ffffff33;border-top-color:#ffc93c;margin:0 auto 14px;animation:xkspin .8s linear infinite}',
      '@keyframes xkspin{to{transform:rotate(360deg)}}',
      '#pad .ctl{flex:1;display:none;position:relative}',
      '#pad .ctl.xon{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:10px max(12px,env(safe-area-inset-right)) max(12px,env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left))}',
      '#pad .lft{display:grid;grid-template-columns:1fr 1fr;gap:12px;position:relative}',
      '#pad .rgt{display:grid;grid-template-columns:1.15fr 1fr;grid-template-rows:1fr 1fr 1fr;gap:10px}',
      '#pad .k{border:0;border-radius:24px;background:#ffffff1a;color:#fff;font:400 clamp(17px,4.6vmin,30px)/1 "Luckiest Guy",Fredoka;letter-spacing:.03em;display:grid;place-items:center;align-content:center;gap:4px;box-shadow:inset 0 -7px 0 #0005,0 0 0 2px #ffffff10;transition:transform .05s;position:relative;overflow:hidden}',
      '#pad .k small{font:700 clamp(10px,2.4vmin,14px) Fredoka;opacity:.75;letter-spacing:0}',
      '#pad .k.dn{background:var(--me);color:#1a1a1a;transform:translateY(3px);box-shadow:inset 0 -3px 0 #0004}',
      '#pad .k.l,#pad .k.r{font-size:clamp(34px,11vmin,64px)}',
      '#pad .k.hop{grid-row:span 3;font-size:clamp(22px,6.4vmin,42px);background:#ffffff24}',
      '#pad .k.item.has{background:#3fa7ff44}',
      '#pad .k.msup{background:linear-gradient(to top,#ffc93c66 calc(var(--p,0)*100%),#ffffff1a 0)}',
      '#pad .k.msup.ready{background:#ffc93c;color:#2a1f3d;animation:xkpulse .7s ease-in-out infinite alternate}',
      '@keyframes xkpulse{to{box-shadow:inset 0 -7px 0 #0004,0 0 22px 4px #ffc93caa}}',
      '#pad .drag,#pad .tilt{grid-column:span 2;display:none;border-radius:24px;background:#ffffff12;position:relative;overflow:hidden;box-shadow:0 0 0 2px #ffffff10}',
      '#pad.m-scorri .drag,#pad.m-inclina .tilt{display:block}#pad.m-scorri .lft .k,#pad.m-inclina .lft .k{display:none}',
      '#pad .drag span,#pad .tilt span{position:absolute;left:0;right:0;bottom:10px;text-align:center;font:700 14px Fredoka;opacity:.7}',
      '#pad .drag .rail{position:absolute;left:8%;right:8%;top:50%;height:6px;margin-top:-3px;border-radius:3px;background:#ffffff1f}',
      '#pad .drag .kn{position:absolute;top:50%;left:50%;width:74px;height:74px;margin:-37px 0 0 -37px;border-radius:50%;background:var(--me);box-shadow:0 4px 0 #0005;opacity:.45;transition:opacity .1s}',
      '#pad .drag.on .kn{opacity:1;transition:none}',
      '#pad .tilt i{position:absolute;top:12%;bottom:22%;width:16px;border-radius:8px;background:var(--me);left:50%}',
      '#pad .tilt u{pointer-events:auto}',
      '#pad .rot{position:fixed;inset:0;background:#141833;display:none;place-items:center;text-align:center;font:700 20px Fredoka;padding:30px;z-index:3}',
      '@media (orientation:portrait){#pad.racing .rot{display:grid}}',
      '#pad .reconn{position:fixed;left:50%;top:max(54px,calc(env(safe-area-inset-top) + 50px));transform:translateX(-50%);z-index:5;display:none;align-items:center;gap:10px;background:#000c;border-radius:999px;padding:8px 16px 8px 10px;font:700 16px Fredoka;box-shadow:0 4px 0 #0006}',
      '#pad .reconn .spin{width:22px;height:22px;border-width:3px;margin:0}',
      '#pad.relink .reconn{display:flex}#pad.relink .ctl{opacity:.55}',
      '#pad .qrv{position:fixed;inset:0;z-index:6;background:#000;display:none;place-items:center}',
      '#pad .qrv.xon{display:grid}#pad .qrv video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}',
      '#pad .qrv .qrf{position:relative;width:min(62vmin,320px);aspect-ratio:1;border:4px solid #ffc93c;border-radius:22px;box-shadow:0 0 0 100vmax #0008}',
      '#pad .qrv .qrx{position:absolute;bottom:max(18px,env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);margin:0}',
      // Xhiro Mali (la TV manda g:'mali'): solo due pedali grandi, FRENO a sinistra e GAS a destra
      '#pad .mali{display:none}#pad.g-mali .ctl .lft,#pad.g-mali .ctl .rgt,#pad.g-mali .mode{display:none!important}#pad.g-mali .mali{display:contents}',
      '#pad .k.mgas,#pad .k.mbrk{font-size:clamp(30px,10vmin,60px)}#pad .k.mgas{background:#5dd39e33}#pad .k.mbrk{background:#e41e2033}#pad .k.mgas.dn,#pad .k.mbrk.dn{background:var(--me);color:#1a1a1a}',
      '#pad .haptic{position:fixed;left:-200px;top:0;opacity:0;pointer-events:none!important}'
    ].join('\n'));
    var root = el('div'); root.id = 'pad'; document.body.appendChild(root);
    root.innerHTML = '<div class="mbar"><span class="dot"></span><span class="ttl">Xhiro Kart · joystick</span><span class="minfo"></span><span class="net" title="Ritardo tra telefono e TV"></span><button class="mode" type="button">◀▶ Tasti</button></div>' +
      '<div class="scr conn xon"><div class="busy"><div class="spin"></div><h2 class="bt">Collegamento…</h2><div class="msg bm"></div><button class="big sec chg" type="button">Cambia codice</button></div>' +
      '<div class="form"><h2>Collega il telefono alla TV</h2><div class="msg">Sulla TV apri Xhiro Kart o Xhiro Mali e premi <b>📺 Gioca in TV</b>: compare un codice di 4 lettere. Telefono e TV collegati a internet (meglio la stessa Wi-Fi).</div><div class="err" role="alert"></div>' +
      '<form class="crow"><input class="cin" maxlength="4" autocomplete="off" autocorrect="off" autocapitalize="characters" spellcheck="false" enterkeyhint="go" placeholder="ABCD" aria-label="Codice della TV"><button class="big cgo">Collega</button></form>' +
      '<div class="crow"><button class="big sec scan" type="button" style="display:none">📷 Inquadra il QR</button><button class="big sec last" type="button" style="display:none"></button></div>' +
      '<div class="crow"><button class="big sec inst-b" type="button" style="display:none">📲 Installa l\'app</button></div><div class="inst"></div></div></div>' +
      '<div class="scr lobby"><h2>Scegli il pilota</h2><div class="cap"></div><div class="grid"></div></div>' +
      '<div class="scr mres"><h2>Arrivo!</h2><div class="msg rmsg"></div><div class="rbtn"></div></div>' +
      '<div class="ctl"><div class="lft"><button class="k l" aria-label="Sinistra">◀</button><button class="k r" aria-label="Destra">▶</button>' +
      '<div class="drag"><div class="rail"></div><i class="kn"></i><span>Appoggia il pollice e scorri a destra o a sinistra</span></div>' +
      '<div class="tilt"><i></i><span>Inclina il telefono come un volante · <u class="ctr">centra</u></span></div></div>' +
      '<div class="rgt"><button class="k hop">SALTA<small>tieni: derapata</small></button><button class="k item">OGGETTO</button><button class="k msup">SUPER</button><button class="k brk">FRENO</button></div>' +
      '<div class="mali"><button class="k mbrk">FRENO<small>in aria: muso giù</small></button><button class="k mgas">GAS<small>in aria: muso su</small></button></div></div>' +
      '<div class="rot">Gira il telefono in orizzontale per guidare</div>' +
      '<div class="reconn" role="status"><div class="spin"></div><span class="rt">Ricollegamento…</span></div>' +
      '<div class="qrv"><video playsinline muted></video><div class="qrf"></div><button class="big qrx" type="button">Chiudi</button></div>';
    var $ = function (s) { return root.querySelector(s); };
    var store = function (k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { } return null; };
    var id = store('xkpad-id'); if (!id) { id = Math.random().toString(36).slice(2, 10); store('xkpad-id', id); }
    var TAB = Math.random().toString(36).slice(2, 8);
    var IOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    var STANDALONE = (window.matchMedia && matchMedia('(display-mode: standalone), (display-mode: fullscreen)').matches) || navigator.standalone === true;
    var pk = null, conn = null, fast = null, code = '', me = -1, color = '#fff', pics = [], lobby = null, st = {};
    var linked = false, everLinked = false, linkedAt = 0, relinkN = 0, relinkT = 0, connT = 0, attempt = 0;
    var S = { s: 0, b: false, h: false, hc: 0, ic: 0, uc: 0 }, keys = { l: false, r: false, b: false }, lastSent = '', lastT = 0;
    var MODES = ['tasti', 'scorri', 'inclina'], MLAB = { tasti: '◀▶ Tasti', scorri: '👆 Scorri', inclina: '📱 Inclina' };
    var mode = MODES.indexOf(store('xkpad-mode')) >= 0 ? store('xkpad-mode') : 'tasti';
    var zero = null, tiltV = 0, drag = { id: null, x0: 0, v: 0 };
    function ctlOn() { return $('.ctl').classList.contains('xon'); }
    function show(name) { root.querySelectorAll('.scr').forEach(function (e) { e.classList.toggle('xon', e.classList.contains(name)); }); $('.ctl').classList.toggle('xon', name === 'ctl'); root.classList.toggle('racing', name === 'ctl'); if (name !== 'ctl') releaseAll(); }

    // ---------- collegamento ----------
    function busy(t, m) { show('conn'); $('.conn').classList.add('busyon'); $('.bt').textContent = t; $('.bm').textContent = m || ''; }
    function form(err) {
      clearTimeout(connT); clearTimeout(relinkT); attempt++; closeConn(); linked = false; root.classList.remove('relink');
      show('conn'); $('.conn').classList.remove('busyon'); $('.err').textContent = err || '';
      var last = store('xkpad-last'); $('.last').style.display = validCode(last) ? '' : 'none'; if (validCode(last)) $('.last').textContent = 'Ultima TV: ' + last;
      $('.cin').value = '';
    }
    function closeConn() {
      var c = conn; conn = null; fast = null;
      if (c) try { c.close(); } catch (e) { }
    }
    function connect(c, quiet) {
      code = c; clearTimeout(relinkT); closeConn();
      if (!window.Peer || !window.RTCPeerConnection) { form('Questo browser non può fare da joystick: prova Chrome o Safari aggiornati.'); return; }
      if (!quiet) busy('Collegamento…', 'TV ' + c);
      var my = ++attempt;
      clearTimeout(connT); connT = setTimeout(function () { if (my === attempt && !linked) failed('timeout'); }, 12000);
      var go = function () {
        if (my !== attempt) return;
        var cn = conn = pk.connect(PREFIX + c, { reliable: true });
        fast = fastChannel(cn, onFast);
        cn.on('open', function () { if (cn === conn) try { cn.send({ t: 'hi', v: PROTO, id: id, tab: TAB, hc: S.hc, ic: S.ic, uc: S.uc }); } catch (e) { } });
        cn.on('data', function (m) { if (cn === conn) onMsg(m); });
        cn.on('close', function () { if (cn === conn) dropped(); });
        cn.on('error', function () { if (cn === conn) dropped(); });
      };
      if (pk && pk.open && !pk.destroyed) { go(); return; }
      try { if (pk) pk.destroy(); } catch (e) { }
      var p = pk = new window.Peer(peerOpts());
      p.on('open', function () { if (pk === p) go(); });
      p.on('error', function (e) { if (pk === p) peerError(e, my); });
      p.on('disconnected', function () { setTimeout(function () { try { if (pk === p && p.disconnected && !p.destroyed) p.reconnect(); } catch (x) { } }, 1000); });
    }
    function peerError(e, my) {
      var t = e && e.type;
      if (my !== attempt && t !== 'peer-unavailable') return;
      if (t === 'peer-unavailable') { // nessuna TV con questo codice (o la TV ha perso il servizio per un attimo: si riprova)
        if (everLinked && relinkN < 8) relink('La TV non risponde: riprovo…'); else failed('notfound');
        return;
      }
      if (t === 'browser-incompatible') { form('Questo browser non può fare da joystick: prova Chrome o Safari aggiornati.'); return; }
      try { pk.destroy(); } catch (x) { } pk = null;
      if (everLinked || relinkN < 3) relink('Internet lento: riprovo…'); else failed('net');
    }
    function failed(kind) {
      var c = code;
      form(kind === 'notfound' ? 'Nessuna TV aperta con il codice ' + c + '. Controlla il codice sulla TV (schermata «Gioca in TV»).' :
        kind === 'net' ? 'Il telefono non raggiunge il servizio di collegamento. Controlla internet (meglio la stessa Wi-Fi della TV) e riprova.' :
        kind === 'full' ? 'La TV ha già 4 giocatori.' : 'La TV ' + c + ' non risponde. Controlla che sulla TV sia aperta la schermata «Gioca in TV» e riprova.');
      if (kind !== 'full') $('.cin').value = c;
    }
    function dropped() { if (linked || everLinked) relink('Ricollegamento…'); else failed('timeout'); }
    function relink(why) { // collegamento perso: si riprova da soli, sempre più piano (0,3 s … 5 s), tenendo la schermata
      if (!code) return;
      linked = false; closeConn(); root.classList.add('relink'); $('.rt').textContent = why || 'Ricollegamento…';
      if (!everLinked) busy('Collegamento…', why);
      clearTimeout(relinkT);
      relinkT = setTimeout(function () { connect(code, true); }, Math.min(5000, 300 * Math.pow(2, relinkN++)));
    }
    function onLinked() {
      if (!linked) { linked = true; linkedAt = now(); relinkN = 0; lastPong = 0; }
      everLinked = true; clearTimeout(connT); root.classList.remove('relink'); store('xkpad-last', code); wake();
      try { if (new URLSearchParams(location.search).get('pad') !== code) history.replaceState(null, '', location.pathname + '?pad=' + code + (PH ? '&peerhost=' + encodeURIComponent(PH) : '')); } catch (e) { }
    }

    // ---------- ping: ritardo e collegamento vivo ----------
    var pingN = 0, pingAt = [], rtt = 0, lastPong = 0;
    function ping() {
      pingN = (pingN + 1) & 255; pingAt[pingN] = now();
      var r = Math.min(65535, Math.round(rtt));
      if (fastOpen(fast)) try { fast.send(new Uint8Array([2, pingN, r & 255, r >> 8])); } catch (e) { }
      else if (conn && conn.open) try { conn.send({ t: 'p', n: pingN, r: r }); } catch (e) { }
    }
    function pong(n) {
      var t0 = pingAt[n]; if (!t0) return; pingAt[n] = 0;
      var d = now() - t0; rtt = rtt ? rtt * 0.75 + d * 0.25 : d; lastPong = now();
      var e = $('.net'); e.style.display = 'inline-block'; e.className = 'net ' + netClass(rtt); e.textContent = '● ' + Math.round(rtt) + ' ms';
    }
    function iceState() { try { var pc = conn && conn.peerConnection; return pc ? pc.iceConnectionState : 'closed'; } catch (e) { return 'closed'; } }
    setInterval(function () {
      if (!linked) return;
      ping();
      // senza risposte: se la connessione WebRTC è caduta si riparte dopo 3,5 s; se è ancora su (la TV sta solo caricando la pista) si aspetta fino a 15 s
      var quiet = now() - Math.max(lastPong, linkedAt), ice = iceState();
      if (!document.hidden && ((quiet > 3500 && (ice === 'disconnected' || ice === 'failed' || ice === 'closed')) || quiet > 15000)) relink('La TV non risponde: ricollegamento…');
    }, 500);
    function wakeUp() { // il telefono torna in primo piano (schermo riacceso, app riaperta)
      if (document.hidden) return;
      if (linked) { lastPong = Math.max(lastPong, now() - 1500); ping(); wake(); }
      else if (code && everLinked) { relinkN = 0; clearTimeout(relinkT); connect(code, true); }
    }
    document.addEventListener('visibilitychange', wakeUp);
    addEventListener('pageshow', wakeUp); addEventListener('online', wakeUp);

    // ---------- messaggi dalla TV ----------
    function onFast(u) { if (u[0] === 3) pong(u[1]); }
    function onMsg(m) {
      if (!m || typeof m !== 'object') return;
      if (m.t === 'q') { pong(m.n); return; }
      if (m.t === 'full') { failed('full'); return; }
      if (m.t === 'pics') { pics = m.p || []; if (lobby) drawLobby(); return; }
      if (m.t === 'lobby') {
        onLinked(); lobby = m; me = m.me; root.classList.toggle('g-mali', m.g === 'mali'); color = m.color; root.style.setProperty('--me', color); $('.dot').style.background = color;
        $('.ttl').textContent = 'Giocatore ' + (me + 1) + (m.cap === me ? ' · capo' : '');
        drawLobby(); if (!ctlOn() || st.ph === 'title') show('lobby'); return;
      }
      if (m.t === 'race') { onLinked(); show('ctl'); wake(); return; }
      if (m.t === 'res') { show('mres'); drawRes(); return; }
      if (m.t === 'st') {
        st = m; var on = m.ph === 'race' || m.ph === 'finish' || m.ph === 'intro';
        $('.minfo').textContent = m.txt != null ? m.txt : on ? m.r + '° di ' + m.n + ' · giro ' + m.l + '/' + m.L : '';
        var by = Math.min(10, m.by || 0), su = $('.msup');
        su.innerHTML = by >= 10 ? 'SUPER!<small>pronta</small>' : 'SUPER<small>byrek ' + by + '/10</small>'; su.style.setProperty('--p', by / 10); su.classList.toggle('ready', by >= 10);
        var it = $('.item'); it.innerHTML = m.it ? esc(m.it.toUpperCase()) + (m.itn > 1 ? '<small>×' + m.itn + '</small>' : '') : 'OGGETTO<small>nessuno</small>'; it.classList.toggle('has', !!m.it);
        return;
      }
      if (m.t === 'bz') buzz(m.ms);
    }
    function drawLobby() {
      var L = lobby, mine = L.players[me] && L.players[me].ch, cap = L.cap === me, h = '';
      L.chars.forEach(function (c, i) {
        var takenOther = c.t >= 0 && c.t !== me;
        h += '<button class="ch' + (i === mine ? ' mme' : '') + '" data-i="' + i + '"' + (c.l || takenOther ? ' disabled' : '') + '>' + (pics[i] ? '<img alt="" src="' + pics[i] + '">' : '<img alt="">') + esc(c.n) + (c.l ? '<br>🔒' : takenOther ? '<br>G' + (c.t + 1) : '') + '</button>';
      });
      $('.lobby .grid').innerHTML = h;
      root.querySelectorAll('.lobby .ch').forEach(function (b) { b.onclick = function () { buzz(10); conn && conn.send({ t: 'pick', ch: +b.dataset.i }); }; });
      var cp = $('.lobby .cap');
      if (cap) {
        var all = L.players.filter(function (p) { return p && p.on; }), ok = all.every(function (p) { return p.ch != null; });
        cp.innerHTML = '<div class="msg">Sei il capo: scegli la pista e parti quando tutti hanno il pilota.</div><select class="csel" aria-label="Pista">' + L.cities.map(function (c, i) { return '<option value="' + i + '"' + (i === L.city ? ' selected' : '') + '>' + esc(c.name) + '</option>'; }).join('') + '</select> <button class="big go"' + (ok ? '' : ' disabled') + '>VIA!</button>';
        cp.querySelector('.csel').onchange = function (e) { conn && conn.send({ t: 'city', i: +e.target.value }); };
        cp.querySelector('.go').onclick = function () { goFull(); conn && conn.send({ t: 'start' }); };
      } else cp.innerHTML = '<div class="msg">Pista: <b>' + esc(L.cities[L.city].name) + '</b> · parte il Giocatore ' + (L.cap + 1) + '</div>';
    }
    function drawRes() {
      $('.rmsg').textContent = st.r ? 'Sei arrivato ' + st.r + '° su ' + st.n + '.' : '';
      $('.rbtn').innerHTML = lobby && lobby.cap === me ? '<button class="big again">Rivincita</button><button class="big sec lob">Cambia pista o piloti</button>' : '<div class="msg">Aspetta il Giocatore ' + ((lobby ? lobby.cap : 0) + 1) + ': sceglie se rifare la gara.</div>';
      var a = $('.again'), b = $('.lob'); if (a) a.onclick = function () { conn && conn.send({ t: 'again' }); }; if (b) b.onclick = function () { conn && conn.send({ t: 'lobby' }); };
    }

    // ---------- schermo intero, schermo acceso, vibrazione ----------
    function goFull() { if (STANDALONE) return; try { var d = document.documentElement; d.requestFullscreen && d.requestFullscreen().then(function () { try { screen.orientation.lock('landscape').catch(function () { }); } catch (e) { } }).catch(function () { }); } catch (e) { } }
    var wl = null; function wake() { try { if (navigator.wakeLock && !wl && !document.hidden) navigator.wakeLock.request('screen').then(function (w) { wl = w; w.addEventListener('release', function () { wl = null; }); }).catch(function () { }); } catch (e) { } }
    var hap = null;
    function buzz(ms) { // Android: vibrazione; iPhone (iOS 18+): il "tic" dell'interruttore di sistema, solo quando si tocca
      try { if (navigator.vibrate) { navigator.vibrate(ms); return; } } catch (e) { }
      if (!IOS) return;
      try { if (!hap) { hap = el('label', 'haptic', '<input type="checkbox" switch tabindex="-1">'); hap.setAttribute('aria-hidden', 'true'); root.appendChild(hap); } hap.click(); } catch (e) { }
    }

    // ---------- comandi: tasti, scorrimento, inclinazione ----------
    var KEYS = ['l', 'r', 'hop', 'item', 'msup', 'brk', 'mbrk', 'mgas'], held = {}, ptrs = {};
    function hold(name, on) {
      var b = $('.' + name); if (b) b.classList.toggle('dn', on);
      if (name === 'l') keys.l = on; else if (name === 'r') keys.r = on; else if (name === 'brk' || name === 'mbrk') keys.b = on; else if (name === 'mgas') S.h = on;
      else if (name === 'hop') { S.h = on; if (on) S.hc++; }
      else if (on && name === 'item') S.ic++; else if (on && name === 'msup') S.uc++;
      if (on) buzz(name === 'hop' ? 12 : 8);
    }
    function which(x, y) {
      var e = document.elementFromPoint(x, y);
      while (e && e !== root) {
        if (e.classList) {
          if (e.classList.contains('drag')) return mode === 'scorri' ? 'drag' : null;
          if (e.classList.contains('k')) return KEYS.filter(function (c) { return e.classList.contains(c); })[0] || null;
        }
        e = e.parentNode;
      }
      return null;
    }
    function dragTo(x) {
      var d = $('.drag'), w = d.clientWidth || 300, span = Math.max(44, w * 0.26), dx = x - drag.x0;
      if (dx > span) { drag.x0 = x - span; dx = span; } else if (dx < -span) { drag.x0 = x + span; dx = -span; } // il centro segue il dito: si torna indietro subito
      var v = dx / span; drag.v = Math.abs(v) < 0.07 ? 0 : v;
      var r = d.getBoundingClientRect(), kn = $('.kn');
      kn.style.left = (Math.max(r.left + 30, Math.min(r.right - 30, x)) - r.left) + 'px';
      d.classList.add('on');
    }
    function update() { // tutti i diti sullo schermo → tasti tenuti e sterzo
      var nowHeld = {}, dragP = null;
      Object.keys(ptrs).forEach(function (k) {
        var p = ptrs[k];
        if (drag.id === +k) { dragP = p; return; }
        var n = which(p.x, p.y);
        if (n === 'drag') { if (drag.id == null) { drag.id = +k; drag.x0 = p.x; dragP = p; } return; }
        if (n) nowHeld[n] = true;
      });
      if (dragP) dragTo(dragP.x); else if (drag.id != null || drag.v) { drag.id = null; drag.v = 0; var d = $('.drag'); d.classList.remove('on'); $('.kn').style.left = '50%'; }
      KEYS.forEach(function (n) { if (!!nowHeld[n] !== !!held[n]) hold(n, !!nowHeld[n]); }); held = nowHeld;
      sendInput();
    }
    function releaseAll() { ptrs = {}; if (Object.keys(held).length || drag.id != null) update(); }
    var ctl = $('.ctl');
    ctl.addEventListener('pointerdown', function (e) { if (!ctlOn()) return; e.preventDefault(); ptrs[e.pointerId] = { x: e.clientX, y: e.clientY }; update(); });
    ctl.addEventListener('pointermove', function (e) { var p = ptrs[e.pointerId]; if (!p) return; e.preventDefault(); p.x = e.clientX; p.y = e.clientY; update(); });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (t) { ctl.addEventListener(t, function (e) { if (ptrs[e.pointerId]) { delete ptrs[e.pointerId]; update(); } }); });
    ctl.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    addEventListener('blur', releaseAll);
    document.addEventListener('visibilitychange', function () { if (document.hidden) releaseAll(); });
    function onTilt(e) {
      var ang = (screen.orientation && screen.orientation.angle) || window.orientation || 0, b = e.beta || 0, g = e.gamma || 0;
      var v = ang === 90 ? b : (ang === -90 || ang === 270) ? -b : g;
      if (zero === null) zero = v;
      tiltV = Math.max(-1, Math.min(1, (v - zero) / 24)); if (Math.abs(tiltV) < 0.06) tiltV = 0;
      if (mode === 'inclina') $('.tilt i').style.transform = 'translateX(' + (tiltV * 40) + 'vw) translateX(-50%)';
    }
    $('.ctr').addEventListener('pointerdown', function (e) { e.stopPropagation(); zero = null; buzz(10); });
    function setMode(m) {
      mode = m; store('xkpad-mode', m); MODES.forEach(function (x) { root.classList.toggle('m-' + x, x === m); }); $('.mode').textContent = MLAB[m]; zero = null; releaseAll();
    }
    $('.mode').onclick = function () {
      var next = MODES[(MODES.indexOf(mode) + 1) % MODES.length];
      if (next === 'inclina' && window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission === 'function')
        DeviceOrientationEvent.requestPermission().then(function (r) { setMode(r === 'granted' ? 'inclina' : 'tasti'); }).catch(function () { setMode('tasti'); });
      else setMode(next);
    };
    addEventListener('deviceorientation', onTilt);
    setMode(mode === 'inclina' && IOS ? 'tasti' : mode); // su iPhone l'inclinazione chiede il permesso: si riattiva col tasto

    // ---------- invio: canale veloce (binario) o, se manca, quello affidabile ----------
    var seq = 0, pkt = new Uint8Array(10);
    function sendInput() {
      S.s = mode === 'inclina' ? tiltV : mode === 'scorri' ? drag.v : (keys.l ? -1 : 0) + (keys.r ? 1 : 0);
      S.b = !!keys.b;
      if (!linked) return;
      if (fastOpen(fast)) {
        seq = (seq + 1) & 0xffff; var r = Math.min(65535, Math.round(rtt));
        pkt[0] = 1; pkt[1] = seq & 255; pkt[2] = seq >> 8; pkt[3] = Math.round(S.s * 100) & 255; pkt[4] = (S.b ? 1 : 0) | (S.h ? 2 : 0);
        pkt[5] = S.hc & 255; pkt[6] = S.ic & 255; pkt[7] = S.uc & 255; pkt[8] = r & 255; pkt[9] = r >> 8;
        try { fast.send(pkt); } catch (e) { }
        return;
      }
      if (conn && conn.open) {
        var msg = { t: 'i', s: +S.s.toFixed(2), b: S.b, h: S.h, hc: S.hc, ic: S.ic, uc: S.uc, q: Math.round(rtt) }, k = JSON.stringify(msg), t = now();
        if (k !== lastSent || t - lastT > 100) { try { conn.send(msg); lastSent = k; lastT = t; } catch (e) { } }
      }
    }
    setInterval(function () { if (ctlOn()) sendInput(); }, 16); // flusso costante in gara: niente pause della Wi-Fi

    // ---------- schermata del codice, QR, installazione ----------
    $('form.crow').onsubmit = function (e) { e.preventDefault(); var c = $('.cin').value.toUpperCase(); if (validCode(c)) { $('.cin').blur(); relinkN = 0; everLinked = false; connect(c); } else $('.err').textContent = 'Il codice ha 4 lettere (senza I e O).'; };
    $('.cin').addEventListener('input', function () {
      var v = this.value.toUpperCase().replace(/[^A-Z]/g, '').replace(/[IO]/g, '').slice(0, 4); if (v !== this.value) this.value = v;
      if (v.length === 4) $('form.crow').onsubmit({ preventDefault: function () { } });
    });
    $('.last').onclick = function () { var c = store('xkpad-last'); if (validCode(c)) { relinkN = 0; everLinked = false; connect(c); } };
    $('.chg').onclick = function () { everLinked = false; form(''); setTimeout(function () { $('.cin').focus(); }, 50); };
    var stream = null, scanT = 0;
    function stopScan() { clearTimeout(scanT); $('.qrv').classList.remove('xon'); if (stream) stream.getTracks().forEach(function (t) { t.stop(); }); stream = null; }
    if ('BarcodeDetector' in window && navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
      $('.scan').style.display = '';
      $('.scan').onclick = function () {
        var det; try { det = new window.BarcodeDetector({ formats: ['qr_code'] }); } catch (e) { $('.scan').style.display = 'none'; return; }
        navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' }, audio: false }).then(function (s) {
          stream = s; var v = $('.qrv video'); v.srcObject = s; v.play().catch(function () { }); $('.qrv').classList.add('xon');
          (function look() {
            if (!stream) return;
            det.detect(v).then(function (r) {
              var txt = r && r[0] && r[0].rawValue || '', m = txt.match(/[?&]pad=([A-Za-z]{4})/), c = m ? m[1].toUpperCase() : txt.trim().toUpperCase();
              if (validCode(c)) { stopScan(); buzz(20); relinkN = 0; everLinked = false; connect(c); } else scanT = setTimeout(look, 180);
            }).catch(function () { scanT = setTimeout(look, 300); });
          })();
        }).catch(function () { $('.err').textContent = 'Fotocamera non disponibile: scrivi il codice.'; });
      };
    }
    $('.qrx').onclick = stopScan;
    var bip = null;
    addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); bip = e; $('.inst-b').style.display = ''; });
    $('.inst-b').onclick = function () { if (!bip) return; bip.prompt(); bip.userChoice.then(function () { bip = null; $('.inst-b').style.display = 'none'; }).catch(function () { }); };
    if (!STANDALONE && IOS) $('.inst').innerHTML = 'Per averlo come app: tocca <b>Condividi</b> e poi <b>«Aggiungi alla schermata Home»</b>. La prossima volta si collega da solo all\'ultima TV.';
    else if (STANDALONE) $('.inst').textContent = 'L\'app ricorda l\'ultima TV e si ricollega da sola.';

    root.addEventListener('click', function () { goFull(); }, { once: true });
    window.__xkPad = { state: function () { return { linked: linked, fast: fastOpen(fast), rtt: Math.round(rtt), code: code, me: me, mode: mode, ctl: ctlOn(), relink: root.classList.contains('relink') }; } }; // per le prove
    var last = store('xkpad-last');
    if (code0) connect(code0);
    else if (validCode(last)) { everLinked = false; connect(last); } // l'app riapre l'ultima TV
    else form('');
  }
})();
