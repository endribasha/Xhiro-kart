"""Case-torre, botteghe del bazar e torre dell'orologio di Argirocastro. Riusa gli attrezzi di ../berat/modelli.py (Pezzo, base, piano, mensole...).
Uso: <venv con bpy>/bin/python modelli.py <uscita.glb>. Il materiale 5 sono le lastre di pietra dei tetti."""
import os, sys
_qui = os.path.dirname(os.path.abspath(__file__)); exec(open(_qui+'/../berat/modelli.py', encoding='utf8').read().split('def c_fila(p)')[0])
LAS = 5; TILE.append(2.4); GR = (.86, .94, 1.06); BI = (1, 1, 1.02)     # pietra un po' più fredda che a Berat
def scuro(x): return tuple(q*x for q in GR)
def pietra(p, W, D, h, davanti, lato=(), fondo=-9):
    """corpo di pietra: davanti = buchi della facciata, lato = buchi dei fianchi"""
    p.quad((-W/2, -D/2, fondo), (W/2, -D/2, fondo), (W/2, -D/2, 0), (-W/2, -D/2, 0), PIE, scuro(.94), 5)
    p.parete((-W/2, -D/2, 0), (1, 0, 0), W, 0, h, davanti, PIE, GR, .3, pietra=True)
    for o, u in (((-W/2, D/2, 0), (0, -1, 0)), ((W/2, -D/2, 0), (0, 1, 0))): p.parete(o, u, D, 0, h, list(lato), PIE, GR, .3, pietra=True); a = V(o); b = a+V(u)*D; p.quad(a+UP*fondo, b+UP*fondo, b, a, PIE, scuro(.94), 5)
    p.quad((W/2, D/2, fondo), (-W/2, D/2, fondo), (-W/2, D/2, h), (W/2, D/2, h), PIE, GR)
def feritoie(W, n, z, w=.5, h=1.0): return [(a, b, z, z+h, 'f') for a, b in fila(W, n, w, 1)]
def cantonali(p, W, D, h):
    if p.low: return
    for x in (-W/2, W/2):
        for i in range(int(h/.55)): k = .34 if i % 2 else .2; p.box(x-(.04 if x < 0 else k), x+(k if x < 0 else .04), -D/2-.04, -D/2+(.2 if i % 2 else .34), i*.55+.02, i*.55+.53, PIE, (1.06, 1.05, 1.03), 'r', False, 9)
def colmi(p, x0, x1, y0, y1, z, gr, pend):
    if p.low: return
    X0, X1, Y0, Y1 = x0-gr, x1+gr, y0-gr, y1+gr; m = min(X1-X0, Y1-Y0)/2; z -= gr*pend*.35; h = m*pend; a, b = V((X0+m, Y0+m, z+h+.12)), V((X1-m, Y1-m, z+h+.12)); L = X1-X0 >= Y1-Y0
    C = [V((X0, Y0, z+.12)), V((X1, Y0, z+.12)), V((X1, Y1, z+.12)), V((X0, Y1, z+.12))]; T = (a, b, b, a) if L else (a, a, b, b)
    for q, r in zip(C, T): p.trave(q, r, .2, LAS, 1.12)
    if (b-a).length > .3: p.trave(a, b, .24, LAS, 1.15)
def tetto(p, x0, x1, y0, y1, z, gr=.95, pend=.44): p.tetto(x0, x1, y0, y1, z, gr, pend, LAS); colmi(p, x0, x1, y0, y1, z, gr, pend)
def camino(p, x, y, z):
    p.box(x-.45, x+.45, y-.36, y+.36, z-1.6, z+1.3, PIE, GR, 'b'); p.box(x-.55, x+.55, y-.46, y+.46, z+1.3, z+1.44, LAS, .95)
    if not p.low: p.box(x-.3, x+.3, y-.22, y+.22, z+1.44, z+1.75, PIE, .9, 'b'); p.box(x-.5, x+.5, y-.42, y+.42, z+1.75, z+1.87, LAS, 1.05)
def g_torre(p):      # 9 × 9.6: base altissima, un piano bianco sporgente
    W, D = 8.4, 9; pietra(p, W, D, 5.6, [(3.5, 4.9, .02, 2.4, 'p'), *feritoie(W, 3, 3.6)], feritoie(D, 2, 3.5)); cantonali(p, W, D, 5.6)
    piano(p, -4.5, 4.5, -5.2, 4.6, 5.6, 9, 6, 4, .85, 1.5, .95); mensole(p, -4.1, 4.1, -5.2, -4.5, 5.6, 6); tetto(p, -4.5, 4.5, -5.2, 4.6, 9); camino(p, 2, 1.5, 10.8)
def g_doppia(p):     # 11 × 10: due torri e loggia in mezzo (casa Zekate)
    W, D = 10.6, 9; pietra(p, W, D, 5.4, [(4.6, 6, .02, 2.5, 'p'), (1.3, 1.85, 3.3, 4.3, 'f'), (8.75, 9.3, 3.3, 4.3, 'f'), (4.9, 5.7, 3.4, 4.3, 'f')], feritoie(D, 2, 3.4)); cantonali(p, W, D, 5.4)
    piano(p, -5.4, 5.4, -4.5, 4.6, 5.4, 8.8, 9, 4, .85, 1.5, .85, salta=lambda x: abs(x) > 1.9)
    for s in (-1, 1): piano(p, s*3.7-1.8, s*3.7+1.8, -5.5, -4.4, 5.4, 8.8, 3, 0, .85, 1.5, .85, dietro=False); mensole(p, s*3.7-1.6, s*3.7+1.6, -5.5, -4.5, 5.4, 3)
    tetto(p, -5.4, 5.4, -5.5, 4.6, 8.8); camino(p, -2.8, 1, 10.6); camino(p, 2.8, 1, 10.6)
def g_mezza(p):      # 9.4 × 8.6: metà bianca, metà pietra
    W, D = 9, 8; pietra(p, W, D, 7.4, [(1.2, 2.5, .02, 2.3, 'p'), (3.8, 4.4, 3.1, 4, 'f'), (1.4, 2.2, 4.9, 6.2, 'f'), (2.9, 3.7, 4.9, 6.2, 'f'), (6.2, 6.8, 1.6, 2.5, 'f')], [*feritoie(D, 2, 1.9), *feritoie(D, 3, 4.9, .8, 1.3)]); cantonali(p, W, D, 4.2)
    piano(p, -.1, 4.8, -4.9, -.6, 4.2, 7.4, 4, 2, .8, 1.45, .95, dietro=False); mensole(p, .1, 4.6, -4.9, -4, 4.2, 4); tetto(p, -4.5, 4.8, -4.9, 4, 7.4); camino(p, -2, .8, 9)
def g_bassa(p):      # 8.8 × 8: bassa, pietra e finestre piccole
    W, D = 8.4, 7.4; pietra(p, W, D, 3.1, [(5.4, 6.7, .02, 2.2, 'p'), (1.2, 1.9, 1.2, 2.2, 'f'), (3.1, 3.8, 1.2, 2.2, 'f')], feritoie(D, 2, 1.3)); cantonali(p, W, D, 3.1)
    piano(p, -4.4, 4.4, -4.1, 3.8, 3.1, 6.3, 6, 4, .8, 1.45, .92); mensole(p, -4, 4, -4.1, -3.7, 3.1, 5); tetto(p, -4.4, 4.4, -4.1, 3.8, 6.3); camino(p, 1.8, .6, 7.8)
for n, f in dict(gcasa0=g_torre, gcasa1=g_doppia, gcasa2=g_mezza, gcasa3=g_bassa).items(): casa(n, f)
def bottega(p):      # 9 × 4.4: due facciate con tre botteghe ciascuna, piano bianco sopra (l'isola del bazar)
    COL = [(1.0, .22, .16), (.22, .42, .85), (1.15, .75, .22), (.25, .68, .42), (.62, .25, .6)]
    for o, u, k in (((-4.5, -2.2, 0), (1, 0, 0), 0), ((4.5, 2.2, 0), (-1, 0, 0), 2)):
        o = V(o); u = V(u); n = u.cross(UP); p.parete(o, u, 9, -.6, 3, [], PIE, GR)
        for i in range(3):
            a = .35+i*2.9; P = lambda x, z, q=0: o+u*(a+x)+UP*z+n*q; c = COL[(i+k) % 5]
            p.quad(P(0, 0, .05), P(2.5, 0, .05), P(2.5, 2.55, .05), P(0, 2.55, .05), LEG, .28, 9)
            for x, w in ((.1, .72), (1.68, .72)): p.quad(P(x, .75, .12), P(x+w, .75, .12), P(x+w, 2.35, .12), P(x, 2.35, .12), LEG, tuple(q*1.9 for q in c), 9)
            p.quad(P(0, .05, .1), P(2.5, .05, .1), P(2.5, .75, .1), P(0, .75, .1), LEG, 1.1, 9, True); p.quad(P(-.05, 2.35, .14), P(2.55, 2.35, .14), P(2.55, 2.62, .14), P(-.05, 2.62, .14), LEG, 1.2, 9, True)
            if not p.low: p.quad(P(-.1, 2.45, .75), P(2.6, 2.45, .75), P(2.6, 2.9, .1), P(-.1, 2.9, .1), INT, c, 9); p.quad(P(-.1, 2.9, .09), P(2.6, 2.9, .09), P(2.6, 2.44, .74), P(-.1, 2.44, .74), INT, tuple(q*.6 for q in c), 9)
    for x, s in ((-4.5, -1), (4.5, 1)): p.quad((x, 2.2*-s, -.6), (x, 2.2*s, -.6), (x, 2.2*s, 3), (x, 2.2*-s, 3), PIE, GR)
    piano(p, -4.75, 4.75, -2.5, 2.5, 3, 5.7, 6, 2, .75, 1.35, .9, dietro=False); p.parete((4.75, 2.5, 0), (-1, 0, 0), 9.5, 3, 5.7, [(a, b, 3.75, 5.1, 'f') for a, b in fila(9.5, 6, .9)], INT); tetto(p, -4.75, 4.75, -2.5, 2.5, 5.7, .55, .5)
casa('bottega', bottega)
p = Pezzo('orologio')       # torre dell'orologio del castello, ~21 m
p.box(-3, 3, -3, 3, -12, 11, PIE, (1.0, .98, .95), 'ab'); p.box(-3.25, 3.25, -3.25, 3.25, 10.7, 11.2, PIE, 1.1)
for i in range(4): p.box(-3.1, 3.1, -3.1, 3.1, 2.4*i+.8, 2.4*i+1.05, PIE, 1.08)
for sx in (-1, 1):
    for sy in (-1, 1): p.box(sx*2.35-.45, sx*2.35+.45, sy*2.35-.45, sy*2.35+.45, 11.2, 14.2, PIE, 1.02, 'b')
for a in range(4):
    c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][a]; R = lambda x, y, z: (x*c-y*s, x*s+y*c, z)
    p.quad(R(-.3, -2.75, 11.2), R(.3, -2.75, 11.2), R(.3, -2.75, 14.2), R(-.3, -2.75, 14.2), PIE, 1.05); n = 20      # quadrante
    for k in range(n): A = [2*math.pi*(k+j)/n for j in (0, 1)]; p.quad(R(0, -2.92, 16.4), R(math.sin(A[1])*1.45, -2.92, 16.4-math.cos(A[1])*1.45), R(math.sin(A[0])*1.45, -2.92, 16.4-math.cos(A[0])*1.45), R(0, -2.92, 16.4), INT, 1.2, 9); p.quad(*[R(math.sin(q)*r, -2.95, 16.4-math.cos(q)*r) for q, r in ((A[1], 1.32), (A[1], 1.55), (A[0], 1.55), (A[0], 1.32))][::-1], LEG, .35, 9)
    for an, L, g in ((.9, .75, .13), (-.5, 1.1, .09)): p.trave(R(0, -2.98, 16.4), R(math.sin(an)*L, -2.98, 16.4+math.cos(an)*L), g, LEG, .15)
p.box(-2.8, 2.8, -2.8, 2.8, 14.2, 18.4, PIE, (1.02, 1, .97)); p.box(-3.05, 3.05, -3.05, 3.05, 14.1, 14.4, PIE, 1.1); tetto(p, -2.8, 2.8, -2.8, 2.8, 18.4, .5, .55); p.chiudi(None)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True, export_apply=False)
