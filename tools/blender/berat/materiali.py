"""Materiali di Berat fatti in Blender: ogni tessera è una piccola scena 3D (pietre, coppi, assi, ciottoli) ripresa dall'alto.
Si salvano colore × ombra morbida e rilievo (normali). Uso: <venv con bpy>/bin/python materiali.py <cartella> <nome>   nomi: pietra coppi intonaco legno ciottoli finestre foglie"""
import bpy, sys, math, random, os
import numpy as np, OpenEXR
from PIL import Image
from mathutils import noise, Vector
OUT, NOME = sys.argv[-2], sys.argv[-1]
os.makedirs(OUT, exist_ok=True)
S = None
def scena(w, h, px, py, samples=48, trasp=False):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = (w/2, h/2, 10); S.camera = o
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = samples; S.cycles.use_denoising = False
    S.render.resolution_x, S.render.resolution_y = px, py; S.render.film_transparent = trasp
    w0 = bpy.data.worlds.new('w'); S.world = w0; w0.light_settings.distance = .25
    v = S.view_layers[0]; v.use_pass_diffuse_color = v.use_pass_normal = v.use_pass_ambient_occlusion = True
MAT = {}
def mat(col):
    k = tuple(round(x, 3) for x in col)
    if k not in MAT:
        m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*k, 1); b.inputs['Roughness'].default_value = 1; MAT[k] = m
    return MAT[k]
def lin(h): return tuple(((int(h[i:i+2], 16)/255)**2.2) for i in (1, 3, 5))
def mesh(vs, fs, col, smooth=True):
    m = bpy.data.meshes.new('m'); m.from_pydata(vs, [], fs); m.materials.append(mat(col)); o = bpy.data.objects.new('o', m); S.collection.objects.link(o)
    if smooth: m.polygons.foreach_set('use_smooth', [True]*len(m.polygons))
    return o
def piano(w, h, col, z=0): return mesh([(-1, -1, z), (w+1, -1, z), (w+1, h+1, z), (-1, h+1, z)], [(0, 1, 2, 3)], col, False)
def sasso(cx, cy, w, h, alt, col, seme, ruv=.03, tondo=.35, rot=0, n=14):
    """un blocco con spigoli consumati: griglia rialzata con profilo a superellisse e superficie mossa"""
    vs, fs = [], []; c, s = math.cos(rot), math.sin(rot); e = 2/tondo
    for j in range(n+1):
        for i in range(n+1):
            u, v = i/n*2-1, j/n*2-1; d = (abs(u)**e+abs(v)**e)**(1/e); k = max(abs(u), abs(v)); f = k/d if d > 1e-6 else 1
            x, y = u*f*w/2, v*f*h/2; r = min(1, k)
            q = noise.noise(Vector((x*3+seme*7.1, y*3+seme*3.3, seme))) ; q2 = noise.noise(Vector((x*11+seme, y*11, seme*2)))
            z = alt*(1-r**6)*(1+.25*q)+ruv*(q+.5*q2)*(1-r**4)
            m = 1+.07*q*(r**2); vs.append((cx+(x*c-y*s)*m, cy+(x*s+y*c)*m, z))
    for j in range(n):
        for i in range(n): a = j*(n+1)+i; fs.append((a, a+1, a+n+2, a+n+1))
    return mesh(vs, fs, col)
def ripeti(w, h, x, y, r):
    for dx in (-w, 0, w):
        for dy in (-h, 0, h):
            if -r < x+dx < w+r and -r < y+dy < h+r: yield x+dx, y+dy
def varia(rnd, base, k=.12, t=.04):
    f = 1+rnd.uniform(-k, k); return tuple(max(0, min(1, c*f*(1+rnd.uniform(-t, t)))) for c in base)
def macchie(px, py, scala, semi=0, ott=4):
    """rumore che si ripete ai bordi"""
    rng = np.random.default_rng(semi); a = np.zeros((py, px)); amp = 1; tot = 0
    for o in range(ott):
        n = scala*2**o; g = rng.random((n, n)); y, x = np.mgrid[0:py, 0:px]; x = x/px*n; y = y/py*n; xi, yi = x.astype(int), y.astype(int); fx, fy = x-xi, y-yi; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy)
        G = lambda i, j: g[j % n, i % n]
        a += amp*((G(xi, yi)*(1-fx)+G(xi+1, yi)*fx)*(1-fy)+(G(xi, yi+1)*(1-fx)+G(xi+1, yi+1)*fx)*fy); tot += amp; amp *= .55
    return a/tot
def rendi(nome, ao=1., alfa=False, sporco=None, salva=True, segno=1):
    p = f'{OUT}/{nome}.exr'; f = S.render.image_settings
    try: f.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    f.file_format = 'OPEN_EXR_MULTILAYER'; S.render.filepath = p; bpy.ops.render.render(write_still=True)
    ch = {k: v for q in OpenEXR.File(p, separate_channels=True).parts for k, v in q.channels.items()}
    P = lambda s, c: next(np.array(v.pixels, dtype=np.float32) for k, v in ch.items() if s in k and k.endswith('.'+c))
    A = next(np.array(v.pixels) for k, v in ch.items() if 'Combined' in k and k.endswith('.A'))
    try: C = np.stack([P('Diffuse Color', c) for c in 'RGB'], -1); O = P('Ambient Occlusion', 'R')
    except StopIteration: C = np.stack([P('DiffCol', c) for c in 'RGB'], -1); O = P('AO', 'R')
    N = np.stack([P('Normal', c) for c in 'XYZ'], -1); os.remove(p)
    from scipy.ndimage import gaussian_filter
    O = gaussian_filter(O, .8, mode='wrap'); C = C*(1-ao+ao*np.clip(O, 0, 1))[..., None]
    if sporco is not None: C = C*sporco[..., None]
    rgb = np.clip(C, 0, 1)**(1/2.2); L = np.linalg.norm(N, axis=-1, keepdims=True); N = np.where(L > 1e-3, N/np.maximum(L, 1e-3), [0, 0, 1])
    im = (np.dstack([rgb, A]) if alfa else rgb)*255
    if salva: Image.fromarray(im.round().astype('uint8')).save(f'{OUT}/{nome}.png'); Image.fromarray(((N*.5+.5)*255).round().astype('uint8')).save(f'{OUT}/{nome}-n.png')
    return rgb, N, A
R = random.Random(7)
if NOME == 'pietra':   # muratura a corsi, 3,2 × 3,2 m
    W = 3.2; scena(W, W, 512, 512); piano(W, W, lin('#a5957a')); y = 0; k = 0
    righe = [.40, .32, .46, .30, .42, .36, .50, .44]; f = W/sum(righe)
    for a in righe:
        a *= f; x0 = R.uniform(0, 1); x = 0; L = []
        while x < W-.3: q = min(R.uniform(.42, .95), W-x); q = W-x if W-x-q < .34 else q; L.append((x, q)); x += q
        for x, q in L:
            c = varia(R, lin(R.choice(['#d8c6a2', '#cdb994', '#e0d0b0', '#c4ae8a', '#d3bf9a', '#bfae92'])), .13)
            for X, Y in ripeti(W, W, (x+q/2+x0) % W, y+a/2, 1.2): sasso(X, Y, q-.035, a-.035, .07+(k % 5)*.008, c, k, tondo=.24)
            k += 1
        y += a
    rendi('pietra', 1, sporco=.80+.38*macchie(512, 512, 4, 2))
if NOME == 'coppi':    # tetto di coppi, 2,4 m di larghezza × 2,4 m di falda (v cresce verso il colmo)
    W = 2.4; scena(W, W, 512, 512); piano(W, W, lin('#5a2a18')); nx, ny = 10, 6; px, py = W/nx, W/ny; k = 0
    for j in range(ny):
        for i in range(nx):
            for tipo in (0, 1):
                c = varia(R, lin(R.choice(['#d2693c', '#c65a32', '#dd7a48', '#b9522f', '#cf7145', '#d98a5c', '#a9553a'])), .16, .05); dj = R.uniform(-.02, .02); rot = R.uniform(-.03, .03)
                for X, Y in ripeti(W, W, (i+(.5 if tipo else 0))*px, (j+.5)*py, 1):
                    vs, fs = [], []; n = 10; m = 5; l = py*1.22
                    for b in range(m+1):
                        t = b/m; r = px*(.40-.07*t if not tipo else .30+.05*t); z0 = (.075-.055*t) if not tipo else .02*(1-t)
                        for a in range(n+1):
                            an = math.pi*a/n; x = -math.cos(an)*r; z = math.sin(an)*r*.85; z = z0+z if not tipo else .055-z*.4+z0
                            yy = -l/2+t*l+dj; vs.append((X+x+yy*rot, Y+yy, z))
                    for b in range(m):
                        for a in range(n): q = b*(n+1)+a; fs.append((q, q+1, q+n+2, q+n+1))
                    if not tipo:  # bordo spesso del coppo
                        q0 = len(vs); vs += [(x, y, z-.022) for x, y, z in vs[:n+1]]; fs += [(a+1, a, q0+a, q0+a+1) for a in range(n)]
                    mesh(vs, fs, c)
    rendi('coppi', 1, sporco=.78+.42*macchie(512, 512, 3, 5))
if NOME == 'legno':    # assi, 1,6 × 1,6 m, vena lungo v
    W = 1.6; scena(W, W, 512, 512); piano(W, W, lin('#1f120a')); n = 8
    for i in range(n):
        c = varia(R, lin(R.choice(['#7a4a2b', '#6b3f24', '#865434', '#734528'])), .14)
        vs, fs = [], []; a, b = 10, 60; w = W/n-.018
        for y in range(b+1):
            for x in range(a+1):
                u = x/a*2-1; X = (i+.5)*W/n+u*w/2; Y = -.1+y/b*(W+.2); ang = Y/W*2*math.pi
                g = noise.noise(Vector((X*42+i*9, math.cos(ang)*1.1, math.sin(ang)*1.1))); vs.append((X, Y, .03*(1-abs(u)**8)+.0055*g))
        for y in range(b):
            for x in range(a): q = y*(a+1)+x; fs.append((q, q+1, q+a+2, q+a+1))
        mesh(vs, fs, c)
    v = np.zeros((512, 512))
    rng = np.random.default_rng(3); r = rng.random((1, 256)); r = np.repeat(np.repeat(r, 2, 1), 512, 0); rendi('legno', 1, sporco=(.74+.30*r+.22*macchie(512, 512, 6, 9)))
if NOME == 'ciottoli': # selciato consumato, 3,2 × 3,2 m
    W = 3.2; scena(W, W, 512, 512); piano(W, W, lin('#8c7d66'), .0); P = []; rng = random.Random(4)
    n = 13
    for j in range(n):
        for i in range(n): P.append([(i+.5+(.5 if j % 2 else 0)+rng.uniform(-.16, .16))*W/n % W, (j+.5+rng.uniform(-.12, .12))*W/n])
    for k, (x, y) in enumerate(P):
        c = varia(R, lin(R.choice(['#cfc3ad', '#bfb29b', '#d9cfbb', '#b3a68f', '#c9b797', '#a9a090'])), .12); w, h, ro = rng.uniform(.235, .275), rng.uniform(.205, .25), rng.uniform(-.25, .25)
        for X, Y in ripeti(W, W, x, y, .3): sasso(X, Y, w, h, .055, c, k, ruv=.012, tondo=.62, rot=ro, n=12)
    rendi('ciottoli', 1, sporco=.82+.34*macchie(512, 512, 4, 8))
if NOME == 'intonaco': # calce data a mano, 3,2 m: rilievo morbido, macchie e colature leggere
    W = 3.2; scena(W, W, 512, 512, 16); h = macchie(256, 256, 5, 1, 5); n = 256; H = lambda i, j: float(h[j % n, i % n])*.09
    vs = [(i/n*W, j/n*W, H(i, j)) for j in range(n+1) for i in range(n+1)]; fs = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    mesh(vs, fs, lin('#f7f1e4')); m = macchie(512, 512, 3, 11, 5); rendi('intonaco', .5, sporco=.86+.2*m)
if NOME == 'finestre': # 4 riquadri: persiane chiuse, vetri con tendina, accesa con persona, accesa con persona che saluta (1,15 × 1,5 m l'uno)
    w, h = 1.15, 1.5; scena(w*4, h, 1024, 334, 96); piano(5, 2, lin('#241408'), -.3)
    def box(x0, x1, y0, y1, z0, z1, col, dx=0):
        x0 += dx; x1 += dx; b = .008; vs = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0+b, y0+b, z1), (x1-b, y0+b, z1), (x1-b, y1-b, z1), (x0+b, y1-b, z1)]
        return mesh(vs, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], lin(col), False)
    def palla(x, y, z, rx, ry, rz, col):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(x, y, z)); o = bpy.context.object; o.scale = (rx, ry, rz); bpy.ops.object.shade_smooth(); o.data.materials.append(mat(lin(col)))
    for k in range(4):
        D = k*w; T = '#5e3820'
        for a in ((0, .1, 0, h), (w-.1, w, 0, h), (0, w, h-.1, h), (0, w, 0, .1)): box(*a, -.3, .06, T, D)
        if k == 0:
            for a, b in ((.11, .565), (.585, 1.04)):
                box(a, a+.06, .11, h-.11, -.1, .0, '#7a4b2c', D); box(b-.06, b, .11, h-.11, -.1, .0, '#7a4b2c', D); box(a, b, .11, .19, -.1, 0, '#7a4b2c', D); box(a, b, h-.19, h-.11, -.1, 0, '#7a4b2c', D); box(a, b, .72, .78, -.1, 0, '#7a4b2c', D)
                y = .2
                while y < h-.22: box(a+.05, b-.05, y, y+.045, -.12, -.03 if int(y*100) % 2 else -.035, '#8a5836', D); y += .062
        else:
            box(.1, w-.1, .1, h-.1, -.25, -.12, '#33475c' if k == 1 else '#ffcf73', D)
            if k == 1:
                for a, s in ((.1, 1), (w-.1, -1)):   # tendine di pizzo
                    n = 24; vs = []; fs = []
                    for j in range(13):
                        t = j/12; L = .36-.2*math.sin(t*math.pi*.5)**2
                        for i in range(n+1): vs.append((D+a+s*L*i/n, h-.1-t*1.0, -.09+.02*math.sin(i*1.4)))
                    for j in range(12):
                        for i in range(n): q = j*(n+1)+i; fs.append((q, q+1, q+n+2, q+n+1) if s < 0 else (q+1, q, q+n+1, q+n+2))
                    mesh(vs, fs, lin('#e9e2d2'))
            else:
                X = D+.575; palla(X, .30, -.04, .27, .36, .08, '#a3262a' if k == 2 else '#2f4f7a'); palla(X, .80, 0, .15, .18, .09, '#d9a279'); palla(X, .93, .0, .152, .10, .095, '#f4efe4' if k == 3 else '#2b1a12')
                for s in (-1, 1):
                    palla(X+s*.055, .82, .085, .016, .022, .01, '#1c120c')
                    if k == 3 or s > 0: palla(X+s*.36, .82 if k == 3 else .62, 0, .055, .065, .04, '#d9a279'); palla(X+s*.29, .60 if k == 3 else .45, -.02, .075, .24, .045, '#a3262a' if k == 2 else '#2f4f7a')
                palla(X, .735, .08, .045, .014, .012, '#8a3a2c')
            box(w/2-.03, w/2+.03, .1, h-.1, -.1, .02 if k == 1 else -.09, '#6d4327', D); 
            if k == 1: box(.1, w-.1, 1.02, 1.07, -.1, .02, '#6d4327', D); box(.1, w-.1, .54, .58, -.1, .015, '#6d4327', D)
    S.world.light_settings.distance = .18; rgb, N, A = rendi('finestre', .85)
if NOME == 'foglie':   # 4 ciuffi con trasparenza: olivo, platano, cipresso, cespuglio (512 px l'uno)
    scena(4, 1, 1024, 256, 64, True); S.world.light_settings.distance = .12
    def foglia(x, y, z, l, w, an, incl, col, punte=0):
        n = 6; vs = []; fs = []; c, s = math.cos(an), math.sin(an)
        for i in range(n+1):
            t = i/n; q = math.sin(math.pi*min(1, t**.8))**.8*w/2+(.0005); q *= (1+punte*(i % 2)*.7)
            for u, zz in ((-q, .18*w), (0, 0), (q, .18*w)): X = t*l; Z = z+zz+math.sin(t*2.2)*l*incl; vs.append((x+X*c-u*s, y+X*s+u*c, Z))
        for i in range(n):
            for j in (0, 1): a = i*3+j; fs.append((a, a+3, a+4, a+1))
        mesh(vs, fs, col)
    TIPI = [(['#8fa27a', '#a3b38c', '#76896a', '#bcc8a4', '#66785a'], 300, .17, .042, 0), (['#5f9a3c', '#74ad48', '#4b8431', '#8cbd58', '#3d7029'], 170, .19, .15, .5), (['#2f5e34', '#3b6e3c', '#264f2d', '#477d44', '#1f4427'], 420, .15, .03, 0), (['#56903a', '#6ba345', '#447a30', '#82b554', '#38682a'], 260, .13, .075, 0)]
    for k, (col, num, l, w, pt) in enumerate(TIPI):
        for i in range(num):
            a = R.uniform(0, 2*math.pi); r = .33*math.sqrt(R.random()); x, y = k+.5+math.cos(a)*r, .5+math.sin(a)*r
            if k == 2: x = k+.5+(x-k-.5)*.75; y = .06+R.random()*.72; an = math.pi/2+R.gauss(0, .42)
            else: an = a+R.gauss(0, .75)
            foglia(x, y, R.uniform(0, .5), l*R.uniform(.7, 1.15), w*R.uniform(.8, 1.2), an, R.uniform(-.2, .3), varia(R, lin(R.choice(col)), .12), pt)
    rendi('foglie', .9, alfa=True)
print('fatto', NOME)
if NOME == 'lastre':   # tetto di lastre di pietra grigia (Argirocastro), 2,4 × 2,4 m, v verso il colmo
    W = 2.4; scena(W, W, 512, 512); piano(W, W, lin('#3b4048')); ny = 7; py = W/ny; k = 0
    for j in range(ny):
        x0 = R.uniform(0, 1); x = 0; L = []
        while x < W-.2: q = min(R.uniform(.26, .56), W-x); q = W-x if W-x-q < .24 else q; L.append((x, q)); x += q
        for x, q in L:
            c = varia(R, lin(R.choice(['#8b929b', '#79818b', '#9aa0a6', '#6c747f', '#868a8c', '#a3a49f'])), .16, .03); dj = R.uniform(-.035, .035); a = R.uniform(-.05, .05); h = py*1.3
            for X, Y in ripeti(W, W, (x+q/2+x0) % W, (j+.5)*py+dj, 1.1):
                vs, fs = [], []; n = 8; p = [noise.noise(Vector((k*1.7, i*1.3, 0)))*.03 for i in range(n+1)]
                for b in range(n+1):      # spessa in basso, si infila sotto quella sopra
                    for i in range(n+1): u = i/n-.5; t = b/n; u2 = u*(q-.02); vs.append((X+u2+(t-.5)*a*h, Y-h/2+t*h+p[i]*(1-t)*(1 if b < 2 else .4), .085*(1-t)+.012*noise.noise(Vector((u2*7+k, t*4, k)))-(.012 if i in (0, n) else 0)))
                for b in range(n):
                    for i in range(n): m = b*(n+1)+i; fs.append((m, m+1, m+n+2, m+n+1))
                q0 = len(vs); vs += [(x1, y1, z1-.06) for x1, y1, z1 in vs[:n+1]]; fs += [(i+1, i, q0+i, q0+i+1) for i in range(n)]
                mesh(vs, fs, c)
            k += 1
    rendi('lastre', 1, sporco=.76+.46*macchie(512, 512, 3, 8))
