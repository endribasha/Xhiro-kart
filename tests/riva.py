#!/usr/bin/env python3
"""Fotografa l'acqua di ogni pista (riflessi planari): telecamera sulla strada, girata verso il lato dell'acqua.
Uso: python3 tests/riva.py --chrome PATH [--html F] [--q alta] [--out D] viste   es. pogradec:0.05:1 (pista:punto del giro:lato +1/-1)"""
import asyncio, argparse, os, base64
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = """([f,l,h])=>{const c=window.__xkCore,T=c.C,A=c.A,p=T.pointAt(T.L*f,l*2,{}),k=A.cam,a=p.heading,X=Math.sin(a),Z=Math.cos(a);window.__xkPause=false;
 k.position.set(p.x,p.y+h,p.z);k.lookAt(p.x+(X*1.1+l*p.rx)*30,p.y-1,p.z+(Z*1.1+l*p.rz)*30);k.fov=60;k.updateProjectionMatrix();k.updateMatrixWorld();A.render();A.render();window.__xkPause=true;return document.getElementById('c').toDataURL('image/jpeg',.9)}"""
async def main(a):
    os.makedirs(a.out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader'], **({'executable_path': a.chrome} if a.chrome else {}))
        g = await b.new_page(viewport={'width': 960, 'height': 540}); e = []; ora = None
        await g.route('http*://**', lambda r: r.abort()); g.on('pageerror', lambda x: e.append(str(x)[:300]))
        g.on('console', lambda m: e.append(m.text[:900]) if m.type in ('error','warning') and ('hader' in m.text or 'specchio' in m.text or 'GL_' in m.text) else None)
        for v in a.viste:
            t, f, l = v.split(':')
            if t != ora:
                await g.goto('file://' + os.path.abspath(a.html) + f'?unlock&nostat&q={a.q}&city={t}'); await g.wait_for_function('window.__game&&window.__xkCore', timeout=90000); await g.wait_for_timeout(1500); ora = t
                await g.evaluate("window.__xkPause=true;for(const e of document.querySelectorAll('body>*'))if(e.id!=='c'&&!e.querySelector('#c'))e.style.display='none'")
            d = await g.evaluate(JS, [float(f), int(l), a.h]); open(f'{a.out}/{t}_{f}_{l}.jpg', 'wb').write(base64.b64decode(d.split(',')[1]))
        print('\n'.join(dict.fromkeys(e)) or 'nessun errore'); await b.close()
p = argparse.ArgumentParser(); p.add_argument('viste', nargs='+'); p.add_argument('--html', default=ROOT + '/dist/index.html'); p.add_argument('--q', default='alta'); p.add_argument('--out', default=ROOT + '/tests/out/riva'); p.add_argument('--chrome'); p.add_argument('--h', type=float, default=3.5)
asyncio.run(main(p.parse_args()))
