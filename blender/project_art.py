"""Render one grayscale art piece per project, then halftone it into Hermes-style blue duotone.

Run headless:  python blender/project_art.py   (needs bpy + Pillow)
"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "render")
os.makedirs(RAW, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 24
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = 900, 640
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.02, 1)
    return s


def mat(v=0.8, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new("m")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (v, v, v, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def put(obj, m):
    obj.data.materials.append(m)
    return obj


def cam_light(s, loc, look=(0, 0, 0), lens=50):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    c.data.lens = lens
    t = bpy.data.objects.new("t", None)
    t.location = look
    s.collection.objects.link(t)
    con = c.constraints.new("TRACK_TO")
    con.target = t
    s.camera = c
    bpy.ops.object.light_add(type="AREA", location=(4, -4, 6))
    bpy.context.object.data.energy = 420
    bpy.context.object.data.size = 3
    bpy.ops.object.light_add(type="AREA", location=(-5, 2, 2))
    bpy.context.object.data.energy = 110


def wire(obj, t=0.02):
    w = obj.modifiers.new("w", "WIREFRAME")
    w.thickness = t
    return obj


def tender(s):
    # a fanned stack of documents with a scan beam
    for i in range(7):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 0.12 - 0.4, i * 0.05, i * 0.06))
        d = bpy.context.object
        d.scale = (1.0, 1.4, 0.01)
        d.rotation_euler = (0, 0, math.radians(-12 + i * 5))
        put(d, mat(0.85))
        for ln in range(9):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 0.12 - 0.4, i * 0.05 - 0.55 + ln * 0.13, i * 0.06 + 0.012))
            l = bpy.context.object
            l.scale = (0.7 - (ln % 3) * 0.12, 0.02, 0.003)
            l.rotation_euler = d.rotation_euler
            put(l, mat(0.15))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.3, 0.2, 0.6))
    b = bpy.context.object
    b.scale = (1.8, 0.015, 0.015)
    put(b, mat(1, emit=8))
    cam_light(s, (1.5, -2.3, 2.1), (0.1, 0.15, 0.15))


def finance(s):
    # rising columns on a grid, like a cloud ledger
    for x in range(6):
        for y in range(4):
            h = 0.25 + ((x * 3 + y * 5) % 7) * 0.18 + x * 0.12
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x * 0.45 - 1.1, y * 0.45 - 0.7, h / 2))
            c = bpy.context.object
            c.scale = (0.32, 0.32, h)
            put(c, mat(0.75, 0.35, 0.3))
    bpy.ops.mesh.primitive_plane_add(size=8)
    put(bpy.context.object, mat(0.06, 0.8))
    cam_light(s, (3.6, -3.8, 3.0), (0, 0, 0.6))


def private(s):
    # a sealed vault: solid core inside a heavy wire cube
    bpy.ops.mesh.primitive_cube_add(size=2.2)
    put(wire(bpy.context.object, 0.07), mat(0.85, 0.3, 0.8))
    bpy.ops.mesh.primitive_cube_add(size=1.4)
    put(wire(bpy.context.object, 0.03), mat(0.6, 0.4, 0.6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, segments=48, ring_count=24)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    put(o, mat(1, emit=3))
    bpy.context.scene.objects["Cube"].rotation_euler = (0.3, 0.2, 0.5)
    bpy.context.scene.objects["Cube.001"].rotation_euler = (0.6, 0.4, 0.2)
    cam_light(s, (3.4, -3.6, 2.4))


def lab(s):
    # earth-like sphere with a scanning satellite and its swath
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.3, segments=64, ring_count=32, location=(0, 0, -0.3))
    bpy.ops.object.shade_smooth()
    put(bpy.context.object, mat(0.7, 0.6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.33, segments=32, ring_count=16, location=(0, 0, -0.3))
    put(wire(bpy.context.object, 0.006), mat(0.15))
    bpy.ops.mesh.primitive_cube_add(size=0.18, location=(0.9, -0.6, 1.4))
    put(bpy.context.object, mat(0.95, 0.2, 0.9))
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.9 + sx * 0.32, -0.6, 1.4))
        p = bpy.context.object
        p.scale = (0.45, 0.14, 0.01)
        put(p, mat(0.4, 0.2, 0.8))
    bpy.ops.mesh.primitive_cone_add(radius1=0.55, depth=1.1, location=(0.75, -0.5, 0.88))
    c = bpy.context.object
    c.rotation_euler = (0.15, 0.25, 0)
    put(c, mat(1, emit=0.5))
    cam_light(s, (3.2, -4.2, 1.6), (0.2, 0, 0.1))


def racing(s):
    # low wedge race car with speed lines
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.3))
    body = bpy.context.object
    body.scale = (2.4, 0.8, 0.22)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in body.data.vertices:
        if v.co.x > 0:
            v.co.z *= 0.25
    put(body, mat(0.9, 0.25, 0.5))
    for x, y in [(-0.8, 0.55), (-0.8, -0.55), (0.85, 0.5), (0.85, -0.5)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.27, depth=0.25, location=(x, y, 0.27), rotation=(math.pi / 2, 0, 0))
        put(bpy.context.object, mat(0.1, 0.6))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.3, 0, 0.75))
    w = bpy.context.object
    w.scale = (0.25, 1.1, 0.04)
    put(w, mat(0.9, 0.3))
    for i in range(10):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-2.4 - (i % 3) * 0.5, -0.8 + i * 0.18, 0.15 + (i % 4) * 0.15))
        l = bpy.context.object
        l.scale = (1.2 + (i % 3) * 0.4, 0.01, 0.01)
        put(l, mat(1, emit=4))
    bpy.ops.mesh.primitive_plane_add(size=12)
    put(bpy.context.object, mat(0.05, 0.7))
    cam_light(s, (2.6, -3.6, 1.5), (-0.3, 0, 0.3), lens=40)


def soc(s):
    # radar dish of concentric rings with a sweep and blips
    for i in range(1, 6):
        bpy.ops.mesh.primitive_torus_add(major_radius=i * 0.4, minor_radius=0.012, major_segments=128, minor_segments=8)
        put(bpy.context.object, mat(0.8))
    bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=2.0, depth=0.01, location=(0.9, 0.5, 0))
    sw = bpy.context.object
    sw.scale = (1, 0.18, 1)
    sw.rotation_euler = (0, 0, math.radians(30))
    put(sw, mat(1, emit=1.5))
    for x, y in [(0.9, 0.7), (-0.6, 1.2), (1.4, -0.4), (-1.1, -0.8)]:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(x, y, 0.05))
        put(bpy.context.object, mat(1, emit=6))
    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, -0.02))
    put(bpy.context.object, mat(0.12, 0.8))
    cam_light(s, (0.8, -3.6, 3.6), (0, 0.2, 0))


SCENES = {"tender": tender, "finance": finance, "private": private, "lab": lab, "racing": racing, "soc": soc}

for name, build in SCENES.items():
    s = reset()
    build(s)
    s.render.filepath = os.path.join(RAW, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
