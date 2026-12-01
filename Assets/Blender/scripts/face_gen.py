"""Anime faces for the square-head character + export of the character kit (hair + faces) to one GLB.

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/face_gen.py").read())
  - builds scene "FaceGen": 6 cube heads, each with a face (and the Fluffy hair from hair_gen.py)
  - FG_EXPORT = True in the exec globals also writes Assets/Blender/CharacterKit/character_kit.glb

Space: ROBLOX head-local (head centre at origin, +X = character's right, +Y up, -Z = front, studs).
Faces are thin extruded 2D shapes layered on the front of the 1.2 cube (front plane z = -0.6).
Authoring is done for the eye on the character's RIGHT (x > 0) and mirrored.
Brows are tinted with the hair colour in game (CharacterLook tint "Hair").
"""
import math
import os

import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "CharacterKit")
FRONT = -0.6

LASH = (26, 22, 30)
IRIS = (48, 36, 44)
IRIS_LO = (128, 92, 78)
WHITE = (250, 250, 252)
MOUTH = (112, 46, 52)
BLUSH = (236, 150, 140)


def prism(pts, layer, depth=0.012):
    """2D outline (x, y) -> thin slab whose front sits `layer` in front of the head face"""
    zf = FRONT - 0.004 - layer
    zb = zf + depth
    n = len(pts)
    # keep counter-clockwise when seen from the front (-Z): front faces point to -Z
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if area > 0:  # seen from -Z, +X is to the viewer's LEFT, so flip
        pts = list(reversed(pts))
    verts = [Vector((x, y, zf)) for x, y in pts] + [Vector((x, y, zb)) for x, y in pts]
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, n + i, n + j, j])
    return verts, faces


def mirror(pts):
    return [(-x, y) for x, y in pts]


def ellipse(cx, cy, rx, ry, seg=10, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / seg), cy + ry * math.sin(a0 + (a1 - a0) * i / seg))
            for i in range(seg + (0 if a1 - a0 >= 2 * math.pi - 1e-6 else 1))]


def bar(x0, y0, x1, y1, t0, t1=None):
    """tapered stroke from (x0, y0) to (x1, y1), thickness t0 -> t1"""
    t1 = t0 if t1 is None else t1
    d = Vector((x1 - x0, y1 - y0)).normalized()
    nx, ny = -d.y, d.x
    return [(x0 + nx * t0 / 2, y0 + ny * t0 / 2), (x1 + nx * t1 / 2, y1 + ny * t1 / 2),
            (x1 - nx * t1 / 2, y1 - ny * t1 / 2), (x0 - nx * t0 / 2, y0 - ny * t0 / 2)]


def arc_stroke(cx, cy, rx, ry, a0, a1, t, seg=8):
    outer = ellipse(cx, cy, rx + t / 2, ry + t / 2, seg, a0, a1)
    inner = ellipse(cx, cy, rx - t / 2, ry - t / 2, seg, a0, a1)
    return outer + list(reversed(inner))


class Part:
    def __init__(self, name, color, tint=None):
        self.name, self.color, self.tint = name, color, tint
        self.v, self.f = [], []

    def add(self, geo):
        base = len(self.v)
        self.v += geo[0]
        self.f += [[i + base for i in f] for f in geo[1]]


def both(part, pts, layer, depth=0.012):
    part.add(prism(pts, layer, depth))
    part.add(prism(mirror(pts), layer, depth))


def eye_set(lash, iris, iris_lo, light, lower, closed=False):
    """returns pieces for both eyes. iris = (x0, x1, y0, y1)."""
    return lash, iris, iris_lo, light, lower


def face(name, spec):
    """spec: dict of piece -> list of (pts, mirrored?)"""
    parts = {}
    # Iris / IrisLight are recoloured in game with the chosen eye colour (tints "Eye" / "EyeLight")
    for key, color, tint, layer in [("Iris", IRIS, "Eye", 0.0), ("IrisLight", IRIS_LO, "EyeLight", 0.004),
                                    ("Shine", WHITE, None, 0.012), ("Lash", LASH, None, 0.008),
                                    ("Brow", (40, 34, 40), "Hair", 0.004), ("Mouth", MOUTH, None, 0.002),
                                    ("Blush", BLUSH, None, 0.0)]:
        items = spec.get(key)
        if not items:
            continue
        p = Part(f"Face_{name}_{key}", color, tint)
        for pts, sym in items:
            if key in EYE_KEYS:  # bigger, bolder anime eyes: scale about each eye's centre
                pts = [((abs(x) - 0.27) * EYE_SCALE + 0.27) * (1 if x >= 0 else -1) for x, _ in pts], pts
                pts = list(zip(pts[0], [(y - 0.02) * EYE_SCALE + 0.0 for _, y in pts[1]]))
            if sym:
                both(p, pts, layer)
            else:
                p.add(prism(pts, layer))
        parts[key] = p
    return list(parts.values())


EYE_KEYS = ("Lash", "Iris", "IrisLight", "Shine")
EYE_SCALE = 1.22


def iris_shape(x0, x1, y0, y1):
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    return ellipse(cx, cy, rx, ry, 12)


def faces():
    F = {}
    # 1) Calm: sharp, slightly narrow handsome eyes
    F["Calm"] = face("Calm", {
        "Lash": [([(0.13, 0.085), (0.37, 0.125), (0.45, 0.075), (0.39, 0.165), (0.13, 0.128)], True)],
        "Iris": [(iris_shape(0.19, 0.335, -0.1, 0.12), True)],
        "IrisLight": [(iris_shape(0.21, 0.315, -0.09, -0.01), True)],
        "Shine": [(ellipse(0.29, 0.05, 0.022, 0.03, 6), True)],
        "Brow": [(bar(0.12, 0.25, 0.41, 0.285, 0.04, 0.022), True)],
        "Mouth": [(bar(-0.06, -0.3, 0.06, -0.3, 0.025), False)],
    })
    # 2) Bright: big round eyes, two shines, small open smile
    F["Bright"] = face("Bright", {
        "Lash": [(arc_stroke(0.26, 0.0, 0.14, 0.16, math.radians(20), math.radians(160), 0.045), True),
                 (bar(0.38, 0.06, 0.44, 0.1, 0.03, 0.01), True)],
        "Iris": [(iris_shape(0.17, 0.35, -0.15, 0.13), True)],
        "IrisLight": [(iris_shape(0.19, 0.33, -0.14, -0.03), True)],
        "Shine": [(ellipse(0.30, 0.06, 0.03, 0.04, 6), True), (ellipse(0.215, -0.08, 0.016, 0.016, 5), True)],
        "Brow": [(arc_stroke(0.26, 0.2, 0.13, 0.06, math.radians(30), math.radians(150), 0.03), True)],
        "Mouth": [([(-0.07, -0.27), (0.07, -0.27), (0.0, -0.335)], False)],
    })
    # 3) Cool: half-lidded, straight low brows, smirk
    F["Cool"] = face("Cool", {
        "Lash": [([(0.12, 0.05), (0.43, 0.075), (0.43, 0.115), (0.12, 0.095)], True)],
        "Iris": [([(0.2, 0.06), (0.33, 0.06), (0.34, -0.02), (0.3, -0.08), (0.23, -0.08), (0.19, -0.02)], True)],
        "IrisLight": [([(0.215, -0.02), (0.32, -0.02), (0.29, -0.07), (0.24, -0.07)], True)],
        "Shine": [([(0.28, 0.035), (0.31, 0.035), (0.31, 0.005), (0.28, 0.005)], True)],
        "Brow": [(bar(0.11, 0.2, 0.42, 0.21, 0.045, 0.03), True)],
        "Mouth": [(bar(-0.07, -0.31, 0.06, -0.285, 0.025, 0.02), False)],
    })
    # 4) Fierce: steep angry lash line, small iris, sharp V brows, flat mouth
    F["Fierce"] = face("Fierce", {
        "Lash": [([(0.12, 0.05), (0.38, 0.15), (0.46, 0.15), (0.39, 0.19), (0.12, 0.095)], True)],
        "Iris": [([(0.2, 0.08), (0.33, 0.13), (0.34, 0.0), (0.3, -0.07), (0.24, -0.07), (0.2, -0.01)], True)],
        "IrisLight": [([(0.215, -0.01), (0.32, -0.01), (0.29, -0.06), (0.245, -0.06)], True)],
        "Shine": [(ellipse(0.295, 0.07, 0.018, 0.022, 5), True)],
        "Brow": [(bar(0.11, 0.18, 0.42, 0.29, 0.05, 0.025), True)],
        "Mouth": [(bar(-0.08, -0.3, 0.08, -0.3, 0.03), False), (bar(0.08, -0.3, 0.11, -0.32, 0.025), False),
                  (bar(-0.08, -0.3, -0.11, -0.32, 0.025), False)],
    })
    # 5) Gentle: droopy soft eyes, raised curved brows, warm smile, light blush
    F["Gentle"] = face("Gentle", {
        "Lash": [([(0.13, 0.13), (0.36, 0.12), (0.45, 0.05), (0.37, 0.16), (0.13, 0.17)], True)],
        "Iris": [(iris_shape(0.19, 0.33, -0.1, 0.13), True)],
        "IrisLight": [(iris_shape(0.205, 0.315, -0.09, 0.0), True)],
        "Shine": [(ellipse(0.285, 0.06, 0.024, 0.03, 6), True)],
        "Brow": [(arc_stroke(0.27, 0.22, 0.14, 0.06, math.radians(25), math.radians(155), 0.028), True)],
        "Mouth": [(arc_stroke(0.0, -0.25, 0.08, 0.05, math.radians(200), math.radians(340), 0.025), False)],
        "Blush": [(bar(0.22, -0.16, 0.36, -0.16, 0.035), True)],
    })
    # 6) Wink: character's right eye closed (^), left eye open, sly smirk
    F["Wink"] = face("Wink", {
        "Lash": [(arc_stroke(0.27, -0.02, 0.12, 0.09, math.radians(15), math.radians(165), 0.04), False),
                 (mirror([(0.13, 0.085), (0.37, 0.125), (0.45, 0.075), (0.39, 0.165), (0.13, 0.128)]), False)],
        "Iris": [(mirror(iris_shape(0.19, 0.335, -0.1, 0.12)), False)],
        "IrisLight": [(mirror(iris_shape(0.21, 0.315, -0.09, -0.01)), False)],
        "Shine": [(mirror(ellipse(0.29, 0.05, 0.022, 0.03, 6)), False)],
        "Brow": [(bar(0.12, 0.23, 0.41, 0.25, 0.04, 0.022), False), (mirror(bar(0.12, 0.26, 0.41, 0.3, 0.04, 0.022)), False)],
        "Mouth": [(bar(-0.07, -0.3, 0.05, -0.3, 0.025), False), (bar(0.05, -0.3, 0.1, -0.265, 0.025, 0.018), False)],
    })
    return F


FACE_ORDER = ["Calm", "Bright", "Cool", "Fierce", "Gentle", "Wink"]


# ---------------------------------------------------------------- Blender
def to_bl(v, off=(0, 0, 0)):  # roblox (x, y, z) -> blender (-x, z, y)
    return Vector((-v.x + off[0], v.z + off[1], v.y + off[2]))


def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = tuple((c / 255) ** 2.2 for c in rgb)
    bsdf.inputs["Base Color"].default_value = (*lin, 1)
    bsdf.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*lin, 1)
    return m


def make_obj(name, verts, faces_, material, coll, off=(0, 0, 0), center=True):
    pts = [to_bl(Vector(v), off) for v in verts]
    c = sum(pts, Vector()) / len(pts) if center else Vector(off)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - c for p in pts], [], faces_)
    me.validate()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location = c
    coll.objects.link(ob)
    return ob


def cube(s, at=(0, 0, 0)):
    h = s / 2
    v = [Vector((at[0] + x, at[1] + y, at[2] + z)) for x in (-h, h) for y in (-h, h) for z in (-h, h)]
    f = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    return v, f


def load_hair():
    ns = {"HG_NO_RUN": True}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "hair_gen.py"), encoding="utf-8").read(), ns)
    return ns["style_fluffy"]()


def build_preview():
    scn = bpy.data.scenes.get("FaceGen") or bpy.data.scenes.new("FaceGen")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    coll = scn.collection
    F = faces()
    hair = load_hair()
    skin = mat("FG_Skin", (255, 224, 196), 0.7)
    hair_m = mat("FG_Hair", (38, 34, 40), 0.45)
    for i, name in enumerate(FACE_ORDER):
        off = ((2.5 - i) * 1.9, 0, 3.0)
        make_obj(f"FG_Head_{name}", *cube(1.2), skin, coll, off)
        make_obj(f"FG_Hair_{name}", hair.v, hair.f, hair_m, coll, off)
        for p in F[name]:
            col = (38, 34, 40) if p.tint == "Hair" else p.color
            make_obj(f"FG_{p.name}", p.v, p.f, mat("FG_" + p.name.split("_")[-1] + "_m", col), coll, off)
    if not scn.world:
        scn.world = bpy.data.worlds.new("FG_World")
    sun = bpy.data.objects.new("FG_Sun", bpy.data.lights.new("FG_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(60), 0, math.radians(-20))
    coll.objects.link(sun)
    return scn


def export_kit():
    """one GLB: Hair_Fluffy + every face piece + 3 anchor markers (head centre, +X, -Z) for alignment in Studio"""
    scn = bpy.data.scenes.get("KitExport") or bpy.data.scenes.new("KitExport")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    coll = scn.collection
    grey = mat("KIT_grey", (200, 200, 200))
    hair = load_hair()
    make_obj("Hair_Fluffy", hair.v, hair.f, mat("KIT_Hair_Fluffy", (200, 200, 200)), coll)
    for name, parts in faces().items():
        for p in parts:
            make_obj(p.name, p.v, p.f, mat("KIT_" + p.name, p.color), coll)
    for nm, at in [("Anchor_O", (0, 0, 0)), ("Anchor_X", (1.0, 0, 0)), ("Anchor_F", (0, 0, -1.0))]:
        make_obj(nm, *cube(0.06, at), grey, coll)
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "character_kit.glb")
    prev = bpy.context.window.scene
    bpy.context.window.scene = scn
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=False, export_apply=True,
                              export_animations=False, export_cameras=False, export_lights=False)
    bpy.context.window.scene = prev
    tris = sum(len(o.data.polygons) for o in scn.objects if o.type == "MESH")
    print("exported", path, "objects", len(scn.objects), "faces", tris)
    return path


if not globals().get("FG_NO_RUN"):
    build_preview()
    if globals().get("FG_EXPORT"):
        export_kit()
