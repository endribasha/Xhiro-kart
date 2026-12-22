"""Crea le schede in media/: per ogni uscita scheda 4:5 e storia 9:16 (il poster lo crea Endri con ChatGPT). Uso: python3 schede.py [id ...]"""
import os,sys,re,asyncio,html
from playwright.async_api import async_playwright
Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,Q);import dati as d
M=os.path.join(Q,'..','media');os.makedirs(M,exist_ok=True)
F=''.join(re.findall(r'@font-face\{.*?\}',open(os.path.join(Q,'../../../src/shell.html'),encoding='utf8').read(),re.S))
SF='file:///home/user/xhiro-mali/assets/sfondi/';U='file://'+Q+'/'
e=html.escape
CSS=F+"""*{box-sizing:border-box;margin:0}body{width:1080px;font-family:Fredoka;font-weight:600;color:#1a1a1a}
.p{position:relative;width:1080px;height:1350px;overflow:hidden}.s{height:1920px}
h1,.lg,h3{font-family:'Luckiest Guy';font-weight:400;line-height:.92}
.st{color:#ffc93c;-webkit-text-stroke:18px #1a1a1a;paint-order:stroke fill;text-shadow:0 9px 0 #1a1a1a}
.bg{position:absolute;inset:0;background-size:cover}
.top{position:absolute;left:50px;right:50px;top:52px;text-align:center}
.s .top{top:270px}
.top h1{padding-bottom:4px}
.sub{display:inline-block;margin-top:20px;background:#fff6e2;border:5px solid #1a1a1a;border-radius:99px;padding:9px 34px 11px;font-size:40px;font-weight:700}
.k{position:absolute;filter:drop-shadow(0 14px 10px #0007)}
.sh{position:absolute;border-radius:50%;background:#0008;filter:blur(26px)}
.bot{position:absolute;left:50px;right:50px;bottom:48px;display:flex;align-items:center;justify-content:space-between;gap:24px}
.pw{background:#e41e20;color:#fff;border:6px solid #1a1a1a;border-radius:24px;padding:18px 34px 12px;font-family:'Luckiest Guy';font-weight:400;font-size:56px;line-height:1.05;box-shadow:0 8px 0 #1a1a1a}
.pw small{display:block;font:700 28px Fredoka;color:#ffe08a;margin-bottom:4px}
.logo{width:150px;flex:none}
.q{position:absolute;left:70px;right:70px;top:1330px;text-align:center;background:#fff6e2;border:6px solid #1a1a1a;border-radius:34px;padding:28px 34px;font-size:52px;line-height:1.12;font-weight:700;box-shadow:0 10px 0 #1a1a1a}
.pan{position:absolute;inset:44px;background:#fff6e2;border:7px solid #1a1a1a;border-radius:44px;box-shadow:0 14px 0 #1a1a1a;padding:44px 54px;display:flex;flex-direction:column}
h3{font-size:44px;color:#c4161b;margin-bottom:12px}
.t{font-size:var(--t,41px);line-height:1.24}.sec+.sec{margin-top:30px}
.row{display:flex;gap:28px;align-items:center}
.bar{display:grid;grid-template-columns:230px 1fr;gap:20px;align-items:center;font-size:33px;font-weight:700}.bar+.bar{margin-top:9px}.bar i{height:26px;border:4px solid #1a1a1a;border-radius:20px;background:#fff;overflow:hidden}.bar u{display:block;height:100%;background:var(--c)}
.cta{position:absolute;left:54px;right:54px;bottom:34px;display:flex;justify-content:space-between;align-items:center;font-size:36px;font-weight:700}.cta img{width:118px}
.ft{width:100%;border:6px solid #1a1a1a;border-radius:24px;object-fit:cover;display:block}
.road{position:absolute;left:0;right:0;bottom:0;background:repeating-linear-gradient(97deg,#fff0 0 13px,#ffffff08 13px 15px),linear-gradient(#5a5a62,#3a3a41 45%,#2a2a30);border-top:7px solid #1a1a1a}.road::before{content:"";position:absolute;left:0;right:0;top:0;height:30px;background:repeating-linear-gradient(90deg,#e41e20 0 90px,#fff6e2 90px 180px);border-bottom:6px solid #1a1a1a}
li{list-style:none;font-size:39px;line-height:1.2;padding-left:46px;position:relative}li+li{margin-top:11px}li::before{content:"";position:absolute;left:0;top:9px;width:26px;height:26px;border-radius:8px;background:var(--c);border:4px solid #1a1a1a}"""
CSS+="""
.a .pan{inset:auto 40px 40px;padding:26px 40px 22px;border-radius:38px;min-height:0;box-shadow:0 10px 0 #1a1a1a}
.a h3{font-size:37px;margin-bottom:5px}.a .t{line-height:1.18;--t:36px}.a .sec+.sec{margin-top:17px}
.a .bars{display:grid;grid-template-columns:1fr 1fr;gap:9px 40px}.a .bar{grid-template-columns:150px 1fr;gap:12px;font-size:28px}.a .bar+.bar{margin-top:0}.a .bar i{height:22px}
.a .fin{text-align:center;font-size:29px;font-weight:700;margin-top:15px;padding-top:12px;border-top:4px dashed #1a1a1a40}
.a .top{top:40px}.a.s .top{top:270px}.a .lg2{position:absolute;right:22px;top:-66px;width:126px}.a .sub{margin-top:14px;font-size:35px;padding:5px 28px 7px}.a.s .sub{font-size:42px}.a .q{top:1405px}"""
# Illustrazioni del pilota sul suo kart (docs/arte/kart/NN-id.webp, le crea Endri con ChatGPT)
ARTE=os.path.join(Q,'../../../docs/arte/kart')
def arte(i): f=os.path.join(ARTE,d.NUM[i]+'.webp');return f if os.path.exists(f) else None
def tela(i,H,lato,y):  # quadrato al centro, sfondo prolungato oltre i bordi senza stacco
    import numpy as np
    from PIL import Image,ImageFilter
    a=np.asarray(Image.open(arte(i)).convert('RGB').resize((lato,lato),1));x=(1080-lato)//2
    big=Image.fromarray(np.pad(a,((y,H-y-lato),(x,1080-lato-x),(0,0)),'edge'));m=Image.new('L',(1080,H),255);m.paste(0,(x+14 if x else 0,y+14,x+lato-(14 if x else 0),y+lato-14))
    big=Image.composite(big.filter(ImageFilter.GaussianBlur(70)),big,m.filter(ImageFilter.GaussianBlur(7)))
    f=f'/tmp/claude-0/s/671134871394/scratchpad/tela-{i}-{H}.jpg';big.save(f,quality=94);return f'<div class="bg" style="background-image:url(file://{f})"></div>'
LOGO=f'<img class="logo" src="{U}logo.png">'
def fs(t,mx=170):
    w=max(len(x) for x in t.split('\n'));return min(mx,int(1560/w))
def tit(n,sub,mx=170):
    n2=n
    if len(n)>11 and ' ' in n:
        a=n.split(' ');k=min(range(1,len(a)),key=lambda j:abs(len(' '.join(a[:j]))-len(' '.join(a[j:]))));n2=' '.join(a[:k])+'\n'+' '.join(a[k:])
    return f'<div class="top"><h1 class="st" style="font-size:{fs(n2,mx)}px;white-space:pre-line">{e(n2)}</h1><div class="sub">{e(sub)}</div></div>'
def tit1(n,sub,mx): return f'<div class="top"><h1 class="st" style="font-size:{min(mx,int(1640/len(n)))}px;white-space:nowrap">{e(n)}</h1><div class="sub">{e(sub)}</div></div>'
def sf(c,s,sc=''):
    x=d.C[c][9]
    return f'<div class="bg" style="background-image:url({SF}{c}.webp);background-size:auto {128 if not s else 122}%;background-position:{x}% 0"></div><div class="bg" style="background:radial-gradient(circle at 50% 62%,#fff4,#0000 46%),linear-gradient(#0005,#0000 34%,#0000 66%,#0007)"></div>'
def raggi(a,b): return f'<div class="bg" style="background:radial-gradient(circle at 50% 55%,#fff6,#0000 55%),repeating-conic-gradient(from 4deg at 50% 55%,{a} 0 9deg,{b} 9deg 18deg)"></div>'
def strada(y): return f'<div class="road" style="top:{y}px"></div>'
due=lambda n:len(n)>11 and ' ' in n
def kart(i,w,x,y,v='a',h=None):  # x = centro, y = base
    from PIL import Image
    iw,ih=Image.open(f'{Q}/ritagli/{i}-{v}.webp').size;hh=int(w*ih/iw)
    if h and hh>h: w=int(w*h/hh);hh=h
    return f'<div class="sh" style="left:{x-w*.46}px;top:{y-60}px;width:{w*.92}px;height:90px"></div><img class="k" src="{U}ritagli/{i}-{v}.webp" style="left:{x-w/2}px;top:{y-hh}px;width:{w}px">'
def copertina(t,i,s=False):
    H=1920 if s else 1350; b='' if s else None
    q=lambda x:f'<div class="q">{e(x)}</div>'
    if t=='Pilota' and s and arte(i):
        p=d.P[i];return f'<div class="p s a">{tela(i,1920,940,462)}{tit1(p[0],p[1],150)}{q(p[6])}<img class="logo" src="{U}logo.png" style="position:absolute;left:465px;top:100px"></div>'
    if t=='Pilota':
        p=d.P[i];o=sf(p[5],s)+tit(p[0],p[1])
        D2=due(p[0]);o+=strada(1140 if s else 985)+kart(i,900,540,1290 if s else 1140,'a',(600 if D2 else 730) if s else (655 if D2 else 750))
        o+=q(p[6]) if s else f'<div class="bot"><div class="pw"><small>Superfuqia</small>{e(p[3])}</div>{LOGO}</div>'
    elif t=='Città':
        c=d.C[i];o=sf(i,s)+tit(c[0],c[2]);a,z=c[7];y=1290 if s else 1140;o+=strada(y-215)
        o+=kart(z,560,770,y-70,'b',560)+kart(a,640,335,y,'a',620)
        lab=d.KUPA[d.COP[i]] if i in d.COP else 'E hapur për të gjithë'
        o+=q(c[5]) if s else f'<div class="bot"><div class="pw"><small>{"Pista e garës" if i in d.COP else "Pistë e re!"}</small>{e(lab)}</div>{LOGO}</div>'
    else:
        g=d.O[i];o=raggi(*g[7])+tit(g[0],g[2]);D2=due(g[0]);y=965 if s else (775 if D2 else 740);hh=570 if D2 else 600
        o+=f'<img class="k" src="{U}ritagli/{g[1]}.webp" style="left:50%;top:{y}px;transform:translate(-50%,-50%) rotate(-5deg);max-width:760px;max-height:{hh}px;width:760px;height:{hh}px;object-fit:contain">'
        o+=q(g[6]) if s else f'<div class="bot" style="align-items:flex-end"><div class="pw" style="font:700 41px/1.18 Fredoka;padding:20px 32px 22px"><small>Çfarë bën</small>{e(g[3])}</div>{LOGO}</div>'
    if s: o+=f'<img class="logo" src="{U}logo.png" style="position:absolute;left:465px;top:100px">'
    return f'<div class="p {"s" if s else ""}">{o}</div>'
def scheda(t,i):
    cta=f'<div class="cta"><span>Luaj falas · link në bio</span><img src="{U}logo.png"></div>'
    if t=='Pilota':
        p=d.P[i];c=p[8][0];st=STAT[i]
        bars=''.join(f'<div class="bar"><span>{n}</span><i><u style="width:{round(v*100)}%"></u></i></div>' for n,v in st)
        if arte(i): return f'<div class="p a" style="--c:{c}">{tela(i,1350,640,205)}{tit1(p[0],p[1],100)}<div class="pan"><img class="lg2" src="{U}logo.png"><div class="sec"><h3>Kush është?</h3><div class="t">{e(p[2])}</div></div><div class="sec"><h3>Superfuqia: {e(p[3])}</h3><div class="t">{e(p[4])}</div></div><div class="sec bars">{bars}</div><div class="fin">Luaj falas · link në bio</div></div></div>'
        return f'<div class="p" style="--c:{c};background:{c}">{raggi(c,c+"dd") if 0 else ""}<div class="pan"><div class="row" style="margin-bottom:22px"><img src="{U}ritagli/{i}-b.webp" style="width:400px;max-height:360px;object-fit:contain"><div><div class="lg" style="font-size:{min(84,int(690/max(map(len,p[0].split()))))}px;color:{c}">{e(p[0])}</div><div style="font-size:38px;font-weight:700;margin-top:10px">{e(p[1])}</div></div></div><div class="sec"><h3>Kush është?</h3><div class="t">{e(p[2])}</div></div><div class="sec"><h3>Superfuqia: {e(p[3])}</h3><div class="t">{e(p[4])}</div></div><div class="sec">{bars}</div>{cta}</div></div>'
    if t=='Città':
        c=d.C[i];f=c[4];im=lambda n,h:f'<img class="ft" style="height:{h}px" src="{U}foto/{i}_{n}.jpg">'
        return f'<div class="p" style="--c:{c[8]};background:{c[8]}"><div class="pan"><div class="lg" style="font-size:{min(84,int(1300/len(c[0])))}px;color:{c[8]};margin-bottom:20px">{e(c[0])}</div>{im(f[0],385)}<div class="row" style="margin:18px 0 30px;gap:18px">{im(f[1],226)}{im(f[2],226)}</div><h3>Çfarë të pret në pistë</h3><ul style="padding:0">{"".join(f"<li>{e(x)}</li>" for x in c[3])}</ul>{cta}</div></div>'
    g=d.O[i];c=g[7][0]
    return f'<div class="p" style="--c:{c};background:{c}"><div class="pan"><div class="row" style="margin-bottom:26px"><img src="{U}ritagli/{g[1]}.webp" style="width:400px;height:370px;object-fit:contain;filter:drop-shadow(0 6px 5px #0005)"><div><div class="lg" style="font-size:{min(92,int(690/max(map(len,g[0].split()))))}px;color:{c}">{e(g[0])}</div><div style="font-size:38px;font-weight:700;margin-top:10px">{e(g[2])}</div></div></div><div class="sec"><h3>Çfarë bën në garë</h3><div class="t">{e(g[3])}</div></div><div class="sec"><h3>Këshilla</h3><div class="t">{e(g[4])}</div></div><div class="sec"><h3>E dije?</h3><div class="t">{e(g[5])}</div></div>{cta}</div></div>'
ST={}
g=open(os.path.join(Q,'../../../src/scripts/04-game.js'),encoding='utf8').read()
for m in re.finditer(r'id: "(\w+)", name: "[^"]*", profile: "[^"]*", st: \{ speed: ([\d.]+), accel: ([\d.]+), turn: ([\d.]+), weight: ([\d.]+)',g): ST[m[1]]=[float(m[k]) for k in(2,3,4,5)]
cl=lambda x:max(.15,min(1,x))
STAT={i:[('Shpejtësi',cl((s[0]-.96)/.08)),('Nisje',cl((s[1]-.8)/.42)),('Drejtim',cl((s[2]-.84)/.4)),('Peshë',cl((s[3]-.75)/.9))] for i,s in ST.items()}
async def main(ids):
    L=[(k,t,i) for k,(t,i) in sorted(d.D.items()) if not ids or i in ids]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--allow-file-access-from-files'])
        async def lav(q):
            pg=await b.new_page(viewport={'width':1080,'height':1920})
            tmp=f'/tmp/claude-0/s/671134871394/scratchpad/c{id(pg)}.html'
            for t,i,n,h in q:
                open(tmp,'w',encoding='utf8').write(f'<meta charset=utf-8><style>{CSS}</style>'+h);await pg.goto('file://'+tmp);await pg.evaluate('document.fonts.ready')
                ov=await pg.evaluate("(()=>{const o=[];const P=document.querySelector('.pan'),K=document.querySelector('.cta'),sp=()=>K.getBoundingClientRect().top-[...P.children].filter(x=>x!==K).pop().getBoundingClientRect().bottom;if(P&&K&&document.querySelector('.t'))for(let z=41;z<=56;z++){P.style.setProperty('--t',z+'px');if(sp()<34){P.style.setProperty('--t',z-1+'px');break}}const p=document.querySelector('.pan'),c=document.querySelector('.cta');if(p&&!c)for(let z=35;z>=31&&p.getBoundingClientRect().top<828;z--)p.querySelectorAll('.t').forEach(x=>x.style.setProperty('--t',z+'px'));if(p&&!c&&p.getBoundingClientRect().top<805)o.push('pannello alto '+Math.round(p.getBoundingClientRect().top));if(p&&c){const l=[...p.children].filter(x=>x!==c).pop().getBoundingClientRect().bottom,k=c.getBoundingClientRect().top;if(l>k-4)o.push('testo sul fondo '+Math.round(l-k))}for(const x of document.querySelectorAll('h1,.lg,.pw,.sub,.q'))if(x.scrollWidth>x.clientWidth+2||x.getBoundingClientRect().right>1062)o.push('largo '+x.textContent);const t=document.querySelector('.top'),q=document.querySelector('.k');return o})()")
                if ov: print(i,n,ov)
                await pg.locator('.p').screenshot(path=f'{M}/{i}-{n}.jpg',type='jpeg',quality=86)
            os.remove(tmp)
        J=[x for k,t,i in L for x in((t,i,'2',scheda(t,i)),(t,i,'storia',copertina(t,i,True)))]
        await asyncio.gather(*[lav(J[k::4]) for k in range(4)]);await b.close();print(len(J),'schede')
if __name__=='__main__': asyncio.run(main(sys.argv[1:]))
