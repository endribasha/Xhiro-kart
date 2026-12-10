// Aggiunge al kart Hija una sagoma grigia seduta al volante (testa, busto, braccia, gambe).
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dequantize, reorder, quantize, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const [inp, out] = process.argv.slice(2);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const limb = (a, b, r) => { // capsula da a a b
  const len = a.distanceTo(b), g = new THREE.CapsuleGeometry(r, len, 4, 10);
  const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize());
  g.applyQuaternion(q); const m = a.clone().add(b).multiplyScalar(0.5); g.translate(m.x, m.y, m.z); return g;
};
const ball = (c, r, sx = 1, sy = 1, sz = 1) => { const g = new THREE.SphereGeometry(r, 16, 12); g.scale(sx, sy, sz); g.translate(c.x, c.y, c.z); return g; };
const hip = V(0, 0.7, -0.32), sh = V(0, 1.1, -0.38);
const parts = [
  limb(hip, sh, 0.13),                                   // busto
  ball(V(0, 0.98, -0.36), 0.15, 1.15, 1.1, 0.85),        // petto
  limb(V(0, 1.14, -0.37), V(0, 1.22, -0.36), 0.05),      // collo
  ball(V(0, 1.33, -0.34), 0.115, 0.95, 1.08, 1),         // testa
];
for (const s of [-1, 1]) {
  const S = V(s * 0.17, 1.08, -0.37), E = V(s * 0.2, 0.92, -0.1), H = V(s * 0.13, 0.98, 0.2);
  parts.push(limb(S, E, 0.045), limb(E, H, 0.04), ball(H, 0.05));            // braccia e mani sul volante
  const K = V(s * 0.11, 0.86, 0.12), F = V(s * 0.11, 0.52, 0.34);
  parts.push(limb(V(s * 0.09, 0.68, -0.3), K, 0.065), limb(K, F, 0.05), ball(F.clone().add(V(0, -0.02, 0.05)), 0.055, 1, 0.7, 1.6)); // gambe e piedi
}
const G = mergeGeometries(parts);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(inp), root = doc.getRoot(); await doc.transform(dequantize());
const buf = root.listBuffers()[0], n = G.attributes.position.count;
const idx = new Uint32Array(G.index.array);
const mat = doc.createMaterial('ombra').setBaseColorFactor([0.3, 0.32, 0.37, 1]).setMetallicFactor(0).setRoughnessFactor(0.9);
const prim = doc.createPrimitive().setMaterial(mat)
  .setAttribute('POSITION', doc.createAccessor().setType('VEC3').setArray(new Float32Array(G.attributes.position.array)).setBuffer(buf))
  .setAttribute('NORMAL', doc.createAccessor().setType('VEC3').setArray(new Float32Array(G.attributes.normal.array)).setBuffer(buf))
  .setAttribute('_MOTION', doc.createAccessor().setType('VEC4').setArray(new Uint8Array(n * 4)).setNormalized(true).setBuffer(buf))
  .setIndices(doc.createAccessor().setType('SCALAR').setArray(idx).setBuffer(buf));
const kart = root.listNodes().find((x) => x.getName() === 'kart');
kart.addChild(doc.createNode('ombra').setMesh(doc.createMesh('ombra').addPrimitive(prim)));
const ex = kart.getExtras(); ex.h = Math.max(ex.h, 1.45); kart.setExtras(ex);
await doc.transform(reorder({ encoder: MeshoptEncoder }), quantize(), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
await io.write(out, doc);
console.log('sagoma aggiunta', idx.length / 3, 'triangoli');
