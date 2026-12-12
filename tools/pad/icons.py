#!/usr/bin/env python3
"""Icone delle due app installabili.
- Xhiro Kart (il gioco):  assets/app/badge-512.png (lo stemma) → assets/app/icon-192/512, icon-maskable-512, apple-touch-icon
- Xhiro Pad (joystick):   tools/pad/icon.svg (stesso stemma con il joystick) → assets/pad/...
Uso: python3 tools/pad/icons.py [--chrome PATH]   (poi python3 tools/build.py le copia in dist/ e dist/pad/)
La versione "maskable" (Android ritaglia l'icona a cerchio o goccia) ha il disegno all'82%, dentro la zona sicura.
"""
import asyncio, argparse, os, re
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RED = (176, 22, 27)
def game_icons():
    out = os.path.join(ROOT, 'assets', 'app'); src = Image.open(os.path.join(out, 'badge-512.png')).convert('RGB')
    for name, size in [('icon-192.png', 192), ('icon-512.png', 512), ('apple-touch-icon.png', 180)]:
        src.resize((size, size), Image.LANCZOS).save(os.path.join(out, name), optimize=True)
    from PIL import ImageDraw, ImageFilter
    m = Image.new('RGB', (512, 512), RED); s = src.resize((430, 430), Image.LANCZOS)
    mk = Image.new('L', (430, 430), 0); ImageDraw.Draw(mk).ellipse((12, 12, 417, 417), fill=255); mk = mk.filter(ImageFilter.GaussianBlur(4))
    m.paste(s, (41, 41), mk); m.save(os.path.join(out, 'icon-maskable-512.png'), optimize=True)
    for n in os.listdir(out): print('app/' + n, os.path.getsize(os.path.join(out, n)), 'byte')
async def pad_icons(a):
    font = re.search(r"@font-face\{font-family:'Luckiest Guy'[^}]*\}", open(os.path.join(ROOT, 'src', 'shell.html'), encoding='utf-8').read()).group(0)
    svg = open(os.path.join(ROOT, 'tools', 'pad', 'icon.svg'), encoding='utf-8').read()
    mask = svg.replace('<g id="pad">', '<g id="pad" transform="translate(256 256) scale(.82) translate(-256 -256)">')
    out = os.path.join(ROOT, 'assets', 'pad'); os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': a.chrome} if a.chrome else {}))
        for name, size, src in [('icon-192.png', 192, svg), ('icon-512.png', 512, svg), ('icon-maskable-512.png', 512, mask), ('apple-touch-icon.png', 180, svg)]:
            pg = await b.new_page(viewport={'width': size, 'height': size})
            await pg.set_content('<html><head><style>' + font + '</style></head><body style="margin:0">' + src.replace('<svg ', f'<svg width="{size}" height="{size}" ', 1) + '</body></html>')
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(200)
            await pg.screenshot(path=os.path.join(out, name)); await pg.close()
            print('pad/' + name, os.path.getsize(os.path.join(out, name)), 'byte')
        await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--chrome'); a = ap.parse_args()
game_icons(); asyncio.run(pad_icons(a))
