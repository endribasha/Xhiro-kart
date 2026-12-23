#!/usr/bin/env python3
"""Monta i video dei piloti: 5 scene da 2 s, nome, città, musica del gioco e chiusura. Testi solo in albanese. uso: monta.py [pilota ...]"""
import re, sys, os, subprocess
from playwright.sync_api import sync_playwright
from piano import PIANO
Q = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(Q)); os.makedirs(f'{Q}/testi', exist_ok=True)
FONT = re.search(r"@font-face\{[^}]*?Luckiest[^}]*\}", open(f'{R}/src/shell.html').read()).group()
NOME = dict(skenderbeu='Skënderbeu', qemali='Ismail Qemali', jovanbregu='Jovan Bregu', ollga='Teto Ollga', boletini='Isa Boletini')
CITTA = dict(kruje='Krujë', berat='Berat', shkoder='Shkodër', prizren='Prizren', tirana='Tiranë', valona='Vlorë', gjirokaster='Gjirokastër', durres='Durrës', ksamil='Ksamil', pogradec='Pogradec', theth='Theth')
MUSICA = dict(skenderbeu=('valle-9-8', 0), qemali=('polifonia-jugut', 0), jovanbregu=('polifonia-jugut', 12), ollga=('napolon', 0), boletini=('veriu', 0))
CSS = FONT + """*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;font-family:'Luckiest Guy';text-align:center;position:relative;text-transform:uppercase}
.a{position:absolute;left:0;right:0}.t{font-size:112px;line-height:1;color:#ffc93c;-webkit-text-stroke:18px #1a1a1a;paint-order:stroke fill;filter:drop-shadow(0 8px 0 #1a1a1a)}
.p{display:inline-block;background:#e41e20;color:#fff;border:7px solid #1a1a1a;border-radius:26px;padding:20px 38px 8px;font-size:46px;line-height:1;transform:rotate(-2deg)}
.c{display:inline-block;background:#ffc93c;color:#1a1a1a;border:8px solid #1a1a1a;border-radius:30px;padding:28px 50px 12px;font-size:92px;line-height:1;transform:rotate(-3deg);box-shadow:0 12px 0 #1a1a1a}"""
def testi(p, pg):
    logo = 'file://' + R + '/promo/calendario/strumenti/logo.png'
    d = {'nome': f'<div class="a" style="top:165px"><div class="t">{NOME[p]}</div><div class="p" style="margin-top:6px">5 qytete · 10 sekonda</div></div>',
         'fine': f'<div class="a" style="top:1130px"><img src="{logo}" style="height:190px;display:block;margin:0 auto 14px"><div class="t" style="font-size:88px">Cili është<br>qyteti yt?</div><div class="p" style="margin-top:14px;font-size:54px">Luaj falas · link në bio</div></div>'}
    for i, s in enumerate(PIANO[p]['scene']): d[f'c{i}'] = f'<div class="a" style="top:1330px"><div class="c">{CITTA[s[0]]}</div></div>'
    for k, h in d.items():
        f = f'{Q}/testi/x.html'; open(f, 'w').write(f'<meta charset=utf-8><style>{CSS}</style>{h}'); pg.goto('file://' + f); pg.evaluate('document.fonts.ready'); pg.screenshot(path=f'{Q}/testi/{p}-{k}.png', omit_background=True)
def monta(p):
    I = []; F = []
    for i in range(5): I += ['-i', f'{Q}/scene/{p}-{i}.mp4']; F.append(f'[{i}:v]trim=end_frame=60,setpts=PTS-STARTPTS,fps=30' + (',fade=t=in:s=0:n=4:color=white' if i else '') + f'[s{i}]')
    F.append(''.join(f'[s{i}]' for i in range(5)) + 'concat=n=5:v=1[v]'); n = 5
    F += []
    for k in ['nome'] + [f'c{i}' for i in range(5)] + ['fine']: I += ['-loop', '1', '-framerate', '30', '-t', '10', '-i', f'{Q}/testi/{p}-{k}.png']
    F.append('[v][5:v]overlay=0:0[o0]'); u = 'o0'
    for i in range(5):
        a, b = i*2 + .1, (i+1)*2 if i < 4 else 8.8
        F.append(f"[{u}][{6+i}:v]overlay=x='-1100*pow(max(0,1-(t-{a})/.22),3)':y=0:enable='between(t,{a},{b}-.01)'[o{i+1}]"); u = f'o{i+1}'
    F.append(f"[{u}][11:v]overlay=x=0:y='900*pow(max(0,1-(t-8.8)/.25),3)':enable='gte(t,8.8)',format=yuv420p[out]")
    m, da = MUSICA[p]; I += ['-ss', str(da), '-t', '10', '-i', f'{R}/tests/out/musica-{m}.mp3', '-f', 'lavfi', '-t', '10', '-i', 'anoisesrc=color=pink:r=44100:a=.5']
    sw = '+'.join(f'between(t,{x}-.22,{x}+.25)*pow(1-abs(t-{x})/.26,2)' for x in (2, 4, 6, 8))
    F.append(f"[13:a]highpass=f=500,lowpass=f=5000,volume='{sw}':eval=frame[w];[12:a]aresample=44100[mu];[mu][w]amix=inputs=2:normalize=0,afade=t=in:d=0.05,afade=t=out:st=9.5:d=0.5,loudnorm=I=-14:TP=-1.5,aresample=44100[au]")
    o = f'{Q}/{p}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *I, '-filter_complex', ';'.join(F), '-map', '[out]', '-map', '[au]', '-t', '10', '-r', '30', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o], check=True); print(o, os.path.getsize(o)//1024, 'KB')
if __name__ == '__main__':
    P = sys.argv[1:] or list(NOME)
    with sync_playwright() as w:
        b = w.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); [testi(p, pg) for p in P]; b.close()
    if '--testi' not in sys.argv: [monta(p) for p in P]
