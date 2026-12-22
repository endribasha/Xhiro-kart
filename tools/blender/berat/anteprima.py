"""Foto dei modelli con i materiali. Uso: python anteprima.py <berat-grezzo.glb> <cartella materiali> <uscita.png> nome[:x[:y]] ..."""
import bpy, sys, math
from mathutils import Vector as V
a = sys.argv[sys.argv.index('anteprima.py')+1:] if 'anteprima.py' in sys.argv else sys.argv[1:]
G, T, O, N = a[0], a[1], a[2], a[3:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=G); s = bpy.context.scene
def M(n, alfa=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; L = t.links; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85
    i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{T}/{n}.png'); c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Color'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
    if n != 'finestre': L.new(i.outputs[0], x.inputs[6]); L.new(c.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color'])
    else: L.new(i.outputs[0], b.inputs['Base Color'])
    if alfa: L.new(i.outputs[1], b.inputs['Alpha'])
    else:
        j = t.nodes.new('ShaderNodeTexImage'); j.image = bpy.data.images.load(f'{T}/{n}-n.png'); j.image.colorspace_settings.name = 'Non-Color'; k = t.nodes.new('ShaderNodeNormalMap'); L.new(j.outputs[0], k.inputs[1]); L.new(k.outputs[0], b.inputs['Normal'])
    return m
mm = [M(n) for n in ('pietra', 'coppi', 'legno', 'ciottoli', 'intonaco')]; F = M('foglie', True); W = M('finestre')
for o in list(bpy.data.objects):
    if o.type == 'MESH': o.hide_render = True
x = 0; col = 0
for q in N:
    p = q.split(':'); X = float(p[1]) if len(p) > 1 else x; Y = float(p[2]) if len(p) > 2 else 0; x = X+10
    for nome in p[0].split('+'):
        o = bpy.data.objects[nome].copy(); o.data = o.data.copy(); s.collection.objects.link(o); o.hide_render = False; o.location.x += X; o.location.y += Y; d = o.data; d.materials.clear(); names = [a.name for a in d.color_attributes]
        d.color_attributes[0].name = 'Color'
        if '_f' in nome: d.materials.append(F); continue
        [d.materials.append(m) for m in mm]; u = d.uv_layers[1].data
        for f in d.polygons: f.material_index = min(4, round(u[f.loop_start].uv.x*8))
        w = list(bpy.data.objects[nome].get('finestre', []))
        for i in range(0, len(w), 6):
            a, b, c, r, l, h = w[i:i+6]; U = V((math.cos(r), math.sin(r), 0))*l/2; C = V((a+X, b+Y, c)); g = bpy.data.meshes.new('w'); g.from_pydata([C-U-V((0, 0, h/2)), C+U-V((0, 0, h/2)), C+U+V((0, 0, h/2)), C-U+V((0, 0, h/2))], [], [(0, 1, 2, 3)]); uv = g.uv_layers.new(); k = 0 if i % 18 == 0 else 1
            for j, z in enumerate(((k, 0), (k+1, 0), (k+1, 1), (k, 1))): uv.data[j].uv = (z[0]/4, z[1])
            g.materials.append(W); s.collection.objects.link(bpy.data.objects.new('w', g))
m = bpy.data.materials.new('t'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.17, .21, .07, 1); bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, 0)); bpy.context.object.data.materials.append(m)
l = bpy.data.lights.new('l', 'SUN'); l.energy = 4; l.color = (1, .9, .74); l.angle = .02; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.rotation_euler = (.75, .35, -.5)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .68, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
xs = [float(q.split(':')[1]) if ':' in q else i*10 for i, q in enumerate(N)]; cx = (min(xs)+max(xs))/2; L = max(xs)-min(xs)+12
c = bpy.data.cameras.new('c'); c.lens = 50; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = (cx-L*.25, -L*1.35, L*.2+4); o.rotation_euler = (V((cx, 0, 4))-o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
s.render.engine = 'CYCLES'; s.cycles.samples = 28; s.cycles.use_denoising = True; s.render.resolution_x = 1500; s.render.resolution_y = 620; s.view_settings.view_transform = 'Standard'; s.render.filepath = O; bpy.ops.render.render(write_still=True)
