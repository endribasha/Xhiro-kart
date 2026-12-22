"""Immagine del 6 gennaio (media/nesher.jpg): i 18 piloti e «Nesër fillon!»."""
import os,asyncio,schede as s
from playwright.async_api import async_playwright
g=''.join(f'<img src="file://{os.path.abspath(s.arte(i))}" style="width:192px;height:192px;border:5px solid #1a1a1a;border-radius:28px;box-shadow:0 7px 0 #1a1a1a;display:block">' for i in s.d.P)
h=f'<meta charset=utf-8><style>{s.CSS}</style><div class="p">{s.raggi("#ffc93c","#ffb81c")}<div class="top" style="top:64px"><h1 class="st" style="font-size:138px;color:#fff6e2">Nesër fillon!</h1><div class="sub">18 pilotë, 14 pista, 13 objekte</div></div><div style="position:absolute;left:32px;right:32px;top:380px;display:grid;grid-template-columns:repeat(5,192px);justify-content:space-between;gap:24px 0;align-items:center">{g}<img src="{s.U}logo.png" style="width:224px;grid-column:4/6;justify-self:center"></div></div>'
async def m():
    t=os.path.join(s.Q,'t.html');open(t,'w',encoding='utf8').write(h)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--allow-file-access-from-files']);pg=await b.new_page(viewport={'width':1080,'height':1350});await pg.goto('file://'+t);await pg.evaluate('document.fonts.ready');await pg.screenshot(path=s.M+'/nesher.jpg',type='jpeg',quality=88);await b.close()
    os.remove(t)
asyncio.run(m())
