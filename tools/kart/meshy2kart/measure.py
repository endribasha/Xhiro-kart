# Misura un kart: foto ortografiche (davanti e di lato) della parte alta, per trovare occhi e larghezza della testa.
# uso: python3 tools/kart/meshy2kart/measure.py <modello.glb> <+z|-x|+x|-z> <prefisso uscita>   (scrive _front.png, _side.png, .json)
import bpy,sys,os,json,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import load_oriented,gl
src,fwd,out=sys.argv[-3:]
ob=load_oriented(src,fwd)
P=gl(np.array([v.co[:] for v in ob.data.vertices]))
mn,mx=P.min(0),P.max(0);H=mx[1]
json.dump({'min':mn.tolist(),'max':mx.tolist(),'nv':len(P),'nf':len(ob.data.polygons)},open(out+'.json','w'))
# materiale: solo colore (emissione) per una foto pulita
for m in ob.data.materials:
    nt=m.node_tree;tex=[n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and 'base' in (n.label+n.name+n.image.name).lower()] or [n for n in nt.nodes if n.type=='TEX_IMAGE']
    bc=None
    for n in nt.nodes:
        if n.type=='BSDF_PRINCIPLED':
            l=n.inputs['Base Color'].links
            if l: bc=l[0].from_socket
    for n in list(nt.nodes):
        if n.type in('BSDF_PRINCIPLED','OUTPUT_MATERIAL'): nt.nodes.remove(n)
    o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission')
    if bc: nt.links.new(bc,e.inputs[0])
    nt.links.new(e.outputs[0],o.inputs[0])
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.device='CPU'
sc.render.resolution_x=sc.render.resolution_y=900;sc.view_settings.view_transform='Standard'
sc.world=bpy.data.worlds.new('w');sc.world.color=(0.55,0.7,0.9)
cam=bpy.data.cameras.new('c');cam.type='ORTHO';S=H*0.6;cam.ortho_scale=S
co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
cy=H-S/2+0.02*H   # in alto: dalla cima fino a 0,4 H
co.location=(0,-10,cy);co.rotation_euler=(math.pi/2,0,0)
sc.render.filepath=out+'_front.png';bpy.ops.render.render(write_still=True)
co.location=(10,0,cy);co.rotation_euler=(math.pi/2,0,math.pi/2)
sc.render.filepath=out+'_side.png';bpy.ops.render.render(write_still=True)
json.dump({'min':mn.tolist(),'max':mx.tolist(),'nv':len(P),'nf':len(ob.data.polygons),'S':S,'cy':cy,'px':900},open(out+'.json','w'))
print('ok',out,H)
