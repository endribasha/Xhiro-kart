"""Rifà solo il viso di Shote sul modello esistente: testa un po' più alta, naso bocca e occhi rimodellati, viso ridipinto dall'illustrazione.
Capelli, vestiti, mani e kart restano gli stessi. uso: python viso_shote.py <shote rifinita da rifinisci.py>.glb <shote.json> <cartella d'uscita>"""
import sys, os, io, json, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nuovi'))
from scultura import *
from scipy.ndimage import gaussian_filter, binary_fill_holes, binary_closing, binary_erosion, label, distance_transform_edt, map_coordinates
from PIL import Image, ImageDraw
QUI = os.path.dirname(os.path.abspath(__file__)); inp, meta, OUT = sys.argv[-3:]
b = open(inp, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = b[28+n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; dt = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; sz = np.dtype(dt).itemsize*k; st = v.get('byteStride', sz); o = v.get('byteOffset', 0)+a.get('byteOffset', 0)
    r = np.frombuffer(B, np.uint8, count=st*(a['count']-1)+sz, offset=o); return np.lib.stride_tricks.as_strided(r, (a['count'], sz), (st, 1)).copy().view(dt).reshape(a['count'], k)
pr = J['meshes'][0]['primitives'][0]; T_ = pr['attributes']; p = acc(T_['POSITION']).astype(float); nn = acc(T_['NORMAL']).astype(float); uv = acc(T_['TEXCOORD_0']).astype(float); F = acc(pr['indices']).reshape(-1, 3).astype(int); rif = acc(T_['_RIF'])/255.
bv = J['bufferViews'][J['images'][0]['bufferView']]; tex = Image.open(io.BytesIO(B[bv.get('byteOffset', 0):bv.get('byteOffset', 0)+bv['byteLength']])).convert('RGB'); TX = np.asarray(tex).astype(float); LT = tex.width
nodo_ = J['nodes'][next(i for i, x in enumerate(J['nodes']) if x.get('mesh') == 0)]; assert not any(k in nodo_ for k in ('matrix', 'rotation', 'scale'))
# --- testa più alta: dal mento in su tutto sale di 4 centesimi, capelli compresi ---
ALZA = .042; passo = lambda x: (lambda t: t*t*(3-2*t))(np.clip(x, 0, 1)); p[:, 1] += ALZA*passo((p[:, 1]-.735)/.125)
# --- riferimento del viso: x destra di chi guarda, y su, z avanti, origine fra gli occhi ---
O = A(.0465, .867+ALZA, -.20); YAW = math.radians(13); R = np.stack([A(math.cos(YAW), 0, -math.sin(YAW)), A(0, 1, 0), A(math.sin(YAW), 0, math.cos(YAW))]); loc = lambda x: (x-O)@R.T
q = loc(p); N = 300; LX, Y0, Y1 = .21, -.25, .19; gx = np.linspace(-LX, LX, N); gy = np.linspace(Y0, Y1, N); PASSO = gx[1]-gx[0]
bvh = BVHTree.FromPolygons([V(x) for x in q], [tuple(map(int, f)) for f in F]); Zm = np.full((N, N), np.nan); Tm = np.full((N, N), -1); Cm = np.zeros((N, N, 3)); uvc = lambda u: TX[np.clip((u[..., 1]*LT).astype(int), 0, LT-1), np.clip((u[..., 0]*LT).astype(int), 0, LT-1)]
for i, y in enumerate(gy):
    for j, x in enumerate(gx):
        h = bvh.ray_cast(V((x, y, 1)), V((0, 0, -1)))
        if h[0] is None: continue
        Zm[i, j] = h[0].z; Tm[i, j] = h[2]; t = F[h[2]]; a, c, d = q[t]; M = np.array([[a[0]-d[0], c[0]-d[0]], [a[1]-d[1], c[1]-d[1]]])
        if abs(np.linalg.det(M)) > 1e-12: w = np.linalg.solve(M, [x-d[0], y-d[1]]); Cm[i, j] = uvc(w[0]*uv[t[0]]+w[1]*uv[t[1]]+(1-w.sum())*uv[t[2]])
def pelle(c): return (c[..., 0] > 95) & (c[..., 0]-c[..., 2] > 45) & (c[..., 1]-c[..., 2] > 5) & (c[..., 1] > c[..., 0]*.42) & (c[..., 1]-c[..., 2] < 75)
m = pelle(Cm) & (Zm > -.14); X, Y = np.meshgrid(gx, gy); m &= Y > -.185; m = binary_closing(m, iterations=5); l, k = label(m); m = l == np.argmax(np.bincount(l.ravel())[1:])+1; m = binary_fill_holes(m)
# sopracciglia e ciglia che toccano i capelli: chiusura larga, ma non davanti ai capelli (che sporgono)
c2 = binary_closing(np.pad(m, 40), iterations=22)[40:-40, 40:-40]; lis = gaussian_filter(np.where(m, Zm, 0), 9)/np.maximum(gaussian_filter(m.astype(float), 9), 1e-3); m |= c2 & (np.abs(Zm-lis) < .016) & (Y > -.02) & (Y < .10); m = binary_fill_holes(m)
Image.fromarray(np.where(m[::-1, :, None], Cm[::-1], Cm[::-1]*.35).astype(np.uint8)).save(OUT+'/maschera.png')
# --- triangoli del viso e resto della pelle (guance di lato, orecchie, collo) ---
cen = q[F].mean(1); ct = np.median(np.stack([uvc(uv[F]@np.eye(2)*1.)[:, i] for i in range(3)]+[uvc(uv[F].mean(1))]), 0); ij = lambda x: (np.clip(((x[:, 1]-Y0)/(Y1-Y0)*(N-1)).round().astype(int), 0, N-1), np.clip(((x[:, 0]+LX)/(2*LX)*(N-1)).round().astype(int), 0, N-1)); a, c = ij(cen); dentro = (np.abs(cen[:, 0]) < LX) & (cen[:, 1] > Y0) & (cen[:, 1] < Y1)
faccia = dentro & m[a, c] & ((np.abs(cen[:, 2]-Zm[a, c]) < .02) | ((np.abs(cen[:, 0]) < .085) & (np.abs(cen[:, 1]+.065) < .07) & (cen[:, 2] > -.10))); testa_ = (rif[F, 1].mean(1) > .25) & (np.abs(cen[:, 0]) < .20) & (cen[:, 1] > -.203) & (cen[:, 1] < .13) & (cen[:, 2] > -.22); resto = testa_ & pelle(ct) & ~faccia
sald = np.unique(np.round(p*9000).astype(int), axis=0, return_inverse=True)[1].ravel(); S_ = sald[F]
for _ in range(3):   # crepe: triangoli circondati da pelle
    lt = np.sort(np.stack([S_[:, [0, 1]], S_[:, [1, 2]], S_[:, [2, 0]]], 1).reshape(-1, 2), axis=1); k = lt[:, 0]*10**6+lt[:, 1]; u, inv = np.unique(k, return_inverse=True); si = np.repeat(faccia | resto, 3); cn = np.bincount(inv, si); vic = (cn[inv]-si).reshape(-1, 3); resto |= ((vic > 0).sum(1) >= 2) & ~faccia & testa_ & (cen[:, 1] > -.165)
    tocca = np.zeros(sald.max()+1, bool); tocca[S_[faccia | resto]] = True; resto |= tocca[S_].all(1) & ~faccia & testa_ & (cen[:, 1] > -.180) & (cen[:, 1] < .085)
sel = faccia | resto; print('triangoli viso', faccia.sum(), 'altra pelle', resto.sum())
# --- più triangoli solo sul viso, per naso e labbra tondi ---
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
sel, faccia = dividi(sel, faccia); sel, faccia = dividi(sel, faccia)
# --- forma: superficie liscia della testa + naso, labbra e palpebre dell'illustrazione ---
SP = .00086; K_ = SP/.0012   # unità del modello per pixel dell'illustrazione
src = open(QUI+'/nuovi/shote.py').read(); E = A(0, 0, 0); exec(src[src.index('def base(p):'):src.index('v, F, n = scolpisci(testa')].replace('p = p-E', 'p = p-E'))
f = m.astype(float); Zs = np.where(m, np.nan_to_num(Zm), 0)
def liscia(z, s): return gaussian_filter(z*f, s)/np.maximum(gaussian_filter(f, s), 1e-4)
SG = .026/PASSO; via = np.exp(-((X/.05)**2+((Y+.055)/.05)**2)**2)+np.exp(-((X/.075)**2+((Y+.088)/.03)**2)**2); f2 = f*(1-np.clip(via, 0, .97)); base_z = gaussian_filter(Zs*f2, SG*.8)/np.maximum(gaussian_filter(f2, SG*.8), 1e-4)   # naso e sorriso vecchi non contano
VB = .93   # sotto gli occhi l'illustrazione è un po' più corta
Xi, Yi = X/K_, np.where(Y < 0, Y/VB, Y)/K_
def alt(fn):
    z = np.linspace(-.05, .32, 150); o = np.full(Xi.size, -.05); P_ = np.stack([Xi.ravel(), Yi.ravel()], 1)
    for a in z: d = fn(np.c_[P_, np.full(len(P_), a)]); o = np.where(d < 0, a-d*0, o)
    return o.reshape(Xi.shape)
H1, H0 = alt(testa), alt(base); det = gaussian_filter((H1-H0)*K_, 1.6); det *= passo((.115-np.abs(X))/.03)*passo((Y+.15)/.03)*passo((.05-Y)/.02); bord = passo(distance_transform_edt(m)*PASSO/.013); gz = np.gradient(liscia(Zs, 3), PASSO); ripido = np.hypot(*gz); bord *= np.maximum(passo((1.9-gaussian_filter(np.where(m, ripido, 9.), 3))/.9), np.exp(-((X/.085)**2+((Y+.065)/.07)**2)**3)); Znew = np.where(m, Zs*(1-bord)+(base_z+det*.95)*bord, Zs)
sv = np.unique(np.round(p*9000).astype(int), axis=0, return_inverse=True)[1].ravel(); fv = np.zeros(sv.max()+1, bool); fv[sv[F[faccia]]] = True; fv = fv[sv]; q = loc(p); co = [(q[fv, 1]-Y0)/(Y1-Y0)*(N-1), (q[fv, 0]+LX)/(2*LX)*(N-1)]; far = lambda z: map_coordinates(z, co, order=1, mode='nearest'); mm = far(gaussian_filter(m.astype(float), 1)); Zpieno = np.where(m, Znew-Zs, 0); ZsP = Zs; dz = far(Zpieno); vera = passo((.03-np.abs(q[fv, 2]-far(np.where(m, Zs, liscia(Zs, 3)))))/.015)
centro = ((np.abs(q[fv, 0]) < .09) & (np.abs(q[fv, 1]+.065) < .075)) | ((far(gaussian_filter(binary_erosion(m, iterations=4).astype(float), 1)) > .5) & (np.abs(q[fv, 1]-.055) < .04) & (np.abs(q[fv, 0]) < .10)); q[fv, 2] = np.where(centro, far(np.where(m, Znew, liscia(Zs, 3))), q[fv, 2]+vera*dz); p2 = q@R+O; p[fv] = p2[fv]
g = np.cross(q[F[:, 1]]-q[F[:, 0]], q[F[:, 2]]-q[F[:, 0]]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); cf = np.zeros(len(p), bool); cf[np.nonzero(fv)[0][centro]] = True; via_ = faccia & cf[F].all(1) & (g[:, 2] < .03) & (np.abs(q[F].mean(1)[:, 0]) < .09); print('pieghe tolte', via_.sum()); F, sel, faccia = F[~via_], sel[~via_], faccia[~via_]
# --- pelle ai lati lisciata: via spigoli della mandibola e resti delle vecchie sopracciglia (centro del viso e bordi fermi) ---
wd = np.unique(np.round(p*9000).astype(int), axis=0, return_inverse=True)[1].ravel(); nw = wd.max()+1; W = np.zeros((nw, 3)); W[wd] = p; Fs = wd[F[sel]]; e = np.vstack([Fs[:, [0, 1]], Fs[:, [1, 2]], Fs[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); fermo = np.zeros(nw, bool); fermo[wd[F[~sel]]] = True; ha = np.zeros(nw, bool); ha[Fs] = True; lo = loc(W); peso = np.maximum(passo((np.abs(lo[:, 0])-.075)/.035), passo((-.125-lo[:, 1])/.03))*(ha & ~fermo); gr = np.maximum(np.bincount(e[:, 0], minlength=nw), 1)
for _ in range(14): md = np.stack([np.bincount(e[:, 0], W[e[:, 1], i], nw) for i in range(3)], 1)/gr[:, None]; W += (md-W)*(peso*.6)[:, None]
p = W[wd]
# --- normali lisce dove è cambiato qualcosa ---
sald = np.unique(np.round(p*9000).astype(int), axis=0, return_inverse=True)[1].ravel(); fn = np.cross(p[F[:, 1]]-p[F[:, 0]], p[F[:, 2]]-p[F[:, 0]]); ac = np.zeros((sald.max()+1, 3)); [np.add.at(ac, sald[F[:, i]], fn*sel[:, None]) for i in range(3)]; ns = ac[sald]; ns /= np.maximum(np.linalg.norm(ns, axis=1, keepdims=True), 1e-12)
# --- viso dall'illustrazione, in una zona tutta sua (900 px) ---
LV = 896; im = Image.open(QUI+'/../../../docs/arte/scelta/14-shote.webp').convert('RGB'); sys.modules.pop('shote_disegni', None); import shote_disegni as DD
sg = json.load(open(QUI+'/viso_shote.json')) if os.path.exists(QUI+'/viso_shote.json') else {}
ill = np.asarray(im).astype(float)*A(*sg.get('tinta', [.99, 1.11, 1.46])); ill = np.clip(ill, 0, 255); Mk = Image.new('L', im.size); ImageDraw.Draw(Mk).polygon([(536, 168), (500, 172), (486, 200), (462, 228), (432, 230), (408, 238), (398, 262), (394, 300), (384, 345), (388, 400), (400, 440), (428, 480), (470, 508), (520, 520), (560, 517), (600, 495), (622, 452), (637, 408), (642, 360), (652, 318), (654, 285), (654, 238), (640, 234), (606, 228), (590, 200), (570, 174)], fill=255); vis = DD.sfuma(ill, np.asarray(Mk)/255.)
FX, FY0, FY1 = .20, -.24, .16; tx, ty = np.meshgrid(np.linspace(-FX, FX, LV), np.linspace(FY1, FY0, LV)); sx, sy = tx/SP, np.where(ty < 0, ty/VB, ty)/SP; OC = sg.get('occhi', 1.16)
for ex in (-77., 72.):   # occhi un po' più grandi, come nello stile di questo modello
    r = np.sqrt(((sx-ex)/85)**2+((sy-6)/75)**2); w = 1-passo((r-.45)/.55); sx = sx+(ex+(sx-ex)/OC-sx)*w; sy = sy+(6+(sy-6)/OC-sy)*w
px, py = 531+sx, 297-sy; new = np.stack([map_coordinates(vis[..., i], [py, px], order=3, mode='nearest') for i in range(3)], -1); new = np.clip(new, 0, 255)
ALT = LT+LV; at = Image.new('RGB', (LT, ALT), DD.TINTE['pelle']); at.paste(tex, (0, 0)); at.paste(Image.fromarray(new.astype(np.uint8)), (0, LT)); uv = uv*A(1, LT/ALT)
# vertici della pelle staccati dal resto, con la loro nuova posizione nel disegno
us = np.unique(F[sel]); mp = np.arange(len(p)); mp[us] = len(p)+np.arange(len(us)); qs = loc(p[us]); G = F.copy(); G[sel] = mp[F[sel]]; u2 = np.stack([(np.clip((qs[:, 0]+FX)/(2*FX), .004, .996)*LV)/LT, (LT+np.clip((FY1-qs[:, 1])/(FY1-FY0), .004, .996)*LV)/ALT], 1)
rs = rif[us].copy(); p, nn, uv, rif = np.vstack([p, p[us]]), np.vstack([nn, ns[us]]), np.vstack([uv, u2]), np.vstack([rif, rs]); F = G
us = np.unique(F); mp = np.full(len(p), -1); mp[us] = np.arange(len(us)); isv = np.zeros(len(p), bool); isv[F[sel]] = True; p, nn, uv, rif, isv, F = p[us], nn[us], uv[us], rif[us], isv[us], mp[F]
bb = BVHTree.FromPolygons([V(x) for x in p], [tuple(map(int, f)) for f in F]); D = []   # ombre rifatte solo sulla pelle
for i in range(40): z = 1-2*(i+.5)/40; a = i*2.39996; r = math.sqrt(1-z*z); D.append((r*math.cos(a), r*math.sin(a), z))
D = np.array(D)
for i in np.nonzero(isv)[0]:
    d = D+nn[i]*1.02; d /= np.linalg.norm(d, axis=1, keepdims=True); k = 0
    for e in d:
        h = bb.ray_cast(V(p[i]+nn[i]*.005), V(e), .2)
        if h[0] is not None: k += 1-(h[3]/.2)**.7
    rif[i, 0] = 1-k/len(d)
bf = io.BytesIO(); at.save(bf, 'WEBP', quality=84, method=6); at.save(OUT+'/atlante.png'); scrivi_glb(OUT+'/shote.glb', p, F, nn, uv, rif, bf.getvalue()); mt = json.load(open(meta)); e = mt['extras']; e['h'] = float(p[:, 1].max()); e['vita']['p'][1] += ALZA*.5; json.dump(mt, open(OUT+'/shote.json', 'w'))
print('triangoli', len(F), 'altezza', round(e['h'], 3), 'portraitMarks', [round(O[0]/e['h'], 3), round(O[1]/e['h'], 3)], 'texture KB', len(bf.getvalue())//1024)
