#!/usr/bin/env python3
"""Visi: fotografa da vicino la testa di ogni pilota (fronte, 3/4, profilo) con la luce del gioco.
Uso: python3 tests/faces.py [--ids genti,nora] [--track tirana] [--out tests/out/visi.png] [--size 220] [--html altro.html] [--chrome PATH]
Con --guida fotografa il pilota mentre sterza a fondo e corre (testa, busto, capelli, vele).
Con --braccia inquadra braccia e volante: dritto, sterzo a destra, a sinistra, e da dietro a destra e a sinistra.
Con --portraits aggiunge accanto il ritratto 2D del menu, per confrontare lo stile.
"""
import asyncio, argparse, os, base64, io
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = r"""
async ([ids, views, W, H, guida, braccia]) => {
  const D = window.__xkDebug, C = window.__xkCore, A = C.A, R = A.R, sc = A.scene;
  window.__xkPause = true; await new Promise(r => setTimeout(r, 300));
  D.carica && await D.carica(ids); // i kart si scaricano a richiesta
  const all = D.karts, out = [], V = A.cam.position.constructor;
  const cam = A.cam.clone(); cam.fov = 22; cam.aspect = W / H; cam.near = 0.02; cam.far = 400; cam.updateProjectionMatrix();
  const keep = all.map(k => k.root.visible);
  R.setSize(W, H, false);
  for (const id of ids) {
    const i = C.ZB.findIndex(d => d.id === id); if (i < 0) continue;
    all.forEach(k => k.root.visible = false);
    const k = all[i]; k.root.visible = true;
    k.root.position.set(0, 300, 0); k.root.rotation.set(0, 0, 0);
    k.anim && k.anim(1, { speed: 0, steer: 0, wheelRot: 0 });
    k.root.updateMatrixWorld(true);
    const f = k.glb.face, o = k.glb.obj;
    const c = o.localToWorld(new V(f.x, f.y, f.z + f.rz * .3));
    let span = f.span * o.scale.x;
    if (braccia) { const u = k.glb.motion.vita.u, q = u.xvP.value, r = u.xvK.value.x; c.copy(o.localToWorld(new V(0, q.y - r * 1.1, q.z + r * 1.3))); span = 1; } // inquadratura uguale per tutti, sul volante
    const shots = [];
    for (const [a, el, st] of views) {
      const r = span * (braccia ? 4.6 : guida ? 4.6 : 2.9);
      if (guida) for (let q = 0; q < 25; q++) k.anim(2 + shots.length * 3 + q * .05, { speed: st ? 25 : 0, steer: st || 0, wheelRot: 0 });
      cam.position.set(c.x + Math.sin(a) * r, c.y + el * r, c.z + Math.cos(a) * r); cam.lookAt(c.x, c.y - (braccia ? 0 : span * .08), c.z);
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
        if a.init: await pg.add_init_script(a.init)
        await pg.goto('file://' + (a.html or os.path.join(ROOT, 'dist', 'index.html')) + '?unlock&q=' + a.q)  # qualità fissa: senza GPU il gioco sceglierebbe da solo la bassa
        await pg.wait_for_function('window.__xkDebug && window.__xkCore', timeout=400000)
        if a.track:
            await pg.evaluate(f"window.__xkCore.start('gara', 0, 'normale', '{a.track}')")
            await pg.wait_for_function('window.__game.race && window.__game.race.go', timeout=300000)
        ids = a.ids.split(',') if a.ids else await pg.evaluate("window.__xkCore.ZB.map(d=>d.id)")
        views = [[0, .1, 1], [0, .1, -1], [2.6, .25, 1]] if a.guida else [[.45, .55, 0], [.45, .55, 1], [.45, .55, -1], [-.6, .7, 1], [2.1, .6, 1], [2.1, .6, -1]] if a.braccia else [[0, 0.05], [0.7, 0.08], [1.45, 0.05]]
        S0 = a.size
        res = await pg.evaluate(JS, [ids, views, S0, S0, a.guida or a.braccia, a.braccia])
        cols = len(views) + (1 if a.portraits else 0)
        S = Image.new('RGB', (S0 * cols, S0 * len(res)), (30, 30, 40))
        for r, (id, shots) in enumerate(res):
            for c, d in enumerate(shots):
                im = Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'); S.paste(im, (c * S0, r * S0))
            if a.portraits:
                f = os.path.join(ROOT, 'assets', '04-game', 'images', id + '.webp')
                if os.path.exists(f): S.paste(Image.open(f).convert('RGB').resize((S0, S0)), (len(views) * S0, r * S0))
        os.makedirs(os.path.dirname(a.out), exist_ok=True); S.save(a.out); print('salvato', a.out, len(res), 'visi')
        print('\n'.join(errs) or 'nessun errore'); await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--ids'); ap.add_argument('--track')
ap.add_argument('--q', default='alta', help='qualità grafica: alta, media o bassa')
ap.add_argument('--out', default=os.path.join(ROOT, 'tests', 'out', 'visi.png')); ap.add_argument('--size', type=int, default=220)
ap.add_argument('--portraits', action='store_true'); ap.add_argument('--guida', action='store_true', help='sterzo a fondo nei due sensi e vento, davanti e da dietro'); ap.add_argument('--braccia', action='store_true', help='braccia e volante a fondo nei due sensi'); ap.add_argument('--gpu', action='store_true'); ap.add_argument('--chrome'); ap.add_argument('--init', help='JS da eseguire prima del gioco (prove)'); ap.add_argument('--html', help='un altro HTML da provare (default dist/index.html)')
asyncio.run(main(ap.parse_args()))
