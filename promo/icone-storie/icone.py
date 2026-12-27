"""3 copertine per le storie in evidenza (1080x1920, il cerchio di Instagram e' al centro) + anteprima"""
import os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__));K=os.path.abspath(D+'/../..');R='file://'+K+'/docs/arte/scelta/';M='file://'+K+'/../xhiro-mali/assets/piloti/skenderbeu.webp'
def rit(f,x=0,y=0,z=1080): return f'<img src="{R}{f}" style="position:absolute;left:-460px;top:-40px;width:2000px;height:2000px;filter:blur(60px)"><img src="{R}{f}" style="position:absolute;left:{(1080-z)//2+x}px;top:{960-z//2+y}px;width:{z}px;-webkit-mask:linear-gradient(#0000,#000 7%,#000 93%,#0000)">'
raggi=''.join(f'<path d="M540 900L{540+2200*__import__("math").cos(a)} {900+2200*__import__("math").sin(a)}L{540+2200*__import__("math").cos(a+.13)} {900+2200*__import__("math").sin(a+.13)}Z" fill="#fff" opacity=".13"/>' for a in [i*.2618 for i in range(24)])
C={
'1-xhiro-kart':rit('15-skenderbeu.webp',0,20,1080),
'2-xhiro-mali':f'''<svg width="1080" height="1920" style="position:absolute"><rect width="1080" height="1920" fill="#2f9be6"/>{raggi}
<g stroke="#1a1a1a" stroke-width="16" stroke-linejoin="round"><path d="M-60 1400L250 800L440 1000L790 500L1200 1300V1960H-60Z" fill="#6a63c9"/><path d="M790 500L664 680L735 655L790 725L845 660L902 690Z" fill="#fff"/>
<path d="M-40 1420C240 1400 560 1250 1120 960V1960H-40Z" fill="#c4161b"/><path d="M-40 1420C240 1400 560 1250 1120 960V1050C560 1335 240 1485 -40 1505Z" fill="#ffc93c"/></g></svg>
<img src="{M}" style="position:absolute;left:165px;top:600px;width:760px;transform:rotate(-23deg);filter:drop-shadow(0 0 0 #1a1a1a) drop-shadow(5px 0 0 #1a1a1a) drop-shadow(-5px 0 0 #1a1a1a) drop-shadow(0 5px 0 #1a1a1a) drop-shadow(0 -5px 0 #1a1a1a)">''',
'3-video-femije':rit('18-zana.webp',0,-10,1080)+'''<svg width="1080" height="1920" style="position:absolute;left:0;top:0"><g transform="translate(540 1245)"><circle r="172" fill="#1a1a1a"/><circle r="150" fill="#ffc93c"/><path d="M-48 -84L92 0L-48 84Z" fill="#1a1a1a" stroke="#1a1a1a" stroke-width="26" stroke-linejoin="round"/></g></svg>'''}
N={'1-xhiro-kart':'Xhiro Kart','2-xhiro-mali':'Xhiro Mali','3-video-femije':'Për fëmijë'}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--allow-file-access-from-files']);pg=b.new_page(viewport={'width':1080,'height':1920})
    def scatta(html,out,**k):
        t=D+'/_t.html';open(t,'w').write('<meta charset=utf-8><style>*{margin:0}body{overflow:hidden}</style>'+html);pg.goto('file://'+t);pg.wait_for_timeout(300);pg.screenshot(path=D+'/'+out,**k);os.remove(t)
    for k,h in C.items(): scatta(h,k+'.jpg',type='jpeg',quality=93)
    pg.set_viewport_size({'width':1080,'height':640})
    riga=lambda z:''.join(f'<div style="text-align:center"><div style="border:2px solid #ccc;border-radius:50%;padding:{z//22}px"><div style="width:{z}px;height:{z}px;border-radius:50%;background:url({k}.jpg) center/cover"></div></div><p style="font:{max(12,z//11)}px sans-serif;margin-top:8px">{n}</p></div>' for k,n in N.items())
    scatta(f'<body style="background:#fff"><div style="display:flex;gap:40px;justify-content:center;padding:30px">{riga(280)}</div><div style="display:flex;gap:22px;justify-content:center">{riga(66)}</div>','anteprima.png')
