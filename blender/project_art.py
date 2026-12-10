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
    s.render.resolution_x, s.render.resolution_y = 1200, 900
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
    # rim light from behind the subject, keeps silhouettes readable after halftone
    bpy.ops.object.light_add(type="AREA", location=(-loc[0] * 0.8, -loc[1] * 0.8, loc[2] + 1.5))
    rim = bpy.context.object
    rim.data.energy = 380
    rim.data.size = 4
    rc = rim.constraints.new("TRACK_TO")
    rc.target = t


def bevel(obj, w=0.03, seg=3):
    b = obj.modifiers.new("b", "BEVEL")
    b.width = w
    b.segments = seg
    b.limit_method = "ANGLE"
    return obj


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
    # 3D bar chart rising left to right, with a trend line
    m = mat(0.8, 0.3, 0.3)
    pts = []
    for x in range(7):
        for y in range(3):
            h = 0.35 + x * 0.28 + (y == 1) * 0.25 + ((x * 7 + y * 3) % 4) * 0.06
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x * 0.42 - 1.3, y * 0.42 - 0.42, h / 2))
            c = bpy.context.object
            c.scale = (0.3, 0.3, h)
            bpy.ops.object.transform_apply(scale=True)
            bevel(c, 0.03)
            put(c, m)
            if y == 1:
                pts.append((x * 0.42 - 1.3, -0.42 * 0, h + 0.25))
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        mid = ((x0 + x1) / 2, -0.1, (z0 + z1) / 2)
        length = math.dist((x0, z0), (x1, z1))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=length, location=mid,
                                            rotation=(0, math.pi / 2 - math.atan2(z1 - z0, x1 - x0), 0))
        put(bpy.context.object, mat(1, emit=5))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(x1, -0.1, z1))
        put(bpy.context.object, mat(1, emit=6))
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=24, size=8)
    put(wire(bpy.context.object, 0.006), mat(0.35))
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, -0.01))
    put(bpy.context.object, mat(0.04, 0.8))
    cam_light(s, (4.0, -5.0, 3.0), (0.1, 0, 1.15))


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
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.42, depth=1.1, location=(0.78, -0.52, 0.86), end_fill_type="NOTHING")
    c = bpy.context.object
    c.rotation_euler = (0.15, 0.25, 0)
    put(wire(c, 0.006), mat(1, emit=1.5))
    cam_light(s, (3.8, -5.0, 2.0), (0.3, 0, 0.45))


def racing(s):
    # open-wheel formula car, nose pointing +x
    body = mat(0.85, 0.25, 0.4)
    dark = mat(0.08, 0.5)
    tyre = mat(0.05, 0.85)

    def box(loc, scale, m=body, bw=0.04, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
        o = bpy.context.object
        o.scale = scale
        bpy.ops.object.transform_apply(scale=True)
        bevel(o, bw)
        return put(o, m)

    # monocoque tub, tapering to the nose
    box((0.15, 0, 0.36), (1.9, 0.62, 0.34))
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.24, radius2=0.07, depth=1.3,
                                    location=(1.72, 0, 0.3), rotation=(0, math.pi / 2, 0))
    n = bpy.context.object
    n.scale = (0.75, 1, 1)
    bpy.ops.object.shade_smooth()
    put(n, body)
    # sidepods
    for y in (-0.52, 0.52):
        box((-0.15, y, 0.3), (1.15, 0.36, 0.3), bw=0.08)
    # cockpit opening and roll hoop
    box((0.35, 0, 0.53), (0.55, 0.34, 0.04), dark, 0.02)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.035, location=(-0.05, 0, 0.62),
                                     rotation=(math.pi / 2, 0, math.pi / 2))
    put(bpy.context.object, body)
    # engine cover
    box((-0.75, 0, 0.5), (0.9, 0.36, 0.3), bw=0.1)
    # front wing with endplates
    box((2.25, 0, 0.1), (0.42, 1.75, 0.03), body, 0.01)
    box((2.3, 0, 0.17), (0.3, 1.6, 0.02), body, 0.01, rot=(0, -0.25, 0))
    for y in (-0.88, 0.88):
        box((2.25, y, 0.16), (0.5, 0.02, 0.2), body, 0.01)
    # rear wing: two elements, endplates, pylon
    box((-1.55, 0, 0.95), (0.42, 1.3, 0.03), body, 0.01, rot=(0, 0.2, 0))
    box((-1.42, 0, 1.08), (0.25, 1.3, 0.02), body, 0.01, rot=(0, 0.45, 0))
    for y in (-0.66, 0.66):
        box((-1.5, y, 0.85), (0.6, 0.02, 0.5), body, 0.01)
    box((-1.4, 0, 0.7), (0.08, 0.04, 0.45), dark, 0.01)
    # open wheels with hubs and suspension arms
    for x in (1.25, -1.05):
        for y in (-0.82, 0.82):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.3, depth=0.3, location=(x, y, 0.3),
                                                rotation=(math.pi / 2, 0, 0))
            w = bpy.context.object
            bevel(w, 0.06, 4)
            bpy.ops.object.shade_smooth()
            put(w, tyre)
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.16, depth=0.32, location=(x, y, 0.3),
                                                rotation=(math.pi / 2, 0, 0))
            put(bpy.context.object, mat(0.7, 0.3, 0.9))
            for dz in (0.22, 0.4):
                box((x, y * 0.6, dz), (0.04, abs(y) * 0.8, 0.025), dark, 0.005)
    # speed streaks behind the car
    for i in range(14):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.2 - (i % 4) * 0.6, -1.0 + i * 0.15, 0.15 + (i % 5) * 0.16))
        l = bpy.context.object
        l.scale = (1.6 + (i % 3) * 0.6, 0.008, 0.008)
        put(l, mat(1, emit=3))
    # glossy dark floor so the car gets a reflection
    bpy.ops.mesh.primitive_plane_add(size=20)
    put(bpy.context.object, mat(0.02, 0.9))
    cam_light(s, (4.6, -4.0, 1.45), (0.3, 0, 0.3), lens=46)


def soc(s):
    # radar dish of concentric rings with a sweep and blips
    for i in range(1, 6):
        bpy.ops.mesh.primitive_torus_add(major_radius=i * 0.4, minor_radius=0.012, major_segments=128, minor_segments=8)
        put(bpy.context.object, mat(0.8))
    verts = [(0, 0, 0.01)] + [(2.1 * math.cos(math.radians(a)), 2.1 * math.sin(math.radians(a)), 0.01) for a in range(10, 56, 3)]
    faces = [(0, i, i + 1) for i in range(1, len(verts) - 1)]
    me = bpy.data.meshes.new("sweep")
    me.from_pydata(verts, [], faces)
    sw = bpy.data.objects.new("sweep", me)
    s.collection.objects.link(sw)
    put(sw, mat(1, emit=0.9))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=2.1, location=(2.1 * math.cos(math.radians(55)) / 2, 2.1 * math.sin(math.radians(55)) / 2, 0.02),
                                        rotation=(0, math.pi / 2, math.radians(55)))
    put(bpy.context.object, mat(1, emit=6))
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
