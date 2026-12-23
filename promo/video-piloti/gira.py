#!/usr/bin/env python3
"""Gira le scene dei video dei piloti: gara vera (autopilota) disegnata un fotogramma alla volta, 30 al secondo, in verticale.
uso: gira.py <pilota> [--anteprima] [--scene 0,3]   ->  scene/<pilota>-<n>.mp4 (oppure prove/<pilota>-<n>.jpg)"""
import asyncio, argparse, base64, os, subprocess, time
from playwright.async_api import async_playwright
QUI = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(QUI)); from piano import PIANO
INIT = """(()=>{let s=__SEME__;Math.random=()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const R=window.requestAnimationFrame.bind(window),v=window.__v={on:false,t:0,q:[]};window.requestAnimationFrame=f=>v.on?(v.q.push(f),0):R(t=>{v.t=t;f(t)});
v.passo=ms=>{v.t+=ms;const q=v.q;v.q=[];q.forEach(f=>f(v.t))}})()"""
CAM = """(tipo)=>{const g=window.__game,D=g.camC,c=D.cam;let y=null,n=0,lato=1;const via=new Set();D.setFov=()=>{};D.update=(dt)=>{const P=g.race.player,r=P.model.root,p=r.position;
if(y===null)lato=P.d>0?1:-1;let yy=P.yaw;if(y===null)y=yy;let d=Math.atan2(Math.sin(yy-y),Math.cos(yy-y));y+=d*Math.min(1,dt*5);n+=dt;
const S=Math.sin(y),C=Math.cos(y),k=(f,l,u)=>[p.x+S*f+C*l*lato,p.y+u,p.z+C*f-S*l*lato],set=(a,b,fov)=>{c.position.set(...k(...a));c.lookAt(...k(...b));if(c.fov!==fov){c.fov=fov;c.updateProjectionMatrix()}};
const u=n/2;
if(tipo==='davanti')set([6.6-u*1.1,2.3-u*.9,1.55],[0,0,1.25],44);
else if(tipo==='dietro')set([-6.4+u*.5,-.5+u*1.0,2.9-u*.3],[4,0,1.1],50);
else if(tipo==='lato')set([1.9+u*1.1,4.7-u*.3,1.7],[.3,0,1.15],54);
else if(tipo==='viso')set([3.9-u*.35,-1.3+u*.5,2.0],[-.3,0,1.6],40);
else if(tipo==='basso')set([5.2,-2.6+u*1.6,.75],[0,0,1.35],48);
else if(tipo==='orbita'){const a=-.9+u*1.5;set([Math.cos(a)*5.8,Math.sin(a)*5.8,1.9],[0,0,1.2],46)}
// i rivali tra telecamera e pilota spariscono (all'inizio con più margine, così non si vedono sparire)
const cx=c.position.x-p.x,cz=c.position.z-p.z,L=Math.hypot(cx,cz),M=n<.14?1.9:1;for(const K of g.race.karts){if(K===P)continue;const q=K.model.root.position,rx=q.x-p.x,rz=q.z-p.z,t=(rx*cx+rz*cz)/L,h=Math.abs(rx*cz-rz*cx)/L;
if(t>(n<.14?.2:1)&&t<L+5*M&&h<2.5*M+(tipo==='orbita'?1.5:0))via.add(K)}via.forEach(K=>{K.model.root.visible=false});
for(const o of g.G.scene.children)if(o.isMesh&&o.geometry.type==='SphereGeometry'&&o.material.transparent&&o.position.distanceTo(p)<1.6)o.visible=false}}"""
CSS = "body>*:not(#c):not(canvas){visibility:hidden!important} #rotate{display:none!important}"
async def scena(p, i, a):
    city, tipo, warp = PIANO[a.pilota]['scene'][i][:3]; seme = (PIANO[a.pilota]['scene'][i][3:] or [i*77+5])[0]; W, H = (270, 480) if a.anteprima else (720, 1280); t0 = time.time()
    b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox', '--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = await b.new_page(viewport={'width': W, 'height': H}); er = []; pg.on('pageerror', lambda e: er.append(str(e)[:200])); await pg.add_init_script(INIT.replace('__SEME__', str(seme)))
    ch = PIANO[a.pilota]['n']; await pg.goto(f'file://{ROOT}/dist/index.html?unlock&nostat&noads&q=alta&bot&autostart&skip&city={city}&char={ch}&warp={warp}', timeout=180000)
    await pg.wait_for_function("window.__game&&window.__game.state==='race'&&window.__game.race.go&&window.__game.city", timeout=300000)
    nome = await pg.evaluate("window.__game.race.player.def.id+' '+window.__game.city"); assert nome == f'{a.pilota} {city}', nome
    await pg.evaluate("window.__v.on=true"); await pg.wait_for_function("window.__v.q.length>0", timeout=120000); await pg.evaluate("(%s)('%s')" % (CAM, tipo)); await pg.add_style_tag(content=CSS)
    await pg.evaluate("for(let i=0;i<4;i++)window.__v.passo(33.333)")   # avvio, non registrato
    N = 63; presi = []; ff = None
    if not a.anteprima:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=1080:1920:flags=lanczos,unsharp=5:5:0.45', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-pix_fmt', 'yuv420p', f'{QUI}/scene/{a.pilota}-{i}.mp4'], stdin=subprocess.PIPE)
    for k in range(N):
        salta = a.anteprima and k not in (2, 32, 60)
        d = await pg.evaluate("(no)=>{const G=window.__game.G;if(no){const r=G.render;G.render=()=>{};window.__v.passo(33.333);G.render=r;return null}window.__v.passo(33.333);const c=G.R.domElement;return c.toDataURL('image/jpeg',.95)}", salta)
        if d: d = base64.b64decode(d.split(',')[1]); (presi.append(d) if a.anteprima else ff.stdin.write(d))
    if ff: ff.stdin.close(); ff.wait()
    else:
        from PIL import Image; import io
        im = [Image.open(io.BytesIO(x)).convert('RGB').resize((270, 480)) for x in presi]; o = Image.new('RGB', (810, 480)); [o.paste(x, (j*270, 0)) for j, x in enumerate(im)]; o.save(f'{QUI}/prove/{a.pilota}-{i}.jpg')
    print(a.pilota, i, city, tipo, await pg.evaluate("JSON.stringify([window.__game.info().v,window.__game.info().rank,Object.keys(window.__game.race.player).filter(k=>typeof window.__game.race.player[k]==='number'&&k.length<5).map(k=>k+'='+window.__game.race.player[k].toFixed(1)).join(' ')])"), round(time.time()-t0), 's', er or '', flush=True); await b.close()
async def main(a):
    async with async_playwright() as p:
        for i in ([int(x) for x in a.scene.split(',')] if a.scene else range(5)): await scena(p, i, a)
ap = argparse.ArgumentParser(); ap.add_argument('pilota'); ap.add_argument('--anteprima', action='store_true'); ap.add_argument('--scene'); [os.makedirs(f'{QUI}/{d}', exist_ok=True) for d in ('scene', 'prove')]
asyncio.run(main(ap.parse_args()))
