#!/usr/bin/env python3
"""Ricompone il gioco in un solo HTML: dist/index.html (+ dist/pad/index.html per i telefoni).
Uso: python3 tools/build.py            (controlla anche il limite di 25 MiB del sito)
"""
import re, os, json, base64, sys, shutil, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 25 * 1024 * 1024
KART = os.path.join(ROOT, 'assets', '04-game', 'karts')
def kart_ids():  # i piloti del gioco (ZB in 04-game.js); gli altri .glb della cartella sono pezzi delle piste e restano nella pagina
    code = open(os.path.join(ROOT, 'src', 'scripts', '04-game.js'), encoding='utf-8').read(); i = code.index('var ZB = [')
    return re.findall(r'\{ id: "([a-z]+)", name: "[^"]*", profile:', code[i:code.index('IY = ZB.map', i)])
def kart_sigla(i): return hashlib.sha1(open(os.path.join(KART, i + '.glb'), 'rb').read()).hexdigest()[:8]
def build():
    man = json.load(open(os.path.join(ROOT, 'src', 'manifest.json')))
    shell = open(os.path.join(ROOT, 'src', 'shell.html'), encoding='utf-8').read()
    def asset(m):
        p = m.group(1); return base64.b64encode(open(os.path.join(ROOT, 'assets', p), 'rb').read()).decode()
    for n, name in enumerate(man['scripts']):
        code = open(os.path.join(ROOT, 'src', 'scripts', name + '.js'), encoding='utf-8').read()
        if '/*XK_SCELTA*/' in code:  # ritratti illustrati (tools/scelta.py): entrano solo i file che ci sono
            d = os.path.join(ROOT, 'assets', '04-game', 'scelta')
            ids = sorted(f[:-5] for f in os.listdir(d) if f.endswith('.webp')) if os.path.isdir(d) else []
            code = code.replace('/*XK_SCELTA*/', ', '.join(f'{i}: "data:image/webp;base64,__ASSET__04-game/scelta/{i}.webp__"' for i in ids))
            senza = [i for i in kart_ids() if i not in ids]
            if senza: print('ERRORE: manca il ritratto illustrato di', ', '.join(senza), '(tools/scelta.py)'); sys.exit(1)  # il menu usa solo questi
        if '/*XK_KART*/' in code:  # kart dei piloti: file a parte in dist/kart/, nel codice solo la sigla (cambia quando cambia il file)
            code = code.replace('/*XK_KART*/', ', '.join(f'{i}: "{kart_sigla(i)}"' for i in kart_ids()))
        if '/*XK_GIRI*/{}' in code:  # canzoni di gara (tools/musica.py): punti del giro + sigla del file, che resta a parte in dist/musica/
            m = os.path.join(ROOT, 'assets', 'musica'); g = {k: v for k, v in json.load(open(os.path.join(m, 'giri.json'))).items() if os.path.exists(os.path.join(m, k + '.mp3'))}
            if len(g) < 3: print('ATTENZIONE: mancano le canzoni in assets/musica/ (non sono nel repository pubblico: scaricale dal sito, musica/<id>.mp3, o rifalle con tools/musica.py)')
            code = code.replace('/*XK_GIRI*/{}', json.dumps({k: v + [hashlib.sha1(open(os.path.join(m, k + '.mp3'), 'rb').read()).hexdigest()[:8]] for k, v in g.items()}))
        code = re.sub(r'__ASSET__([A-Za-z0-9_./-]+?)__', asset, code)
        shell = shell.replace(f'<!--SCRIPT:{n}-->', code, 1)
    os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
    out = os.path.join(ROOT, 'dist', 'index.html'); open(out, 'w', encoding='utf-8').write(shell)
    size = os.path.getsize(out)
    print(f'dist/index.html  {size/1048576:.2f} MiB  (limite sito 25 MiB, margine {(LIMIT-size)/1024:.0f} KiB)')
    if size > LIMIT: print('ATTENZIONE: oltre il limite di Cloudflare: il sito non lo accetta'); sys.exit(1)
    return shell, man
PAD_MANIFEST = {
    "name": "Xhiro Kart · joystick", "short_name": "Xhiro Pad",
    "description": "Il telefono diventa il joystick di Xhiro Kart sulla TV.",
    "id": "./", "start_url": "./", "scope": "./", "lang": "it",
    "display": "fullscreen", "display_override": ["fullscreen", "standalone"], "orientation": "landscape",
    "background_color": "#141833", "theme_color": "#141833",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
              {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
# service worker dell'app joystick: prima la rete (si aggiorna sempre da sola), la copia salvata solo senza rete
PAD_SW = """// Xhiro Pad: prima la rete, la copia salvata solo se manca la rete. Generato da tools/build.py
var C = 'xkpad-%s';
self.addEventListener('install', function (e) { e.waitUntil(caches.open(C).then(function (c) { return c.addAll(['./', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png']); }).then(function () { return self.skipWaiting(); })); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k !== C; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('fetch', function (e) {
  var r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(fetch(r).then(function (res) {
    if (res.ok && r.mode === 'navigate') { var cp = res.clone(); caches.open(C).then(function (c) { c.put('./', cp); }); }
    return res;
  }).catch(function () { return caches.match(r, { ignoreSearch: true }).then(function (m) { return m || caches.match('./'); }); }));
});
"""
def build_pad(shell_html, man):
    # app leggera per i telefoni-joystick (Xhiro Pad, installabile): solo font, PeerJS e il modulo multiplayer (~200 KB)
    ff = '\n'.join(re.findall(r'@font-face\s*{[^}]*}', shell_html))
    rd = lambda n: re.sub(r'__ASSET__([A-Za-z0-9_./-]+?)__', lambda m: base64.b64encode(open(os.path.join(ROOT, 'assets', m.group(1)), 'rb').read()).decode(),
                          open(os.path.join(ROOT, 'src', 'scripts', n + '.js'), encoding='utf-8').read())
    peer = next(n for n in man['scripts'] if 'peerjs' in n); mp = next(n for n in man['scripts'] if 'multiplayer' in n); sw = next(n for n in man['scripts'] if n.endswith('-sw'))
    html = f'''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">
<meta name="theme-color" content="#141833"><meta name="robots" content="noindex">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Xhiro Pad">
<title>Xhiro Kart · joystick</title>
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<style>{ff}
html,body{{margin:0;height:100%;background:#141833;color:#fff;font-family:Fredoka,system-ui,sans-serif}}</style>
</head><body>
<script>window.__XKPADPAGE=1;</script>
<script>{rd(peer)}</script>
<script>{rd(mp)}</script>
<script>{rd(sw)}</script>
</body></html>'''
    out = os.path.join(ROOT, 'dist', 'pad'); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)
    json.dump(PAD_MANIFEST, open(os.path.join(out, 'manifest.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    import hashlib
    ver = hashlib.sha1(html.encode()).hexdigest()[:8]  # cambia a ogni versione della pagina: la cache vecchia si butta
    open(os.path.join(out, 'sw.js'), 'w', encoding='utf-8').write(PAD_SW % ver)
    for f in sorted(os.listdir(os.path.join(ROOT, 'assets', 'pad'))):
        if f.endswith('.png'): shutil.copyfile(os.path.join(ROOT, 'assets', 'pad', f), os.path.join(out, f))
    print(f'dist/pad/index.html  {len(html.encode())/1024:.0f} KiB  (+ manifest.webmanifest, sw.js, icone: pubblicare tutta la cartella pad/)')
GAME_MANIFEST = {
    "name": "Xhiro Kart", "short_name": "Xhiro Kart",
    "description": "Kart racing con gli eroi albanesi, nelle città dell'Albania e del Kosovo. Si gioca anche in TV con i telefoni come joystick.",
    "id": "./", "start_url": "./", "scope": "./", "lang": "it",
    "display": "fullscreen", "display_override": ["fullscreen", "standalone"], "orientation": "landscape",
    "background_color": "#141833", "theme_color": "#e41e20",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
              {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
# service worker del gioco (13/12/2026): solo online. La pagina non si salva più: senza rete compare un avviso,
# così si gioca sempre dal sito (con le pubblicità). Restano salvate solo le icone. Non tocca pad/ (ha il suo service worker).
GAME_SW = """// Xhiro Kart: solo online; senza rete un avviso. Generato da tools/build.py
var C = 'xhirokart-%s';
var OFF = '<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Xhiro Kart</title></head>' +
  '<body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#141833;color:#fff;font-family:system-ui,sans-serif;text-align:center;padding:24px">' +
  '<div><h1 style="color:#ffc93c;margin:0 0 10px">Xhiro Kart</h1><p style="font-size:19px">Serve la connessione a internet per giocare.</p>' +
  '<button onclick="location.reload()" style="font:700 19px system-ui,sans-serif;background:#ffc93c;color:#1a1a1a;border:0;border-radius:999px;padding:14px 28px;margin-top:10px">Riprova</button></div></body></html>';
self.addEventListener('install', function (e) { e.waitUntil(caches.open(C).then(function (c) { return c.addAll(['manifest.json', 'icon-192.png', 'icon-512.png']); }).then(function () { return self.skipWaiting(); })); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k !== C && k.indexOf('xhirokart-') === 0; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('fetch', function (e) {
  var r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin || u.pathname.indexOf('/pad/') >= 0 || u.pathname.indexOf('/scarica/') >= 0) return;
  if (r.mode === 'navigate') { e.respondWith(fetch(r).catch(function () { return new Response(OFF, { headers: { 'Content-Type': 'text/html; charset=utf-8' } }); })); return; }
  e.respondWith(fetch(r).catch(function () { return caches.match(r, { ignoreSearch: true }); }));
});
"""
def build_app_files(shell_html):
    import hashlib
    out = os.path.join(ROOT, 'dist')
    json.dump(GAME_MANIFEST, open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(out, 'sw.js'), 'w', encoding='utf-8').write(GAME_SW % hashlib.sha1(shell_html.encode()).hexdigest()[:8])
    for f in ['icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png']:
        shutil.copyfile(os.path.join(ROOT, 'assets', 'app', f), os.path.join(out, f))
    os.makedirs(os.path.join(out, 'musica'), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(ROOT, 'assets', 'musica'))):
        if f.endswith('.mp3'): shutil.copyfile(os.path.join(ROOT, 'assets', 'musica', f), os.path.join(out, 'musica', f))
    # kart dei piloti: scaricati dal gioco quando servono
    d = os.path.join(out, 'kart'); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i in kart_ids(): shutil.copyfile(os.path.join(KART, i + '.glb'), os.path.join(d, i + '.glb'))
    print(f'dist/kart/  {len(os.listdir(d))} kart, {sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d))/1048576:.2f} MiB')
    # pagina "Scarica": le due app con la loro icona
    ff = re.search(r"@font-face\s*\{font-family:'Luckiest Guy'[^}]*\}", shell_html).group(0)
    ff += '\n' + '\n'.join(m for m in re.findall(r"@font-face\s*\{font-family:'Fredoka'[^}]*\}", shell_html)[:1])
    page = open(os.path.join(ROOT, 'src', 'scarica.html'), encoding='utf-8').read().replace('/*FONTS*/', ff)
    os.makedirs(os.path.join(out, 'scarica'), exist_ok=True)
    open(os.path.join(out, 'scarica', 'index.html'), 'w', encoding='utf-8').write(page)
    print('dist/: manifest.json, sw.js, icone · dist/scarica/index.html', f'{len(page.encode())/1024:.0f} KiB')
if __name__ == '__main__':
    h, m = build(); build_app_files(h); build_pad(h, m)
    print('Pubblicare: index.html, manifest.json, sw.js, le 4 icone, e le cartelle kart/, pad/, scarica/ e musica/ intere (senza kart/ il gioco non parte).')
