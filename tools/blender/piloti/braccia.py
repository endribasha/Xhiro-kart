#!/usr/bin/env python3
"""Pesi di braccia e volante per la cinematica inversa (passo 5). I kart sono un pezzo solo, senza scheletro: qui ogni vertice
riceve quanto segue braccio (r), avambraccio (g), mano+volante (b), da braccia.json (spalla S, gomito E, polso W, mano H del lato +x,
"L" se il lato -x non è speculare; volante = centro x,y,z, inclinazione, raggio, spessore; raggi di braccio, avambraccio, mano;
"giu" = sotto questa altezza il volante non prende niente, "gambe" = idem per le braccia, "fuori" = oltre questa larghezza c'è il kart, "giro" = angolo massimo).
uso: braccia.py <cartella dei dati grezzi di tools/kart/braccia.mjs> [id ...]  ->  <id>.arm (uint8 x4)"""
import numpy as np, json, os, sys
from scipy.sparse import coo_matrix, diags
QUI = os.path.dirname(os.path.abspath(__file__)); MIS = json.load(open(QUI + '/braccia.json'))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def lati(m):
    d = {k: np.array(m[k], float) for k in 'SEWH'}; s = {k: v * [-1, 1, 1] for k, v in d.items()}
    if 'L' in m: s = {k: np.array(m['L'][k], float) for k in 'SEWH'}
    return d, s
def seg(p, a, b):
    v = b - a; t = np.clip(((p - a) @ v) / (v @ v), 0, 1); return np.linalg.norm(p - a - t[:, None] * v, axis=1), ((p - a) @ v) / np.sqrt(v @ v)
def pesi(p, rif, ix, m):
    ru, rf, rh = m['raggi']; n = len(p); U = np.zeros(n); F = np.zeros(n); H = np.zeros(n)
    for k, b in enumerate(lati(m)):
        S, E, W, M = (b[c] for c in 'SEWH'); L1 = np.linalg.norm(E - S); L2 = np.linalg.norm(W - E)
        dn = (M - W) / np.linalg.norm(M - W); du, tu = seg(p, S, E); df, tf = seg(p, E, W); dh, th = seg(p, W, M + dn * rh * .3)
        a = np.c_[du / ru, df / rf, dh / rh]; dm = a.min(1); arm = 1 - ss(1.1, 1.55, dm)
        # lungo il braccio: spalla (sfuma nel busto), gomito, polso
        q = a.argmin(1); e1 = .3 * min(L1, L2); s = np.where(q == 0, tu - L1, np.where(q == 1, tf, L2 + np.maximum(th, 0)))
        g = ss(-e1, e1, s); w = ss(L2 - .35 * rh, L2 + .35 * rh, s); u0 = ss(-L1, -L1 * .45, s)
        lato = ss(-.02, .02, p[:, 0] * (1 if k == 0 else -1) + .03); arm = arm * lato
        if 'gambe' in m: arm = arm * ss(m['gambe'] - .03, m['gambe'] + .03, p[:, 1])
        if 'fuori' in m: arm = arm * (1 - ss(m['fuori'], m['fuori'] + .03, np.abs(p[:, 0])))
        U = np.maximum(U, arm * u0 * (1 - g)); F = np.maximum(F, arm * g * (1 - w)); H = np.maximum(H, arm * w)
    cx, cy, cz, t, R, r = m['volante']; u = np.array([0, np.cos(t), np.sin(t)]); a = np.array([0, -np.sin(t), np.cos(t)]); d = p - [cx, cy, cz]
    ax, ra = np.abs(d @ a), np.hypot(d[:, 0], d @ u)
    V = (1 - ss(r * 1.25, r * 2.4, ax)) * (1 - ss(R + r * 1.3, R + r * 2.8, ra))
    if 'giu' in m: V *= ss(m['giu'] - .03, m['giu'] + .03, p[:, 1])
    H = np.maximum(H, V); k = np.maximum(1, U + F + H); s = 1 - H; f = np.maximum(U + F, 1e-9); g = np.minimum(1, s / f); U, F = U * g, F * g
    X = np.c_[U, F, H] * (1 - np.clip(rif[:, 1] * 2, 0, 1))[:, None]
    # liscia lungo la superficie: niente strappi dove mani e volante toccano gambe e cruscotto
    K, inv = np.unique(np.round(p, 5), axis=0, return_inverse=True); inv = inv.ravel(); e = inv[ix]; N = len(K)
    i = np.r_[e[:, 0], e[:, 1], e[:, 2], e[:, 1], e[:, 2], e[:, 0]]; j = np.r_[e[:, 1], e[:, 2], e[:, 0], e[:, 0], e[:, 1], e[:, 2]]
    A = coo_matrix((np.ones(len(i)), (i, j)), shape=(N, N)).tocsr(); A.data[:] = 1; A = diags(1 / np.maximum(1, np.asarray(A.sum(1)).ravel())) @ A
    Y = np.zeros((N, 3)); Y[inv] = X
    for _ in range(3): Y = .5 * Y + .5 * (A @ Y)
    return Y[inv]
if __name__ == '__main__':
    D = sys.argv[1]
    for i in sys.argv[2:] or MIS:
        p = np.fromfile(f'{D}/{i}.pos', '<f4').reshape(-1, 3).astype(float); rif = np.fromfile(f'{D}/{i}.rif', '<f4').reshape(-1, 4); ix = np.fromfile(f'{D}/{i}.idx', '<u4').reshape(-1, 3).astype(int)
        X = pesi(p, rif, ix, MIS[i]); np.c_[np.round(X * 255), np.zeros(len(X))].astype('u1').tofile(f'{D}/{i}.arm'); print(i, 'braccio %d avambraccio %d mani+volante %d' % tuple((X > .5).sum(0)))
