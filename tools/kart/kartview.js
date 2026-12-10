// anteprima kart del gioco: ?f=percorso.glb ; ruote in rosso; window.view(a, el)
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(innerWidth, innerHeight); document.body.appendChild(R.domElement);
R.outputColorSpace = THREE.SRGBColorSpace;
const sc = new THREE.Scene(); sc.background = new THREE.Color('#a8c8e8');
sc.add(new THREE.HemisphereLight('#ffffff', '#887766', 2.2)); const d = new THREE.DirectionalLight('#fff', 2); d.position.set(2, 3, 4); sc.add(d);
const cam = new THREE.PerspectiveCamera(30, innerWidth / innerHeight, 0.01, 50);
const f = new URLSearchParams(location.search).get('f');
const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
L.load(f, (g) => {
  g.scene.traverse((o) => { if (o.isMesh) { const m = o.geometry.attributes._motion;
    if (m && new URLSearchParams(location.search).has('red')) { const n = m.count, c = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const w = Math.round(m.getX(i) * 255) === 3; const k = Math.round(m.getW(i) * 255 / 64); c.set(w ? [[1,0,0],[0,0,1],[1,1,0],[0,1,0]][k] : [1, 1, 1], i * 3); } o.geometry.setAttribute('color', new THREE.BufferAttribute(c, 3)); o.material.vertexColors = true; } } });
  sc.add(g.scene); window.ex = g.scene.getObjectByName('kart').userData; window.ready = true;
});
window.view = (a, el = 0.3, r = 3.2, ly = 0.5) => { cam.position.set(Math.sin(a) * r, ly + 0.1 + r * el, Math.cos(a) * r); cam.lookAt(0, ly, 0); R.render(sc, cam); };
