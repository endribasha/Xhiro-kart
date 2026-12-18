"""Poster verticali (1080x1920) per i social: immagine generata (senza scritte) + logo, titolo e invito, con i font del gioco.

python3 tools/poster.py promo/poster/1-kucedra-raw.png "KUSH E MUND|KUÇEDRËN?" promo/poster/1-kucedra.png 230
(l'ultimo numero sposta l'immagine in basso di N pixel, per lasciare libero ciò che sta sotto il titolo)
Il titolo va a capo dove c'è |. Le immagini generate stanno in promo/poster/ (ignorata da git).
"""
import asyncio, base64, os, sys
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(__file__))
from clickbait import FONTS, BADGE  # noqa: E402

def uri(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()

async def main(src, title, out, shift='0', sub='LUAJ FALAS · LINK NË BIO'):
    lines = '<br>'.join(title.split('|'))
    html = f'''<!doctype html><meta charset="utf-8"><style>{FONTS}
    body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#111}}
    .bg{{position:absolute;left:0;top:{int(shift)}px;width:1080px}}
    .top{{position:absolute;left:0;right:0;top:0;height:{int(shift)+460}px;background:linear-gradient(#000 0,#000 {int(shift)+290}px,#0000)}}
    .bot{{position:absolute;left:0;right:0;bottom:0;height:420px;background:linear-gradient(#0000,#000c)}}
    .logo{{position:absolute;left:50%;top:44px;width:230px;transform:translateX(-50%) rotate(-6deg);filter:drop-shadow(0 8px 0 #0006)}}
    h1{{position:absolute;left:40px;right:40px;top:300px;margin:0;text-align:center;font:400 118px/1.02 'Luckiest Guy';color:#FFC93C;
       -webkit-text-stroke:10px #1a1a1a;paint-order:stroke fill;text-shadow:0 10px 0 #1a1a1a,0 0 40px #000a;letter-spacing:1px}}
    .pill{{position:absolute;left:50%;bottom:96px;transform:translateX(-50%);white-space:nowrap;background:#FFC93C;color:#1a1a1a;
       font:400 54px/1 'Luckiest Guy';padding:26px 46px 18px;border:7px solid #1a1a1a;border-radius:60px;box-shadow:0 10px 0 #1a1a1a}}
    </style><img class="bg" src="{uri(src, 'image/png')}"><div class="top"></div><div class="bot"></div>
    <img class="logo" src="{BADGE}"><h1>{lines}</h1><div class="pill">{sub}</div>'''
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.set_content(html); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=out); await b.close()
    print('->', out)

if __name__ == '__main__':
    asyncio.run(main(*sys.argv[1:]))
