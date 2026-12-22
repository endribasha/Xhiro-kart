"""Pezzi dei palazzi (Tirana, Durazzo, Valona, Ksamil): balconi, negozi, tetti, climatizzatori; moschea e minareto con il tetto di piombo.
I muri restano quelli del gioco (XK_FACADE), questi pezzi ci si appoggiano sopra. Origine sul muro, davanti = -y.
Uso: <venv con bpy>/bin/python modelli.py <uscita.glb>"""
import os
_s = open(os.path.dirname(os.path.abspath(__file__))+'/../berat/modelli.py', encoding='utf8').read()
exec(_s.split('def c_fila(p)')[0]); LAS = 5; TILE.append(2.4)
FE = (.16, .17, .2); CEM = (1, .98, .94)
def ringhiera(p, W, D, passo):
    for z in (.12, 1.0): p.trave((-W/2, -D, z), (W/2, -D, z), .06, INT, FE); [p.trave((x, -D, z), (x, 0, z), .06, INT, FE) for x in (-W/2, W/2)]
    n = round(W/passo)
    for i in range(n+1): x = -W/2+W*i/n; p.trave((x, -D, 0), (x, -D, 1), .035, INT, FE)
    for x in (-W/2, W/2):
        for i in range(1, 4): p.trave((x, -D*i/4, 0), (x, -D*i/4, 1), .035, INT, FE)
def balcone(p, W=2.9, D=1.15, pieno=False):
    p.box(-W/2-.05, W/2+.05, -D-.05, 0, -.2, 0, INT, CEM, 'r', False, .7)
    if pieno:
        p.box(-W/2, W/2, -D, -D+.1, 0, .85, INT, CEM, 'b', False, .8); [p.box(min(x, x+s*.1), max(x, x+s*.1), -D+.1, 0, 0, .85, INT, CEM, 'br', False, .8) for x, s in ((-W/2, 1), (W/2, -1))]
        p.trave((-W/2, -D+.05, 1.02), (W/2, -D+.05, 1.02), .06, INT, FE)
    elif p.low:
        for z in (.12, 1.0): p.quad((-W/2, -D, z-.04), (W/2, -D, z-.04), (W/2, -D, z+.04), (-W/2, -D, z+.04), INT, FE)
        for i in range(7): x = -W/2+W*i/6; p.quad((x-.03, -D, 0), (x+.03, -D, 0), (x+.03, -D, 1), (x-.03, -D, 1), INT, FE)
    else: ringhiera(p, W, D, .24)
def clima(p, x, z, y=0):
    p.box(x-.42, x+.42, y-.34, y-.04, z, z+.58, INT, (.92, .93, .93), 'r', False, 9)
    if not p.low: k = [V((x-.1+.2*math.cos(a*math.pi/4), y-.345, z+.29+.2*math.sin(a*math.pi/4))) for a in range(8)]; p.quad(k[0], k[1], k[2], k[3], INT, .2, 9); p.quad(k[4], k[5], k[6], k[7], INT, .2, 9); p.quad(k[3], k[4], k[7], k[0], INT, .2, 9)
def vaso(p, x, y, c): p.box(x-.16, x+.16, y-.14, y+.14, 0, .3, COP, 1, 'b', False, 9); p.box(x-.24, x+.24, y-.22, y+.22, .3, .66, INT, c, 'b', False, .3)
def due(f):
    def g(n):
        for low in (False, True): p = Pezzo(n+('_l' if low else ''), low); f(p); p.chiudi()
    return g
def b0(p):
    balcone(p)
    if not p.low: vaso(p, -1.1, -.85, (.22, .42, .14)); vaso(p, 1.05, -.8, (.28, .46, .16))
def b1(p):      # panni stesi
    balcone(p)
    for i, (x, w, h, c) in enumerate(((-1.05, .5, .62, (.95, .95, .92)), (-.45, .42, .5, (.75, .16, .14)), (.1, .5, .7, (.2, .38, .62)), (.72, .56, .55, (.95, .8, .35)))):
        y = -1.24; a, b, z = x-w/2, x+w/2, .96; p.quad((a, y, z-h), (b, y, z-h), (b, y, z), (a, y, z), INT, c, 9)
def b2(p):      # muretto pieno, tenda da sole e climatizzatore
    balcone(p, pieno=True); n = 1 if p.low else 7; L = 2.7
    for i in range(n):
        a, b = -L/2+L*i/n, -L/2+L*(i+1)/n; c = (.86, .3, .16) if p.low or i % 2 == 0 else (.97, .94, .86)
        p.quad((a, -1.25, 2.0), (b, -1.25, 2.0), (b, 0, 2.55), (a, 0, 2.55), INT, c, 9); p.quad((a, 0, 2.53), (b, 0, 2.53), (b, -1.25, 1.98), (a, -1.25, 1.98), INT, tuple(q*.6 for q in c), 9); p.quad((a, -1.25, 1.8), (b, -1.25, 1.8), (b, -1.25, 2.0), (a, -1.25, 2.0), INT, c, 9)
def b3(p): clima(p, 0, 0)
def neg(p):     # negozio di 3,3 m: la vetrina la mette il gioco (piano a 13 cm dal muro)
    for x in (-1.65, 1.45): p.box(x, x+.2, -.3, 0, -.9, 3.45, PIE, (1.02, 1, .96), 'rb', False, .8)
    p.box(-1.75, 1.75, -.42, 0, 3.35, 3.55, INT, CEM, 'r', False, .9); p.box(-1.65, 1.65, -.34, 0, -.9, .3, PIE, .9, 'rb', False, .8)
    n = 1 if p.low else 8; L = 2.86
    for i in range(n):
        a, b = -L/2+L*i/n, -L/2+L*(i+1)/n; c = (1, .55, .5) if p.low else ((1, .32, .26) if i % 2 == 0 else (1, 1, .96))
        p.quad((a, -1.3, 2.1), (b, -1.3, 2.1), (b, -.14, 2.62), (a, -.14, 2.62), INT, c, 9); p.quad((a, -.14, 2.6), (b, -.14, 2.6), (b, -1.3, 2.08), (a, -1.3, 2.08), INT, tuple(q*.55 for q in c), 9); p.quad((a, -1.3, 1.88), (b, -1.3, 1.88), (b, -1.3, 2.1), (a, -1.3, 2.1), INT, c, 9)
    if not p.low:
        for x in (-1.4, 1.4): p.trave((x, -1.28, 2.08), (x, -.1, 1.7), .04, INT, FE)
def tet(p):     # torrino scala, serbatoio, parabola, antenna
    p.box(-1.6, 1.6, -1.5, 1.5, 0, 2.6, INT, (.95, .92, .86), 'b', False, .9); p.box(-1.85, 1.85, -1.75, 1.75, 2.6, 2.8, INT, .9, '', False, 9)
    if p.low: return
    p.quad((-.45, -1.52, 0), (.45, -1.52, 0), (.45, -1.52, 2), (-.45, -1.52, 2), LEG, .6, 9)
    k0 = len(p.v); n = 12; X, Y = 3.3, .4
    for r, z in ((.85, .7), (.85, 2.3), (.05, 2.6)):
        for i in range(n+1): a = i/n*2*math.pi; p.v.append(V((X+r*math.cos(a), Y+r*math.sin(a), z))); p.uv.append((i/n*1.6, z/3)); p.la.append(INT); p.co.append((.55, .68, .8))
    for j in (0, 1):
        for i in range(n): q = k0+j*(n+1)+i; p.f.append((q, q+1, q+n+2, q+n+1))
    for a in range(4): x, y = X+.6*math.cos(a*1.571+.78), Y+.6*math.sin(a*1.571+.78); p.trave((x, y, 0), (x, y, .75), .09, INT, FE)
    p.trave((-1.2, 1, 2.8), (-1.2, 1, 5.6), .06, INT, FE); [p.trave((-1.75+.12*i, 1, 5.4-.35*i), (-.65-.12*i, 1, 5.4-.35*i), .04, INT, FE) for i in range(3)]
    clima(p, .9, 2.8, -.8)
for n, f in dict(pbalcone0=b0, pbalcone1=b1, pbalcone2=b2, pclima=b3, pnegozio=neg, ptetto=tet).items(): due(f)(n)
# moschea a cupola e minareto con il piombo al posto dei coppi
_m = _s[_s.index('def arco(p,'):_s.index("p = Pezzo('chiesa')")].replace('COP', 'LAS').replace("Pezzo('moschea_cupola')", "Pezzo('moschea_p')").replace("Pezzo('minareto')", "Pezzo('minareto_p')")
_m = '\n'.join(r for r in _m.split('\n') if "Pezzo('moschea')" not in r); exec(_m)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True, export_apply=False)
