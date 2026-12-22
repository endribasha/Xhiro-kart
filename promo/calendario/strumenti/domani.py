"""Immagine del 6 gennaio (media/nesher.jpg): i 18 piloti e «Nesër fillon!»."""
import os,asyncio,schede as s
from playwright.async_api import async_playwright
g=''.join(f'<img src="{s.U}ritagli/{i}-a.webp" style="width:100%;height:168px;object-fit:contain;filter:drop-shadow(0 6px 4px #0006)">' for i in s.d.P)
h=f'<meta charset=utf-8><style>{s.CSS}</style><div class="p">{s.raggi("#ffc93c","#ffb81c")}<div class="top"><h1 class="st" style="font-size:138px;color:#fff6e2">Nesër fillon!</h1><div class="sub">18 pilotë, 14 pista, 13 objekte</div></div><div style="position:absolute;left:40px;right:40px;top:330px;display:grid;grid-template-columns:repeat(4,1fr);gap:24px 10px">{g}</div><img class="logo" src="{s.U}logo.png" style="position:absolute;right:170px;bottom:46px;width:200px"></div>'
async def m():
    t=os.path.join(s.Q,'t.html');open(t,'w',encoding='utf8').write(h)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--allow-file-access-from-files']);pg=await b.new_page(viewport={'width':1080,'height':1350});await pg.goto('file://'+t);await pg.evaluate('document.fonts.ready');await pg.screenshot(path=s.M+'/nesher.jpg',type='jpeg',quality=88);await b.close()
    os.remove(t)
asyncio.run(m())
