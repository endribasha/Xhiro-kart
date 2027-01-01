#!/usr/bin/env python3
"""Luce sotto pelle (passo 7): testa e mani di ogni pilota con il sole dietro, di lato e davanti, da vicino.
Uso: python3 tests/pelle.py --chrome PATH [--ids zana,ollga] [--track berat] [--html F] [--out F.png] [--q alta] [--size 300] [--largo 1]"""
import asyncio, argparse, os, base64, io
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = r"""
async ([ids, S, largo]) => {
  const D = window.__xkDebug, C = window.__xkCore, A = C.A, R = A.R, sc = A.scene; window.__xkPause = true; await new Promise(r => setTimeout(r, 300)); D.carica && await D.carica(ids.length ? ids : C.ZB.map(d => d.id));
  const V = A.cam.position.constructor, all = D.karts, cam = A.cam.clone(), out = [], s = A.sun.position.clone().sub(A.sun.target.position).normalize(), sole = Math.atan2(s.x, s.z);
  cam.fov = 22; cam.aspect = 1; cam.near = .05; cam.far = 3000; cam.updateProjectionMatrix(); R.setSize(S, S, false);
  for (const id of ids.length ? ids : C.ZB.map(d => d.id)) {
    const k = all[C.ZB.findIndex(d => d.id === id)], f = k.glb.face, o = k.glb.obj, shots = []; all.forEach(q => q.root.visible = q === k);
    // [azimut del kart, azimut della telecamera] rispetto al sole: contro sole di fronte, contro sole di tre quarti, sole di lato, sole davanti
    for (const [ka, ca] of [[Math.PI, Math.PI], [Math.PI * .72, Math.PI * .95], [1.5, 1.1 + 1], [.3, .5]]) {
      k.root.position.set(0, 300, 0); k.root.rotation.set(0, sole + ka, 0); k.anim && k.anim(1, { speed: 0, steer: 0, wheelRot: 0 }); k.root.updateMatrixWorld(true);
      const c = o.localToWorld(new V(f.x, f.y - f.ry * .2 * largo, f.z + f.rz * .3)), r = f.span * o.scale.x * 3 * largo; A.followShadow(c);
      cam.position.set(c.x + Math.sin(sole + ca) * r, c.y + .06 * r, c.z + Math.cos(sole + ca) * r); cam.lookAt(c); R.render(sc, cam); shots.push(R.domElement.toDataURL('image/png'));
    } out.push([id, shots]); }
  return out; }"""
async def main(a):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox', '--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], **({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': 700, 'height': 500}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:1500]) if m.type == 'error' and 'ERR_' not in m.text else None)
        await pg.route('http*://**', lambda r: r.abort()); await pg.goto('file://' + os.path.abspath(a.html) + '?unlock&nostat&q=' + a.q); await pg.wait_for_function('window.__xkDebug && window.__xkCore', timeout=100000)
        await pg.evaluate(f"window.__xkCore.start('gara', 0, 'normale', '{a.track}')"); await pg.wait_for_function(f"window.__xkCore.city.id==='{a.track}' && window.__game.race && window.__game.state!=='select'", timeout=100000)
        res = await pg.evaluate(JS, [a.ids.split(',') if a.ids else [], a.size, a.largo]); S = a.size; im = Image.new('RGB', (S * 4, S * len(res)))
        for r, (id, sh) in enumerate(res):
            for c, d in enumerate(sh): im.paste(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'), (c * S, r * S))
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); im.save(a.out); print(a.out, len(res), '\n'.join(dict.fromkeys(errs)) or 'nessun errore'); await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--ids'); ap.add_argument('--track', default='berat'); ap.add_argument('--html', default=ROOT + '/dist/index.html'); ap.add_argument('--out', default=ROOT + '/tests/out/pelle.png')
ap.add_argument('--q', default='alta'); ap.add_argument('--size', type=int, default=300); ap.add_argument('--largo', type=float, default=1); ap.add_argument('--chrome'); asyncio.run(main(ap.parse_args()))
