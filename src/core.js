// Hero 3D: the "agent core" modeled in Blender (blender/agent_core.py), exported to glb.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

// Loads the glb directly, or from a JSON file holding it as base64 ({"glb": "..."})
// for hosts that only serve web file types.
async function loadModel(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`model ${res.status}`);
  let buf;
  if (url.endsWith('.json')) {
    const { glb } = await res.json();
    buf = Uint8Array.from(atob(glb), (c) => c.charCodeAt(0)).buffer;
  } else {
    buf = await res.arrayBuffer();
  }
  return new GLTFLoader().parseAsync(buf, '');
}

export async function initCore(canvas, { reduced }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(36, 1, 0.1, 100);
  camera.position.set(0, 0.2, 8.6);

  const gltf = await loadModel(import.meta.env.VITE_MODEL_URL || 'models/agent_core.glb');
  const root = gltf.scene;
  scene.add(root);

  const paper = new THREE.MeshBasicMaterial({ color: 0xf2f2f2 });
  const coreFill = new THREE.MeshBasicMaterial({ color: 0x0000c2 });
  const edgeMat = new THREE.LineBasicMaterial({ color: 0xf2f2f2, transparent: true, opacity: 0.85 });
  const parts = {};
  root.traverse((o) => {
    if (o.name) parts[o.name] = o;
    if (!o.isMesh) return;
    if (o.material?.name === 'core') {
      o.material = coreFill;
      o.add(new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 1), edgeMat));
    } else {
      o.material = paper;
    }
  });

  const resize = () => {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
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

    renderer.render(scene, camera);
  };
  frame();
}
