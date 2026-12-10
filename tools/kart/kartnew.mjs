// Kart Meshy grezzo → kart pronto per il gioco (formato della v16 dell'utente):
//   nodo "holder" → nodo "kart" (extras: len, h, w, motion.wheels) → mesh con attributo _MOTION (ruote che girano e sterzano).
// Il modello deve avere Y in alto e il muso verso +Z (è così per i kart Meshy multi-view).
// uso: node tools/kartnew.mjs <in.glb> <out.glb> [--tris 28000] [--tex 1024] [--ntex 512] [--len 1.9] [--debug]
import { NodeIO, Document } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { dequantize, flatten, clearNodeTransform, weld, prune, reorder, quantize, meshopt, dedup } from '@gltf-transform/functions';
import { MeshoptSimplifier, MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'node:fs';

const a = process.argv.slice(2), opt = (k, d) => { const i = a.indexOf('--' + k); return i >= 0 ? +a[i + 1] : d; };
const PERM = !a.includes('--noperm'), ERRS = opt('err', 0.1), FLAGS = PERM ? ['Permissive', 'Prune'] : ['Prune'];
const [inp, out] = a, TRIS = opt('tris', 28000), TEX = opt('tex', 1024), NTEX = opt('ntex', 512), LEN = opt('len', 1.9), DEBUG = a.includes('--debug');
await Promise.all([MeshoptSimplifier.ready, MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(inp), root = doc.getRoot();
await doc.transform(dequantize(), flatten(), dedup());
for (const n of root.listNodes()) if (n.getMesh()) clearNodeTransform(n);
await doc.transform(weld(), prune());

// rotazione attorno a Y (gradi) per i modelli che non guardano verso +Z
const ROTY = opt('roty', 0) * Math.PI / 180;
if (ROTY) { const c = Math.cos(ROTY), sn = Math.sin(ROTY), done = new Set();
  for (const p of root.listMeshes().flatMap((m) => m.listPrimitives())) for (const k of ['POSITION', 'NORMAL']) { const A = p.getAttribute(k); if (!A || done.has(A)) continue; done.add(A);
    const v = []; for (let i = 0; i < A.getCount(); i++) { A.getElement(i, v); A.setElement(i, [v[0] * c + v[2] * sn, v[1], -v[0] * sn + v[2] * c]); } } }
// 1) meno triangoli, rispettando le cuciture delle texture
const prims = root.listMeshes().flatMap((m) => m.listPrimitives());
for (const p of prims) if (!p.getIndices()) { const n = p.getAttribute('POSITION').getCount(), ix = new Uint32Array(n); for (let i = 0; i < n; i++) ix[i] = i; p.setIndices(doc.createAccessor().setArray(ix).setType('SCALAR').setBuffer(root.listBuffers()[0])); }
const cur = prims.reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
for (const p of prims) {
  const I = p.getIndices(), P = p.getAttribute('POSITION'), T = p.getAttribute('TEXCOORD_0'), N = p.getAttribute('NORMAL');
  if (cur <= TRIS) break;
  const n = P.getCount(), pos = new Float32Array(n * 3), att = new Float32Array(n * 5), v = [];
  for (let i = 0; i < n; i++) { P.getElement(i, v); pos.set(v, i * 3); if (T) { T.getElement(i, v); att[i * 5] = v[0]; att[i * 5 + 1] = v[1]; } if (N) { N.getElement(i, v); att.set(v, i * 5 + 2); } }
  const idx = new Uint32Array(I.getArray()), target = Math.floor(TRIS * (idx.length / 3) / cur) * 3;
  I.setArray(MeshoptSimplifier.simplifyWithAttributes(idx, pos, 3, att, 5, [2.5, 2.5, 0.4, 0.4, 0.4], null, target, ERRS, FLAGS)[0]);
}
await doc.transform(prune());

// 2) a terra, centrato, lunghezza LEN lungo Z
let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
const seen = new Set();
for (const p of root.listMeshes().flatMap((m) => m.listPrimitives())) {
  const P = p.getAttribute('POSITION'), v = [];
  for (let i = 0; i < P.getCount(); i++) { P.getElement(i, v); for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], v[k]); mx[k] = Math.max(mx[k], v[k]); } }
}
const S = LEN / (mx[2] - mn[2]), cx = (mn[0] + mx[0]) / 2, cz = (mn[2] + mx[2]) / 2;
for (const p of root.listMeshes().flatMap((m) => m.listPrimitives())) {
  const P = p.getAttribute('POSITION'); if (seen.has(P)) continue; seen.add(P);
  const v = [];
  for (let i = 0; i < P.getCount(); i++) { P.getElement(i, v); P.setElement(i, [(v[0] - cx) * S, (v[1] - mn[1]) * S, (v[2] - cz) * S]); }
}
const W = (mx[0] - mn[0]) * S, H = (mx[1] - mn[1]) * S;

// 3) ruote: per ogni angolo la faccia esterna del pneumatico dà centro e raggio
const all = [];
for (const p of root.listMeshes().flatMap((m) => m.listPrimitives())) { const P = p.getAttribute('POSITION'), v = []; for (let i = 0; i < P.getCount(); i++) { P.getElement(i, v); all.push([v[0], v[1], v[2]]); } }
const wheels = [];
for (const [sx, sz] of [[1, 1], [-1, 1], [-1, -1], [1, -1]]) {
  // impronta a terra del pneumatico: i vertici più bassi in quell'angolo
  const G = all.filter((q) => sx * q[0] > W * 0.12 && sz * q[2] > LEN * 0.05 && q[1] < 0.03);
  if (G.length < 4) continue;
  let x0 = 1e9, x1 = -1e9, zs = 0;
  for (const q of G) { x0 = Math.min(x0, sx * q[0]); x1 = Math.max(x1, sx * q[0]); zs += q[2]; }
  x0 = Math.max(x0, x1 - 0.2);                               // un pneumatico non è più largo di così
  let zc = zs / G.length;
  // raggio dalla corda: a un'altezza h dal suolo il pneumatico è largo 2c → r = (c² + h²) / 2h
  const band = all.filter((q) => sx * q[0] >= x0 - 0.01 && sx * q[0] <= x1 + 0.01 && Math.abs(q[2] - zc) < 0.45);
  const rs = [];
  for (const h of [0.06, 0.09, 0.12]) {
    const B = band.filter((q) => q[1] < h); if (B.length < 3) continue;
    let z0 = 1e9, z1 = -1e9; for (const q of B) { z0 = Math.min(z0, q[2]); z1 = Math.max(z1, q[2]); }
    const c = (z1 - z0) / 2; rs.push((c * c + h * h) / (2 * h)); if (h === 0.09) zc = (z0 + z1) / 2;
  }
  rs.sort((u, w) => u - w);
  let rc = rs.length ? rs[Math.floor(rs.length / 2)] : 0.2;
  // controllo dall'alto: sulla faccia esterna del pneumatico, sopra il centro, il punto più alto è a 2r
  const F = all.filter((q) => sx * q[0] > x1 - 0.025 && Math.abs(q[2] - zc) < 0.035 && q[1] < 0.8);
  if (F.length > 3) { let yt = 0; for (const q of F) yt = Math.max(yt, q[1]); rc = Math.min(rc, yt / 2); }
  const r = Math.max(0.12, Math.min(0.36, rc));
  const hx = Math.max(0.06, x1 - x0);
  wheels.push({ x: +(sx * (x0 + x1) / 2).toFixed(4), z: +zc.toFixed(4), r: +r.toFixed(4), cy: +r.toFixed(4), front: zc > 0, _xo: sx * (x1 + 0.012), _hx: hx + 0.024, _sx: sx });
}

// 4) attributo _MOTION: tipo 3 (ruota) e indice della ruota
let marked = 0;
for (const p of root.listMeshes().flatMap((m) => m.listPrimitives())) {
  const P = p.getAttribute('POSITION'), n = P.getCount(), M = new Uint8Array(n * 4), v = [];
  for (let i = 0; i < n; i++) {
    P.getElement(i, v);
    wheels.forEach((w, k) => {
      const inX = w._sx * v[0] <= w._sx * w._xo + 0.02 && w._sx * v[0] >= w._sx * w._xo - w._hx - 0.015;
      if (inX && Math.hypot(v[1] - w.cy, v[2] - w.z) < w.r * 1.0) { M[i * 4] = 3; M[i * 4 + 3] = k * 64; marked++; }
    });
  }
  const acc = doc.createAccessor().setType('VEC4').setArray(M).setNormalized(true).setBuffer(root.listBuffers()[0]);
  p.setAttribute('_MOTION', acc);
  if (DEBUG) { // colore rosso sulle ruote per controllarle
    const col = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const w = M[i * 4] === 3; col.set(w ? [1, 0.1, 0.1, 1] : [1, 1, 1, 1], i * 4); }
    p.setAttribute('COLOR_0', doc.createAccessor().setType('VEC4').setArray(col).setBuffer(root.listBuffers()[0]));
  }
}

// modello senza materiale (es. Meshy "generate"): grigio pietra, opaco
const GREY = a.includes('--grey');
for (const p of root.listMeshes().flatMap((m) => m.listPrimitives())) if (!p.getMaterial() || GREY) {
  p.setMaterial(doc.createMaterial('hija').setBaseColorFactor([0.56, 0.58, 0.62, 1]).setMetallicFactor(0).setRoughnessFactor(0.75));
}
// 5) texture: colore TEX px, normal map NTEX px, il resto via
for (const m of root.listMaterials()) { m.setMetallicRoughnessTexture(null).setOcclusionTexture(null).setEmissiveTexture(null); m.setMetallicFactor(0).setRoughnessFactor(0.85); }
await doc.transform(prune());
const normals = new Set(root.listMaterials().map((m) => m.getNormalTexture()).filter(Boolean));
for (const t of root.listTextures()) {
  const isN = normals.has(t), size = isN ? NTEX : TEX, img = t.getImage(); if (!img) continue;
  const buf = await sharp(Buffer.from(img)).resize(size, size, { fit: 'inside', withoutEnlargement: true }).webp({ quality: isN ? 75 : 80, effort: 6 }).toBuffer();
  t.setImage(new Uint8Array(buf)).setMimeType('image/webp');
}
doc.createExtension(EXTTextureWebP).setRequired(true);

// 6) gerarchia holder → kart → mesh, con i dati per il gioco
const scene = root.listScenes()[0];
const meshNodes = root.listNodes().filter((n) => n.getMesh());
for (const c of scene.listChildren()) scene.removeChild(c);
const kart = doc.createNode('kart').setExtras({ len: LEN, h: +H.toFixed(4), w: +W.toFixed(4), wheels: [], textured: true, scan: false,
  motion: { wheels: wheels.map(({ x, z, r, cy, front }) => ({ x, z, r, cy, front })) } });
const holder = doc.createNode('holder').addChild(kart);
for (const n of meshNodes) { const pa = n.getParentNode(); if (pa) pa.removeChild(n); kart.addChild(n); }
scene.addChild(holder);
await doc.transform(prune({ keepLeaves: true }), reorder({ encoder: MeshoptEncoder }), quantize(), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
await io.write(out, doc);
const tris = root.listMeshes().flatMap((m) => m.listPrimitives()).reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
console.log(out.split('/').pop(), Math.round(cur), '→', tris, 'tri', Math.round(fs.statSync(out).size / 1024) + ' KB', 'L×W×H', LEN, W.toFixed(2), H.toFixed(2), 'ruote', wheels.length, wheels.map((w) => `${w.front ? 'A' : 'P'}(${w.x},${w.z}) r${w.r} hx${w._hx.toFixed(2)}`).join(' '), 'vertici ruota', marked);
