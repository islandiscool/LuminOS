// Real-time 3D laptop for the LuminOS trailer. Exposes window.LAP = {render(t, shot)}
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const W = 1920, H = 1080;
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
RectAreaLightUniformsLib.init();

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x030206);
scene.fog = new THREE.Fog(0x030206, 9, 22);
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.22;

const camera = new THREE.PerspectiveCamera(26, W / H, 0.05, 60);

// --- floor: dark, faintly reflective stone ---
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60),
  new THREE.MeshStandardMaterial({ color: 0x0b0a10, roughness: 0.42, metalness: 0.35 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);

// --- laptop ---
const alu = new THREE.MeshPhysicalMaterial({ color: 0x34333d, metalness: 1, roughness: 0.34, clearcoat: 0.25, clearcoatRoughness: 0.4 });
const laptop = new THREE.Group(); scene.add(laptop);
const base = new THREE.Mesh(new RoundedBoxGeometry(3.2, 0.1, 2.2, 6, 0.05), alu);
base.position.y = 0.05; base.castShadow = true; base.receiveShadow = true; laptop.add(base);
// keyboard well + keys
const well = new THREE.Mesh(new THREE.PlaneGeometry(2.78, 0.98), new THREE.MeshStandardMaterial({ color: 0x0a0a0d, roughness: 0.8 }));
well.rotation.x = -Math.PI / 2; well.position.set(0, 0.1005, -0.42); laptop.add(well);
const keyMat = new THREE.MeshStandardMaterial({ color: 0x121217, roughness: 0.55, metalness: 0.1 });
const keyGeo = new RoundedBoxGeometry(0.168, 0.018, 0.15, 2, 0.02);
const keys = new THREE.InstancedMesh(keyGeo, keyMat, 6 * 15); let ki = 0; const m4 = new THREE.Matrix4();
for (let r = 0; r < 6; r++) for (let c = 0; c < 15; c++) {
  m4.makeTranslation(-1.295 + c * 0.185, 0.108, -0.84 + r * 0.168); keys.setMatrixAt(ki++, m4); }
keys.castShadow = true; laptop.add(keys);
// backlight glow under keys (subtle violet)
const kbGlow = new THREE.Mesh(new THREE.PlaneGeometry(2.76, 0.96), new THREE.MeshBasicMaterial({ color: 0x7c5cff, transparent: true, opacity: 0, toneMapped: false }));
kbGlow.rotation.x = -Math.PI / 2; kbGlow.position.set(0, 0.1012, -0.42); laptop.add(kbGlow);
const pad = new THREE.Mesh(new RoundedBoxGeometry(1.12, 0.004, 0.68, 4, 0.03),
  new THREE.MeshPhysicalMaterial({ color: 0x2a2931, metalness: 0.9, roughness: 0.22, clearcoat: 0.6 }));
pad.position.set(0, 0.1015, 0.5); laptop.add(pad);
// status light on the front lip
const led = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.012, 0.01), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }));
led.position.set(0, 0.05, 1.101); laptop.add(led);

// lid on a hinge at the back edge
const hinge = new THREE.Group(); hinge.position.set(0, 0.1, -1.1); laptop.add(hinge);
const lid = new THREE.Mesh(new RoundedBoxGeometry(3.2, 0.06, 2.15, 6, 0.03), alu);
lid.position.set(0, 0.03, 1.075); lid.castShadow = true; hinge.add(lid);
// logo on lid back (cupped hands) — emissive glass
const bezel = new THREE.Mesh(new THREE.PlaneGeometry(3.12, 2.07),
  new THREE.MeshPhysicalMaterial({ color: 0x040406, roughness: 0.06, metalness: 0, clearcoat: 1 }));
bezel.rotation.x = Math.PI / 2; bezel.position.set(0, -0.0015, 1.075); hinge.add(bezel);
// the screen (a live canvas)
const sc = document.createElement('canvas'); sc.width = 1600; sc.height = 1000;
const sctx = sc.getContext('2d');
const stex = new THREE.CanvasTexture(sc); stex.colorSpace = THREE.SRGBColorSpace; stex.anisotropy = 8;
const screen = new THREE.Mesh(new THREE.PlaneGeometry(2.96, 1.85), new THREE.MeshBasicMaterial({ map: stex, toneMapped: false }));
screen.rotation.x = Math.PI / 2; screen.position.set(0, -0.003, 1.11); hinge.add(screen);
// screen spill
const spill = new THREE.RectAreaLight(0xb8a8ff, 0, 2.96, 1.85);
spill.position.set(0, -0.01, 1.11); spill.rotation.x = Math.PI / 2; hinge.add(spill);

// --- lights ---
const rim = new THREE.SpotLight(0x9d86ff, 60, 30, 0.42, 0.6, 1.6);
rim.position.set(-4.5, 5.5, -6); rim.target = laptop; rim.castShadow = true; rim.shadow.mapSize.set(2048, 2048); scene.add(rim);
const rim2 = new THREE.SpotLight(0xffd9c2, 22, 30, 0.5, 0.7, 1.6); rim2.position.set(5, 3.5, -5); rim2.target = laptop; scene.add(rim2);
const key = new THREE.SpotLight(0xffffff, 0, 30, 0.35, 0.8, 1.5); key.position.set(2.5, 6, 4); key.target = laptop; key.castShadow = true; scene.add(key);
const amb = new THREE.HemisphereLight(0x302a55, 0x000000, 0.25); scene.add(amb);

// --- post ---
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.9, 0.65, 0.78); composer.addPass(bloom);
composer.addPass(new OutputPass());

// --- screen content painters ---
const imgs = {};
function img(src) { if (!imgs[src]) { const i = new Image(); i.src = src; imgs[src] = i; } return imgs[src]; }
['assets/mark-1024.png', 'assets/desk-full.png'].forEach(img);
window.LAP_ready = () => Object.values(imgs).every(i => i.complete && i.naturalWidth);
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = (t, a, b) => cl((t - a) / (b - a));
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eo = x => 1 - Math.pow(1 - x, 3);
function paintIgnite(p) { // p: 0..1 — the lid-open animation: dark → hands rise → spark ignites
  const c = sctx; c.fillStyle = '#000'; c.fillRect(0, 0, 1600, 1000);
  if (p <= 0) return 0;
  const g = c.createRadialGradient(800, 470, 0, 800, 470, 700);
  g.addColorStop(0, `rgba(70,45,160,${0.55 * eo(sg(p, 0.0, 0.5))})`); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = g; c.fillRect(0, 0, 1600, 1000);
  const m = img('assets/mark-1024.png'); const s = 380 * (0.92 + 0.08 * eo(sg(p, 0.15, 0.9)));
  c.globalAlpha = eo(sg(p, 0.15, 0.55)); c.drawImage(m, 800 - s / 2, 520 - s * 226 / 512 - 40 * (1 - eo(sg(p, 0.15, 0.6))), s, s);
  const fl = sg(p, 0.5, 0.62) * (1 - sg(p, 0.62, 1));
  if (fl > 0) { c.globalCompositeOperation = 'lighter'; const g2 = c.createRadialGradient(800, 520 - 40, 0, 800, 480, 520);
    g2.addColorStop(0, `rgba(255,236,220,${0.9 * fl})`); g2.addColorStop(1, 'rgba(255,200,170,0)'); c.fillStyle = g2; c.fillRect(0, 0, 1600, 1000); c.globalCompositeOperation = 'source-over'; }
  c.globalAlpha = 1; return 0.25 + 0.6 * eo(sg(p, 0.1, 0.6));
}
function paintDesk(b) { // b: brightness 0..1 (lid-close animation fades the screen as it tilts)
  const c = sctx; c.fillStyle = '#000'; c.fillRect(0, 0, 1600, 1000);
  const d = img('assets/desk-full.png'); c.globalAlpha = b; if (d.naturalWidth) c.drawImage(d, 0, 0, 1600, 1000); c.globalAlpha = 1; return 0.9 * b;
}

// shot = {cam:[from,to] each [x,y,z,lx,ly,lz], t0,t1, lid(t)->deg, screen(t)->{type,p}}
function lerp3(a, b, p) { return a.map((v, i) => v + (b[i] - v) * p); }
window.LAP = {
  render(t, shot) {
    const p = eio(sg(t, shot.t0, shot.t1));
    const c = lerp3(shot.cam[0], shot.cam[1], p);
    camera.position.set(c[0], c[1], c[2]); camera.lookAt(c[3], c[4], c[5]);
    camera.fov = shot.fov || 26; camera.updateProjectionMatrix();
    const deg = shot.lid(t); hinge.rotation.x = -THREE.MathUtils.degToRad(deg);
    const sv = shot.screen(t); let emit = 0;
    if (sv.type === 'ignite') emit = paintIgnite(sv.p); else if (sv.type === 'desk') emit = paintDesk(sv.p); else { sctx.fillStyle = '#000'; sctx.fillRect(0, 0, 1600, 1000); }
    stex.needsUpdate = true;
    spill.intensity = 7 * emit;
    kbGlow.material.opacity = 0.16 * (shot.kb ? shot.kb(t) : 0);
    led.material.color.setScalar(shot.led ? shot.led(t) : 0.0);
    key.intensity = shot.key ? shot.key(t) : 0;
    rim.intensity = shot.rim ? shot.rim(t) : 60;
    bloom.strength = shot.bloom || 0.9;
    composer.render();
  }
};
window.LAP_loaded = true;
