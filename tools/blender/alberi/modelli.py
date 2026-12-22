"""Alberi delle altre città (abete, pino a ombrello, palma, salice). Riusa tronco/chioma di ../berat/modelli.py.
Uso: <venv con bpy>/bin/python modelli.py <uscita.glb>"""
import os
_s = open(os.path.dirname(os.path.abspath(__file__))+'/../berat/modelli.py', encoding='utf8').read()
exec(_s.split('def c_fila(p)')[0]); exec('def tronco'+_s.split('def tronco', 1)[1].split("tronco('olivo_t'")[0])
tronco('abete_t', [((0, 0, -.5), (0, 0, 2.4), .3, .2)])
AB = [(0, 0, 1.15+.72*i, 1.95*(1-i/9.2)**.9, .42) for i in range(9)]
chioma('abete_f', 2, AB, 150, 1.05, .34, False, 3, .95); chioma('abete_f_l', 2, [(0, 0, 1.6, 1.8, .7), (0, 0, 3.2, 1.3, .8), (0, 0, 4.8, .8, .8), (0, 0, 6.4, .35, .8)], 28, 1.9, .34, False, 3, .95)
tronco('pino_t', [((0, 0, -.5), (.25, 0, 3), .36, .28), ((.25, 0, 2.9), (.1, 0, 5.6), .28, .2), ((.2, 0, 4.2), (-1.5, .3, 5.9), .14, .07), ((.2, 0, 4.4), (1.6, -.4, 6), .14, .07)])
PI = [(0, 0, 6.6, 2.3, .8), (-1.7, .4, 6.2, 1.7, .6), (1.8, -.5, 6.3, 1.7, .6), (.2, 1.6, 6.2, 1.7, .6), (-.2, -1.7, 6.2, 1.7, .6)]
chioma('pino_f', 2, PI, 96, 1.7, .4, False, 4, 1.1); chioma('pino_f_l', 2, [(0, 0, 6.4, 3.2, .8)], 20, 2.9, .4, False, 4, 1.1)
R = [(math.cos(i/8*6.283)*2, math.sin(i/8*6.283)*2, 3.5+(i % 2)*.3, .75, 1.7) for i in range(8)]
tronco('salice_t', [((0, 0, -.5), (.2, 0, 2.6), .45, .32), ((.2, 0, 2.5), (-1.3, .3, 4.7), .24, .1), ((.2, 0, 2.5), (1.4, -.4, 4.8), .24, .1)])
chioma('salice_f', 0, [(0, 0, 5.3, 2.3, 1.1)]+R, 120, 1.5, .5, True, 5, 1.2)
# palma: tronco curvo a segmenti e 15 foglie piegate (geometria vera, materiale intonaco tinto)
p = Pezzo('palma_t'); X = lambda z: .16*(z/2.1)**2; n = 8
for i in range(9):
    z0, z1 = i*.95-.5, i*.95+.45; k0 = len(p.v)
    for z, r in ((z0, .25-.012*i), (z1, .31-.012*i)):
        for j in range(n+1): a = j/n*6.2832; p.v.append(V((X(max(z, 0))+math.cos(a)*r, math.sin(a)*r, z))); p.uv.append((j/n*.6, z/1.6)); p.la.append(LEG); p.co.append((1.25, 1.2, 1.1))
    for j in range(n): p.f.append((k0+j, k0+j+1, k0+n+2+j, k0+n+1+j))
T = V((X(8.0), 0, 8.0)); rnd = random.Random(8)
for i in range(15):
    a = i*2.39996; su = .95-.085*i; d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)); L = 3.4+rnd.uniform(-.3, .4); c = []
    for k in range(7): u = k/6; c.append(T+d*L*u*(1-.12*u)+UP*(su*L*u*.8-1.75*u*u*(1.25-su*.3)))
    for k in range(6):
        g0, g1 = [.62*math.sin(math.pi*min(1, .12+.88*q/6))**.6 if q < 6 else .02 for q in (k, k+1)]; t = (.33+.05*k, .62+.05*k, .17) if i < 11 else (.55, .6, .22)
        for s in (-1, 1):
            q = [c[k], c[k+1], c[k+1]+w*s*g1-UP*g1*.45, c[k]+w*s*g0-UP*g0*.45]
            if s > 0: q = q[::-1]
            p.quad(*q, INT, t, 9); p.quad(*q[::-1], INT, tuple(x*.7 for x in t), 9)
p.chiudi(None, 1.5, .35)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True, export_apply=False)
