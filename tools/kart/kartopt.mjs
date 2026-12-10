// Alleggerisce un kart .glb già pronto senza toccare nodi e nomi: meno triangoli (cuciture UV rispettate), normal map più piccola.
// uso: node tools/kartopt.mjs in.glb out.glb [--tris 24000] [--ntex 512] [--tex 1024] [--q 82]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { dequantize, reorder, quantize, meshopt, prune, textureCompress } from '@gltf-transform/functions';
import { MeshoptSimplifier, MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
const a = process.argv.slice(2), opt = (k, d) => { const i = a.indexOf('--' + k); return i >= 0 ? +a[i + 1] : d; };
const [inp, out] = a, TRIS = opt('tris', 24000), NTEX = opt('ntex', 512), TEX = opt('tex', 1024), Q = opt('q', 82);
await Promise.all([MeshoptSimplifier.ready, MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(inp), root = doc.getRoot();
await doc.transform(dequantize());
const prims = root.listMeshes().flatMap((m) => m.listPrimitives());
const cur = prims.reduce((s, p) => s + (p.getIndices() ? p.getIndices().getCount() / 3 : 0), 0);
for (const p of prims) {
  const I = p.getIndices(), P = p.getAttribute('POSITION'), T = p.getAttribute('TEXCOORD_0'), N = p.getAttribute('NORMAL'); if (!I || cur <= TRIS) continue;
  const n = P.getCount(), pos = new Float32Array(n * 3), att = new Float32Array(n * 5), v = [];
  for (let i = 0; i < n; i++) { P.getElement(i, v); pos.set(v, i * 3); if (T) { T.getElement(i, v); att[i * 5] = v[0]; att[i * 5 + 1] = v[1]; } if (N) { N.getElement(i, v); att.set(v, i * 5 + 2); } }
  const idx = new Uint32Array(I.getArray()), target = Math.floor(TRIS * (idx.length / 3) / cur) * 3;
  I.setArray(MeshoptSimplifier.simplifyWithAttributes(idx, pos, 3, att, 5, [3, 3, 0.5, 0.5, 0.5], null, target, 0.05, ['Permissive'])[0]);
}
await doc.transform(prune());
const normals = new Set(root.listMaterials().map((m) => m.getNormalTexture()).filter(Boolean));
for (const t of root.listTextures()) {
  const isN = normals.has(t), size = isN ? NTEX : TEX, img = t.getImage(); if (!img) continue;
  if (!isN && t.getMimeType() === 'image/webp' && TEX >= 1024) continue; // colore: si tiene l'originale
  const buf = await sharp(Buffer.from(img)).resize(size, size, { fit: 'inside', withoutEnlargement: true }).webp({ quality: isN ? 78 : Q, effort: 6 }).toBuffer();
  t.setImage(new Uint8Array(buf)).setMimeType('image/webp');
}
doc.createExtension(EXTTextureWebP).setRequired(true);
await doc.transform(reorder({ encoder: MeshoptEncoder }), quantize(), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
await io.write(out, doc);
const t2 = root.listMeshes().flatMap((m) => m.listPrimitives()).reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
const fs = await import('node:fs'); console.log(out.split('/').pop(), cur, '→', t2, 'tri', Math.round(fs.statSync(inp).size / 1024), '→', Math.round(fs.statSync(out).size / 1024), 'KB');
