"""Rifinisce un kart del gioco: arrotonda i contorni spigolosi del pilota, calcola le ombre nelle pieghe e i pesi per farlo muovere.
Non cambia il disegno: stessi vertici di prima più quelli nuovi a metà dei lati, stessa texture.
Uso: <venv con bpy>/bin/python rifinisci.py <kart aperto con unmeshopt.glb> <uscita.glb> <id>
Scrive l'attributo _RIF (4 byte): x ombra (1 = in piena luce), y testa, z busto, w parti mosse dal vento."""
import sys, json, struct, math, os
import numpy as np
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
QUI = os.path.dirname(os.path.abspath(__file__)); inp, out, ID = sys.argv[-3:]; P = json.load(open(QUI+'/piloti.json'))[ID]
# ---------- lettura ----------
b = open(inp, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = b[28+n:]
T = {5120: ('i1', 127), 5121: ('u1', 255), 5122: ('<i2', 32767), 5123: ('<u2', 65535), 5125: ('<u4', 0), 5126: ('<f4', 0)}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def acc(i, crudo=False):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; dt, mx = T[a['componentType']]; k = K[a['type']]; sz = np.dtype(dt).itemsize*k; st = v.get('byteStride', sz); o = v.get('byteOffset', 0)+a.get('byteOffset', 0)
    r = np.frombuffer(B, np.uint8, count=st*(a['count']-1)+sz, offset=o); r = np.lib.stride_tricks.as_strided(r, (a['count'], sz), (st, 1)).copy().view(dt).reshape(a['count'], k)
    if crudo: return r
    r = r.astype(np.float64); return np.maximum(r/mx, -1) if a.get('normalized') and mx else r
pr = J['meshes'][0]['primitives'][0]; A = pr['attributes']; p, nn, uv, F = acc(A['POSITION']), acc(A['NORMAL']), acc(A['TEXCOORD_0']), acc(pr['indices'], True).reshape(-1, 3).astype(int); mo = acc(A['_MOTION'], True) if '_MOTION' in A else None
if ID == 'genti' and len(p) == 40938:   # correzione della testa che il gioco applicava all'avvio
    d = np.frombuffer(open(QUI+'/../../../assets/04-game/other/asset-18.bin', 'rb').read(), '<i2').reshape(-1, 4); i = d[:, 0].astype(np.uint16).astype(int); np.add.at(p, i, d[:, 1:]/20000)
mat = next(m for m in J['meshes'][0:1]); tm = J['materials'][pr['material']]; pb = tm['pbrMetallicRoughness']; ti = pb['baseColorTexture']; tex = J['textures'][ti['index']]
if 'KHR_texture_transform' in ti.get('extensions', {}): q = ti['extensions']['KHR_texture_transform']; uv = uv*np.array(q.get('scale', [1, 1]))+np.array(q.get('offset', [0, 0]))
src = tex.get('source', next(iter([e['source'] for e in tex.get('extensions', {}).values()]), None)); im = J['images'][src]; bv = J['bufferViews'][im['bufferView']]; img = B[bv.get('byteOffset', 0):bv.get('byteOffset', 0)+bv['byteLength']]
def nodo(i, M):
    N = J['nodes'][i]; s = np.eye(4); q = N.get('rotation', [0, 0, 0, 1]); x, y, z, w = q
    s[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])*np.array(N.get('scale', [1, 1, 1])); s[:3, 3] = N.get('translation', [0, 0, 0]); M = M@s
    if N.get('mesh') == 0: return M
    for c in N.get('children', []):
        r = nodo(c, M)
        if r is not None: return r
M = nodo(J['scenes'][0]['nodes'][0], np.eye(4)); p = p@M[:3, :3].T+M[:3, 3]; nn = nn@M[:3, :3].T; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
extra = next(N['extras'] for N in J['nodes'] if N.get('name') == 'kart'); H = extra['h']; t0 = len(F)
# ---------- misure del pilota ----------
cx, cy, r = P['testa']; X, Y, R = cx*H, cy*H, r*H; vic = p[(abs(p[:, 0]-X) < R*.52) & (abs(p[:, 1]-Y) < H*.06), 2]; Z = np.sort(vic)[int(.85*(len(vic)-1))]-R*.48
mento = Y-R*P.get('mento', 1.05); ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def salda(p): return np.unique(np.round(p*9000).astype(int), axis=0, return_inverse=True)[1].ravel()
def normali(p, F, w):
    f = np.cross(p[F[:, 1]]-p[F[:, 0]], p[F[:, 2]]-p[F[:, 0]]); q = np.zeros((w.max()+1, 3))
    for k in range(3): np.add.at(q, w[F[:, k]], f)
    return q/np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12), f/np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
# ---------- arrotonda: i lati dove la superficie curva si dividono e il punto nuovo segue la curva (triangoli PN) ----------
def dividi(massimo, ang):
    global p, nn, uv, F, mo
    w = salda(p); q, fn = normali(p, F, w); E = {}
    for t, f in enumerate(F):
        for k in range(3): a, c = w[f[k]], w[f[(k+1) % 3]]; E.setdefault((min(a, c), max(a, c)), []).append((t, f[k], f[(k+1) % 3]))
    L = []
    for e, l in E.items():
        a, c = l[0][1], l[0][2]; m = (p[a]+p[c])/2; d = np.linalg.norm(p[a]-p[c])
        if m[1] < mento-2.6*R or np.hypot(m[0]-X, m[2]-Z) > 3.2*R or d < .018: continue
        co = float(np.dot(q[e[0]], q[e[1]])); 
        if co > math.cos(math.radians(ang)) or co < .25: continue
        if len(l) != 2 or np.dot(fn[l[0][0]], fn[l[1][0]]) < .5: continue     # spigoli veri: restano
        L.append((d*(1-co)**.5*(2 if m[1] > mento-.2*R else 1), e))
    L.sort(reverse=True); S = {e for _, e in L[:massimo]}; nu = {}; ap, an, au, am = [], [], [], []
    def mezzo(a, c):
        k = (min(a, c), max(a, c))
        if k in nu: return nu[k]
        A1, C1 = p[k[0]], p[k[1]]; m = (A1+C1)/2; na, nc = q[w[k[0]]], q[w[k[1]]]; s = -.5*(np.dot(m-A1, na)*na+np.dot(m-C1, nc)*nc)*.85; lim = .16*np.linalg.norm(A1-C1); ls = np.linalg.norm(s); s = s*(lim/ls) if ls > lim else s
        nu[k] = len(p)+len(ap); ap.append(m+s); v = nn[k[0]]+nn[k[1]]; an.append(v/max(np.linalg.norm(v), 1e-9)); au.append((uv[k[0]]+uv[k[1]])/2); mo is not None and am.append(mo[k[0]]); return nu[k]
    G = []
    for f in F:
        s = [(min(w[f[k]], w[f[(k+1) % 3]]), max(w[f[k]], w[f[(k+1) % 3]])) in S for k in range(3)]; c = sum(s)
        if c == 0: G.append(f); continue
        if c == 3: a, b2, d = f; x, y, z = mezzo(a, b2), mezzo(b2, d), mezzo(d, a); G += [(a, x, z), (x, b2, y), (z, y, d), (x, y, z)]; continue
        k = s.index(True) if c == 1 else (s.index(False)+1) % 3; a, b2, d = f[k], f[(k+1) % 3], f[(k+2) % 3]; x = mezzo(a, b2)
        if c == 1: G += [(a, x, d), (x, b2, d)]
        else: y = mezzo(b2, d); G += [(x, b2, y), (a, x, y), (a, y, d)]
    if ap: p = np.vstack([p, ap]); nn = np.vstack([nn, an]); uv = np.vstack([uv, au]); F = np.array(G, int); mo = np.vstack([mo, am]) if mo is not None else None
for i in range(P.get('giri', 2)): dividi(2600 if i == 0 else 2200, 13 if i == 0 else 11)
# ---------- colori e pezzi aggiunti ----------
if 'colori' in P or 'bigodini' in P:
    import io; from PIL import Image, ImageDraw
    I = Image.open(io.BytesIO(img)).convert('RGB'); W, Hh = I.size; T = np.asarray(I).astype(float)/255; mx, mn = T.max(2), T.min(2); sat = (mx-mn)/np.maximum(mx, .01)
    hue = np.where((T[..., 0] >= T[..., 1]) & (T[..., 1] >= T[..., 2]), (T[..., 1]-T[..., 2])/np.maximum(T[..., 0]-T[..., 2], .01), 0)
    zona = np.ones((Hh, W), bool); capelli = None
    for c in P.get('colori', []):   # tinta e saturazione da prendere, colore nuovo (0-255), quanto vale 1 di luminosità
        m = (hue > c['h'][0]) & (hue < c['h'][1]) & (sat > c['s'][0]) & (sat < c['s'][1]) & (mx > c['v'][0]) & (mx <= c['v'][1])
        if 'bordo' in c:   # anche i filetti chiari attaccati alla pelle (sbavature della texture)
            d = m.copy()
            for _ in range(c['bordo']): d |= np.roll(d, 1, 0) | np.roll(d, -1, 0) | np.roll(d, 1, 1) | np.roll(d, -1, 1)
            m |= d & (mx > .72) & (sat > .15) & (hue > .3) & (hue < .95)
        T = np.where(m[..., None], (1-c.get('q', 1))*T+c.get('q', 1)*np.clip(np.array(c['a'])/255*(mx/c['luce'])[..., None], 0, 1), T)
    if 'bigodini' in P:
        # le strisce color pelle rimaste fra i capelli diventano capelli
        K = Image.new('L', (W, Hh)); dr = ImageDraw.Draw(K); ce = p[F].mean(1); su = ((ce[:, 1] > Y+.62*R) | ((ce[:, 2] < Z-.6*R) & (ce[:, 1] > Y-.2*R)) | ((np.abs(ce[:, 0]-X) > 1.0*R) & (ce[:, 1] > Y+.1*R))) & (np.abs(ce[:, 0]-X) < 2*R) & (ce[:, 2] > Z-2*R)
        for t in np.nonzero(su)[0]: dr.polygon([(uv[i, 0]*W, uv[i, 1]*Hh) for i in F[t]], fill=255)
        m = (np.asarray(K) > 0) & (T[..., 0] > .42) & (sat > .12) & (hue > .1); T = np.where(m[..., None], np.stack([.30+.10*mx, .27+.09*mx, .26+.09*mx], 2)*.75, T)
        # quadretto libero (nero) della texture dove disegnare il bigodino: fianco a righe a sinistra, bordo a destra
        us = Image.new('L', (W, Hh)); dr = ImageDraw.Draw(us)
        for f in F: dr.polygon([(uv[i, 0]*W, uv[i, 1]*Hh) for i in f], fill=1, outline=1)
        us = np.asarray(us).astype(int); q0 = 40; ci = np.pad(us.cumsum(0).cumsum(1), ((1, 0), (1, 0))); so = ci[q0:, q0:]-ci[:-q0, q0:]-ci[q0:, :-q0]+ci[:-q0, :-q0]; ly, lx = np.unravel_index(np.argmin(so), so.shape); print('posto libero', lx, ly, 'occupati', so.min())
        for i in range(q0):
            for j in range(q0): T[ly+i, lx+j] = ([.83, .84, .88] if i % 8 < 5 else [.40, .41, .46]) if j < 28 else [.20, .20, .23]
        B0 = BVHTree.FromPolygons([V(x) for x in p], [tuple(map(int, f)) for f in F]); Lp, Ln, Lu, Lf = [], [], [], []
        for (az, el, gi) in P['bigodini']:   # azimut (0 davanti), altezza, giro dell'asse
            az, el = math.radians(az), math.radians(el); d = V((math.sin(az)*math.cos(el), math.sin(el), math.cos(az)*math.cos(el))); ct = V((X, Y+.35*R, Z-.35*R)); h = B0.ray_cast(ct+d*4*R, -d, 4*R)
            if h[0] is None: continue
            ax = V((0, 1, 0)).cross(d); ax = ax.normalized() if ax.length > .2 else V((1, 0, 0)); 
            from mathutils import Quaternion; ax = Quaternion(d, math.radians(gi)) @ ax; e1 = d; e2 = ax.cross(d); cc = h[0]-d*.03*R; rr, ll, n = .20*R, .34*R, 12
            def giro(pr, bordo):
                b0 = len(p)+len(Lp)
                for (a, ra, na) in pr:
                    for k in range(n+1):
                        th = 2*math.pi*k/n; o = e1*math.cos(th)+e2*math.sin(th); Lp.append(cc+ax*a+o*ra); Ln.append((o*(1-abs(na))+ax*na).normalized())
                        Lu.append(((lx+(34 if bordo else 2+22*(a+ll)/(2*ll)))/W, (ly+(20 if bordo else 1.5+37*k/n))/Hh))
                for j in range(len(pr)-1):
                    for k in range(n): a = b0+j*(n+1)+k; b2 = a+n+1; Lf.extend([(a, a+1, b2), (a+1, b2+1, b2)])
            giro([(-ll, rr, 0), (ll, rr, 0)], False); giro([(ll, rr*1.12, .3), (ll*1.12, rr*1.12, .6), (ll*1.12, rr*.55, 1), (ll*.8, rr*.5, .9)], True); giro([(-ll*.8, rr*.5, -.9), (-ll*1.12, rr*.55, -1), (-ll*1.12, rr*1.12, -.6), (-ll, rr*1.12, -.3)], True)
        p = np.vstack([p, [list(x) for x in Lp]]); nn = np.vstack([nn, [list(x) for x in Ln]]); uv = np.vstack([uv, Lu]); F = np.vstack([F, Lf])
    o = io.BytesIO(); Image.fromarray((np.clip(T, 0, 1)*255+.5).astype(np.uint8)).save(o, 'WEBP', quality=90, method=6); img = o.getvalue(); im = dict(im, mimeType='image/webp')
# ---------- pesi: testa, busto, vento ----------
w = salda(p); N = w.max()+1; pw = np.zeros((N, 3)); pw[w] = p; vicini = [[] for _ in range(N)]
for f in F:
    for k in range(3): a, c = w[f[k]], w[f[(k+1) % 3]]; vicini[a].append(c); vicini[c].append(a)
ell = lambda k: ((pw[:, 0]-X)/(R*1.1*k))**2+((pw[:, 1]-Y)/(R*1.2*k))**2+((pw[:, 2]-Z)/(R*1.2*k))**2 < 1
def allaga(sem, ok):
    v = np.zeros(N, bool); st = list(np.nonzero(sem & ok)[0]); v[st] = True
    while st:
        a = st.pop()
        for c in vicini[a]:
            if ok[c] and not v[c]: v[c] = True; st.append(c)
    return v
ox, oz = np.abs(pw[:, 0]-X), pw[:, 2]-Z; via = np.zeros(N, bool)
for (x0, x1, y0, y1, z0, z1) in P.get('fuori', []): via |= (pw[:, 0]/H > x0) & (pw[:, 0]/H < x1) & (pw[:, 1]/H > y0) & (pw[:, 1]/H < y1) & (pw[:, 2]/H > z0) & (pw[:, 2]/H < z1)
largo, dietro = P.get('largo', 2.0), P.get('dietro', 2.2)
tes = allaga(ell(1), (ox < largo*R) & (oz > -dietro*R) & (oz < P.get('avanti', 1.9)*R) & (pw[:, 1] > mento-1.3*R) & ~via); bus = allaga(ell(1), (ox < 3*R) & (oz > -dietro*R) & (oz < 2.4*R) & (pw[:, 1] > mento-3*R) & ~via)
tes |= ell(1.25) & ~via
if 'bigodini' in P: tes |= (np.hypot(np.hypot(pw[:, 0]-X, pw[:, 1]-Y), pw[:, 2]-Z) < 2.1*R) & (pw[:, 1] > mento) & (oz > -1.9*R)
testa = tes*ss(mento-.55*R, mento+.12*R, pw[:, 1]); busto = np.maximum(testa, bus*ss(mento-2.9*R, mento-.5*R, pw[:, 1])*(1-ss(1.7*R, 3*R, ox))*(1-ss(1.2*R, 2.4*R, oz)))
for (x0, x1, y0, y1) in P.get('rigidi', []):   # pezzi appoggiati alla spalla: seguono il busto tutti interi
    m = (pw[:, 0]/H > x0) & (pw[:, 0]/H < x1) & (pw[:, 1]/H > y0) & (pw[:, 1]/H < y1); testa = np.where(m, 0, testa); busto = np.where(m, 1, busto)
vento = (tes | bus)*(ox < 1.9*R)*ss(mento-2.7*R, mento-1.5*R, pw[:, 1])*(1-ss(mento-.3*R, mento+.5*R, pw[:, 1]))*ss(.35*R, 1.3*R, -oz)*P.get('vento', 0)
for (x0, x1, y0, y1, z0, z1, asse, k) in P.get('bandiere', []):   # riquadro (in altezze del modello) e lato fissato
    m = (pw[:, 0]/H > x0) & (pw[:, 0]/H < x1) & (pw[:, 1]/H > y0) & (pw[:, 1]/H < y1) & (pw[:, 2]/H > z0) & (pw[:, 2]/H < z1); u = dict(xp=(pw[:, 0]/H-x0)/(x1-x0), xn=(x1-pw[:, 0]/H)/(x1-x0), zn=(z1-pw[:, 2]/H)/(z1-z0), yn=(y1-pw[:, 1]/H)/(y1-y0), c=1-np.abs((2*pw[:, 0]/H-x0-x1)/(x1-x0))**2)[asse]; vento = np.where(m, np.clip(u, 0, 1)*k, vento); testa = np.where(m, 0, testa); busto = np.where(m, 0, busto)
for _ in range(3):    # pesi morbidi, niente strappi
    for a in (testa, busto, vento): a[:] = [(a[i]*2+sum(a[c] for c in v))/(2+len(v)) if v else a[i] for i, v in enumerate(vicini)]
# ---------- ombre nelle pieghe ----------
q, _ = normali(p, F, w); bvh = BVHTree.FromPolygons([V(x) for x in pw], [tuple(int(w[i]) for i in f) for f in F if len({w[i] for i in f}) == 3]); nr = 48; dist = .3*H/1.6; dirz = []
for i in range(nr): z = 1-2*(i+.5)/nr; a = i*2.39996; s = math.sqrt(1-z*z); dirz.append(np.array([s*math.cos(a), s*math.sin(a), z]))
D = np.array(dirz); ao = np.ones(N)
for i in range(N):
    n1 = q[i]; d = D+n1*1.02; d /= np.linalg.norm(d, axis=1, keepdims=True); o = V(pw[i]+n1*.006); s = 0
    for e in d:
        h = bvh.ray_cast(o, V(e), dist)
        if h[0] is not None: s += 1-(h[3]/dist)**.7
    ao[i] = 1-s/nr
ao = np.array([(ao[i]*2+sum(ao[c] for c in v))/(2+len(v)) if v else ao[i] for i, v in enumerate(vicini)])
rif = np.clip(np.stack([ao, testa, busto, vento], 1)[w]*255+.5, 0, 255).astype(np.uint8)
# ---------- scrittura ----------
bufs, views, accs = [], [], []; off = 0
def metti(a, ct, ty, norm=False, tgt=None):
    global off
    d = a.tobytes(); d += b'\0'*(-len(d) % 4); views.append(dict(buffer=0, byteOffset=off, byteLength=len(d), **({'target': tgt} if tgt else {}))); bufs.append(d); off += len(d)
    if ct is None: return len(views)-1
    accs.append(dict(bufferView=len(views)-1, componentType=ct, count=len(a) if a.ndim > 1 else a.size, type=ty, **({'normalized': True} if norm else {}), **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if ty == 'VEC3' else {}))); return len(accs)-1
at = dict(POSITION=metti(p.astype('<f4'), 5126, 'VEC3', tgt=34962), NORMAL=metti(nn.astype('<f4'), 5126, 'VEC3', tgt=34962), TEXCOORD_0=metti(uv.astype('<f4'), 5126, 'VEC2', tgt=34962), _RIF=metti(rif, 5121, 'VEC4', True, 34962))
if mo is not None: at['_MOTION'] = metti(mo.astype(np.uint8), 5121, 'VEC4', True, 34962)
ix = metti(F.astype('<u4').ravel(), 5125, 'SCALAR', tgt=34963); iv = metti(np.frombuffer(img, np.uint8), None, None)
g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name='Mesh_0')], meshes=[dict(primitives=[dict(attributes=at, indices=ix, material=0)])], materials=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0)))], textures=[dict(source=0)] if im['mimeType'] != 'image/webp' else [dict(extensions=dict(EXT_texture_webp=dict(source=0)))], images=[dict(bufferView=iv, mimeType=im['mimeType'])], bufferViews=views, accessors=accs, buffers=[dict(byteLength=off)])
if im['mimeType'] == 'image/webp': g['extensionsUsed'] = g['extensionsRequired'] = ['EXT_texture_webp']
j = json.dumps(g).encode(); j += b' '*(-len(j) % 4); bb = b''.join(bufs); open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(bb))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(bb), b'BIN\0')+bb)
extra['vita'] = dict(p=[round(X, 4), round(float(mento), 4), round(float(Z-.35*R), 4)], r=round(R, 4)); json.dump(dict(extras=extra), open(out[:-4]+'.json', 'w'))
print(f'{ID:12s} triangoli {t0} → {len(F)}  vertici {len(p)}  testa {np.mean(testa > .5):.2f} busto {np.mean(busto > .5):.2f} vento {np.mean(vento > .1):.3f} ombra media {ao.mean():.2f}')
