/* Solo online (13/12/2026): il gioco si apre solo da endribasha.com (in prova anche da localhost, 127.0.0.1 e nei test automatici).
   Una copia salvata sul computer (file://) o messa su un altro sito mostra solo il collegamento al gioco sul sito, dove ci sono le pubblicità.
   Stesso testo in xhiro-kart/src/scripts/05-sw.js e in xhiro-mali/src/index.html: se lo cambi, cambialo in tutti e due. */
(function () {
  if (window.__XKPADPAGE) return;
  var h = location.hostname, NAME = 'Xhiro Kart', URL_ = 'https://endribasha.com/giochi/xhirokart/';
  if (/(^|\.)endribasha\.com$/.test(h) || h === 'localhost' || h === '127.0.0.1' || navigator.webdriver) return;
  window.__xhiroCopia = true;
  function block() {
    var d = document.createElement('div'); d.id = 'xhiroCopia';
    d.setAttribute('style', 'position:fixed;inset:0;z-index:2147483647;display:grid;place-items:center;background:#141833;color:#fff;font-family:Fredoka,system-ui,sans-serif;text-align:center;padding:24px');
    d.innerHTML = '<div style="max-width:460px"><div style="font:400 clamp(30px,8vmin,54px)/1.05 \'Luckiest Guy\',Impact,sans-serif;color:#ffc93c">' + NAME + '</div>' +
      '<p style="font-size:19px;line-height:1.4;margin:14px 0 20px">Il gioco si gioca online, gratis, sul sito.</p>' +
      '<a href="' + URL_ + '" style="display:inline-block;font:700 20px Fredoka,system-ui,sans-serif;background:#ffc93c;color:#1a1a1a;border-radius:999px;padding:14px 28px;text-decoration:none">Apri il gioco</a></div>';
    document.body.appendChild(d);
  }
  ['keydown', 'keyup', 'pointerdown', 'touchstart'].forEach(function (t) { addEventListener(t, function (e) { if (!(e.target && e.target.closest && e.target.closest('#xhiroCopia a'))) { e.stopImmediatePropagation(); if (t === 'keydown') e.preventDefault(); } }, true); });
  if (document.body) block(); else addEventListener('DOMContentLoaded', block);
})();
/* App installabile (12/12/2026): service worker, tasto "Installa l'app" e schermata ?installa.
   Lo stesso codice gira nel gioco (Xhiro Kart) e nella pagina del telefono-joystick (Xhiro Pad):
   il nome dell'app viene da <meta name="apple-mobile-web-app-title">. */
(function () {
  if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () { }); });
  var QS = new URLSearchParams(location.search), bip = null;
  var NAME = (document.querySelector('meta[name="apple-mobile-web-app-title"]') || {}).content || 'Xhiro Kart';
  var ICON = (document.querySelector('link[rel="apple-touch-icon"]') || {}).href || 'icon-192.png';
  var STANDALONE = (matchMedia && (matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches)) || navigator.standalone === true;
  var IOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var MOBILE = IOS || /Android/i.test(navigator.userAgent);
  var GAME = !window.__XKPADPAGE;
  function el(t, c, h) { var e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; }
  var css = el('style', null, '#xkInst{position:fixed;inset:0;z-index:99999;display:grid;place-items:center;background:#0b0d1fe6;font-family:Fredoka,system-ui,sans-serif;color:#fff;padding:16px}' +
    '#xkInst .xkc{color:#fff;max-width:440px;width:100%;background:#1d2146;border-radius:26px;padding:22px 20px;text-align:center;box-shadow:0 12px 40px #0008}' +
    '#xkInst *{box-sizing:border-box}#xkInst img{display:block;margin:0 auto;width:96px;height:96px;border-radius:22px;box-shadow:0 6px 18px #0007}' +
    '#xkInst h2{text-align:center;font:400 28px/1.1 "Luckiest Guy",Fredoka,sans-serif;color:#ffc93c;margin:12px 0 6px;letter-spacing:.02em}' +
    '#xkInst p{color:#fff;text-align:inherit;margin:6px 0;font-size:17px;line-height:1.35;opacity:.92}' +
    '#xkInst button{font:600 19px Fredoka,system-ui,sans-serif;border:0;border-radius:16px;padding:14px 18px;margin-top:12px;width:100%;cursor:pointer}' +
    '#xkInst .xkgo{background:#ffc93c;color:#1b1b1d}#xkInst .xkno{background:transparent;color:#fff9;font-size:16px;margin-top:4px}' +
    '#xkInst .xki{background:#ffffff12;border-radius:14px;padding:10px 12px;margin-top:10px;text-align:left}');
  function hint() {
    if (IOS) return '<div class="xki"><p>1. Tocca <b>Condividi</b> <span style="font-size:20px">⬆︎</span> in basso in Safari.</p><p>2. Scegli <b>Aggiungi alla schermata Home</b>.</p><p>3. Apri <b>' + NAME + '</b> dalla sua icona.</p></div>';
    return '<div class="xki"><p>Apri il menu <b>⋮</b> del browser e scegli <b>Installa app</b> (o <b>Aggiungi a schermata Home</b>).</p></div>';
  }
  var box = null;
  function show() {
    if (box) return;
    document.head.appendChild(css);
    box = el('div'); box.id = 'xkInst';
    box.innerHTML = '<div class="xkc"><img alt="" src="' + ICON + '"><h2>' + NAME + '</h2>' +
      '<p>' + (GAME ? 'Il gioco completo sul telefono: si apre dalla sua icona, a schermo intero.' : 'Il joystick per giocare a Xhiro Kart sulla TV: si apre dalla sua icona, a schermo intero.') + '</p>' +
      '<div class="xkh"></div><button class="xkgo" type="button">Installa</button><button class="xkno" type="button">Continua senza installare</button></div>';
    document.body.appendChild(box);
    var go = box.querySelector('.xkgo'), how = box.querySelector('.xkh');
    function refresh() {
      if (STANDALONE) { how.innerHTML = '<p>✅ Sei già nell\'app.</p>'; go.style.display = 'none'; return; }
      if (bip) { how.innerHTML = ''; go.style.display = ''; return; }
      go.style.display = 'none'; how.innerHTML = hint();
    }
    refresh(); box._refresh = refresh;
    if (!bip && !IOS) setTimeout(refresh, 2500);
    go.onclick = function () { if (!bip) return; bip.prompt(); bip.userChoice.then(function (r) { if (r && r.outcome === 'accepted') done(); }).catch(function () { }); bip = null; };
    box.querySelector('.xkno').onclick = close;
  }
  function close() { if (box) { box.remove(); box = null; } }
  function done() { if (!box) return; box.querySelector('.xkh').innerHTML = '<p>✅ Installata! La trovi sulla schermata Home con l\'icona di ' + NAME + '.</p>'; box.querySelector('.xkgo').style.display = 'none'; box.querySelector('.xkno').textContent = 'Chiudi'; }
  addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); bip = e; if (box && box._refresh) box._refresh(); btn(); });
  addEventListener('appinstalled', function () { bip = null; done(); var b = document.getElementById('xkInstBtn'); if (b) b.remove(); });
  // nel menu del gioco: tasto "📲 Installa l'app" (accanto a "Gioca in TV") sui telefoni o quando il browser lo permette
  function btn() {
    if (!GAME || STANDALONE || document.getElementById('xkInstBtn')) return;
    if (!bip && !(IOS && MOBILE)) return;
    var ref = document.getElementById('mpTvBtn') || document.getElementById('bTT');
    if (!ref) { setTimeout(btn, 800); return; }
    var b = el('button', ref.className, '📲 <span>Installa l\'app</span>'); b.id = 'xkInstBtn'; b.type = 'button';
    b.onclick = show; ref.parentNode.insertBefore(b, ref.nextSibling);
  }
  // Donazione libera con PayPal (tasto nel menu del gioco, accanto a "Gioca in TV")
  var PAYPAL = 'https://paypal.me/endribasha';
  function dona() {
    window.__xkT && window.__xkT('ev', { name: 'dona_apri' });
    var d = document.getElementById('xkDona'); if (d) d.remove();
    d = el('div', null, '<div class="xdc"><div class="xdh">❤️</div><h2>Sostieni Xhiro Kart</h2><p>Manda quanti soldi vuoi per sostenere il gioco.</p>' +
      '<p class="xds">Il gioco resta gratis per tutti: ogni aiuto serve per nuove piste e nuovi piloti.</p>' +
      '<a class="xdgo" href="' + PAYPAL + '" target="_blank" rel="noopener">Dona con PayPal</a><button class="xdno" type="button">Chiudi</button></div>');
    d.id = 'xkDona';
    d.onclick = function (e) { if (e.target === d || e.target.className === 'xdno') d.remove(); if (e.target.className === 'xdgo') { window.__xkT && window.__xkT('ev', { name: 'dona_paypal' }); setTimeout(function () { d.remove(); }, 300); } };
    document.body.appendChild(d);
  }
  function donaBtn() {
    if (!GAME || document.getElementById('xkDonaBtn')) return;
    var ref = document.getElementById('mpTvBtn') || document.getElementById('bTT');
    if (!ref) { setTimeout(donaBtn, 800); return; }
    var b = el('button', ref.className, '❤️ <span>Sostieni il gioco</span>'); b.id = 'xkDonaBtn'; b.type = 'button';
    b.onclick = dona; ref.parentNode.appendChild(b);
  }
  document.head.appendChild(el('style', null, '#xkDona{position:fixed;inset:0;z-index:99999;display:grid;place-items:center;background:#0b0d1fe6;font-family:Fredoka,system-ui,sans-serif;padding:16px}' +
    '#xkDona .xdc{color:#fff;max-width:420px;width:100%;background:#1d2146;border-radius:26px;padding:22px 20px;text-align:center;box-shadow:0 12px 40px #0008;box-sizing:border-box}' +
    '#xkDona .xdh{font-size:48px;line-height:1}#xkDona h2{font:400 28px/1.1 "Luckiest Guy",Fredoka,sans-serif;color:#ffc93c;margin:10px 0 6px;letter-spacing:.02em}' +
    '#xkDona p{color:#fff;margin:6px 0;font-size:18px;line-height:1.35}#xkDona .xds{font-size:15px;opacity:.75}' +
    '#xkDona .xdgo,#xkDona .xdno{display:block;box-sizing:border-box;font:600 19px Fredoka,system-ui,sans-serif;border:0;border-radius:16px;padding:14px 18px;margin-top:14px;width:100%;cursor:pointer;text-decoration:none}' +
    '#xkDona .xdc{max-height:100%;overflow:auto}@media(max-height:500px){#xkDona .xdh{display:none}#xkDona h2{margin-top:0}#xkDona p{font-size:15px;margin:4px 0}#xkDona .xdgo{padding:10px;margin-top:8px}#xkDona .xdc{padding:14px 18px}}' +
    '#xkDona .xdrow{display:flex;gap:8px;margin-top:6px}#xkDona input{flex:1;min-width:0;font:600 17px Fredoka,system-ui,sans-serif;padding:10px 12px;border-radius:14px;border:0;text-transform:uppercase}' +
    '#xkDona .xdok{font:600 17px Fredoka,system-ui,sans-serif;border:0;border-radius:14px;padding:10px 16px;background:#5DD39E;color:#1b1b1d;cursor:pointer}#xkDona .xdmsg{min-height:1.2em;color:#ffc93c}' +
    '#xkDona .xdgo{background:#ffc93c;color:#1b1b1d}#xkDona .xdno{background:transparent;color:#fff9;font-size:16px;margin-top:4px}'));
  window.__xkDona = dona;
  // Pilota a pagamento: donazione di 1 € e codice ricevuto per email (controllato dal sito con XK.redeem)
  window.__xkUnlock = function (name, id, done) {
    var d = document.getElementById('xkDona'); if (d) d.remove();
    d = el('div', null, '<div class="xdc"><div class="xdh">🔓</div><h2></h2>' +
      '<p>Per sbloccarlo dona 1 € con PayPal: nella nota scrivi il nome del pilota. Ti mando un codice per email.</p>' +
      '<a class="xdgo" href="' + XK.PAYPAL + '" target="_blank" rel="noopener">Dona 1 € con PayPal</a>' +
      '<p class="xds">Hai già il codice?</p><div class="xdrow"><input id="xdCode" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="XK-T-ABCD-EFGH"><button class="xdok" type="button">Sblocca</button></div>' +
      '<p class="xdmsg" aria-live="polite"></p><button class="xdno" type="button">Chiudi</button></div>');
    d.id = 'xkDona'; d.querySelector('h2').textContent = name;
    var inp = d.querySelector('#xdCode'), ok = d.querySelector('.xdok'), msg = d.querySelector('.xdmsg');
    function go() {
      var v = inp.value.trim(); if (!v) { inp.focus(); return; }
      ok.disabled = true; msg.textContent = 'Controllo…';
      XK.redeem(v).then(function (r) {
        ok.disabled = false;
        if (r.ok) { msg.textContent = 'Sbloccato! Buona gara.'; setTimeout(function () { d.remove(); done && done(); }, 900); }
        else msg.textContent = r.error || 'Codice non valido';
      });
    }
    ok.onclick = go;
    inp.addEventListener('keydown', function (e) { e.stopPropagation(); if (e.key === 'Enter') go(); });
    inp.addEventListener('keyup', function (e) { e.stopPropagation(); });
    d.onclick = function (e) { if (e.target === d || e.target.className === 'xdno') d.remove(); if (e.target.className === 'xdgo') XK.ev('dona1_' + id); };
    document.body.appendChild(d); XK.ev('sblocca_apri_' + id);
  };
  window.__xkInstall = { show: show, can: function () { return !!bip; } };
  function start() { btn(); donaBtn(); if (QS.has('installa') && !STANDALONE) show(); }
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', start) : start();
})();

/* Statistiche anonime (12/12/2026): solo sul sito (https), mai nei test automatici né dal file aperto in locale.
   Manda a /api/xk del sito: visita, gare iniziate/finite (dal gioco con window.__xkT), tempo attivo, eventi XK.ev.
   Niente cookie e niente identificativi che restano: "sid" vive solo finché la pagina è aperta.
   Il solo dato salvato nel browser è "xhiro-seen" (già visto il gioco: conta chi torna). */
(function () {
  var ON = (location.protocol === 'https:' || location.hostname === 'localhost') && !navigator.webdriver && !/[?&](bot|mptest|nostat)/.test(location.search);
  var sid = Math.random().toString(36).slice(2, 10) + Date.now().toString(36).slice(-6), secs = 0, sent = 0;
  function send(type, d) {
    if (!ON) return;
    d = d || {}; d.sid = sid; d.type = type;
    try { var b = JSON.stringify(d); if (!(navigator.sendBeacon && navigator.sendBeacon('/api/xk', b))) fetch('/api/xk', { method: 'POST', body: b, keepalive: true }).catch(function () { }); } catch (e) { }
  }
  window.__xkT = send;
  if (!ON) return;
  var ua = navigator.userAgent, qs = new URLSearchParams(location.search);
  var tv = /SmartTV|SMART-TV|Tizen|Web0S|webOS|NetCast|BRAVIA|HbbTV|\bAFT[A-Z]|Android ?TV|GoogleTV|CrKey|VIDAA|Hisense|NETTV|PhilipsTV|Large Screen|AppleTV/i.test(ua);
  var ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var touch = matchMedia && matchMedia('(pointer:coarse)').matches, small = Math.min(screen.width, screen.height) < 600;
  var dev = tv ? 'tv' : touch ? (small ? 'telefono' : 'tablet') : 'pc';
  var os = ios ? 'iOS' : /Android/i.test(ua) ? 'Android' : /Windows/i.test(ua) ? 'Windows' : /Mac OS/i.test(ua) ? 'Mac' : /CrOS/i.test(ua) ? 'ChromeOS' : /Linux/i.test(ua) ? 'Linux' : 'altro';
  var src = qs.get('utm_source') || (/Instagram/i.test(ua) ? 'instagram-app' : /FBAN|FBAV|FB_IAB/i.test(ua) ? 'facebook-app' : /musical_ly|Bytedance|TikTok/i.test(ua) ? 'tiktok-app' : '');
  if (!src) { try { var r = document.referrer && new URL(document.referrer).hostname.replace(/^www\.|^l\.|^lm\.|^m\./, ''); src = r && r !== location.hostname ? r : 'diretto'; } catch (e) { src = 'diretto'; } }
  var seen = false; try { seen = !!localStorage.getItem('xhiro-seen'); localStorage.setItem('xhiro-seen', '1'); } catch (e) { }
  var standalone = (matchMedia && (matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches)) || navigator.standalone === true;
  var lang = ''; try { lang = localStorage.getItem('xhiro-lang') || ''; } catch (e) { }
  send('visit', { app: window.__XKPADPAGE ? 'pad' : 'game', dev: dev, os: os, src: src, camp: qs.get('utm_campaign') || '', ret: seen, inst: standalone, hr: new Date().getHours(), lang: (lang.replace(/"/g, '') || navigator.language || '').slice(0, 5) });
  // tempo attivo: conta solo con la pagina visibile; aggiorna ogni 2 minuti e quando la pagina si nasconde
  setInterval(function () { if (document.visibilityState === 'visible') { secs += 5; if (secs - sent >= 120) ping(); } }, 5000);
  function ping() { if (secs > sent) { sent = secs; send('ping', { secs: secs }); } }
  addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') ping(); });
  addEventListener('pagehide', ping);
})();
