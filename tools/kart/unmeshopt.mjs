// Toglie la compressione meshopt da un kart del gioco, così Blender lo apre (per misurarlo con meshy2kart/measure.py).
// uso: node tools/kart/unmeshopt.mjs <kart.glb> <out.glb>   (dalla cartella del repository)
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const [i, o] = process.argv.slice(2);
const d = await io.read(i);
for (const e of d.getRoot().listExtensionsUsed()) if (e.extensionName === 'EXT_meshopt_compression') e.dispose();
await io.write(o, d); console.log('ok', o);
