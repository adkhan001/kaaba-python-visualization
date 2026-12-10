"""Procedural 3D Kaaba courtyard visualization.

Run with Blender 4.2+:
    blender --background --python kaaba_scene.py

All geometry and materials are generated procedurally. This is a stylized
educational visualization, not an architectural survey or religious source.
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(os.environ.get("KAABA_OUTPUT_DIR", Path(__file__).resolve().parent / "output"))
OUT.mkdir(parents=True, exist_ok=True)
STILL = os.environ.get("KAABA_RENDER_STILL", "1") == "1"
ANIMATION = os.environ.get("KAABA_RENDER_ANIMATION", "0") == "1"
SAVE_BLEND = os.environ.get("KAABA_SAVE_BLEND", "1") == "1"
START, END, FPS = 1, 240, 30


def material(name, color, metallic=0.0, rough=0.5, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emission:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*color, 1)
            bsdf.inputs["Emission Strength"].default_value = emission
    return m


def finish(obj, name, mat, bevel=0.025):
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft highlights", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def box(name, loc, size, mat, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, name, mat, bevel)


def cylinder(name, loc, radius, depth, mat, vertices=48, bevel=0.012):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    return finish(bpy.context.object, name, mat, bevel)


def cone(name, loc, r1, r2, depth, mat, vertices=32):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=depth, location=loc)
    return finish(bpy.context.object, name, mat, 0.01)


def line(name, points, mat, radius=0.015, cyclic=False):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = radius
    c.bevel_resolution = 2
    s = c.splines.new("POLY")
    s.points.add(len(points) - 1)
    for p, xyz in zip(s.points, points):
        p.co = (*xyz, 1)
    s.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    c.materials.append(mat)
    return o


def ring(name, radius, z, mat, thickness=0.012):
    pts = [(radius * math.cos(i * math.tau / 180),
            radius * math.sin(i * math.tau / 180), z) for i in range(180)]
    return line(name, pts, mat, thickness, True)


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def build_kaaba(m):
    box("Kaaba — pale stone foundation", (0, 0, 0.27), (4.85, 4.85, 0.54), m["stone"], 0.06)
    box("Kaaba — black Kiswah body", (0, 0, 3.15), (4.5, 4.5, 5.2), m["cloth"], 0.025)
    # Geometric panel seams and decorative stitching (no invented calligraphy).
    for x in (-1.85, -1.2, -0.6, 0.6, 1.2, 1.85):
        line("Kiswah — front seam", [(x, -2.258, 0.62), (x, -2.258, 5.68)], m["seam"], 0.008)
    for y in (-1.85, -1.2, -0.6, 0.6, 1.2, 1.85):
        line("Kiswah — side seam", [(2.258, y, 0.62), (2.258, y, 5.68)], m["seam"], 0.008)
    box("Kiswah — gold embroidered belt", (0, 0, 4.8), (4.58, 4.58, 0.38), m["gold"], 0.015)
    box("Belt — dark inset front", (0, -2.30, 4.8), (4.12, 0.015, 0.22), m["cloth"], 0)
    for x in [i * 0.34 - 1.7 for i in range(11)]:
        line("Belt — geometric stitch",
             [(x - .09, -2.31, 4.8), (x, -2.315, 4.88), (x + .09, -2.31, 4.8),
              (x, -2.315, 4.72)], m["gold"], 0.012, True)
    for z in (4.62, 4.98):
        line("Belt — border", [(-2.28, -2.31, z), (2.28, -2.31, z)], m["gold"], .022)
    # Door assembly on the front face.
    box("Kaaba — door frame", (-.72, -2.30, 1.95), (.95, .08, 2.42), m["gold"], .025)
    box("Kaaba — golden door", (-.72, -2.35, 1.95), (.76, .035, 2.2), m["door"], .018)
    box("Door — inset panel", (-.72, -2.373, 2.02), (.54, .02, 1.32), m["gold"], .012)
    for z in (1.18, 2.85):
        box("Door — horizontal filigree", (-.72, -2.39, z), (.68, .018, .04), m["door"], .008)
    box("Kaaba — roof coping", (0, 0, 5.79), (4.62, 4.62, .12), m["roof"], .02)
    box("Kaaba — rain spout", (1.72, 2.38, 5.86), (.78, .52, .18), m["gold"], .035)


def build_arcade(m):
    box("Mosque — rear facade", (0, 6.55, 2.72), (21, .42, 5.4), m["sand"], .04)
    for z in (.48, 2.92, 5.15):
        box("Mosque — horizontal cornice", (0, 6.0, z), (21.2, .55, .15), m["brass"], .02)
    xs = [i * 2.1 - 9.45 for i in range(10)]
    for x in xs:
        for z in (1.6, 4.0):
            box("Arcade — column", (x, 6.0, z), (.25, .34, 2.2), m["ivory"], .025)
            cylinder("Column — capital", (x, 6.0, z + 1.1), .21, .13, m["brass"], 24)
            cylinder("Column — base", (x, 6.0, z - 1.1), .21, .13, m["brass"], 24)
    for base in (.58, 2.95):
        spring = base + 1.5
        r = .92
        for i in range(9):
            cx = (i - 4) * 2.1
            box("Arcade — dark recessed bay", (cx, 6.29, base + .72), (1.75, .05, 1.42), m["shadow"], .01)
            pts = [(cx-r, 5.72, base), (cx-r, 5.72, spring)]
            pts += [(cx + r*math.cos(math.pi-j*math.pi/20), 5.72,
                     spring + r*math.sin(math.pi-j*math.pi/20)) for j in range(21)]
            pts.append((cx+r, 5.72, base))
            line("Arcade — arch outline", pts, m["ivory"], .04)


def build_minaret(x, y, index, m):
    cylinder(f"Minaret {index} — base", (x, y, .7), .55, .7, m["ivory"])
    cylinder(f"Minaret {index} — shaft", (x, y, 2.4), .29, 3.0, m["ivory"])
    cylinder(f"Minaret {index} — balcony ring", (x, y, 3.6), .43, .14, m["brass"])
    cylinder(f"Minaret {index} — upper shaft", (x, y, 4.65), .2, 1.9, m["ivory"])
    cylinder(f"Minaret {index} — crown ring", (x, y, 5.55), .31, .12, m["brass"])
    cone(f"Minaret {index} — crown", (x, y, 6.05), .28, .035, .9, m["ivory"])
    cone(f"Minaret {index} — finial", (x, y, 6.58), .07, 0, .25, m["gold"])


def build_courtyard(m):
    cylinder("Mataf — circular marble court", (0, 0, .03), 12.5, .16, m["floor"], 128, .04)
    for r in (3.2, 4.1, 5.1, 6.2, 7.4, 8.6, 9.8, 11.0):
        ring("Mataf — concentric inlay", r, .12, m["inlay"], .012)
    for radius, count in ((4.1, 32), (6.2, 48), (8.6, 64)):
        for i in range(count):
            a = math.tau * i / count
            cylinder("Mataf — floor marker",
                     (radius*math.cos(a), radius*math.sin(a), .15), .032, .04, m["marker"], 12, .004)


def build_courtyard_details(m):
    # Curved, low marble enclosure near the Kaaba.
    cx, cy, radius, segments = 3.3, .15, 1.62, 22
    for i in range(segments):
        a = -math.pi/2 + math.pi*(i+.5)/segments
        length = 2*radius*math.sin(math.pi/(2*segments))
        x, y = cx + radius*math.cos(a), cy + radius*math.sin(a)
        o = box("Hijr Ismail — curved wall", (x, y, .72), (length+.03, .34, .62), m["ivory"], .03)
        o.rotation_euler[2] = a + math.pi/2
    cylinder("Hijr Ismail — floor", (cx, cy, .14), radius-.12, .06, m["stone"], 64, .01)
    # Small stylized gold-and-glass enclosure.
    x, y = -4.25, -1.4
    cylinder("Maqam Ibrahim — plinth", (x, y, .4), .5, .2, m["ivory"], 6)
    box("Maqam Ibrahim — gold base", (x, y, .72), (.8, .8, .28), m["gold"], .04)
    box("Maqam Ibrahim — enclosure", (x, y, 1.3), (.58, .58, .9), m["glass"], .04)
    for dx in (-.32, .32):
        for dy in (-.32, .32):
            box("Maqam Ibrahim — corner post", (x+dx, y+dy, 1.3), (.07, .07, 1.12), m["gold"], .012)
    box("Maqam Ibrahim — roof", (x, y, 1.9), (.86, .86, .14), m["gold"], .03)


def build_sky(m):
    # A navy backdrop and fixed star field behind the colonnade.
    box("Night — backdrop", (0, 10.8, 7.5), (45, .12, 19), m["sky"], 0)
    for row in range(7):
        for col in range(19):
            if (row*7 + col*3) % 4 == 0:
                continue
            x = -10.5 + col*1.15 + (row % 2)*.34
            z = 7 + row*1.25 + ((col*5 + row*3) % 7)*.08
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=.025, location=(x, 10.68, z))
            finish(bpy.context.object, "Night — star", m["star"], 0)


def build_lighting(m):
    world = bpy.context.scene.world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (.008, .014, .032, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .32
    for name, loc, energy, color, size, target in (
        ("Warm key", (1, -7.5, 11), 1800, (1, .78, .5), 9, (0, 0, 1.5)),
        ("Cool fill", (-9, 2, 7), 1300, (.3, .55, 1), 8, (0, 0, 2.5)),
        ("Gold rim", (8, 5, 9), 1700, (1, .62, .28), 6, (0, 0, 2.8)),
    ):
        bpy.ops.object.light_add(type="AREA", location=loc)
        light = bpy.context.object
        light.name = "Lighting — " + name
        light.data.energy = energy
        light.data.shape = "DISK"
        light.data.size = size
        light.data.color = color
        look_at(light, target)


def build_camera(scene):
    target = Vector((0, .7, 2.25))
    bpy.ops.object.camera_add(location=(11.8, -17.8, 10))
    cam = bpy.context.object
    cam.name = "Camera — courtyard orbit"
    cam.data.lens = 48
    look_at(cam, target)
    scene.camera = cam
    for frame, angle in ((START, -4), (END, 7)):
        a = math.radians(angle)
        cam.location = (11.8*math.cos(a) + 17.8*math.sin(a),
                        11.8*math.sin(a) - 17.8*math.cos(a),
                        10 + (.18 if frame == END else 0))
        look_at(cam, target)
        cam.keyframe_insert(data_path="location", frame=frame)
        cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    if cam.animation_data and cam.animation_data.action:
        for fc in cam.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    m = {
        "cloth": material("Kiswah — midnight black", (.009, .014, .026), .12, .78),
        "roof": material("Roof — deep black", (.018, .024, .038), .08, .68),
        "seam": material("Cloth — subtle seams", (.055, .07, .09), .1, .7),
        "gold": material("Embroidery — polished gold", (.83, .49, .12), .78, .24),
        "door": material("Door — warm gold", (.72, .4, .075), .72, .28),
        "brass": material("Architecture — brass", (.56, .34, .12), .62, .34),
        "stone": material("Foundation — limestone", (.7, .69, .64), .08, .55),
        "ivory": material("Mosque — ivory stone", (.82, .77, .65), .12, .42),
        "sand": material("Mosque — sandstone", (.43, .39, .32), .08, .6),
        "shadow": material("Arcade — deep recess", (.055, .062, .075), .05, .85),
        "floor": material("Mataf — ivory marble", (.61, .62, .61), .14, .32),
        "inlay": material("Mataf — etched inlay", (.86, .84, .75), .25, .35, .16),
        "marker": material("Mataf — marker", (.95, .88, .66), .18, .3, .6),
        "glass": material("Maqam — amber glass", (.48, .28, .08), .35, .2),
        "sky": material("Night — navy backdrop", (.006, .015, .038), 0, 1),
        "star": material("Night — star light", (.72, .83, 1), 0, .3, 2),
    }
    build_courtyard(m)
    build_kaaba(m)
    build_courtyard_details(m)
    build_arcade(m)
    build_sky(m)
    for i, x in enumerate((-8.5, -3.8, 3.8, 8.5), 1):
        build_minaret(x, 6.55, i, m)
    build_lighting(m)
    scene = bpy.context.scene
    build_camera(scene)
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = START, END
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    scene.frame_set(1)
    blend_path = OUT / "kaaba_courtyard.blend"
    if SAVE_BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    if STILL:
        scene.render.filepath = str(OUT / "kaaba_courtyard.png")
        bpy.ops.render.render(write_still=True)
    if ANIMATION:
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.filepath = str(OUT / "kaaba_orbit.mp4")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
