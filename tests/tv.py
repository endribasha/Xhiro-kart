#!/usr/bin/env python3
"""Prova la modalità TV dall'inizio alla fine: una TV e uno o due telefoni (finestre di Chromium) con un server PeerJS locale.
Controlla: collegamento, canale veloce, ritardo (ping), scelta del pilota, VIA, comandi che arrivano al kart,
ricollegamento automatico dopo un taglio (stesso posto), app installabile (manifest, service worker), schermata del codice.
Uso: python3 tests/tv.py --peerjs PERCORSO/peerjs [--chrome PATH] [--phones 2]
  il server PeerJS si installa una volta: cd /tmp/peer && npm i peer  (poi --peerjs /tmp/peer/node_modules/.bin/peerjs)
Screenshot in tests/out/tv-*.png (telefono: codice, lobby, joystick nei tre modi; TV: lobby con i telefoni).
"""
import asyncio, argparse, os, subprocess, threading, functools, http.server, time, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out')
PHONE = {'viewport': {'width': 844, 'height': 390}, 'device_scale_factor': 2, 'is_mobile': True, 'has_touch': True,
         'user_agent': 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36'}

def serve(port):
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.join(ROOT, 'dist'))
    h.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(('127.0.0.1', port), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s

async def wait(pg, js, t=60000): await pg.wait_for_function(js, timeout=t)

async def main(a):
    os.makedirs(OUT, exist_ok=True)
    web = serve(a.port)
    srv = subprocess.Popen([a.peerjs, '--port', str(a.peerport), '--host', '127.0.0.1', '--path', '/'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    base = f'http://127.0.0.1:{a.port}'; ph = f'peerhost=127.0.0.1:{a.peerport}'
    ok = []; bad = []
    def check(c, msg): (ok if c else bad).append(msg); print(('OK   ' if c else 'NO   ') + msg)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-features=WebRtcHideLocalIpsWithMdns', '--autoplay-policy=no-user-gesture-required'],
                                        **({'executable_path': a.chrome} if a.chrome else {}))
            tvc = await b.new_context(viewport={'width': 1280, 'height': 720}); tv = await tvc.new_page(); errs = []
            tv.on('pageerror', lambda e: errs.append('TV: ' + str(e)[:200]))
            await tv.goto(f'{base}/index.html?tv&unlock&{ph}')
            await wait(tv, "document.querySelector('#mpLobby .code') && document.querySelector('#mpLobby .code').textContent.length===4 && /Pronto/.test(document.querySelector('#mpLobby .st').textContent)", 180000)
            code = await tv.evaluate("window.__mp.debug.code()"); print('codice TV', code)
            phones = []
            for i in range(a.phones):
                c = await b.new_context(**PHONE); pg = await c.new_page()
                pg.on('pageerror', lambda e, i=i: errs.append(f'telefono {i}: ' + str(e)[:200]))
                t0 = time.time(); await pg.goto(f'{base}/pad/?pad={code}&{ph}')
                await wait(pg, "window.__xkPad && window.__xkPad.state().linked && document.querySelector('#pad .lobby.xon')")
                check(True, f'telefono {i + 1} collegato in {time.time() - t0:.1f} s')
                phones.append((c, pg))
            pg = phones[0][1]
            await wait(pg, "window.__xkPad.state().fast && window.__xkPad.state().rtt>0", 15000)
            st = await pg.evaluate("window.__xkPad.state()")
            check(st['fast'], f"canale veloce aperto, ritardo andata e ritorno {st['rtt']} ms")
            await wait(tv, "window.__mp.debug.pads()[0] && window.__mp.debug.pads()[0].rtt>0", 10000)
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=os.path.join(OUT, 'tv-telefono-lobby.png'))
            await tv.screenshot(path=os.path.join(OUT, 'tv-lobby.png'))
            # taglio nella lobby (la TV qui non disegna: misura del solo collegamento)
            q = phones[-1][1]; slot = len(phones) - 1
            await tv.evaluate(f"window.__mp.debug.kick({slot})")
            await wait(q, "!window.__xkPad.state().linked", 5000); t0 = time.time()
            await wait(q, "window.__xkPad.state().linked && window.__xkPad.state().fast", 20000)
            d = await tv.evaluate(f"window.__mp.debug.pads()[{slot}]")
            check(d['on'] and time.time() - t0 < 3, f'lobby: telefono {slot + 1} tagliato e ricollegato da solo in {time.time() - t0:.1f} s, stesso posto')
            # piloti: telefono 1 sceglie Teuta (1), telefono 2 Genti (2); il capo parte
            for i, (c, q) in enumerate(phones): await q.click(f'#pad .lobby .ch[data-i="{i + 1}"]')
            await wait(tv, f"window.__mp.debug.pads().filter(p=>p&&p.ch!=null).length==={len(phones)}", 10000)
            await pg.click('#pad .lobby .go')
            for i, (c, q) in enumerate(phones): await wait(q, "window.__xkPad.state().ctl", 600000)
            check(True, 'VIA: i telefoni mostrano il joystick')
            await wait(tv, "window.__xkCore.Z==='race'", 600000)
            # comandi: tieni DESTRA e SALTA sul telefono 1, il kart del giocatore 1 deve sterzare
            box = await pg.locator('#pad .k.r').bounding_box()
            await pg.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2); await pg.mouse.down()
            await wait(tv, "window.__mp.debug.pads()[0].s===1 && window.__xkCore.H.players[0].input.steer===1", 5000)
            check(True, 'DESTRA tenuta: sterzo 1 sul kart del giocatore 1')
            await pg.screenshot(path=os.path.join(OUT, 'tv-telefono-joystick.png'))
            await pg.mouse.up()
            await wait(tv, "window.__mp.debug.pads()[0].s===0", 5000)
            hc0 = (await tv.evaluate("window.__mp.debug.pads()[0]"))['hc']
            box = await pg.locator('#pad .k.hop').bounding_box()
            await pg.mouse.click(box['x'] + 40, box['y'] + 40)
            await wait(tv, f"window.__mp.debug.pads()[0].hc==={hc0 + 1}", 5000)
            check(True, 'SALTA: la pressione arriva (contatore)')
            n0 = (await tv.evaluate("window.__mp.debug.pads()[0]"))['n']; await tv.wait_for_timeout(3000); n1 = (await tv.evaluate("window.__mp.debug.pads()[0]"))['n']
            check((n1 - n0) / 3 > 40, f"flusso costante sul canale veloce: {(n1 - n0) / 3:.0f} pacchetti al secondo")
            # modi di guida: scorri (trascinando) e inclina
            await pg.click('#pad .mode')
            box = await pg.locator('#pad .drag').bounding_box(); cx, cy = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
            await pg.mouse.move(cx, cy); await pg.mouse.down(); await pg.mouse.move(cx - box['width'] * 0.18, cy, steps=4)
            await wait(tv, "window.__mp.debug.pads()[0].s<-0.5", 5000)
            check(True, f"modo Scorri: sterzo {(await tv.evaluate('window.__mp.debug.pads()[0].s')):.2f} trascinando a sinistra")
            await pg.screenshot(path=os.path.join(OUT, 'tv-telefono-scorri.png'))
            await pg.mouse.up()
            await pg.click('#pad .mode'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=os.path.join(OUT, 'tv-telefono-inclina.png'))
            await pg.click('#pad .mode')
            # taglio della connessione: il telefono si ricollega da solo e torna nello stesso posto (kart)
            await tv.evaluate("window.__mp.debug.kick(0)")
            await wait(pg, "window.__xkPad.state().relink || !window.__xkPad.state().linked", 5000)
            t0 = time.time()
            await wait(pg, "window.__xkPad.state().linked && window.__xkPad.state().ctl && !window.__xkPad.state().relink", 20000)
            d = await tv.evaluate("window.__mp.debug.pads()[0]")
            check(d['on'] and d['ch'] == 1, f'ricollegato da solo in {time.time() - t0:.1f} s, stesso posto e stesso pilota')
            await wait(pg, "window.__xkPad.state().fast", 10000)
            check(True, 'dopo il ricollegamento il canale veloce è di nuovo aperto')
            # app installabile: manifest, icone, service worker
            man = await pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json())")
            check(man.get('display') == 'fullscreen' and len(man.get('icons', [])) >= 3, f"manifest: {man.get('short_name')}, {len(man['icons'])} icone")
            sw = await pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>!!r)")
            check(sw, 'service worker registrato')
            # schermata del codice: app aperta senza codice e senza TV ricordata
            c2 = await b.new_context(**PHONE); q2 = await c2.new_page()
            await q2.goto(f'{base}/pad/?{ph}')
            await wait(q2, "document.querySelector('#pad .conn.xon .form') && getComputedStyle(document.querySelector('#pad .conn .form')).display!=='none'", 10000)
            await q2.screenshot(path=os.path.join(OUT, 'tv-telefono-codice.png'))
            await q2.fill('#pad .cin', code.lower())
            await wait(q2, "window.__xkPad.state().linked", 20000)
            check(True, 'codice scritto a mano: collegato')
            await q2.close()
            await tv.wait_for_timeout(1500)
            await tv.screenshot(path=os.path.join(OUT, 'tv-gara.png'))
            for e in errs: check(False, e)
            await b.close()
    finally:
        srv.terminate(); web.shutdown()
    print(f'\n{len(ok)} controlli riusciti, {len(bad)} falliti')
    return not bad

ap = argparse.ArgumentParser(); ap.add_argument('--peerjs', required=True); ap.add_argument('--chrome'); ap.add_argument('--phones', type=int, default=2)
ap.add_argument('--port', type=int, default=8123); ap.add_argument('--peerport', type=int, default=9000)
raise SystemExit(0 if asyncio.run(main(ap.parse_args())) else 1)
