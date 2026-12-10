// Alleggerisce i kart 3D con texture già importati (assets/glbkarts/*.glb) per il telefono:
// texture WebP al lato indicato, geometria quantizzata e compressa con meshopt (three.js: MeshoptDecoder).
// uso: node tools/glbslim.mjs [--tex 1024] [--q 82] [id ...]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { reorder, quantize, meshopt, textureCompress, prune } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'node:fs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? +args[i + 1] : d; };
const TEX = opt('tex', 1024), Q = opt('q', 82);
const ids = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const list = ids.length ? ids : fs.readdirSync('assets/glbkarts').filter((f) => f.endsWith('.glb')).map((f) => f.slice(0, -4));
for (const id of list) {
  const p = `assets/glbkarts/${id}.glb`, before = fs.statSync(p).size;
  const doc = await io.read(p);
  if (!doc.getRoot().listMaterials().some((m) => m.getBaseColorTexture())) { console.log(id, 'senza texture: saltato'); continue; }
  await doc.transform(
    textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [TEX, TEX], quality: Q }),
    reorder({ encoder: MeshoptEncoder }),
    quantize({ quantizePosition: 14, quantizeNormal: 10, quantizeTexcoord: 12 }),
    meshopt({ encoder: MeshoptEncoder, level: 'high' }),
    prune(),
  );
  await io.write(p, doc);
  console.log(`${id}: ${(before / 1024).toFixed(0)} → ${(fs.statSync(p).size / 1024).toFixed(0)} KB`);
}
