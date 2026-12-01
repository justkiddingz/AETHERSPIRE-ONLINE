"""Starter clothes for the standard blocky body: shirts (short / long sleeves), pants (shorts / long) and boots.

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/outfit_gen.py").read())
  -> scene "OutfitGen": 4 full characters (square head + Fluffy hair + a face) wearing every combination.

Each clothing piece is modelled in the LOCAL frame of the body part it is welded to (ROBLOX axes: +X = the
character's right, +Y up, -Z = front; origin = the body part's centre; studs). The clothes are separate
meshes worn OVER the body (not painted body parts), so they keep thickness, trims and seams.

Tints (recoloured in game by CharacterLook):  Shirt / ShirtDark (trim, 70 % of the shirt colour)
                                               Pants / PantsDark
Pieces without a tint keep their own colour (belt, buckle, boots).
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")

SIZES = {
    "Head": (1.2, 1.2, 1.2), "UpperTorso": (1.4, 1.44, 0.85), "LowerTorso": (1.4, 0.36, 0.85),
    "RightUpperArm": (0.7, 1.052, 0.85), "RightLowerArm": (0.7, 0.947, 0.85), "RightHand": (0.7, 0.27, 0.85),
    "LeftUpperArm": (0.7, 1.052, 0.85), "LeftLowerArm": (0.7, 0.947, 0.85), "LeftHand": (0.7, 0.27, 0.85),
    "RightUpperLeg": (0.7, 1.095, 0.85), "RightLowerLeg": (0.7, 1.074, 0.85), "RightFoot": (0.7, 0.27, 0.85),
    "LeftUpperLeg": (0.7, 1.095, 0.85), "LeftLowerLeg": (0.7, 1.074, 0.85), "LeftFoot": (0.7, 0.27, 0.85),
}
REST = {  # body part centres, HumanoidRootPart at the origin
    "LowerTorso": (0, -0.72, 0), "UpperTorso": (0, 0.18, 0), "Head": (0, 1.486, 0),
    "RightUpperArm": (1.05, 0.332, 0), "RightLowerArm": (1.05, -0.202, 0), "RightHand": (1.05, -0.766, 0),
    "LeftUpperArm": (-1.05, 0.332, 0), "LeftLowerArm": (-1.05, -0.202, 0), "LeftHand": (-1.05, -0.766, 0),
    "RightUpperLeg": (0.35, -1.279, 0), "RightLowerLeg": (0.35, -1.981, 0), "RightFoot": (0.35, -2.565, 0),
    "LeftUpperLeg": (-0.35, -1.279, 0), "LeftLowerLeg": (-0.35, -1.981, 0), "LeftFoot": (-0.35, -2.565, 0),
}
GROUND = 2.7

BELT = (78, 52, 36)
BUCKLE = (212, 172, 80)
BOOT = (74, 54, 42)
SOLE = (36, 30, 28)
LACE = (206, 194, 170)

SIDES = ("Right", "Left")


class Piece:
    def __init__(self, item, body, tint, color, geo, name):
        self.item, self.body, self.tint, self.color, self.name = item, body, tint, color, name
        self.v, self.f = geo


def rbox(size, at=(0, 0, 0), bevel=0.05, seg=2, taper=None):
    """rounded box; taper=(sx, sz) scales the bottom face (flares / narrows)"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        x, y, z = v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]
        if taper and v.co.y < 0:
            x *= taper[0]
            z *= taper[1]
        v.co = Vector((x, y, z))
    if bevel > 0:
        try:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=seg, affect="EDGES", profile=0.5)
        except TypeError:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=seg, vertex_only=False, profile=0.5)
    bm.verts.ensure_lookup_table()
    verts = [Vector((v.co.x + at[0], v.co.y + at[1], v.co.z + at[2])) for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return verts, faces


def merge(*geos):
    v, f = [], []
    for gv, gf in geos:
        b = len(v)
        v += gv
        f += [[i + b for i in face] for face in gf]
    return v, f


def collar_ring(y, w=0.66, d=0.52, t=0.09, h=0.08):
    """band around the neck hole on top of the shirt"""
    return merge(
        rbox((w, h, t), (0, y, -d / 2 + t / 2), 0.025),
        rbox((w, h, t), (0, y, d / 2 - t / 2), 0.025),
        rbox((t, h, d), (w / 2 - t / 2, y, 0), 0.025),
        rbox((t, h, d), (-w / 2 + t / 2, y, 0), 0.025),
    )


# ---------------------------------------------------------------- items
def shirt(long_sleeves):
    item = "ShirtLong" if long_sleeves else "ShirtShort"
    P = []
    # body of the shirt: a little bigger than the torso, hangs over the waist
    P.append(Piece(item, "UpperTorso", "Shirt", None, rbox((1.46, 1.5, 0.93), (0, -0.04, 0), 0.07, taper=(1.02, 1.02)), "Body"))
    P.append(Piece(item, "UpperTorso", "ShirtDark", None, rbox((1.5, 0.11, 0.97), (0, -0.74, 0), 0.03), "Hem"))
    P.append(Piece(item, "UpperTorso", "ShirtDark", None, collar_ring(0.74), "Collar"))
    # V placket on the chest + a pocket on the left breast
    P.append(Piece(item, "UpperTorso", "ShirtDark", None, merge(
        rbox((0.1, 0.36, 0.03), (-0.06, 0.52, -0.475), 0.012),
        rbox((0.1, 0.36, 0.03), (0.06, 0.52, -0.475), 0.012)), "Placket"))
    P.append(Piece(item, "UpperTorso", "ShirtDark", None, merge(
        rbox((0.32, 0.3, 0.03), (-0.36, 0.2, -0.475), 0.02),
        rbox((0.34, 0.06, 0.04), (-0.36, 0.34, -0.48), 0.015)), "Pocket"))
    for side in SIDES:
        if long_sleeves:
            P.append(Piece(item, side + "UpperArm", "Shirt", None, rbox((0.78, 1.1, 0.93), (0, 0.0, 0), 0.06), side + "Sleeve"))
            P.append(Piece(item, side + "LowerArm", "Shirt", None, rbox((0.76, 0.88, 0.91), (0, 0.04, 0), 0.06, taper=(1.04, 1.04)), side + "Forearm"))
            P.append(Piece(item, side + "LowerArm", "ShirtDark", None, rbox((0.82, 0.13, 0.97), (0, -0.37, 0), 0.03), side + "Cuff"))
        else:
            P.append(Piece(item, side + "UpperArm", "Shirt", None, rbox((0.8, 0.66, 0.95), (0, 0.23, 0), 0.07, taper=(1.05, 1.05)), side + "Sleeve"))
            P.append(Piece(item, side + "UpperArm", "ShirtDark", None, rbox((0.86, 0.11, 1.0), (0, -0.08, 0), 0.03), side + "Cuff"))
    return P


def pants(long_legs):
    item = "PantsLong" if long_legs else "PantsShort"
    P = [
        Piece(item, "LowerTorso", "Pants", None, rbox((1.46, 0.46, 0.93), (0, -0.02, 0), 0.05), "Hips"),
        Piece(item, "LowerTorso", None, BELT, rbox((1.5, 0.12, 0.97), (0, 0.07, 0), 0.03), "Belt"),
        Piece(item, "LowerTorso", None, BUCKLE, rbox((0.2, 0.15, 0.05), (0, 0.07, -0.49), 0.02), "Buckle"),
    ]
    for side in SIDES:
        if long_legs:
            P.append(Piece(item, side + "UpperLeg", "Pants", None, rbox((0.76, 1.14, 0.92), (0, 0.02, 0), 0.06), side + "Thigh"))
            P.append(Piece(item, side + "LowerLeg", "Pants", None, rbox((0.76, 0.98, 0.92), (0, 0.04, 0), 0.06, taper=(1.05, 1.05)), side + "Shin"))
            P.append(Piece(item, side + "LowerLeg", "PantsDark", None, rbox((0.82, 0.12, 0.98), (0, -0.42, 0), 0.03), side + "Hem"))
            P.append(Piece(item, side + "UpperLeg", "PantsDark", None, rbox((0.5, 0.26, 0.04), (0, -0.36, -0.47), 0.02), side + "KneePatch"))
        else:
            P.append(Piece(item, side + "UpperLeg", "Pants", None, rbox((0.78, 0.82, 0.93), (0, 0.15, 0), 0.06, taper=(1.05, 1.05)), side + "Thigh"))
            P.append(Piece(item, side + "UpperLeg", "PantsDark", None, rbox((0.84, 0.12, 0.98), (0, -0.25, 0), 0.03), side + "Cuff"))
            # boot shafts show with shorts (long pants cover them)
            P.append(Piece(item, side + "LowerLeg", None, BOOT, merge(
                rbox((0.78, 0.4, 0.92), (0, -0.33, 0), 0.05),
                rbox((0.82, 0.08, 0.96), (0, -0.12, 0), 0.025)), side + "BootShaft"))
    return P


def shoes():
    P = []
    for side in SIDES:
        P.append(Piece("Shoes", side + "Foot", None, BOOT, merge(
            rbox((0.76, 0.34, 0.98), (0, 0.04, -0.07), 0.07),
            rbox((0.72, 0.22, 0.2), (0, -0.02, -0.55), 0.08)), side + "Boot"))
        P.append(Piece("Shoes", side + "Foot", None, SOLE, rbox((0.8, 0.08, 1.08), (0, -0.13, -0.08), 0.03), side + "Sole"))
        P.append(Piece("Shoes", side + "Foot", None, LACE, rbox((0.22, 0.03, 0.42), (0, 0.215, -0.24), 0.01), side + "Laces"))
    return P


def all_items():
    return {"ShirtShort": shirt(False), "ShirtLong": shirt(True), "PantsShort": pants(False),
            "PantsLong": pants(True), "Shoes": shoes()}


# ---------------------------------------------------------------- preview
def to_bl(v, off):  # roblox -> blender (-x, z, y)
    return Vector((-v.x + off[0], v.z + off[1], v.y + off[2] + GROUND))


def mat(name, rgb, rough=0.75):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = tuple((c / 255) ** 2.2 for c in rgb)
    bsdf.inputs["Base Color"].default_value = (*lin, 1)
    bsdf.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*lin, 1)
    return m


def place(name, verts, faces, body, material, coll, off):
    c = Vector(REST[body])
    pts = [to_bl(Vector(v) + c, off) for v in verts]
    cen = sum(pts, Vector()) / len(pts)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - cen for p in pts], [], faces)
    me.validate()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location = cen
    coll.objects.link(ob)
    return ob


def dark(rgb, k=0.7):
    return tuple(int(c * k) for c in rgb)


def build_preview():
    items = all_items()
    ns = {"FG_NO_RUN": True}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "face_gen.py"), encoding="utf-8").read(), ns)
    hair = ns["load_hair"]()
    F = ns["faces"]()
    scn = bpy.data.scenes.get("OutfitGen") or bpy.data.scenes.new("OutfitGen")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    coll = scn.collection
    combos = [  # shirt item, pants item, shirt colour, pants colour, skin, hair colour, face
        ("ShirtShort", "PantsLong", (200, 40, 45), (46, 102, 202), (255, 224, 196), (38, 34, 40), "Calm"),
        ("ShirtLong", "PantsLong", (58, 158, 76), (62, 62, 70), (234, 184, 146), (232, 192, 112), "Bright"),
        ("ShirtShort", "PantsShort", (240, 140, 40), (38, 150, 142), (196, 140, 100), (165, 40, 45), "Fierce"),
        ("ShirtLong", "PantsShort", (82, 70, 190), (245, 186, 48), (124, 84, 62), (205, 210, 220), "Gentle"),
    ]
    for i, (sh, pa, sc, pc, skin, hc, fname) in enumerate(combos):
        off = ((1.5 - i) * 3.0, 0, 0)
        tints = {"Shirt": sc, "ShirtDark": dark(sc), "Pants": pc, "PantsDark": dark(pc), "Hair": hc}
        skin_m = mat(f"OG_skin{i}", skin)
        for body, size in SIZES.items():
            v, f = rbox(size, bevel=0.0 if body == "Head" else 0.02, seg=1)
            place(f"OG{i}_{body}", v, f, body, skin_m, coll, off)
        for item in (sh, pa, "Shoes"):
            for p in items[item]:
                col = tints[p.tint] if p.tint else p.color
                place(f"OG{i}_{item}_{p.name}", p.v, p.f, p.body, mat(f"OG_{col}", col), coll, off)
        place(f"OG{i}_Hair", hair.v, hair.f, "Head", mat(f"OG_hair{i}", hc, 0.45), coll, off)
        for fp in F[fname]:
            col = hc if fp.tint == "Hair" else fp.color
            place(f"OG{i}_{fp.name}", fp.v, fp.f, "Head", mat(f"OG_{col}", col), coll, off)
    if not scn.world:
        scn.world = bpy.data.worlds.new("OG_World")
    sun = bpy.data.objects.new("OG_Sun", bpy.data.lights.new("OG_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(55), 0, math.radians(-25))
    coll.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = "OG_Ground"
    g.data.materials.append(mat("OG_ground", (110, 130, 95)))
    return scn


# ---------------------------------------------------------------- export (hair + faces + clothes in one GLB)
def export_kit():
    """Writes Assets/Blender/CharacterKit/character_kit.glb + character_kit.json.
    Every piece is placed in the local frame of its body part (head-local for hair / faces), so in Studio
    Offset = AnchorFrame:ToObjectSpace(part.CFrame). Object names: K__<Kind>__<Item>__<Body>__<Tint>__<Piece>.
    Three anchor cubes give the frame: Anchor_O (origin), Anchor_X (+1 X = right), Anchor_F (-1 Z = front)."""
    import json
    ns = {"FG_NO_RUN": True}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "face_gen.py"), encoding="utf-8").read(), ns)
    F = ns["faces"]()
    scn = bpy.data.scenes.get("KitExport") or bpy.data.scenes.new("KitExport")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    coll = scn.collection
    meta = {}

    def add(name, verts, faces, tint, color):
        pts = [Vector((-v[0], v[2], v[1])) for v in verts]
        cen = sum(pts, Vector()) / len(pts)
        me = bpy.data.meshes.new(name)
        me.from_pydata([p - cen for p in pts], [], faces)
        me.validate()
        me.materials.append(mat("KIT_" + name, color or (200, 200, 200)))
        ob = bpy.data.objects.new(name, me)
        ob.location = cen
        coll.objects.link(ob)
        meta[name] = {"tint": tint or "", "color": list(color) if color else None}

    hns = {"HG_NO_RUN": True}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "hair_gen.py"), encoding="utf-8").read(), hns)
    for hid, fn in hns["STYLES"].items():
        hm = fn()
        add(f"K__Hair__{hid}__Head__Hair__Hair", hm.v, hm.f, "Hair", None)
    for fname, parts in F.items():
        for p in parts:
            piece = p.name.split("_")[-1]
            add(f"K__Faces__{fname}__Head__{p.tint or 'None'}__{piece}", p.v, p.f, p.tint, None if p.tint else p.color)
    for item, pieces in all_items().items():
        for p in pieces:
            add(f"K__Outfits__{item}__{p.body}__{p.tint or 'None'}__{p.name}", p.v, p.f, p.tint, None if p.tint else p.color)
    for nm, at in [("Anchor_O", (0, 0, 0)), ("Anchor_X", (1.0, 0, 0)), ("Anchor_F", (0, 0, -1.0))]:
        v, f = rbox((0.06, 0.06, 0.06), at, 0)
        add(nm, v, f, None, (255, 0, 255))
    out_dir = os.path.join(REPO, "Assets", "Blender", "CharacterKit")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "character_kit.glb")
    prev = bpy.context.window.scene
    bpy.context.window.scene = scn
    with bpy.context.temp_override(scene=scn, view_layer=scn.view_layers[0]):
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                                  export_apply=True, export_animations=False, export_cameras=False,
                                  export_lights=False, export_materials="EXPORT")
    bpy.context.window.scene = prev
    with open(os.path.join(out_dir, "character_kit.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scn.objects}
    print("exported", path, len(meta), "objects; max tris", max(tri.values()))
    return path


if globals().get("OG_EXPORT"):
    export_kit()
elif not globals().get("OG_NO_RUN"):
    build_preview()
    print("OutfitGen built")
