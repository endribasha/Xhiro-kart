"""Il monte Tomorr: massiccio lungo e innevato, scolpito con creste ed erosione dell'acqua, poi mesh Blender e texture dall'alto.
Uso: python tomorr.py <uscita.glb> <uscita-colore.png>. Assi: l'osservatore (la pista) guarda da -y; il gioco lo gira."""
import bpy, sys, math, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
OUT, TEX = sys.argv[-2:]; NX, NY = 288, 192; LX, LY = 3000., 2000.; rng = np.random.default_rng(12)
def rum(n, seme):
    g = np.random.default_rng(seme).random((n+3, int(n*1.5)+3)); y, x = np.mgrid[0:NY, 0:NX]; return map_coordinates(g, [y/NY*n+1, x/NX*n*1.5+1], order=3)
y, x = np.mgrid[0:NY, 0:NX]; X = (x/(NX-1)-.5)*LX; Y = (y/(NY-1)-.5)*LY
cr = 90*np.sin(X/430)+60*np.sin(X/190+1)                                  # linea di cresta sinuosa
prof = np.interp(X, [-1500, -1100, -780, -520, -300, -90, 60, 250, 430, 640, 900, 1200, 1500], [0, 130, 300, 430, 540, 610, 640, 600, 630, 540, 420, 200, 0])
d = np.abs(Y-cr)/(330+prof*.95); H = prof*np.clip(1-d, 0, 1)**1.12
for n, a, sm in ((6, .50, 1), (12, .26, 2), (24, .13, 3), (48, .06, 4)): H += (1-np.abs(2*rum(n, sm)-1)-.55)*a*H*.9
H = np.maximum(H, 0); 
for it in range(34):                                                       # l'acqua scende verso il vicino più basso e scava i valloni
    P = np.pad(H, 1, mode='edge'); viz = np.stack([P[1+a:NY+1+a, 1+b:NX+1+b]+(0) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))]); dist = np.array([1, 1, 1, 1, 1.414, 1.414, 1.414, 1.414])[:, None, None]; S = (H-viz)/dist; k = S.argmax(0); sl = S.max(0)
    off = np.array([-NX, NX, -1, 1, -NX-1, -NX+1, NX-1, NX+1]); dest = np.clip(np.arange(NX*NY)+off[k.ravel()], 0, NX*NY-1); A = np.ones(NX*NY); o = np.argsort(-H.ravel()); dl = dest.tolist(); al = A.tolist(); sr = (sl.ravel() > 0).tolist()
    for i in o.tolist():
        if sr[i]: al[dl[i]] += al[i]
    A = np.array(al).reshape(NY, NX); H = H-np.minimum(np.maximum(sl, 0)*.62, .115*A**.42*np.maximum(sl, 0)**.9); H = H*.94+gaussian_filter(H, .8)*.06
H = np.maximum(H, 0); H = 330*(1-np.exp(-H/210))+H*.42; H *= 560/H.max(); E = np.clip(np.minimum(np.minimum(X+LX/2, LX/2-X)/(620+500*(rum(9, 21)-.5)), np.minimum(Y+LY/2, LY/2-Y)/(420+300*(rum(14, 22)-.5))), 0, 1); H *= E*E*(3-2*E); H = np.maximum(0, H+(1-np.abs(2*rum(26, 23)-1)-.6)*70*np.clip(H/60, 0, 1))
# colore: 1024 × 683
Z = zoom(H, (683/NY, 1024/NX), order=3); gy, gx = np.gradient(Z, LY/683, LX/1024); sl = np.hypot(gx, gy); f = zoom(rum(40, 9), (683/NY, 1024/NX), order=3); g = zoom(rum(14, 8), (683/NY, 1024/NX), order=3); ss = lambda a, b, v: np.clip((v-a)/(b-a), 0, 1)**2*(3-2*np.clip((v-a)/(b-a), 0, 1))
c = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)])/255.; mix = lambda a, b, t: a*(1-t[..., None])+b*t[..., None]
bosco, prato, roccia, roccia2, neve, neveo = map(c, ('#4c6a46', '#7d8f55', '#8f88a0', '#a79fae', '#ffffff', '#dfe9f8'))
C = mix(bosco, prato, ss(.4, .65, g)*.9+0*Z); C = mix(C, mix(roccia, roccia2, f), ss(150, 250, Z+90*(f-.5)+110*(sl-.6))); 
con = Z-gaussian_filter(Z, 9); C *= (1+np.clip(con/26, -.30, .16))[..., None]
C = mix(C, mix(neveo, neve, ss(-8, 10, con)), ss(275, 335, Z+120*(g-.5)-130*(sl-.75)+np.clip(-con, -8, 14)*3)); C = mix(C, c('#a9bcd4'), .24*(1-ss(0, 520, Z))+.08)
Image.fromarray((np.clip(C, 0, 1)*255).astype('uint8')[::-1]).save(TEX)
bpy.ops.wm.read_factory_settings(use_empty=True); q = 2; Hs = gaussian_filter(H, .7)[::q, ::q]; h, w = Hs.shape
v = [((i*q/(NX-1)-.5)*LX, (j*q/(NY-1)-.5)*LY, float(Hs[j, i])) for j in range(h) for i in range(w)]; F = [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(h-1) for i in range(w-1) if max(Hs[j, i], Hs[j, i+1], Hs[j+1, i], Hs[j+1, i+1]) > 2 and (j*q/(NY-1)-.5)*LY < 330]
m = bpy.data.meshes.new('tomorr'); m.from_pydata(v, [], F); u = m.uv_layers.new(name='uv0')
for l in m.loops: p = v[l.vertex_index]; u.data[l.index].uv = (p[0]/LX+.5, p[1]/LY+.5)
m.polygons.foreach_set('use_smooth', [True]*len(m.polygons)); m.validate(); o = bpy.data.objects.new('tomorr', m); bpy.context.scene.collection.objects.link(o)
def fronte(x, z): i = int((x/LX+.5)*(NX-1)); j = next(j for j in range(NY) if H[j, i] > z); return [x, round((j/(NY-1)-.5)*LY, 1), z]
o['occhi'] = fronte(-55, 330)+fronte(175, 330)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_materials='NONE', export_yup=True); print('facce', len(F), list(o['occhi']))
