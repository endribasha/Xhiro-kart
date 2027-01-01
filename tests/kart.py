#!/usr/bin/env python3
"""Kart a richiesta: gara, cambio pilota, coppa, boss, tempo, burrasca, TV a 4, rete lenta, file che mancano o rete assente.
Uso: python3 tests/kart.py [--solo gara,coppa,...] [--q media]   (serve dist/ già costruita)"""
import asyncio, argparse, os, re, http.server, threading, functools
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'tests', 'out')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=os.path.join(ROOT, 'dist'))); threading.Thread(target=srv.serve_forever, daemon=True).start()
NO = []
def ok(c, t): print(('  OK  ' if c else '  NO  ') + t, flush=True); c or NO.append(t)
STATO = """()=>{const c=__xkCore,g=__game,k=__xkDebug.karts;return {z:c.Z,pista:c.city.id,sq:c.H.karts.map(x=>x.def.id),vis:c.H.karts.every(x=>x.model===k[x.ch]&&x.model.glb&&x.model.root.visible),
 mem:k.filter(x=>!x.vuoto).length,t:c.H.raceTime,prog:c.A.R.info.programs.length,velo:!document.getElementById('loading').classList.contains('off')}}"""
class Prova:
    def __init__(s, b, a): s.b, s.a = b, a
    async def apri(s, x='', vp=(640, 360)):
        s.pg = await s.b.new_page(viewport={'width': vp[0], 'height': vp[1]}, service_workers='block'); s.er = []; s.chiesti = []
        s.pg.on('pageerror', lambda e: s.er.append(str(e)[:250])); s.pg.on('request', lambda r: 'kart/' in r.url and s.chiesti.append(re.search(r'kart/(\w+)', r.url)[1]))
        await s.pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html?unlock&nostat&noads&q={s.a.q}&city=berat{x}')
    async def menu(s): await s.pg.wait_for_function("window.__game&&__game.state==='title'", timeout=120000)
    async def via(s, *arg):
        await s.pg.evaluate("a=>__xkCore.start(...a)", list(arg)); return await s.gara()
    async def gara(s):
        await s.pg.wait_for_function("window.__game&&__game.state==='race'&&__game.race.go&&__game.race.raceTime>.3", timeout=200000); return await s.pg.evaluate(STATO)
    async def fine(s, nome): ok(not s.er, f'nessun errore JavaScript {s.er or ""}'); await s.pg.screenshot(path=f'{OUT}/kart-{nome}.png'); await s.pg.close()
async def gara(p):
    await p.apri(); await p.menu(); ok(len(p.chiesti) == 0, 'menu pronto senza aver chiesto kart'); ok(await p.pg.evaluate("__xkCore.portraits.length===18&&__xkCore.portraits.every(x=>/^data:image/.test(x))"), '18 ritratti illustrati')
    await p.pg.evaluate("document.getElementById('bRace').click()"); await p.pg.wait_for_timeout(1500); n = len(set(p.chiesti))
    for k in (3, 4, 5): await p.pg.evaluate(f"__xkCore.L.pick({k})")
    await p.pg.wait_for_function("!__xkDebug.karts[5].vuoto", timeout=60000); ok(len(set(p.chiesti)) <= n + 1, f'pilota scelto caricato subito, chi si scorre no: {p.chiesti}')
    await p.pg.evaluate("document.getElementById('bGo').click()"); await p.pg.wait_for_timeout(2500); att = set(p.chiesti); ok(len(att) in (8, 9), f'scelta della città: 7 rivali scaricati in anticipo ({len(att)} kart)'); ok((await p.pg.evaluate(STATO))['mem'] <= n + 1, 'e non ancora costruiti')
    s = await p.via('gara', 5, 'normale', 'berat'); ok(set(p.chiesti) == att and set(s['sq']) <= att, 'alla partenza niente altro da scaricare'); ok(s['vis'] and len(set(s['sq'])) == 8 and not s['velo'], f'8 kart in pista {s["sq"]}'); ok(len(set(p.chiesti)) <= n + 8, f'chiesti {len(set(p.chiesti))} kart')
    await p.pg.wait_for_timeout(6000); s2 = await p.pg.evaluate(STATO); ok(s2['prog'] == s['prog'], f'nessuno shader in gara ({s["prog"]} → {s2["prog"]})')
    # un pilota guardato nel menu che arriva a gara iniziata non si costruisce
    await p.pg.evaluate("__xkCore.carica(__xkDebug.karts.findIndex(x=>x.vuoto))"); await p.pg.wait_for_timeout(2500); ok((await p.pg.evaluate(STATO))['mem'] == s['mem'], 'in gara non si costruiscono kart')
    await p.pg.screenshot(path=f'{OUT}/kart-gara.png'); m = s['mem']
    k = await p.pg.evaluate("(window.__m5=__xkDebug.karts[5],__xkDebug.karts.findIndex(x=>x.vuoto))"); prima = set(p.chiesti)
    s = await p.via('gara', k, 'normale', 'berat'); ok(s['vis'] and len(s['sq']) == 8, f'cambio pilota: {s["sq"]}'); ok(await p.pg.evaluate("__m5===__xkDebug.karts[5]"), f'kart già caricati tenuti ({m} → {s["mem"]})'); ok(len(p.chiesti) == len(set(p.chiesti)), 'nessun kart scaricato due volte')
    await p.pg.wait_for_timeout(4000); s2 = await p.pg.evaluate(STATO); ok(s2['prog'] == s['prog'], f'nessuno shader nella seconda gara ({s["prog"]} → {s2["prog"]})')
    await p.fine('cambio')
async def coppa(p):
    await p.apri(); await p.menu(); s = await p.via('coppa', 2, 'normale'); r0 = s['sq']; ok(s['vis'] and len(r0) == 8, f'gara 1 a {s["pista"]}'); n = len(p.chiesti)
    await p.pg.evaluate("__game.cup.race=1"); await p.pg.evaluate("__xkCore.H.raceTime=0"); await p.pg.evaluate("__xkCore.start('coppa',2,'normale')"); await p.pg.wait_for_function("__xkCore.Z==='intro'", timeout=100000)
    s = await p.gara(); ok(s['vis'] and sorted(s['sq']) == sorted(r0), f'gara 2 a {s["pista"]}, stessi piloti'); ok(len(p.chiesti) == n, 'niente da scaricare alla seconda gara'); await p.fine('coppa')
async def altri(p):
    await p.apri(); await p.menu(); s = await p.via('boss', 2, 'normale'); ok(s['vis'] and len(s['sq']) == 2, f'boss {s["sq"]}')
    s = await p.via('tempo', 7, 'normale', 'berat'); ok(s['vis'] and s['sq'] and len(s['sq']) == 1, f'a tempo {s["sq"]}')
    s = await p.via('gara', 1, 'normale', 'pogradecstuhi'); ok(s['vis'] and 'kulshedra' in s['sq'], f'burrasca {s["sq"]}')
    await p.pg.evaluate("__xkCore.menu()"); await p.pg.wait_for_timeout(1500); ok((await p.pg.evaluate(STATO))['z'] == 'title', 'ritorno al menu'); await p.fine('menu')
async def tv(p):
    await p.apri('&mptest=4', (1280, 720)); s = await p.gara(); ok(s['vis'] and len(s['sq']) == 8 and await p.pg.evaluate("__xkCore.H.players.length") == 4, f'TV a 4 {s["sq"]}'); ok(s['sq'][:4] == ['genti', 'kulshedra', 'zana', 'nora'], 'ogni giocatore ha il suo pilota')
    await p.pg.wait_for_timeout(4000); s2 = await p.pg.evaluate(STATO); ok(s2['prog'] == s['prog'], f'nessuno shader in gara ({s["prog"]} → {s2["prog"]})'); await p.fine('tv')
async def lenta(p):
    await p.apri(); await p.menu(); c = await p.pg.context.new_cdp_session(p.pg); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 300, 'downloadThroughput': 200000, 'uploadThroughput': 90000})
    await p.pg.evaluate("window.__t=performance.now();void __xkCore.start('gara',5,'normale','berat')"); await p.pg.wait_for_timeout(9000); await p.pg.screenshot(path=f'{OUT}/kart-attesa.png'); print('     scritta:', await p.pg.evaluate("document.getElementById('loadSub').textContent"))
    await p.pg.wait_for_function("__xkCore.Z==='intro'", timeout=200000); t = await p.pg.evaluate("(performance.now()-__t)/1e3"); s = await p.gara(); ok(s['vis'] and len(s['sq']) == 8, f'1,6 Mbit/s: pronta in {t:.0f} s, {s["sq"]}'); ok(len(p.chiesti) == len(set(p.chiesti)), 'nessun tentativo in più: lenta non vuol dire ferma'); await p.fine('lenta')
async def guasti(p):
    await p.apri(); await p.menu(); rotti = {'zana'}; conta = {}
    ids = await p.pg.evaluate("__xkCore.ZB.map(c=>c.id)")
    async def filtro(r):
        i = re.search(r'kart/(\w+)', r.request.url)[1]; conta[i] = conta.get(i, 0) + 1
        if 'tutti' in rotti or i in rotti or i == 'nora' and conta[i] < 3: await (r.abort() if conta[i] % 2 else r.fulfill(status=200, body='<html>non trovato</html>'))
        else: await r.continue_()
    await p.pg.route('**/kart/*', filtro)
    s = await p.via('gara', ids.index('nora'), 'normale', 'berat'); ok(s['sq'][0] == 'nora' and s['vis'] and conta['nora'] == 3, f'due errori poi arriva: {conta["nora"]} tentativi')
    s = await p.via('gara', ids.index('zana'), 'normale', 'berat'); ok(s['vis'] and len(set(s['sq'])) == 8 and 'zana' not in s['sq'], f'pilota che manca: si corre con {s["sq"][0]}')
    await p.pg.wait_for_function("/non si è caricato|didn't load/.test(document.getElementById('toast').textContent)", timeout=60000); ok(True, 'avviso: ' + await p.pg.evaluate("document.getElementById('toast').textContent"))
    await p.pg.evaluate(f"__game.newCup({ids.index('teuta')},'normale',0);(()=>{{const J=__game.cup,z={ids.index('zana')};if(!J.roster.includes(z)){{delete J.pts[J.roster[7]];J.roster[7]=z}}J.roster.forEach((k,n)=>J.pts[k]=10-n);J.race=1;window.__pz=J.pts[z]}})()")
    s = await p.via('coppa', ids.index('teuta'), 'normale'); r = await p.pg.evaluate("({n:__game.cup.roster.length,p:Object.keys(__game.cup.pts).length,ok:__game.cup.roster.every(k=>__game.cup.pts[k]>0),s:Object.values(__game.cup.pts).includes(__pz)})")
    ok(s['vis'] and 'zana' not in s['sq'] and len(s['sq']) == 8 and r['n'] == 8 and r['p'] == 8 and r['ok'] and r['s'], f'coppa: il sostituto eredita i punti {r}'); await p.pg.close()
    await p.apri(); await p.menu(); rotti.add('tutti'); await p.pg.route('**/kart/*', filtro); await p.pg.evaluate("void __xkCore.start('gara',0,'normale','berat')")
    await p.pg.wait_for_function("/non arrivano|can't load/.test(document.getElementById('loadSub').textContent)", timeout=90000); ok(True, 'senza rete: avviso'); await p.pg.wait_for_function("__xkCore.Z==='title'&&document.getElementById('loading').classList.contains('off')", timeout=20000); ok(True, 'e ritorno al menu')
    rotti.clear(); s = await p.via('gara', 0, 'normale', 'berat'); ok(s['vis'] and s['sq'][0] == ids[0], 'tornata la rete si gioca'); await p.fine('guasti')
    # TV: manca il kart di un giocatore
    await p.apri('&mptest=4', (1280, 720)); rotti.add('kulshedra'); await p.pg.route('**/kart/*', filtro); s = await p.gara(); ok(s['vis'] and len(s['sq']) == 8 and s['sq'][0] == 'genti' and s['sq'][1] != 'kulshedra' and s['sq'][2:4] == ['zana', 'nora'], f'TV: cambia solo chi manca {s["sq"][:4]}'); await p.fine('tv-guasto')
async def main(a):
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as pw:
        for f in (gara, coppa, altri, tv, lenta, guasti):
            if a.solo and f.__name__ not in a.solo.split(','): continue
            print(f.__name__); b = await pw.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
            try: await f(Prova(b, a))
            except Exception as e: ok(False, f'{f.__name__}: {str(e)[:300]}')
            await b.close()
    print('TUTTO BENE' if not NO else f'{len(NO)} PROBLEMI')
ap = argparse.ArgumentParser(); ap.add_argument('--solo'); ap.add_argument('--q', default='media'); ap.add_argument('--chrome', default='/opt/pw-browsers/chromium'); asyncio.run(main(ap.parse_args()))
