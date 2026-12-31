// Passo 5: aggiunge ai kart l'attributo _BRACCIA (pesi di braccio, avambraccio, mano+volante) e le misure, senza toccare l'ordine dei vertici.
// 1) node tools/kart/braccia.mjs scarica <cartella> [id ...]   scrive i dati grezzi (<id>.pos .rif .idx, già in misure del kart)
// 2) python3 tools/blender/piloti/braccia.py <cartella> [id ...]   calcola <id>.arm
// 3) node tools/kart/braccia.mjs aggiungi <cartella> [id ...]   riscrive assets/04-game/karts/<id>.glb
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const [modo, D, ...l] = process.argv.slice(2), MIS = JSON.parse(fs.readFileSync('tools/blender/piloti/braccia.json', 'utf8')), r4 = v => +v.toFixed(4);
for (const id of l.length ? l : Object.keys(MIS)) {
  const F = `assets/04-game/karts/${id}.glb`, d = await io.read(F), n = d.getRoot().listNodes().find(x => x.getMesh()), P = n.getMesh().listPrimitives()[0];
  if (modo === 'scarica') {
    const t = n.getTranslation(), s = n.getScale(), g = (k, c, h) => { const a = P.getAttribute(k), o = new Float32Array(a.getCount() * c), e = []; for (let i = 0; i < a.getCount(); i++) { a.getElement(i, e); for (let j = 0; j < c; j++) o[i * c + j] = h ? e[j] * s[j] + t[j] : e[j]; } return o; };
    const w = (e, a) => fs.writeFileSync(`${D}/${id}.${e}`, Buffer.from(a.buffer)); w('pos', g('POSITION', 3, true)); w('rif', g('_RIF', 4)); w('idx', new Uint32Array(P.getIndices().getArray()));
  } else {
    const b = new Uint8Array(fs.readFileSync(`${D}/${id}.arm`)), m = MIS[id]; if (b.length !== P.getAttribute('POSITION').getCount() * 4) throw new Error(id + ': vertici diversi');
    P.setAttribute('_BRACCIA', d.createAccessor().setType('VEC4').setNormalized(true).setArray(b).setBuffer(d.getRoot().listBuffers()[0]));
    for (const x of d.getRoot().listAccessors()) if (x.listParents().every(q => q === d.getRoot())) x.dispose(); // la copia sostituita, altrimenti il file cresce a ogni passaggio
    // quanto la spalla segue il busto (media di _rif.z lì attorno)
    const po = P.getAttribute('POSITION'), rf = P.getAttribute('_RIF'), t = n.getTranslation(), s = n.getScale(), e3 = [], e4 = []; let z0 = 0, zn = 0;
    for (let i = 0; i < po.getCount(); i++) { po.getElement(i, e3); if (Math.hypot(...m.S.map((v, j) => v - e3[j] * s[j] - t[j])) < m.raggi[0] * 1.3) { rf.getElement(i, e4); if (e4[1] < .3) z0 += e4[2], zn++; } }
    const k = d.getRoot().listNodes().find(x => x.getName() === 'kart'), e = k.getExtras(), L = m.L || Object.fromEntries('SEW'.split('').map(q => [q, [-m[q][0], m[q][1], m[q][2]]])), q = o => ['S', 'E', 'W'].map(x => o[x].map(r4));
    k.setExtras({ ...e, vita: { ...e.vita, braccia: { lati: [q(m), q(L)], volante: m.volante.slice(0, 4).map(r4), giro: m.giro || .62, busto: r4(zn ? z0 / zn : .8) } } });
    d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
    const z = fs.statSync(F).size; await io.write(F, d); console.log(id, (z / 1024).toFixed(0), '->', (fs.statSync(F).size / 1024).toFixed(0), 'KB', 'busto', zn ? (z0 / zn).toFixed(2) : '-');
  }
}
