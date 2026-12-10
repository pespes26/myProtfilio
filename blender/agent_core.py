"""Build the hero 'agent core' scene in Blender and export glb + poster render.

Run headless:  python blender/agent_core.py   (with bpy installed)
"""
import math
import os
import sys

import bpy

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public")
RENDER = "--no-render" not in sys.argv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, color, emission=0.0, metallic=0.0, rough=0.4, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if emission:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emission
    return m


TEAL = (0.0, 0.52, 0.50)
BONE = (0.91, 0.886, 0.855)
DARK = (0.05, 0.08, 0.075)

m_core = mat("core", DARK, metallic=0.9, rough=0.25)
m_glow = mat("glow", TEAL, emission=2.2)
m_wire = mat("wire", BONE, emission=0.35, rough=0.6)

# Inner core: faceted icosphere
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.78)
core = bpy.context.object
core.name = "Core"
core.data.materials.append(m_core)
for p in core.data.polygons:
    p.use_smooth = False

# Outer cage: wireframe of a geodesic sphere (real geometry so it exports to glb)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.35)
cage = bpy.context.object
cage.name = "Cage"
w = cage.modifiers.new("wire", "WIREFRAME")
w.thickness = 0.018
w.use_even_offset = True
bpy.ops.object.modifier_apply(modifier="wire")
cage.data.materials.append(m_wire)

# Nodes on cage vertices (agents / tools)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.35)
ref = bpy.context.object
verts = [v.co.copy() for v in ref.data.vertices]
bpy.data.objects.remove(ref)
nodes = []
for i, co in enumerate(verts):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.055 if i % 3 else 0.085, location=co)
    n = bpy.context.object
    n.data.materials.append(m_glow if i % 3 == 0 else m_wire)
    nodes.append(n)
bpy.ops.object.select_all(action="DESELECT")
for n in nodes:
    n.select_set(True)
bpy.context.view_layer.objects.active = nodes[0]
bpy.ops.object.join()
nodes_obj = bpy.context.object
nodes_obj.name = "Nodes"
nodes_obj.parent = cage

# Orbit rings
rings = []
for i, (rx, ry, r) in enumerate([(70, 0, 1.75), (110, 35, 1.95), (90, -50, 2.15)]):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.006 + 0.004 * (i == 0),
                                     major_segments=160, minor_segments=6,
                                     rotation=(math.radians(rx), math.radians(ry), 0))
    ring = bpy.context.object
    ring.name = f"Ring{i}"
    ring.data.materials.append(m_glow if i == 0 else m_wire)
    rings.append(ring)

# Satellites riding the rings
for i, ring in enumerate(rings):
    bpy.ops.mesh.primitive_cube_add(size=0.09, location=(ring.data.vertices[0].co.x, ring.data.vertices[0].co.y, ring.data.vertices[0].co.z))
    s = bpy.context.object
    s.name = f"Sat{i}"
    s.data.materials.append(m_glow)
    s.parent = ring

# Simple spin animation (exported to glb too)
scene.frame_start, scene.frame_end = 1, 240
for ob, axis, turns in [(cage, 2, 1), (core, 1, -1)] + [(r, 2, (1 if i % 2 else -1) * 2) for i, r in enumerate(rings)]:
    ob.rotation_mode = "XYZ"
    base = list(ob.rotation_euler)
    ob.keyframe_insert("rotation_euler", frame=1)
    rot = base.copy()
    rot[axis] += turns * 2 * math.pi
    ob.rotation_euler = rot
    ob.keyframe_insert("rotation_euler", frame=241)
    for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    ob.rotation_euler = base
scene.frame_set(1)

os.makedirs(os.path.join(OUT, "models"), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=os.path.join(OUT, "models", "agent_core.glb"),
    export_format="GLB",
    export_animations=False,
    export_apply=True,
    export_yup=True,
)

if RENDER:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.0047, 0.0078, 0.0068, 1)
    bpy.ops.object.camera_add(location=(-2.6, -8.6, 1.4), rotation=(math.radians(81), 0, math.radians(-17)))
    scene.camera = bpy.context.object
    bpy.context.object.data.lens = 50
    bpy.ops.object.light_add(type="AREA", location=(3, -3, 4))
    bpy.context.object.data.energy = 400
    bpy.context.object.data.color = (0.8, 1.0, 0.97)
    bpy.ops.object.light_add(type="AREA", location=(-4, 2, -1))
    bpy.context.object.data.energy = 150
    bpy.context.object.data.color = TEAL
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1200, 630
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 80
    scene.render.filepath = os.path.join(OUT, "img", "agent_core.webp")
    bpy.ops.render.render(write_still=True)
print("done")
