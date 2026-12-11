#!/usr/bin/env python3
"""Prepara la texture del viso di un pilota da un'illustrazione (o un fotogramma) frontale.
Uso: python3 tools/visi/viso.py <immagine> <id> --crop X0 Y0 LATO --oval CX CY RX RY [--blur 14] [--size 512]
  crop: quadrato da ritagliare (pixel dell'immagine); oval: ovale del viso (fronte-mento, guancia-guancia) in pixel dell'immagine.
Scrive assets/04-game/images/<id>-viso.webp (alfa = ovale sfumato) e un'anteprima su verde in tests/out/<id>-viso.png.
Gli stessi pixel dell'immagine vanno poi in XK_ART_FACE[id] (crop, eyes, mouth) in src/scripts/04-game.js.
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('id')
ap.add_argument('--crop', type=float, nargs=3, required=True); ap.add_argument('--oval', type=float, nargs=4, required=True)
ap.add_argument('--blur', type=float, default=14); ap.add_argument('--size', type=int, default=512); ap.add_argument('--q', type=int, default=88)
a = ap.parse_args(); X0, Y0, S = a.crop; cx, cy, rx, ry = a.oval; T = a.size; k = T / S
tex = Image.open(a.src).convert('RGB').crop((int(X0), int(Y0), int(X0 + S), int(Y0 + S))).resize((T, T), Image.LANCZOS)
m = Image.new('L', (T, T), 0); ImageDraw.Draw(m).ellipse(((cx - rx - X0) * k, (cy - ry - Y0) * k, (cx + rx - X0) * k, (cy + ry - Y0) * k), fill=255)
tex.putalpha(m.filter(ImageFilter.GaussianBlur(a.blur * T / 512)))
out = os.path.join(ROOT, 'assets', '04-game', 'images', f'{a.id}-viso.webp'); tex.save(out, quality=a.q, method=6)
os.makedirs(os.path.join(ROOT, 'tests', 'out'), exist_ok=True)
bg = Image.new('RGBA', (T, T), (0, 170, 0, 255)); bg.alpha_composite(tex); bg.convert('RGB').save(os.path.join(ROOT, 'tests', 'out', f'{a.id}-viso.png'))
print(out, os.path.getsize(out), 'byte')
