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
    var b = el('button', ref.className, '📲 Installa l\'app'); b.id = 'xkInstBtn'; b.type = 'button';
    b.onclick = show; ref.parentNode.insertBefore(b, ref.nextSibling);
  }
  window.__xkInstall = { show: show, can: function () { return !!bip; } };
  function start() { btn(); if (QS.has('installa') && !STANDALONE) show(); }
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', start) : start();
})();
