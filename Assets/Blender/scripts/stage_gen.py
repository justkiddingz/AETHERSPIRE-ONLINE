"""Character-menu stage: tiered stone dais with gold + rune inlays, a rune arch behind the character and
crystal clusters that stay BEHIND the character (never between the camera and the face).

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/stage_gen.py").read())
  - scene "StageGen" preview (with a stand-in character)
  - SG_EXPORT = True in the exec globals also writes Assets/Blender/CharacterKit/menu_stage.glb + .json

Space: ROBLOX (+X right of the character, +Y up, -Z = toward the camera / the character's front).
The top of the dais is y = 0 at the origin, where the character stands.
Object names: S__<Material>__<Piece>__<n>; Material "Neon" pieces glow in game.
"""
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "CharacterKit")

STONE_D = (66, 62, 76)
STONE_M = (92, 88, 102)
STONE_L = (126, 122, 136)
STONE_TOP = (140, 136, 150)
GOLD = (214, 170, 72)
RUNE = (120, 205, 255)
CRYSTAL = (110, 190, 255)
CRYSTAL_DEEP = (70, 120, 230)
MOSS = (86, 120, 70)


class Geo:
    def __init__(self):
        self.v, self.f = [], []

    def add(self, verts, faces):
        b = len(self.v)
        self.v += verts
        self.f += [[i + b for i in f] for f in faces]


def xf(verts, M):
    return [(M @ Vector((*v, 1))).to_3d() for v in verts]


def cylinder(r_top, r_bot, y0, y1, seg=16, rot=0.0):
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg + rot
        verts.append(Vector((math.sin(a) * r_bot, y0, -math.cos(a) * r_bot)))
    for i in range(seg):
        a = 2 * math.pi * i / seg + rot
        verts.append(Vector((math.sin(a) * r_top, y1, -math.cos(a) * r_top)))
    for i in range(seg):
        j = (i + 1) % seg
        faces.append([i, j, seg + j, seg + i])
    faces.append(list(range(seg - 1, -1, -1)))
    faces.append(list(range(seg, 2 * seg)))
    return verts, faces


def annulus(r0, r1, y0, y1, seg=32, a0=0.0, a1=2 * math.pi):
    """ring (or an arc segment of one) extruded between y0 and y1"""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    n = seg if full else seg + 1
    verts = []
    for y in (y0, y1):
        for r in (r0, r1):
            for i in range(n):
                a = a0 + (a1 - a0) * i / seg
                verts.append(Vector((math.sin(a) * r, y, -math.cos(a) * r)))
    def V(layer, ring, i):
        return layer * 2 * n + ring * n + (i % n)
    faces = []
    m = seg if full else seg
    for i in range(m):
        j = i + 1
        faces.append([V(1, 0, i), V(1, 1, i), V(1, 1, j), V(1, 0, j)])  # top
        faces.append([V(0, 0, j), V(0, 1, j), V(0, 1, i), V(0, 0, i)])  # bottom
        faces.append([V(0, 1, i), V(0, 1, j), V(1, 1, j), V(1, 1, i)])  # outer
        faces.append([V(1, 0, i), V(1, 0, j), V(0, 0, j), V(0, 0, i)])  # inner
    if not full:
        for i, s in ((0, 1), (seg, -1)):
            q = [V(0, 0, i), V(0, 1, i), V(1, 1, i), V(1, 0, i)]
            faces.append(q if s > 0 else list(reversed(q)))
    return verts, faces


def box(size, at=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel:
        try:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES")
        except TypeError:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, vertex_only=False)
    bm.verts.ensure_lookup_table()
    r = [math.radians(a) for a in rot]
    M = Matrix.Translation(at) @ Matrix.Rotation(r[0], 4, "X") @ Matrix.Rotation(r[1], 4, "Y") @ Matrix.Rotation(r[2], 4, "Z")
    verts = xf([tuple(v.co) for v in bm.verts], M)
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return verts, faces


def crystal(base, height, radius, tilt=(0, 0), seg=6):
    """elongated hexagonal crystal with a pointed tip"""
    verts = [Vector((0, 0, 0))]
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append(Vector((math.cos(a) * radius, height * 0.12, math.sin(a) * radius)))
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append(Vector((math.cos(a) * radius * 0.92, height * 0.78, math.sin(a) * radius * 0.92)))
    verts.append(Vector((0, height, 0)))
    faces = []
    for i in range(seg):
        j = (i % seg) + 1
        k = ((i + 1) % seg) + 1
        faces.append([0, k, j])
        faces.append([j, k, k + seg, j + seg])
        faces.append([j + seg, k + seg, 2 * seg + 1])
    M = (Matrix.Translation(base) @ Matrix.Rotation(math.radians(tilt[1]), 4, "Y")
         @ Matrix.Rotation(math.radians(tilt[0]), 4, "Z"))
    return xf([tuple(v) for v in verts], M), faces


def rock(center, size, seed):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0] * (0.85 + rnd.random() * 0.3), v.co.y * size[1] * (0.85 + rnd.random() * 0.3),
                       v.co.z * size[2] * (0.85 + rnd.random() * 0.3)))
    bm.verts.ensure_lookup_table()
    verts = xf([tuple(v.co) for v in bm.verts], Matrix.Translation(center))
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return verts, faces


# ---------------------------------------------------------------- the stage
def build_pieces():
    P = []  # (material, piece, color, Geo)

    def piece(mat, name, color, *geos):
        g = Geo()
        for gv, gf in geos:
            g.add(gv, gf)
        P.append((mat, name, color, g))

    # tiered dais (16-sided, slight taper)
    piece("Slate", "Tier1", STONE_D, cylinder(7.0, 7.3, -1.8, -1.15, 16, math.pi / 16))
    piece("Slate", "Tier2", STONE_M, cylinder(6.1, 6.35, -1.15, -0.5, 16))
    piece("Slate", "Tier3", STONE_L, cylinder(5.15, 5.35, -0.5, -0.02, 16, math.pi / 16))
    piece("Slate", "TopFace", STONE_TOP, cylinder(4.95, 4.95, -0.03, 0.0, 32))
    # gold inlay rings + rune ring
    piece("Metal", "GoldRing", GOLD, annulus(4.25, 4.55, 0.0, 0.05, 48), annulus(5.15, 5.3, -0.06, 0.0, 48))
    piece("Neon", "RuneRing", RUNE, annulus(2.55, 2.68, 0.0, 0.035, 48))
    runes = Geo()
    for i in range(12):  # small rune marks between the rings
        a = 2 * math.pi * i / 12
        at = (math.sin(a) * 3.4, 0.02, -math.cos(a) * 3.4)
        runes.add(*box((0.18, 0.04, 0.55), at, (0, -math.degrees(a), 0)))
        runes.add(*box((0.4, 0.04, 0.12), (at[0], 0.02, at[2]), (0, -math.degrees(a), 0)))
    piece("Neon", "Runes", RUNE, (runes.v, runes.f))
    # glowing band around the middle tier
    piece("Neon", "TierGlow", RUNE, annulus(6.12, 6.2, -0.86, -0.78, 48))
    # front steps (toward the camera, -Z)
    piece("Slate", "Steps", STONE_M, box((3.4, 0.5, 1.0), (0, -1.55, -7.4), bevel=0.06),
          box((3.0, 0.5, 1.0), (0, -1.05, -6.6), bevel=0.06))
    # rune arch behind the character (frames it from the camera)
    arch = Geo()
    for x in (-3.9, 3.9):
        arch.add(*box((0.9, 6.4, 0.9), (x, 3.2, 3.8), bevel=0.08))
        arch.add(*box((1.3, 0.45, 1.3), (x, 0.22, 3.8), bevel=0.06))
        arch.add(*box((1.2, 0.35, 1.2), (x, 6.5, 3.8), bevel=0.06))
    for i in range(9):  # arch voussoirs
        a0 = math.pi * i / 9
        a1 = math.pi * (i + 1) / 9
        am = (a0 + a1) / 2
        r = 3.9
        cx, cy = math.cos(am) * r, 6.65 + math.sin(am) * r
        arch.add(*box((0.95, 1.38, 0.95), (cx, cy, 3.8), (0, 0, math.degrees(am)), bevel=0.06))
    piece("Slate", "Arch", STONE_M, (arch.v, arch.f))
    glow = Geo()
    for x in (-3.9, 3.9):
        glow.add(*box((0.18, 4.6, 0.05), (x, 3.3, 3.8 - 0.47)))
    glow.add(*crystal(Vector((0, 10.35, 3.8)), 1.3, 0.38, (0, 0)))
    piece("Neon", "ArchRunes", RUNE, (glow.v, glow.f))
    # crystal clusters behind the character (z > 2.5), leaning outward
    cr = Geo()
    deep = Geo()
    for sx in (1, -1):
        base = Vector((sx * 5.6, -0.4, 3.0))
        for k, (dx, dz, h, r, tz) in enumerate([(0, 0, 3.6, 0.55, 8), (0.7, -0.5, 2.4, 0.4, 24), (-0.6, 0.6, 2.0, 0.36, -14),
                                                (0.4, 0.8, 1.5, 0.3, 30)]):
            g = cr if k % 2 == 0 else deep
            g.add(*crystal(base + Vector((sx * dx, 0, dz)), h, r, (-sx * tz, sx * 20)))
    piece("Neon", "Crystals", CRYSTAL, (cr.v, cr.f))
    piece("Glass", "CrystalsDeep", CRYSTAL_DEEP, (deep.v, deep.f))
    # rocks + moss around the base
    rk = Geo()
    moss = Geo()
    for i in range(14):
        a = 2 * math.pi * i / 14 + 0.2
        if abs(math.sin(a)) < 0.35 and math.cos(a) > 0:
            continue  # keep the steps clear
        r = 7.3 + (i % 3) * 0.3
        c = Vector((math.sin(a) * r, -1.6, -math.cos(a) * r))
        rk.add(*rock(c, (0.6 + (i % 2) * 0.3, 0.45, 0.55), i))
        if i % 2 == 0:
            moss.add(*rock(c + Vector((0, 0.35, 0)), (0.5, 0.12, 0.45), 100 + i))
    piece("Slate", "Rocks", STONE_D, (rk.v, rk.f))
    piece("Grass", "Moss", MOSS, (moss.v, moss.f))
    return P


# ---------------------------------------------------------------- Blender
def to_bl(v):
    return Vector((-v.x, v.z, v.y))


def mat(name, rgb, emit=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = tuple((c / 255) ** 2.2 for c in rgb)
    bsdf.inputs["Base Color"].default_value = (*lin, 1)
    bsdf.inputs["Roughness"].default_value = 0.8
    if emit:
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*lin, 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 3.0
    m.diffuse_color = (*lin, 1)
    return m


def add_obj(coll, name, verts, faces, material, lift=0.0):
    pts = [to_bl(Vector(v)) + Vector((0, 0, lift)) for v in verts]
    c = sum(pts, Vector()) / len(pts)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - c for p in pts], [], faces)
    me.validate()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location = c
    coll.objects.link(ob)
    return ob


def build_preview():
    scn = bpy.data.scenes.get("StageGen") or bpy.data.scenes.new("StageGen")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    coll = scn.collection
    for m_, name, color, g in build_pieces():
        add_obj(coll, f"SG_{name}", g.v, g.f, mat(f"SG_{name}", color, m_ == "Neon"), lift=1.8)
    # stand-in character (5.4 studs tall) at the origin
    add_obj(coll, "SG_Char", *box((1.4, 5.4, 0.85), (0, 2.7, 0)), mat("SG_char", (40, 60, 120)), lift=1.8)
    if not scn.world:
        scn.world = bpy.data.worlds.new("SG_World")
    sun = bpy.data.objects.new("SG_Sun", bpy.data.lights.new("SG_Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(20))
    coll.objects.link(sun)
    cam = bpy.data.objects.new("SG_Cam", bpy.data.cameras.new("SG_Cam"))
    coll.objects.link(cam)
    eye = to_bl(Vector((0, 3.6, -14))) + Vector((0, 0, 1.8))
    aim = to_bl(Vector((0, 2.3, 0))) + Vector((0, 0, 1.8))
    cam.location = eye
    cam.rotation_euler = (aim - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(45)
    scn.camera = cam


def export_stage():
    scn = bpy.data.scenes.get("StageExport") or bpy.data.scenes.new("StageExport")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    coll = scn.collection
    meta = {}
    for m_, name, color, g in build_pieces():
        nm = f"S__{m_}__{name}"
        add_obj(coll, nm, g.v, g.f, mat("SE_" + name, color))
        meta[nm] = {"material": m_, "color": list(color)}
    for nm, at in [("Anchor_O", (0, 0, 0)), ("Anchor_X", (1, 0, 0)), ("Anchor_F", (0, 0, -1))]:
        add_obj(coll, nm, *box((0.06, 0.06, 0.06), at), mat("SE_anchor", (255, 0, 255)))
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "menu_stage.glb")
    with bpy.context.temp_override(scene=scn, view_layer=scn.view_layers[0]):
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                                  export_apply=True, export_animations=False, export_cameras=False,
                                  export_lights=False)
    with open(os.path.join(OUT_DIR, "menu_stage.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    print("exported", path, len(meta))


build_preview()
if globals().get("SG_EXPORT"):
    export_stage()
