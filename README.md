# Bar Pesso · Portfolio

Hebrew (RTL) one-page portfolio. Terminal / ASCII look inspired by the Hermes Agent site, built on my design signature (dark teal, Ubuntu Mono + Assistant/Heebo).

The hero "agent core" is modeled in Blender by a script (`blender/agent_core.py`), exported to glb, and rendered live with three.js.

## Run

```bash
npm install
npm run dev
```

## Rebuild the 3D model

Needs Blender, or the `bpy` Python package (`pip install bpy`).

```bash
python blender/agent_core.py              # glb + poster render
python blender/agent_core.py --no-render  # glb only
```

Outputs `public/models/agent_core.glb` and `public/img/agent_core.webp`.

## Deploy to Cloudflare

Option A, Cloudflare Pages from Git: build command `npm run build`, output directory `dist`.

Option B, Workers static assets:

```bash
npm run build && npx wrangler deploy
```
