#!/usr/bin/env python3
"""Studio: fotografa tutti i kart uno per uno (fianco, 3/4, dietro) con la luce del gioco.
Uso: python3 tests/studio.py [--ids genti,nora] [--night] [--spin 0.0] [--out tests/out/studio.png]
  --night   luce della notte (preset dell'ambiente notturno)
  --spin    rotazione delle ruote (radianti di percorso) per controllare che girino
Salva un foglio unico con tutti i kart.
"""
import asyncio, argparse, os, base64, io
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = r"""
async ([ids, views, night, spin, W, H]) => {
  const D = window.__xkDebug, C = window.__xkCore, A = C.A, R = A.R, sc = A.scene;
  window.__xkPause = true; await new Promise(r => setTimeout(r, 300));
  D.carica && await D.carica(ids); // i kart si scaricano a richiesta
  const all = D.karts, out = [];
  const cam = A.cam.clone(); cam.fov = 28; cam.aspect = W / H; cam.near = 0.05; cam.far = 400; cam.updateProjectionMatrix();
  const keep = all.map(k => k.root.visible);
  const P0 = [0, 0, 0]; let base = null;
  // tutto il resto della scena resta: usiamo un punto vuoto lontano dalla città
  if (night && C.L && A.setEnv) {}
  R.setSize(W, H, false);
  for (const id of ids) {
    const i = C.ZB.findIndex(d => d.id === id); if (i < 0) continue;
    all.forEach(k => k.root.visible = false);
    const k = all[i]; k.root.visible = true;
    k.root.position.set(0, 300, 0); k.root.rotation.set(0, 0, 0);
    k.anim && k.anim(1, { speed: 0, steer: 0, wheelRot: spin });
    const shots = [];
    for (const [a, el, r] of views) {
      cam.position.set(Math.sin(a) * r, 300 + 1.4 + el * r, Math.cos(a) * r); cam.lookAt(0, 300 + (views[0][2] < 6 ? 0.6 : 1.1), 0);
      k.lod && k.lod(cam.position);  // gomme come in gara a questa distanza
      R.render(sc, cam); shots.push(R.domElement.toDataURL('image/png'));
    }
    out.push([id, shots]);
  }
  all.forEach((k, j) => k.root.visible = keep[j]);
  return out;
}"""
async def main(a):
    async with async_playwright() as p:
        args = ['--no-sandbox', '--allow-file-access-from-files'] + ([] if a.gpu else ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        b = await p.chromium.launch(args=args, **({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': 900, 'height': 600}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.on('console', lambda m: 'kart 3D' in m.text and errs.append(m.text[:200]))
        if a.init: await pg.add_init_script(a.init)
        await pg.goto('file://' + (a.html or os.path.join(ROOT, 'dist', 'index.html')) + '?unlock&q=' + a.q)  # qualità fissa: senza GPU il gioco sceglierebbe da solo la bassa
        await pg.wait_for_function('window.__xkDebug && window.__xkCore', timeout=400000)
        if a.track:
            await pg.evaluate(f"window.__xkCore.start('gara', 0, 'normale', '{a.track}')")
            await pg.wait_for_function('window.__game.race && window.__game.race.go', timeout=300000)
        ids = a.ids.split(',') if a.ids else await pg.evaluate("window.__xkCore.ZB.map(d=>d.id)")
        views = [[2.4, 0.02, 4.6], [0.6, 0.02, 4.6], [3.1416, 0.1, 5.2]] if a.close else [[1.5708, 0.12, 7.5], [0.75, 0.22, 7.5], [3.1416, 0.25, 7.5]]
        if a.ring: views = [[k * 6.2832 / 6, 0.15, 7.5] for k in range(6)]
        res = await pg.evaluate(JS, [ids, views, a.night, a.spin, 360, 240])
        cols = len(views); S = Image.new('RGB', (360 * cols, 240 * len(res)), (30, 30, 40))
        for r, (id, shots) in enumerate(res):
            for c, d in enumerate(shots):
                im = Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'); S.paste(im, (c * 360, r * 240))
        os.makedirs(os.path.dirname(a.out), exist_ok=True); S.save(a.out); print('salvato', a.out, len(res), 'kart')
        print('\n'.join(errs) or 'nessun errore'); await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--ids'); ap.add_argument('--night', action='store_true'); ap.add_argument('--spin', type=float, default=0.0)
ap.add_argument('--q', default='alta', help='qualità grafica: alta, media o bassa')
ap.add_argument('--track', default=None, help='fotografa con la luce di questa pista (avvia una gara)')
ap.add_argument('--out', default=os.path.join(ROOT, 'tests', 'out', 'studio.png')); ap.add_argument('--close', action='store_true', help='inquadrature ravvicinate sulle ruote'); ap.add_argument('--ring', action='store_true', help='6 viste tutto intorno (per la luce)'); ap.add_argument('--gpu', action='store_true'); ap.add_argument('--chrome')
ap.add_argument('--init', help='JS da eseguire prima del gioco (prove)'); ap.add_argument('--html', help='un altro HTML da provare (default dist/index.html)')
asyncio.run(main(ap.parse_args()))
