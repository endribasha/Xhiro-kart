"""Attrezzi per scolpire i piloti da zero: volumi impliciti fusi (SDF) -> mesh, ciocche, nastri, anelli, scrittura GLB."""
import json, struct, math, io
import numpy as np
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from skimage.measure import marching_cubes
A = lambda *a: np.array(a, float)
def smin(a, b, k):
    h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
def unione(l, k):
    d = l[0]
    for e in l[1:]: d = smin(d, e, k)
    return d
def elli(p, c, r):
    r = np.asarray(r, float); q = p-np.asarray(c); k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/r**2, axis=-1); return k0*(k0-1)/np.maximum(k1, 1e-9)
def sfera(p, c, r): return np.linalg.norm(p-np.asarray(c), axis=-1)-r
def cono(p, a, b, ra, rb):   # capsula con due raggi
    a, b = np.asarray(a, float), np.asarray(b, float); ba = b-a; t = np.clip(((p-a)@ba)/(ba@ba), 0, 1); return np.linalg.norm(p-a-t[..., None]*ba, axis=-1)-(ra+(rb-ra)*t)
def linea(p, pts, rr, k=.02): return unione([cono(p, pts[i], pts[i+1], rr[i], rr[i+1]) for i in range(len(pts)-1)], k)
def grad(f, p, e=.0015):
    g = np.stack([f(p+np.eye(3)[i]*e)-f(p-np.eye(3)[i]*e) for i in range(3)], -1); return g/np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)
def scolpisci(f, lo, hi, h, tri):
    """superficie f=0 dentro il riquadro, ridotta a circa `tri` triangoli; normali dal volume (lisce)"""
    ax = [np.arange(lo[i], hi[i]+h, h) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = f(G.reshape(-1, 3)).reshape(G.shape[:3])
    v, F, _, _ = marching_cubes(d, 0, spacing=(h, h, h)); v = v+np.array([a[0] for a in ax]); F = F[:, ::-1] if True else F
    if len(F) > tri:
        me = bpy.data.meshes.new('m'); me.from_pydata(v.tolist(), [], F.tolist()); o = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(o)
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tri/len(F); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); q.calc_loop_triangles()
        v = np.array([list(x.co) for x in q.vertices]); F = np.array([list(t.vertices) for t in q.loop_triangles]); bpy.data.objects.remove(o)
    for _ in range(2): g = grad(f, v); v = v-g*np.clip(f(v), -.004, .004)[:, None]
    n = grad(f, v); fn = np.cross(v[F[:, 1]]-v[F[:, 0]], v[F[:, 2]]-v[F[:, 0]])
    if np.mean((fn*n[F[:, 0]]).sum(1) > 0) < .5: F = F[:, ::-1]
    return v, F, n
def raggio(f, o, d, t0=0, t1=1.2, n=240):
    """ultimo punto della superficie uscendo da o in direzione d"""
    d = np.asarray(d, float); d = d/np.linalg.norm(d); t = np.linspace(t0, t1, n); s = f(np.asarray(o)+t[:, None]*d); i = np.nonzero(s < 0)[0]
    if not len(i): return None
    a, b = t[i[-1]], t[min(i[-1]+1, n-1)]
    for _ in range(14):
        m = (a+b)/2
        if f((np.asarray(o)+m*d)[None])[0] < 0: a = m
        else: b = m
    return np.asarray(o)+a*d
def curva(P, n):   # Catmull-Rom
    P = np.asarray(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); t = np.linspace(0, len(P)-1-1e-9, n); i = t.astype(int); u = (t-i)[:, None]; a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]
    return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3)
def tubo(P, ra, rb=None, lati=6, su=None, chiuso=False, tappi=True, giri=1.):
    """tubo a sezione ellittica lungo P: ra = mezza larghezza, rb = mezzo spessore, su = verso dello spessore (vettore o uno per punto). uv: u attorno, v lungo"""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0)
    if chiuso: T[0] = T[-1] = P[1]-P[-2]
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); ra = np.broadcast_to(ra, n); rb = ra if rb is None else np.broadcast_to(rb, n)
    if su is None: su = np.array([0, 1, 0]) if abs(T[:, 1]).mean() < .8 else np.array([0, 0, 1])
    U = np.broadcast_to(su, (n, 3)); U = U-(U*T).sum(1, keepdims=True)*T; U = U/np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-9); W = np.cross(T, U)
    th = np.linspace(0, 2*np.pi, lati+1); c, s = np.cos(th), np.sin(th)
    v = P[:, None]+W[:, None]*(ra[:, None]*c)[..., None]+U[:, None]*(rb[:, None]*s)[..., None]; no = W[:, None]*(c/np.maximum(ra[:, None], 1e-5))[..., None]+U[:, None]*(s/np.maximum(rb[:, None], 1e-5))[..., None]
    no /= np.maximum(np.linalg.norm(no, axis=2, keepdims=True), 1e-9); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(th[None]/(2*np.pi), (L/L[-1]*giri)[:, None]), -1); F = []
    k = lati+1
    for i in range(n-1):
        for j in range(lati): a = i*k+j; F += [(a, a+1, a+k), (a+1, a+k+1, a+k)]
    v, no, uv, F = v.reshape(-1, 3), no.reshape(-1, 3), uv.reshape(-1, 2).copy(), np.array(F); return orienta(v, F, no)+(uv,)
def orienta(v, F, n):
    fn = np.cross(v[F[:, 1]]-v[F[:, 0]], v[F[:, 2]]-v[F[:, 0]]); g = (fn*(n[F].sum(1))).sum(1) < 0; F = F.copy(); F[g] = F[g][:, ::-1]; return v, F, n
def tornio(c, asse, prof, lati=32, su=(0, 1, 0), a0=0, a1=2*np.pi, sx=1, sy=1):
    """profilo [(lungo l'asse, raggio)] girato attorno all'asse. uv: u attorno, v lungo il profilo"""
    asse = np.asarray(asse, float); asse /= np.linalg.norm(asse); e2 = np.asarray(su, float)-np.dot(su, asse)*asse; e2 /= np.linalg.norm(e2); e1 = np.cross(e2, asse); pr = np.asarray(prof, float); th = np.linspace(a0, a1, lati+1)
    R = np.cos(th)[:, None]*e2*sy+np.sin(th)[:, None]*e1*sx; v = np.asarray(c)+pr[:, None, :1]*asse+pr[:, None, 1:]*R[None]; d = np.gradient(pr, axis=0); m = np.stack([-d[:, 1], d[:, 0]], 1); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    n = m[:, None, :1]*asse+m[:, None, 1:]*R[None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; uv = np.stack(np.broadcast_arrays((th/(2*np.pi))[None], (l/max(l[-1], 1e-9))[:, None]), -1); k = lati+1
    F = np.array([t for i in range(len(pr)-1) for j in range(lati) for a in [i*k+j] for t in ((a, a+1, a+k), (a+1, a+k+1, a+k))]); v, F, n = orienta(v.reshape(-1, 3), F, n.reshape(-1, 3)); return v, F, n, uv.reshape(-1, 2).copy()
class Modello:
    def __init__(s, lato): s.P, s.lato = [], lato
    def agg(s, v, F, n, uv, zona, testa=0., busto=0., vento=0.):
        """uv 0-1 dentro la zona (x0,y0,x1,y1 in pixel dell'atlante); pesi = numeri o uno per vertice"""
        x0, y0, x1, y1 = zona; uv = np.clip(np.asarray(uv, float), 0, 1); u = np.stack([x0+3+uv[:, 0]*(x1-x0-6), y0+3+uv[:, 1]*(y1-y0-6)], 1)/s.lato; w = np.stack([np.broadcast_to(a, len(v)) for a in (testa, busto, vento)], 1); s.P.append((v, F, n, u, w))
    def unisci(s):
        o = 0; q = [[], [], [], [], []]
        for v, F, n, u, w in s.P:
            for l, x in zip(q, (v, F+o, n, u, w)): l.append(x)
            o += len(v)
        return [np.vstack(x) for x in q]
    def ombre(s, v, F, n, raggi=48, dist=.28):
        b = BVHTree.FromPolygons([V(x) for x in v], [tuple(map(int, f)) for f in F]); D = []
        for i in range(raggi): z = 1-2*(i+.5)/raggi; a = i*2.39996; r = math.sqrt(1-z*z); D.append((r*math.cos(a), r*math.sin(a), z))
        D = np.array(D); ao = np.ones(len(v)); _, inv = np.unique(np.round(np.c_[v*2000, n*4]).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); fatto = {}
        for i in range(len(v)):
            if inv[i] in fatto: ao[i] = fatto[inv[i]]; continue
            d = D+n[i]*1.02; d /= np.linalg.norm(d, axis=1, keepdims=True); o = V(v[i]+n[i]*.005); k = 0
            for e in d:
                h = b.ray_cast(o, V(e), dist)
                if h[0] is not None: k += 1-(h[3]/dist)**.7
            ao[i] = fatto[inv[i]] = 1-k/raggi
        return ao
def scrivi_glb(f, v, F, n, uv, rif, img):
    views, accs, bufs, off = [], [], [], 0
    def m(a, ct=None, ty=None, norm=False, tgt=None):
        nonlocal off
        d = a.tobytes(); d += b'\0'*(-len(d) % 4); views.append(dict(buffer=0, byteOffset=off, byteLength=len(d), **({'target': tgt} if tgt else {}))); bufs.append(d); off += len(d)
        if ct is None: return len(views)-1
        accs.append(dict(bufferView=len(views)-1, componentType=ct, count=len(a) if a.ndim > 1 else a.size, type=ty, **({'normalized': True} if norm else {}), **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if ty == 'VEC3' else {}))); return len(accs)-1
    at = dict(POSITION=m(v.astype('<f4'), 5126, 'VEC3', tgt=34962), NORMAL=m(n.astype('<f4'), 5126, 'VEC3', tgt=34962), TEXCOORD_0=m(uv.astype('<f4'), 5126, 'VEC2', tgt=34962), _RIF=m(np.ascontiguousarray(np.clip(rif*255+.5, 0, 255).astype(np.uint8)), 5121, 'VEC4', True, 34962)); ix = m(F.astype('<u4').ravel(), 5125, 'SCALAR', tgt=34963); iv = m(np.frombuffer(img, np.uint8))
    g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name='Mesh_0')], meshes=[dict(primitives=[dict(attributes=at, indices=ix, material=0)])], materials=[dict(doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=.3, baseColorTexture=dict(index=0)))], textures=[dict(extensions=dict(EXT_texture_webp=dict(source=0)))], images=[dict(bufferView=iv, mimeType='image/webp')], extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'], bufferViews=views, accessors=accs, buffers=[dict(byteLength=off)])
    j = json.dumps(g).encode(); j += b' '*(-len(j) % 4); bb = b''.join(bufs); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(bb))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(bb), b'BIN\0')+bb)
