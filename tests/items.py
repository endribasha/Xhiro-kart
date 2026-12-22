#!/usr/bin/env python3
"""Fotografa da vicino gli oggetti del gioco (bomba, aquila, melone, qeleshe, byrek...).
Uso: python3 tests/items.py [--chrome /opt/pw-browsers/chromium] [--out tests/out/oggetti.png] [--html altro.html]"""
import asyncio, argparse, os, base64, io
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = r"""async ([W,H]) => {
  const C = window.__xkCore, A = C.A, R = A.R, sc = A.scene, ob = window.__xkDebug.oggetti(), out = [];
  window.__xkPause = true; await new Promise(r => setTimeout(r, 300));
  const cam = A.cam.clone(); cam.fov = 30; cam.aspect = W / H; cam.near = .05; cam.far = 3000; cam.updateProjectionMatrix(); R.setSize(W, H, false);
  for (const k in ob) { let o; try { o = ob[k](); } catch (e) { out.push([k, null]); continue; }
    o.traverse(m => m.frustumCulled = false);
    const g = new sc.constructor.__proto__(); g.add(o); g.position.set(0, 300, 0); sc.add(g); g.updateMatrixWorld(true);
    let r = 0; o.traverse(m => { if (m.geometry) { m.geometry.computeBoundingSphere(); const b = m.geometry.boundingSphere, e = m.matrixWorld.elements; const s = Math.hypot(e[0], e[1], e[2]); r = Math.max(r, b.radius * s + Math.hypot(e[12], e[13] - 300, e[14]) * .5 + b.center.length() * s * .4); } });
    r = Math.min(Math.max(r, .5), 4);
    cam.position.set(r * 2.2, 300 + r * 1.7, r * 3.2); cam.lookAt(0, 300 + r * .25, 0); R.render(sc, cam); R.render(sc, cam);
    out.push([k, R.domElement.toDataURL('image/png')]); sc.remove(g); }
  return out; }"""
async def main(a):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox', '--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'], **({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': 900, 'height': 600}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + (a.html or os.path.join(ROOT, 'dist', 'index.html')) + '?unlock&q=alta')
        await pg.wait_for_function('window.__xkDebug && window.__xkCore', timeout=300000)
        res = await pg.evaluate(JS, [380, 320]); n = len(res); S = Image.new('RGB', (380 * 5, 320 * ((n + 4) // 5)))
        for i, (k, d) in enumerate(res):
            if d: S.paste(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'), (i % 5 * 380, i // 5 * 320))
            ImageDraw.Draw(S).text((i % 5 * 380 + 8, i // 5 * 320 + 6), k, fill=(0, 0, 0))
        S.save(a.out); print('salvato', a.out, n, '\n'.join(errs) or 'nessun errore'); await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--chrome'); ap.add_argument('--html'); ap.add_argument('--out', default=os.path.join(ROOT, 'tests', 'out', 'oggetti.png'))
asyncio.run(main(ap.parse_args()))
