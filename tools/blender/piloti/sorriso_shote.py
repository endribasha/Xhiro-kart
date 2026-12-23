"""Cambia solo la bocca di Shote: via il ghigno con i denti, al suo posto un sorriso chiuso. Tutto il resto del modello resta com'è.
uso: python sorriso_shote.py <shote rifinita da rifinisci.py>.glb <cartella d'uscita>"""
import sys, io, json, struct, math
import numpy as np
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
inp, OUT = sys.argv[-2:]; A = lambda *a: np.array(a, float); passo = lambda x: (lambda t: t*t*(3-2*t))(np.clip(x, 0, 1))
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
b = open(inp, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = b[28+n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; dt = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; sz = np.dtype(dt).itemsize*k; st = v.get('byteStride', sz); o = v.get('byteOffset', 0)+a.get('byteOffset', 0)
    r = np.frombuffer(B, np.uint8, count=st*(a['count']-1)+sz, offset=o); return np.lib.stride_tricks.as_strided(r, (a['count'], sz), (st, 1)).copy().view(dt).reshape(a['count'], k)
pr = J['meshes'][0]['primitives'][0]; T_ = pr['attributes']; p = acc(T_['POSITION']).astype(float); nn = acc(T_['NORMAL']).astype(float); uv = acc(T_['TEXCOORD_0']).astype(float); F = acc(pr['indices']).reshape(-1, 3).astype(int); rif = acc(T_['_RIF'])/255.
bv = J['bufferViews'][J['images'][0]['bufferView']]; tex = Image.open(io.BytesIO(B[bv.get('byteOffset', 0):bv.get('byteOffset', 0)+bv['byteLength']])).convert('RGB'); TX = np.asarray(tex).astype(float); LT = tex.width
nodo_ = J['nodes'][next(i for i, x in enumerate(J['nodes']) if x.get('mesh') == 0)]; assert not any(k in nodo_ for k in ('matrix', 'rotation', 'scale'))

# riferimento della bocca: x destra di chi guarda, y su, z avanti, origine al centro della bocca
O = A(.0525, .784, -.20); YAW = math.radians(13); R = np.stack([A(math.cos(YAW), 0, -math.sin(YAW)), A(0, 1, 0), A(math.sin(YAW), 0, math.cos(YAW))]); loc = lambda x: (x-O)@R.T
q = loc(p); LX, LY = .088, .050; NX, NY = 352, 200; gx = np.linspace(-LX, LX, NX); gy = np.linspace(LY, -LY, NY); X, Y = np.meshgrid(gx, gy); bvh = BVHTree.FromPolygons([V(x) for x in q], [tuple(map(int, f)) for f in F]); Zm = np.zeros((NY, NX)); Cm = np.zeros((NY, NX, 3))
for i, y in enumerate(gy):
    for j, x in enumerate(gx):
        h = bvh.ray_cast(V((x, y, 1)), V((0, 0, -1))); Zm[i, j] = h[0].z; t = F[h[2]]; a, c, d = q[t]; w = np.linalg.lstsq(np.array([[a[0]-d[0], c[0]-d[0]], [a[1]-d[1], c[1]-d[1]]]), [x-d[0], y-d[1]], rcond=None)[0]; u = w[0]*uv[t[0]]+w[1]*uv[t[1]]+(1-w.sum())*uv[t[2]]
        for k in range(3): Cm[i, j, k] = map_coordinates(TX[..., k], [[u[1]*LT-.5], [u[0]*LT-.5]], order=1, mode='nearest')[0]
Image.fromarray(Cm.astype(np.uint8)).save(OUT+'/bocca-prima.png')
PX = 2*LX/(NX-1); BX, BY = -.0045, .0015   # centro della bocca nella finestra
def riempi(z, buco, s):   # toglie la bocca vecchia: colore e forma presi dalla pelle attorno
    f = (~buco).astype(float)
    if z.ndim == 3: return np.stack([riempi(z[..., k], buco, s) for k in range(z.shape[2])], -1)
    o, pes = np.zeros_like(z), np.zeros_like(z)
    for r in s: w = gaussian_filter(f, r); v = gaussian_filter(z*f, r)/np.maximum(w, 1e-6); a = np.clip((w-.12)/.3, 0, 1)*(1-pes); o += v*a; pes += a
    return o+gaussian_filter(z*f, s[-1]*2)/np.maximum(gaussian_filter(f, s[-1]*2), 1e-6)*(1-pes)
viso_ = Zm > -.075; dist = ((np.abs(X+.0065)/.081)**2.6+(np.abs(Y+.001)/.036)**2.6)**(1/2.6); alto = .0215+.02*passo((np.abs(X+.004)-.027)/.012); buco = (dist < 1) & (Y < alto) | ~viso_
pell = riempi(Cm, buco, (5, 9, 16, 28)); m = passo((1.0-dist)/.10)*passo((alto-Y)/.003); col = Cm*(1-m[..., None])+pell*m[..., None]
dg = ((np.abs(X-BX)/.066)**2.2+(np.abs(Y-BY)/.026)**2.2)**(1/2.2); mg = passo((1.0-dg)/.40)*passo((.0215-Y)/.004); base = riempi(np.where(viso_, Zm, 0), (dg < .88) & (Y < .0215) | ~viso_, (8, 16, 28)); base = gaussian_filter(base, 3)
# sorriso chiuso, nello stile del modello: linea morbida, labbra appena più scure della pelle
x = (X-BX)/.043; y = Y-BY; ax = np.abs(x); den = passo((1-ax)/.22); linea = -.0045+.0095*ax**2.1; arco = .0058*(1-ax**2)*(1-.22*np.exp(-(x/.13)**2)); basso = .0088*np.clip(1-ax**2, 0, 1)**.8; arco = np.clip(arco, 0, 1)
orlo = lambda d, k: 1/(1+np.exp(-d/k)); lab = orlo(np.minimum(linea+arco-y, y-(linea-basso)), .0009)*passo((1.0-ax)/.12); sopra = orlo(y-linea, .0008)
tinta = pell*(A(.82, .55, .53)*sopra[..., None]+A(.90, .63, .60)*(1-sopra[..., None])); col = col*(1-.85*lab[..., None])+tinta*.85*lab[..., None]
luce = np.exp(-((y-(linea-basso*.52))/.0018)**2)*np.exp(-(x/.45)**2)*lab*.16; col = col+(255-col)*luce[..., None]
riga = np.exp(-((y-linea)/(.00125*(1-.45*np.clip(ax, 0, 1.08)**3)))**2)*passo((1.08-ax)/.10); col = col*(1-.88*riga[..., None])+A(92, 40, 34)*.88*riga[..., None]
omb = .16*np.exp(-((y-(linea-basso-.0030))/.0022)**2)*np.exp(-(x/.5)**2)+.14*np.exp(-(((ax-1.08)/.10)**2+((y-.0058)/.0045)**2)); col = np.clip(col*(1-omb[..., None]*A(.8, 1, 1)), 0, 255)
rilievo = .0042*lab*np.clip(1-((y-(linea+np.where(y > linea, arco*.5, -basso*.5)))/np.where(y > linea, np.maximum(arco, .002), np.maximum(basso, .002)))**2, 0, 1)-.0016*np.exp(-((y-linea)/.0016)**2)*passo((1.05-ax)/.15); Zn = np.where(viso_, Zm*(1-mg)+base*mg, Zm)+gaussian_filter(rilievo, 2)
# triangoli della bocca (solo quelli in vista), divisi per avere labbra tonde
pix = lambda a, x: map_coordinates(a, [(LY-x[:, 1])/PX/1.0*(NY-1)*PX/(2*LY), (x[:, 0]+LX)/(2*LX)*(NX-1)], order=1, mode='nearest')
def scegli(q): v = (np.abs(q[:, 0]) < LX) & (np.abs(q[:, 1]) < LY) & (np.abs(q[:, 2]-pix(Zm, q)) < .012); t = pix(m, q) > .002; return v[F].all(1) & (t[F].any(1) | (pix(m, q[F].mean(1)) > .002))
sel = scegli(q); print('triangoli della bocca', sel.sum())
def dividi(sel, faccia):
    global p, nn, uv, rif, F
    sald = np.unique(np.round(p*9000).astype(int), axis=0, return_inverse=True)[1].ravel(); ch = lambda a, b: (min(sald[a], sald[b]), max(sald[a], sald[b])); segn = {ch(t[i], t[(i+1) % 3]) for t in F[faccia] for i in range(3)}; nuovi, E_ = [], {}; G, g1, g2 = [], [], []; base_ = len(p)
    def mez(a, b):
        k = (min(a, b), max(a, b))
        if k not in E_: E_[k] = base_+len(nuovi); nuovi.append(k)
        return E_[k]
    for t, s1, s2 in zip(F, sel, faccia):
        k = [ch(t[i], t[(i+1) % 3]) in segn for i in range(3)]; s = sum(k)
        if s == 0: L_ = [tuple(t)]
        elif s == 3: a, b, c = t; x, y, z = mez(a, b), mez(b, c), mez(c, a); L_ = [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
        else:
            i = k.index(True) if s == 1 else (k.index(False)+1) % 3; a, b, c = t[i], t[(i+1) % 3], t[(i+2) % 3]; x = mez(a, b); L_ = [(a, x, c), (x, b, c)] if s == 1 else (lambda y: [(x, b, y), (a, x, y), (a, y, c)])(mez(b, c))
        G += L_; g1 += [s1]*len(L_); g2 += [s2]*len(L_)
    e = np.array(nuovi); p, nn, uv, rif = [np.vstack([x, (x[e[:, 0]]+x[e[:, 1]])/2]) for x in (p, nn, uv, rif)]; F = np.array(G); return np.array(g1), np.array(g2)
for _ in range(2): sel, _x = dividi(sel, sel)
q = loc(p); wd = np.unique(np.round(p*9000).astype(int), axis=0, return_inverse=True)[1].ravel(); g = np.zeros(wd.max()+1, bool); g[wd[F[sel]]] = True; fv = g[wd] & (np.abs(q[:, 2]-pix(Zm, q)) < .02); q[fv, 2] += pix(Zn-Zm, q[fv])*1.; p[fv] = (q@R+O)[fv]
sposta = np.zeros(len(p), bool); sposta[fv] = np.abs(pix(Zn-Zm, q[fv])) > 2e-4; Fs = wd[F]; fn = np.cross(p[F[:, 1]]-p[F[:, 0]], p[F[:, 2]]-p[F[:, 0]]); ac = np.zeros((wd.max()+1, 3)); [np.add.at(ac, Fs[:, i], fn) for i in range(3)]; ns = ac[wd]; ns /= np.maximum(np.linalg.norm(ns, axis=1, keepdims=True), 1e-12); nn[sposta] = ns[sposta]
# la bocca ha una striscia sua sotto la texture di prima; il resto della texture non cambia
K = 1.5; pz = Image.fromarray(col.astype(np.uint8)).resize((int(NX*K), int(NY*K)), Image.LANCZOS); W_, H_ = pz.size; ALT = LT+320; at = Image.new('RGB', (LT, ALT), tuple(int(v) for v in np.median(pell[viso_], 0))); at.paste(tex, (0, 0)); at.paste(pz, (0, LT+6)); uv = uv*A(1, LT/ALT)
us = np.unique(F[sel]); mp = np.arange(len(p)); mp[us] = len(p)+np.arange(len(us)); G = F.copy(); G[sel] = mp[F[sel]]; u2 = np.stack([((q[us, 0]+LX)/(2*LX)*(W_-1)+.5)/LT, (LT+6+(LY-q[us, 1])/(2*LY)*(H_-1)+.5)/ALT], 1); ri = rif[us].copy(); ri[:, 0] = np.maximum(ri[:, 0], np.median(ri[:, 0])); p, nn, uv, rif, F = np.vstack([p, p[us]]), np.vstack([nn, nn[us]]), np.vstack([uv, u2]), np.vstack([rif, ri]), G
us = np.unique(F); mp = np.full(len(p), -1); mp[us] = np.arange(len(us)); p, nn, uv, rif, F = p[us], nn[us], uv[us], rif[us], mp[F]
bf = io.BytesIO(); at.save(bf, 'WEBP', quality=88, method=6); Image.fromarray(col.astype(np.uint8)).save(OUT+'/bocca.png'); scrivi_glb(OUT+'/shote.glb', p, F, nn, uv, rif, bf.getvalue()); print('triangoli', len(F))
