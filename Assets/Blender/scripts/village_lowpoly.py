"""
Aetherspire Online - Dawnhollow Village (Floor 0) building kit + layout. Low-poly faceted, same style family as
the bear / Ember Greatsword / Stormcaller bow. Run inside Blender (live MCP or headless) -> collection "Village".

Buildings (each one object per colour, named "<Building>_<colour>", origin = ground centre, front door = local -Y):
  Inn (2 floors, red roof)        Shop (potions/items, green roof, striped awning + counter)
  Blacksmith (stone, slate roof, open forge shed + anvil)   Tailor (cosmetics, purple roof, mannequin)
  Shrine (stat reset, glowing orb) HouseA/B/C (plain houses)  Fountain (centre, aether crystal)
  WarpPedestal (floating crystal + rune ring)  Gate (exit toward the Floor 1 bridge)  NoticeBoard
  Decor: lamp posts, market stall, barrels, crates, benches.
Units metres (2.85 studs/m in Roblox; a player is ~1.75 m). Layout: Blender +Y = toward Floor 1 (Roblox +Z).
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

random.seed(11)
COLL = "Village"
COL = {  # sRGB
    "plaster": (0.93, 0.87, 0.74), "wood": (0.38, 0.25, 0.16), "woodLight": (0.62, 0.45, 0.28),
    "stone": (0.64, 0.63, 0.66), "stoneDark": (0.44, 0.44, 0.50),
    "roofRed": (0.74, 0.28, 0.21), "roofBlue": (0.27, 0.42, 0.70), "roofGreen": (0.34, 0.57, 0.33),
    "roofPurple": (0.52, 0.33, 0.68), "roofSlate": (0.30, 0.33, 0.40), "roofTeal": (0.20, 0.56, 0.56),
    "glass": (0.28, 0.42, 0.62), "gold": (0.86, 0.63, 0.22), "iron": (0.24, 0.23, 0.27),
    "water": (0.35, 0.66, 0.96), "aether": (0.45, 0.90, 1.00), "ember": (1.00, 0.45, 0.10),
    "lampglow": (1.00, 0.85, 0.50), "clothRed": (0.86, 0.26, 0.24), "clothWhite": (0.96, 0.94, 0.88),
    "clothPurple": (0.60, 0.36, 0.76), "clothBlue": (0.25, 0.50, 0.85), "paper": (0.96, 0.92, 0.80),
    "flower": (0.95, 0.45, 0.60), "leaf": (0.36, 0.60, 0.30),
}
# same colour, separate objects (the game animates them independently)
for _k in ("aetherRunes", "aetherCrystal", "aetherShards", "aetherOrb", "aetherTop"):
    COL[_k] = COL["aether"]
GLOW = {"aether", "ember", "lampglow", "aetherRunes", "aetherCrystal", "aetherShards", "aetherOrb", "aetherTop"}
FLOOR = 0.32  # top of the stone foundation


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    m = bpy.data.materials.get("VIL_" + name) or bpy.data.materials.new("VIL_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(COL[name]), 1)
    bsdf.inputs["Roughness"].default_value = 0.2 if name in ("water", "glass") else 0.8
    if name in GLOW:
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*lin(COL[name]), 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 3.0
    m.diffuse_color = (*lin(COL[name]), 1)
    return m


old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)

UP = Vector((0, 0, 1))


def basisM(U, V, W, o=(0, 0, 0)):
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = U[i], V[i], W[i], o[i]
    return m


def jit(a):
    return Vector(((random.random() - 0.5) * a, (random.random() - 0.5) * a, (random.random() - 0.5) * a))


class Kit:
    """Accumulates geometry per colour for one building / prop, then makes one object per colour."""

    def __init__(self, name):
        self.name = name
        self.acc = {}

    def merge(self, col, t, M=None):
        if M is not None:
            bmesh.ops.transform(t, matrix=M, verts=t.verts)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        me = bpy.data.meshes.new("tmp")
        t.to_mesh(me)
        t.free()
        self.acc.setdefault(col, bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, col, c, s, M=None, bevel=0.0, jitter=0.0):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        for v in t.verts:
            v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
        if bevel > 0:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        if jitter:
            for v in t.verts:
                v.co += jit(jitter)
        self.merge(col, t, Matrix.Translation(c) @ (M or Matrix.Identity(4)))

    def cyl(self, col, c, r, h, segs=8, r_top=None, rot=math.pi / 8):
        t = bmesh.new()
        rings = []
        for z, rr in ((0, r), (h, r if r_top is None else r_top)):
            rings.append([t.verts.new((rr * math.cos(i * 2 * math.pi / segs + rot), rr * math.sin(i * 2 * math.pi / segs + rot), z)) for i in range(segs)])
        a, b = rings
        for i in range(segs):
            t.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
        t.faces.new(list(reversed(a)))
        t.faces.new(b)
        self.merge(col, t, Matrix.Translation(c))

    def ring(self, col, c, ro, ri, h, segs=8, rot=math.pi / 8):
        t = bmesh.new()
        L = lambda r, z: [t.verts.new((r * math.cos(i * 2 * math.pi / segs + rot), r * math.sin(i * 2 * math.pi / segs + rot), z)) for i in range(segs)]
        ob, ot, ib, it = L(ro, 0), L(ro, h), L(ri, 0), L(ri, h)
        for i in range(segs):
            j = (i + 1) % segs
            t.faces.new((ob[i], ob[j], ot[j], ot[i]))
            t.faces.new((ib[j], ib[i], it[i], it[j]))
            t.faces.new((ot[i], ot[j], it[j], it[i]))
            t.faces.new((ob[j], ob[i], ib[i], ib[j]))
        self.merge(col, t, Matrix.Translation(c))

    def gem(self, col, c, r, segs=6, rings=4):
        t = bmesh.new()
        bmesh.ops.create_uvsphere(t, u_segments=segs, v_segments=rings, radius=1.0)
        for v in t.verts:
            v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
        self.merge(col, t, Matrix.Translation(c))

    def prism(self, col, pts, thick, M):
        """Polygon pts [(u, v)] extruded +-thick/2 along w; M maps (u, v, w) -> local."""
        t = bmesh.new()
        f = [t.verts.new((u, v, thick / 2)) for u, v in pts]
        b = [t.verts.new((u, v, -thick / 2)) for u, v in pts]
        t.faces.new(f)
        t.faces.new(list(reversed(b)))
        n = len(pts)
        for i in range(n):
            t.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
        self.merge(col, t, M)

    def hexa(self, col, quad, n):
        """Slab from a quad (4 Vectors) and an offset vector n."""
        t = bmesh.new()
        lo = [t.verts.new(p) for p in quad]
        hi = [t.verts.new(p + n) for p in quad]
        t.faces.new(list(reversed(lo)))
        t.faces.new(hi)
        for i in range(4):
            j = (i + 1) % 4
            t.faces.new((lo[i], lo[j], hi[j], hi[i]))
        self.merge(col, t)

    def pyramid(self, col, c, a, h, b=None):
        t = bmesh.new()
        b = a if b is None else b
        base = [t.verts.new((x, y, 0)) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
        top = t.verts.new((0, 0, h))
        t.faces.new(list(reversed(base)))
        for i in range(4):
            t.faces.new((base[i], base[(i + 1) % 4], top))
        self.merge(col, t, Matrix.Translation(c))

    def finish(self, pos, front=(0, -1)):
        """Place at pos (x, y) with its front (local -Y) facing direction front (x, y)."""
        ang = math.atan2(front[0], -front[1])
        for col, bm in self.acc.items():
            name = f"{self.name}_{col}"
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(name, me)
            coll.objects.link(ob)
            ob.data.materials.append(material(col))
            for p in ob.data.polygons:
                p.use_smooth = False
            ob.location = (pos[0], pos[1], 0)
            ob.rotation_euler = (0, 0, ang)
        self.acc = {}


# ---------- building parts (local coords: origin = ground centre, front = -Y) ----------
FACES = {"F": (Vector((0, -1, 0)), Vector((1, 0, 0))), "B": (Vector((0, 1, 0)), Vector((-1, 0, 0))),
         "L": (Vector((-1, 0, 0)), Vector((0, -1, 0))), "R": (Vector((1, 0, 0)), Vector((0, 1, 0)))}


def facebox(k, col, face, w, d, u, z, st, sn, sz, out, bevel=0.0):
    n, t = FACES[face]
    half = d / 2 if face in "FB" else w / 2
    c = n * (half + out) + t * u + Vector((0, 0, z))
    k.box(col, c, (st, sn, sz), basisM(t, n, UP), bevel)


def window(k, face, w, d, u, zc, ww, wh, shutter=None):
    facebox(k, "glass", face, w, d, u, zc, ww, 0.06, wh, 0.0)
    facebox(k, "wood", face, w, d, u, zc + wh / 2 + 0.035, ww + 0.14, 0.1, 0.07, 0.03)
    facebox(k, "woodLight", face, w, d, u, zc - wh / 2 - 0.035, ww + 0.26, 0.18, 0.07, 0.06)
    for s in (-1, 1):
        facebox(k, "wood", face, w, d, u + s * (ww / 2 + 0.035), zc, 0.07, 0.1, wh, 0.03)
    facebox(k, "wood", face, w, d, u, zc, 0.045, 0.06, wh, 0.03)
    facebox(k, "wood", face, w, d, u, zc, ww, 0.06, 0.045, 0.03)
    if shutter:
        for s in (-1, 1):
            facebox(k, shutter, face, w, d, u + s * (ww / 2 + 0.08 + ww * 0.22), zc, ww * 0.44, 0.05, wh + 0.04, 0.03)


def door(k, face, w, d, u, dw=1.1, dh=2.1, floor=FLOOR):
    facebox(k, "woodLight", face, w, d, u, floor + dh / 2, dw, 0.08, dh, 0.02)
    for i in (-1, 0, 1):  # planks
        facebox(k, "wood", face, w, d, u + i * dw / 3, floor + dh / 2, 0.03, 0.04, dh - 0.1, 0.06)
    facebox(k, "wood", face, w, d, u, floor + dh + 0.07, dw + 0.26, 0.14, 0.14, 0.03)
    for s in (-1, 1):
        facebox(k, "wood", face, w, d, u + s * (dw / 2 + 0.06), floor + dh / 2, 0.12, 0.14, dh, 0.03)
    facebox(k, "gold", face, w, d, u + dw * 0.3, floor + dh * 0.48, 0.08, 0.06, 0.08, 0.09)
    facebox(k, "stone", face, w, d, u, 0.09, dw + 0.5, 0.5, 0.18, 0.25, bevel=0.03)


def gable(k, roof, wall, w, d, z0, rise, over=0.35, t=0.14):
    """Gable roof, ridge along X; triangle gable ends in the wall colour."""
    hd = d / 2 + over
    ang = math.atan2(rise, d / 2)
    W = w / 2 + over
    zr = z0 + rise + t * 0.5
    zE = zr - hd * math.tan(ang)
    for s in (-1, 1):
        q = [Vector((-W, 0, zr)), Vector((W, 0, zr)), Vector((W, s * hd, zE)), Vector((-W, s * hd, zE))]
        for p in q:
            p += jit(0.03)
        k.hexa(roof, q, Vector((0, s * math.sin(ang), math.cos(ang))) * t)
    k.box("wood", (0, 0, zr + t * 0.9), (2 * W + 0.1, 0.24, 0.16))
    for s in (-1, 1):
        k.prism(wall, [(-d / 2, z0), (d / 2, z0), (0, z0 + rise)], 0.12,
                basisM(Vector((0, 1, 0)), UP, Vector((1, 0, 0)), (s * (w / 2 - 0.06), 0, 0)))


def house_base(k, w, d, h, roof, rise, floors=(), wall="plaster", timber=True, chimney=None):
    k.box("stone", (0, 0, FLOOR / 2), (w + 0.3, d + 0.3, FLOOR), bevel=0.05, jitter=0.03)
    k.box(wall, (0, 0, FLOOR + h / 2), (w, d, h), bevel=0.02)
    if timber:
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.box("wood", (sx * w / 2, sy * d / 2, FLOOR + h / 2), (0.2, 0.2, h + 0.02))
        for z in (FLOOR + 0.08, *floors, FLOOR + h - 0.08):
            for sy in (-1, 1):
                k.box("wood", (0, sy * (d / 2 + 0.02), z), (w + 0.2, 0.12, 0.16))
            for sx in (-1, 1):
                k.box("wood", (sx * (w / 2 + 0.02), 0, z), (0.12, d + 0.2, 0.16))
    gable(k, roof, wall, w, d, FLOOR + h, rise)
    if chimney is not None:
        cx = chimney
        k.box("stone", (cx, d * 0.2, FLOOR + h + rise * 0.7), (0.6, 0.6, rise * 1.2 + 0.6), bevel=0.04, jitter=0.03)
        k.box("stoneDark", (cx, d * 0.2, FLOOR + h + rise * 1.3 + 0.35), (0.72, 0.72, 0.14), bevel=0.02)


def sign(k, face, w, d, u, z, icon):
    n, t = FACES[face]
    half = d / 2 if face in "FB" else w / 2
    facebox(k, "wood", face, w, d, u, z, 0.1, 0.85, 0.1, 0.42)
    for s in (-0.25, 0.25):
        facebox(k, "iron", face, w, d, u, z - 0.12, 0.03, 0.03, 0.2, 0.62 + s)
    facebox(k, "woodLight", face, w, d, u, z - 0.48, 0.07, 0.78, 0.52, 0.62, bevel=0.015)
    base = n * (half + 0.62) + t * u + Vector((0, 0, z - 0.48))
    B = basisM(t, n, UP)

    def ib(col, o, s):  # icon box at offset (along n, z) poking through both faces of the board
        k.box(col, base + n * o[0] + Vector((0, 0, o[1])), (0.13, s[0], s[1]), B)
    if icon == "mug":
        ib("gold", (-0.04, 0), (0.22, 0.26))
        ib("gold", (0.15, 0.01), (0.06, 0.14))
        ib("clothWhite", (-0.04, 0.15), (0.24, 0.06))
    elif icon == "potion":
        k.gem("clothRed", base, (0.08 if abs(t.x) > 0.5 else 0.15, 0.15 if abs(t.x) > 0.5 else 0.08, 0.15))
        ib("glass", (0, 0.17), (0.08, 0.1))
    elif icon == "anvil":
        ib("iron", (0, 0.08), (0.36, 0.08))
        ib("iron", (0, 0), (0.12, 0.1))
        ib("iron", (0, -0.08), (0.26, 0.06))
    elif icon == "shirt":
        ib("clothPurple", (0, -0.02), (0.22, 0.26))
        for s in (-1, 1):
            ib("clothPurple", (s * 0.15, 0.07), (0.1, 0.1))


def awning(k, w, d, z_top, depth, drop, width, cols, stripes=6):
    y0 = -d / 2
    for i in range(stripes):
        x0 = -width / 2 + i * width / stripes
        x1 = x0 + width / stripes
        q = [Vector((x0, y0, z_top)), Vector((x1, y0, z_top)), Vector((x1, y0 - depth, z_top - drop)), Vector((x0, y0 - depth, z_top - drop))]
        k.hexa(cols[i % 2], q, Vector((0, 0, 0.06)))
    for s in (-1, 1):
        k.box("wood", (s * (width / 2 - 0.05), y0 - depth + 0.05, (z_top - drop) / 2), (0.1, 0.1, z_top - drop))


# ---------- buildings ----------
def inn():
    k = Kit("Inn")
    w, d, h = 7.6, 5.4, 5.0
    house_base(k, w, d, h, "roofRed", 2.4, floors=(FLOOR + 2.5,), chimney=-2.4)
    k.box("stone", (2.6, d * 0.2, FLOOR + h + 1.7), (0.6, 0.6, 2.6), bevel=0.04, jitter=0.03)
    k.box("stoneDark", (2.6, d * 0.2, FLOOR + h + 3.05), (0.72, 0.72, 0.14))
    door(k, "F", w, d, 0, 1.4, 2.2)
    for u in (-2.6, 2.6):
        window(k, "F", w, d, u, FLOOR + 1.3, 1.1, 1.0, "roofRed")
    for u in (-2.7, -0.95, 0.95, 2.7):
        window(k, "F", w, d, u, FLOOR + 3.75, 0.8, 0.9, "roofRed")
    for f in ("L", "R"):
        for z in (FLOOR + 1.3, FLOOR + 3.75):
            window(k, f, w, d, 0, z, 0.8, 0.9, "roofRed")
    for u in (-1.8, 1.8):
        window(k, "B", w, d, u, FLOOR + 3.75, 0.8, 0.9, "roofRed")
    # X braces on the side walls (upper floor)
    for sx in (-1, 1):
        for s in (-1, 1):
            k.box("wood", (sx * (w / 2 + 0.03), s * d * 0.3, FLOOR + 3.75), (0.1, 0.1, 1.9),
                  Matrix.Rotation(math.radians(30 * s), 4, "X"))
    sign(k, "F", w, d, 3.45, FLOOR + 2.85, "mug")
    for u in (-1.1, 1.1):  # lanterns by the door
        facebox(k, "iron", "F", w, d, u, FLOOR + 2.1, 0.3, 0.3, 0.38, 0.18)
        facebox(k, "lampglow", "F", w, d, u, FLOOR + 2.1, 0.2, 0.36, 0.26, 0.18)
    # porch roof over the door
    q = [Vector((-1.5, -d / 2, FLOOR + 2.75)), Vector((1.5, -d / 2, FLOOR + 2.75)), Vector((1.5, -d / 2 - 1.0, FLOOR + 2.4)), Vector((-1.5, -d / 2 - 1.0, FLOOR + 2.4))]
    k.hexa("roofRed", q, Vector((0, 0, 0.1)))
    for s in (-1, 1):
        k.box("wood", (s * 1.4, -d / 2 - 0.9, (FLOOR + 2.4) / 2), (0.14, 0.14, FLOOR + 2.4))
    return k


def shop():
    k = Kit("Shop")
    w, d, h = 5.2, 4.2, 2.9
    house_base(k, w, d, h, "roofGreen", 1.8)
    door(k, "F", w, d, -1.5, 1.1, 2.1)
    window(k, "F", w, d, 0.9, FLOOR + 1.5, 1.7, 1.1)
    window(k, "L", w, d, -0.6, FLOOR + 1.5, 0.9, 0.9, "roofGreen")
    window(k, "R", w, d, 0, FLOOR + 1.5, 0.9, 0.9, "roofGreen")
    awning(k, w, d, FLOOR + 2.6, 1.3, 0.5, 4.8, ("clothRed", "clothWhite"))
    k.box("woodLight", (0.9, -d / 2 - 0.75, 0.45), (2.2, 0.6, 0.9), bevel=0.03)
    k.box("wood", (0.9, -d / 2 - 0.75, 0.93), (2.3, 0.7, 0.07))
    for i, col in enumerate(("clothRed", "clothBlue", "leaf", "clothRed", "clothBlue")):
        x = 0.1 + i * 0.4
        k.gem(col, (x, -d / 2 - 0.75, 1.08), (0.09, 0.09, 0.11))
        k.box("glass", (x, -d / 2 - 0.75, 1.22), (0.05, 0.05, 0.08))
    sign(k, "L", w, d, 1.3, FLOOR + 2.5, "potion")  # side wall (the awning covers the front)
    for x, y in ((2.95, -1.2), (2.95, -0.45)):
        k.box("woodLight", (x, y, 0.3), (0.6, 0.6, 0.6), bevel=0.03, jitter=0.02)
    return k


def tailor():
    k = Kit("Tailor")
    w, d, h = 4.6, 4.0, 2.9
    house_base(k, w, d, h, "roofPurple", 1.8)
    door(k, "F", w, d, 0, 1.1, 2.1)
    for u in (-1.45, 1.45):
        window(k, "F", w, d, u, FLOOR + 1.5, 0.9, 1.0, "roofPurple")
    window(k, "R", w, d, 0.6, FLOOR + 1.5, 0.9, 0.9, "roofPurple")
    awning(k, w, d, FLOOR + 2.6, 1.0, 0.4, 4.2, ("clothPurple", "clothWhite"))
    sign(k, "R", w, d, -1.2, FLOOR + 2.5, "shirt")  # side wall (the awning covers the front)
    # mannequin in front
    mx, my = -1.6, -d / 2 - 1.1
    k.cyl("stoneDark", (mx, my, 0), 0.3, 0.1)
    k.box("iron", (mx, my, 0.5), (0.06, 0.06, 0.9))
    k.cyl("clothPurple", (mx, my, 0.9), 0.22, 0.65, r_top=0.3)
    k.cyl("gold", (mx, my, 1.54), 0.31, 0.06)
    k.gem("woodLight", (mx, my, 1.78), (0.16, 0.16, 0.18))
    k.box("clothBlue", (mx + 0.32, my - 0.05, 1.2), (0.12, 0.3, 0.5))  # cape fold
    return k


def blacksmith():
    k = Kit("Blacksmith")
    w, d, h = 5.0, 4.2, 2.9
    house_base(k, w, d, h, "roofSlate", 1.7, wall="stone", timber=False)
    door(k, "F", w, d, -1.3, 1.2, 2.1)
    window(k, "F", w, d, 1.0, FLOOR + 1.5, 1.0, 0.9)
    window(k, "L", w, d, 0, FLOOR + 1.5, 0.9, 0.9)
    # open forge shed on the +X side
    x0, x1 = w / 2, w / 2 + 3.0
    for x in (x1 - 0.1,):
        for y in (-1.8, 1.8):
            k.box("wood", (x, y, 1.35), (0.2, 0.2, 2.7))
    q = [Vector((x0, -2.1, FLOOR + 2.95)), Vector((x0, 2.1, FLOOR + 2.95)), Vector((x1 + 0.3, 2.1, 2.6)), Vector((x1 + 0.3, -2.1, 2.6))]
    k.hexa("roofSlate", q, Vector((0, 0, 0.12)))
    k.box("stoneDark", (x0 + 1.5, 0, 0.05), (3.0, 4.0, 0.1), jitter=0.02)
    # forge + chimney
    fx = x0 + 0.8
    k.box("stone", (fx, 1.1, 0.5), (1.4, 1.3, 1.0), bevel=0.05, jitter=0.03)
    k.box("ember", (fx, 1.1, 1.02), (1.0, 0.9, 0.06))
    k.box("stone", (fx, 1.6, 2.7), (0.8, 0.6, 3.6), bevel=0.04, jitter=0.03)
    k.box("stoneDark", (fx, 1.6, 4.55), (0.95, 0.75, 0.15))
    # anvil
    ax, ay = x0 + 1.7, -0.6
    k.box("wood", (ax, ay, 0.3), (0.5, 0.5, 0.6), bevel=0.03)
    k.box("iron", (ax, ay, 0.7), (0.24, 0.3, 0.2))
    k.box("iron", (ax, ay, 0.88), (0.36, 0.75, 0.16), bevel=0.02)
    k.gem("iron", (ax, ay - 0.5, 0.88), (0.09, 0.2, 0.07), segs=4, rings=4)
    # water barrel + weapon rack
    k.cyl("woodLight", (x1 - 0.5, -1.4, 0), 0.32, 0.8)
    k.cyl("water", (x1 - 0.5, -1.4, 0.72), 0.28, 0.05)
    for z in (0.15, 0.6):
        k.ring("iron", (x1 - 0.5, -1.4, z), 0.34, 0.31, 0.06)
    k.box("wood", (x0 + 0.15, -1.2, 1.4), (0.1, 1.6, 0.1))
    for i in range(3):
        k.box("iron", (x0 + 0.2, -1.7 + i * 0.5, 1.15), (0.05, 0.09, 1.0))
        k.box("gold", (x0 + 0.2, -1.7 + i * 0.5, 1.6), (0.07, 0.22, 0.05))
    sign(k, "F", w, d, -2.15, FLOOR + 2.4, "anvil")
    return k


def house(name, w, d, h, roof, rise, floors=(), chimney=None, flowers=False):
    k = Kit(name)
    house_base(k, w, d, h, roof, rise, floors=floors, chimney=chimney)
    door(k, "F", w, d, 0, 1.0, 2.0)
    for u in (-w * 0.3, w * 0.3):
        window(k, "F", w, d, u, FLOOR + 1.4, 0.75, 0.8, roof)
        if flowers:
            facebox(k, "woodLight", "F", w, d, u, FLOOR + 0.92, 0.9, 0.22, 0.18, 0.12)
            for j in range(4):
                facebox(k, "flower" if j % 2 == 0 else "leaf", "F", w, d, u - 0.3 + j * 0.2, FLOOR + 1.07, 0.15, 0.15, 0.15, 0.13)
    if floors:
        for u in (-w * 0.3, w * 0.3):
            window(k, "F", w, d, u, FLOOR + 3.3, 0.7, 0.75, roof)
    window(k, "L", w, d, 0, FLOOR + 1.4, 0.75, 0.8, roof)
    window(k, "R", w, d, 0, FLOOR + 1.4, 0.75, 0.8, roof)
    return k


def shrine():
    k = Kit("Shrine")
    k.box("stone", (0, 0, 0.15), (4.6, 4.6, 0.3), bevel=0.05, jitter=0.02)
    k.box("stone", (0, 0, 0.45), (3.8, 3.8, 0.3), bevel=0.05, jitter=0.02)
    k.box("stone", (0, -2.55, 0.08), (1.6, 0.5, 0.16), bevel=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl("roofRed", (sx * 1.45, sy * 1.45, 0.6), 0.17, 2.6)
            k.box("gold", (sx * 1.45, sy * 1.45, 0.68), (0.42, 0.42, 0.14))
    for s in (-1, 1):
        k.box("wood", (0, s * 1.45, 3.15), (3.4, 0.24, 0.22))
        k.box("wood", (s * 1.45, 0, 3.15), (0.24, 3.4, 0.22))
    k.pyramid("roofTeal", (0, 0, 3.26), 2.3, 1.6)
    k.box("wood", (0, 0, 3.26), (4.7, 4.7, 0.12))
    k.gem("gold", (0, 0, 4.95), (0.14, 0.14, 0.26))
    k.cyl("stoneDark", (0, 0, 0.6), 0.38, 0.85, segs=8, r_top=0.3)
    k.gem("aetherOrb", (0, 0, 2.0), (0.32, 0.32, 0.32), segs=8, rings=6)
    k.ring("gold", (0, 0, 1.97), 0.62, 0.55, 0.06, segs=12)
    return k


def fountain():
    k = Kit("Fountain")
    k.ring("stone", (0, 0, 0), 2.35, 2.0, 0.65, segs=10)
    k.ring("stoneDark", (0, 0, 0.65), 2.45, 1.95, 0.12, segs=10)
    k.cyl("stoneDark", (0, 0, 0), 2.02, 0.15, segs=10)
    k.cyl("water", (0, 0, 0.15), 2.0, 0.37, segs=10)
    k.cyl("stone", (0, 0, 0.5), 0.38, 1.2, segs=8, r_top=0.3)
    k.ring("stone", (0, 0, 1.6), 0.95, 0.78, 0.28, segs=8)
    k.cyl("stoneDark", (0, 0, 1.55), 0.8, 0.08, segs=8)
    k.cyl("water", (0, 0, 1.63), 0.78, 0.2, segs=8)
    k.cyl("stone", (0, 0, 1.8), 0.14, 0.55, segs=6)
    k.gem("aetherTop", (0, 0, 2.75), (0.24, 0.24, 0.42), segs=6, rings=4)
    for i in range(4):  # water falling from the upper bowl
        a = i * math.pi / 2 + math.pi / 4
        k.box("water", (math.cos(a) * 1.0, math.sin(a) * 1.0, 1.15), (0.3, 0.06, 0.9), Matrix.Rotation(a + math.pi / 2, 4, "Z"))
    return k


def warp():
    k = Kit("WarpPedestal")
    k.cyl("stone", (0, 0, 0), 2.0, 0.3, segs=8)
    k.cyl("stoneDark", (0, 0, 0.3), 1.6, 0.22, segs=8)
    k.ring("aetherRunes", (0, 0, 0.52), 1.42, 1.28, 0.03, segs=16)
    k.ring("aetherRunes", (0, 0, 0.52), 0.7, 0.62, 0.03, segs=12)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        p = (math.cos(a) * 1.75, math.sin(a) * 1.75)
        k.box("stone", (p[0], p[1], 0.95), (0.34, 0.34, 1.3), bevel=0.03, jitter=0.02)
        k.box("stoneDark", (p[0], p[1], 1.66), (0.44, 0.44, 0.12))
        k.gem("aether", (p[0], p[1], 1.9), (0.1, 0.1, 0.18), segs=4, rings=4)
    k.gem("aetherCrystal", (0, 0, 2.3), (0.34, 0.34, 0.7), segs=6, rings=4)
    for i in range(3):
        a = i * 2 * math.pi / 3
        k.gem("aetherShards", (math.cos(a) * 0.75, math.sin(a) * 0.75, 2.0 + 0.2 * i), (0.07, 0.07, 0.14), segs=4, rings=4)
    return k


def gate():
    k = Kit("Gate")
    for s in (-1, 1):
        k.box("stone", (s * 2.7, 0, 2.1), (0.9, 0.9, 4.2), bevel=0.05, jitter=0.03)
        k.box("stoneDark", (s * 2.7, 0, 4.3), (1.1, 1.1, 0.25), bevel=0.03)
        k.box("iron", (s * 2.7, -0.52, 2.6), (0.28, 0.2, 0.36))
        k.box("lampglow", (s * 2.7, -0.55, 2.6), (0.18, 0.2, 0.24))
    k.box("wood", (0, 0, 4.05), (6.8, 0.6, 0.5), bevel=0.03)
    gable(k, "roofRed", "wood", 6.6, 1.2, 4.3, 0.8, over=0.25, t=0.12)
    k.box("clothBlue", (0, -0.33, 3.35), (1.8, 0.05, 0.9))
    k.prism("clothBlue", [(-0.9, 0), (0.9, 0), (0, -0.35)], 0.05, basisM(Vector((1, 0, 0)), UP, Vector((0, 1, 0)), (0, -0.33, 2.9)))
    k.gem("aether", (0, -0.38, 3.4), (0.16, 0.06, 0.22), segs=4, rings=4)
    return k


def notice_board():
    k = Kit("NoticeBoard")
    for s in (-1, 1):
        k.box("wood", (s * 0.9, 0, 1.1), (0.14, 0.14, 2.2))
    k.box("woodLight", (0, 0, 1.45), (1.9, 0.1, 1.1), bevel=0.02)
    gable(k, "roofRed", "wood", 2.1, 0.5, 2.15, 0.35, over=0.15, t=0.08)
    for i, (x, z, r) in enumerate(((-0.55, 1.6, 4), (0.05, 1.7, -6), (0.55, 1.5, 3), (-0.3, 1.2, -3), (0.35, 1.15, 7))):
        k.box("paper", (x, -0.07, z), (0.38, 0.02, 0.32), Matrix.Rotation(math.radians(r), 4, "Y"))
        k.box("clothRed", (x, -0.09, z + 0.13), (0.05, 0.02, 0.05))
    return k


def lamp(name):
    k = Kit(name)
    k.box("stone", (0, 0, 0.12), (0.45, 0.45, 0.24), bevel=0.03)
    k.cyl("iron", (0, 0, 0.24), 0.07, 2.3, segs=6)
    k.box("iron", (0, -0.25, 2.45), (0.06, 0.5, 0.06))
    k.box("iron", (0, -0.45, 2.22), (0.3, 0.3, 0.06))
    k.box("iron", (0, -0.45, 1.86), (0.3, 0.3, 0.06))
    k.box("lampglow", (0, -0.45, 2.04), (0.22, 0.22, 0.3))
    k.pyramid("iron", (0, -0.45, 2.25), 0.2, 0.18)
    return k


def stall(name):
    k = Kit(name)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("wood", (sx * 1.0, sy * 0.6, 1.1), (0.12, 0.12, 2.2))
    k.box("woodLight", (0, -0.2, 0.45), (2.0, 0.8, 0.9), bevel=0.03)
    for i in range(5):
        x0 = -1.15 + i * 0.46
        q = [Vector((x0, 0.75, 2.3)), Vector((x0 + 0.46, 0.75, 2.3)), Vector((x0 + 0.46, -0.85, 1.95)), Vector((x0, -0.85, 1.95))]
        k.hexa("clothBlue" if i % 2 == 0 else "clothWhite", q, Vector((0, 0, 0.05)))
    for i, col in enumerate(("clothRed", "leaf", "gold", "clothRed")):
        k.gem(col, (-0.6 + i * 0.4, -0.25, 0.98), (0.14, 0.14, 0.1), segs=6, rings=4)
    return k


def barrels_crates(name, items):
    k = Kit(name)
    for kind, x, y in items:
        if kind == "barrel":
            k.cyl("woodLight", (x, y, 0), 0.3, 0.8)
            for z in (0.12, 0.62):
                k.ring("iron", (x, y, z), 0.32, 0.29, 0.06)
            k.cyl("wood", (x, y, 0.8), 0.27, 0.02)
        else:
            s = 0.55 + random.random() * 0.15
            k.box("woodLight", (x, y, s / 2), (s, s, s), Matrix.Rotation(random.random() * 0.4, 4, "Z"), bevel=0.03)
    return k


def bench(name):
    k = Kit(name)
    k.box("woodLight", (0, 0, 0.45), (1.6, 0.45, 0.08), bevel=0.02)
    for s in (-1, 1):
        k.box("wood", (s * 0.65, 0, 0.22), (0.1, 0.4, 0.44))
    return k


# ---------- layout (fountain at the centre; +Y = exit toward Floor 1) ----------
def face_center(x, y):
    return (-x, -y)


fountain().finish((0, 0))
gate().finish((0, 14.8), (0, -1))
warp().finish((6.0, 10.0))
notice_board().finish((-3.4, 4.2), (0.6, -0.8))
inn().finish((-10.0, 4.0), (1, 0))
blacksmith().finish((8.6, 2.6), (-1, 0))
shop().finish((-5.8, -9.4), (0, 1))
tailor().finish((3.0, -9.6), (0, 1))
shrine().finish((10.6, -9.0), (-0.7, 0.7))
house("HouseA", 3.8, 3.2, 2.6, "roofBlue", 1.6, flowers=True).finish((-11.6, -5.2), (1, 0))
house("HouseB", 4.4, 3.4, 4.4, "roofRed", 1.8, floors=(FLOOR + 2.2,), chimney=1.2).finish((-10.6, 12.4), (1, -0.3))
house("HouseC", 3.4, 3.0, 2.5, "roofGreen", 2.0, flowers=True).finish((11.4, 11.6), (-1, -0.3))
for i, (x, y) in enumerate(((3.2, 3.2), (-3.2, -3.2), (3.2, -3.2), (-2.6, 9.5), (2.6, 13.2), (-2.6, 13.2))):
    lamp(f"Lamp{i + 1}").finish((x, y), face_center(x, y))
stall("Stall1").finish((-3.9, -5.0), (0.3, 1))  # clear of the spawn plaza
barrels_crates("Props1", [("barrel", 0, 0), ("barrel", 0.65, 0.2), ("crate", 0.2, -0.7)]).finish((13.6, 5.6))
barrels_crates("Props2", [("crate", 0, 0), ("crate", 0.1, 0.7), ("barrel", -0.7, 0.3)]).finish((-8.6, -12.4))
bench("Bench1").finish((0, -3.6), (0, 1))
bench("Bench2").finish((0, 3.6), (0, -1))

bpy.context.view_layer.update()
tris = 0
for o in coll.objects:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
names = sorted({o.name.split("_")[0] for o in coll.objects})
print("[VILLAGE] objects", len(coll.objects), "pieces", len(names), names, "tris", tris)
