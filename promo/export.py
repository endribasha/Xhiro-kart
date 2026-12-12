import asyncio, json, sys, os
from playwright.async_api import async_playwright
D='/tmp/claude-0/s/671134871394/scratchpad/ig/'; OUT='/home/user/xhiro-kart/promo/post/'
PICK=json.load(open(D+'pick.json'))  # {"theth":"theth-10.png",...}
ORDER=['theth','prizren','shkoder','kruje','tirana','durres','pogradec','berat','valona','gjirokaster','ksamil','gumenica']
async def main():
    os.makedirs(OUT,exist_ok=True); caps={}
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg=await b.new_page(viewport={'width':1500,'height':1000},accept_downloads=True)
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+D+'studio.html'); await pg.wait_for_timeout(800)
        async def dl():
            async with pg.expect_download() as d: await pg.click('#dl')
            dd=await d.value; await dd.save_as(OUT+dd.suggested_filename); return dd.suggested_filename
        for i,t in enumerate(ORDER):
            await pg.select_option('#c-city',str(i)); await pg.wait_for_timeout(150)
            await pg.set_input_files('#c-img',D+'shots/'+PICK[t]); await pg.wait_for_timeout(500)
            for f in ('feed','story'):
                await pg.check(f'input[name=format][value={f}]'); await pg.wait_for_timeout(200); n=await dl()
            caps[n]=await pg.input_value('#caption'); print(n,flush=True)
        json.dump(caps,open(OUT+'caption.json','w'),ensure_ascii=False,indent=1)
        print(errs or 'ok'); await b.close()
asyncio.run(main())
