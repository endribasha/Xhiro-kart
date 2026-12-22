"""Case, castello, moschee, chiesa e alberi di Berat, modellati in Blender (geometria scritta qui, ombre dei contatti calcolate con i raggi).
Uso: <venv con bpy>/bin/python modelli.py <uscita.glb>. Assi Blender: x destra, -y davanti, z su. Metri.
Ogni vertice porta: colore (tinta × ombra), uv0 (in tessere del materiale), uv1.x = materiale (0 pietra 1 coppi 2 legno 3 ciottoli 4 intonaco)."""
import bpy, sys, math, random
from mathutils import Vector as V, noise
from mathutils.bvhtree import BVHTree
OUT = sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True)
PIE, COP, LEG, CIO, INT = range(5); TILE = [3.2, 2.4, 1.6, 3.2, 3.2]; UP = V((0, 0, 1))
class Pezzo:
    def __init__(s, nome, low=False): s.n, s.low, s.v, s.f, s.uv, s.la, s.co, s.no, s.win, s.fin = nome, low, [], [], [], [], [], None, [], .9
    def quad(s, a, b, c, d, la, t=1, seg=None, ruota=False, off=None):
        """a b in basso, c d in alto (antiorario visto da fuori); suddivide in caselle di 'seg' metri"""
        a, b, c, d = map(V, (a, b, c, d)); seg = 99 if s.low else (seg or 1.5)
        U, W = ((b-a).length+(c-d).length)/2, ((d-a).length+(c-b).length)/2; nu, nv = max(1, round(U/seg)), max(1, round(W/seg)); T = TILE[la]
        n = (b-a).cross(d-a); n = (n if n.length > 1e-6 else (c-a).cross(d-a)).normalized(); u = UP.cross(n); u = u.normalized() if u.length > .05 else V((1, 0, 0)); v = n.cross(u); o = V(off or (0, 0, 0))
        k0 = len(s.v)
        for j in range(nv+1):
            for i in range(nu+1): p = a.lerp(b, i/nu).lerp(d.lerp(c, i/nu), j/nv); q = p-o; s.v.append(p); s.uv.append((q.dot(v)/T, q.dot(u)/T) if ruota else (q.dot(u)/T, q.dot(v)/T)); s.la.append(la); s.co.append(t if isinstance(t, tuple) else (t, t, t))
        for j in range(nv):
            for i in range(nu): q = k0+j*(nu+1)+i; s.f.append((q, q+1, q+nu+2, q+nu+1))
    def box(s, x0, x1, y0, y1, z0, z1, la, t=1, no='', ruota=False, seg=None):
        """facce: d davanti (-y), r retro, s sinistra, e destra, a alto, b basso; 'no' = facce da saltare"""
        q = lambda *p: s.quad(*p, la, t, seg, ruota)
        if 'd' not in no: q((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
        if 'r' not in no: q((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1))
        if 's' not in no: q((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1))
        if 'e' not in no: q((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))
        if 'a' not in no: q((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        if 'b' not in no: q((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))
    def trave(s, a, b, g, la=LEG, t=.8):
        a, b = V(a), V(b); d = (b-a).normalized(); u = d.cross(UP); u = (u if u.length > .05 else V((1, 0, 0))).normalized()*g/2; v = d.cross(u).normalized()*g/2
        for p, q in ((u+v, u-v), (u-v, -u-v), (-u-v, -u+v), (-u+v, u+v)): s.quad(a+q, a+p, b+p, b+q, la, t, 9, True)
    def parete(s, o, u, W, z0, z1, buchi, la, t=1, prof=.16, tel=True, pietra=False):
        """parete con finestre vere: buchi = [(u0,u1,za,zb,tipo)], tipo f finestra, p porta, c cieca"""
        o, u = V(o), V(u); n = u.cross(UP); P = lambda a, z, k=0: o+u*a+UP*z+n*k
        for (a, b, c, d, tipo) in buchi:
            if tipo == 'f': m = P((a+b)/2, (c+d)/2, -prof+.03 if not s.low else .04); s.win.append((m.x, m.y, m.z, math.atan2(n.x, -n.y), b-a+(.02 if not s.low else .2), d-c+(.02 if not s.low else .2)))
        if s.low:
            s.quad(P(0, z0), P(W, z0), P(W, z1), P(0, z1), la, t)
            for (a, b, c, d, tipo) in buchi:
                if tipo == 'p': s.quad(P(a, c, .04), P(b, c, .04), P(b, d, .04), P(a, d, .04), LEG, .6)
            return
        xs, zs = sorted({0, W, *[q for h in buchi for q in h[:2]]}), sorted({z0, z1, *[q for h in buchi for q in h[2:4]]})
        for i in range(len(xs)-1):
            for j in range(len(zs)-1):
                a, b, c, d = xs[i], xs[i+1], zs[j], zs[j+1]
                if b-a < 1e-4 or d-c < 1e-4 or any(h[0]-1e-4 <= a and b <= h[1]+1e-4 and h[2]-1e-4 <= c and d <= h[3]+1e-4 for h in buchi): continue
                s.quad(P(a, c), P(b, c), P(b, d), P(a, d), la, t)
        for (a, b, c, d, tipo) in buchi:
            r = LEG if tel and tipo == 'f' and not pietra else PIE; q = .7 if r == LEG else .95
            for x in ((P(a, c), P(a, c, -prof), P(a, d, -prof), P(a, d)), (P(b, c, -prof), P(b, c), P(b, d), P(b, d, -prof)), (P(a, d, -prof), P(b, d, -prof), P(b, d), P(a, d)), (P(a, c), P(b, c), P(b, c, -prof), P(a, c, -prof))): s.quad(*x, r, q, 9)
            if tipo == 'p': s.quad(P(a, c, -prof), P(b, c, -prof), P(b, d, -prof), P(a, d, -prof), LEG, .75, 9); g = .16; r = PIE; q = 1.12
            else: g = .10 if r == LEG else .16
            k = .05; A, B, C, D = a-g, b+g, c-(g if tipo == 'f' else 0), d+g       # cornice in rilievo
            for (x0, x1, y0, y1) in ((A, a, C, D), (b, B, C, D), (a, b, d, D)) + (((a, b, C, c),) if tipo == 'f' else ()): s.quad(P(x0, y0, k), P(x1, y0, k), P(x1, y1, k), P(x0, y1, k), r, q, 9, r == LEG and x1-x0 > y1-y0)
            s.quad(P(A, C), P(A, C, k), P(A, D, k), P(A, D), r, q, 9); s.quad(P(B, C, k), P(B, C), P(B, D), P(B, D, k), r, q, 9); s.quad(P(A, D, k), P(B, D, k), P(B, D), P(A, D), r, q, 9)
            if tipo == 'f':  # davanzale
                w0, w1, z = A-.04, B+.04, C; s.quad(P(w0, z-.07, .13), P(w1, z-.07, .13), P(w1, z, .13), P(w0, z, .13), r, q*1.1, 9, r == LEG); s.quad(P(w0, z, .13), P(w1, z, .13), P(w1, z, 0), P(w0, z, 0), r, q*1.1, 9, r == LEG); s.quad(P(w0, z-.07, 0), P(w1, z-.07, 0), P(w1, z-.07, .13), P(w0, z-.07, .13), r, q*.8, 9)
    def tetto(s, x0, x1, y0, y1, z, gr=.7, pend=.46, la=COP, t=1):
        """tetto a padiglione con gronda, sottogronda di legno e colmi"""
        X0, X1, Y0, Y1 = x0-gr, x1+gr, y0-gr, y1+gr; w, d = X1-X0, Y1-Y0; m = min(w, d)/2; h = m*pend; e = .10; z -= gr*pend*.35
        r = (V((X0+m, Y0+m, z+h+e)), V((X1-m, Y1-m, z+h+e))); A, B, C, D = V((X0, Y0, z+e)), V((X1, Y0, z+e)), V((X1, Y1, z+e)), V((X0, Y1, z+e))
        R0, R1 = r; lungo = w >= d; sg = 1.2
        if lungo: F = ((A, B, R1, R0), (C, D, R0, R1), (B, C, R1, R1), (D, A, R0, R0))
        else: F = ((B, C, R1, R0), (D, A, R0, R1), (A, B, R0, R0), (C, D, R1, R1))
        for q in F: s.quad(*q, la, t, sg)
        for a, b in ((A, B), (B, C), (C, D), (D, A)): s.quad(a-UP*e*1.6, b-UP*e*1.6, b, a, LEG if la == COP else la, .6, 9, True)
        zz = z-e*.6; s.quad((X0, Y1, zz), (X1, Y1, zz), (X1, Y0, zz), (X0, Y0, zz), LEG, .75, 1.6)
        if not s.low and la == COP:   # colmi di coppi
            def colmo(a, b):
                L = (b-a).length; n = max(1, round(L/.55)); d = (b-a)/n; u = d.cross(UP).normalized()
                for i in range(n):
                    p, q = a+d*i, a+d*(i+1.12); T = t*random.uniform(.82, 1.12); g0, g1 = .17, .14
                    pr = lambda c, g: [c-u*g-UP*.03, c-u*g*.6+UP*g*.75, c+u*g*.6+UP*g*.75, c+u*g-UP*.03]
                    P, Q = pr(p, g0), pr(q, g1)
                    for k in range(3): s.quad(P[k+1], P[k], Q[k], Q[k+1], COP, T*1.0, 9)
            for a, b in (((A, R0), (D, R0), (B, R1), (C, R1)) if lungo else ((A, R0), (B, R0), (C, R1), (D, R1))): colmo(a, b)
            if (R1-R0).length > .4: colmo(R0, R1)
        return z+h
    def comignolo(s, x, y, z, h=1.5):
        s.box(x-.34, x+.34, y-.28, y+.28, z-1.4, z+h, INT, .95, 'b')
        if not s.low:
            s.box(x-.42, x+.42, y-.36, y+.36, z+h-.32, z+h-.2, PIE, 1)
            for dx in (-.24, .24): s.box(x+dx-.07, x+dx+.07, y-.24, y+.24, z+h, z+h+.26, INT, .9, 'b')
        q = z+h+(.26 if not s.low else 0); s.quad((x-.5, y-.42, q), (x+.5, y-.42, q), (x+.5, y, q+.26), (x-.5, y, q+.26), COP); s.quad((x+.5, y+.42, q), (x-.5, y+.42, q), (x-.5, y, q+.26), (x+.5, y, q+.26), COP)
    def giro(s, prof, n, la, t=1, a0=0, a1=2*math.pi, cx=0, cy=0, tz=None):
        """solido di rotazione: prof = [(r,z)...] dal basso"""
        T = TILE[la]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            L = math.hypot(r1-r0, z1-z0); m = 1 if s.low else max(1, round(L/2)); R = max(r0, r1, .3); k0 = len(s.v)
            for j in range(m+1):
                for i in range(n+1): a = a0+(a1-a0)*i/n; r = r0+(r1-r0)*j/m; z = z0+(z1-z0)*j/m; s.v.append(V((cx+math.sin(a)*r, cy-math.cos(a)*r, z))); s.uv.append((a*R/T, (z if abs(z1-z0) > .3*L else z0+L*j/m)/T)); s.la.append(la); s.co.append((t, t, t))
            for j in range(m):
                for i in range(n): q = k0+j*(n+1)+i; s.f.append((q, q+1, q+n+2, q+n+1))
    # --- fine: ombra dei contatti e mesh Blender
    def chiudi(s, terra=0., dist=2.4, forza=.72, liscia=False):
        bvh = BVHTree.FromPolygons([tuple(p) for p in s.v], s.f); rnd = random.Random(1); D = []
        for i in range(40): z = math.sqrt((i+.5)/40); a = i*2.39996; r = math.sqrt(1-z*z); D.append((r*math.cos(a), r*math.sin(a), z))
        N = [V((0, 0, 0)) for _ in s.v]; C = [V((0, 0, 0)) for _ in s.v]; K = [0]*len(s.v)
        for f in s.f:
            p = [s.v[i] for i in f]; n = (p[1]-p[0]).cross(p[3]-p[0])+(p[2]-p[1]).cross(p[3]-p[2]); m = (p[0]+p[1]+p[2]+p[3])/4
            for i in f: N[i] += n; C[i] += m; K[i] += 1
        for i, p in enumerate(s.v):
            n = N[i].normalized(); c = C[i]/K[i]; o = p.lerp(c, .12)+n*.02; u = n.orthogonal().normalized(); w = n.cross(u); oc = 0
            for a, b, z in D:
                d = u*a+w*b+n*z; h = bvh.ray_cast(o, d, dist)
                if h[0] is not None: oc += 1-(h[3]/dist)**.7*.8
                elif terra is not None and d.z < 0 and 0 < (terra-o.z)/d.z < dist and o.z > terra: oc += .5
            k = 1-forza*(.72 if s.la[i] == INT else 1)*min(1, oc/len(D)*1.25); k = k if n.z > -.5 else k*.8; x = s.co[i]; s.co[i] = (x[0]*k, x[1]*k**1.04, x[2]*(k**.92))
        salva(s.n, s.v, s.f, s.uv, s.la, s.co, None, dict(finestre=[round(q, 3) for w in s.win for q in w]) if s.win else {})
        print(f'{s.n:22s} {sum(2 if len({tuple(s.v[i]) for i in f}) == 4 else 1 for f in s.f):6d} triangoli  finestre {len(s.win)}')
def salva(nome, v, f, uv, la, co, normali=None, extra={}):
    m = bpy.data.meshes.new(nome); F = []
    for q in f:
        r = []; [r.append(i) for i in q if not any((v[i]-v[j]).length < 1e-5 for j in r)]
        if len(r) >= 3: F.append(r)
    m.from_pydata([tuple(p) for p in v], [], F); a = m.uv_layers.new(name='uv0'); b = m.uv_layers.new(name='uv1'); c = m.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, x in enumerate(co): c.data[i].color = (min(1, x[0]*.8), min(1, x[1]*.8), min(1, x[2]*.8), 1)   # ×0,8: nel gioco si rimoltiplica ×1,25
    for l in m.loops: a.data[l.index].uv = uv[l.vertex_index]; b.data[l.index].uv = (la[l.vertex_index]/8, 0)
    m.color_attributes.active_color_index = 0; m.color_attributes.render_color_index = 0
    if normali: m.polygons.foreach_set('use_smooth', [True]*len(m.polygons)); m.normals_split_custom_set_from_vertices([tuple(n) for n in normali])
    o = bpy.data.objects.new(nome, m); bpy.context.scene.collection.objects.link(o)
    for k, x in extra.items(): o[k] = x
# ---------- case ----------
def fila(W, n, w=.92, marg=.3): p = (W-2*marg)/n; return [(marg+p*(i+.5)-w/2, marg+p*(i+.5)+w/2) for i in range(n)]
def base(p, W, D, h0, porta=.5, fin=(.18, .82), t=1):
    p.quad((-W/2, -D/2, -5), (W/2, -D/2, -5), (W/2, -D/2, 0), (-W/2, -D/2, 0), PIE, t, 5)
    B = [(W*porta-.62, W*porta+.62, .02, 2.15, 'p')]+[(W*q-.33, W*q+.33, 1.15, 2.0, 'f') for q in fin if abs(W*q-W*porta) > 1.2]
    p.parete((-W/2, -D/2, 0), (1, 0, 0), W, 0, h0, B, PIE, t, .24, pietra=True)
    for sx in (-1, 1):
        o, u = ((-W/2, D/2, 0), (0, -1, 0)) if sx < 0 else ((W/2, -D/2, 0), (0, 1, 0)); p.parete(o, u, D, -5, h0, [(D*.5-.3, D*.5+.3, 1.2, 1.95, 'f')], PIE, t, .24, pietra=True)
    p.quad((W/2, D/2, -5), (-W/2, D/2, -5), (-W/2, D/2, h0), (W/2, D/2, h0), PIE, t)
def piano(p, x0, x1, y0, y1, z0, z1, nf, nl=2, zf=.95, hf=1.4, w=.92, dietro=True, lati=(1, 1), t=1, ang=True, salta=None):
    """piano bianco con la fila di finestre; travi sotto e sopra"""
    W, D = x1-x0, y1-y0; H = z1-z0; za = z0+min(zf, H-hf-.35); zb = za+hf
    p.parete((x0, y0, 0), (1, 0, 0), W, z0, z1, [(a, b, za, zb, 'f') for a, b in fila(W, nf, w) if not (salta and salta((a+b)/2+x0))], INT, t)
    for k, (o, u) in enumerate((((x0, y1, 0), (0, -1, 0)), ((x1, y0, 0), (0, 1, 0)))):
        p.parete(o, u, D, z0, z1, [(a, b, za, zb, 'f') for a, b in fila(D, nl, w, .5)] if lati[k] and nl else [], INT, t)
    if dietro: p.parete((x1, y1, 0), (-1, 0, 0), W, z0, z1, [(a, b, za, zb, 'f') for a, b in fila(W, max(2, nf-3), w, .8)], INT, t)
    p.quad((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0), LEG, .6, 1.5)
    if p.low: p.box(x0-.05, x1+.05, y0-.05, y1+.05, z0-.02, z0+.2, LEG, .75, 'ab', True); return
    p.box(x0-.07, x1+.07, y0-.07, y1+.07, z0-.06, z0+.16, LEG, .8, 'r', True, 9)
    p.box(x0-.04, x1+.04, y0-.04, y1+.04, za-.34, za-.24, LEG, .8, 'rab', True, 9)
    if ang:
        for x in (x0, x1): p.box(x-.09, x+.09, y0-.05, y0+.13, z0+.16, z1, LEG, .78, 'ab', False, 9)
def mensole(p, x0, x1, y, yb, z, n):
    if p.low: return
    for i in range(n): x = x0+(x1-x0)*(i+.5)/n; p.trave((x, yb+.02, z-.85), (x, y+.12, z-.08), .13); p.box(x-.08, x+.08, y-.12, yb, z-.2, z-.05, LEG, .75, 'r', False, 9)
def casa(nome, f):
    for low in (False, True): p = Pezzo(nome+('_l' if low else ''), low); random.seed(nome); f(p); p.chiudi()
def c_fila(p):      # 8 × 7 × 6.4: piano alto sporgente con cinque finestre
    base(p, 7.6, 6.6, 3); piano(p, -4, 4, -3.9, 3.4, 3, 6.4, 5, 3); mensole(p, -3.6, 3.6, -3.9, -3.3, 3, 5); p.tetto(-4, 4, -3.9, 3.4, 6.4); p.comignolo(1.7, 1.2, 7.8)
def c_bovindo(p):   # 8.6 × 7 × 6.4: corpo centrale che sporge
    base(p, 8.4, 6.8, 3, .5, (.14, .86)); piano(p, -4.3, 4.3, -3.4, 3.4, 3, 6.4, 6, 2, salta=lambda x: abs(x) < 2.4)
    piano(p, -1.95, 1.95, -4.5, -3.3, 3, 6.4, 3, 0, dietro=False); mensole(p, -1.8, 1.8, -4.5, -3.4, 3, 3); p.tetto(-4.3, 4.3, -3.4, 3.4, 6.4)
    z = 6.4-.2; g = .55; a, b, c, d = V((-1.95-g, -4.5-g, z)), V((1.95+g, -4.5-g, z)), V((1.2, -1.2, z+1.35)), V((-1.2, -1.2, z+1.35)); p.quad(a, b, c, d, COP, 1, 1.2); p.quad(b, V((1.95+g, -1.2, z)), c, c, COP, 1, 1.2); p.quad(V((-1.95-g, -1.2, z)), a, d, d, COP, 1, 1.2); p.quad(a-UP*.14, b-UP*.14, b, a, LEG, .6, 9, True); p.quad(V((-1.95-g, -3.3, z-.02)), V((1.95+g, -3.3, z-.02)), b, a, LEG, .7); p.comignolo(-2.4, .8, 7.7)
def c_doppio(p):    # 10 × 7.4 × 6.6: due bovindi e balcone in mezzo
    base(p, 9.8, 7, 3.1, .5, (.12, .3, .7, .88)); piano(p, -5, 5, -3.5, 3.6, 3.1, 6.6, 8, 3, salta=lambda x: abs(x) > 1.8)
    for s in (-1, 1): piano(p, s*3.4-1.6, s*3.4+1.6, -4.4, -3.4, 3.1, 6.6, 2, 0, dietro=False); mensole(p, s*3.4-1.5, s*3.4+1.5, -4.4, -3.5, 3.1, 3)
    p.box(-1.8, 1.8, -4.3, -3.5, 3.05, 3.2, LEG, .8, 'r', True, 9)
    if not p.low:
        for i in range(9): x = -1.7+i*.425; p.trave((x, -4.24, 3.2), (x, -4.24, 4.05), .06)
    p.box(-1.8, 1.8, -4.3, -4.18, 4.02, 4.14, LEG, .85, '', True, 9); p.tetto(-5, 5, -4.4, 3.6, 6.6); p.comignolo(3, 1.4, 8); p.comignolo(-3, 1.4, 8)
def c_alta(p):      # 7 × 6.4 × 8.4: tre piani, ognuno sporge un po' di più
    base(p, 6.4, 5.8, 2.8, .3, (.75,)); piano(p, -3.3, 3.3, -3.15, 3, 2.8, 5.5, 4, 2, .8, 1.35); mensole(p, -3, 3, -3.15, -2.9, 2.8, 4); piano(p, -3.5, 3.5, -3.65, 3.1, 5.5, 8.4, 5, 3, .8, 1.35, .84); mensole(p, -3.2, 3.2, -3.65, -3.15, 5.5, 4); p.tetto(-3.5, 3.5, -3.65, 3.1, 8.4); p.comignolo(-1.4, .8, 9.7)
def c_loggia(p):    # 8 × 6.8 × 6.2: metà finestre, metà loggia di legno (çardak)
    base(p, 7.8, 6.4, 3, .72, (.2, .42)); piano(p, -4, .3, -3.7, 3.3, 3, 6.2, 3, 3, lati=(1, 0)); mensole(p, -3.8, .2, -3.7, -3.2, 3, 3)
    p.parete((.3, -1.7, 0), (1, 0, 0), 3.7, 3, 6.2, [(.5, 1.5, 3.1, 5.2, 'p'), (2.2, 3.1, 3.95, 5.3, 'f')], INT); p.parete((4, -1.7, 0), (0, 1, 0), 5, 3, 6.2, [(a, b, 3.95, 5.35, 'f') for a, b in fila(5, 2)], INT); p.quad((4, 3.3, 3), (.3, 3.3, 3), (.3, 3.3, 6.2), (4, 3.3, 6.2), INT); p.quad((.3, -3.7, 3), (.3, -1.7, 3), (.3, -1.7, 6.2), (.3, -3.7, 6.2), INT)
    p.box(.3, 4.05, -3.75, -1.7, 2.92, 3.1, LEG, .8, 'r', True); mensole(p, .5, 4, -3.75, -3.2, 3, 3)
    for x in (.45, 1.65, 2.85, 3.95): p.trave((x, -3.65, 3.1), (x, -3.65, 6.2), .15)
    for a, b in (((.4, -3.65, 4), (4, -3.65, 4)), ((3.97, -3.65, 4), (3.97, -1.7, 4)), ((.4, -3.65, 5.9), (4, -3.65, 5.9))): p.trave(a, b, .11)
    if not p.low:
        for i in range(13): p.trave((.55+i*.28, -3.65, 3.1), (.55+i*.28, -3.65, 4), .05)
        for x in (1.05, 2.25, 3.4): p.box(x-.22, x+.22, -3.95, -3.72, 3.72, 3.95, COP, .9, '', False, 9); [p.box(x-.2+k*.13, x-.06+k*.13, -3.98, -3.74, 3.95, 4.18-(k % 2)*.07, INT, c, 'b', False, 9) for k, c in enumerate(((.75, .10, .08), (.30, .48, .16), (.85, .22, .16)))]
    p.tetto(-4, 4, -3.7, 3.3, 6.2); p.comignolo(-1.5, 1, 7.5)
def c_stretta(p):   # 5 × 4.6 × 6: per i vicoli, quasi senza sporgenze
    base(p, 4.9, 4.4, 2.9, .3, (.75,)); piano(p, -2.55, 2.55, -2.42, 2.3, 2.9, 6, 3, 2, .9, 1.45, .95); p.tetto(-2.55, 2.55, -2.42, 2.3, 6, .5); p.comignolo(.9, .7, 7)
def c_bassa(p):     # 7.4 × 6 × 5.4: pietra fino a metà, finestre larghe
    base(p, 7.2, 5.8, 2.6, .25, (.6, .85), .97); piano(p, -3.7, 3.7, -3.1, 3, 2.6, 5.4, 4, 2, .75, 1.3, 1.05); mensole(p, -3.5, 3.5, -3.1, -2.9, 2.6, 4); p.tetto(-3.7, 3.7, -3.1, 3, 5.4, .75); p.comignolo(1.8, .9, 6.6)
for n, f in dict(casa0=c_fila, casa1=c_bovindo, casa2=c_doppio, casa3=c_alta, casa4=c_loggia, casa5=c_stretta, casa6=c_bassa).items(): casa(n, f)
# ---------- castello: 0 = piano di ronda ----------
def merlo(p, x, y, w=1.15, s=.75, h=1.25, t=1): k = random.uniform(.88, 1.06); p.box(x-w/2, x+w/2, y-s/2, y+s/2, 0, h*k, PIE, t*random.uniform(.9, 1.08), 'b', False, .7)
random.seed(5)
p = Pezzo('mura')    # modulo di 4 m, spesso 3,2, fuori = -y
p.quad((-2, -1.95, -16), (2, -1.95, -16), (2, -1.6, -3), (-2, -1.6, -3), PIE, .96, 2.6); p.quad((-2, -1.6, -3), (2, -1.6, -3), (2, -1.6, -.75), (-2, -1.6, -.75), PIE); p.box(-2, 2, -1.78, -1.5, -.75, -.5, PIE, 1.12, 'rse'); p.quad((-2, -1.6, -.5), (2, -1.6, -.5), (2, -1.6, .45), (-2, -1.6, .45), PIE)
p.quad((2, 1.6, -16), (-2, 1.6, -16), (-2, 1.6, .1), (2, 1.6, .1), PIE, .97, 2.6); p.quad((-2, -.85, 0), (2, -.85, 0), (2, 1.6, 0), (-2, 1.6, 0), CIO, .9); p.quad((2, -.85, 0), (-2, -.85, 0), (-2, -.85, .45), (2, -.85, .45), PIE); p.quad((-2, -1.6, .45), (2, -1.6, .45), (2, -.85, .45), (-2, -.85, .45), PIE, 1.05)
for x in (-1, 1): k = random.uniform(.9, 1.1); p.box(x-.58, x+.58, -1.6, -.85, .45, 1.65*k, PIE, random.uniform(.92, 1.08), 'b', False, .6); p.box(x-.64, x+.64, -1.66, -.79, 1.65*k, 1.65*k+.12, PIE, 1.15, 'b', False, 1.3)
for x in (-1.5, -.5, .5, 1.5): p.box(x-.14, x+.14, -1.8, -1.55, -1.05, -.75, PIE, 1.05, 'ra', False, 9)
p.quad((-.09, -1.66, -4.6), (.09, -1.66, -4.6), (.09, -1.62, -3.2), (-.09, -1.62, -3.2), LEG, .12, 9); p.chiudi(None)
p = Pezzo('torre_tonda')
p.giro([(5.3, -16), (4.55, -6), (4.3, 1.4)], 20, PIE, 1); p.giro([(4.3, 1.4), (4.75, 1.75), (4.75, 2.1)], 20, PIE, 1.12); p.giro([(4.6, 2.1), (4.6, 3)], 20, PIE); p.giro([(4.6, 3), (3.8, 3), (3.8, 2.4), (.01, 2.4)], 20, CIO, .95)
for i in range(10):
    a = (i+.5)/10*2*math.pi; c, s = math.cos(a), math.sin(a); k = 4.2; h = 3+1.2*random.uniform(.85, 1.1)
    for (r0, r1, da) in ((3.8, 4.6, .16),):
        P = lambda r, d, z: (math.sin(a+d)*r, -math.cos(a+d)*r, z); t = random.uniform(.92, 1.08); d = .175
        p.quad(P(r1, -d, 3), P(r1, d, 3), P(r1, d, h), P(r1, -d, h), PIE, t, .7); p.quad(P(r0, d, 3), P(r0, -d, 3), P(r0, -d, h), P(r0, d, h), PIE, t); p.quad(P(r0, -d, 3), P(r1, -d, 3), P(r1, -d, h), P(r0, -d, h), PIE, t); p.quad(P(r1, d, 3), P(r0, d, 3), P(r0, d, h), P(r1, d, h), PIE, t); p.quad(P(r1, -d, h), P(r1, d, h), P(r0, d, h), P(r0, -d, h), PIE, t*1.15)
for a in (-.7, 0, .7, 2.4): P = lambda d, z, r=4.62: (math.sin(a+d)*r, -math.cos(a+d)*r, z); p.quad(P(-.03, -3.6), P(.03, -3.6), P(.03, -2), P(-.03, -2), LEG, .1, 9)
p.chiudi(None)
p = Pezzo('torre_quadra')
a, b, c = 4.6, 4.05, 4.4
for (sx, sy) in ((0, -1), (1, 0), (0, 1), (-1, 0)):
    R = lambda x, y, z: (x*-sy-y*-sx if False else (x if sy == -1 else -y if sx == 1 and False else 0), 0, 0)
    def Q(x, r, z): return (x*(-sy)+sx*r, x*sx+sy*r, z)
    p.quad(Q(-a, a, -16), Q(a, a, -16), Q(b, b, 1.2), Q(-b, b, 1.2), PIE, 1, 2); p.quad(Q(-b, b, 1.2), Q(b, b, 1.2), Q(c, c, 1.6), Q(-c, c, 1.6), PIE, 1.05); p.quad(Q(-c, c, 1.6), Q(c, c, 1.6), Q(c, c, 3), Q(-c, c, 3), PIE); p.quad(Q(-c, c, 3), Q(c, c, 3), Q(c-.8, c-.8, 3), Q(-c+.8, c-.8, 3), PIE, 1.1); p.quad(Q(c-.8, c-.8, 2.3), Q(-c+.8, c-.8, 2.3), Q(-c+.8, c-.8, 3), Q(c-.8, c-.8, 3), PIE, .95)
    for x in (-3.75, -1.25, 1.25):
        t = random.uniform(.92, 1.08); h = 3+1.25*random.uniform(.85, 1.1); x1 = x+1.25; r0, r1 = c-.8, c; p.quad(Q(x, r1, 3), Q(x1, r1, 3), Q(x1, r1, h), Q(x, r1, h), PIE, t, .7); p.quad(Q(x1, r0, 3), Q(x, r0, 3), Q(x, r0, h), Q(x1, r0, h), PIE, t); p.quad(Q(x, r0, 3), Q(x, r1, 3), Q(x, r1, h), Q(x, r0, h), PIE, t); p.quad(Q(x1, r1, 3), Q(x1, r0, 3), Q(x1, r0, h), Q(x1, r1, h), PIE, t); p.quad(Q(x, r1, h), Q(x1, r1, h), Q(x1, r0, h), Q(x, r0, h), PIE, t*1.15)
    p.quad(Q(-.1, b+.14, -2.6), Q(.1, b+.14, -2.6), Q(.1, b+.09, -1), Q(-.1, b+.09, -1), LEG, .1, 9)
p.quad((-3.6, -3.6, 2.3), (3.6, -3.6, 2.3), (3.6, 3.6, 2.3), (-3.6, 3.6, 2.3), CIO, .9); p.chiudi(None)
# ---------- moschee, minareto, chiesa ----------
def arco(p, o, u, w, z0, z1, sp, la, t, pr=.3):
    """arcata piena: parete w × (z0..z1) con arco aperto di raggio w/2-sp"""
    o, u = V(o), V(u); n = u.cross(UP); r = w/2-sp; zc = z1-r-.35; P = lambda a, z, k=0: o+u*a+UP*z+n*k; N = 10
    for k, seg in ((0, 1), (-pr, -1)):
        for i in range(N):
            a0, a1 = math.pi*(1-i/N), math.pi*(1-(i+1)/N); x0, x1 = w/2+r*math.cos(a0), w/2+r*math.cos(a1); q = [P(x0, zc+r*math.sin(a0), k), P(x1, zc+r*math.sin(a1), k), P(x1, z1, k), P(x0, z1, k)]
            p.quad(*(q if seg > 0 else [q[1], q[0], q[3], q[2]]), la, t, 9)
            if seg > 0: p.quad(q[0]-n*pr, q[1]-n*pr, q[1], q[0], la, t*.85, 9)
    for a, b in ((0, sp), (w-sp, w)):
        p.quad(P(a, z0), P(b, z0), P(b, z1), P(a, z1), la, t); p.quad(P(b, z0, -pr), P(a, z0, -pr), P(a, z1, -pr), P(b, z1, -pr), la, t); p.quad(P(b, z0), P(b, z0, -pr), P(b, zc, -pr), P(b, zc), la, t); p.quad(P(a, z0, -pr), P(a, z0), P(a, zc), P(a, zc, -pr), la, t)
def corpo(p, W, D, H, nf, nl):
    F = lambda L, n: [(a, b, 1.6, 3.5, 'f') for a, b in fila(L, n, .85, .6)]+[(a+.1, b-.1, 4.4, 5.3, 'f') for a, b in fila(L, n, .85, .6)]
    p.parete((-W/2, -D/2, 0), (1, 0, 0), W, -4, H, [q for q in F(W, nf) if abs((q[0]+q[1])/2-W/2) > .9 or q[2] > 4]+[(W/2-.75, W/2+.75, .1, 2.9, 'p')], INT, 1, .22, pietra=True); p.parete((-W/2, D/2, 0), (0, -1, 0), D, -4, H, F(D, nl), INT, 1, .22, pietra=True); p.parete((W/2, -D/2, 0), (0, 1, 0), D, -4, H, F(D, nl), INT, 1, .22, pietra=True); p.quad((W/2, D/2, -4), (-W/2, D/2, -4), (-W/2, D/2, H), (W/2, D/2, H), INT)
    p.box(-W/2-.06, W/2+.06, -D/2-.06, D/2+.06, -4, .7, PIE, 1.05, 'b'); p.box(-W/2-.12, W/2+.12, -D/2-.12, D/2+.12, H-.35, H-.1, PIE, 1.12, '')
def portico(p, W, D, n, z=3.6, y=2.4):
    w = W/n
    for i in range(n): arco(p, (-W/2+i*w, -D/2-y, 0), (1, 0, 0), w, .2, z, .2, PIE, 1.12)
    for s in (-1, 1): arco(p, (-W/2-.06, -D/2, 0) if s < 0 else (W/2+.06, -D/2-y, 0), (0, -1, 0) if s < 0 else (0, 1, 0), y, .2, z, .2, PIE, 1.12)
    p.box(-W/2-.3, W/2+.3, -D/2-y-.3, -D/2, -3, .2, PIE, 1.05, 'b'); g = .55; a, b, c, d = (-W/2-g, -D/2-y-g, z), (W/2+g, -D/2-y-g, z), (W/2+g, -D/2+.05, z+1.1), (-W/2-g, -D/2+.05, z+1.1); p.quad(a, b, c, d, COP, 1, 1.2); q = lambda v: (v[0], v[1], v[2]-.14); p.quad(q(a), q(b), b, a, LEG, .7, 9, True); p.quad(q((-W/2-g, -D/2, z)), q((W/2+g, -D/2, z)), q(b), q(a), LEG, .75)
    for v0, v1 in ((d, a), (b, c)): p.quad((v0[0], v0[1], z-.14), (v1[0], v1[1], z-.14), v1, v0, INT)
p = Pezzo('moschea'); corpo(p, 10, 9, 6.4, 4, 3); portico(p, 10, 9, 4); p.tetto(-5, 5, -4.5, 4.5, 6.4, .8, .5); p.chiudi()
p = Pezzo('moschea_cupola'); corpo(p, 11, 11, 6.6, 4, 4); portico(p, 11, 11, 5); p.quad((-5.6, -5.6, 6.6), (5.6, -5.6, 6.6), (5.6, 5.6, 6.6), (-5.6, 5.6, 6.6), COP, 1, 1.5); p.giro([(5.3, 6.6), (5.3, 8.3), (5.5, 8.3), (5.5, 8.6)], 16, INT, 1); p.giro([(5.3*math.cos(i/9*math.pi/2), 8.6+4.9*math.sin(i/9*math.pi/2)) for i in range(10)], 24, INT, (.60)); p.giro([(.16, 13.4), (.2, 13.8), (.05, 14), (.05, 15)], 6, LEG, 1); p.chiudi()
p = Pezzo('minareto')
p.box(-1.25, 1.25, -1.25, 1.25, -4, 3.4, PIE, 1.1, 'b'); p.giro([(1.75, 3.4), (1.1, 4.6)], 12, PIE, 1.1); p.giro([(1.1, 4.6), (1.02, 17)], 14, INT, 1); p.giro([(1.02, 17), (1.2, 17.3), (1.35, 17.7), (1.75, 18.3), (1.75, 19.2), (1.62, 19.2), (1.62, 18.4), (.85, 18.4)], 14, PIE, 1.15); p.giro([(.85, 18.4), (.85, 21.6), (1.1, 21.9)], 12, INT, 1); p.giro([(1.12, 21.9), (.62, 24.2), (.04, 27.4)], 12, INT, .52); p.giro([(.05, 27.3), (.16, 27.6), (.05, 27.9), (.04, 28.6)], 5, LEG, 1.1)
p.quad((-.32, -.9, 18.5), (.32, -.9, 18.5), (.32, -.9, 20.2), (-.32, -.9, 20.2), LEG, .4, 9)
for z in (8, 12, 15): p.quad((-.1, -1.1, z), (.1, -1.1, z), (.1, -1.09, z+.8), (-.1, -1.09, z+.8), LEG, .1, 9)
p.chiudi()
p = Pezzo('chiesa')   # chiesa bizantina: fasce di pietra e mattone, tamburo con archi
MAT = (1.0, .62, .46)
def fasce(x0, x1, y0, y1, z0, z1, no='b'):
    z = z0; i = 0
    while z < z1-.05: h = min(.62 if i % 2 == 0 else .22, z1-z); p.box(x0, x1, y0, y1, z, z+h, PIE, 1.02 if i % 2 == 0 else MAT, no+'a' if z+h < z1-.05 else no, False, 2); z += h; i += 1
fasce(-6, 6, -3.6, 3.6, -2, 4.6); p.tetto(-6, 6, -3.6, 3.6, 4.6, .45, .5); fasce(-2.4, 2.4, -4.6, 4.6, -2, 6.2)
for s in (-1, 1): p.quad(*( [(-2.8, -5, 6.1), (0, -5, 7.7), (0, 5, 7.7), (-2.8, 5, 6.1)] if s < 0 else [(0, -5, 7.7), (2.8, -5, 6.1), (2.8, 5, 6.1), (0, 5, 7.7)]), COP, 1, 1.3); p.quad((-2.4*s, 4.6*s, 6.2), (2.4*s*-1*-1, 4.6*s, 6.2), (0, 4.6*s, 7.55), (0, 4.6*s, 7.55), PIE, 1) if s > 0 else p.quad((-2.4, -4.6, 6.2), (2.4, -4.6, 6.2), (0, -4.6, 7.55), (0, -4.6, 7.55), PIE, 1)
for i in range(8):
    a = i/8*2*math.pi; c, s = math.cos(a), math.sin(a); w = 1.66; r = 2.0; arco(p, (s*r-c*w/2, -c*r-s*w/2, 0), (c, s, 0), w, 6.6, 9.9, .42, PIE, MAT[0], .35)
p.giro([(1.62, 6.6), (1.62, 9.8)], 8, LEG, .28); p.giro([(2.2, 9.9), (2.5, 10.05), (2.5, 10.2)], 16, PIE, 1.1); p.giro([(2.5*math.cos(i/5*math.pi/2), 10.2+1.9*math.sin(i/5*math.pi/2)) for i in range(6)], 16, COP, 1); p.trave((0, 0, 12), (0, 0, 13.5), .12, LEG, 1.2); p.trave((-.4, 0, 13.05), (.4, 0, 13.05), .12, LEG, 1.2)
p.giro([(2.1, -2), (2.1, 4.2)], 8, PIE, 1, 0, math.pi, 6, 0); p.giro([(2.5, 4.1), (.01, 5.6)], 8, COP, 1, 0, math.pi, 6, 0)
for x in (-4.6, -3.4, 3.4, 4.6): p.quad((x-.25, -3.63, 1.4), (x+.25, -3.63, 1.4), (x+.25, -3.63, 3.2), (x-.25, -3.63, 3.2), LEG, .3, 9)
p.quad((-.8, -4.64, 0), (.8, -4.64, 0), (.8, -4.64, 2.7), (-.8, -4.64, 2.7), LEG, .8, 9); p.chiudi()
# ---------- alberi: tronco + ciuffi di foglie (quadrati con trasparenza, normali della chioma) ----------
def tronco(nome, rami, t=1.25):
    p = Pezzo(nome); 
    for (a, b, r0, r1) in rami:
        a, b = V(a), V(b); d = (b-a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); n = 6; k0 = len(p.v)
        for j in (0, 1):
            for i in range(n+1): q = i/n*2*math.pi; r = (r0, r1)[j]*(1+.18*math.sin(i*2.7+j)); p.v.append((a, b)[j]+u*math.cos(q)*r+w*math.sin(q)*r); p.uv.append((i/n*.6, (b-a).length*j/1.6)); p.la.append(LEG); p.co.append((t*.95, t*1.02, t*1.1))
        for i in range(n): p.f.append((k0+i, k0+i+1, k0+n+2+i, k0+n+1+i))
    p.chiudi(0, 1.5, .5)
def chioma(nome, cella, palle, n, dim, giu=.55, su=False, seme=1, chiaro=1):
    """palle = [(x,y,z,rx,rz)]"""
    R = random.Random(seme); v, f, uv, la, co, no = [], [], [], [], [], []; tot = sum(q[3]**2 for q in palle); zmin = min(q[2]-q[4] for q in palle); zmax = max(q[2]+q[4] for q in palle); cz = (zmin+zmax)/2; S = V((-.35, -.4, .85)).normalized()
    for (x, y, z, rx, rz) in palle:
        m = max(3, round(n*rx*rx/tot))
        for i in range(m):
            h = 1-2*(i+.5)/m; a = i*2.39996+seme; q = math.sqrt(1-h*h); d = V((q*math.cos(a), q*math.sin(a), h)); k = R.uniform(.62, .95); c = V((x, y, z))+V((d.x*rx, d.y*rx, d.z*rz))*k; g = dim*R.uniform(.8, 1.2)
            nn = (d+V((R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(-.2, .6)))).normalized()
            if su: nn = V((d.x, d.y, .15)).normalized(); w = (UP+V((R.uniform(-.15, .15), R.uniform(-.15, .15), 0))).normalized(); u = w.cross(nn).normalized()
            else: u = nn.orthogonal().normalized(); w = nn.cross(u); r = R.uniform(0, 6.28); u, w = u*math.cos(r)+w*math.sin(r), w*math.cos(r)-u*math.sin(r)
            k0 = len(v); al = 1.5 if su else 1
            for (s, t) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                P = c+u*s*g/2+w*t*g/2*al; v.append(P); uv.append(((cella+.5+s*.47)/4, .5+t*.48)); la.append(0); e = V((P.x-x, P.y-y, (P.z-z))).normalized()*.55+V((P.x, P.y, (P.z-cz))).normalized()*.6; e = e.normalized(); no.append(e)
                L = (giu+(1-giu)*max(0, min(1, (P.z-zmin)/(zmax-zmin))))*(.72+.28*max(0, min(1, (V((P.x-x, P.y-y, P.z-z)).length/rx))))*(.86+.2*max(0, e.dot(S)))*chiaro*R.uniform(.93, 1.07); co.append((L*1.04, L, L*.94))
            f.append((k0, k0+1, k0+2, k0+3))
    salva(nome, v, f, uv, la, co, no); print(f'{nome:22s} {len(f)*2:6d} triangoli')
tronco('olivo_t', [((0, 0, -.5), (.12, 0, 1.0), .34, .24), ((.1, 0, .9), (-.65, .1, 2.2), .2, .1), ((.1, 0, .9), (.75, -.15, 2.3), .19, .09)]); OL = [(-.9, .1, 2.7, 1.25, 1.0), (.95, -.2, 2.75, 1.3, 1.05), (.05, .5, 3.3, 1.35, 1.0), (0, -.7, 2.9, 1.1, .85)]
chioma('olivo_f', 0, OL, 52, 1.5, .5); chioma('olivo_f_l', 0, OL, 15, 2.5, .5)
tronco('platano_t', [((0, 0, -.5), (0, .05, 3), .42, .3), ((0, .05, 2.9), (-1.3, .3, 5.2), .22, .1), ((0, .05, 2.9), (1.3, -.3, 5.3), .22, .1), ((0, .05, 2.9), (.1, .9, 6), .22, .1)]); PL = [(0, 0, 6.6, 2.6, 2.1), (-1.9, .4, 5.4, 1.9, 1.5), (1.9, -.5, 5.6, 2, 1.6), (.2, 1.8, 5.5, 1.8, 1.5), (-.3, -1.8, 5.4, 1.9, 1.5)]
chioma('platano_f', 1, PL, 130, 2.0, .45); 
tronco('cipresso_t', [((0, 0, -.5), (0, 0, 1.2), .2, .16)]); CI = [(0, 0, 1.9, .95, 1.4), (0, 0, 4.1, 1.05, 1.9), (0, 0, 6.5, .8, 1.7), (0, 0, 8.4, .42, 1.3)]
chioma('cipresso_f', 2, CI, 58, 1.75, .6, True, 2, 1.15); chioma('cipresso_f_l', 2, [(0, 0, 2.6, 1, 2), (0, 0, 6, .8, 2.6)], 14, 3.0, .6, True, 2, 1.15)
chioma('cespuglio_f', 3, [(0, 0, .45, .85, .55), (.6, .2, .35, .55, .42)], 20, 1.15, .5)
chioma('macchia_f', 3, [(0, 0, .4, .95, .5)], 7, 1.7, .5)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True, export_apply=False)
