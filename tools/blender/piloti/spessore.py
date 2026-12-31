#!/usr/bin/env python3
"""Quanto è sottile il pilota in ogni punto (passo 7, luce sotto pelle): da ogni vertice partono raggi verso l'interno; dove escono subito
(orecchie, dita, naso, orli, mantelli, vele) il valore è alto. Finisce nel quarto canale di _braccia (tools/kart/braccia.mjs aggiungi).
uso: spessore.py <cartella dei dati grezzi di tools/kart/braccia.mjs> [id ...]  ->  riscrive il 4° byte di <id>.arm. Serve: pip install embreex numpy scipy"""
import numpy as np, sys, os
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from scipy.sparse import coo_matrix, diags
D = sys.argv[1]; ids = sys.argv[2:] or sorted(f[:-4] for f in os.listdir(D) if f.endswith('.pos'))
LUCE = .055  # spessore (unità del kart) a cui passa 1/e della luce
def cono(n):
    a = np.where(np.abs(n[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]); t = np.cross(n, a); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(n, t)
    yield n
    for r, k in ((.35, 5), (.75, 6)):
        for i in range(k): q = 2 * np.pi * (i + r) / k; v = n + r * (np.cos(q) * t + np.sin(q) * b); yield v / np.linalg.norm(v, axis=1)[:, None]
for id in ids:
    p = np.fromfile(f'{D}/{id}.pos', 'f4').reshape(-1, 3); ix = np.fromfile(f'{D}/{id}.idx', 'u4').reshape(-1, 3)
    K, inv = np.unique(np.round(p, 5), axis=0, return_inverse=True); inv = inv.ravel(); e = inv[ix]; e = e[(e[:, 0] != e[:, 1]) & (e[:, 1] != e[:, 2]) & (e[:, 0] != e[:, 2])]; K = K.astype('f4'); N = len(K)
    fn = np.cross(K[e[:, 1]] - K[e[:, 0]], K[e[:, 2]] - K[e[:, 0]]); n = np.zeros((N, 3)); [np.add.at(n, e[:, i], fn) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; n[np.abs(n).sum(1) < .5] = [0, 1, 0]
    sc = rs.EmbreeScene(); TriangleMesh(sc, K[e].astype('f4')); T = np.zeros(N); c = 0
    for v in cono(-n):
        d = sc.run((K - n * 1.5e-3).astype('f4'), v.astype('f4'), query='DISTANCE'); T += np.exp(-np.minimum(d, 9) / LUCE); c += 1
    T /= c
    i = np.r_[e[:, 0], e[:, 1], e[:, 2], e[:, 1], e[:, 2], e[:, 0]]; j = np.r_[e[:, 1], e[:, 2], e[:, 0], e[:, 0], e[:, 1], e[:, 2]]
    A = coo_matrix((np.ones(len(i)), (i, j)), shape=(N, N)).tocsr(); A.data[:] = 1; A = diags(1 / np.maximum(1, np.asarray(A.sum(1)).ravel())) @ A
    for _ in range(3): T = .4 * T + .6 * (A @ T)
    a = np.fromfile(f'{D}/{id}.arm', 'u1').reshape(-1, 4); a[:, 3] = np.round(np.clip(T, 0, 1)[inv] * 31).astype("u1") * 8; a.tofile(f'{D}/{id}.arm')
    r = np.fromfile(f'{D}/{id}.rif', 'f4').reshape(-1, 4); h = r[:, 1] > .7; print(id, N, 'testa', np.round(np.percentile(T[inv][h], [10, 50, 90, 99]), 2), 'vento', np.round(np.percentile(T[inv][r[:, 3] > .4], [10, 50, 90]), 2) if (r[:, 3] > .4).any() else '-', flush=True)
