"""Atlante dei colori di Shote (2048): viso dall'illustrazione di Endri, ricami, capelli, tinte."""
import numpy as np, math, os
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFilter
QUI = os.path.dirname(os.path.abspath(__file__)); L = 2048; rng = np.random.default_rng(4)
Z = dict(viso=(0, 0, 900, 900), capelli=(924, 24, 1164, 876), criniera=(1214, 24, 1390, 876), occhio=(1400, 200, 1600, 400), davanti=(0, 900, 700, 1600), dietro=(700, 900, 1400, 1600), camicia=(1400, 900, 2048, 1600), manica=(0, 1600, 1000, 2048), polsino=(1000, 1600, 1700, 1800), colletto=(1000, 1800, 1700, 2000), scocca=(1700, 1600, 2048, 2048), treccia=(1600, 200, 1700, 900), gonna=(1400, 400, 1600, 900))
TINTE = dict(oro=(214, 160, 52), nero=(30, 28, 30), cuoio=(44, 40, 42), rosso=(176, 26, 34), pelle=(230, 162, 126), crema=(238, 229, 214), narice=(120, 92, 82), stoffa=(28, 25, 27), bianco=(246, 242, 236), scuro=(60, 50, 46))
for i, k in enumerate(TINTE): Z[k] = (1400+(i % 5)*110, (i//5)*95, 1400+(i % 5)*110+105, (i//5)*95+90)
MX, MY, PX = 531., 297., .0012   # occhi nell'illustrazione, unità del modello per pixel
def lana(a, f=6): return a+rng.normal(0, f, a.shape[:2]+(1,))
def sfuma(a, m, passi=(3, 8, 20, 50, 120, 300)):   # riempie dove m=0 con la media dei vicini
    chiaro = np.clip((a.mean(2)-125)/30, 0, 1)*np.clip((a[..., 0]-a[..., 2]-35)/30, 0, 1); src = m*gaussian_filter(m, 6)**2*chiaro; o = a*src[..., None]; out = a.copy(); fatto = m > .5; H = np.zeros_like(a); W = np.zeros(m.shape)
    for s in passi:
        b = lambda x: gaussian_filter(x, s, mode='nearest')
        w = b(src); c = np.stack([b(o[..., i]) for i in range(3)], -1)/np.maximum(w, 1e-5)[..., None]; k = np.clip((w-.02)/.1, 0, 1)*(1-W)*(1 if s > 6 else 0); H += c*k[..., None]; W += k
    H += np.array(TINTE['pelle'])*(1-W)[..., None]; g = np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)))/255.; g = np.clip(g*2-1, 0, 1)[..., None]; return a*g+H*(1-g)
def viso(img):
    a = np.clip(np.asarray(img.convert('RGB')).astype(float)*[1.0, 1.12, 1.30], 0, 255); M = Image.new('L', img.size); d = ImageDraw.Draw(M)
    d.polygon([(536, 168), (500, 172), (470, 190), (457, 216), (432, 226), (408, 238), (398, 262), (394, 300), (384, 345), (388, 400), (400, 440), (428, 480), (470, 508), (520, 520), (560, 517), (600, 495), (622, 452), (637, 408), (642, 360), (652, 318), (654, 285), (646, 240), (630, 215), (606, 186), (575, 170)], fill=255); m = np.asarray(M)/255.
    b = sfuma(a, m); x0, y0, x1, y1 = Z['viso']; n = x1-x0-6; r = .27/PX; o = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).crop((int(MX-r), int(MY-r), int(MX+r), int(MY+r))).resize((n, n), Image.LANCZOS); f = Image.new('RGB', (x1-x0, y1-y0), TINTE['pelle']); f.paste(o, (3, 3)); a = np.asarray(f).astype(float); yy, xx = np.mgrid[:y1-y0, :x1-x0]; X, Y = (xx/(x1-x0)-.5)*.54, (.5-yy/(y1-y0))*.54
    k = np.clip((Y-(.168-5*X*X)+.020+.006*np.sin(X*420)*np.sin(X*171+1))/.022, 0, 1); k = (k*k*(3-2*k))[..., None]; return Image.fromarray((a*(1-k)+np.array((24, 17, 17))*k).astype(np.uint8))   # attaccatura morbida
SC = 2
def tela(w, h, c): return Image.new('RGB', (w*SC, h*SC), c)
def fine(im, w, h, grana=5):
    a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float); yy, xx = np.mgrid[:h, :w]; a = a+(3*np.sin(xx*2.1)+3*np.sin(yy*2.1))[..., None]+rng.normal(0, grana, (h, w, 1)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
R1, R2, R3 = (190, 24, 34), (226, 58, 58), (122, 12, 22)
def filo(d, P, w):   # cordone ricamato: ombra, rosso, punti chiari di traverso
    P = [tuple(p) for p in P]; d.line(P, fill=R3, width=int(w*1.3), joint='curve'); d.line(P, fill=R1, width=int(w), joint='curve'); acc = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        l = math.hypot(x1-x0, y1-y0); acc += l
        if acc > w*.55: acc = 0; ux, uy = (x1-x0)/max(l, .01), (y1-y0)/max(l, .01); d.line([(x0-uy*w*.36-ux*w*.3, y0+ux*w*.36-uy*w*.3), (x0+uy*w*.36, y0-ux*w*.36)], fill=R2, width=max(1, int(w*.16)))
def foglia(d, x, y, an, l, w):
    P = []
    for t in np.linspace(0, 1, 14): P.append((t*l, w*math.sin(math.pi*t**.75)))
    Q = P+[(a, -b) for a, b in P[::-1]]; c, s = math.cos(an), math.sin(an); f = lambda k: [(x+(a*k)*c-b*k*s, y+(a*k)*s+b*k*c) for a, b in Q]; d.polygon(f(1.08), fill=R3); d.polygon(f(1), fill=R1)
    for t in np.linspace(.15, .85, 7): a, b = t*l, w*math.sin(math.pi*t**.75)*.8; d.line([(x+a*c+b*s-l*.05*c, y+a*s-b*c-l*.05*s), (x+a*c-b*s, y+a*s+b*c)], fill=R2, width=2)
def tralcio(d, x, y, h, m, k=1):   # tralcio che sale da (x,y) con volute e foglie, m = specchio
    P = [(x+m*h*(.13*math.sin(t*5.2)), y-t*h) for t in np.linspace(0, 1, 60)]; filo(d, P, 15*k)
    for i, t in enumerate((.12, .30, .47, .63, .78, .9)):
        j = int(t*59); px, py = P[j]; s = 1 if i % 2 else -1
        if i < 3:
            r = h*(.115-.016*i); cx, cy = px+m*s*r*1.15, py-r*.2; sp = [(cx+m*s*(-1)*r*(1-.72*q)*math.cos(q*7.2), cy-r*(1-.72*q)*math.sin(q*7.2)) for q in np.linspace(0, 1, 46)]; filo(d, sp, 12*k)
            foglia(d, px, py, -math.pi/2+m*s*(-1.0), h*.13, h*.028)
        else:
            foglia(d, px, py, -math.pi/2+m*s*.95, h*.17, h*.036*k)
    foglia(d, *P[-1], -math.pi/2, h*.14, h*.036*k)
def rombi(d, x0, x1, y0, y1, n, c=R1):   # punto croce: rombi con uncini, a quadretti
    w = x1-x0; h = (y1-y0)/n; q = w/11
    F = ["....###....", "...#####...", "..##...##..", "###..#..###", "##..###..##", "###..#..###", "..##...##..", "...#####...", "....###....", "#....#....#"]
    for i in range(n):
        for r, riga in enumerate(F):
            for k, ch in enumerate(riga):
                if ch == '#': d.rectangle([x0+k*q, y0+(i+r/len(F))*h, x0+(k+.86)*q, y0+(i+(r+.9)/len(F))*h], fill=c)
def fascia(w, h, rip):   # polsini e colletto
    im = tela(w, h, TINTE['crema']); d = ImageDraw.Draw(im); W, H = im.size
    for y in (.07, .93): filo(d, [(x, y*H) for x in np.linspace(0, W, 160)], H*.06)
    p = W/rip
    for i in range(rip):
        for r in range(9):
            for k in range(9):
                e = abs(r-4)+abs(k-4)
                if e in (4, 3, 0) or (r in (0, 8) and k in (0, 8)): d.rectangle([(i+.08+k*.093)*p, H*(.19+r*.069), (i+.08+(k+.88)*.093)*p, H*(.19+(r+.88)*.069)], fill=R1)
    return fine(im, w, h, 4)
def stella(d, x, y, r):
    for i in range(8):
        a = i*math.pi/4+math.pi/8*0; c, s = math.cos(a), math.sin(a); P = [(0, 0), (.55, .2), (1, 0), (.55, -.2)]; P = [(.06, 0), (.5, .19), (1.0, .02), (.98, -.02), (.5, -.19)]; d.polygon([(x+r*(u*c-v*s), y+r*(u*s+v*c)) for u, v in P], fill=R1); d.line([(x+r*.12*c, y+r*.12*s), (x+r*.85*c, y+r*.85*s)], fill=R3, width=3)
def ciocca(w, h, base, luce, n):
    x = np.linspace(0, 1, w); a = np.zeros((h, w, 3)); r = sum(np.sin(x*2*np.pi*f+rng.uniform(0, 6))*k for f, k in ((3, .5), (7, .6), (13, .5), (24, .4))); v = np.linspace(0, 1, h)[:, None]; r = (r[None]+.25*np.sin(v*9+x[None]*20)); r = np.clip((r+1.2)/2.4, 0, 1); band = .55+.45*np.sin(v*2*np.pi*n)**2; k = (r**1.6*band)[..., None]; return Image.fromarray(np.clip(np.array(base)*(1-k)+np.array(luce)*k, 0, 255).astype(np.uint8))
def atlante():
    T = Image.new('RGB', (L, L), (120, 100, 90)); p = lambda k, im: T.paste(im, Z[k][:2]); dim = lambda k: (Z[k][2]-Z[k][0], Z[k][3]-Z[k][1])
    p('viso', viso(Image.open(QUI+'/../../../../docs/arte/scelta/14-shote.webp'))); w, h = dim('capelli'); im = ciocca(w+48, h+48, (21, 15, 15), (88, 60, 48), 3); T.paste(im, (Z['capelli'][0]-24, 0)); p('capelli', ciocca(w, h, (21, 15, 15), (88, 60, 48), 3)); w, h = dim('criniera'); T.paste(ciocca(w+34, h+48, (206, 190, 168), (250, 244, 232), 2), (Z['criniera'][0]-24, 0)); p('criniera', ciocca(w, h, (206, 190, 168), (250, 244, 232), 2))
    for k, c in TINTE.items(): w, h = dim(k); p(k, Image.new('RGB', (w, h), c))
    # occhio del cavallo
    w, h = dim('occhio'); im = tela(w, h, (232, 220, 202)); d = ImageDraw.Draw(im); W, H = im.size; d.ellipse([W*.06, H*.14, W*.94, H*.86], fill=(38, 24, 20)); d.ellipse([W*.11, H*.19, W*.89, H*.81], fill=(236, 226, 212)); d.ellipse([W*.2, H*.16, W*.84, H*.82], fill=(78, 44, 26)); d.ellipse([W*.26, H*.22, W*.78, H*.76], fill=(120, 72, 40)); d.ellipse([W*.34, H*.29, W*.70, H*.68], fill=(16, 10, 10)); d.ellipse([W*.56, H*.27, W*.70, H*.40], fill=(255, 255, 255)); d.ellipse([W*.34, H*.58, W*.41, H*.65], fill=(220, 210, 200)); p('occhio', im.resize((w, h), Image.LANCZOS))
    # gilet: davanti con tralci, dietro con medaglione
    w, h = dim('davanti'); im = tela(w, h, TINTE['stoffa']); d = ImageDraw.Draw(im); W, H = im.size
    for m in (-1, 1): tralcio(d, W*(.5+m*.275), H*.97, H*.80, m, 1.5); tralcio(d, W*(.5+m*.20), H*.99, H*.55, -m, 1.2)
    p('davanti', fine(im, w, h, 5)); im = tela(w, h, TINTE['stoffa']); d = ImageDraw.Draw(im)
    for m in (-1, 1): tralcio(d, W*(.5+m*.17), H*.95, H*.62, m, 1.1); tralcio(d, W*(.5+m*.05), H*.52, H*.34, -m, .8)
    p('dietro', fine(im, w, h, 5))
    # camicia: due colonne di rombi
    w, h = dim('camicia'); im = tela(w, h, TINTE['crema']); d = ImageDraw.Draw(im); W, H = im.size
    for m in (-1, 1): c = W*(.5+m*.10); rombi(d, c-W*.065, c+W*.065, H*.02, H*.98, 8); filo(d, [(W*(.5+m*.022), y) for y in np.linspace(0, H, 200)], 9)
    p('camicia', fine(im, w, h, 4))
    # manica: lino con pieghe leggere e stella ricamata all'esterno
    w, h = dim('manica'); im = tela(w, h, TINTE['crema']); d = ImageDraw.Draw(im); W, H = im.size; stella(d, W*.5, H*.36, H*.17); d.rectangle([0, 0, 1, 1]); rombi(d, W*.485, W*.515, H*.02, H*.17, 2); p('manica', fine(im, w, h, 4))
    p('polsino', fascia(*dim('polsino'), 9)); p('colletto', fascia(*dim('colletto'), 11)); w, h = dim('scocca'); p('scocca', Image.new('RGB', (w, h), TINTE['crema'])); w, h = dim('treccia'); im = tela(w, h, R1); d = ImageDraw.Draw(im); W, H = im.size
    for y in range(-W, H, 26): d.line([(0, y), (W, y+W*.5)], fill=R3, width=7); d.line([(0, y+10), (W, y+10+W*.5)], fill=R2, width=5)
    p('treccia', im.resize((w, h), Image.LANCZOS)); w, h = dim('gonna'); p('gonna', fine(tela(w, h, TINTE['stoffa']), w, h, 4)); return T
if __name__ == '__main__': import sys; atlante().save(sys.argv[1])
