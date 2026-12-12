#!/usr/bin/env python3
"""Ricompone il gioco in un solo HTML: dist/index.html (+ dist/pad/index.html per i telefoni).
Uso: python3 tools/build.py            (controlla anche il limite di 25 MiB del sito)
"""
import re, os, json, base64, sys, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 25 * 1024 * 1024
def build():
    man = json.load(open(os.path.join(ROOT, 'src', 'manifest.json')))
    shell = open(os.path.join(ROOT, 'src', 'shell.html'), encoding='utf-8').read()
    def asset(m):
        p = m.group(1); return base64.b64encode(open(os.path.join(ROOT, 'assets', p), 'rb').read()).decode()
    for n, name in enumerate(man['scripts']):
        code = open(os.path.join(ROOT, 'src', 'scripts', name + '.js'), encoding='utf-8').read()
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
    peer = next(n for n in man['scripts'] if 'peerjs' in n); mp = next(n for n in man['scripts'] if 'multiplayer' in n)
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
<script>window.__XKPADPAGE=1;if('serviceWorker' in navigator&&/^https?:$/.test(location.protocol))addEventListener('load',function(){{navigator.serviceWorker.register('sw.js').catch(function(){{}})}});</script>
<script>{rd(peer)}</script>
<script>{rd(mp)}</script>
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
if __name__ == '__main__':
    h, m = build(); build_pad(h, m)
