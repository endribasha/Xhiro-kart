# fase B: kart del gioco da un GLB Meshy (texture 4K): testa più grande nella texture, colore ricotto, ruote trovate, esportazione
import bpy,bmesh,sys,os,json,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import load_oriented,gl
from mathutils import Vector
cfg=json.loads(sys.argv[-1])
src,fwd,out=cfg['src'],cfg['fwd'],cfg['out'];HS=cfg.get("hs",3.0);TS=cfg.get('tex',1024);BK=TS*2
ob=load_oriented(src,fwd);me=ob.data
V=gl(np.array([v.co[:] for v in me.vertices]));H=V[:,1].max();nv=len(V)
# ---- testa: ellissoide dagli occhi misurati
ex,ey,hw=cfg['cx']*H,cfg['eye']*H,cfg['hw']*H
near=(np.abs(V[:,0]-ex)<hw*.6)&(np.abs(V[:,1]-ey)<hw*.5)
zf=V[near,2].max()
HC=np.array([ex,ey+hw*.15,zf-hw*1.05]);HR=np.array([hw*1.35,hw*1.7,hw*1.45])
inh=(((V-HC)/HR)**2).sum(1)<1
# isole UV (componenti connesse della mesh: le cuciture UV sono vertici separati nel glTF)
par=np.arange(nv)
def f(a):
    while par[a]!=a: par[a]=par[par[a]];a=par[a]
    return a
for e in me.edges:
    a,b=f(e.vertices[0]),f(e.vertices[1])
    if a!=b: par[a]=b
comp=np.array([f(i) for i in range(nv)])
cnt=np.bincount(comp,minlength=nv);hc=np.bincount(comp,weights=inh.astype(float),minlength=nv)
headc=set(np.nonzero((cnt>0)&(hc>.5*cnt))[0].tolist())
print('isole',len(set(comp.tolist())),'testa',len(headc),'vertici testa',int(inh.sum()))
old=me.uv_layers.active;old.name='old';new=me.uv_layers.new(name='new');me.uv_layers.active=new
bm=bmesh.new();bm.from_mesh(me);ul=bm.loops.layers.uv['new']
cen={}
for fc in bm.faces:
    for l in fc.loops:
        c=comp[l.vert.index]
        if c in headc:
            s=cen.setdefault(c,[Vector((0,0)),0]);s[0]+=l[ul].uv;s[1]+=1
for fc in bm.faces:
    for l in fc.loops:
        c=comp[l.vert.index]
        if c in headc: m=cen[c][0]/cen[c][1];l[ul].uv=m+(l[ul].uv-m)*HS
bm.to_mesh(me);bm.free()
for o2 in bpy.data.objects: o2.select_set(o2==ob)
bpy.context.view_layer.objects.active=ob
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.context.scene.tool_settings.use_uv_select_sync=True;bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=0.0006,shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
old=me.uv_layers['old'];new=me.uv_layers['new']
def area(layer,heads):
    a=0
    for p in me.polygons:
        if (comp[p.vertices[0]] in headc)!=heads: continue
        L=list(p.loop_indices)
        for k in range(1,len(L)-1):
            u0,u1,u2=layer.data[L[0]].uv,layer.data[L[k]].uv,layer.data[L[k+1]].uv;a+=abs((u1-u0).cross(u2-u0))/2
    return a
stats={}
for nm,ly in [('old',old),('new',new)]:
    stats[nm]=(area(ly,True),area(ly,False))
print('area testa/resto prima',stats['old'],'dopo',stats['new'])
# ---- bake del colore (dall'immagine originale, UV vecchie) nella nuova disposizione, a 2x poi ridotto
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1;sc.render.bake.margin=6
mat=me.materials[0];nt=mat.node_tree
bc=None;fac=None
for n in nt.nodes:
    if n.type=='BSDF_PRINCIPLED':
        l=n.inputs['Base Color'].links
        if l: bc=l[0].from_socket
        else: fac=n.inputs['Base Color'].default_value[:]
o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
em=nt.nodes.new('ShaderNodeEmission');nt.links.new(em.outputs[0],o.inputs[0])
# le texture leggono le UV vecchie (nodo UV esplicito)
uvn=nt.nodes.new('ShaderNodeUVMap');uvn.uv_map='old'
for n in nt.nodes:
    if n.type=='TEX_IMAGE' and not n.inputs['Vector'].links: nt.links.new(uvn.outputs[0],n.inputs['Vector'])
if bc: nt.links.new(bc,em.inputs[0])
else: em.inputs[0].default_value=fac
img=bpy.data.images.new('bake',BK,BK,alpha=False);tg=nt.nodes.new('ShaderNodeTexImage');tg.image=img;nt.nodes.active=tg
me.uv_layers.active=new
bpy.ops.object.bake(type='EMIT',uv_layer='new')
px=np.array(img.pixels[:]).reshape(BK,BK,4)[::-1,:,:3]
from PIL import Image
Image.fromarray((np.clip(px,0,1)*255+.5).astype('uint8')).resize((TS,TS),Image.LANCZOS).save(out+'_tex.png')
# ---- materiale finale e solo le UV nuove
for n in list(nt.nodes): nt.nodes.remove(n)
o=nt.nodes.new('ShaderNodeOutputMaterial');bs=nt.nodes.new('ShaderNodeBsdfPrincipled');nt.links.new(bs.outputs[0],o.inputs[0])
ti=nt.nodes.new('ShaderNodeTexImage');ti.image=bpy.data.images.load(out+'_tex.png');nt.links.new(ti.outputs[0],bs.inputs['Base Color'])
bs.inputs['Metallic'].default_value=0.3;bs.inputs['Roughness'].default_value=1.0
mat.use_backface_culling=False
for m in list(me.materials)[1:]: pass
me.uv_layers.remove(me.uv_layers['old'])
bpy.ops.export_scene.gltf(filepath=out+'_raw.glb',export_format='GLB',use_selection=True,export_normals=True,export_tangents=False,export_image_format='JPEG',export_materials='EXPORT',export_yup=True)
# ---- ruote: punti a terra in 4 gruppi, poi cerchio (RANSAC) nel piano z-y
g=V[V[:,1]<V[:,1].min()+0.02]
wheels=[]
if len(g)>=12 and not cfg.get('nowheels'):
    zm=np.median(g[:,2])
    groups=[g[(np.sign(g[:,0])==sx)&((g[:,2]>zm)==fr)] for fr in (True,False) for sx in (1,-1)]
    rng=np.random.default_rng(7)
    def circ(p):
        (x1,y1),(x2,y2),(x3,y3)=p;d=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))
        if abs(d)<1e-9: return None
        ux=((x1**2+y1**2)*(y2-y3)+(x2**2+y2**2)*(y3-y1)+(x3**2+y3**2)*(y1-y2))/d
        uy=((x1**2+y1**2)*(x3-x2)+(x2**2+y2**2)*(x1-x3)+(x3**2+y3**2)*(x2-x1))/d
        return ux,uy,math.hypot(x1-ux,y1-uy)
    for k,P0 in enumerate(groups):
        if len(P0)<3: continue
        xc,zc=np.median(P0[:,0]),np.median(P0[:,2])
        hx=max(0.02,(np.percentile(P0[:,0],95)-np.percentile(P0[:,0],5))/2)
        S=V[(np.abs(V[:,0]-xc)<hx*1.25+.01)&(np.abs(V[:,2]-zc)<0.42)&(V[:,1]<0.75)]
        P=S[:,[2,1]];best=(0,None)
        for _ in range(5000):
            c=circ(P[rng.choice(len(P),3,replace=False)])
            if not c: continue
            cz,cy,r=c
            if not(0.07<r<0.45) or abs(cy-r)>0.035 or abs(cz-zc)>0.15: continue
            inl=(np.abs(np.hypot(P[:,0]-cz,P[:,1]-cy)-r)<0.006).sum()
            if inl>best[0]: best=(inl,c)
        if best[1] is None: print('ruota non trovata',k);continue
        cz,cy,r=best[1];d=np.hypot(P[:,0]-cz,P[:,1]-cy);ring=d[(d>r*.9)&(d<r*1.12)]
        ro=float(np.percentile(ring,97)) if len(ring)>20 else r
        wheels.append({'x':round(float(xc),4),'z':round(float(cz),4),'r':round(ro,4),'cy':round(float(cy),4),'front':bool(k<2)})
ext={'len':float(V[:,2].max()-V[:,2].min()),'h':float(H),'w':float(V[:,0].max()-V[:,0].min()),'wheels':[],'textured':True,'scan':False,'motion':{'wheels':wheels}}
json.dump({'extras':ext,'head':{'c':HC.tolist(),'r':HR.tolist()},'uv':stats,'nv':nv},open(out+'_meta.json','w'))
print('ruote',wheels);print('fatto',out)
