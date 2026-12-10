// Hero 3D: the "agent core" modeled in Blender (blender/agent_core.py), exported to glb.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';

export async function initCore(canvas, { reduced }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(36, 1, 0.1, 100);
  camera.position.set(0, 0.4, 8.2);

  scene.add(new THREE.AmbientLight(0x9fd8d2, 0.35));
  const key = new THREE.DirectionalLight(0xdffaf6, 2.2);
  key.position.set(3, 4, 5);
  scene.add(key);
  const rim = new THREE.PointLight(0x00a19b, 40, 20);
  rim.position.set(-3, -1, -2);
  scene.add(rim);

  const gltf = await new GLTFLoader().loadAsync('/models/agent_core.glb');
  const root = gltf.scene;
  scene.add(root);

  const parts = {};
  root.traverse((o) => {
    if (o.name) parts[o.name] = o;
    if (o.isMesh && o.material) {
      const m = o.material;
      if (m.emissiveIntensity !== undefined && m.emissive && m.emissive.getHex() !== 0) {
        m.emissiveIntensity = m.name === 'glow' ? 1.8 : 0.35;
      }
      if (m.name === 'core') { m.metalness = 0.95; m.roughness = 0.22; }
    }
  });

  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.38, 0.5, 0.55);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  const resize = () => {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    composer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  };
  new ResizeObserver(resize).observe(canvas);
  resize();

  // pointer tilt + scroll spin
  const target = { x: 0, y: 0 };
  window.addEventListener('pointermove', (e) => {
    target.x = (e.clientX / window.innerWidth - 0.5) * 2;
    target.y = (e.clientY / window.innerHeight - 0.5) * 2;
  }, { passive: true });

  let visible = true;
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; }).observe(canvas);

  const clock = new THREE.Clock();
  const tilt = { x: 0, y: 0 };
  const rings = [parts.Ring0, parts.Ring1, parts.Ring2].filter(Boolean);

  const frame = () => {
    requestAnimationFrame(frame);
    if (!visible) return;
    const dt = Math.min(clock.getDelta(), 0.05);
    const speed = reduced ? 0 : 1;
    const scroll = window.scrollY / window.innerHeight;

    if (parts.Cage) parts.Cage.rotation.y += 0.12 * dt * speed;
    if (parts.Core) { parts.Core.rotation.y -= 0.25 * dt * speed; parts.Core.rotation.x += 0.08 * dt * speed; }
    rings.forEach((r, i) => { r.rotateOnAxis(new THREE.Vector3(0, 1, 0), (i % 2 ? 0.35 : -0.25) * dt * speed); });

    tilt.x += (target.y * 0.25 - tilt.x) * 0.05;
    tilt.y += (target.x * 0.4 - tilt.y) * 0.05;
    root.rotation.x = tilt.x + scroll * 0.6;
    root.rotation.y = tilt.y + scroll * 1.2;
    root.position.y = Math.sin(clock.elapsedTime * 0.6) * 0.06 * speed;

    composer.render();
  };
  frame();
}
