"""Le storie brevi da mettere nelle 3 raccolte in evidenza. 1080x1920, testi in albanese; tra y=1470 e y=1640 resta vuoto per l'adesivo Link.
lavoro/ (non nel repository): copertina-*.jpg dei video Run, tv.png, mali-scena.png."""
import os,re,sys,glob
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__));K=os.path.abspath(D+'/../..');U='file://';MA=K+'/../xhiro-mali'
F=''.join(re.findall(r"@font-face\{font-family:'(?:Luckiest Guy|Fredoka)'[^}]*\}",open(K+'/src/shell.html',encoding='utf-8').read()))
I,G,R='#1a1a1a','#ffc93c','#c4161b'
CSS=F+f"""*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Fredoka;font-weight:700;color:#fff}}.a{{position:absolute}}
.t{{position:absolute;left:40px;right:40px;text-align:center;font-family:'Luckiest Guy';line-height:.98;color:{G};-webkit-text-stroke:22px {I};paint-order:stroke fill}}
.s{{position:absolute;left:0;right:0;text-align:center}}.s span{{display:inline-block;background:#fff6e2;color:{I};border:7px solid {I};border-radius:60px;padding:12px 40px;font-size:52px;line-height:1.15}}
.box{{position:absolute;left:0;width:1080px;border-top:10px solid {G};border-bottom:10px solid {G};background-size:cover;background-position:center}}"""
def raggi(a,b): return f'<div class="a" style="inset:0;background:repeating-conic-gradient(from 0deg at 50% 48%,{a} 0 9deg,{b} 9deg 18deg)"></div>'
t=lambda x,y,z,c=G:f'<div class="t" style="top:{y}px;font-size:{z}px;color:{c}">{x}</div>'
s=lambda x,y:f'<div class="s" style="top:{y}px"><span>{x}</span></div>'
prek=lambda x='Prek këtu':f'<div class="t" style="top:1412px;font-size:62px;-webkit-text-stroke:16px {I};color:#fff">{x} <span style="-webkit-text-stroke:0">👇</span></div>'
rosso,blu,verde=raggi('#c4161b','#a80f14'),raggi('#2f9be6','#2388cf'),raggi('#2e8b46','#25763a')
P=[os.path.basename(f) for f in sorted(glob.glob(K+'/docs/arte/scelta/[0-9]*.webp'))]
P=[p for p in P if 'taglio' not in p and 'jovan' not in p and 'ollga' not in p]
assert len(P)==16,P
griglia=''.join(f'<img class="a" src="{U}{K}/docs/arte/scelta/{p}" style="left:{88+i%4*232}px;top:{500+i//4*217}px;width:208px;height:208px;object-fit:cover;border:7px solid {I};border-radius:34px">' for i,p in enumerate(P))
CT=[('theth','Theth'),('shkoder','Shkodër'),('kruje','Krujë'),('tirana','Tirana'),('durres','Durrës'),('berat','Berat'),('pogradec','Pogradec'),('vlore','Vlorë'),('gjirokaster','Gjirokastër'),('ksamil','Ksamil'),('prizren','Prizren'),('gumenica','Gumenicë')]
citta=''.join(f'<div class="a" style="left:{50+i%3*332}px;top:{520+i//3*214}px;width:316px;height:200px;border:7px solid {I};border-radius:30px;overflow:hidden;background:url({U}{MA}/assets/sfondi/{c}.webp) 50% 40%/cover"><b style="position:absolute;left:0;right:0;bottom:0;background:#1a1a1ad9;text-align:center;font-size:38px;line-height:54px">{n}</b></div>' for i,(c,n) in enumerate(CT))
def run(f,nome,sopra=''):
    bg=f'<div class="box" style="top:470px;height:920px;overflow:hidden"><img src="{U}{D}/lavoro/copertina-{f}.jpg" class="a" style="{sopra or "left:0;top:-470px;width:1080px"}"></div>'
    return rosso+t('A e kap dot',215,84,'#fff')+t(nome,305,128 if len(nome)<13 else 112)+bg+f'<div class="t" style="top:1415px;font-size:60px;-webkit-text-stroke:16px {I};color:#fff">Shiko videon <span style="-webkit-text-stroke:0">👇</span></div>'
q=lambda f,x,y,pos:f'<div class="a" style="left:{x}px;top:{y}px;width:470px;height:420px;border:8px solid {I};border-radius:40px;background:url({U}{D}/lavoro/copertina-{f}.jpg) {pos}"></div>'
C={
'kart-2-heronjte':rosso+t('Kush je ti?',220,150)+s('18 heronj shqiptarë',375)+griglia+prek(),
'kart-3-tv':raggi('#4a2f8a','#40277a')+t('4 vetë, 1 TV,<br>0 konsol',215,122)+f'<div class="a" style="left:60px;top:500px;width:960px;height:700px;border:20px solid {I};border-radius:40px;background:url({U}{D}/lavoro/tv.png) center/100% 100%"></div><div class="a" style="left:330px;top:1200px;width:420px;height:26px;background:{I};border-radius:0 0 30px 30px"></div>'+s('Telefoni është timoni',1262)+prek(),
'mali-2-si-luhet':blu+t('Si luhet?',220,150)+s('Në tokë: mbaje gazin',400)+f'<div class="a" style="left:50px;top:540px;width:980px;height:640px;border:9px solid {I};border-radius:40px;background:url({U}{D}/lavoro/mali-scena.png) center/cover"></div>'+s('Në ajër: lëshoje',1235)+prek(),
'mali-3-qytetet':blu+t('Qyteti yt është<br>në lojë?',215,122)+citta+prek(),
'femije-1-ngrihu':verde+t('Ngrihu<br>dhe vrapo!',205,140)+q('skenderbeu',58,520,'10% 60%/600px')+q('ismail-qemali',552,520,'62% 43%/760px')+q('teuta',58,962,'42% 41%/640px')+q('zana',552,962,'34% 40%/640px')+prek('Video për fëmijë'),
'femije-2-skenderbeu':run('skenderbeu','Skënderbeun?','left:70px;top:-560px;width:930px;-webkit-mask:linear-gradient(90deg,#0000,#000 9%,#000 91%,#0000)'),
'femije-3-ismail-qemali':run('ismail-qemali','Ismail Qemalin?'),
'femije-4-teuta':run('teuta','Teutën?'),
'femije-5-zana':run('zana','Zanën?')}
V={'v-kart':t('Bëj një xhiro<br>me heronjtë',215,128)+s('Luaj falas 👇',1385),'v-mali':blu+t('Sa larg shkon<br>pa u rrëzuar?',215,122)+f'<div class="a" style="left:0;top:480px;width:1080px;height:10px;background:{G};box-shadow:0 890px {G}"></div>'+prek('Luaj falas')}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--allow-file-access-from-files']);g=b.new_page(viewport={'width':1080,'height':1920})
    for k,h in {**C,**V}.items():
        f=D+'/_t.html';open(f,'w').write(f'<meta charset=utf-8><style>{CSS}</style>{h}');g.goto('file://'+f);g.wait_for_timeout(350)
        if k in C: g.screenshot(path=f'{D}/storie/{k}.jpg',type='jpeg',quality=88)
        else: g.screenshot(path=f'{D}/lavoro/{k}.png',omit_background=True)
    os.remove(f)
