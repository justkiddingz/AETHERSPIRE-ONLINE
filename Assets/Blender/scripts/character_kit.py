"""Character creator kit: hairstyles, faces and starter outfits for the standard body.

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/character_kit.py").read())

Everything is authored in ROBLOX space, in the LOCAL frame of the body part a piece is welded to
(+X = character's right, +Y up, -Z = front, 1 unit = 1 stud). The standard body is the one the game
spawns (Config.Look.Body: default blocky parts, Height 0.9 / Width 0.7 / Depth 0.85): part sizes and
joint attachments below were measured in Studio.

Each piece is (body part, tint, colour, geometry). tint "Outfit" / "Hair" pieces are recoloured in game
(CharacterLook.Apply); others keep their colour. Brows use the hair colour.

Preview: scene "CharacterKit" - 4 mannequins (3 outfits + 1) wearing different hair / face / colours,
plus a row of 4 heads to compare hairstyles and faces.
Export (after approval): export_items() writes one GLB per item into Assets/Blender/CharacterKit/.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "CharacterKit")


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def A(x, y, z):  # CFrame.Angles order
    r = math.radians
    return Matrix.Rotation(r(x), 4, "X") @ Matrix.Rotation(r(y), 4, "Y") @ Matrix.Rotation(r(z), 4, "Z")


# ---------------------------------------------------------------- standard body (rest pose, HRP space)
SIZES = {
    "Head": (1.196, 1.203, 1.198), "UpperTorso": (1.4, 1.44, 0.85), "LowerTorso": (1.4, 0.36, 0.85),
    "RightUpperArm": (0.7, 1.052, 0.85), "RightLowerArm": (0.7, 0.947, 0.85), "RightHand": (0.7, 0.27, 0.85),
    "LeftUpperArm": (0.7, 1.052, 0.85), "LeftLowerArm": (0.7, 0.947, 0.85), "LeftHand": (0.7, 0.27, 0.85),
    "RightUpperLeg": (0.7, 1.095, 0.85), "RightLowerLeg": (0.7, 1.074, 0.85), "RightFoot": (0.7, 0.27, 0.85),
    "LeftUpperLeg": (0.7, 1.095, 0.85), "LeftLowerLeg": (0.7, 1.074, 0.85), "LeftFoot": (0.7, 0.27, 0.85),
}
REST = {  # body part centres with the HumanoidRootPart at the origin
    "LowerTorso": (0, -0.72, 0), "UpperTorso": (0, 0.18, 0), "Head": (0, 1.486, 0),
    "RightUpperArm": (1.05, 0.332, 0), "RightLowerArm": (1.05, -0.202, 0), "RightHand": (1.05, -0.766, 0),
    "LeftUpperArm": (-1.05, 0.332, 0), "LeftLowerArm": (-1.05, -0.202, 0), "LeftHand": (-1.05, -0.766, 0),
    "RightUpperLeg": (0.35, -1.279, 0), "RightLowerLeg": (0.35, -1.981, 0), "RightFoot": (0.35, -2.565, 0),
    "LeftUpperLeg": (-0.35, -1.279, 0), "LeftLowerLeg": (-0.35, -1.981, 0), "LeftFoot": (-0.35, -2.565, 0),
}
GROUND = 2.7  # HRP centre height above the ground

# colours (0-255)
DARK = (32, 28, 34)
WHITE = (250, 250, 250)
MOUTH = (110, 42, 48)
LEATHER = (92, 60, 38)
LEATHER_D = (62, 42, 30)
BOOT = (78, 54, 38)
PANTS = (56, 50, 48)
METAL = (150, 156, 168)
GOLD = (214, 170, 72)
CREAM = (226, 212, 182)
SHIRT = (204, 188, 152)


# ---------------------------------------------------------------- geometry helpers (roblox local space)
class Piece:
    def __init__(self, body, tint, color, verts, faces, name):
        self.body, self.tint, self.color, self.verts, self.faces, self.name = body, tint, color, verts, faces, name


def _bm_to_lists(bm, M):
    bm.verts.ensure_lookup_table()
    verts = [(M @ Vector((v.co.x, v.co.y, v.co.z, 1))).to_3d() for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    return verts, faces


def box(size, at=(0, 0, 0), rot=(0, 0, 0), bevel=0.04):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        try:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", profile=0.5)
        except TypeError:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, vertex_only=False, profile=0.5)
    out = _bm_to_lists(bm, T(*at) @ A(*rot))
    bm.free()
    return out


def cone(r1, r2, h, at=(0, 0, 0), rot=(0, 0, 0), seg=4):
    """axis along +Y from the base (at) to the tip"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    # bmesh cone: axis Z centred -> move base to 0, rotate Z->Y
    M = T(*at) @ A(*rot) @ Matrix.Rotation(math.radians(-90), 4, "X") @ T(0, 0, h / 2)
    out = _bm_to_lists(bm, M)
    bm.free()
    return out


def merge(*parts):
    verts, faces = [], []
    for v, f in parts:
        base = len(verts)
        verts += v
        faces += [[i + base for i in face] for face in f]
    return verts, faces


def P(body, tint, color, geo, name):
    return Piece(body, tint, color, geo[0], geo[1], name)


SIDES = (("Right", 1), ("Left", -1))

# ---------------------------------------------------------------- HAIR (Head local; head is ~1.2 cube)
FZ = -0.6  # front of the head


def hair_cap(front_y=0.42):
    return merge(
        box((1.34, 0.4, 1.34), (0, 0.62, 0.03), bevel=0.1),          # top
        box((1.34, 0.98, 0.34), (0, 0.17, 0.5), bevel=0.08),          # back
        box((0.2, 0.62, 1.02), (0.63, 0.3, 0.12), bevel=0.06),        # right side
        box((0.2, 0.62, 1.02), (-0.63, 0.3, 0.12), bevel=0.06),       # left side
        box((1.3, 0.2, 0.2), (0, front_y + 0.12, FZ - 0.02), bevel=0.05),  # hairline
    )


def hair_items():
    items = {}
    # 1) Spiky: anime spikes on top and back, three bangs
    spikes = []
    for (x, z, h, rx, rz) in [(-0.38, 0.05, 0.55, 10, 22), (0, -0.1, 0.62, 5, 0), (0.38, 0.05, 0.55, 10, -22),
                              (-0.24, 0.42, 0.5, 40, 14), (0.24, 0.42, 0.5, 40, -14), (0, 0.55, 0.48, 60, 0),
                              (-0.56, 0.3, 0.42, 25, 50), (0.56, 0.3, 0.42, 25, -50)]:
        spikes.append(cone(0.22, 0, h, (x, 0.74, z), (rx, 0, rz)))
    for x, rz in [(-0.3, -12), (0.02, 4), (0.32, 14)]:
        spikes.append(cone(0.16, 0, 0.42, (x, 0.52, FZ - 0.06), (180 - 15, 0, rz)))
    items["Spiky"] = [P("Head", "Hair", DARK, merge(hair_cap(), *spikes), "Hair")]
    # 2) Swept: big side-swept fringe falling to the character's left
    swept = merge(
        hair_cap(),
        box((1.0, 0.34, 0.26), (0.12, 0.5, FZ - 0.06), (0, 0, -14), bevel=0.08),
        cone(0.2, 0, 0.62, (-0.36, 0.5, FZ - 0.08), (180, 0, -28)),
        cone(0.17, 0, 0.45, (-0.05, 0.44, FZ - 0.08), (180, 0, -18)),
        box((1.2, 0.3, 0.9), (0.06, 0.82, 0.0), (0, 0, -6), bevel=0.1),  # volume on top
    )
    items["Swept"] = [P("Head", "Hair", DARK, swept, "Hair")]
    # 3) Ponytail: slicked cap, side locks, band and a long tail
    tail = merge(
        hair_cap(front_y=0.46),
        box((0.14, 0.62, 0.16), (0.55, 0.02, -0.48), bevel=0.04),
        box((0.14, 0.62, 0.16), (-0.55, 0.02, -0.48), bevel=0.04),
        box((0.38, 0.5, 0.4), (0, 0.38, 0.78), (-30, 0, 0), bevel=0.1),
        box((0.34, 0.62, 0.34), (0, -0.05, 0.92), (-12, 0, 0), bevel=0.1),
        box((0.28, 0.55, 0.28), (0, -0.6, 0.98), (-6, 0, 0), bevel=0.08),
        cone(0.16, 0, 0.42, (0, -0.86, 1.0), (180, 0, 0)),
    )
    band = box((0.44, 0.12, 0.44), (0, 0.55, 0.72), (-30, 0, 0), bevel=0.03)
    items["Ponytail"] = [P("Head", "Hair", DARK, tail, "Hair"), P("Head", None, GOLD, band, "Band")]
    # 4) Bob: rounded cut to the jaw with straight bangs
    bob = merge(
        box((1.38, 0.42, 1.38), (0, 0.62, 0.03), bevel=0.14),
        box((1.38, 1.06, 0.36), (0, 0.1, 0.52), bevel=0.1),
        box((0.24, 1.02, 1.08), (0.65, 0.06, 0.08), bevel=0.08),
        box((0.24, 1.02, 1.08), (-0.65, 0.06, 0.08), bevel=0.08),
        box((1.3, 0.34, 0.22), (0, 0.46, FZ - 0.04), bevel=0.06),
    )
    items["Bob"] = [P("Head", "Hair", DARK, bob, "Hair")]
    return items


# ---------------------------------------------------------------- FACES (Head local, on the front)
EZ = FZ - 0.015  # feature depth


def feat(w, h, x, y, rz=0, d=0.04, z=EZ):
    return box((w, h, d), (x, y, z), (0, 0, rz), bevel=0.01)


def face_items():
    items = {}
    # +X is the character's right (viewer's left). Brows: rotation +rz on the right brow lowers its inner end.
    # 1) Brave
    items["Brave"] = [
        P("Head", None, DARK, merge(feat(0.15, 0.24, 0.24, 0.05), feat(0.15, 0.24, -0.24, 0.05)), "Eyes"),
        P("Head", None, WHITE, merge(feat(0.06, 0.06, 0.21, 0.11, d=0.05, z=EZ - 0.01),
                                     feat(0.06, 0.06, -0.27, 0.11, d=0.05, z=EZ - 0.01)), "Glint"),
        P("Head", "Hair", DARK, merge(feat(0.3, 0.07, 0.25, 0.27, 10), feat(0.3, 0.07, -0.25, 0.27, -10)), "Brows"),
        P("Head", None, MOUTH, feat(0.24, 0.05, 0, -0.26), "Mouth"),
    ]
    # 2) Calm: closed smiling eyes (^ ^), soft brows, small smile
    def caret(x):
        return merge(feat(0.14, 0.045, x - 0.055, 0.06, 28), feat(0.14, 0.045, x + 0.055, 0.06, -28))
    items["Calm"] = [
        P("Head", None, DARK, merge(caret(0.24), caret(-0.24)), "Eyes"),
        P("Head", "Hair", DARK, merge(feat(0.26, 0.05, 0.25, 0.27, -6), feat(0.26, 0.05, -0.25, 0.27, 6)), "Brows"),
        P("Head", None, MOUTH, merge(feat(0.12, 0.045, 0, -0.28), feat(0.08, 0.045, 0.085, -0.255, -30),
                                     feat(0.08, 0.045, -0.085, -0.255, 30)), "Mouth"),
    ]
    # 3) Fierce: narrow angled eyes, heavy V brows, frown, a scar
    items["Fierce"] = [
        P("Head", None, DARK, merge(feat(0.2, 0.11, 0.24, 0.05, 12), feat(0.2, 0.11, -0.24, 0.05, -12)), "Eyes"),
        P("Head", None, WHITE, merge(feat(0.05, 0.04, 0.2, 0.07, d=0.05, z=EZ - 0.01),
                                     feat(0.05, 0.04, -0.28, 0.07, d=0.05, z=EZ - 0.01)), "Glint"),
        P("Head", "Hair", DARK, merge(feat(0.34, 0.09, 0.24, 0.22, 20), feat(0.34, 0.09, -0.24, 0.22, -20)), "Brows"),
        P("Head", None, MOUTH, merge(feat(0.14, 0.045, 0, -0.26), feat(0.08, 0.045, 0.09, -0.285, 30),
                                     feat(0.08, 0.045, -0.09, -0.285, -30)), "Mouth"),
        P("Head", None, (170, 80, 80), feat(0.04, 0.3, -0.33, -0.12, 22), "Scar"),
    ]
    # 4) Cheerful: big eyes with two glints, raised brows, open grin
    items["Cheerful"] = [
        P("Head", None, DARK, merge(feat(0.19, 0.29, 0.24, 0.05), feat(0.19, 0.29, -0.24, 0.05)), "Eyes"),
        P("Head", None, WHITE, merge(feat(0.07, 0.07, 0.2, 0.12, d=0.05, z=EZ - 0.01),
                                     feat(0.04, 0.04, 0.28, 0.0, d=0.05, z=EZ - 0.01),
                                     feat(0.07, 0.07, -0.28, 0.12, d=0.05, z=EZ - 0.01),
                                     feat(0.04, 0.04, -0.2, 0.0, d=0.05, z=EZ - 0.01)), "Glint"),
        P("Head", "Hair", DARK, merge(feat(0.24, 0.05, 0.25, 0.34, -10), feat(0.24, 0.05, -0.25, 0.34, 10)), "Brows"),
        P("Head", None, (90, 30, 36), feat(0.3, 0.14, 0, -0.26), "Mouth"),
        P("Head", None, WHITE, feat(0.26, 0.04, 0, -0.205, d=0.05, z=EZ - 0.01), "Teeth"),
    ]
    return items


# ---------------------------------------------------------------- OUTFITS (each piece in its body part's frame)
def shell(body, grow=0.06, sy=None, y=0.0, sx=None):
    w, h, d = SIZES[body]
    return box((sx or (w + grow), sy or (h + grow), d + grow), (0, y, 0), bevel=0.05)


def common_legs(pants=PANTS, boot=BOOT):
    out = []
    for side, _ in SIDES:
        out.append(P(side + "UpperLeg", None, pants, shell(side + "UpperLeg", 0.05), side + "Pants"))
        out.append(P(side + "LowerLeg", None, boot, merge(
            shell(side + "LowerLeg", 0.08, sy=0.78, y=-0.15),
            box((0.84, 0.16, 0.99), (0, 0.27, 0), bevel=0.04)), side + "Boot"))
        out.append(P(side + "Foot", None, boot, box((0.78, 0.33, 1.0), (0, 0.02, -0.05), bevel=0.06), side + "BootFoot"))
    return out


def outfit_items():
    items = {}
    # 1) Swordsman: tunic + leather chest strap + belt, pauldron on the left shoulder, bracers, gloves
    sw = [
        P("UpperTorso", "Outfit", (150, 36, 42), shell("UpperTorso", 0.08), "Tunic"),
        P("UpperTorso", None, LEATHER, merge(
            box((0.22, 1.85, 0.06), (0.05, 0.0, -0.475), (0, 0, 38), bevel=0.02),
            box((0.22, 1.85, 0.06), (0.05, 0.0, 0.475), (0, 0, -38), bevel=0.02)), "Strap"),
        P("UpperTorso", None, GOLD, box((0.14, 0.14, 0.06), (0.05, 0.02, -0.5), bevel=0.02), "StrapBuckle"),
        P("LowerTorso", None, LEATHER, box((1.52, 0.26, 0.97), bevel=0.04), "Belt"),
        P("LowerTorso", None, GOLD, box((0.24, 0.2, 0.06), (0, 0, -0.5), bevel=0.02), "Buckle"),
        P("LeftUpperArm", None, METAL, merge(
            box((0.9, 0.34, 1.0), (-0.05, 0.42, 0), (0, 0, 14), bevel=0.06),
            box((0.84, 0.26, 0.94), (-0.04, 0.18, 0), (0, 0, 10), bevel=0.05)), "Pauldron"),
    ]
    for side, _ in SIDES:
        sw.append(P(side + "UpperArm", "Outfit", (150, 36, 42), shell(side + "UpperArm", 0.07, sy=0.62, y=0.23), side + "Sleeve"))
        sw.append(P(side + "LowerArm", None, LEATHER, shell(side + "LowerArm", 0.1, sy=0.56, y=-0.14), side + "Bracer"))
        sw.append(P(side + "Hand", None, LEATHER_D, shell(side + "Hand", 0.06), side + "Glove"))
        sw.append(P(side + "UpperLeg", "Outfit", (150, 36, 42), shell(side + "UpperLeg", 0.1, sy=0.5, y=0.3), side + "Skirt"))
    sw += common_legs()
    items["Swordsman"] = sw
    # 2) Wanderer: long coat to the knees, full sleeves with dark cuffs, cream scarf, buttons
    wd = [
        P("UpperTorso", "Outfit", (42, 62, 122), shell("UpperTorso", 0.09), "Coat"),
        P("UpperTorso", None, CREAM, merge(
            box((1.24, 0.3, 0.98), (0, 0.64, 0), bevel=0.08),
            box((0.26, 0.62, 0.1), (0.3, 0.2, -0.5), (0, 0, -8), bevel=0.03)), "Scarf"),
        P("UpperTorso", None, GOLD, merge(*[box((0.1, 0.1, 0.05), (-0.18, y, -0.5), bevel=0.015) for y in (0.1, -0.15, -0.4)]), "Buttons"),
        P("LowerTorso", "Outfit", (42, 62, 122), shell("LowerTorso", 0.1), "CoatWaist"),
        P("LowerTorso", None, LEATHER_D, box((1.52, 0.14, 0.99), (0, 0.06, 0), bevel=0.03), "Belt"),
    ]
    for side, _ in SIDES:
        wd.append(P(side + "UpperArm", "Outfit", (42, 62, 122), shell(side + "UpperArm", 0.07), side + "Sleeve"))
        wd.append(P(side + "LowerArm", "Outfit", (42, 62, 122), shell(side + "LowerArm", 0.09), side + "Forearm"))
        wd.append(P(side + "LowerArm", None, LEATHER_D, box((0.86, 0.18, 1.0), (0, -0.39, 0), bevel=0.04), side + "Cuff"))
        wd.append(P(side + "UpperLeg", "Outfit", (42, 62, 122), shell(side + "UpperLeg", 0.12), side + "CoatTail"))
        wd.append(P(side + "LowerLeg", "Outfit", (42, 62, 122), shell(side + "LowerLeg", 0.13, sy=0.34, y=0.38), side + "CoatHem"))
    wd += common_legs()
    items["Wanderer"] = wd
    # 3) Ranger: open vest over a shirt, hood down, short cape, belt pouch, arm guards, knee pads
    rg = [
        P("UpperTorso", None, SHIRT, shell("UpperTorso", 0.05), "Shirt"),
        P("UpperTorso", "Outfit", (52, 102, 62), shell("UpperTorso", 0.1, sy=1.3, y=-0.05), "Vest"),
        P("UpperTorso", None, SHIRT, box((0.34, 1.0, 0.04), (0, 0.08, -0.5), bevel=0.01), "ShirtFront"),
        P("UpperTorso", "Outfit", (52, 102, 62), merge(
            box((1.3, 0.38, 1.02), (0, 0.72, 0.06), bevel=0.1),
            box((1.0, 0.56, 0.36), (0, 0.56, 0.56), (8, 0, 0), bevel=0.1),
            box((1.32, 1.15, 0.08), (0, -0.12, 0.52), (6, 0, 0), bevel=0.03)), "HoodCape"),
        P("LowerTorso", None, LEATHER, box((1.52, 0.26, 0.97), bevel=0.04), "Belt"),
        P("LowerTorso", None, LEATHER_D, box((0.3, 0.3, 0.2), (0.45, -0.06, -0.55), bevel=0.04), "Pouch"),
    ]
    for side, _ in SIDES:
        rg.append(P(side + "UpperArm", None, SHIRT, shell(side + "UpperArm", 0.05), side + "Sleeve"))
        rg.append(P(side + "LowerArm", None, LEATHER, merge(
            shell(side + "LowerArm", 0.11, sy=0.66, y=-0.1),
            box((0.84, 0.06, 0.99), (0, 0.06, 0), bevel=0.01), box((0.84, 0.06, 0.99), (0, -0.25, 0), bevel=0.01)), side + "Guard"))
        rg.append(P(side + "LowerLeg", None, LEATHER, box((0.82, 0.3, 0.99), (0, 0.38, -0.02), bevel=0.06), side + "KneePad"))
    rg += common_legs(pants=(78, 70, 58))
    items["Ranger"] = rg
    return items


# ---------------------------------------------------------------- Blender preview
def to_blender(v):  # roblox (x, y, z) -> blender (-x, z, y), lifted so the feet stand on z = 0
    return Vector((-v.x, v.z, v.y + GROUND))


def srgb(c):
    return tuple(((x / 255) ** 2.2) for x in c)


_mats = {}


def mat_for(color):
    key = tuple(color)
    if key in _mats:
        return _mats[key]
    name = "CK_%d_%d_%d" % key
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*srgb(color), 1)
    bsdf.inputs["Roughness"].default_value = 0.75
    m.diffuse_color = (*srgb(color), 1)
    _mats[key] = m
    return m


def build_piece(piece, world_offset, color, coll, name):
    M = world_offset @ T(*REST[piece.body])
    pts = [to_blender((M @ Vector((*v, 1))).to_3d()) for v in piece.verts]
    c = sum(pts, Vector()) / len(pts)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - c for p in pts], [], piece.faces)
    me.validate()
    me.materials.append(mat_for(color))
    ob = bpy.data.objects.new(name, me)
    ob.location = c
    ob["body"] = piece.body
    ob["tint"] = piece.tint or ""
    coll.objects.link(ob)
    return ob


def build_body(offset, skin, coll, tag):
    for part, size in SIZES.items():
        bev = 0.18 if part == "Head" else 0.05
        v, f = box(size, bevel=bev)
        build_piece(Piece(part, None, skin, v, f, part), offset, skin, coll, f"{tag}_{part}")


def dress(offset, look, coll, tag, hair, faces, outfits):
    for piece in outfits[look["outfit"]]:
        col = look["outfit_color"] if piece.tint == "Outfit" else piece.color
        build_piece(piece, offset, col, coll, f"{tag}_O_{piece.name}")
    for piece in hair[look["hair"]]:
        col = look["hair_color"] if piece.tint == "Hair" else piece.color
        build_piece(piece, offset, col, coll, f"{tag}_H_{piece.name}")
    for piece in faces[look["face"]]:
        col = look["hair_color"] if piece.tint == "Hair" else piece.color
        build_piece(piece, offset, col, coll, f"{tag}_F_{piece.name}")


SKINS = [(255, 224, 196), (234, 184, 146), (196, 140, 100), (124, 84, 62)]
HAIR_COLORS = [(38, 34, 40), (105, 64, 38), (232, 192, 112), (205, 210, 220), (165, 40, 45)]
OUTFIT_COLORS = [(150, 36, 42), (42, 62, 122), (52, 102, 62), (62, 62, 70)]


def build_preview():
    hair, faces, outfits = hair_items(), face_items(), outfit_items()
    scn = bpy.data.scenes.get("CharacterKit") or bpy.data.scenes.new("CharacterKit")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    coll = scn.collection
    looks = [
        dict(outfit="Swordsman", outfit_color=OUTFIT_COLORS[0], hair="Spiky", hair_color=HAIR_COLORS[0], face="Brave", skin=SKINS[0]),
        dict(outfit="Wanderer", outfit_color=OUTFIT_COLORS[1], hair="Ponytail", hair_color=HAIR_COLORS[2], face="Calm", skin=SKINS[1]),
        dict(outfit="Ranger", outfit_color=OUTFIT_COLORS[2], hair="Swept", hair_color=HAIR_COLORS[1], face="Fierce", skin=SKINS[2]),
        dict(outfit="Swordsman", outfit_color=OUTFIT_COLORS[3], hair="Bob", hair_color=HAIR_COLORS[4], face="Cheerful", skin=SKINS[3]),
    ]
    for i, lk in enumerate(looks):
        off = T((1.5 - i) * 3.2, 0, 0)  # roblox +X is blender -X: lay them out left -> right in the front view
        build_body(off, lk["skin"], coll, f"M{i}")
        dress(off, lk, coll, f"M{i}", hair, faces, outfits)
    # head row: every hairstyle with every face (silver hair so shapes read), in front of the bodies
    for i, (h, f) in enumerate(zip(["Spiky", "Swept", "Ponytail", "Bob"], ["Brave", "Calm", "Fierce", "Cheerful"])):
        off = T((1.5 - i) * 2.0, -1.2, -5.0)
        head = SIZES["Head"]
        v, fc = box(head, bevel=0.18)
        build_piece(Piece("Head", None, SKINS[0], v, fc, "Head"), off, SKINS[0], coll, f"HR{i}_Head")
        for piece in hair[h]:
            build_piece(piece, off, HAIR_COLORS[3] if piece.tint == "Hair" else piece.color, coll, f"HR{i}_H")
        for piece in faces[f]:
            build_piece(piece, off, HAIR_COLORS[3] if piece.tint == "Hair" else piece.color, coll, f"HR{i}_F")
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = "CK_Ground"
    g.data.materials.append(mat_for((96, 120, 80)))
    sun = bpy.data.objects.new("CK_Sun", bpy.data.lights.new("CK_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    coll.objects.link(sun)
    if not scn.world:
        scn.world = bpy.data.worlds.new("CK_World")
    return scn


if not globals().get("CK_NO_RUN"):
    build_preview()
    print("CharacterKit preview built")
