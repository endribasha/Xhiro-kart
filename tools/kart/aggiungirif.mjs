// Aggiunge a un kart del gioco il attributo _RIF (e la texture) calcolato da tools/blender/piloti/rifinisci.py, senza toccare l'ordine dei vertici
// (per Genti: le sue correzioni della testa sono legate al numero dei vertici).
// uso: node tools/kart/aggiungirif.mjs <kart.glb> <rifinito.glb> <out.glb>
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const [a, b, o] = process.argv.slice(2), d = await io.read(a), e = await io.read(b), P = x => x.getRoot().listMeshes()[0].listPrimitives()[0];
const r = P(e).getAttribute('_RIF'), n = P(d).getAttribute('POSITION').getCount();
if (r.getCount() !== n) throw new Error(`vertici diversi: ${r.getCount()} e ${n}`);
P(d).setAttribute('_RIF', d.createAccessor().setType('VEC4').setNormalized(true).setArray(new Uint8Array(r.getArray())).setBuffer(d.getRoot().listBuffers()[0]));
const k = d.getRoot().listNodes().find(x => x.getName() === 'kart'); k.setExtras({ ...k.getExtras(), vita: JSON.parse(fs.readFileSync(b.replace(/glb$/, 'json'), 'utf8')).extras.vita });
// colori ritoccati (se piloti.json li chiede)
const ti = P(e).getMaterial().getBaseColorTexture(), t0 = P(d).getMaterial().getBaseColorTexture(); t0.setImage(ti.getImage()).setMimeType(ti.getMimeType());
d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(o, d); console.log(o, (fs.statSync(o).size / 1024).toFixed(0), 'KB');
