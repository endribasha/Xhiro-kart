# Cerca fotogrammi vuoti (lampi) quando il gioco cambia risoluzione in gara. Uso: python3 tests/lampi.py VECCHIO.html /percorso/assoluto/dist/index.html
import asyncio,base64,io,sys
from PIL import Image
from playwright.async_api import async_playwright
S='/tmp/'
def vuoto(j):
    im=Image.open(io.BytesIO(j)).convert('RGB').resize((48,24)); p=list(im.getdata())
    return max(sum(1 for c in p if all(abs(a-b)<9 for a,b in zip(c,k)))/len(p) for k in((63,167,255),(20,28,38)))
async def m(h,n,perdi,q):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':400,'height':190}); await pg.route('http*://**',lambda r:r.abort()); pg.on('pageerror',lambda e:print(n,'ERR',str(e)[:200]))
        await pg.add_init_script("window.__sc=[]")
        await pg.goto(f'file://{h}?unlock&nostat&bot&city=pogradecstuhi&char=1'); await pg.wait_for_function("window.__xkCore&&window.__xkCore.H&&window.__xkCore.H.go",timeout=60000)
        c=await pg.context.new_cdp_session(pg); fr=[]; sc=[]
        async def f(e): j=base64.b64decode(e['data']); fr.append(vuoto(j)); await c.send('Page.screencastFrameAck',{'sessionId':e['sessionId']})
        c.on('Page.screencastFrame',lambda e:asyncio.ensure_future(f(e)))
        await c.send('Page.startScreencast',{'format':'jpeg','quality':60,'everyNthFrame':1})
        # il gioco qui è lento: xkAdapt abbassa e rialza la risoluzione da solo; si azzera ogni volta per avere più cambi
        for k in range(12):
            await pg.evaluate("(()=>{const A=__xkCore.A;__sc.push(A.Q.scale);A.mb.spento=A.ar.spento=A.sp.spento=true;__xkAd.lock=false})()"); await pg.wait_for_timeout(1900)
        sc=await pg.evaluate("__sc.map(x=>+x.toFixed(2))")
        print(n,'fotogrammi',len(fr),'vuoti',sum(x>.4 for x in fr),'scale',sc)
        if perdi:
            await pg.evaluate("window.__e=__xkCore.A.R.getContext().getExtension('WEBGL_lose_context');__e.loseContext()"); await pg.wait_for_timeout(1200); await pg.screenshot(path=S+'pr0.png')
            t=await pg.evaluate("__xkCore.H.raceTime"); await pg.wait_for_timeout(1000); print(n,'gara ferma',t==await pg.evaluate("__xkCore.H.raceTime"))
            await pg.evaluate("__e.restoreContext()"); await pg.wait_for_timeout(2500); await pg.screenshot(path=S+'pr1.png')
            await pg.evaluate("document.getElementById('bResume').click()"); await pg.wait_for_timeout(3000); await pg.screenshot(path=S+'pr2.png'); print(n,'scala',await pg.evaluate("__xkCore.A.Q.scale"))
        await b.close()
async def t(): await asyncio.gather(m(sys.argv[1],'PRIMA',0,'media'),m(sys.argv[2],'ORA',0,'media'))
asyncio.run(t())
