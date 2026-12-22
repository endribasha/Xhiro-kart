"""Prepara rif/: piloti (dal kit), citta (dipinti), oggetti (ritagli dal gioco), stile (ritagli dei poster di Endri)."""
import os,sys
from PIL import Image
Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,Q);import dati as d
S='/tmp/claude-0/s/671134871394/scratchpad/r/';UP='/tmp/claude-0/-home-user/0127664f-6704-5564-8b4f-0cd3c03d6b2e/images/'
R=os.path.join(Q,'..','rif');os.makedirs(R,exist_ok=True);T=os.path.join(Q,'ritagli');os.makedirs(T,exist_ok=True)
for i,n in d.NUM.items():
    for x in ('','-3-lati'): Image.open(f'{d.KIT}/personaggi/{n}{x}.jpg').save(f'{R}/{n}{x}.jpg',quality=86)
for c in d.C:
    im=Image.open(f'/home/user/xhiro-mali/assets/sfondi/{c}.webp').convert('RGB');im.crop((0,0,im.width,int(im.height*.8))).resize((1600,int(1600*im.height*.8/im.width))).save(f'{R}/citta-{c}.jpg',quality=86)
for i in (1,2,4,5): Image.open(UP+f'{i}.webp').convert('RGB').crop((0,112,577,1138)).save(f'{R}/stile-{i}.jpg',quality=90)
for i,o in d.O.items():
    im=Image.open(S+f'i/{o[1]}.png').convert('RGBA');w=Image.new('RGB',(900,900),'white');im.thumbnail((780,780));w.paste(im,((900-im.width)//2,(900-im.height)//2),im);w.save(f'{R}/oggetto-{i}.jpg',quality=90)

# Teto Ollga: valgono le illustrazioni di Endri (bigodini), non il modello 3D
from PIL import Image as _I
_q=os.path.dirname(os.path.abspath(__file__))
for _a,_b in (('kart/12-ollga','12-ollga'),('scelta/12-ollga','12-ollga-3-lati')):
    _I.open(f'{_q}/../../../docs/arte/{_a}.webp').convert('RGB').save(f'{_q}/../rif/{_b}.jpg',quality=88)
