#!/usr/bin/env python3
"""Misura la fluidità: tempo di avvio, shader compilati durante la gara (= scatti sulla TV), fotogrammi lenti, compiti lunghi.
Uso: python3 tests/perf.py [--track tirana] [--pilot teuta] [--secs 25] [--profile] [--chrome PATH] [--gpu] [--html FILE] [--q media]
Senza GPU (swiftshader) i tempi assoluti sono lenti: contano i salti rispetto alla mediana e gli shader nuovi a gara iniziata.
--profile salva anche un profilo CPU (tests/out/perf.cpuprofile) e stampa le funzioni più pesanti.
"""
import asyncio, argparse, os, json, time
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = """(() => {
  const A = window.__xkCore.A, R = A.R, t0 = performance.now(), out = window.__perf = { t0, frames: [], prog: [], long: [], ev: [], tex: [], geo: [] };
  R.info.autoReset = false; R.info.reset(); // somma di tutto il fotogramma (ombre, riflessi, effetti), azzerata qui sotto dopo il disegno del gioco
  let last = performance.now(), np = R.info.programs ? R.info.programs.length : 0, nt = R.info.memory.textures, ng = R.info.memory.geometries;
  out.prog.push([0, np]);
  const H = () => window.__xkCore.H;
  function f(now) {
    out.frames.push([now - t0, now - last, R.info.render.triangles, R.info.render.calls]); last = now; R.info.reset();
    const p = R.info.programs ? R.info.programs.length : 0;
    if (p !== np) { out.prog.push([now - t0, p]); np = p; }
    if (R.info.memory.textures !== nt) { out.tex.push([now - t0, R.info.memory.textures]); nt = R.info.memory.textures; }
    if (R.info.memory.geometries !== ng) { out.geo.push([now - t0, R.info.memory.geometries]); ng = R.info.memory.geometries; }
    if (!out.stop) requestAnimationFrame(f);
  }
  requestAnimationFrame(f);
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) out.long.push([e.startTime - t0, e.duration]); }).observe({ entryTypes: ['longtask'] }); } catch (e) {}
})()"""
async def main(a):
    async with async_playwright() as p:
        args = ['--no-sandbox', '--allow-file-access-from-files'] + ([] if a.gpu else ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        b = await p.chromium.launch(args=args, **({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': a.w, 'height': a.h}); errs = []
        pg.on('pageerror', lambda e: errs.append('ERRORE ' + str(e)[:300]))
        html = a.html or os.path.join(ROOT, 'dist', 'index.html')
        q = '&q=' + a.q if a.q else ''
        ids = ['skenderbeu', 'teuta', 'genti', 'alipasha', 'kulshedra', 'zana', 'babatomor', 'drangue', 'tereza', 'kostandini', 'qemali', 'boletini', 'shote', 'nora', 'mamica', 'jovanbregu', 'ollga', 'bukura']
        t0 = time.time(); await pg.goto('file://' + html + f'?unlock&bot&city={a.track}&char={ids.index(a.pilot)}' + q)
        await pg.wait_for_function('window.__xkCore && window.__xkCore.A', timeout=600000)
        await pg.evaluate(REC)
        boot = time.time() - t0
        nav = await pg.evaluate("performance.now()")
        info0 = await pg.evaluate("(()=>{const R=window.__xkCore.A.R;return {prog:R.info.programs.length,tex:R.info.memory.textures,geo:R.info.memory.geometries,q:window.__xkCore.A.Q.level,dpr:R.getPixelRatio()}})()")
        cdp = None
        if a.profile:
            cdp = await pg.context.new_cdp_session(pg); await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', {'interval': 500}); await cdp.send('Profiler.start')
        await pg.wait_for_function('window.__xkCore.H && window.__xkCore.H.go', timeout=600000)
        tgo = await pg.evaluate("performance.now()")
        await pg.wait_for_timeout(a.secs * 1000)
        res = await pg.evaluate("(()=>{window.__perf.stop=true;const R=window.__xkCore.A.R;return Object.assign({},window.__perf,{info:{prog:R.info.programs.length,tex:R.info.memory.textures,geo:R.info.memory.geometries,calls:R.info.render.calls,tri:R.info.render.triangles,q:window.__xkCore.A.Q.level,dpr:R.getPixelRatio()}})})()")
        go = tgo - res['t0']
        if cdp:
            prof = (await cdp.send('Profiler.stop'))['profile']
            os.makedirs(os.path.join(ROOT, 'tests', 'out'), exist_ok=True)
            json.dump(prof, open(os.path.join(ROOT, 'tests', 'out', 'perf.cpuprofile'), 'w'))
            nodes = {n['id']: n for n in prof['nodes']}; self_t = {}
            dts = prof['timeDeltas']; samples = prof['samples']
            for s, dt in zip(samples, dts):
                n = nodes[s]; cf = n['callFrame']; k = (cf['functionName'] or '(anon)') + ' :' + str(cf['lineNumber'] + 1)
                self_t[k] = self_t.get(k, 0) + dt
            tot = sum(self_t.values()) or 1
            print('--- funzioni più pesanti (tempo proprio) ---')
            for k, v in sorted(self_t.items(), key=lambda x: -x[1])[:25]: print(f'{v/tot*100:5.1f}%  {k}')
        await b.close()
    fr = [x[1] for x in res['frames'][2:] if x[0] > go + 1500]
    tris = [x[2] for x in res['frames'][2:] if x[0] > go + 1500]; calls = [x[3] for x in res['frames'][2:] if x[0] > go + 1500]
    late = [(round(t - go), n) for t, n in res['prog'] if t > go + 500]
    fr_s = sorted(fr); med = fr_s[len(fr_s)//2] if fr_s else 0
    spikes = [(round(x[0] - go), round(x[1])) for x in res['frames'][2:] if x[0] > go + 1500 and x[1] > max(3 * med, med + 60)]
    print(f'avvio fino al gioco pronto: {boot:.1f} s · qualità {info0["q"]} · dpr {info0["dpr"]}')
    print(f'shader: menu {info0["prog"]} · partenza {max([n for t, n in res["prog"] if t <= go + 500] or [0])} · fine {res["info"]["prog"]} · compilati a gara iniziata (ms dal via, totale): {late}')
    print(f'texture {info0["tex"]} → {res["info"]["tex"]} (salti {res["tex"][:12]}) · geometrie {info0["geo"]} → {res["info"]["geo"]}')
    print(f'fotogrammi {len(fr)} · mediana {med:.0f} ms · p95 {fr_s[int(len(fr_s)*.95)] if fr_s else 0:.0f} ms · max {max(fr) if fr else 0:.0f} ms · salti (>3× mediana) {len(spikes)}: {spikes[:15]}')
    print(f'compiti lunghi in gara: {len([1 for t, d in res["long"] if t > go])} · più lunghi: {sorted([round(d) for t, d in res["long"] if t > go])[-8:]}')
    print(f'disegno per fotogramma: triangoli media {sum(tris)/max(1,len(tris)):.0f} max {max(tris or [0])} · chiamate media {sum(calls)/max(1,len(calls)):.0f} · qualità a fine gara {res["info"]["q"]} dpr {res["info"]["dpr"]}')
    print('\n'.join(errs) or 'nessun errore JavaScript')
ap = argparse.ArgumentParser(); ap.add_argument('--track', default='tirana'); ap.add_argument('--pilot', default='teuta'); ap.add_argument('--secs', type=int, default=25)
ap.add_argument('--profile', action='store_true'); ap.add_argument('--chrome'); ap.add_argument('--gpu', action='store_true'); ap.add_argument('--html'); ap.add_argument('--q'); ap.add_argument('--w', type=int, default=960); ap.add_argument('--h', type=int, default=540)
asyncio.run(main(ap.parse_args()))
