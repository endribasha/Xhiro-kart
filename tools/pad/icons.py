#!/usr/bin/env python3
"""Icone dell'app joystick "Xhiro Pad" (dist/pad/): da tools/pad/icon.svg a assets/pad/*.png.
Uso: python3 tools/pad/icons.py [--chrome PATH]   (poi python3 tools/build.py le copia in dist/pad/)
La versione "maskable" (Android ritaglia l'icona a cerchio o goccia) ha il disegno all'80%, dentro la zona sicura.
"""
import asyncio, argparse, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
async def main(a):
    svg = open(os.path.join(ROOT, 'tools', 'pad', 'icon.svg'), encoding='utf-8').read()
    mask = svg.replace('<g id="pad">', '<g id="pad" transform="translate(256 256) scale(.8) translate(-256 -256)">')
    out = os.path.join(ROOT, 'assets', 'pad'); os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': a.chrome} if a.chrome else {}))
        for name, size, src in [('icon-192.png', 192, svg), ('icon-512.png', 512, svg), ('icon-maskable-512.png', 512, mask), ('apple-touch-icon.png', 180, svg)]:
            pg = await b.new_page(viewport={'width': size, 'height': size})
            await pg.set_content('<html><body style="margin:0">' + src.replace('<svg ', f'<svg width="{size}" height="{size}" ', 1) + '</body></html>')
            await pg.screenshot(path=os.path.join(out, name)); await pg.close()
            print(name, os.path.getsize(os.path.join(out, name)), 'byte')
        await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--chrome'); asyncio.run(main(ap.parse_args()))
