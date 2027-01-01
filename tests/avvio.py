#!/usr/bin/env python3
"""Tempi di avvio: pagina → menu, scelta del pilota → pista → via, e quanti byte si scaricano. Serve la cartella dist/ con gzip, come il sito.
Uso: python3 tests/avvio.py [--dir dist] [--rete telefono|lenta|libera] [--cpu 4] [--giri 2] [--track tirana] [--q media]
  --dir    cartella da provare (per confrontare due versioni)
  telefono = 20 Mbit/s e 60 ms; lenta = 1,6 Mbit/s e 300 ms; libera = nessun limite
Il service worker è bloccato: le sue richieste sfuggirebbero al limite di rete.
Senza scheda grafica i secondi sono alti: conta il confronto tra due versioni misurate sulla stessa macchina."""
import asyncio, argparse, os, gzip, http.server, threading, functools, statistics as st
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RETI = {'telefono': (20, 60), 'lenta': (1.6, 300), 'libera': None}
inviati = [0]; zippati = {}
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def do_GET(self):
        f = self.translate_path(self.path)
        if os.path.isdir(f): f = os.path.join(f, 'index.html')
        if not os.path.isfile(f): return self.send_error(404)
        z = f.endswith(('.html', '.js', '.json')); k = (f, os.path.getmtime(f))
        if k not in zippati: d = open(f, 'rb').read(); zippati[k] = gzip.compress(d, 6) if z else d
        d = zippati[k]; inviati[0] += len(d)
        self.send_response(200); self.send_header('Content-Type', self.guess_type(f)); self.send_header('Content-Length', str(len(d)))
        if z: self.send_header('Content-Encoding', 'gzip')
        self.end_headers()
        try: self.wfile.write(d)
        except OSError: pass
async def giro(p, a, url):
    b = await p.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = await b.new_page(viewport={'width': 640, 'height': 360}, service_workers='block'); er = []; pg.on('pageerror', lambda e: er.append(str(e)[:200]))
    c = await pg.context.new_cdp_session(pg); await c.send('Network.enable')
    if RETI[a.rete]: m, l = RETI[a.rete]; await c.send('Network.emulateNetworkConditions', {'offline': False, 'latency': l, 'downloadThroughput': m * 125000, 'uploadThroughput': m * 125000})
    if a.cpu > 1: await c.send('Emulation.setCPUThrottlingRate', {'rate': a.cpu})
    inviati[0] = 0; await pg.goto(url + f'/index.html?unlock&nostat&noads&city=berat&q={a.q}', timeout=600000, wait_until='commit')
    await pg.wait_for_function('window.__game && window.__game.state==="title"', timeout=600000, polling=50)
    menu = await pg.evaluate('performance.now()'); mb = inviati[0]
    # come un giocatore: apre la scelta, prende un pilota, --pausa secondi per la città, poi via
    await pg.evaluate("document.getElementById('bRace').click()"); await pg.evaluate("window.__xkCore.L.pick(5)"); await pg.wait_for_timeout(1000); await pg.evaluate("document.getElementById('bGo').click()"); await pg.wait_for_timeout(a.pausa * 1000)
    await pg.evaluate(f"window.__t0=performance.now();window.__xkCore.start('gara',5,'normale','{a.track}')")
    await pg.wait_for_function("window.__game.state==='intro'||window.__game.state==='race'", timeout=600000, polling=50); pista = await pg.evaluate('performance.now()-window.__t0')
    await pg.wait_for_function('window.__game.race.go', timeout=600000, polling=50); via = await pg.evaluate('performance.now()-window.__t0')
    r = dict(menu=menu / 1e3, pista=pista / 1e3, via=via / 1e3, mb_menu=mb / 1048576, mb_via=inviati[0] / 1048576)
    await b.close(); print('  ' + ' · '.join(f'{k} {v:.1f}' for k, v in r.items()), er or '', flush=True); return r
async def main(a):
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=os.path.abspath(a.dir))); threading.Thread(target=s.serve_forever, daemon=True).start()
    async with async_playwright() as p: R = [await giro(p, a, f'http://127.0.0.1:{s.server_port}') for _ in range(a.giri)]
    m = {k: st.median(r[k] for r in R) for k in R[0]}
    print(f"{a.dir} · rete {a.rete} · cpu /{a.cpu} · {a.q}: menu {m['menu']:.1f} s ({m['mb_menu']:.1f} MiB) · scelta→pista {m['pista']:.1f} s · scelta→via {m['via']:.1f} s ({m['mb_via']:.1f} MiB in tutto)")
ap = argparse.ArgumentParser(); ap.add_argument('--dir', default=os.path.join(ROOT, 'dist')); ap.add_argument('--rete', default='telefono', choices=list(RETI)); ap.add_argument('--cpu', type=float, default=4)
ap.add_argument('--giri', type=int, default=2); ap.add_argument('--track', default='tirana'); ap.add_argument('--q', default='media'); ap.add_argument('--pausa', type=float, default=5); ap.add_argument('--chrome', default='/opt/pw-browsers/chromium')
asyncio.run(main(ap.parse_args()))
