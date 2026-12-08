"""
Aetherspire Online - CAPITAL CITY CONCEPT for place B (user 2026-12-07: "a bigger town, like a capital").
Theme: Aurelion, the Skycrown Capital = white stone, deep blue roofs, gold trim, on a plateau above a sea of clouds,
the Aether Spire (floating crystal + rings) in the middle, canals falling off the edges. Same chunky stylized low poly
as Dawnhollow (inn_v2.py), grander. CONCEPT ONLY: nothing is exported or placed in Studio.

Units metres (2.85 studs/m): the city square is 140 x 140 m = about 400 x 400 studs. South (-Y) = the bridge from
the warp plaza, north (+Y) = the way to Floor 4. Run inside Blender -> scene "Capital"; render() writes
Assets/Blender/Capital/*.png.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Capital")
os.makedirs(OUT, exist_ok=True)
R = random.Random(11)

PAL = {
    "white": "EDE3CF", "white2": "D8C8AC", "stone": "A99CA6", "stoneDark": "736880", "paving": "C0AE92",
    "paving2": "958570", "paving3": "AD9A80", "hedge": "3F7F3C", "purple": "9D74CE", "roof": "2D4894", "roof2": "42639F", "roofRed": "C2553A", "gold": "E8B646",
    "wood": "6A4630", "woodLight": "A8713F", "glass": "35527F", "iron": "383440", "water": "3FAEE0",
    "foam": "D9F4FF", "aether": "7FE9FF", "lamp": "FFCB73", "grass": "7DB352", "leaf": "519447",
    "leafLight": "74B552", "pink": "E79BC8", "rock": "857887", "rockDark": "5F566B", "red": "B8414A",
    "teal": "2E8C8C", "cream": "F2DFB4", "cloud": "F4F7FF", "skin": "E8C09A", "lava": "FF8A3D", "lbl": "FFFFFF",
}
GLOW = {"aether": 3.0, "lamp": 2.2, "lava": 2.5, "lbl": 1.0}


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def mat(name):
    m = bpy.data.materials.get("CAP_" + name)
    if m:
        return m
    m = bpy.data.materials.new("CAP_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = (*lin(PAL[name]), 1)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = 0.18 if name in ("water", "glass") else (0.35 if name == "gold" else 0.85)
    if name == "gold":
        b.inputs["Metallic"].default_value = 0.65
    if name in GLOW:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = GLOW[name]
    m.diffuse_color = col
    return m


class Kit:
    def __init__(self):
        self.acc = {}

    def add(self, col, t, M=None):
        if M is not None:
            bmesh.ops.transform(t, matrix=M, verts=t.verts)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        me = bpy.data.meshes.new("t")
        t.to_mesh(me)
        t.free()
        self.acc.setdefault(col, bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, col, c, s, rz=0.0, bevel=0.0, rx=0.0, ry=0.0):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        for v in t.verts:
            v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
        if bevel:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        M = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
        self.add(col, t, M)

    def cyl(self, col, c, r, h, n=12, r2=None, rot=None):
        t = bmesh.new()
        r2 = r if r2 is None else r2
        rot = math.pi / n if rot is None else rot
        a = [t.verts.new((r * math.cos(i * math.tau / n + rot), r * math.sin(i * math.tau / n + rot), 0)) for i in range(n)]
        if r2 <= 0.001:
            tip = t.verts.new((0, 0, h))
            for i in range(n):
                t.faces.new((a[i], a[(i + 1) % n], tip))
        else:
            b = [t.verts.new((r2 * math.cos(i * math.tau / n + rot), r2 * math.sin(i * math.tau / n + rot), h)) for i in range(n)]
            for i in range(n):
                t.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            t.faces.new(b)
        t.faces.new(list(reversed(a)))
        self.add(col, t, Matrix.Translation(c))

    def ring(self, col, c, ro, ri, h, n=32, M=None):
        t = bmesh.new()
        L = lambda r, z: [t.verts.new((r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z)) for i in range(n)]
        a, b, c_, d = L(ro, 0), L(ro, h), L(ri, 0), L(ri, h)
        for i in range(n):
            j = (i + 1) % n
            for f in ((a[i], a[j], b[j], b[i]), (c_[j], c_[i], d[i], d[j]), (b[i], b[j], d[j], d[i]), (a[j], a[i], c_[i], c_[j])):
                t.faces.new(f)
        self.add(col, t, Matrix.Translation(c) @ (M or Matrix.Identity(4)))

    def poly(self, col, pts, thick, M):
        t = bmesh.new()
        f = [t.verts.new((u, v, thick / 2)) for u, v in pts]
        b = [t.verts.new((u, v, -thick / 2)) for u, v in pts]
        t.faces.new(f)
        t.faces.new(list(reversed(b)))
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            t.faces.new((f[j], f[i], b[i], b[j]))
        self.add(col, t, M)

    def ball(self, col, c, r, sub=1, jitter=0.0):
        t = bmesh.new()
        bmesh.ops.create_icosphere(t, subdivisions=sub, radius=1.0)
        for v in t.verts:
            k = 1 + R.uniform(-jitter, jitter)
            v.co = Vector((v.co.x * r[0] * k, v.co.y * r[1] * k, v.co.z * r[2] * k))
        self.add(col, t, Matrix.Translation(c))

    def arch(self, col, c, r, thick, depth, rz=0.0, n=8):
        """half ring standing in the XZ plane, centre c = springing line"""
        pts = [(r * math.cos(math.pi * i / n), r * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for i in range(n):
            (x0, z0), (x1, z1) = pts[i], pts[i + 1]
            a = math.atan2(z1 - z0, x1 - x0)
            mid = Vector(((x0 + x1) / 2, 0, (z0 + z1) / 2))
            pos = Vector(c) + Matrix.Rotation(rz, 3, "Z") @ mid
            self.box(col, pos, (math.hypot(x1 - x0, z1 - z0) + thick * 0.35, depth, thick), rz=rz, ry=-a)

    def meshes(self, name):
        out = []
        for col, bm in self.acc.items():
            me = bpy.data.meshes.new("CAP_%s_%s" % (name, col))
            bm.to_mesh(me)
            bm.free()
            me.materials.append(mat(col))
            out.append(me)
        self.acc = {}
        return out


# ---------------------------------------------------------------- scene
scn = bpy.data.scenes.get("Capital") or bpy.data.scenes.new("Capital")
for ob in list(scn.collection.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for me in list(bpy.data.meshes):
    if me.users == 0 and me.name.startswith("CAP_"):
        bpy.data.meshes.remove(me)
bpy.context.window.scene = scn


def place(meshes, at=(0, 0, 0), rz=0.0, s=1.0, tag="city"):
    for me in meshes:
        ob = bpy.data.objects.new(me.name[4:], me)
        ob.location, ob.rotation_euler.z, ob.scale = at, rz, (s, s, s)
        ob["grp"] = tag
        scn.collection.objects.link(ob)


def build(name, fn, *a):
    k = Kit()
    fn(k, *a)
    return k.meshes(name)


# ---------------------------------------------------------------- building blocks
def gable_roof(k, W, D, z, rise, col="roof", col2="roof2", over=0.5):
    """ridge along X; chunky: overlapping tile courses + gold ridge"""
    run = D / 2 + over
    ang = math.atan2(rise, run)
    ln = math.hypot(rise, run)
    for s in (-1, 1):
        for i in range(5):
            t = (i + 0.5) / 5
            y = s * run * (1 - t)
            k.box(col if i % 2 == 0 else col2, (0, y, z + rise * t + 0.06 + 0.02 * i), (W + over * 1.4, ln / 5 + 0.14, 0.2),
                  rx=-s * ang)
    k.box("gold", (0, 0, z + rise + 0.22), (W + over * 1.6, 0.28, 0.24), bevel=0.06)
    for sx in (-1, 1):
        k.poly("white", [(-D / 2, 0), (D / 2, 0), (0, rise * (D / 2) / run)], 0.3,
               Matrix.Translation((sx * (W / 2 - 0.15), 0, z)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        k.box("gold", (sx * (W / 2 + over * 0.75), 0, z + rise + 0.55), (0.22, 0.22, 0.7))


def window(k, x, y, z, w=0.85, h=1.3, face=-1):
    k.box("white2", (x, y + face * 0.04, z), (w + 0.28, 0.16, h + 0.2), bevel=0.03)
    k.box("glass", (x, y + face * 0.12, z), (w, 0.08, h))
    k.arch("white2", (x, y + face * 0.06, z + h / 2), w / 2 + 0.07, 0.16, 0.2, n=6)
    k.poly("glass", [(w / 2 * math.cos(math.pi * i / 6), w / 2 * math.sin(math.pi * i / 6)) for i in range(7)], 0.08,
           Matrix.Translation((x, y + face * 0.12, z + h / 2)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    k.box("gold", (x, y + face * 0.17, z), (0.07, 0.05, h))
    k.box("stoneDark", (x, y + face * 0.14, z - h / 2 - 0.16), (w + 0.4, 0.3, 0.16), bevel=0.04)


def townhouse(k, W=7.0, D=6.0, floors=2, roof="roof", roof2="roof2", awning=None):
    k.box("stoneDark", (0, 0, 0.3), (W + 0.4, D + 0.4, 0.6), bevel=0.1)
    H = 0.6
    for f in range(floors):
        h = 3.2 if f == 0 else 2.9
        k.box("white" if f else "white2", (0, 0, H + h / 2), (W - 0.05 * f, D - 0.05 * f, h))
        k.box("stone", (0, 0, H + h), (W + 0.35, D + 0.35, 0.26), bevel=0.06)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.box("stone", (sx * W / 2, sy * D / 2, H + h / 2), (0.45, 0.45, h), bevel=0.07)
        n = max(2, int(W // 2.4))
        for i in range(n):
            x = -W / 2 + W * (i + 0.5) / n
            for face in (-1, 1):
                if f == 0 and face == -1 and i == n // 2:
                    continue
                window(k, x, face * D / 2, H + h * 0.5, face=face)
        H += h
    n = max(2, int(W // 2.4))
    dx = -W / 2 + W * (n // 2 + 0.5) / n
    k.box("wood", (dx, -D / 2 - 0.06, 1.7), (1.3, 0.16, 2.2), bevel=0.04)
    k.arch("stone", (dx, -D / 2 - 0.1, 2.75), 0.82, 0.3, 0.32)
    k.poly("wood", [(0.66 * math.cos(math.pi * i / 6), 0.66 * math.sin(math.pi * i / 6)) for i in range(7)], 0.12,
           Matrix.Translation((dx, -D / 2 - 0.06, 2.75)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    k.box("stone", (dx, -D / 2 - 0.55, 0.2), (2.0, 0.9, 0.4), bevel=0.08)
    if awning:
        for i in range(6):
            x = -W / 2 + 0.5 + i * (W - 1.0) / 5
            k.box(awning if i % 2 == 0 else "cream", (x, -D / 2 - 0.9, 3.35), ((W - 1.0) / 5 + 0.04, 1.8, 0.12), rx=0.38)
    gable_roof(k, W, D, H + 0.1, D * 0.48, roof, roof2)
    k.box("stone", (W * 0.27, D * 0.18, H + D * 0.42), (0.8, 0.8, 2.2), bevel=0.08)
    k.box("stoneDark", (W * 0.27, D * 0.18, H + D * 0.42 + 1.2), (1.05, 1.05, 0.28), bevel=0.06)


def round_tower(k, r=2.8, h=11.0, roof_h=6.0, flag=True):
    k.cyl("stoneDark", (0, 0, 0), r + 0.35, 1.0, 12)
    k.cyl("white", (0, 0, 1.0), r, h - 1.0, 12)
    for z in (h * 0.45, h):
        k.cyl("stone", (0, 0, z), r + 0.28, 0.45, 12)
    for i in range(4):
        a = i * math.tau / 4
        for z in (h * 0.27, h * 0.72):
            k.box("glass", (r * math.cos(a), r * math.sin(a), z), (0.3, 0.7, 1.4), rz=a)
    k.cyl("roof", (0, 0, h + 0.45), r + 0.75, roof_h * 0.55, 12, r2=(r + 0.75) * 0.45)
    k.cyl("roof2", (0, 0, h + 0.45 + roof_h * 0.55), (r + 0.75) * 0.5, roof_h * 0.45, 12, r2=0.0)
    k.ring("gold", (0, 0, h + 0.42), r + 0.85, r + 0.55, 0.2, 12)
    k.cyl("gold", (0, 0, h + 0.45 + roof_h - 0.2), 0.09, 1.7, 6)
    if flag:
        k.poly("red", [(0, 0), (2.0, -0.35), (0, -0.9)], 0.08,
               Matrix.Translation((0.05, 0, h + roof_h + 1.9)) @ Matrix.Rotation(math.pi / 2, 4, "X"))


def banner_post(k, col="roof"):
    k.cyl("stoneDark", (0, 0, 0), 0.45, 0.7, 8)
    k.cyl("iron", (0, 0, 0.7), 0.12, 5.3, 8)
    k.box("gold", (0.55, 0, 5.7), (1.3, 0.12, 0.12))
    k.poly(col, [(0.15, 0), (1.15, 0), (1.15, -2.4), (0.65, -2.0), (0.15, -2.4)], 0.07,
           Matrix.Translation((0, 0, 5.62)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    k.ball("gold", (0.65, -0.06, 4.55), (0.26, 0.07, 0.26))
    k.ball("gold", (0, 0, 6.2), (0.18, 0.18, 0.28))


def statue(k, weapon):
    k.box("stoneDark", (0, 0, 0.4), (2.2, 2.2, 0.8), bevel=0.12)
    k.box("stone", (0, 0, 1.5), (1.6, 1.6, 1.4), bevel=0.1)
    k.box("gold", (0, -0.82, 1.5), (0.9, 0.08, 0.5))
    z = 2.2
    for sx in (-1, 1):
        k.box("white2", (sx * 0.26, 0, z + 0.55), (0.42, 0.45, 1.1), bevel=0.05)
        k.box("white", (sx * 0.74, -0.05, z + 1.65), (0.34, 0.4, 1.05), rx=-0.35, bevel=0.05)
    k.box("white", (0, 0, z + 1.65), (1.1, 0.62, 1.2), bevel=0.08)
    k.box("white", (0, 0, z + 2.65), (0.75, 0.75, 0.75), bevel=0.14)
    k.box("white2", (0, 0.4, z + 1.35), (1.2, 0.12, 1.9), rx=0.12)
    hx, hy, hz = 0.76, -0.45, z + 1.3
    if weapon == "great":
        k.box("white2", (0, -0.62, z + 1.5), (0.34, 0.12, 2.6))
        k.box("gold", (0, -0.62, z + 2.5), (1.0, 0.18, 0.16))
    elif weapon == "shield":
        k.poly("gold", [(-0.55, 0.7), (0.55, 0.7), (0.55, -0.1), (0, -0.8), (-0.55, -0.1)], 0.14,
               Matrix.Translation((-0.8, -0.6, z + 1.35)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        k.box("white2", (hx, hy, hz + 0.7), (0.16, 0.08, 1.4))
    elif weapon == "bow":
        k.arch("gold", (hx, hy, hz), 1.1, 0.1, 0.1, rz=math.pi / 2, n=8)
    elif weapon == "dagger":
        for sx in (-1, 1):
            k.box("white2", (sx * 0.78, -0.55, z + 1.75), (0.14, 0.06, 0.9), rx=-0.4)
    elif weapon == "staff":
        k.cyl("wood", (hx, hy, z), 0.08, 3.4, 6)
        k.ball("aether", (hx, hy, z + 3.6), (0.28, 0.28, 0.36))
    elif weapon == "spear":
        k.cyl("wood", (hx, hy, z), 0.07, 3.7, 6)
        k.cyl("gold", (hx, hy, z + 3.7), 0.22, 0.75, 4, r2=0.0)
    else:  # grimoire
        k.box("roof", (0, -0.75, z + 1.7), (0.9, 0.2, 0.65), rx=-0.5)
        k.ball("aether", (0, -0.8, z + 2.2), (0.16, 0.16, 0.16))


def stall(k, col):
    k.box("woodLight", (0, 0, 0.55), (3.0, 1.2, 1.1), bevel=0.08)
    for sx in (-1, 1):
        for y in (-0.5, 0.9):
            k.cyl("wood", (sx * 1.5, y, 0), 0.1, 2.9, 6)
    for i in range(6):
        k.box(col if i % 2 == 0 else "cream", (-1.45 + i * 0.58, 0.15, 3.0), (0.6, 2.2, 0.14), rx=0.28)
    for i in range(5):
        k.ball(("red", "gold", "leafLight", "pink", "teal")[i], (-1.1 + i * 0.55, -0.1, 1.28), (0.22, 0.22, 0.22))
    k.box("woodLight", (2.0, -0.2, 0.4), (0.8, 0.8, 0.8), bevel=0.07)


def forge_hall(k):
    k.box("stoneDark", (0, 0, 3.0), (14, 9, 6), bevel=0.15)
    for x in (-4.4, 0, 4.4):
        k.box("lava", (x, -4.55, 1.7), (2.2, 0.1, 3.0))
        k.arch("stone", (x, -4.6, 3.2), 1.35, 0.55, 0.5)
        k.box("stone", (x - 1.35, -4.6, 1.6), (0.55, 0.5, 3.2), bevel=0.06)
        k.box("stone", (x + 1.35, -4.6, 1.6), (0.55, 0.5, 3.2), bevel=0.06)
    gable_roof(k, 14, 9, 6.1, 3.6, "roofRed", "roofRed")
    for x, h in ((-5, 8), (4.5, 10)):
        k.cyl("stoneDark", (x, 1.5, 6), 1.1, h, 8, r2=0.8)
        k.cyl("iron", (x, 1.5, 6 + h), 1.0, 0.5, 8)
        for i in range(3):
            k.ball("white2", (x + 0.6 * i, 1.5, 7.6 + h + i * 1.5), (0.7 + i * 0.35,) * 3, 2, 0.15)
    for x in (-6, 6):
        k.box("iron", (x, -7, 0.9), (1.8, 0.9, 0.7), bevel=0.1)
        k.cyl("wood", (x, -7, 0), 0.6, 0.6, 8)


def guild_hall(k):
    townhouse(k, 15, 9, 2, "roof", "roof2")
    for sx in (-1, 1):
        k.cyl("stoneDark", (sx * 7.8, -3.8, 0), 1.7, 1.0, 10)
        k.cyl("white", (sx * 7.8, -3.8, 1.0), 1.45, 9.5, 10)
        k.cyl("roof", (sx * 7.8, -3.8, 10.5), 2.1, 4.6, 10, r2=0.0)
        k.ball("gold", (sx * 7.8, -3.8, 15.2), (0.3, 0.3, 0.45))
    for x in (-4.6, -2.0, 2.0, 4.6):
        k.cyl("white", (x, -6.0, 0), 0.38, 4.2, 10)
        k.box("gold", (x, -6.0, 4.3), (1.0, 1.0, 0.25))
    k.box("stone", (0, -5.4, 4.65), (11, 2.0, 0.5), bevel=0.1)
    k.poly("roof", [(-5.6, 0), (5.6, 0), (0, 2.4)], 1.9, Matrix.Translation((0, -5.5, 4.9)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    k.ball("aether", (0, -6.55, 5.8), (0.55, 0.15, 0.55))


def aether_spire(k):
    # stepped dais
    for i, r in enumerate((13.5, 12.2, 10.9)):
        k.cyl("stone" if i % 2 == 0 else "white2", (0, 0, i * 0.55), r, 0.55, 32)
    z = 1.65
    # arcaded base (8 sides)
    k.cyl("white2", (0, 0, z), 7.0, 9.0, 8)
    for i in range(8):
        a = i * math.tau / 8
        c, s = math.cos(a), math.sin(a)
        rz = a + math.pi / 2
        k.box("aether" if i % 2 == 0 else "glass", (6.5 * c, 6.5 * s, z + 2.6), (2.1, 0.3, 4.6), rz=rz)
        k.arch("white", (6.65 * c, 6.65 * s, z + 4.9), 1.25, 0.55, 0.6, rz=rz)
        b = a + math.pi / 8
        k.box("white", (8.0 * math.cos(b), 8.0 * math.sin(b), z + 3.6), (1.3, 1.5, 7.2), rz=b + math.pi / 2, bevel=0.12)
        k.cyl("roof", (8.0 * math.cos(b), 8.0 * math.sin(b), z + 7.2), 1.15, 3.0, 4, r2=0.0, rot=b)
        k.ball("gold", (8.0 * math.cos(b), 8.0 * math.sin(b), z + 10.35), (0.28, 0.28, 0.4))
    z += 9.0
    k.cyl("gold", (0, 0, z), 7.5, 0.55, 8)
    k.cyl("white", (0, 0, z + 0.55), 5.6, 1.0, 8)
    z += 1.55
    # three shrinking tiers with blue skirts + buttress fins
    for r, h in ((4.8, 11.0), (3.7, 10.0), (2.8, 9.0)):
        k.cyl("white", (0, 0, z), r, h, 8, r2=r * 0.86)
        for i in range(8):
            a = i * math.tau / 8
            k.box("glass", (r * 0.89 * math.cos(a), r * 0.89 * math.sin(a), z + h * 0.52), (0.25, r * 0.3, h * 0.62), rz=a)
            k.box("gold", (r * 0.9 * math.cos(a), r * 0.9 * math.sin(a), z + h * 0.85), (0.3, r * 0.42, 0.2), rz=a)
        for i in range(4):
            a = i * math.tau / 4 + math.pi / 4
            k.poly("white2", [(0, 0), (2.0, 0), (0.7, h * 0.45), (0, h * 0.92)], 0.6,
                   Matrix.Translation((r * 0.85 * math.cos(a), r * 0.85 * math.sin(a), z)) @ Matrix.Rotation(a, 4, "Z")
                   @ Matrix.Rotation(math.pi / 2, 4, "X"))
        z += h
        k.cyl("roof", (0, 0, z - 0.1), r * 1.32, 1.3, 8, r2=r * 0.8)
        k.ring("gold", (0, 0, z - 0.2), r * 1.36, r * 1.18, 0.25, 8)
        z += 1.2
    # crown: four curved prongs cradling the floating crystal
    for i in range(4):
        a = i * math.tau / 4
        k.poly("gold", [(1.4, 0), (2.5, 0), (4.1, 3.4), (3.4, 6.6), (2.9, 6.8), (3.1, 3.5)], 0.4,
               Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    cz = z + 9.0
    k.cyl("aether", (0, 0, cz), 2.9, 5.6, 6, r2=0.0)
    t = bmesh.new()
    top = [t.verts.new((2.9 * math.cos(i * math.tau / 6 + math.pi / 6), 2.9 * math.sin(i * math.tau / 6 + math.pi / 6), 0)) for i in range(6)]
    tip = t.verts.new((0, 0, -4.2))
    for i in range(6):
        t.faces.new((top[(i + 1) % 6], top[i], tip))
    t.faces.new(top)
    k.add("aether", t, Matrix.Translation((0, 0, cz)))
    for i, (r, tx, ty) in enumerate(((6.4, 0.28, 0.1), (8.2, -0.18, 0.34), (10.2, 0.08, -0.22))):
        k.ring("gold" if i != 1 else "white", (0, 0, cz + 0.4), r, r - 0.42, 0.28, 48,
               M=Matrix.Rotation(tx, 4, "X") @ Matrix.Rotation(ty, 4, "Y"))
    for i in range(9):
        a = i * 2.4
        d = 4.5 + (i % 3) * 1.8
        k.cyl("aether", (d * math.cos(a), d * math.sin(a), cz - 3 + (i % 4) * 2.2), 0.4, 1.2, 4, r2=0.0)


def bridge(k, span=7.0, width=6.0):
    for sx in (-1, 1):
        n = 5
        for i in range(n):
            x = -span / 2 + span * (i + 0.5) / n
            z = 0.55 * math.sin(math.pi * (i + 0.5) / n)
            k.box("stone", (x, sx * (width / 2 - 0.2), z + 0.75), (span / n + 0.06, 0.4, 0.6), bevel=0.05)
            if sx == 1:
                k.box("paving", (x, 0, z + 0.2), (span / n + 0.1, width, 0.35))
        for x in (-span / 2, span / 2):
            k.box("white", (x, sx * (width / 2 - 0.2), 1.0), (0.7, 0.7, 1.7), bevel=0.08)
            k.ball("lamp", (x, sx * (width / 2 - 0.2), 2.15), (0.26, 0.26, 0.32))


def gate_arch(k):
    """the great gate: two towers + a tall arch with the crest"""
    for sx in (-1, 1):
        k.box("white", (sx * 7.2, 0, 7.0), (5.4, 6.0, 14), bevel=0.2)
        k.box("stoneDark", (sx * 7.2, 0, 0.8), (6.0, 6.6, 1.6), bevel=0.2)
        k.box("stone", (sx * 7.2, 0, 14.2), (6.2, 6.8, 0.8), bevel=0.15)
        k.cyl("roof", (sx * 7.2, 0, 14.6), 4.7, 7.5, 4, r2=0.0, rot=math.pi / 4)
        k.ball("gold", (sx * 7.2, 0, 22.3), (0.4, 0.4, 0.7))
        for z in (6.0, 10.5):
            k.box("glass", (sx * 7.2, -3.05, z), (1.2, 0.15, 2.2))
        k.poly("roof", [(-1.1, 0), (1.1, 0), (1.1, -5.4), (0, -4.6), (-1.1, -5.4)], 0.1,
               Matrix.Translation((sx * 7.2, -3.2, 12.6)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        k.ball("gold", (sx * 7.2, -3.35, 10.4), (0.65, 0.12, 0.65))
    k.arch("white", (0, 0, 7.6), 5.1, 1.5, 4.6, n=12)
    k.box("white2", (0, 0, 13.6), (9.4, 4.4, 2.2), bevel=0.15)
    k.box("gold", (0, 0, 14.9), (10.0, 4.9, 0.4))
    k.ball("aether", (0, -2.35, 13.6), (0.9, 0.2, 0.9))
    for i in range(7):
        k.box("white", (-3.6 + i * 1.2, 0, 15.5), (0.6, 4.2, 0.8), bevel=0.08)


def wall_piece(k, length=8.0):
    k.box("white2", (0, 0, 2.5), (length, 2.2, 5.0))
    k.box("stoneDark", (0, 0, 0.5), (length, 2.6, 1.0), bevel=0.1)
    k.box("stone", (0, 0, 5.15), (length, 2.8, 0.4), bevel=0.06)
    for i in range(4):
        k.box("white", (-length / 2 + length * (i + 0.5) / 4, -1.15, 5.85), (1.1, 0.5, 1.0), bevel=0.07)


# ---------------------------------------------------------------- the city
HALF = 70.0


def plateau(k):
    # top slab with chamfered corners, then a rocky underside narrowing into the clouds
    def octa(h):
        c = 16.0
        return [(-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c)]
    k.poly("paving2", octa(HALF + 4), 1.2, Matrix.Translation((0, 0, -0.65)))
    k.poly("stoneDark", octa(HALF + 5), 2.0, Matrix.Translation((0, 0, -2.2)))
    for h, z, th in ((HALF - 1, -7, 8), (HALF - 14, -15, 9), (HALF - 34, -24, 10), (HALF - 52, -33, 9)):
        k.poly("rock" if z > -20 else "rockDark", [(x * R.uniform(0.93, 1.04), y * R.uniform(0.93, 1.04)) for x, y in octa(h)],
               th, Matrix.Translation((0, 0, z)))
    for i in range(46):
        a = R.uniform(0, math.tau)
        d = R.uniform(0.75, 1.0) * HALF
        k.cyl("rockDark", (d * math.cos(a), d * math.sin(a), -R.uniform(14, 30)), 0.4, R.uniform(8, 17), 6, r2=R.uniform(3, 6))


def ground(k):
    k.cyl("paving", (0, 0, -0.1), 27, 0.16, 48)                  # central plaza
    k.ring("gold", (0, 0, 0.06), 26.2, 25.6, 0.04, 64)
    k.ring("water", (0, 0, 0.04), 19.5, 14.5, 0.12, 64)           # moat round the spire
    k.ring("white", (0, 0, 0.0), 20.4, 19.5, 0.55, 64)
    k.ring("white", (0, 0, 0.0), 14.5, 13.7, 0.55, 64)
    k.box("paving", (0, -46, 0.0), (13, 42, 0.14))               # royal avenue
    k.box("paving", (0, 46, 0.0), (11, 42, 0.14))
    for sx in (-1, 1):
        k.box("gold", (sx * 6.2, -46, 0.09), (0.35, 40, 0.05))
        # canals to the island edges + waterfalls
        k.box("water", (sx * 46, 0, 0.06), (53, 5.0, 0.14))
        for sy in (-1, 1):
            k.box("white", (sx * 46, sy * 2.9, 0.25), (53, 0.8, 0.5), bevel=0.08)
        k.box("water", (sx * (HALF + 4.9), 0, -9), (0.9, 5.2, 18))
        for i in range(10):
            k.ball("foam", (sx * (HALF + 5 + R.uniform(-1, 2)), R.uniform(-3.5, 3.5), -18 - R.uniform(0, 5)),
                   (R.uniform(0.5, 1.1),) * 3, 1, 0.2)
        k.box("paving", (sx * 33, 0, 0.1), (6, 86, 0.12))        # ring streets
    k.box("paving", (0, -34, 0.095), (110, 5, 0.12))
    k.box("paving", (0, 34, 0.095), (110, 5, 0.12))
    for x, y, w, d in ((46, 46, 32, 32),):                         # royal garden lawn (NE)
        k.box("grass", (x, y, 0.08), (w, d, 0.2), bevel=0.05)
    k.cyl("white2", (-48, 50, 0.0), 13, 0.3, 32)                  # arena (NW)
    k.ring("red", (-48, 50, 0.3), 11.8, 11.2, 0.06, 32)
    k.ring("white", (-48, 50, 0.0), 14.2, 13.0, 1.1, 32)


place(build("plateau", plateau))
place(build("ground", ground))
place(build("spire", aether_spire), tag="spire")
br = build("bridge", bridge)
for a in range(4):
    ang = a * math.pi / 2
    place(br, (17.0 * math.cos(ang), 17.0 * math.sin(ang), 0.0), ang)

gate = build("gate", gate_arch)
place(gate, (0, -HALF, 0), tag="gate")
place(gate, (0, HALF, 0), math.pi, 0.85)
tower = build("tower", round_tower)
WH, WC = HALF, 14.0                      # wall half size, corner cut
CORNERS = [(-WH + WC, -WH), (WH - WC, -WH), (WH, -WH + WC), (WH, WH - WC), (WH - WC, WH), (-WH + WC, WH),
           (-WH, WH - WC), (-WH, -WH + WC)]


def wall_run(a, b):
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = b - a
    n = max(1, int(math.ceil(d.length / 8.0)))
    piece = build("wall", wall_piece, d.length / n + 0.12)
    for i in range(n):
        place(piece, a + d * ((i + 0.5) / n), math.atan2(d.y, d.x), tag="wall")     # counter-clockwise: merlons face out


def water_gate(k):
    """the wall carries on over the canal: an arch the water runs through"""
    k.box("white2", (0, 0, 4.35), (7.0, 2.2, 1.3))
    k.box("stone", (0, 0, 5.15), (7.0, 2.8, 0.4), bevel=0.06)
    k.arch("stone", (0, -1.15, 0.9), 3.0, 0.6, 0.5, n=10)
    for sx in (-1, 1):
        k.box("white2", (sx * 3.2, 0, 2.5), (0.8, 2.4, 5.0), bevel=0.08)
        k.box("iron", (sx * 1.1, 0, 2.6), (0.14, 0.14, 2.8))
    k.box("iron", (0, 0, 2.6), (0.14, 0.14, 2.8))
    for i in range(3):
        k.box("white", (-2.1 + i * 2.1, -1.15, 5.85), (1.1, 0.5, 1.0), bevel=0.07)


wall_run(CORNERS[0], (-10.0, -WH))
wall_run((10.0, -WH), CORNERS[1])
wall_run(CORNERS[1], CORNERS[2])
wall_run(CORNERS[2], (WH, -3.3))
wall_run((WH, 3.3), CORNERS[3])
wall_run(CORNERS[3], CORNERS[4])
wall_run(CORNERS[4], (8.5, WH))
wall_run((-8.5, WH), CORNERS[5])
wall_run(CORNERS[5], CORNERS[6])
wall_run(CORNERS[6], (-WH, 3.3))
wall_run((-WH, -3.3), CORNERS[7])
wall_run(CORNERS[7], CORNERS[0])
wg = build("watergate", water_gate)
place(wg, (WH, 0, 0), math.pi / 2, tag="wall")
place(wg, (-WH, 0, 0), -math.pi / 2, tag="wall")
for x, y in CORNERS:
    place(tower, (x, y, 0), s=0.95, tag="wall")
for sx in (-1, 1):
    for sy in (-1, 1):
        place(tower, (sx * WH, sy * 7.5, 0), s=0.8, tag="wall")

houses = [build("houseA", townhouse, 7.0, 6.0, 2), build("houseB", townhouse, 8.5, 6.5, 3),
          build("houseC", townhouse, 6.0, 5.5, 3, "roof2", "roof"), build("houseD", townhouse, 9.0, 6.0, 2, "roofRed", "roofRed"),
          build("shop", townhouse, 8.0, 6.0, 2, "roof", "roof2", "teal"),
          build("shop2", townhouse, 7.5, 6.0, 2, "roof2", "roof", "red")]


def row(xs, y, face, kinds):
    for x in xs:
        place(houses[R.choice(kinds)], (x + R.uniform(-0.5, 0.5), y + R.uniform(-0.6, 0.6), 0), face + R.uniform(-0.03, 0.03),
              R.uniform(0.94, 1.05))


for sx in (-1, 1):                      # fronts on the royal avenue
    for y in (-60, -50.5, -41):
        if sx > 0 and y == -41:
            continue                    # the World Market stands here
        place(houses[4 if y == -50.5 else (5 if y == -41 else 1)], (sx * 11.2, y, 0), -sx * math.pi / 2)
    for y in (41, 50.5, 60):
        place(houses[R.choice((0, 2, 1))], (sx * 10.5, y, 0), -sx * math.pi / 2)
row((22, 32, 42, 52), -61, math.pi, (0, 1, 2))
row((-22, -32, -42, -52), -61, math.pi, (0, 3, 4, 5))
for sx in (-1, 1):
    for y, rz in ((-20, 0.0), (-9.5, math.pi), (9.5, 0.0), (21, math.pi)):
        row([sx * v for v in (41, 51, 61)], y, rz, (0, 1, 2, 3))
row((22, 33), 62, 0.0, (0, 2))
row((-22, -33), 62, 0.0, (1, 2))

# market (SW), forge (SE), guild + arena (NW), garden (NE)
stalls = [build("stall%d" % i, stall, c) for i, c in enumerate(("red", "teal", "roof2", "roofRed"))]
for i, (x, y) in enumerate(()):
    place(stalls[i % 4], (x, y, 0), 0.0 if y > -47 else math.pi)
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "capital_npc.py"), encoding="utf-8").read(), globals())
NPC_HOUSES = {"smithy": (build("smithy", smithy), (45.0, -47.0)), "shop": (build("shop", shop), (-45.5, -47.0)),
              "vault": (build("vault", vault), (23.0, -47.5)),
              "boutique": (build("boutique", boutique), (-23.0, -47.5))}
for nm, (meshes, (x, y)) in NPC_HOUSES.items():
    place(meshes, (x, y, 0), math.pi, tag=nm)           # all three face the cross street (north)
place(build("worldmarket", worldmarket), (11.2, -41.0, 0), -math.pi / 2, tag="worldmarket")     # front to the road
WARP_AT, SHRINE_AT = (0.0, -27.0), (47.0, 47.0)


def pad(k, r):
    k.cyl("stone", (0, 0, 0), r, 0.2, 24)
    k.ring("gold", (0, 0, 0.2), r - 0.3, r - 0.55, 0.03, 32)


place(build("warppad", pad, 3.0), (*WARP_AT, 0.0), tag="floor")
place(dawnhollow("village_v2.py", "build_warp", "warp"), (*WARP_AT, 0.2), 0.0, tag="warp")     # front to the gate
place(build("shrinepad", pad, 6.6), (*SHRINE_AT, 0.1), tag="floor")
place(dawnhollow("shrine_v2.py", "build_shrine", "shrine"), (*SHRINE_AT, 0.3), -math.pi / 4, 1.3, tag="shrine")   # front to the plaza
place(build("guild", guild_hall), (-24, 49, 0), math.pi / 2 * 0, tag="guild")
LK = {"LUSH_KIT_ONLY": True, "__name__": "lush_kit"}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "lush_kit.py"), encoding="utf-8").read(), LK)
_LUSH = {}


def lush(name):
    """one prop of the place 1 LUSH kit (leaf cards on twigs) as a list of shared meshes"""
    if name not in _LUSH:
        i = [n for n, _ in LK["PROPS"]].index(name)
        rng = random.Random(100 + i)
        LK["random"].seed(100 + i)
        acc = LK["Acc"](name)
        LK["PROPS"][i][1](acc, rng)
        tmp = bpy.data.collections.new("CAP_tmp")
        acc.finish(tmp)
        _LUSH[name] = [ob.data for ob in tmp.objects]
        for ob in list(tmp.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(tmp)
    return _LUSH[name]


# the capital's own trees (city_trees.py): 3 shapes x 4 colours, colours kept in equal shares
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "city_trees.py"), encoding="utf-8").read(), LK)
COLOURS = ("Green", "Lime", "Pink", "Yellow")
SHAPE_NAMES = ("Round", "Tall", "Tier")


def city_prop(name, fn, ramp, seed):
    if name not in _LUSH:
        LK["random"].seed(seed)
        acc = LK["Acc"](name)
        fn(acc, random.Random(seed), LK["CITY_RAMPS"][ramp])
        tmp = bpy.data.collections.new("CAP_tmp")
        acc.finish(tmp)
        _LUSH[name] = [ob.data for ob in tmp.objects]
        for ob in list(tmp.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(tmp)
    return _LUSH[name]


trees = [city_prop("City%s%s" % (s, c), LK["CITY_SHAPES"][s], c, 300 + si * 10 + ci)
         for si, s in enumerate(SHAPE_NAMES) for ci, c in enumerate(COLOURS)]
used = [0, 0, 0, 0]


def tree_index(shape):
    low = min(used)
    ci = R.choice([i for i in range(4) if used[i] == low])
    return shape * 4 + ci


garden = 0
for _ in range(400):
    x, y = R.uniform(33, 60), R.uniform(33, 60)
    if math.hypot(x - 47, y - 47) > 9 and not (x > 55 and y > 55) and garden < 20:
        i = tree_index(R.choice((0, 2, 2)))
        used[i % 4] += 1
        garden += 1
        place(trees[i], (x, y, 0.1), R.uniform(0, 6), R.uniform(0.75, 1.05), tag="tree")
for sx in (-1, 1):
    for x, y in ((24, -17), (17, -24), (24, 17), (17, 24)):
        i = tree_index(0)
        used[i % 4] += 1
        place(trees[i], (sx * x, y, 0), R.uniform(0, 6), 0.75, tag="tree")

banners = [build("banner", banner_post), build("bannerR", banner_post, "red")]
for sx in (-1, 1):
    for j, y in enumerate((-54.0, -38.0)):
        place(banners[j % 2], (sx * 5.9, y, 0), 0.0 if sx > 0 else math.pi)


def person(k, shirt):
    for sx in (-1, 1):
        k.box("iron", (sx * 0.18, 0, 0.38), (0.32, 0.34, 0.76))
        k.box("skin", (sx * 0.52, 0, 1.08), (0.26, 0.3, 0.72))
    k.box(shirt, (0, 0, 1.12), (0.74, 0.4, 0.74), bevel=0.05)
    k.box("skin", (0, 0, 1.72), (0.46, 0.46, 0.46), bevel=0.09)
    k.box("wood", (0, 0.03, 1.94), (0.54, 0.52, 0.2), bevel=0.06)


folk = [build("folk%d" % i, person, c) for i, c in enumerate(("teal", "red", "roof2", "gold"))]
for i, (x, y) in enumerate(((1.6, -55), (-2.2, -47), (0.8, -38), (-5.2, -29.0), (3.8, -23), (-9, -22), (-23, -40.0), (-45.5, -39.6),
                            (45.5, -39.6), (-40, 48), (-51, 52), (12, -18), (2, -62), (23, -39.8), (-3.8, -52.5), (6.6, -41.0))):
    place(folk[i % 4], (x, y, 0.08), R.uniform(-0.6, 0.6))

def paving_tiles(k):
    for i in range(1500):
        x, y = R.uniform(-67, 67), R.uniform(-67, 67)
        if 13 < math.hypot(x, y) < 21 or (abs(y) < 3.6 and abs(x) > 18) or (x > 30 and y > 30) or math.hypot(x + 48, y - 50) < 15:
            continue
        z = 0.17 if math.hypot(x, y) < 27 else 0.15
        k.box("paving3" if i % 3 else "paving2", (x, y, z - 0.04), (R.uniform(1.0, 2.2), R.uniform(0.8, 1.5), 0.07), rz=R.choice((0, math.pi / 2)))


def planter(k):
    k.box("stone", (0, 0, 0.35), (3.4, 1.2, 0.7), bevel=0.12)


def lush_planter():
    out = build("planter", planter)
    for x, colour in ((-1.1, "Pink"), (0.0, "Green"), (1.1, "Yellow")):
        for me in city_prop("CityBush" + colour, LK["city_bush"], colour, 400 + COLOURS.index(colour)):
            c = me.copy()
            c.transform(Matrix.Translation((x, 0, 0.6)) @ Matrix.Scale(0.55, 4))
            out.append(c)
    return out


def lamp_post(k):
    k.cyl("stoneDark", (0, 0, 0), 0.34, 0.45, 8)
    k.cyl("iron", (0, 0, 0.45), 0.09, 3.1, 8)
    k.box("gold", (0, 0, 3.55), (0.65, 0.65, 0.12))
    k.ball("lamp", (0, 0, 3.95), (0.3, 0.3, 0.38))
    k.cyl("roof", (0, 0, 4.25), 0.45, 0.42, 4, r2=0.0)


place(build("tiles", paving_tiles), tag="floor")
pl, lp = lush_planter(), build("lamp", lamp_post)
for i in range(8):
    a = (i + 0.5) * math.tau / 8
    place(lp, (24.6 * math.cos(a), 24.6 * math.sin(a), 0.1))                   # 8 round the plaza
    place(pl, (23.0 * math.cos(a + 0.2), 23.0 * math.sin(a + 0.2), 0.1), a + 0.2 + math.pi / 2)
for sx in (-1, 1):
    for y in (-62.0, -46.0, -30.0):                                            # royal avenue, in pairs
        place(lp, (sx * 5.9, y, 0.1))
    for y in (46.0, 62.0):
        place(lp, (sx * 4.9, y, 0.1))
    for x in (22, 44, 56):
        place(pl, (sx * x, 30.6, 0.1))
        place(pl, (sx * x, -30.6, 0.1))


def bed(k):
    k.cyl("stone", (0, 0, 0), 1.35, 0.26, 8)
    k.cyl("grass", (0, 0, 0.04), 1.1, 0.28, 8)


def prop_radius(meshes):
    return max(math.hypot(v.co.x, v.co.y) for me in meshes for v in me.vertices)


bd = build("bed", bed)
kinds = trees
radius = [prop_radius(m) for m in kinds]
bushes = [city_prop("CityBush" + c, LK["city_bush"], c, 400 + ci) for ci, c in enumerate(COLOURS)]
greens = [lush(n) for n in ("FlowersPink", "FlowersYellow", "Daisies", "GrassClump", "Fern")]


def plant(i, x, y, sc, z=0.12):
    rz = R.uniform(0, 6)
    place(kinds[i], (x, y, z), rz, sc, tag="tree")
    if sc > 1.2:      # thick foliage on the scaled ones: a turned copy of the leaves
        place([m for m in kinds[i] if "bark" not in m.name], (x, y, z), rz + 1.3, sc, tag="tree")


bpy.context.view_layer.update()
taken = []
for ob in scn.collection.objects:
    if ob.type != "MESH" or ob.get("grp") in ("wall", "floor") or ob.name.startswith(("plateau", "ground", "tiles")):
        continue
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    if max(v.z for v in pts) < 0.9:
        continue
    taken.append((min(v.x for v in pts), max(v.x for v in pts), min(v.y for v in pts), max(v.y for v in pts)))


def in_walls(x, y, m):
    return abs(x) < WH - m and abs(y) < WH - m and abs(x) + abs(y) < 2 * WH - WC - m * 1.4


def free(x, y, r):
    if not in_walls(x, y, 1.4 + r * 0.6):
        return False
    d = math.hypot(x, y)
    if d < 27.5 or abs(y) < 3.2 + r * 0.7:                # plaza, canals
        return False
    if abs(x) < 8.0 + r * 0.6:                            # royal road
        return False
    if abs(abs(x) - 33) < 2.6 + r * 0.45 or (abs(abs(y) - 34) < 2.2 + r * 0.45 and abs(x) < 56):    # streets
        return False
    if math.hypot(x + 48, y - 50) < 14.6 + r or math.hypot(x - 47, y - 47) < 7.4 + r * 0.6:       # arena, pool
        return False
    for cx, cy, cr in ((45, -39.5, 5.0), (-45.5, -39.5, 5.0), (23, -39.8, 5.0), (-23, -39.8, 5.0), (43, 43, 5.0)):
        if math.hypot(x - cx, y - cy) < cr + r:
            return False
    for x0, x1, y0, y1 in taken:
        dx, dy = max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)
        if dx * dx + dy * dy < r * r:
            return False
    return True


done, tries, n_t = [], 0, 0
while n_t < 95 and tries < 60000:
    tries += 1
    x, y = R.uniform(-68, 68), R.uniform(-68, 68)
    i = tree_index(R.choice((0, 0, 1, 2)))
    big = R.random() < 0.3 and abs(x) > 20 and abs(y) > 12
    sc = R.uniform(1.35, 1.7) if big else R.uniform(0.8, 1.05)
    r = radius[i] * sc
    if not free(x, y, r * 0.6) or any(math.hypot(x - a, y - b) < (r + c) * 0.62 for a, b, c in done):
        continue
    done.append((x, y, r))
    n_t += 1
    used[i % 4] += 1
    plant(i, x, y, sc)
    if not (x > 30 and y > 30):
        place(bd, (x, y, 0.06), tag="tree")
n_b = 0
for _ in range(40000):
    if n_b >= 110:
        break
    x, y = R.uniform(-68, 68), R.uniform(-68, 68)
    if free(x, y, 1.0) and not any(math.hypot(x - a, y - b) < min(c * 0.4, 1.6) + 0.7 for a, b, c in done):
        place(bushes[n_b % 4], (x, y, 0.1), R.uniform(0, 6), R.uniform(0.75, 1.2), tag="tree")
        done.append((x, y, 1.0))
        n_b += 1
n_g = 0
for _ in range(40000):
    if n_g >= 140:
        break
    x, y = R.uniform(-68, 68), R.uniform(-68, 68)
    if free(x, y, 0.7) and not any(math.hypot(x - a, y - b) < 1.0 for a, b, c in done if c < 1.5):
        place(greens[R.randrange(len(greens))], (x, y, 0.12), R.uniform(0, 6), R.uniform(0.8, 1.2), tag="tree")
        n_g += 1
# nothing is planted outside the wall (user 2026-12-07)
print("trees", n_t, "bushes", n_b, "ground plants", n_g, "tree colours", dict(zip(COLOURS, used)))


# ---------------------------------------------------------------- clouds: taken out (user 2026-12-07), kit kept for later
SHOW_CLOUDS = False
if SHOW_CLOUDS:
    SKY = {"__name__": "sky_cloud_kit"}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sky_cloud_kit.py"), encoding="utf-8").read(), SKY)
    SKY["add_sky"](scn, HALF)


# ---------------------------------------------------------------- light, sky, camera
world = bpy.data.worlds.get("CAP_World") or bpy.data.worlds.new("CAP_World")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
nt = world.node_tree
for n_ in [n for n in nt.nodes if n.type in ("TEX_COORD", "SEPXYZ", "VALTORGB")]:
    nt.nodes.remove(n_)
tc, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], ramp.inputs[0])
els = ramp.color_ramp.elements
els[0].position, els[0].color = 0.0, (*lin("CFE4FA"), 1)
els[1].position, els[1].color = 0.55, (*lin("5C96E0"), 1)
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.72
scn.world = world
for nm, rot, e, col in (("sun", (48, 0, -40), 3.3, (1.0, 0.87, 0.68)), ("fill", (62, 0, 130), 0.55, (0.70, 0.76, 1.0))):
    lt = bpy.data.lights.new("CAP_" + nm, "SUN")
    lt.energy, lt.color, lt.angle = e, col, math.radians(3)
    ob = bpy.data.objects.new("CAP_" + nm, lt)
    ob.rotation_euler = tuple(math.radians(v) for v in rot)
    scn.collection.objects.link(ob)
cam = bpy.data.objects.new("CAP_cam", bpy.data.cameras.new("CAP_cam"))
scn.collection.objects.link(cam)
scn.camera = cam
try:
    scn.render.engine = "BLENDER_EEVEE"
except TypeError:
    scn.render.engine = "BLENDER_EEVEE_NEXT"
scn.view_settings.view_transform = "Standard"
scn.view_settings.look = "None"
scn.view_settings.exposure = -0.12

SHOTS = {   # name: (camera position, look at, lens mm, width, height)
    "overview": ((-112, -215, 168), (0, -8, 9), 55, 1800, 1250),
    "avenue": ((2.2, -66.0, 4.2), (0, -20, 17), 19, 1600, 1100),
    "plaza": ((34, -52, 30), (-2, 2, 24), 28, 1500, 1150),
    "warpspot": ((0, -52, 15), (0, -20, 3), 24, 1600, 1000),
    "shrinespot": ((22, 14, 30), (47, 47, 2), 45, 1500, 1000),
    "districts": ((8, -128, 88), (0, -30, 0), 42, 1800, 1000),
    "sky": ((-190, -250, 62), (0, 20, 8), 34, 1800, 1050),
}


def render(*names):
    out = []
    for n in names or SHOTS:
        pos, aim, lens, w, h = SHOTS[n]
        cam.data.type, cam.data.lens, cam.data.clip_end = "PERSP", lens, 2000
        cam.location = pos
        cam.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        scn.render.resolution_x, scn.render.resolution_y = w, h
        scn.render.filepath = os.path.join(OUT, "capital_%s.png" % n)
        bpy.ops.render.render(write_still=True)
        out.append(scn.render.filepath)
    return out


def top_plan():
    cam.data.type, cam.data.ortho_scale = "ORTHO", 168
    cam.location, cam.rotation_euler = (0, 0, 400), (0, 0, 0)
    scn.render.resolution_x = scn.render.resolution_y = 1400
    labels = []
    for text, x, y in (("AETHER SPIRE", 0, -9), ("GATE (from warp)", 0, -64), ("to Floor 4", 0, 64), ("SHOP", -45, -37),
                       ("SMITH", 45, -37), ("VAULT", 23, -37), ("CLOTHES", -23, -37), ("WORLD MARKET", 14, -33), ("WARP", 0, -32), ("GUILD + ARENA", -40, 36), ("SHRINE GARDEN", 47, 33), ("HOMES", -50, 14),
                       ("HOMES", 50, 14)):
        cu = bpy.data.curves.new("l", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = text, 4.2, "CENTER", "CENTER"
        cu.offset = 0.0
        ob = bpy.data.objects.new("lbl", cu)
        ob.location = (x, y, 130)
        cu.materials.append(mat("lbl"))
        back = bpy.data.meshes.new("lb")
        w = len(text) * 2.55 + 3
        back.from_pydata([(-w / 2, -3, -0.5), (w / 2, -3, -0.5), (w / 2, 3, -0.5), (-w / 2, 3, -0.5)], [], [(0, 1, 2, 3)])
        back.materials.append(mat("iron"))
        bo = bpy.data.objects.new("lblbg", back)
        bo.location = (x, y, 129.8)
        for o in (ob, bo):
            o.visible_shadow = False
            scn.collection.objects.link(o)
            labels.append(o)
    scn.render.filepath = os.path.join(OUT, "capital_plan.png")
    bpy.ops.render.render(write_still=True)
    for o in labels:
        bpy.data.objects.remove(o, do_unlink=True)
    return scn.render.filepath


def showcase():
    """the three NPC houses (+ warp pedestal and shrine) alone, side by side"""
    hidden = [o for o in scn.collection.objects if o.type in ("MESH", "FONT") and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    before = set(scn.collection.objects)
    place(build("stage", lambda k: k.box("paving", (0, 0, -0.55), (106, 32, 1.0), bevel=0.3)))
    for nm, x, rz_ in (("smithy", -30.0, 0.0), ("shop", -10.0, 0.0), ("boutique", 10.0, 0.0), ("vault", 30.0, 0.0)):
        place(NPC_HOUSES[nm][0], (x, 2.0, 0), rz_)
    for i, x in enumerate((-32.0, -8.2, 12.6, 32.5)):
        place(folk[i], (x, -5.4, 0.0))
    cam.data.type, cam.data.lens = "PERSP", 55
    pos, aim = Vector((-18, -104, 45)), Vector((0, 0, 4.2))
    cam.location, cam.rotation_euler = pos, (aim - pos).to_track_quat("-Z", "Y").to_euler()
    scn.render.resolution_x, scn.render.resolution_y = 2200, 900
    scn.render.filepath = os.path.join(OUT, "capital_npc_houses.png")
    bpy.ops.render.render(write_still=True)
    for o in set(scn.collection.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in hidden:
        o.hide_render = False
    return scn.render.filepath
