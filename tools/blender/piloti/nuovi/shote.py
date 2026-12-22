"""Shote e il suo cavallo, modellati da zero sull'illustrazione. uso: python shote.py <cartella d'uscita> -> shote.glb, shote.json, atlante.png
Unità del gioco: +Z avanti, +Y su, terra a 0, kart lungo circa 1,9."""
import sys, os, io, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scultura import *
from shote_disegni import atlante, Z, L
import shote_disegni as DD
OUT = sys.argv[-1]; rng = np.random.default_rng(7); M = Modello(L); t0 = time.time()
RUOTE = [(.455, .50), (-.455, .50), (.455, -.56), (-.455, -.56)]; RR = .244
E = A(0, 1.215, -.13)   # punto fra gli occhi (il viso guarda +Z); le misure della testa sono relative a qui
T = dict(testa=1., busto=1.)
def piatto(z, n): return np.full((n, 2), .5)
def tinta(g, k, **w): v, F, n = g[:3]; M.agg(v, F, n, piatto(k, len(v)), Z[k], **w)
def pesoB(v): return dict(busto=np.clip((v[:, 1]-.50)/.32, 0, 1)*np.clip((.34-np.abs(v[:, 0]))/.12, 0, 1)*np.clip((.10-v[:, 2])/.14, 0, 1))
S = A(-1, 1)
# ================= TESTA =================
def base(p):
    p = p-E; a = np.abs(p[..., 0]); q = np.stack([a, p[..., 1], p[..., 2]], -1)
    d = smin(elli(q, (0, .075, -.055), (.182, .205, .205)), elli(q, (0, -.075, .0), (.163, .172, .158)), .06)
    d = smin(d, elli(q, (0, -.205, .070), (.062, .058, .060)), .07); d = smin(d, sfera(q, (.098, -.085, .075), .070), .05)
    d = smin(d, elli(q, (.075, .050, .115), (.075, .020, .034)), .035); return d
def fronte_z(x, y):
    z = np.linspace(0, .3, 400); d = base(np.stack([np.full(400, x), np.full(400, y), z], -1)+E); return z[np.nonzero(d < 0)[0][-1]]
ze = fronte_z(.092, 0); zn = fronte_z(0, -.05); zb = fronte_z(0, -.162)
def testa(p):
    d = base(p); q = p-E; q = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1)
    d = smax(d, -elli(q, (.092, .002, ze+.020), (.060, .036, .036)), .022)      # orbite
    d = smin(d, elli(q, (.090, .0, ze-.052), (.056, .050, .062)), .006)           # occhi tondi
    d = smin(d, linea(q, [A(.036, .018, ze+.000), A(.070, .043, ze+.006), A(.118, .040, ze-.010), A(.146, .012, ze-.034)], [.007, .009, .008, .005], .01), .010)   # palpebra
    d = smin(d, linea(q, [A(0, .015, zn-.012), A(0, -.045, zn+.012), A(0, -.082, zn+.030)], [.016, .017, .023], .02), .026); d = smin(d, sfera(q, (.021, -.088, zn+.010), .0165), .014)
    d = smin(d, linea(q, [A(0, -.153, zb+.004), A(.028, -.152, zb+.001), A(.056, -.146, zb-.012)], [.0085, .008, .004], .01), .012); d = smin(d, linea(q, [A(0, -.172, zb+.003), A(.026, -.170, zb+.0), A(.046, -.160, zb-.010)], [.011, .010, .004], .01), .012)
    d = smax(d, -linea(q, [A(0, -.1625, zb+.016), A(.032, -.1605, zb+.012), A(.062, -.150, zb-.004)], [.003, .003, .002], .004), .006)
    o = elli(q, (.186, -.045, -.030), (.022, .052, .036)); o = smax(o, -elli(q, (.205, -.043, -.018), (.014, .034, .021)), .008); d = smin(d, o, .012)
    return smin(d, cono(q, A(0, -.19, -.045), A(0, -.42, -.075), .070, .078), .03)
v, F, n = scolpisci(testa, E+A(-.23, -.44, -.30), E+A(.23, .30, .24), .0052, 5600); q = v-E
M.agg(v, F, n, np.stack([(q[:, 0]+.27)/.54, (.27-q[:, 1])/.54], 1), Z['viso'], testa=np.clip((q[:, 1]+.36)/.12, 0, 1), busto=1.)
# ciglia: un filo scuro sopra gli occhi, in rilievo
for s in S:
    P = [raggio(testa, E+A(s*x, y, 0), A(0, 0, 1), .05, .3, 200) for x, y in ((.050, .010), (.068, .029), (.092, .036), (.116, .031), (.133, .018))]; P = curva(np.array(P)+A(0, 0, .002), 14); P = np.vstack([P, P[-1]+A(s*.010, .010, -.006)]); tinta(tubo(P, np.r_[np.linspace(.0022, .0048, 11), .004, .003, .0018, .0006], lati=5), 'nero', **T)
# ================= CAPELLI =================
def attacco(x): return .168-5.0*x*x
def calotta(p):
    q = p-E; d = smin(elli(q, (0, .082, -.085), (.212, .224, .228)), elli(q, (0, -.12, -.17), (.225, .30, .125)), .10); d = smin(d, elli(q, (0, -.40, -.235), (.27, .30, .075)), .10)
    y = q[..., 1]-attacco(q[..., 0]); taglio = np.maximum(y, -(q[..., 2]-(-.005+.10*np.clip(q[..., 1]/.17, 0, 1))))  # davanti all'attaccatura: aperto
    return smax(d, -(taglio), .02)
v, F, n = scolpisci(calotta, E+A(-.32, -.75, -.40), E+A(.32, .36, .24), .009, 2000); q = v-E; an = np.arctan2(q[:, 0], -q[:, 2]-.05)
def pesiC(v): y = v[:, 1]-E[1]; return dict(testa=np.clip((y+.75)/.55, .12, 1), busto=1., vento=.9*np.clip((-.18-y)/.45, 0, 1)*np.clip((E[2]+.05-v[:, 2])/.2, .25, 1))
M.agg(v, F, n, np.stack([np.abs(((np.abs(an)*2.2/np.pi) % 2)-1), np.clip((.32-q[:, 1])/1.05, 0, 1)], 1), Z['capelli'], **pesiC(v))
def ciocca(P, larg, spess, onda, giri, fase, lati=6, n=30, zona='capelli', amp0=.12, pesi=None, centro=None):
    P = curva(P, n); t = np.linspace(0, 1, n); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); c = (E+A(0, 0, -.09) if centro is None else centro); fu = P-c; fu[:, 1] *= np.where(P[:, 1] > c[1], 1, 0); fu -= (fu*T_).sum(1, keepdims=True)*T_; fu /= np.maximum(np.linalg.norm(fu, axis=1, keepdims=True), 1e-6); la = np.cross(T_, fu); a = onda*np.clip((t-amp0)/.45, 0, 1); f = 2*np.pi*giri*t+fase
    P = P+la*(a*np.sin(f))[:, None]+fu*(a*.65*np.cos(f))[:, None]; pr = np.clip(t/.10, .45, 1)*np.clip((1-t)/.30, .0, 1)**.65*(1+.12*np.sin(f*1.0+1)); pr = np.maximum(pr, .03)
    v, F, n_, uv = tubo(P, larg*pr, spess*pr, lati, su=fu); uv = np.stack([np.abs(uv[:, 0]*2-1)*.5+.5*((fase*.37) % 1), uv[:, 1]], 1); M.agg(v, F, n_, uv, Z[zona], **(pesi or pesiC)(v))
def percorso(a, st, giu, largo=1.):   # a = gradi dal davanti; st = strato (0 sotto, 1 sopra)
    r = np.radians(abs(a)); s = np.sign(a); e = .012*st; f = lambda R, y, b=0: E+A(s*np.sin(r)*R[0], y, -.08+np.cos(r)*R[1])
    P = [E+A(s*.004, .315+e, .105-.27*abs(a)/180), f((.150+e, .14+e), .300+e), f((.250+e, .230+e), .175), f((.292+e, .250+e), -.02), f((.330*largo+e, .245+e), -.22), f((.40*largo+e, .235+e), -.42), f((.47*largo, .245), -.42-giu)]; return np.array(P)
for k, (a, st) in enumerate([(s*a, st) for st, aa in ((0, (92, 108, 124, 140, 156, 172)), (1, (86, 101, 116, 131, 147, 163, 180))) for a in aa for s in (1, -1) if not (a == 180 and s < 0)]):
    ciocca(percorso(a+rng.uniform(-3, 3), st, rng.uniform(.16, .30)), .046+rng.uniform(-.006, .008), .022, .058+rng.uniform(-.006, .010), 3.6+rng.uniform(-.2, .2), k*.8+rng.uniform(0, .9), lati=4, n=26)
# ciocche che incorniciano il viso: seguono l'attaccatura appoggiate alla testa e poi vanno dietro le spalle
pelo = lambda p: np.minimum(calotta(p), base(p))
for s in S:
    for (o, l, g, w) in ((-.022, .9, 4, .030), (0, 1., 0, .036), (.026, 1.05, 1.3, .044), (.050, 1.1, 2.6, .044)):
        P = np.array([(s*.004, .300, .085+o*.3), (s*(.066+o*.3), .245+o*.8, .120), (s*(.130+o*.5), .165+o*.9, .085), (s*(.182+o*.6), .055+o, .020), (s*(.215+o*.7), -.08, -.030), (s*(.265+o), -.25, -.085), (s*(.325+o), -.25-.22*l, -.130), (s*(.365+o), -.25-.42*l, -.155)])+E
        for _ in range(4):
            g_ = pelo(P); m = np.arange(8) < 4; P = np.where(m[:, None], P-grad(pelo, P)*(g_-.012-o*.25)[:, None], P)
        ciocca(P, w, .019, .046, 3.5, g+(.8 if s > 0 else 2.4), n=30, lati=5, amp0=.30)
for k in range(14): a = rng.uniform(80, 280); a = a if a < 180 else a-360; P = percorso(a, 2.2, rng.uniform(.1, .28)); ciocca(P, .015, .010, .048, 4.6, rng.uniform(0, 6), lati=3, n=22)
BASE = A(0, .87, -.20); M.P = [(BASE+(v-BASE)*1.09, F, n, u, w) for v, F, n, u, w in M.P]   # testa un po' più grande, come nell'illustrazione
print('testa e capelli', round(time.time()-t0))
# ================= BUSTO =================
CB = A(0, 0, -.215)
def camicia(p):
    q = p-CB; q = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1); d = smin(elli(q, (0, .735, .0), (.175, .200, .125)), elli(q, (0, .50, .0), (.165, .16, .135)), .08); d = smin(d, cono(q, A(0, .845, -.005), A(.150, .815, -.005), .072, .072), .06); return smin(d, elli(q, (.062, .745, .075), (.075, .075, .055)), .05)
v, F, n = scolpisci(camicia, A(-.26, .36, -.40), A(.26, .95, -.04), .008, 1100); M.agg(v, F, n, np.stack([(v[:, 0]+.2)/.4, (.93-v[:, 1])/.52], 1), Z['camicia'], **pesoB(v))
def apertura(y): return .040+.050*np.clip((y-.55)/.33, 0, 1)
def gilet(p):
    d = camicia(p)-.017; d = smax(d, -(camicia(p)-.002), .004); d = smax(d, -np.maximum(np.abs(p[..., 0])-apertura(p[..., 1]), -(p[..., 2]-CB[2])), .006); d = smax(d, -sfera(p*A(1, 1, 1)-A(0, 0, 0), (.232, .800, CB[2]+.0), .088), .006); d = smax(d, -sfera(p, (-.232, .800, CB[2]+.0), .088), .006); return smax(d, -sfera(p, (0, .935, CB[2]+.02), .088), .006)
v, F, n = scolpisci(gilet, A(-.28, .38, -.42), A(.28, .97, -.02), .0055, 3600); dav = n[:, 2] > -.05; fd = dav[F].sum(1) >= 2
for m, z, s in ((fd, 'davanti', 1), (~fd, 'dietro', -1)):
    G = F[m]; ix, G = np.unique(G, return_inverse=True); G = G.reshape(-1, 3); w = v[ix]; M.agg(w, G, n[ix], np.stack([.5+s*w[:, 0]/.50, (.93-w[:, 1])/.52], 1), Z[z], **pesoB(w))
def guscio(p): return camicia(p)-.017
def bordo(P, r=.0085): P = np.array(P); P[1:-1] = (P[:-2]+2*P[1:-1]+P[2:])/4; P = curva(P, max(12, min(40, len(P)*3))); v, F, n, uv = tubo(P, r, lati=5, giri=1); uv[:, 1] *= min(1, len(P)*.012); M.agg(v, F, n, uv, Z['treccia'], **pesoB(v))
for s in S:
    for o in (.004, .026):   # doppia treccia lungo l'apertura
        P = [raggio(guscio, A(s*(apertura(y)+o), y, CB[2]), A(0, 0, 1), 0, .3) for y in np.linspace(.865-.6*o, .44, 12)]; bordo([p for p in P if p is not None], .0078)
    for rr in (.090, .108):   # giro manica
        P = []
        for t in np.linspace(0, 2*np.pi, 25):
            c = A(s*.232, .80, CB[2]); d = A(-s*.62, np.cos(t)*.78, np.sin(t)*.78); d /= np.linalg.norm(d); o = c+rr*(A(0, np.cos(t), np.sin(t))*.93-A(s*.35, 0, 0)); g = guscio(o[None])[0]; gr = grad(guscio, o[None])[0]; o = o-gr*g; o = o-gr*guscio(o[None])[0]; P.append(o+gr*.002)
        bordo(P[:-1]+[P[0]], .0085)
# colletto alto ricamato, aperto davanti
v, F, n, uv = tornio(E+A(0, -.352, -.066), A(0, 1, .10), [(-.035, .108), (.0, .100), (.052, .092), (.058, .087), (.050, .083), (0, .088)], 40, su=(0, 0, 1), a0=.26, a1=2*np.pi-.26, sx=1.04, sy=1.0); uv = np.stack([uv[:, 0], np.clip(1-uv[:, 1]*1.55, 0, 1)], 1); M.agg(v, F, n, uv, Z['colletto'], testa=.12, busto=1.)
# ================= VOLANTE =================
CV = A(0, .665, .175); NV = A(0, .50, -.86); NV /= np.linalg.norm(NV); SV = np.cross(A(1, 0, 0), NV); SV *= np.sign(SV[1]); RV = .165; giro = lambda a, r=RV: CV+r*(np.cos(a)*A(1, 0, 0)+np.sin(a)*SV)
tinta(tubo([giro(a) for a in np.linspace(0, 2*np.pi, 41)], .0185, lati=9, chiuso=True), 'cuoio')
for a in (0, np.pi, -np.pi/2): tinta(tubo([CV-NV*.012, giro(a, .09)-NV*.008, giro(a)], [.019, .016, .015], [.010, .010, .012], lati=8, su=NV), 'cuoio')
tinta(tornio(CV-NV*.02, NV, [(-.10, .0), (-.10, .030), (-.062, .030), (-.060, .044), (-.030, .044), (-.028, .034), (.0, .034), (.002, .046), (.024, .046), (.030, .038), (.030, 0)], 22), 'oro'); tinta(tubo([CV-NV*.10, A(0, .42, .42)], .024, lati=8), 'cuoio')
# ================= BRACCIA =================
def mano(s):
    a = .42; g = giro(a if s > 0 else np.pi-a); ra = g-CV; ra /= np.linalg.norm(ra); tg = np.cross(NV, ra); tg *= np.sign(tg[1]) or 1; R = lambda th, r: r*(np.cos(th)*ra+np.sin(th)*NV)   # th: 0 fuori dal volante, 90° verso il pilota
    dita = []
    for i, o in enumerate((-.036, -.012, .013, .036)):
        l = (.90, 1., .97, .85)[3-i]; dita.append(([g+tg*o*1.02+R(np.radians(t), .031*(1 if t < 150 else .96)) for t in (62, 20, -30, -85, -140*l-10)], [.0150, .0155, .0148, .0135, .0118]))
    pal = g+tg*0+R(np.radians(78), .046); pol = g+R(np.radians(120), .030)
    def f(p):
        q = p-pal; q = np.stack([q@tg, q@ra, q@NV], -1); d = elli(q, (0, .012, .004), (.048, .042, .029)); d = smin(d, unione([linea(p, P, r, .004) for P, r in dita], .0035), .010)
        d = smin(d, linea(p, [g+tg*.020+R(np.radians(95), .052), g+tg*.050+R(np.radians(130), .036), g+tg*.066+R(np.radians(165), .027)], [.019, .0165, .013], .01), .012); return smin(d, cono(p, pal+ra*.012, POLSO[s], .034, .033), .03)
    return f, g
SP, GO, POLSO = {}, {}, {}
for s in S: SP[s] = A(s*.205, .800, -.215); GO[s] = A(s*.375, .605, -.085); POLSO[s] = A(s*.262, .690, .085)
for s in S:
    f, g = mano(s); lo = np.minimum(g, POLSO[s])-.085; hi = np.maximum(g, POLSO[s])+.085; tinta(scolpisci(f, lo, hi, .0042, 1900), 'pelle')
    a, b, c = SP[s], GO[s], POLSO[s]; av = (c-b)/np.linalg.norm(c-b); fine_ = b+(c-b)*.80; asse = [a, a+(b-a)*.5+A(s*.012, .018, 0), b, b+(c-b)*.45, fine_]
    def man(p, asse=asse, av=av, b=b, a=a):
        d = linea(p, asse, [.080, .096, .100, .098, .066], .05); t = (p-a)@((b-a)/np.linalg.norm(b-a)); u = (p-b)@av; w = p@A(.6, .5, .62)
        pie = np.sin(t*62+np.sin(w*38)*1.3)*np.clip((t-.03)/.05, 0, 1)*np.clip((.24-t)/.05, 0, 1)*.0042+np.sin(np.arctan2((p-b)@np.cross(av, A(0, 1, 0)), (p-b)@A(0, 1, 0))*11)*np.clip((u-.02)/.10, 0, 1)*.0045; return d+pie
    pts = np.array(asse); v, F, n = scolpisci(man, pts.min(0)-.12, pts.max(0)+.12, .0065, 2000)
    # uv: lungo il braccio e attorno; la stella guarda in fuori e in alto
    seg = [(asse[0], asse[2]), (asse[2], asse[4])]; l0 = np.linalg.norm(asse[2]-asse[0]); l1 = np.linalg.norm(asse[4]-asse[2]); t_ = [np.clip(((v-p)@(q-p))/((q-p)@(q-p)), 0, 1) for p, q in seg]; d_ = [np.linalg.norm(v-p-t[:, None]*(q-p), axis=1) for t, (p, q) in zip(t_, seg)]; k = d_[1] < d_[0]; lung = np.where(k, l0+t_[1]*l1, t_[0]*l0)/(l0+l1); cc = np.where(k[:, None], seg[1][0]+t_[1][:, None]*(seg[1][1]-seg[1][0]), seg[0][0]+t_[0][:, None]*(seg[0][1]-seg[0][0])); r = v-cc; fu = A(s*.72, .45, .53); fu /= np.linalg.norm(fu); ax = np.where(k[:, None], av, (b-a)/np.linalg.norm(b-a)); f1 = fu-(ax@fu)[:, None]*ax; f1 /= np.linalg.norm(f1, axis=1, keepdims=True); f2 = np.cross(ax, f1); an = np.arctan2((r*f2).sum(1), (r*f1).sum(1)); u = .5+an/(2*np.pi)*.62; cr = (np.abs(an[F].max(1)-an[F].min(1)) > np.pi); u2 = u.copy()
    G = F[~cr]; M.agg(v, G, n, np.stack([u, lung], 1), Z['manica'], **pesoB(v)); M.agg(v, F[cr], n, np.stack([np.full(len(v), .06), lung], 1), Z['manica'], **pesoB(v))
    v, F, n, uv = tornio(fine_, av, [(-.012, .070), (-.008, .078), (0, .0805), (.052, .076), (.058, .072), (.054, .062), (.0, .060)], 34); uv = np.stack([uv[:, 0], np.clip((uv[:, 1]-.12)*1.75, 0, 1)], 1); M.agg(v, F, n, uv, Z['polsino'])
# gambe
for s in S: tinta(scolpisci(lambda p: linea(p, [A(s*.09, .44, -.20), A(s*.125, .50, .06), A(s*.12, .34, .28)], [.088, .078, .055], .05), A(-.24, .25, -.32), A(.24, .62, .36), .012, 300), 'stoffa')
print('busto', round(time.time()-t0))
# ================= SCOCCA =================
def inter(x, P): P = np.array(P); return np.interp(x, P[:, 0], P[:, 1])
W_ = [(-.92, .19), (-.86, .255), (-.74, .285), (-.50, .295), (-.30, .335), (-.10, .355), (.10, .335), (.28, .285), (.50, .285), (.70, .280), (.80, .235), (.86, .17), (.90, .08)]
Y_ = [(-.92, .50), (-.84, .68), (-.72, .74), (-.60, .725), (-.46, .60), (-.30, .490), (-.10, .455), (.12, .470), (.30, .460), (.50, .39), (.70, .30), (.90, .23)]
sm = lambda P: (lambda x, xs=np.linspace(-1, 1, 241): np.interp(x, xs, np.convolve(np.pad(inter(xs, P), 8, 'edge'), np.ones(17)/17, 'valid')))
wz, yz = sm(W_), sm(Y_)
def pieno(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; w = wz(z)*(.86+.14*np.clip((y-.08)/.20, 0, 1)); d = smax(smax((x-w)*.95, (y-yz(z))*.85, .075), .085-y, .03); return smax(d, np.maximum(-.905-z, z-.90), .06)
def scocca(p):
    d = pieno(p); x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; v = smax(smax(x-(wz(z)-.045), .24-y, .03), np.maximum(-.80-z+.10*np.clip((.75-y)/.3, 0, 1), z-.24), .05); d = smax(d, -v, .018)
    l = smax(smax(x-wz(np.minimum(z, .66))*.94-.028, np.abs(y-.105)-.022, .012), np.maximum(-.90-z, np.sqrt((x*1.0)**2+(np.maximum(z-.62, 0))**2)-.315), .03); return smin(d, l, .014)
v, F, n = scolpisci(scocca, A(-.42, .04, -.96), A(.42, .82, .98), .0095, 4600); M.agg(v, F, n, piatto(0, len(v)), Z['scocca'])
def lato(z, y, s, f=scocca): return raggio(f, A(0, y, z), A(s, 0, 0), .05, .5)
def oro(P, r=.0075, n=None): P = [p for p in P if p is not None]; tinta(tubo(curva(P, n or len(P)*3), r, lati=6), 'oro')
for s in S:
    oro([lato(z, .138, s, pieno) for z in np.linspace(-.84, .80, 26)], .0065)
    oro([lato(z, y, s, pieno) for z, y in ((.78, .185), (.66, .22), (.52, .285), (.38, .355), (.26, .405), (.14, .415), (0, .395), (-.16, .375), (-.28, .345), (-.38, .30), (-.46, .25), (-.52, .22))], .0075, 44)
    oro([lato(z, y, s, pieno) for z, y in ((-.24, .42), (-.36, .44), (-.48, .50), (-.58, .575), (-.68, .615), (-.78, .60), (-.85, .53), (-.88, .42), (-.885, .30))], .0075, 40)
cima = lambda x, z: raggio(pieno, A(x, .16, z), A(0, 1, 0), 0, .8)
zz = np.linspace(.20, -.74, 18); D_ = [cima(wz(z)-.034, z) for z in zz]; C_ = [cima((wz(-.76)-.034)*np.cos(a), -.76-.085*np.sin(a)) for a in np.linspace(.25, np.pi-.25, 13)]
oro(D_+C_+[p*A(-1, 1, 1) for p in D_[::-1]], .0115, 90)
def sedile(p): q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = elli(q, (0, .60, -.55), (.215, .215, .16)); return smax(d, -elli(q, (0, .66, -.45), (.185, .30, .165)), .03)
tinta(scolpisci(sedile, A(-.27, .30, -.78), A(.27, .90, -.34), .011, 700), 'cuoio')
print('scocca', round(time.time()-t0))
# ================= CAVALLO =================
PA, PM, PB = A(0, .545, .50), A(0, .425, .70), A(0, .265, .905); HA = (PB-PA)/np.linalg.norm(PB-PA); HU = np.cross(HA, A(1, 0, 0)); HU *= np.sign(HU[1])
def cav(p):
    q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = smin(cono(q, A(0, .535, .515), A(0, .415, .715), .108, .084), cono(q, A(0, .415, .715), A(0, .285, .890), .084, .070), .04)
    d = smin(d, sfera(q, (.052, .425, .560), .100), .05); d = smin(d, elli(q, (.030, .262, .915), (.066, .060, .063)), .04); d = smin(d, elli(q, (0, .205, .885), (.056, .034, .058)), .02)       # guance, muso, labbro
    d = smin(d, elli(q, (.070, .543, .640), (.030, .020, .050)), .035)                      # arcata
    d = smax(d, -elli(q, (.112, .505, .655), (.030, .030, .040)), .018); d = smin(d, elli(q, (.078, .503, .645), (.030, .036, .040)), .006)    # orbita e occhio
    d = smax(d, -elli(q, (.050, .285, .972), (.017, .023, .024)), .012); d = smax(d, -linea(q, [A(0, .222, .975), A(.045, .222, .945), A(.074, .240, .880), A(.080, .262, .835)], [.005]*4, .005), .010)    # narici, bocca
    c = smin(cono(q, A(0, .50, .46), A(0, .34, .27), .125, .20), cono(q, A(0, .40, .50), A(0, .24, .60), .13, .17), .08); d = smin(d, c, .06)
    o = smin(elli(q, (.074, .690, .485), (.031, .068, .024)), cono(q, A(.076, .72, .483), A(.080, .785, .480), .019, .003), .015); o = smax(o, -elli(q, (.076, .700, .512), (.019, .056, .018)), .006); d = smin(d, o, .014); return smax(d, .11-p[..., 1], .03)
v, F, n = scolpisci(cav, A(-.27, .08, .10), A(.27, .82, 1.02), .0068, 5600); fo = np.abs(v[:, 0]); k = (np.linalg.norm((v-A(0, .503, .648))*A(0, 1, .9), axis=1) < .040) & (fo > .088); kf = k[F].sum(1) >= 3
M.agg(v, F[~kf], n, piatto(0, len(v)), Z['scocca']); sg = np.sign(v[:, 0]); M.agg(v, F[kf], n, np.stack([.5+(v[:, 2]-.648)/.088, .5-(v[:, 1]-.503)/.080], 1), Z['occhio'])
for s in S: tinta(scolpisci(lambda p: elli(p, (s*.050, .285, .951), (.0162, .0215, .019)), A(s*.05-.03, .25, .93), A(s*.05+.03, .32, 1.0), .003, 160), 'narice')
def giroC(c, u, w, n=30, off=.004, a0=0, a1=2*np.pi):   # cinghia: contorno del muso nel piano (u,w) passante per c
    return [raggio(cav, c, np.cos(a)*u+np.sin(a)*w, .0, .26, 120)+(np.cos(a)*u+np.sin(a)*w)*off for a in np.linspace(a0, a1, n)]
def cinghia(P, l=.0145, chiuso=False, n=None):
    P = np.array(P); P = P if chiuso else curva(P, n or len(P)*3); tinta(tubo(P, l, .0062, 8, su=grad(cav, P), chiuso=chiuso), 'oro')
X = A(1, 0, 0); c1 = PA+(PB-PA)*.66; cinghia(giroC(c1, HU, X, 41), .0155, True); c2 = PA+(PB-PA)*.03
cinghia([raggio(cav, A(0, y, z), HU, 0, .3) for y, z in [tuple((PA+(PB-PA)*t)[1:]) for t in np.linspace(.10, .66, 9)]], .0135)
FR = raggio(cav, c2+HA*.035, HU, 0, .3)
for s in S:
    LA = raggio(cav, A(0, .475, .545), A(s, .10, .0), 0, .3); LB = raggio(cav, c1, A(s, 0, 0)-HU*.35, 0, .3); O = A(0, .47, .56)
    cinghia([FR]+[raggio(cav, O, A(s*np.sin(a), np.cos(a)*.93, np.cos(a)*.36), 0, .32) for a in np.radians((22, 42, 62, 80))]+[LA], .0135); cinghia([raggio(cav, A(0, *(LA[1:]+(LB[1:]-LA[1:])*t)), A(s, 0, 0), 0, .3) for t in np.linspace(0, 1, 7)], .0125)
    cinghia([raggio(cav, A(0, y, z), A(s, 0, 0), 0, .3) for y, z in ((.475, .545), (.43, .545), (.38, .56), (.33, .585))], .012)
    for c, r in ((LA, .029), (LB, .0)):
        if r: nn = grad(cav, c[None])[0]; tinta(tornio(c, nn, [(-.004, r), (.007, r), (.011, r*.86), (.010, r*.66), (.017, r*.55), (.021, r*.30), (.022, 0)], 22), 'oro')
    nn = grad(cav, LB[None])[0]; e1 = np.cross(nn, A(0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(nn, e1); tinta(tubo([LB+nn*.010+.027*(np.cos(a)*e1+np.sin(a)*e2) for a in np.linspace(0, 2*np.pi, 21)], .0085, lati=7, chiuso=True), 'oro')
nn = grad(cav, FR[None])[0]; tinta(tornio(FR, nn, [(-.004, .036), (.008, .036), (.013, .031), (.011, .024), (.019, .020), (.024, .011), (.025, 0)], 24), 'oro')
zero = lambda v: dict(vento=.0)
CC = A(0, .42, .42)
for i in range(13):   # criniera: dal collo scende sui due lati e indietro sul cofano
    for s in S:
        t = i/12; o = A(0, .690-.225*t**1.3, .485-.27*t); l = .8+.35*np.sin(i*1.7+s); P = [o+A(s*.004, .010, 0), o+A(s*.055, .022, -.028), o+A(s*.115, -.030, -.062*l), o+A(s*.160, -.110*l, -.105*l), o+A(s*(.170+.02*l), -.175*l+.03*t, -.165*l), o+A(s*(.155+.03*l), -.205*l+.07*t, -.235*l)]
        P = np.array(P); q = P.copy()
        for _ in range(3): g = cav(q); m = g < .014; q = np.where(m[:, None], q+grad(cav, q)*(.016-g)[:, None], q); g = pieno(q); m = g < .012; q = np.where(m[:, None], q+grad(pieno, q)*(.014-g)[:, None], q)
        ciocca(q, .036, .020, .016, 2.0, i*1.3+s, n=16, lati=5, zona='criniera', pesi=zero, centro=CC)
for x in (-.022, .0, .022): P = np.array([A(x*.3, .70, .47), A(x, .705, .53), A(x*1.6, .665, .590), A(x*2.0, .625, .632)]); ciocca(P, .017, .010, .006, 1, x*90, n=14, zona='criniera', pesi=zero, centro=CC)
print('cavallo', round(time.time()-t0))
# ================= FINE =================
v, F, n, uv, w = M.unisci(); f = v[F]; ok = np.linalg.norm(np.cross(f[:, 1]-f[:, 0], f[:, 2]-f[:, 0]), axis=1) > 1e-9; F = F[ok]; us = np.unique(F); mp = np.full(len(v), -1); mp[us] = np.arange(len(us)); v, n, uv, w, F = v[us], n[us], uv[us], w[us], mp[F]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
ao = M.ombre(v, F, n) if '--veloce' not in sys.argv else np.full(len(v), .8); im = atlante(); im.save(OUT+'/atlante.png'); b = io.BytesIO(); im.save(b, 'WEBP', quality=88, method=6)
scrivi_glb(OUT+'/shote.glb', v, F, n, uv, np.c_[ao, w], b.getvalue()); lo, hi = v.min(0), v.max(0); H = float(hi[1])
json.dump(dict(extras=dict(len=float(hi[2]-lo[2]), h=H, w=float(2*(.455+.11)), wheels=[], textured=True, scan=False, motion=dict(wheels=[dict(x=x, z=z, r=RR, cy=RR, front=z > 0) for x, z in RUOTE]), vita=dict(p=[0, float(E[1]-.27), float(E[2]-.06)], r=.17))), open(OUT+'/shote.json', 'w'))
zn = {}
for (v_, F_, n_, u_, w_) in M.P: c = tuple(np.floor(u_[0]*L/100).astype(int)); k = next((k for k, z in Z.items() if z[0] <= u_[0][0]*L <= z[2] and z[1] <= u_[0][1]*L <= z[3]), '?'); zn[k] = zn.get(k, 0)+len(F_)
print('per zona', zn); print('triangoli', len(F), 'vertici', len(v), 'misure', lo.round(2), hi.round(2), 'secondi', round(time.time()-t0)); print('portraitMarks', [0, round(E[1]/H, 3), round(.18/H, 3), .55])
