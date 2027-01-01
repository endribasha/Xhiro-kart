# Legge la tela dopo OGNI disegno della gara: trasparenze e immagini vuote. Uso: python3 tests/vuoti.py "[('pogradecstuhi',9,'media',75,'&speed=8')]" (pista, pilota, qualità, secondi, extra)
# ogni fotogramma disegnato in gara: legge la tela subito dopo il disegno; segna trasparenze (si vede la pagina) e immagini quasi uniformi
import asyncio,sys,json,base64,os
from playwright.async_api import async_playwright
S='/tmp/'; os.makedirs(S+'vu',exist_ok=True)
JS="""()=>{const A=__xkCore.A,g=A.R.getContext(),R=A.render,o=window.__vu={n:0,alfa:[],uni:[],sh:[],cam:null};
A.render=function(){R();const w=g.drawingBufferWidth,h=g.drawingBufferHeight,b=new Uint8Array(w*h*4);g.bindFramebuffer(g.FRAMEBUFFER,null);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,b);let t=0,H=new Map(),m=0,c=0;
for(let i=0;i<b.length;i+=28){c++;if(b[i+3]<250)t++;const k=(b[i]>>4)<<8|(b[i+1]>>4)<<4|b[i+2]>>4,v=(H.get(k)||0)+1;H.set(k,v);if(v>m)m=v}
o.n++;const T=__xkCore.H.raceTime;if(t/c>.002)o.alfa.push([+(t/c).toFixed(3),+T.toFixed(1)]);if(m/c>.55)o.uni.push([+(m/c).toFixed(2),+T.toFixed(1)]);
const q=Math.max(t/c*3,m/c);if(q>.4){o.sh.push([q,T.toFixed(1),A.R.domElement.toDataURL('image/jpeg',.7)]);o.sh.sort((a,b)=>b[0]-a[0]);o.sh.length>6&&o.sh.pop()}}}"""
async def m(city,ch,q,secs,x=''):
    n=f'{city}-{ch}-{q}'
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':256,'height':120}); await pg.route('http*://**',lambda r:r.abort()); pg.on('pageerror',lambda e:print(n,'ERR',str(e)[:200]))
        await pg.goto(f'file://{os.path.abspath('dist/index.html')}?unlock&nostat&bot&q={q}&city={city}&char={ch}{x}'); await pg.wait_for_function("window.__xkCore&&window.__xkCore.H&&window.__xkCore.H.go",timeout=60000)
        await pg.evaluate(JS); await pg.wait_for_timeout(secs*1000)
        r=await pg.evaluate("({n:__vu.n,alfa:__vu.alfa,uni:__vu.uni,t:__xkCore.H.raceTime,lap:__xkCore.H.player.lap,sh:__vu.sh})")
        for i,s in enumerate(r.pop('sh')): open(f'{S}vu/{n}_{i}.jpg','wb').write(base64.b64decode(s[2].split(',')[1]))
        for k in('alfa','uni'): r[k]=[len(r[k]),sorted(r[k],reverse=True)[:10]]
        print(n,json.dumps(r)); await b.close()
async def t(): await asyncio.gather(*[m(*a) for a in eval(sys.argv[1])])
asyncio.run(t())
