#!/usr/bin/env python3
"""Scia di movimento: fotografa lo stesso istante di gara senza (a) e con (b) la scia. Il bot guida; a velocità di corsa si ridisegna il fotogramma due volte:
con telecamera e kart fermi, poi con il movimento che avrebbero avuto a 60 fotogrammi al secondo.
Uso: python3 tests/scia.py --track berat --pilot skenderbeu --q alta --out DIR [--n 2] [--w 960] [--obj] [--lato ruote|bomba] (--obj: lancia una bomba prima della foto)"""
import asyncio, argparse, base64, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDS = ['skenderbeu', 'teuta', 'genti', 'alipasha', 'kulshedra', 'zana', 'babatomor', 'drangue', 'tereza', 'kostandini', 'qemali', 'boletini', 'shote', 'nora', 'mamica', 'jovanbregu', 'ollga', 'bukura']
FOTO = """(lato) => { const c = window.__xkCore, A = c.A, b = A.mb, p = c.H.player, dt = 1 / 60, Vx = k => [Math.sin(k.phi) * k.v, Math.cos(k.phi) * k.v], foto = () => A.R.domElement.toDataURL('image/jpeg', .93);
  if (lato) { const o = lato === 'bomba' && b.ents[0] && b.ents[0].obj.position || p.pos, fx = Math.sin(p.phi), fz = Math.cos(p.phi), d = lato === 'bomba' ? 7 : 3.6; A.cam.position.set(o.x + fz * d - fx * .6, o.y + 1.5, o.z - fx * d - fz * .6); A.cam.lookAt(o.x, o.y + .5, o.z); }
  A.render(); A.render(); const g = b.scie ? b.scie.visible : 0; b.scie && (b.scie.visible = false); A.render(); const a = foto(); b.scie && (b.scie.visible = g);
  const [x, z] = Vx(p); b.t = performance.now() - dt * 1e3; b.cp.x -= x * dt; b.cp.z -= z * dt;
  for (const k of c.H.karts) { const m = b.mem.get(k.model.root); if (m) { const [u, e] = Vx(k); m.p.x -= u * dt; m.p.z -= e * dt; } }
  for (const o of b.ents || []) { const m = o.obj && b.mem.get(o.obj); if (m && o.v > 9) { const s = o.s != null && c.C ? c.C.idx(o.s) : 0, v = o.v; m.p.x -= c.C.TX[s] * v * dt; m.p.z -= c.C.TZ[s] * v * dt; m.g = v; } }
  const r = performance.now, t = b.t + dt * 1e3; performance.now = () => t; A.render(); performance.now = r;
  return [a, foto(), p.v, b.v, b.scie && b.scie.count, A.R.info.programs.length, (b.ents || []).map(o => o.type + ':' + Math.round(o.v || 0)).join(' ')]; }"""
async def main(a):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': a.w, 'height': round(a.w * 9 / 16)}); await pg.route('http*://**', lambda r: r.abort())
        pg.on('pageerror', lambda e: print('ERRORE', str(e)[:300])); pg.on('console', lambda c: print('CONSOLE', c.text[:700]) if c.type in ('error', 'warning') and 'ERR_' not in c.text and 'GPU stall' not in c.text else None)
        await pg.goto(f'file://{a.html}?unlock&nostat&bot&city={a.track}&char={IDS.index(a.pilot)}&q={a.q}')
        await pg.wait_for_function('window.__xkCore&&window.__xkCore.H&&window.__xkCore.H.go', timeout=90000)
        os.makedirs(a.out, exist_ok=True)
        for i in range(a.n):
            await pg.wait_for_timeout(6000 if i else 2500)
            try: await pg.wait_for_function('window.__xkCore.H.player.v>24', timeout=25000)
            except Exception: print('lento')
            if a.obj:
                print('oggetto:', await pg.evaluate("(()=>{const c=window.__xkCore,k=c.H.player;const P=c.H.items;k.item='bomba';P.useItem(k,c.H);return P.ents.length})()")); await pg.wait_for_timeout(150)
            r = await pg.evaluate(FOTO, a.lato)
            for k in (0, 1): open(f'{a.out}/{a.track}_{a.q}_{i}{"ab"[k]}.jpg', 'wb').write(base64.b64decode(r[k].split(',')[1]))
            print(a.track, a.q, i, 'v %.0f m/s · forza %s · scie %s · shader %s · oggetti %s' % tuple(r[2:]))
        await pg.screenshot(path=f'{a.out}/{a.track}_{a.q}_vero.png'); await b.close()
if __name__ == '__main__':
    q = argparse.ArgumentParser(); q.add_argument('--track', default='berat'); q.add_argument('--pilot', default='skenderbeu'); q.add_argument('--q', default='alta'); q.add_argument('--out', default='tests/out/scia'); q.add_argument('--n', type=int, default=2)
    q.add_argument('--w', type=int, default=960); q.add_argument('--lato', default='', help='ruote o bomba: telecamera di fianco'); q.add_argument('--obj', action='store_true'); q.add_argument('--html', default=os.path.join(ROOT, 'dist', 'index.html')); q.add_argument('--chrome', default='/opt/pw-browsers/chromium')
    asyncio.run(main(q.parse_args()))
