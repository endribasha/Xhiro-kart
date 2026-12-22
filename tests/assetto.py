"""Quanto stanno le ruote sopra (o dentro) la strada disegnata, durante una gara vera.
   python3 tests/assetto.py --track berat [--html altro.html] [--secs 30] [--foto cartella]"""
import argparse, asyncio, base64, os
from playwright.async_api import async_playwright
a=argparse.ArgumentParser(); a.add_argument('--track',default='berat'); a.add_argument('--html',default='dist/index.html'); a.add_argument('--secs',type=int,default=30)
a.add_argument('--foto',default=''); a.add_argument('--char',default='2'); a.add_argument('--q',default='bassa'); a=a.parse_args()
PREP="""()=>{const c=window.__xkCore,g=new Map(),V=c.H.player.pos.constructor;let n=0;c.A.scene.traverse(o=>{if(o.name!=='trackMeshes')return;o.traverse(m=>{if(!m.isMesh||m.isInstancedMesh)return;m.updateWorldMatrix(true,false);
 const p=m.geometry.attributes.position,ix=m.geometry.index;if(!ix)return;const v=[];for(let i=0;i<p.count;i++)v.push(new V().fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld));
 for(let i=0;i<ix.count;i+=3){const t=[v[ix.getX(i)],v[ix.getX(i+1)],v[ix.getX(i+2)]];const x0=Math.min(...t.map(q=>q.x)),x1=Math.max(...t.map(q=>q.x)),z0=Math.min(...t.map(q=>q.z)),z1=Math.max(...t.map(q=>q.z));if(x1-x0>40||z1-z0>40)continue;
 const d=(t[1].z-t[2].z)*(t[0].x-t[2].x)+(t[2].x-t[1].x)*(t[0].z-t[2].z);if(Math.abs(d)<1e-6)continue;n++;for(let X=Math.floor(x0/4);X<=Math.floor(x1/4);X++)for(let Z=Math.floor(z0/4);Z<=Math.floor(z1/4);Z++){const k=X+','+Z;g.has(k)||g.set(k,[]);g.get(k).push([t,d]);}}})});
 window.__suolo=(x,z,y)=>{let b=null;for(const [t,d] of g.get(Math.floor(x/4)+','+Math.floor(z/4))||[]){const u=((t[1].z-t[2].z)*(x-t[2].x)+(t[2].x-t[1].x)*(z-t[2].z))/d,w=((t[2].z-t[0].z)*(x-t[2].x)+(t[0].x-t[2].x)*(z-t[2].z))/d;if(u<-1e-3||w<-1e-3||u+w>1.001)continue;const h=u*t[0].y+w*t[1].y+(1-u-w)*t[2].y;if(h<y+1.2&&(b===null||h>b))b=h;}return b};return n}"""
MIS="""()=>{const c=window.__xkCore,out=[];for(const k of c.H.karts){const ax=k.model.glb&&k.model.glb.axles;if(!ax||!k.ground||k.hurt||k.offroad||k.fly>0||k.ride)continue;const M=ax.mesh.matrixWorld.clone(),V=k.pos.constructor;const g=[];
 for(let i=0;i<4;i++){ax.mesh.getMatrixAt(i,M);const p=new V().setFromMatrixPosition(M).applyMatrix4(ax.mesh.matrixWorld),s=window.__suolo(p.x,p.z,p.y);if(s!==null)g.push(+(p.y-.45-s).toFixed(3))}out.push([k.idx,+k.v.toFixed(1),g,k.sus?[+k.sus.br.toFixed(3),+k.sus.bp.toFixed(3),+k.sus.by.toFixed(3)]:0])}return out}"""
FOTO="""(l)=>{const c=window.__xkCore,A=c.A,k=A.cam,p=c.H.player.model.root.position,y=c.H.player.model.root.rotation.y,q=l==2?Math.PI:l?Math.PI/2:.55,d=l==2?6.5:5.2;const P=k.position.clone(),Q=k.quaternion.clone();k.position.set(p.x+Math.sin(y+q)*d,p.y+(l==2?2.6:1.05),p.z+Math.cos(y+q)*d);k.lookAt(p.x,p.y+.75,p.z);k.updateMatrixWorld();A.render();const u=document.getElementById('c').toDataURL('image/jpeg',.9);k.position.copy(P);k.quaternion.copy(Q);return u}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':640,'height':360}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:200]))
        await pg.goto(f'file://{os.path.abspath(a.html)}?unlock&nostat&q={a.q}&bot&autostart&city={a.track}&char={a.char}')
        await pg.wait_for_function("window.__game&&window.__game.state==='race'&&window.__xkCore.H&&window.__xkCore.H.player.v>5",timeout=90000)
        n=await pg.evaluate(PREP); G=[]; mx=[0,0,0]
        for i in range(a.secs*2):
            for idx,v,g,s in await pg.evaluate(MIS):
                G+=g
                if s: mx=[max(x,abs(y)) for x,y in zip(mx,s)]
            if a.foto and i%max(1,a.secs//3)==max(1,a.secs//3)-1:
                os.makedirs(a.foto,exist_ok=True); open(f'{a.foto}/{a.track}_{i:03d}.jpg','wb').write(base64.b64decode((await pg.evaluate(FOTO,i//max(1,a.secs//3)%3)).split(',')[1]))
            await pg.wait_for_timeout(500)
        G.sort(); N=len(G); f=lambda q:G[min(N-1,int(N*q))]
        print(a.track,f'triangoli strada {n} misure {N} | staccate >6 cm {100*sum(x>.06 for x in G)/N:.1f}% | dentro >6 cm {100*sum(x<-.06 for x in G)/N:.1f}% | p2 {f(.02)} mediana {f(.5)} p98 {f(.98)} | molle max rollio/beccheggio/altezza {mx} | errori {er}')
        await b.close()
asyncio.run(main())
