#!/usr/bin/env python3
"""Prova automatica: apre dist/index.html, fa partire una gara e salva screenshot in tests/out/.
Uso: python3 tests/play.py --pilot genti --track tirana [--pilot jovanbregu ...] [--secs 8] [--close]
  --close   telecamera vicina al kart del giocatore (per guardare ruote e materiali)
Richiede: pip install playwright && python3 -m playwright install chromium
Nota: senza GPU il gioco gira lento (tempo di gioco più lento del reale); su un PC vero è molto più veloce.
"""
import asyncio, argparse, os, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOSE = """(()=>{const g=window.__game,D=g.camC; D.update=()=>{const P=g.race.player,c=D.cam; const s=Math.sin(P.yaw),co=Math.cos(P.yaw);
 c.position.set(P.pos.x+co*3.2+s*3.5,P.pos.y+2.2,P.pos.z-s*3.2+co*3.5); c.lookAt(P.pos.x,P.pos.y+1.1,P.pos.z);};})()"""
async def main(a):
    os.makedirs(os.path.join(ROOT, 'tests', 'out'), exist_ok=True)
    async with async_playwright() as p:
        args = ['--no-sandbox', '--allow-file-access-from-files'] + ([] if a.gpu else ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        b = await p.chromium.launch(args=args, **({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': 1100, 'height': 620}); errs = []
        pg.on('pageerror', lambda e: errs.append('ERRORE ' + str(e)[:300]))
        url = 'file://' + os.path.join(ROOT, 'dist', 'index.html') + '?unlock&q=' + a.q  # qualità fissa: senza GPU il gioco sceglierebbe da solo la bassa
        for who in a.pilot:
            await pg.goto(url); await pg.wait_for_function('window.__game && window.__xkCore', timeout=400000)
            ids = await pg.evaluate("window.__xkCore.ZB.map(c=>c.id)")
            if who not in ids: print('pilota sconosciuto', who, ids); continue
            await pg.evaluate(f"window.__xkCore.start('gara', {ids.index(who)}, 'normale', '{a.track}')")
            await pg.wait_for_function('window.__game.race && window.__game.race.go', timeout=300000)
            await pg.wait_for_timeout(a.secs * 1000)
            if a.close: await pg.evaluate(CLOSE); await pg.wait_for_timeout(600)
            f = os.path.join(ROOT, 'tests', 'out', f'{who}_{a.track}{"_close" if a.close else ""}.png'); await pg.screenshot(path=f); print('salvato', f)
        print('\n'.join(errs) or 'nessun errore JavaScript'); await b.close()
ap = argparse.ArgumentParser(); ap.add_argument('--pilot', action='append', default=None); ap.add_argument('--track', default='tirana')
ap.add_argument('--q', default='alta', help='qualità grafica: alta, media o bassa')
ap.add_argument('--secs', type=int, default=8); ap.add_argument('--close', action='store_true'); ap.add_argument('--gpu', action='store_true', help='usa la GPU (PC vero)')
ap.add_argument('--chrome', default=None, help='percorso di Chrome se serve')
a = ap.parse_args(); a.pilot = a.pilot or ['skenderbeu']; asyncio.run(main(a))
