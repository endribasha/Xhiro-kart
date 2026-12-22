"""Confronta due versioni del gioco: tracciato, ostacoli e isola devono restare identici (solo grafica).
   python3 tests/piste.py vecchio.html nuovo.html id,id,..."""
import asyncio, os, sys
from playwright.async_api import async_playwright
IDS=sys.argv[3].split(',')
async def uno(p, html):
    b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':320,'height':180}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:150])); out={}
    await pg.goto('file://'+os.path.abspath(html)+'?unlock&nostat&q=alta&city='+IDS[0]); await pg.wait_for_function('window.__game&&window.__xkCore',timeout=90000)
    for i in IDS:
        await pg.evaluate(f"window.__xkCore.start('gara',2,'normale','{i}')"); await pg.wait_for_function(f"window.__xkCore.city.id==='{i}'&&window.__game.race&&window.__xkCore.C.city.id==='{i}'",timeout=60000); await pg.wait_for_timeout(500)
        out[i]=await pg.evaluate("""()=>{const T=window.__xkCore.C,h=a=>{let x=0;for(const v of a)x=(x*31+Math.round(v*1000))|0;return x};
          return [JSON.stringify([['PX','PY','PZ','W','FL','SH','BK'].map(k=>h(T[k])),(T.obstacles||[]).filter(q=>!q.moving).flatMap(q=>[q.r]).length,JSON.stringify(T.island)]), window.__xkCase||0]}""")
    await b.close(); return out,er
async def main():
    async with async_playwright() as p:
        (a,ea),(c,ec)=await asyncio.gather(uno(p,sys.argv[1]),uno(p,sys.argv[2]))
        for i in IDS: print(i,'UGUALE' if a[i][0]==c[i][0] else 'DIVERSO','case convertite',c[i][1])
        print('errori',ea[:2],ec[:2])
asyncio.run(main())
