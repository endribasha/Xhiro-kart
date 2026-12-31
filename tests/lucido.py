#!/usr/bin/env python3
"""Kart in pista da vicino, per controllare riflessi e materiali. Uso: python3 tests/lucido.py --chrome PATH --ids berat,tirana --kart skenderbeu,teuta [--html F] [--out D] [--q alta]"""
import asyncio, argparse, os, base64
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAM = """([id,az])=>{const c=window.__xkCore,A=c.A,k=(window.__game.race.karts||window.__game.race.list).find(k=>k.def.id===id);if(!k)return null;
 const p=k.pos,h=k.heading??k.h??0,a=h+az,cam=A.cam;window.__xkPause=false;cam.position.set(p.x+Math.sin(a)*5.2,p.y+2.1,p.z+Math.cos(a)*5.2);cam.lookAt(p.x,p.y+1.05,p.z);cam.fov=42;cam.updateProjectionMatrix();cam.updateMatrixWorld();
 A.followShadow({x:p.x,y:p.y,z:p.z,isVector3:true});A.render();window.__xkPause=true;k.model&&k.model.lod&&k.model.lod(cam.position);A.render.call(A);window.__xkPause=false;A.render();window.__xkPause=true;return document.getElementById('c').toDataURL('image/jpeg',.92)}"""
async def main(a):
    os.makedirs(a.out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'], **({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': 800, 'height': 500}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:900]) if m.type == 'error' and 'ERR_' not in m.text else None)
        await pg.goto('file://' + os.path.abspath(a.html) + '?unlock&nostat&q=' + a.q); await pg.wait_for_function('window.__game && window.__xkCore', timeout=90000)
        for t in a.ids.split(','):
            for kid in a.kart.split(','):
                i = await pg.evaluate(f"window.__xkCore.ZB.findIndex(z=>z.id==='{kid}')")
                await pg.evaluate(f"window.__xkPause=false;window.__xkCore.start('gara',{i},'normale','{t}')")
                await pg.wait_for_function(f"window.__xkCore.city.id==='{t}' && window.__game.race && window.__game.state!=='select'", timeout=120000); await pg.wait_for_timeout(1500)
                for n, az in enumerate([0.6, 2.5]):
                    d = await pg.evaluate(CAM, [kid, az])
                    if d: open(f'{a.out}/{t}_{kid}_{n}.jpg', 'wb').write(base64.b64decode(d.split(',')[1]))
                    else: errs.append('kart non trovato ' + kid)
        print('\n'.join(dict.fromkeys(errs)) or 'nessun errore'); await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--ids', default='berat'); ap.add_argument('--kart', default='skenderbeu'); ap.add_argument('--out', default=ROOT + '/tests/out/lucido'); ap.add_argument('--html', default=ROOT + '/dist/index.html'); ap.add_argument('--q', default='alta'); ap.add_argument('--chrome')
asyncio.run(main(ap.parse_args()))
