// Riduce i triangoli di un GLB (meshoptimizer). uso: node tools/kart/simplify.mjs <in.glb> <out.glb> <triangoli>
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, dedup } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';
await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const [a, b, tris] = process.argv.slice(2);
const doc = await io.read(a);
const n0 = doc.getRoot().listMeshes()[0].listPrimitives()[0].getIndices().getCount() / 3;
await doc.transform(dedup(), weld(), simplify({ simplifier: MeshoptSimplifier, ratio: +tris / n0, error: 0.002, lockBorder: false }));
const n1 = doc.getRoot().listMeshes()[0].listPrimitives()[0].getIndices().getCount() / 3;
await io.write(b, doc); console.log(n0, '→', n1);
