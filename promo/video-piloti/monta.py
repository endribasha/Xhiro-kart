#!/usr/bin/env python3
"""Monta i video dei piloti: 5 scene da 2 s, nome, città, musica del gioco e chiusura. Testi solo in albanese. uso: monta.py [pilota ...]"""
import re, sys, os, subprocess
from playwright.sync_api import sync_playwright
from piano import PIANO
Q = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(Q)); os.makedirs(f'{Q}/testi', exist_ok=True)
FONT = re.search(r"@font-face\{[^}]*?Luckiest[^}]*\}", open(f'{R}/src/shell.html').read()).group()
NOME = dict(skenderbeu='Skënderbeu', qemali='Ismail Qemali', jovanbregu='Jovan Bregu', ollga='Teto Ollga', boletini='Isa Boletini')
CITTA = dict(kruje='Krujë', berat='Berat', shkoder='Shkodër', prizren='Prizren', tirana='Tiranë', valona='Vlorë', gjirokaster='Gjirokastër', durres='Durrës', ksamil='Ksamil', pogradec='Pogradec', theth='Theth')
CSS = FONT + """*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;font-family:'Luckiest Guy';text-align:center;position:relative;text-transform:uppercase}
.a{position:absolute;left:0;right:0}.t{font-size:112px;line-height:1;color:#ffc93c;-webkit-text-stroke:18px #1a1a1a;paint-order:stroke fill;filter:drop-shadow(0 8px 0 #1a1a1a)}
.p{display:inline-block;background:#e41e20;color:#fff;border:7px solid #1a1a1a;border-radius:26px;padding:20px 38px 8px;font-size:46px;line-height:1;transform:rotate(-2deg)}
.c{display:inline-block;background:#ffc93c;color:#1a1a1a;border:8px solid #1a1a1a;border-radius:30px;padding:28px 50px 12px;font-size:92px;line-height:1;transform:rotate(-3deg);box-shadow:0 12px 0 #1a1a1a}"""
def testi(p, pg):
    logo = 'file://' + R + '/promo/calendario/strumenti/logo.png'
    d = {'nome': f'<div class="a" style="top:165px"><div class="t">{NOME[p]}</div></div>',
         'fine': f'<div class="a" style="top:1130px"><img src="{logo}" style="height:190px;display:block;margin:0 auto 14px"><div class="t" style="font-size:88px">Cili është<br>qyteti yt?</div><div class="p" style="margin-top:14px;font-size:54px">Luaj falas · link në bio</div></div>'}
    for i, s in enumerate(PIANO[p]['scene']): d[f'c{i}'] = f'<div class="a" style="top:1330px"><div class="c">{CITTA[s[0]]}</div></div>'
    for k, h in d.items():
        f = f'{Q}/testi/x.html'; open(f, 'w').write(f'<meta charset=utf-8><style>{CSS}</style>{h}'); pg.goto('file://' + f); pg.evaluate('document.fonts.ready'); pg.screenshot(path=f'{Q}/testi/{p}-{k}.png', omit_background=True)
# canzone di ogni video: file, secondo d'inizio (su un battito, dove la canzone entra nel vivo), battiti al minuto, battiti per scena. I cambi di città cadono sui battiti.
CANZONE = {'turbo': ('turbo-balkan-boost', 24.95, 167.4, (5, 6, 6, 5, 6)), 'neon': ('neon-velocity', 49.74, 176, (6, 6, 6, 5, 6)), 'mali': ('final-lap-of-the-mountain', 63.96, 169, (5, 6, 6, 5, 6))}
QUALE = dict(skenderbeu='turbo', qemali='neon', jovanbregu='mali', ollga='turbo', boletini='mali')
def monta(p):
    m, da, bpm, BATTITI = CANZONE[QUALE[p]]; tagli = [0]; I = []; F = []
    for n in BATTITI: tagli.append(tagli[-1] + n * 60 / bpm)
    fr = [round(t * 30) for t in tagli[:-1]] + [300]; T = [f / 30 for f in fr]; fine = round(T[4] + 2 * 60 / bpm, 3)
    for i in range(5):
        n = fr[i+1] - fr[i]; piu = max(0, n - 63)   # le riprese hanno 63 fotogrammi: quelli in più stanno sotto il lampo bianco
        I += ['-i', f'{Q}/scene/{p}-{i}.mp4']; F.append(f'[{i}:v]fps=30' + (f',tpad=start={piu}:start_mode=clone' if piu else '') + f',trim=end_frame={n},setpts=PTS-STARTPTS' + (',fade=t=in:s=0:n=4:color=white' if i else '') + f'[s{i}]')
    F.append(''.join(f'[s{i}]' for i in range(5)) + 'concat=n=5:v=1[v]')
    for k in ['nome'] + [f'c{i}' for i in range(5)] + ['fine']: I += ['-loop', '1', '-framerate', '30', '-t', '10', '-i', f'{Q}/testi/{p}-{k}.png']
    F.append('[v][5:v]overlay=0:0[o0]'); u = 'o0'
    for i in range(5):
        a, b = T[i] + .08, T[i+1] if i < 4 else fine
        F.append(f"[{u}][{6+i}:v]overlay=x='-1100*pow(max(0,1-(t-{a:.3f})/.22),3)':y=0:enable='between(t,{a:.3f},{b:.3f}-.01)'[o{i+1}]"); u = f'o{i+1}'
    F.append(f"[{u}][11:v]overlay=x=0:y='900*pow(max(0,1-(t-{fine})/.25),3)':enable='gte(t,{fine})',format=yuv420p[out]")
    I += ['-ss', str(da), '-t', '10', '-i', f'{Q}/musica/{m}.mp3']
    F.append("[12:a]afade=t=in:d=0.02,afade=t=out:st=9.4:d=0.6,loudnorm=I=-14:TP=-1.5,aresample=48000[au]")
    o = f'{Q}/{p}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *I, '-filter_complex', ';'.join(F), '-map', '[out]', '-map', '[au]', '-t', '10', '-r', '30', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', o], check=True); print(o, os.path.getsize(o)//1024, 'KB', 'tagli', [round(t, 2) for t in T], 'fine', fine)
if __name__ == '__main__':
    P = sys.argv[1:] or list(NOME)
    with sync_playwright() as w:
        b = w.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); [testi(p, pg) for p in P if not p.startswith('--')]; b.close()
    if '--testi' not in sys.argv: [monta(p) for p in P if not p.startswith('--')]
