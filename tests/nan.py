# Schermo che sparisce in "alta": cerca NaN/infinito nella scena prima dei filtri e conta i fotogrammi vuoti. Con ultimo valore 2 disegna 24 scie a caso
# e fa comportare la potenza di un negativo come sui telefoni (NaN). Uso: python3 tests/nan.py "[('/percorso/index.html','nome','pogradecstuhi',9,8,'',2)]"
# (pagina, nome, pista, pilota, secondi, parametri in più, 0 = gara normale)
import asyncio,sys,json
from playwright.async_api import async_playwright
S='/tmp/'
# conta i valori non validi (NaN/infinito) e il massimo nella scena appena disegnata, prima dei filtri; legge poi la tela
JS="""()=>{const A=__xkCore.A,R=A.R,C=A.Q.composer,p=C.passes[0],o=p.render.bind(p),L=window.__nan={n:0,bad:[],max:0,tela:0,ult:0};
p.render=function(r,w,rb,...x){if(window.__scie){let Z;A.scene.traverse(q=>{if(q.name==='xkScie')Z=q});const c=A.cam.matrixWorld.elements,a=Z.instanceMatrix.array,R=()=>Math.random()*2-1;Z.count=24;
for(let j=0;j<24;j++){const d=6+Math.random()*25,X=R()*d*.8,Y=R()*d*.35,v=[R(),R()*.3,R()],l=Math.hypot(...v),u=v.map(q=>q/l*4),h=[-u[2]/4*1.5+R()*.3,R()*1.4,u[0]/4*1.5];for(let k=0;k<3;k++){a[j*16+k]=u[k];a[j*16+4+k]=h[k];a[j*16+8+k]=k==1?1:0;a[j*16+12+k]=c[12+k]-c[8+k]*d+c[k]*X+c[4+k]*Y}a[j*16+3]=a[j*16+7]=a[j*16+11]=0;a[j*16+15]=1}Z.instanceMatrix.needsUpdate=true}
o(r,w,rb,...x);const t=p.needsSwap?w:rb,W=t.width,H=t.height,b=new Uint16Array(W*H*4);r.readRenderTargetPixels(t,0,0,W,H,b);let k=0,m=0,at=null;
for(let i=0;i<b.length;i++){const v=b[i],e=v&0x7c00;if(e===0x7c00){k++;at=at||[(i>>2)%W,Math.floor((i>>2)/W),i&3,v&0x3ff?'NaN':'inf']}else if(!(v&0x8000)&&v>m)m=v}
L.n++;L.max=Math.max(L.max,m);if(k)L.bad.push([k,at,+__xkCore.H.raceTime.toFixed(2)])};
const g=R.getContext(),f=A.render;A.render=function(){f();const w=g.drawingBufferWidth,h=g.drawingBufferHeight,b=new Uint8Array(w*h*4);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,b);let t=0;for(let i=0;i<b.length;i+=4)if(b[i+3]<250||b[i]+b[i+1]+b[i+2]<6)t++;L.ult=+(t/(w*h)).toFixed(3);if(L.ult>.3)L.tela++}}"""
async def m(h,n,city,ch,secs,x,inj):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':320,'height':150}); await pg.route('http*://**',lambda r:r.abort()); pg.on('console',lambda c:print(n,'CON',c.text[:700]) if c.type=='error' and 'ERR_' not in c.text else None); pg.on('pageerror',lambda e:print(n,'ERR',str(e)[:200]))
        await pg.goto(f'file://{h}?unlock&nostat&bot&q=alta&city={city}&char={ch}{x}'); await pg.wait_for_function("window.__xkCore&&window.__xkCore.H&&window.__xkCore.H.go",timeout=60000)
        await pg.evaluate(JS)
        if inj:
            await pg.wait_for_timeout(1500); print(n,'prima del punto: parte vuota della tela',await pg.evaluate('__nan.ult'))
            if inj>=2: print(n,'imita telefono',await pg.evaluate('''()=>{const SENZA=%d;let Z;''' % (inj==3) + '''__xkCore.A.scene.traverse(q=>{if(q.name==='xkScie')Z=q});const m=Z.material,f=m.fragmentShader;m.fragmentShader=f.replace('a = pow(a, 1.5)','a = xp(a)').replace('a *= sqrt(a)','a = xp(a)').replace('void main() {','float xp(float a) { return a < 0.0 ? (a - a) / (a - a) : a * sqrt(max(a, 0.0)); } void main() {');if(SENZA)m.blending=0;m.needsUpdate=true;return m.fragmentShader!==f}'''))
            await pg.evaluate('window.__scie=1;__nan.bad.length=0;__nan.tela=__nan.n=0')
            await pg.wait_for_timeout(secs*1000); await pg.screenshot(path=f'{S}nan_{n}.png')
        else: await pg.wait_for_timeout(secs*1000)
        r=await pg.evaluate("({n:__nan.n,nb:__nan.bad.length,bad:__nan.bad.slice(0,6),max:__nan.max.toString(16),tela:__nan.tela,ult:__nan.ult,t:+__xkCore.H.raceTime.toFixed(1)})"); print(n,json.dumps(r)); await b.close()
async def t(): await asyncio.gather(*[m(*a) for a in eval(sys.argv[1])])
asyncio.run(t())
