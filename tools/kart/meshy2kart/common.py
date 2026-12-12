# funzioni comuni (bpy): importa un GLB Meshy, unisce, orienta (+Z del gioco = avanti), appoggia a terra e centra
import bpy, math, numpy as np
from mathutils import Matrix, Vector
def load_oriented(path, fwd):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    for o in bpy.data.objects: o.select_set(o in meshes)
    bpy.context.view_layer.objects.active=meshes[0]
    if len(meshes)>1: bpy.ops.object.join()
    ob=bpy.context.view_layer.objects.active
    mw=ob.matrix_world.copy(); ob.parent=None; ob.matrix_world=mw
    for o in list(bpy.data.objects):
        if o!=ob: bpy.data.objects.remove(o)
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    # glTF (x,y,z) = Blender (x,z,-y); avanti del gioco = glTF +z = Blender -Y
    ang={'+z':0,'-x':math.pi/2,'+x':-math.pi/2,'-z':math.pi}[fwd]
    ob.data.transform(Matrix.Rotation(ang,4,'Z'))
    co=np.array([v.co[:] for v in ob.data.vertices])
    mn,mx=co.min(0),co.max(0)
    ob.data.transform(Matrix.Translation(Vector((-(mn[0]+mx[0])/2,-(mn[1]+mx[1])/2,-mn[2]))))
    # stessa lunghezza di tutti i kart del gioco: 1,9 (avanti-dietro)
    ob.data.transform(Matrix.Scale(1.9/(mx[1]-mn[1]),4))
    ob.data.update()
    return ob
def gl(co):  # Blender -> glTF
    co=np.asarray(co); return np.stack([co[...,0],co[...,2],-co[...,1]],-1)
