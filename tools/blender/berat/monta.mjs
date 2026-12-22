// Unisce i GLB di Blender, li comprime e li scrive in assets/04-game/berat/. Uso (dalla radice del repository): node tools/blender/berat/monta.mjs <cartella di lavoro>
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { mergeDocuments, unpartition, weld, reorder, quantize, meshopt, prune } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs';
const W = process.argv[2], O = 'assets/04-game/berat'; fs.mkdirSync(O, { recursive: true }); await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const d = await io.read(W + '/berat-grezzo.glb'), t = await io.read(W + '/tomorr.glb'); mergeDocuments(d, t); const r = d.getRoot(), [a, b] = r.listScenes(); for (const n of b.listChildren()) a.addChild(n); b.dispose(); r.setDefaultScene(a);
const PASSI = () => [unpartition(), prune({ keepAttributes: true, keepExtras: true }), weld(), reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: 14, quantizeTexcoord: 12, quantizeColor: 8, quantizeNormal: 8 }), meshopt({ encoder: MeshoptEncoder, level: 'medium' })];
await d.transform(...PASSI());
await io.write(O + '/berat.glb', d);
if (fs.existsSync(W + '/gjirokaster-grezzo.glb')) {   // Argirocastro: solo modelli, usa gli stessi materiali
  const g = await io.read(W + '/gjirokaster-grezzo.glb'); await g.transform(...PASSI()); fs.mkdirSync('assets/04-game/gjirokaster', { recursive: true }); await io.write('assets/04-game/gjirokaster/gjirokaster.glb', g);
  console.log('gjirokaster.glb', Math.round(fs.statSync('assets/04-game/gjirokaster/gjirokaster.glb').size / 1024) + ' KB');
}
if (fs.existsSync(W + '/alberi-grezzo.glb')) {   // alberi comuni a tutte le altre città
  const g = await io.read(W + '/alberi-grezzo.glb'); await g.transform(...PASSI()); fs.mkdirSync('assets/04-game/alberi', { recursive: true }); await io.write('assets/04-game/alberi/alberi.glb', g);
  console.log('alberi.glb', Math.round(fs.statSync('assets/04-game/alberi/alberi.glb').size / 1024) + ' KB');
}
if (fs.existsSync(W + '/palazzi-grezzo.glb')) {   // palazzi balconi, negozi, tetti, moschea di piombo
  const g = await io.read(W + '/palazzi-grezzo.glb'); await g.transform(...PASSI()); fs.mkdirSync('assets/04-game/palazzi', { recursive: true }); await io.write('assets/04-game/palazzi/palazzi.glb', g);
  console.log('palazzi.glb', Math.round(fs.statSync('assets/04-game/palazzi/palazzi.glb').size / 1024) + ' KB');
}
const strip = async (l, f, q) => sharp({ create: { width: 512, height: 512 * l.length, channels: 3, background: '#000' } }).composite(l.map((n, i) => ({ input: `${W}/tex/${n}.png`, left: 0, top: 512 * i }))).removeAlpha().webp({ quality: q, effort: 6 }).toFile(`${O}/${f}.webp`);
const L = ['pietra', 'coppi', 'legno', 'ciottoli', 'intonaco', 'lastre']; await strip(L, 'materiali', 80); await strip(L.map((n) => n + '-n'), 'rilievo', 78);
await sharp(`${W}/tex/finestre.png`).removeAlpha().webp({ quality: 82 }).toFile(O + '/finestre.webp'); await sharp(`${W}/tex/foglie.png`).webp({ quality: 80, alphaQuality: 80 }).toFile(O + '/foglie.webp'); await sharp(`${W}/tomorr.png`).webp({ quality: 80 }).toFile(O + '/tomorr.webp');
for (const f of fs.readdirSync(O)) console.log(f, Math.round(fs.statSync(O + '/' + f).size / 1024) + ' KB');
