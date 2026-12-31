#!/usr/bin/env python3
"""Giro fotografico delle piste: apre dist/index.html e fotografa ogni pista da più punti, con la telecamera di gara.
Uso: python3 tests/tracks.py --chrome /opt/pw-browsers/chromium [--ids tirana,berat] [--pts 0.02,0.2,0.4,0.6,0.8] [--out tests/out/piste] [--menu]
  --menu   fotografa anche la schermata di scelta della pista
Gli ultimi giri di notte, meteo ecc. non si vedono: la gara è ferma al via."""
import asyncio, argparse, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAM = """([f,back,h,side])=>{const c=window.__xkCore,T=c.C,A=c.A,s=T.L*f,p=T.pointAt(s,side,{}),q=T.pointAt(s+22,side*.3,{}),k=A.cam;
 window.__xkPause=false;k.position.set(p.x-Math.sin(p.heading)*back,p.y+h,p.z-Math.cos(p.heading)*back);k.lookAt(q.x,q.y+1.4,q.z);k.fov=66;k.updateProjectionMatrix();k.updateMatrixWorld();
 for(const v of A.scene.children)if(v.isDirectionalLight&&v!==A.sun){v.position.copy(k.position);v.target.position.set(q.x,q.y+1.4,q.z);v.target.updateMatrixWorld()} // la luce di riempimento segue la telecamera, come in gara
 A.followShadow({x:q.x,y:q.y,z:q.z,isVector3:true});A.render();window.__xkPause=true;
 return document.getElementById('c').toDataURL('image/jpeg',.9)}"""
async def main(a):
    os.makedirs(a.out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'], **({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': a.w, 'height': a.w*9//16}); errs = []
        pg.on('pageerror', lambda e: errs.append('ERRORE ' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('CONSOLE ' + m.text[:900]) if m.type == 'error' and 'ERR_' not in m.text else None)
        await pg.goto('file://' + os.path.abspath(a.html) + '?unlock&nostat&q=' + a.q)
        try: await pg.wait_for_function('window.__game && window.__xkCore', timeout=90000)
        except Exception: print('non parte:', *errs[:4], sep='\n'); return await b.close()
        ids = a.ids.split(',') if a.ids else await pg.evaluate("window.__xkCore.ZM.map(c=>c.id)") + ['beratnata', 'pogradecstuhi']
        if a.menu:
            await pg.evaluate("window.__xkPause=true; document.querySelector('#bRace,#bStart,[data-m=gara]')?.click()")
            await pg.evaluate("window.__xkCore.L.show('city')"); await pg.wait_for_timeout(900)
            await pg.screenshot(path=f'{a.out}/menu.png'); await pg.evaluate("window.__xkPause=false")
        pts = [float(x) for x in a.pts.split(',')]
        import base64
        for t in ids:
            await pg.evaluate(f"window.__xkPause=false;window.__xkCore.start('gara', 2, 'normale', '{t}')")
            await pg.wait_for_function(f"window.__xkCore.city.id==='{t}' && window.__game.race && window.__game.state!=='select'", timeout=300000)
            await pg.wait_for_timeout(a.wait); 
            if a.sole:  # punti in cui si guida verso il sole (luce attraverso foglie e bandiere)
                pts = await pg.evaluate("""(n)=>{const c=window.__xkCore,T=c.C,s=c.A.sun.position.clone().sub(c.A.sun.target.position).normalize(),o=[];
                  for(let f=0;f<1;f+=.01){const p=T.pointAt(T.L*f,0,{});o.push([Math.sin(p.heading)*s.x+Math.cos(p.heading)*s.z,f])}
                  o.sort((a,b)=>b[0]-a[0]);const r=[];for(const [,f] of o)if(r.length<n&&r.every(g=>Math.abs(g-f)>.07))r.push(f);return r}""", a.sole)
            for i, f in enumerate(pts):
                d = await pg.evaluate(CAM, [f, a.back, a.h, 1.2]); open(f'{a.out}/{t}_{i}.jpg', 'wb').write(base64.b64decode(d.split(',')[1]))
            print(t, 'ok', flush=True)
        print('\n'.join(dict.fromkeys(errs)) or 'nessun errore JavaScript'); await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--ids'); ap.add_argument('--pts', default='0.02,0.2,0.4,0.6,0.8'); ap.add_argument('--out', default=ROOT + '/tests/out/piste')
ap.add_argument('--html', default=ROOT + '/dist/index.html'); ap.add_argument('--q', default='alta'); ap.add_argument('--menu', action='store_true'); ap.add_argument('--chrome')
ap.add_argument('--sole', type=int, default=0, help='fotografa N punti guardando verso il sole invece di --pts')
ap.add_argument('--w', type=int, default=960); ap.add_argument('--wait', type=int, default=2500); ap.add_argument('--back', type=float, default=6); ap.add_argument('--h', type=float, default=3)
asyncio.run(main(ap.parse_args()))
