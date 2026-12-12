// Semplifica i modelli di byrek e qeleshe in pista (meshoptimizer, solo gli indici: vertici e texture uguali).
// uso: node tools/kart/pickups.mjs assets/04-game/other <cartella uscita>   poi copia f.bin e f-2.bin in assets/04-game/other
import { MeshoptSimplifier } from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptSimplifier.ready;
const dir = process.argv[2], out = process.argv[3];
for (const [suf, target] of [['', 420], ['-2', 480]]) {
  const p = new Int16Array(fs.readFileSync(`${dir}/p${suf}.bin`).buffer.slice(0));
  const uvr = new Uint16Array(fs.readFileSync(`${dir}/uv${suf}.bin`).buffer.slice(0));
  const f = new Uint16Array(fs.readFileSync(`${dir}/f${suf}.bin`).buffer.slice(0));
  const n = p.length / 3, pos = new Float32Array(n * 3);
  for (let i = 0; i < p.length; i++) pos[i] = p[i] / 18000;
  const attr = new Float32Array(n * 2);
  for (let i = 0; i < uvr.length; i++) attr[i] = uvr[i] / 65535;
  const idx = new Uint32Array(f);
  const [res, err] = MeshoptSimplifier.simplifyWithAttributes(idx, pos, 3, attr, 2, [0.5, 0.5], null, target * 3, 0.02, []);
  const o = new Uint16Array(res);
  fs.writeFileSync(`${out}/f${suf}.bin`, Buffer.from(o.buffer));
  let mn = [9, 9, 9], mx = [-9, -9, -9];
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], pos[i * 3 + k]); mx[k] = Math.max(mx[k], pos[i * 3 + k]); }
  console.log(suf || '(qeleshe)', 'triangoli', f.length / 3, '→', o.length / 3, 'errore', err.toFixed(4), 'misura', mx.map((v, k) => (v - mn[k]).toFixed(2)).join('×'));
}
