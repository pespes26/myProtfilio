# Bar Pesso · Portfolio

Hebrew (RTL) one-page portfolio in the style of the Hermes Agent site: electric blue and paper white, condensed display type (Karantina for Hebrew, Mona Sans for Latin), halftone imagery.

All 3D comes from Blender scripts:
- `blender/agent_core.py` builds the hero "agent core", exported to glb and rendered live with three.js.
- `blender/project_art.py` renders one scene per project, and `blender/halftone.py` turns the renders into blue halftone images.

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

```bash
python blender/project_art.py   # raw renders into blender/render/
python blender/halftone.py      # needs Pillow, writes public/img/work/*.webp
```

## Deploy to Cloudflare

Option A, Cloudflare Pages from Git: build command `npm run build`, output directory `dist`.

Option B, Workers static assets:

```bash
npm run build && npx wrangler deploy
```
