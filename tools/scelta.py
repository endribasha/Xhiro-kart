#!/usr/bin/env python3
"""Ritratti illustrati per la scelta del pilota: prende le immagini quadrate fatte con ChatGPT e le mette nel gioco.
Uso: python3 tools/scelta.py <cartella>   (nomi: <id>.png oppure NN-<id>.png/jpg/webp; id come in ZB)
Quando ci sono tutti i 18 il gioco li usa al posto dei ritratti fotografati dai modelli 3D. Prompt: promo/calendario.
"""
import os, re, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDS = 'alipasha babatomor boletini bukura drangue genti jovanbregu kostandini kulshedra mamica nora ollga qemali shote skenderbeu tereza teuta zana'.split()
OUT = os.path.join(ROOT, 'assets', '04-game', 'scelta'); os.makedirs(OUT, exist_ok=True)
for f in sorted(os.listdir(sys.argv[1])):
    m = re.match(r'(?:\d+-)?([a-z]+)\.(png|jpe?g|webp)$', f.lower())
    if not m or m[1] not in IDS: print('saltato', f); continue
    im = Image.open(os.path.join(sys.argv[1], f)).convert('RGB'); s = min(im.size); x, y = (im.width - s) // 2, (im.height - s) // 2
    im.crop((x, y, x + s, y + s)).resize((320, 320), Image.LANCZOS).save(os.path.join(OUT, m[1] + '.webp'), quality=84, method=6)
have = [i for i in IDS if os.path.exists(os.path.join(OUT, i + '.webp'))]
print(len(have), 'su 18', '· mancano: ' + ', '.join(i for i in IDS if i not in have) if len(have) < 18 else '· completi: python3 tools/build.py')
