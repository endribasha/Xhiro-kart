#!/usr/bin/env python3
"""Ricompone il gioco in un solo HTML: dist/index.html (+ dist/pad/index.html per i telefoni).
Uso: python3 tools/build.py            (controlla anche il limite di 25 MiB del sito)
"""
import re, os, json, base64, sys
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
def build_pad(shell_html, man):
    # pagina leggera per i telefoni-joystick: solo font, PeerJS e il modulo multiplayer (~200 KB)
    ff = '\n'.join(re.findall(r'@font-face\s*{[^}]*}', shell_html))
    rd = lambda n: re.sub(r'__ASSET__([A-Za-z0-9_./-]+?)__', lambda m: base64.b64encode(open(os.path.join(ROOT, 'assets', m.group(1)), 'rb').read()).decode(),
                          open(os.path.join(ROOT, 'src', 'scripts', n + '.js'), encoding='utf-8').read())
    peer = next(n for n in man['scripts'] if 'peerjs' in n); mp = next(n for n in man['scripts'] if 'multiplayer' in n)
    html = f'''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">
<meta name="theme-color" content="#141833"><meta name="robots" content="noindex">
<title>Xhiro Kart · joystick</title>
<link rel="icon" href="../icon-192.png">
<style>{ff}
html,body{{margin:0;height:100%;background:#141833;color:#fff;font-family:Fredoka,system-ui,sans-serif}}</style>
</head><body>
<script>{rd(peer)}</script>
<script>{rd(mp)}</script>
</body></html>'''
    os.makedirs(os.path.join(ROOT, 'dist', 'pad'), exist_ok=True)
    open(os.path.join(ROOT, 'dist', 'pad', 'index.html'), 'w', encoding='utf-8').write(html)
    print(f'dist/pad/index.html  {len(html.encode())/1024:.0f} KiB')
if __name__ == '__main__':
    h, m = build(); build_pad(h, m)
