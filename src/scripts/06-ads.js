/* ===== Pubblicità Google AdSense =====
   Lo stesso modulo è in Xhiro Kart (src/scripts/06-ads.js) e in Xhiro Mali (src/index.html): se lo cambi, cambialo in tutti e due.
   Spente finché ADS.accese è falso (va messo a true solo quando Google ha approvato il sito e il messaggio di consenso
   per l'Europa è pubblicato) e finché manca ADS.client. Poi si accendono solo sul sito (endribasha.com); con ?adtest anche prima.
   - XAD.brk(nome): pubblicità a schermo intero quando il giocatore lascia i risultati di una gara
     (H5 Games Ads, Ad Placement API, tipo 'next'). Decide Google se mostrarla; tra due passano almeno ADS.freq.
   - XAD.menu(schermata, altri, ordine): banner 320x50 nel menù, in basso (ordine dei posti da provare: r destra, l sinistra, c centro),
     ad almeno 36 px da pulsanti e comandi e 8 px dai testi della schermata (e dagli elementi del selettore "altri", fuori dalla schermata).
     Se non c'è posto, o se qualcosa lo copre, non compare e non viene chiesto a Google. Con il banner acceso <html> ha la classe xad-m.
   - Mentre la pubblicità copre lo schermo XAD.hold è vero e XAD.onHold(true/false) ferma il gioco e lo fa tacere.
   - XAD.privacy(): riapre la scelta sul consenso (cookie pubblicitari) del messaggio di Google.
   Spente anche sui televisori e sulle console (col telecomando si rischiano clic per sbaglio sugli annunci).
   URL: ?noads spente · ?adtest modalità di prova di Google · ?adsim pubblicità finte, per provare il gioco senza rete */
(function () {
  var ADS = { client: 'ca-pub-6049267091457261', menuSlot: '', freq: '45s', accese: false };
  // client: ID editore AdSense di Endri (pubblico: è anche in ads.txt) · menuSlot: data-ad-slot dell'unità display 320x50 · accese: vedi sopra
  var Q = new URLSearchParams(location.search), test = Q.has('adtest'), sim = Q.has('adsim');
  var tv = /SmartTV|SMART-TV|Tizen|Web0S|webOS|NetCast|BRAVIA|HbbTV|\bAFT[A-Z]|Android ?TV|GoogleTV|CrKey|Roku|VIDAA|Hisense|NETTV|PhilipsTV|Large Screen|AppleTV|Xbox|PlayStation|Nintendo/i.test(navigator.userAgent);
  var on = !Q.has('noads') && !tv && (sim || (!!ADS.client && (test || (ADS.accese && /(^|\.)endribasha\.com$/.test(location.hostname)))));
  var X = window.XAD = { on: on, banner: on && (sim || !!ADS.menuSlot), hold: false, onHold: null, label: 'Annunci pubblicitari', log: [] };   // Google ammette solo "Annunci pubblicitari" o "Link sponsorizzati"
  var loaded = false, ready = false, busy = false, snd = true, boxes = [], dog = 0;
  window.adsbygoogle = window.adsbygoogle || [];
  function push(o) { try { window.adsbygoogle.push(o); } catch (e) {} }
  if (typeof window.adBreak !== 'function') window.adBreak = window.adConfig = push;   // come nell'esempio di Google
  if (on) {
    var st = document.createElement('style');
    st.textContent = '.xad{position:fixed;z-index:30;display:none;line-height:0;pointer-events:auto}' +
      '.xad small{display:block;font:700 10px/12px system-ui,-apple-system,sans-serif;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.9);-webkit-text-stroke:0;letter-spacing:.06em;text-transform:uppercase;margin:0 0 2px 2px}' +
      '.xad ins,.xad .xad-sim{display:block;width:320px;height:50px}' +
      '.xad .xad-sim{box-sizing:border-box;border:2px dashed #fff;background:rgba(0,0,0,.4);color:#fff;font:700 13px/46px system-ui,sans-serif;text-align:center}' +
      '.xad-over{position:fixed;inset:0;z-index:2147483000;background:#202124;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;font:700 22px system-ui,sans-serif}' +
      '.xad-over button{font:700 16px system-ui,sans-serif;padding:10px 24px;border-radius:20px;border:0;background:#fff;color:#202124;cursor:pointer}';
    document.head.appendChild(st);
  }
  function hold(v) {
    if (X.hold === v) return;
    X.hold = v; X.log.push((v ? 'ferma ' : 'riparte ') + Math.round(performance.now()));
    clearTimeout(dog); if (v) dog = setTimeout(function () { hold(false); }, 120000);   // il gioco non resta mai fermo per sempre
    try { X.onHold && X.onHold(v); } catch (e) {}
  }
  X.load = function () {
    if (loaded || !on || sim) return;
    loaded = true;
    var s = document.createElement('script'); s.async = true; s.crossOrigin = 'anonymous';
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + encodeURIComponent(ADS.client);
    s.setAttribute('data-ad-frequency-hint', ADS.freq);
    if (test) s.setAttribute('data-adbreak-test', 'on');
    document.head.appendChild(s);
    window.adConfig({ preloadAdBreaks: 'on', sound: snd ? 'on' : 'off', onReady: function () { ready = true; } });
  };
  X.privacy = function () {   // riapre il messaggio del consenso di Google ("Impostazioni privacy e cookie"); senza, l'informativa del sito
    var f = window.googlefc;
    if (loaded && f && f.callbackQueue) f.callbackQueue.push(function () { f.showRevocationMessage(); });
    else open('https://endribasha.com/privacy/', '_blank', 'noopener');
  };
  X.sound = function (v) { snd = !!v; if (loaded) window.adConfig({ sound: snd ? 'on' : 'off' }); };
  X.brk = function (name) {
    if (!on || busy || X.hold) return;
    X.log.push('pausa ' + name);
    if (sim) return fake(name);
    X.load();
    if (!ready) return;   // finché Google non è pronto non si chiede niente: nessuna pubblicità in ritardo, a gara già partita
    busy = true;
    window.adBreak({ type: 'next', name: name,
      beforeAd: function () { hold(true); },
      afterAd: function () { hold(false); },
      adBreakDone: function (i) { busy = false; hold(false); X.log.push('fine ' + (i && i.breakStatus)); } });
  };
  function fake(name) {   // ?adsim: come una vera, ma finta e senza rete (si chiude da sola dopo 4 s)
    busy = true;
    setTimeout(function () {
      hold(true);
      var o = document.createElement('div'); o.className = 'xad-over';
      o.innerHTML = '<div>PUBBLICITÀ DI PROVA</div><div style="font-size:15px;opacity:.7">' + name + '</div><button type="button">Chiudi</button>';
      document.body.appendChild(o);
      var end = function () { if (!o.parentNode) return; o.remove(); hold(false); busy = false; X.log.push('fine viewed'); };
      o.querySelector('button').onclick = end; setTimeout(end, 4000);
    }, 120);
  }
  X.menu = function (scr, extra, order) {
    if (!on || !scr) return;
    X.load();
    if (!X.banner) return;
    document.documentElement.classList.add('xad-m');   // il gioco può fare spazio al banner (CSS .xad-m ...)
    var box = scr.querySelector('.xad');
    if (!box) {
      box = document.createElement('div'); box.className = 'xad';
      box.innerHTML = '<small>' + X.label + '</small>' + (sim ? '<div class="xad-sim">banner 320×50</div>' :
        '<ins class="adsbygoogle" style="display:inline-block;width:320px;height:50px" data-ad-client="' + ADS.client +
        '" data-ad-slot="' + ADS.menuSlot + '"' + (test ? ' data-adtest="on"' : '') + '></ins>');
      box.xs = scr; box.xa = extra || ''; box.xo = order || 'rlc';
      scr.appendChild(box); boxes.push(box);
    }
    clearTimeout(box.xt); box.xt = setTimeout(function () { fit(box, 0); }, 400);   // dopo le dissolvenze
  };
  function vis(e) {
    if (e.checkVisibility) return e.checkVisibility({ opacityProperty: true, visibilityProperty: true });
    var s = getComputedStyle(e); return s.display !== 'none' && s.visibility !== 'hidden' && s.opacity !== '0';
  }
  var HARD = 'button,a,input,select,textarea,img,svg,canvas,video,[role=button],[onclick],[tabindex]';
  function obstacles(box) {   // [rettangolo, distanza minima]: 36 px dai comandi (niente clic per sbaglio), 8 px dai testi
    var out = [], rg = document.createRange(), n,
      tw = document.createTreeWalker(box.xs, 5, { acceptNode: function (x) { return x === box ? 2 : 1; } });
    while ((n = tw.nextNode())) {
      if (n.nodeType === 1) { if (n.matches(HARD) && vis(n)) out.push([n.getBoundingClientRect(), 36]); }
      else if (/\S/.test(n.data) && n.parentElement && vis(n.parentElement)) {
        rg.selectNodeContents(n); [].forEach.call(rg.getClientRects(), function (r) { out.push([r, 8]); });
      }
    }
    if (box.xa) [].forEach.call(document.querySelectorAll(box.xa), function (e) { if (!box.contains(e) && vis(e)) out.push([e.getBoundingClientRect(), 36]); });
    var W = innerWidth, H = innerHeight;
    return out.filter(function (o) { var r = o[0]; return r.width > 1 && r.height > 1 && r.bottom > 0 && r.right > 0 && r.top < H && r.left < W; });
  }
  function fit(box, k) {
    var cs = getComputedStyle(box.xs);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;
    if (+cs.opacity < 0.99 && k < 15) { box.xt = setTimeout(function () { fit(box, k + 1); }, 150); return; }   // la schermata sta ancora comparendo
    box.style.display = 'block';
    var W = innerWidth, H = innerHeight, bw = box.offsetWidth, bh = box.offsetHeight, m = 12, y = H - bh - m;
    var xs = { c: (W - bw) / 2, r: W - bw - m, l: m }, obs = obstacles(box);
    for (var i = 0; i < box.xo.length; i++) {
      var x = xs[box.xo[i]];
      if (x === undefined || x < m - 1) continue;
      var free = obs.every(function (o) { var r = o[0], c = o[1]; return r.right <= x - c || r.left >= x + bw + c || r.bottom <= y - c || r.top >= y + bh + c; });
      if (!free) continue;
      box.style.left = Math.round(x) + 'px'; box.style.top = Math.round(y) + 'px';
      var top = document.elementFromPoint(x + bw / 2, y + bh / 2);
      if (!top || !box.contains(top)) {   // coperto (es. "gira il telefono"): niente annuncio nascosto, si riprova dopo
        box.style.display = 'none'; X.log.push('banner coperto');
        if (k < 30) box.xt = setTimeout(function () { fit(box, k + 1); }, 1500);
        return;
      }
      X.log.push('banner ' + box.xo[i]);
      if (!box.xr && !sim) { box.xr = 1; push({}); }
      return;
    }
    box.style.display = 'none'; X.log.push('banner nascosto');
  }
  addEventListener('resize', function () { boxes.forEach(function (b) { clearTimeout(b.xt); b.xt = setTimeout(function () { fit(b, 0); }, 250); }); });
})();
