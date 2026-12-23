#!/usr/bin/env python3
"""Musica di gara: canzone giusta per pista, parte da sola, giro, ultimo giro più veloce, pausa di rete, livello rispetto agli effetti. uso: musica.py [--piste a,b]"""
import asyncio, sys, http.server, threading, functools, os
from playwright.async_api import async_playwright
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dist'); chiesti = []
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if 'musica/' in self.path: chiesti.append(self.path)
        super().do_GET()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=D)); threading.Thread(target=srv.serve_forever, daemon=True).start()
MIS = """async()=>{const a=__game.audio,c=a.ctx,N=k=>{const n=c.createAnalyser();n.fftSize=2048;a.canali[k].connect(n);return n},m=N('musica'),e=N('effetti'),b=new Float32Array(2048),r=n=>{n.getFloatTimeDomainData(b);return b.reduce((s,x)=>s+x*x,0)/2048};let M=0,E=0;for(let i=0;i<60;i++){M+=r(m);E+=r(e);await new Promise(q=>setTimeout(q,100))}
const d=x=>+(10*Math.log10(x/60+1e-12)).toFixed(1);return {canzone:a.song,stato:c.state,suona:a.playing,musica_dB:d(M),effetti_dB:d(E),tempo:a.tempo}}"""
async def prova(b, pista, extra=''):
    if pista == 'boss': pista, extra = 'berat', '&mode=boss'
    pg = await b.new_page(viewport={'width': 320, 'height': 180}); er = []; pg.on('pageerror', lambda e: er.append(str(e)[:200]))
    await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html?unlock&nostat&noads&q=bassa&bot&autostart&skip&city={pista}&char=0{extra}'); await pg.wait_for_function("window.__game&&__game.state==='race'&&__game.race.go", timeout=90000)
    print(pista, await pg.evaluate(MIS), 'errori:', er or 'nessuno', flush=True); return pg
async def main():
    P = (sys.argv[2] if '--piste' in sys.argv else 'berat,tirana,theth').split(',')
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pp = await asyncio.gather(*[prova(b, x) for x in P]); pg = pp[0]
        await pg.evaluate("__game.audio.tempo=1.08"); await pg.wait_for_timeout(300); await pg.evaluate("__game.audio.setMusic(false)"); await pg.wait_for_timeout(300); print('musica spenta', await pg.evaluate("__game.audio.canali.musica.gain.value")); await pg.evaluate("__game.audio.setMusic(true)")
        print('pausa', await pg.evaluate("(async()=>{const a=__game.audio;a.suspend(true);await new Promise(r=>setTimeout(r,300));const x=a.ctx.state;a.suspend(false);await new Promise(r=>setTimeout(r,300));return [x,a.ctx.state]})()"))
        await pg.evaluate("__xkCore.menu()"); await pg.wait_for_timeout(300); print('menu: suona', await pg.evaluate("__game.audio.playing")); print('file chiesti', chiesti); await b.close()
asyncio.run(main())
