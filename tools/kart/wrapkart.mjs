// Da un GLB esportato da Blender (mesh già nel sistema del gioco: +Z avanti, +Y su, terra a 0, lungo 1,9)
// al kart del gioco: holder > kart (extras con misure e ruote) > mesh, texture WebP, geometria quantizzata e compressa.
// uso: node tools/kart/wrapkart.mjs <in.glb> <meta.json> <out.glb> [--q 80]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { textureCompress, quantize, meshopt, prune, dedup } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'node:fs';
const [inp, metaf, out] = process.argv.slice(2);
const qi = process.argv.indexOf('--q'), Q = qi > 0 ? +process.argv[qi + 1] : 80;
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(inp), root = doc.getRoot(), meta = JSON.parse(fs.readFileSync(metaf, 'utf8'));
const scene = root.getDefaultScene() || root.listScenes()[0];
const kart = doc.createNode('kart');
for (const c of scene.listChildren()) { scene.removeChild(c); kart.addChild(c); }
kart.setExtras(meta.extras);
const holder = doc.createNode('holder'); holder.addChild(kart); scene.addChild(holder);
for (const m of root.listMaterials()) { m.setDoubleSided(true).setMetallicFactor(0.3).setRoughnessFactor(1).setNormalTexture(null).setMetallicRoughnessTexture(null).setOcclusionTexture(null); }
for (const t of root.listTextures()) t.setName('');
// --texture-pronta: la texture è già quella del gioco, non si ricomprime
await doc.transform(
  dedup(), prune({ keepAttributes: true }),
  ...(process.argv.includes('--texture-pronta') ? [] : [textureCompress({ encoder: sharp, targetFormat: 'webp', quality: Q })]),
  quantize({ quantizePosition: 14, quantizeNormal: 10, quantizeTexcoord: 12 }),
  meshopt({ encoder: MeshoptEncoder, level: 'high' }),
  prune({ keepAttributes: true }),
);
await io.write(out, doc);
console.log(out, (fs.statSync(out).size / 1024).toFixed(0), 'KB');
