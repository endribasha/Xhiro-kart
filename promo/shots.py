import asyncio, json, sys
from playwright.async_api import async_playwright
HTML='/home/user/xhiro-kart/dist/index.html'; OUT='/tmp/claude-0/s/671134871394/scratchpad/ig/shots/'
PLAN=[('theth','Nora e Kelmendit'),('prizren','Shote Galica'),('shkoder','Genti'),('kruje','Skënderbeu'),('tirana','Nënë Tereza'),('durres','Teuta'),('pogradec','Kuçedra'),('berat','Baba Tomor'),('valona','Ismail Qemali'),('gjirokaster','Ali Pashë'),('ksamil','Zana'),('gumenica','Drangue')]
only=sys.argv[1].split(',') if len(sys.argv)>1 else None
async def main():
    import os; os.makedirs(OUT,exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':1520,'height':1000}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://'+HTML+'?unlock&q=alta'); await pg.wait_for_function('window.__xkCore', timeout=600000)
        names = await pg.evaluate("window.__xkCore.ZB.map(z=>z.name)")
        for t,h in PLAN:
            if only and t not in only: continue
            idx = next(i for i,n in enumerate(names) if n.replace('ç','c').lower()==h.replace('ç','c').lower() or n==h)
            await pg.evaluate(f"window.__xkCore.start('gara', {idx}, 'normale', '{t}')")
            await pg.wait_for_function('window.__game.race && window.__game.race.go', timeout=400000)
            await pg.evaluate('window.__game.race.bot = true')
            await pg.add_style_tag(content='*{visibility:hidden!important} canvas.xkbig{visibility:visible!important}')
            await pg.evaluate("document.querySelectorAll('canvas').forEach(c=>{if(c.clientWidth>900)c.classList.add('xkbig')})")
            for s in (5,10,16):
                await pg.wait_for_function(f'window.__game.race.raceTime >= {s}', timeout=900000, polling=200)
                await pg.screenshot(path=f'{OUT}{t}-{s}.png')
            await pg.evaluate("document.querySelectorAll('style').forEach(s=>{if(s.textContent.startsWith('*{visibility:hidden'))s.remove()})")
            await pg.evaluate("window.__xkCore.menu()"); await pg.wait_for_timeout(800)
            print(t, h, flush=True)
        print(errs or 'ok'); await b.close()
asyncio.run(main())
