"""BOW REWORK preview - all 11 skills (user 2026-12-07: "ทำสกิลต่อไปให้ครบหน่อย"). Serrated Arrow (bow_rework_serrated.py) was
approved ("ดูดีมาก"): the actor is the BOW ITSELF, magnified - never a summon; the held bow stays in the hand.
  Full great bow : Serrated Arrow, Arrow Rain, Shockwave Arrow       Half bow (flashes on release): Somersault, Pinning, Barbed
  Small pieces   : Hawk Eye, Rapid Nock, Sniper's Focus (gold)       Evasive Roll, Mirage Step (silver)
  Accents        : bleed = soft red, stun = emerald, buff = gold, defence = silver.   Character moves = bow_skills.py, unchanged.
Preview only (nothing exported to the game):  exec(open(r"<repo>/Assets/Blender/scripts/bow_rework_all.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
TMP = os.path.join(os.environ.get("TEMP", "."), "bow_rework_proto")
INTERVAL = 3.4

_c = bpy.data.collections.get("Bow")
if _c is None or not _c.objects:  # the held bow's source meshes live in their own scene (a preview rebuild wipes its scene)
    if _c:
        bpy.data.collections.remove(_c)
    bpy.context.window.scene = bpy.data.scenes.get("BowSource") or bpy.data.scenes.new("BowSource")
    with contextlib.redirect_stdout(io.StringIO()):
        exec(open(os.path.join(SCR, "bow_lowpoly.py"), encoding="utf-8").read(), {"__name__": "bl"})

ORDER = ["BowSerrated", "BowRain", "BowShock", "BowFlipShot", "BowPin", "BowBarbed", "BowHawk", "BowRapid", "BowSniper", "BowRoll",
         "BowMirage"]
TITLES = ["1 Serrated Arrow", "2 Arrow Rain", "3 Shockwave Arrow", "4 Somersault Volley", "5 Pinning Shot", "6 Barbed Volley",
          "7 Hawk Eye", "8 Rapid Nock", "9 Sniper's Focus", "10 Evasive Roll", "11 Mirage Step"]
MOTION = {n: [(0.0, 0, 0, 0), (9.0, 0, 0, 0)] for n in ORDER}  # every skill starts on the same spot
MOTION["BowSerrated"] = [(0.0, 0, 0, 0), (0.52, 0, 0, 0), (0.66, -1.2, 0, 0), (9.0, -1.2, 0, 0)]
MOTION["BowFlipShot"] = [(0.0, 0, 0, 0), (0.04, 0, 0, 0), (0.25, 13, 0, 0), (0.27, 13, 0, 0), (0.44, 10, 4.5, 0), (0.62, 7, 0, 0), (9.0, 7, 0, 0)]
MOTION["BowRoll"] = [(0.0, 0, 0, 0), (0.12, 0, 0, 0), (0.30, -6.5, 1.6, 0), (0.50, -13, 0, 0), (9.0, -13, 0, 0)]
MOTION["BowMirage"] = [(0.0, 0, 0, 0), (0.14, 0, 0, 0), (0.42, 0, 0, -8), (9.0, 0, 0, -8)]

src = open(os.path.join(SCR, "bow_skills.py"), encoding="utf-8").read()
src = src.replace('OUT_DIR = os.path.join(REPO, "Assets", "Blender", "BowSkills")', 'OUT_DIR = r"%s"' % TMP)  # never overwrite the game moves
src = src.replace("\nINTERVAL = 1.6", "\nINTERVAL = %r" % INTERVAL)
src = src.replace("\nspec, seq, moves = _export_skills()", "\nCOMBO = %r\nPREVIEW_MOTION = %r\nTARGET_FWD = 28\nspec, seq, moves = _export_skills()" % (ORDER, MOTION))
G = {"__name__": "bowproto"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)

scn = bpy.context.window.scene
coll = scn.collection
FPS = G["FPS"]
GY = -2.7  # ground height in roblox space
TOTAL = int(round(INTERVAL * len(ORDER) * FPS))
scn.frame_start, scn.frame_end = 0, TOTAL


# ================================================================== basics
def bl(v):
    return Vector((-v.x, v.z, v.y + 2.7))


def loc3(x, y, z):  # roblox-local vertex -> blender-local
    return (-x, z, y)


def mat(name, rgb, glow, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, alpha)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = glow
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


NAVY = mat("BR_Navy", (0.015, 0.035, 0.16), 0.6)
BLUE = mat("BR_Blue", (0.03, 0.22, 0.9), 1.5)
SKY = mat("BR_Sky", (0.18, 0.62, 1.0), 2.5)
WHITE = mat("BR_White", (0.85, 0.95, 1.0), 4.0)
RED = mat("BR_Red", (1.0, 0.07, 0.12), 2.0)
EMER = mat("BR_Emerald", (0.05, 0.85, 0.42), 2.2)
GOLD = mat("BR_Gold", (1.0, 0.66, 0.12), 2.4)
PALEG = mat("BR_PaleGold", (1.0, 0.9, 0.55), 3.0)
SILVER = mat("BR_Silver", (0.55, 0.66, 0.78), 1.6)
GHOST = mat("BR_Ghost", (0.45, 0.62, 0.9), 1.0, 0.45)

rng = random.Random(11)
PREFIX = "BR_"
_n = [0]


def obj(bm, m, name="x"):
    _n[0] += 1
    me = bpy.data.meshes.new(f"{PREFIX}{name}{_n[0]}")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(me.name, me)
    coll.objects.link(o)
    o.rotation_mode = "QUATERNION"
    o["born"] = False
    return o


def sm(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def ramp(t, a, b):
    return sm((t - a) / (b - a))


def window(t, a, b, fade_in=0.06, fade_out=0.12):  # 0..1 alive between a and b
    return ramp(t, a, a + fade_in) * (1 - ramp(t, b - fade_out, b))


class Clock:
    frame = 0
    start = 0


def put(o, M, sx=1.0, sy=None, sz=None):
    """M = roblox CFrame; scales along roblox-local axes; scale 0 = hidden"""
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    hide = min(sx, sy, sz) < 0.02
    f = Clock.frame
    if not o["born"]:  # hidden before its own skill starts
        o["born"] = True
        if Clock.start > 0:
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=0)
            o.keyframe_insert("hide_render", frame=0)
    o.hide_viewport = o.hide_render = hide
    o.keyframe_insert("hide_viewport", frame=f)
    o.keyframe_insert("hide_render", frame=f)
    if hide:
        return
    c = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    m = c @ M @ c.inverted()
    m.translation = bl(M.translation)
    o.location = m.to_translation()
    o.rotation_quaternion = m.to_quaternion()
    o.scale = (sx, sz, sy)
    for path in ("location", "rotation_quaternion", "scale"):
        o.keyframe_insert(path, frame=f)


def hide_after(o, frame):
    o.hide_viewport = o.hide_render = True
    o.keyframe_insert("hide_viewport", frame=frame)
    o.keyframe_insert("hide_render", frame=frame)


def frame_of(d, up=Vector((0, 1, 0))):  # rotation whose -Z looks along d
    z = -d.normalized()
    y = up - z * up.dot(z)
    if y.length < 0.01:
        y = Vector((0, 0, 1)) - z * z.z
    y.normalize()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_4x4()


def at(p, rot=None):
    m = rot.copy() if rot else Matrix.Identity(4)
    m.translation = p
    return m


def along_y(p, v):  # CFrame at p whose +Y follows v
    y = v.normalized()
    x = y.orthogonal().normalized()
    m = Matrix((x, y, x.cross(y))).transposed().to_4x4()
    m.translation = p
    return m


FLAT = Matrix.Rotation(math.radians(-90), 4, "X")  # turns an XY shape onto the ground


def roll(a):
    return Matrix.Rotation(a, 4, "Z")


# ================================================================== shape library
def poly_yz(bm, pts, thick):
    a = [bm.verts.new(loc3(-thick / 2, y, z)) for y, z in pts]
    b = [bm.verts.new(loc3(thick / 2, y, z)) for y, z in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([a[i], a[j], b[j], b[i]])


def diamond(rx, ry, rz, m):
    bm = bmesh.new()
    v = [bm.verts.new(loc3(*p)) for p in ((rx, 0, 0), (-rx, 0, 0), (0, ry, 0), (0, -ry, 0), (0, 0, rz), (0, 0, -rz))]
    for a in (0, 1):
        for b in (2, 3):
            for c in (4, 5):
                bm.faces.new([v[a], v[b], v[c]])
    return obj(bm, m, "dia")


def rod(r, m, sides=6):  # along +Y, 0..1
    bm = bmesh.new()
    a = [bm.verts.new(loc3(math.cos(k / sides * math.tau) * r, 0, math.sin(k / sides * math.tau) * r)) for k in range(sides)]
    b = [bm.verts.new(loc3(math.cos(k / sides * math.tau) * r, 1, math.sin(k / sides * math.tau) * r)) for k in range(sides)]
    for k in range(sides):
        bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    return obj(bm, m, "rod")


def ring(radius, width, m, teeth=0, gaps=True):  # in the XY plane
    bm = bmesh.new()
    n = 48
    v = []
    for i in range(n):
        a = i / n * math.tau
        ro = radius + (width * 2.4 if teeth and i % (n // teeth) == 0 else width)
        v.append((bm.verts.new(loc3(math.cos(a) * radius, math.sin(a) * radius, 0)), bm.verts.new(loc3(math.cos(a) * ro, math.sin(a) * ro, 0))))
    for i in range(n):
        if gaps and i % 12 in (10, 11):
            continue
        j = (i + 1) % n
        bm.faces.new([v[i][0], v[j][0], v[j][1], v[i][1]])
    return obj(bm, m, "ring")


def burst(m, n, r0, r1):  # star in the XY plane
    bm = bmesh.new()
    for i in range(n):
        a = i / n * math.tau
        rr = r1 if i % 2 == 0 else r1 * 0.55
        bm.faces.new([bm.verts.new(loc3(math.cos(a - 0.14) * r0, math.sin(a - 0.14) * r0, 0)), bm.verts.new(loc3(math.cos(a) * rr, math.sin(a) * rr, 0)),
                      bm.verts.new(loc3(math.cos(a + 0.14) * r0, math.sin(a + 0.14) * r0, 0))])
    return obj(bm, m, "burst")


def spike(h, r, m):  # up +Y from 0
    bm = bmesh.new()
    base = [bm.verts.new(loc3(math.cos(k / 4 * math.tau) * r, 0, math.sin(k / 4 * math.tau) * r)) for k in range(4)]
    top = bm.verts.new(loc3(0, h, 0))
    for k in range(4):
        bm.faces.new([base[k], base[(k + 1) % 4], top])
    return obj(bm, m, "spike")


def tube(pts, radii, m, sides=5):
    bm = bmesh.new()
    pts = [Vector(p) for p in pts]
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u)
        rings.append([bm.verts.new(loc3(*(p + (u * math.cos(k / sides * math.tau) + w * math.sin(k / sides * math.tau)) * max(r, 0.01)))) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
    return obj(bm, m, "tube")


def arc(radius, width, sweep, m):  # crescent in the XY plane centred on +Y
    bm = bmesh.new()
    n = 20
    rows = []
    for i in range(n + 1):
        u = i / n
        a = math.radians(90 - sweep / 2 + sweep * u)
        w = width * max(0.05, math.sin(math.pi * u))
        rows.append((bm.verts.new(loc3(math.cos(a) * radius, math.sin(a) * radius, 0)), bm.verts.new(loc3(math.cos(a) * (radius - w), math.sin(a) * (radius - w), 0))))
    for a, b in zip(rows, rows[1:]):
        bm.faces.new([a[0], b[0], b[1], a[1]])
    return obj(bm, m, "arc")


class Arrow:
    """tail at the origin, flying toward -Z; style: 'saw' | 'lance' | 'heavy' | 'mini' | 'barb'"""

    def __init__(self, style="mini", head=WHITE, shaft=SKY, fin=BLUE, s=1.0):
        self.parts, self.len = [], {"saw": 13.2, "lance": 11.0, "heavy": 10.0, "mini": 4.2, "barb": 4.4}[style] * s
        outline = {
            "saw": [(0.0, -13.2), (0.5, -11.4), (1.7, -9.7), (0.55, -10.35), (1.55, -8.4), (0.42, -9.3), (1.25, -7.4), (0.18, -8.7)],
            "lance": [(0.0, -11.0), (0.45, -9.4), (0.95, -8.0), (0.5, -8.2), (1.5, -6.2), (0.16, -7.6)],
            "heavy": [(0.0, -10.0), (1.25, -8.3), (1.15, -7.2), (0.5, -7.6), (0.95, -6.2), (0.22, -7.0)],
            "mini": [(0.0, -4.2), (0.42, -3.25), (0.1, -3.45)],
            "barb": [(0.0, -4.4), (0.45, -3.3), (0.16, -3.45), (0.5, -2.75), (0.08, -3.0)],
        }[style]
        pts = outline + [(-y, z) for y, z in reversed(outline[1:])]
        bm = bmesh.new()
        for flat in (0, 1):
            t = 0.09 if self.len > 6 else 0.04
            a = [bm.verts.new(loc3(-t, y * s, z * s) if flat == 0 else loc3(y * s, -t, z * s)) for y, z in pts]
            b = [bm.verts.new(loc3(t, y * s, z * s) if flat == 0 else loc3(y * s, t, z * s)) for y, z in pts]
            bm.faces.new(a)
            bm.faces.new(b[::-1])
            for i in range(len(pts)):
                j = (i + 1) % len(pts)
                bm.faces.new([a[i], a[j], b[j], b[i]])
        self.parts.append(obj(bm, head, "head"))
        big = self.len > 6
        r = (0.17 if big else 0.07) * s
        self.parts.append(tube([(0, 0, 0), (0, 0, -(self.len - (3.5 if big else 0.9) * s))], [r, r], shaft))
        bm = bmesh.new()
        k_ = (1.0 if big else 0.42) * s
        for k in range(3):
            a = k / 3 * math.tau
            bm.faces.new([bm.verts.new(loc3(math.cos(a) * rr * k_, math.sin(a) * rr * k_, z * k_)) for rr, z in
                          ((0.15, -1.9), (1.15, -0.2), (1.0, 0.55), (0.62, -0.1), (0.15, 0.1))])
        self.parts.append(obj(bm, fin, "fin"))

    def put(self, p, d, s=1.0, stretch=1.0, spin=0.0):
        for o in self.parts:
            put(o, at(p, frame_of(d) @ roll(spin)), s, s, s * stretch)

    def fly(self, t, t0, t1, a, b, s=1.0, hold=0.6, arc_h=0.0, spin=8.0):
        """tail leaves a at t0, TIP reaches b at t1, stays stuck `hold` seconds"""
        d = (b - a)
        end = b - d.normalized() * self.len * s
        if t < t0:
            self.put(a, d, 0.0)
        elif t < t1:
            k = (t - t0) / (t1 - t0)
            p = a.lerp(end, k) + Vector((0, arc_h * math.sin(math.pi * k), 0))
            k2 = min(1.0, k + 0.04)
            v = (a.lerp(end, k2) + Vector((0, arc_h * math.sin(math.pi * k2), 0))) - p
            self.put(p, v if v.length > 0.01 else d, s, 1 + 0.5 * math.sin(math.pi * k), t * spin)
        else:
            vlast = d if not arc_h else d + Vector((0, -arc_h * math.pi, 0))
            fade = 1 - ramp(t, t1 + hold, t1 + hold + 0.15)
            self.put(b - vlast.normalized() * self.len * s, vlast, s * fade)


def limb_outline(L, bend, layer, teeth):
    n = 9
    front, back = [], []
    for i in range(n + 1):
        u = i / n
        side_y = 0.55 + (L - 0.6 * bend * L / 6.4) * u
        z = (1.0 + 2.3 * bend) * u ** 2 - 0.75 * max(0.0, u - 0.8) ** 2 / 0.04
        w = 1.15 * (1 - u) + 0.28
        if layer == "body":
            front.append((side_y, z - w * 0.5))
            if i < n:
                um = (i + 0.35) / n
                ym = 0.55 + (L - 0.6 * bend * L / 6.4) * um
                zm = (1.0 + 2.3 * bend) * um ** 2
                front.append((ym, zm - w * 0.5 - teeth * (1 - um * 0.6)))
            back.append((side_y, z + w * 0.5))
        elif layer == "edge":
            front.append((side_y, z + w * 0.5 - 0.02))
            back.append((side_y, z + w * 0.5 + 0.2))
        else:
            front.append((side_y, z - 0.07))
            back.append((side_y, z + 0.07))
    return front + back[::-1]


class GreatBow:
    """the held bow magnified: long upper limb, short lower limb, string to the REAL drawing hand"""

    def __init__(self, body=NAVY, edge=SKY, core=BLUE, teeth=0.62, string=WHITE):
        self.limbs = []
        for side in (1, -1):
            L = 6.4 if side > 0 else 4.3
            for layer, th, m in (("body", 0.6, body), ("edge", 0.72, edge), ("core", 0.84, core)):
                bm = bmesh.new()
                poly_yz(bm, [(side * y, z) for y, z in limb_outline(L, 0, layer, teeth)], th)
                bm.verts.ensure_lookup_table()
                o = obj(bm, m, "limb")
                o.shape_key_add(name="Basis")
                key = o.shape_key_add(name="Drawn")
                p1 = [(side * y, z) for y, z in limb_outline(L, 1, layer, teeth)]
                for i, (y, z) in enumerate(p1):
                    key.data[i].co = loc3(-th / 2, y, z)
                    key.data[i + len(p1)].co = loc3(th / 2, y, z)
                for kb in o.data.shape_keys.key_blocks:
                    for v in kb.data:
                        v.co.x += side * 1.5 * math.sin(math.pi * min(1.0, abs(v.co.z) / (L + 0.55)))
                self.limbs.append((o, side))
        self.eye = diamond(0.45, 1.15, 0.55, edge)
        self.eye2 = diamond(0.55, 0.55, 0.3, string)
        self.tips = [diamond(0.35, 0.9, 0.35, string) for _ in range(2)]
        self.strings = [rod(0.075, string), rod(0.075, string)]

    @staticmethod
    def tip(side, bend):
        L = 6.4 if side > 0 else 4.3
        return Vector((0, side * (0.55 + L - 0.6 * bend * L / 6.4), (1.0 + 2.3 * bend) - 0.5))

    def update(self, center, rot, bend, unfold, scale, nock=None, pulse=1.0):
        bend = max(0.0, min(1.0, bend))
        for o, side in self.limbs:
            key = o.data.shape_keys.key_blocks["Drawn"]
            key.value = bend
            key.keyframe_insert("value", frame=Clock.frame)
            w = scale * ramp(unfold, 0.0, 0.35)
            put(o, at(center, rot), w, scale * ramp(unfold, 0.0, 1.0), w)
        s = scale * ramp(unfold, 0.0, 0.5)
        put(self.eye, at(center, rot), s * pulse)
        put(self.eye2, at(center, rot), s * pulse * (0.4 + 0.6 * bend))
        full = scale * ramp(unfold, 0.9, 1.0)
        for side, tipo, strn in zip((1, -1), self.tips, self.strings):
            tp = at(center, rot) @ (self.tip(side, bend) * scale)
            put(tipo, at(tp, rot), full)
            end = nock if nock is not None else at(center, rot) @ Vector((0, 0, (self.tip(side, bend).z - 0.1) * scale))
            v = end - tp
            put(strn, along_y(tp, v), full, v.length if full > 0.02 else 0.0, full)


class Pose:
    def __init__(self, t_global):
        G["PREVIEW_ON"] = True
        W = G["idle_world_at"](G["spec"], G["seq"], t_global)
        G["PREVIEW_ON"] = False
        self.bow = W["MountL"].translation.copy()
        self.aim = -(W["MountL"].to_3x3().col[2]).normalized()
        self.up = W["MountL"].to_3x3().col[1].normalized()
        self.hand = W["RightHand"].translation.copy()
        self.head = W["Head"].translation.copy()
        self.chest = W["UpperTorso"].translation.copy()


# ================================================================== dummies
def dummy(m=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.9, radius2=0.9, depth=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x, v.co.y, v.co.z * 5.4))
    return obj(bm, m or mat("BR_Dummy", (0.45, 0.34, 0.18), 1.0), "dummy")


def stand(o, fwd, side=0.0, s=1.0, tilt=0.0):  # put() uses roblox axes: the cone's height runs along local y
    p = Vector((side, GY + 2.7, -fwd))
    c = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    put(o, at(p, Matrix.Rotation(tilt, 4, "X")), s)


def mid(fwd, side=0.0, h=0.3):
    return Vector((side, h, -fwd))


def floor_at(fwd, side=0.0, lift=0.1):
    return Vector((side, GY + lift, -fwd))


# ================================================================== shared effect bits
class Impact:
    def __init__(self, m1=WHITE, m2=SKY, size=1.0):
        self.a = burst(m1, 12, 0.8 * size, 4.2 * size)
        self.b = burst(m2, 16, 1.3 * size, 5.6 * size)
        self.c = burst(m1, 10, 0.5 * size, 4.0 * size)
        self.ring = ring(1.0 * size, 0.18 * size, m2, 8)

    def play(self, t, t0, p, d, ground=True):
        on = t0 <= t < t0 + 0.4
        k = ramp(t, t0, t0 + 0.14)
        s = (0.35 + 0.65 * k) * (1 - ramp(t, t0 + 0.08, t0 + 0.22)) if on else 0.0
        face = frame_of(d)
        put(self.a, at(p - d.normalized() * 0.9, face @ roll(t * 2)), s, s, 1.0 if s > 0.02 else 0.0)
        put(self.b, at(p - d.normalized() * 1.0, face @ roll(0.4 - t)), s, s, 1.0 if s > 0.02 else 0.0)
        put(self.c, at(p, face @ Matrix.Rotation(math.pi / 2, 4, "Y") @ roll(-3 * t)), s * 1.15, s * 1.15, 1.0 if s > 0.02 else 0.0)
        rs = (1 + 5 * ramp(t, t0, t0 + 0.3)) * (1 - ramp(t, t0 + 0.18, t0 + 0.34)) if on and ground else 0.0
        put(self.ring, at(Vector((p.x, GY + 0.1, p.z)), FLAT), rs, rs, 1.0 if rs > 0.02 else 0.0)


class Drips:
    def __init__(self, n, m):
        self.d = [(diamond(0.13, 0.3, 0.13, m), rng.uniform(-1.1, 1.1), rng.uniform(-0.2, 1.4), rng.uniform(-0.6, 0.8), i * 0.09) for i in range(n)]

    def play(self, t, t0, p):
        for o, dx, dy, dz, delay in self.d:
            k = (t - t0 - delay) / 0.5
            s = 1 - ramp(k, 0.7, 1.0) if 0 <= k <= 1 else 0.0
            put(o, at(p + Vector((dx, dy - 3.2 * max(0.0, k) ** 2, dz))), s)


class Shards:
    def __init__(self, n, m1, m2):
        self.s = [(diamond(0.12, 0.55, 0.12, m1 if i % 3 else m2), (-1) ** i * (0.1 + 0.9 * rng.random()),
                   Vector((rng.uniform(-1.6, 1.6), rng.uniform(-1.2, 1.2), rng.uniform(-1.0, 1.4)))) for i in range(n)]

    def back_to_bow(self, t, t0, center, rot, bow, scale=1.0):
        for o, along, jit in self.s:
            k = ramp(t, t0 + 0.05 * abs(along), t0 + 0.36 + 0.06 * abs(along))
            if t < t0 or k >= 1:
                put(o, at(bow), 0.0)
                continue
            side, a = (1 if along > 0 else -1), abs(along)
            start = at(center, rot) @ (Vector((0, side * (0.55 + (6.2 if side > 0 else 4.1) * a), a * a)) * scale)
            p = start.lerp(bow, k * k) + (rot.to_3x3() @ jit) * math.sin(math.pi * k)
            v = bow - p
            put(o, along_y(p, v if v.length > 0.1 else Vector((0, 1, 0))), (1 - 0.7 * k) * scale)


def great_frame(P0, t, direction, t_rel, rel_pose, dist=5.2, cant=38, lift=0.7):
    """where the great bow sits: out in front of the drawing hand along the shot"""
    nock = P0.hand if t <= t_rel else rel_pose.hand
    center = nock + direction * dist
    if t > t_rel:
        center = center + (P0.bow - rel_pose.bow) * 0.8
    rot = frame_of(direction, (P0 if t <= t_rel else rel_pose).up) @ roll(math.radians(-cant))
    center = center + Vector((0, lift, 0))
    tremble = 0.06 * math.sin(t * 150) if t_rel - 0.16 < t < t_rel else 0.0
    center = center + Vector((tremble, tremble * 0.6, 0))
    center = P0.bow.lerp(center, ramp(t, 0.07, 0.26))  # grows out of the held bow
    return nock, center, rot


def draw_amount(t, t_draw0, t_draw1, t_rel):
    if t > t_rel:
        k = t - t_rel
        return max(0.0, 1 - k / 0.035) + 0.28 * math.exp(-k * 9) * math.sin(k * 70)
    return ramp(t, t_draw0, t_draw1)


class Recoil:
    def __init__(self, m=SKY):
        self.wings = []
        for side in (-1, 1):
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(loc3(side * x, x * 0.18, z)) for x, z in ((0.6, 0.0), (3.0, 0.7), (5.4, 2.6), (3.2, 1.9), (4.0, 3.6), (2.0, 2.2), (0.8, 1.2))])
            self.wings.append(obj(bm, m, "wing"))
        self.ring = ring(1.0, 0.16, WHITE)

    def play(self, t, t0, center, rot, scale=1.0):
        k = ramp(t, t0, t0 + 0.18)
        s = (0.4 + 1.0 * k) * (1 - ramp(t, t0 + 0.08, t0 + 0.24)) * scale if t >= t0 else 0.0
        for o in self.wings:
            put(o, at(center, rot), s)
        rs = (1 + 7 * k) * (1 - ramp(t, t0 + 0.1, t0 + 0.2)) * scale if t >= t0 else 0.0
        put(self.ring, at(center, rot), rs, rs, 1.0 if rs > 0.02 else 0.0)


class AimRings:
    def __init__(self, a=SKY, b=BLUE, c=WHITE, sizes=(2.0, 1.35, 0.8)):
        self.r = [ring(sizes[0], 0.22, a, 8), ring(sizes[1], 0.18, b), ring(sizes[2], 0.14, c, 4)]

    def play(self, t, born, rel, center, d, first=3.0, gap=2.6):
        for i, o in enumerate(self.r):
            b = born + i * 0.07
            a = ramp(t, b, b + 0.1)
            dist, s = first + i * gap, a * (1.5 - 0.5 * a)
            if t > rel:
                k = ramp(t, rel, rel + 0.2)
                dist += 7 * k
                s = (1 + 1.4 * k) * (1 - ramp(t, rel + 0.06, rel + 0.22))
            put(o, at(center + d.normalized() * dist, frame_of(d) @ roll(t * (3 + i) * (-1) ** i)), s)


# ================================================================== the skills. Each returns step(t, pose) for local time t
def serrated(base):
    REL, HIT, TF = 0.52, 0.65, 28
    R = Pose(base + REL)
    bow, rings, rec, shards = GreatBow(), AimRings(), Recoil(), Shards(34, SKY, WHITE)
    arrow = Arrow("saw")
    hit = Impact()
    redb = burst(RED, 7, 0.9, 3.8)
    drips = Drips(12, RED)
    scar = [(spike_o, rng.uniform(-0.45, 0.45)) for spike_o in
            [diamond(rng.uniform(0.3, 0.7), 0.04, rng.uniform(0.9, 1.5), SKY if i % 3 else WHITE) for i in range(14)]]
    thorns = [(spike(rng.choice((0.6, 0.9, 1.4, 2.2, 3.0)), 0.22, NAVY if i % 2 else BLUE),
               (1 if i % 2 else -1) * rng.uniform(0.4, 2.4), min(1.0, i / 18 + rng.uniform(-0.05, 0.05)), rng.uniform(20, 65)) for i in range(18)]
    target = mid(TF, 0, 0.3)
    dum = dummy()

    def step(t, P):
        stand(dum, TF)
        d = (R.bow + R.aim * 24 - R.hand).normalized()
        nock, center, rot = great_frame(P, t, d, REL, R)
        draw = draw_amount(t, 0.12, 0.36, REL)
        gone = ramp(t, 0.98, 1.22)
        bow.update(center, rot, draw, ramp(t, 0.08, 0.3), 1 - gone, nock if t <= REL else None, 1 + 0.5 * math.exp(-((t - REL) / 0.05) ** 2))
        rings.play(t, 0.22, REL, center, d)
        if t <= REL:
            arrow.put(nock, d, ramp(t, 0.16, 0.34))
        else:
            arrow.fly(t, REL, HIT, R.hand, target + d * 2.4, hold=1.2)
        rec.play(t, REL, center, rot)
        flat = Vector((d.x, 0, d.z)).normalized()
        start = Vector((R.hand.x, GY + 0.08, R.hand.z)) + flat * 5
        length = (Vector((target.x, 0, target.z)) - Vector((start.x, 0, start.z))).length
        side = flat.cross(Vector((0, 1, 0)))
        for i, (o, off) in enumerate(scar):
            u = i / len(scar)
            born = REL + (HIT - REL) * u
            put(o, at(start + flat * (length * u) + side * off, frame_of(flat)), ramp(t, born, born + 0.05) * (1 - ramp(t, 1.6 + 0.3 * u, 2.1)))
        for o, off, u, tilt in thorns:
            born = REL + (HIT - REL) * u + 0.02
            s = ramp(t, born, born + 0.07) * (1 - ramp(t, 1.2 + 0.3 * u, 1.7 + 0.3 * u))
            lean = Matrix.Rotation(math.radians(tilt) * (1 if off < 0 else -1), 4, flat)
            put(o, at(start + flat * (length * u) + side * off, lean), s)
        hit.play(t, HIT, target, d)
        s = (0.5 + 0.7 * ramp(t, HIT, HIT + 0.14)) * (1 - ramp(t, HIT + 0.15, HIT + 0.4)) if t >= HIT else 0.0
        put(redb, at(target, frame_of(d) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ roll(-t * 3)), s, s, 1.0 if s > 0.02 else 0.0)
        drips.play(t, HIT, target)
        shards.back_to_bow(t, 0.98, center, rot, P.bow)

    return step


def arrow_rain(base):
    REL, FWD, R_ = 0.50, 24, 10.0
    R = Pose(base + REL)
    bow, rings, rec, shards = GreatBow(), AimRings(sizes=(2.2, 1.5, 0.9)), Recoil(), Shards(34, SKY, WHITE)
    big = Arrow("lance")
    sky_c = Vector((0, 17.0, -FWD))
    halo = [ring(3.0, 0.35, SKY, 8), ring(5.6, 0.3, BLUE), ring(8.6, 0.42, NAVY, 12)]
    gates = []  # little bows opening on the great ring: they are what lets the rain fall
    for i in range(6):
        a = i / 6 * math.tau
        gates.append((arc(2.1, 0.6, 130, SKY), a))
    split = burst(WHITE, 16, 1.0, 6.5)
    drops = []
    for i in range(54):
        r, a = R_ * math.sqrt(rng.random()), rng.random() * math.tau
        t0 = 0.88 + (i // 9) * 0.22 + rng.random() * 0.12
        drops.append((Arrow("mini", s=1.25), Vector((math.cos(a) * r, GY, -FWD + math.sin(a) * r)), t0, ring(0.5, 0.14, SKY, gaps=False)))
    mark = [ring(R_, 0.28, SKY, 12), ring(R_ * 0.6, 0.16, BLUE)]
    dums = [(dummy(), FWD + a, b) for a, b in ((0, 0), (4, 5), (-3, -5), (5, -3))]

    def step(t, P):
        for o, f_, s_ in dums:
            stand(o, f_, s_)
        d = R.aim.copy()
        d = Vector((0, 0.8, -0.6)).normalized()
        nock, center, rot = great_frame(P, t, d, REL, R, dist=5.4, cant=30, lift=0.4)
        draw = draw_amount(t, 0.1, 0.34, REL)
        bow.update(center, rot, draw, ramp(t, 0.07, 0.3), 1 - ramp(t, 0.86, 1.1), nock if t <= REL else None)
        rings.play(t, 0.2, REL, center, d)
        if t <= REL:
            big.put(nock, d, ramp(t, 0.14, 0.32))
        else:
            k = (t - REL) / 0.22
            big.put(R.hand.lerp(sky_c - d * 5, min(1.0, k)), d, 1.0 if k < 1 else 0.0, 1.4)
        rec.play(t, REL, center, rot)
        s = (0.4 + 0.8 * ramp(t, 0.72, 0.84)) * (1 - ramp(t, 0.86, 1.02)) if t >= 0.72 else 0.0
        put(split, at(sky_c, FLAT @ roll(t * 3)), s, s, 1.0 if s > 0.02 else 0.0)
        for i, o in enumerate(halo):
            s = window(t, 0.72 + i * 0.05, 2.5, 0.14, 0.3) * (1 + 0.04 * math.sin(t * 20))
            put(o, at(sky_c + Vector((0, i * 0.3, 0)), FLAT @ roll(t * (1.6 - i) * (1 if i != 1 else -1.4))), s)
        for o, a in gates:
            aa = a + t * 0.9
            p = sky_c + Vector((math.cos(aa) * 7.2, -0.6, math.sin(aa) * 7.2))
            s = window(t, 0.84, 2.35, 0.12, 0.2)
            pulse = 1 + 0.25 * max(0.0, math.sin((t - 0.88) / 0.22 * math.tau))
            put(o, at(p, frame_of(Vector((math.cos(aa), 0, math.sin(aa))), Vector((0, -1, 0)))), s * pulse)
        for i, o in enumerate(mark):
            put(o, at(floor_at(FWD, 0, 0.12 + i * 0.02), FLAT @ roll(t * (0.7 if i else -0.5))), window(t, 0.55, 2.7, 0.2, 0.3))
        for ar, ground, t0, rg in drops:
            top = Vector((ground.x * 0.7, 16.0, -FWD + (ground.z + FWD) * 0.7))
            ar.fly(t, t0, t0 + 0.16, top, ground + Vector((0, 0.5, 0)), s=1.25, hold=0.35, spin=2)
            k = (t - t0 - 0.16) / 0.2
            s = (0.5 + 2.2 * k) * (1 - k) * 1.6 if 0 <= k <= 1 else 0.0
            put(rg, at(Vector((ground.x, GY + 0.14, ground.z)), FLAT), s, s, 1.0 if s > 0.02 else 0.0)
        shards.back_to_bow(t, 0.86, center, rot, P.bow)

    return step


def shockwave(base):
    REL, LAND, FWD = 0.50, 0.95, 24
    R = Pose(base + REL)
    bow, rings, rec, shards = GreatBow(edge=EMER, core=BLUE, teeth=0.3), AimRings(a=EMER), Recoil(EMER), Shards(30, EMER, WHITE)
    arrow = Arrow("heavy", head=WHITE, shaft=EMER, fin=BLUE)
    land = floor_at(FWD, 0, 0.0)
    flash = burst(WHITE, 14, 1.4, 7.0)
    waves = [ring(1.0, 0.16, WHITE, gaps=False), ring(1.0, 0.1, EMER, 12), ring(1.0, 0.07, BLUE)]
    cracks = [(diamond(0.28, 0.05, rng.uniform(1.8, 3.4), EMER if i % 2 else NAVY), i / 11 * math.tau + rng.uniform(-0.2, 0.2)) for i in range(11)]
    slabs = [(spike(rng.uniform(1.2, 3.2), 0.6, NAVY if i % 3 else EMER), i / 14 * math.tau, rng.uniform(1.6, 3.2)) for i in range(14)]
    dums = [(dummy(), FWD + a, b) for a, b in ((1, 3.5), (-4, -3), (4, -4.5), (-2, 6))]
    stuns = [[ring(1.1, 0.14, EMER, 6) for _ in range(2)] for _ in dums]
    trail = [diamond(0.2, 0.2, 0.8, EMER) for _ in range(10)]

    def step(t, P):
        for o, f_, s_ in dums:
            stand(o, f_, s_)
        d = Vector((0, 0.57, -0.82)).normalized()
        nock, center, rot = great_frame(P, t, d, REL, R, dist=5.4, cant=30, lift=0.4)
        bow.update(center, rot, draw_amount(t, 0.12, 0.34, REL), ramp(t, 0.07, 0.3), 1 - ramp(t, 0.9, 1.15), nock if t <= REL else None)
        rings.play(t, 0.2, REL, center, d)
        tip = land + Vector((0, 0.2, 0))
        if t <= REL:
            arrow.put(nock, d, ramp(t, 0.16, 0.34))
        else:
            arrow.fly(t, REL, LAND, R.hand, tip, hold=1.1, arc_h=7.0, spin=10)
        for i, o in enumerate(trail):
            k = (t - REL) / (LAND - REL) - (i + 1) * 0.07
            s = (1 - i / 11) if 0 <= k <= 1 and t < LAND + 0.1 else 0.0
            p = R.hand.lerp(tip, max(0.0, k)) + Vector((0, 7.0 * math.sin(math.pi * max(0.0, k)), 0))
            put(o, at(p, frame_of(tip - R.hand)), s)
        rec.play(t, REL, center, rot)
        k = ramp(t, LAND, LAND + 0.12)
        s = (0.3 + 0.8 * k) * (1 - ramp(t, LAND + 0.08, LAND + 0.24)) if t >= LAND else 0.0
        put(flash, at(land + Vector((0, 1.2, 0)), FLAT @ roll(t * 2)), s, s, 1.0 if s > 0.02 else 0.0)
        for i, o in enumerate(waves):
            k = (t - LAND - i * 0.09) / 0.45
            s = 9.5 * (1 - (1 - k) ** 3) if 0 <= k <= 1.25 else 0.0
            s *= 1 - ramp(k, 0.85, 1.25)
            put(o, at(land + Vector((0, 0.2 + i * 0.4, 0)), FLAT), s, s, 1.0 if s > 0.02 else 0.0)
        for o, a in cracks:
            s = ramp(t, LAND, LAND + 0.12) * (1 - ramp(t, 1.9, 2.3))
            out = Vector((math.cos(a), 0, math.sin(a)))
            put(o, at(land + out * 3.4 * max(0.2, s) + Vector((0, 0.08, 0)), frame_of(out)), s)
        for o, a, r in slabs:
            s = ramp(t, LAND + 0.03, LAND + 0.12) * (1 - ramp(t, 1.5, 1.9))
            out = Vector((math.cos(a), 0, math.sin(a)))
            put(o, at(land + out * r, Matrix.Rotation(math.radians(32), 4, Vector((0, 1, 0)).cross(out))), s)
        for (o, f_, s_), rr in zip(dums, stuns):
            for j, o2 in enumerate(rr):
                s = window(t, LAND + 0.15, 2.7)
                put(o2, at(Vector((s_, GY + 5.7 + j * 0.35, -f_)), FLAT @ Matrix.Rotation(0.35 * (-1) ** j, 4, "X") @ roll(t * 6 * (-1) ** j)), s)
        shards.back_to_bow(t, 0.9, center, rot, P.bow)

    return step


def somersault(base):
    SHOTS, TF = [0.38, 0.44, 0.50], 24
    poses = [Pose(base + s) for s in SHOTS]
    target = mid(TF, 0, 0.5)
    bows = [GreatBow(teeth=0.2) for _ in SHOTS]
    arrows = [Arrow("mini", s=1.2), Arrow("mini", s=1.2), Arrow("lance", s=0.75)]
    hits = [Impact(size=0.5), Impact(size=0.5), Impact(size=1.0)]
    recs = [Recoil(), Recoil(), Recoil()]
    trail = [arc(2.6, 0.7, 150, SKY if i % 2 else BLUE) for i in range(6)]
    dash = [diamond(0.12, 0.12, 2.4, SKY) for _ in range(10)]
    crosses = [arc(3.4, 0.7, 120, WHITE), arc(3.4, 0.7, 120, WHITE)]
    dum = dummy()

    def step(t, P):
        stand(dum, TF)
        for i, o in enumerate(dash):  # speed lines of the run
            s = window(t, 0.06 + i * 0.012, 0.34, 0.02, 0.08)
            put(o, at(Vector(((-1) ** i * (0.6 + (i % 3) * 0.4), -1.2 + (i % 4) * 0.7, P.chest.z + 3.2)), None), s)
        for i, o in enumerate(trail):  # the wheel the flip draws in the air
            born = 0.28 + i * 0.05
            pp = Pose(base + min(born, 0.62))
            s = window(t, born, born + 0.2, 0.03, 0.14)
            put(o, at(pp.chest, Matrix.Rotation(math.pi / 2, 4, "Y") @ roll(math.radians(-i * 62))), s)
        for i, (ts, R) in enumerate(zip(SHOTS, poses)):
            d = (target + Vector((0, (1 - i) * 0.6, 0)) - R.bow).normalized()
            big = 0.62 if i < 2 else 0.9
            center = R.bow + d * 1.6
            rot = frame_of(d) @ roll(math.radians((-1) ** i * 55 if i < 2 else 20))
            live = window(t, ts - 0.07, ts + 0.16, 0.05, 0.12)
            bows[i].update(center, rot, draw_amount(t, ts - 0.07, ts - 0.01, ts), live, big * (1.0 if live > 0 else 0.0))
            arrows[i].fly(t, ts, ts + 0.09, R.bow, target + Vector((0, (1 - i) * 0.5, 0)), hold=0.5, spin=14)
            hits[i].play(t, ts + 0.09, target + Vector((0, (1 - i) * 0.5, 0)), d, ground=(i == 2))
            recs[i].play(t, ts, center, rot, 0.45 if i < 2 else 0.8)
        for i, o in enumerate(crosses):
            s = window(t, 0.62, 0.95, 0.04, 0.2) * (1 + ramp(t, 0.62, 0.95))
            put(o, at(target, Matrix.Rotation(math.pi / 2, 4, "Y") @ roll(math.radians(135 if i else 45))), s)

    return step


def pinning(base):
    SHOTS, TF = [0.30, 0.38, 0.46, 0.54, 0.62], 22
    poses = [Pose(base + s) for s in SHOTS]
    bows = GreatBow(edge=SKY, teeth=0.2)
    arrows = [Arrow("mini", head=WHITE, shaft=EMER, s=1.35) for _ in SHOTS]
    spots = [Vector((x, GY + 0.1, -TF + z)) for x, z in ((-2.8, 0.6), (2.8, 0.4), (-1.6, -2.4), (1.8, -2.2), (0.0, 2.6))]
    recs = [Recoil(SKY) for _ in SHOTS]
    pops = [ring(0.8, 0.2, EMER, 6) for _ in SHOTS]
    chains = [rod(0.11, EMER) for _ in SHOTS]
    vines = []
    for k in range(3):
        pts = []
        for i in range(24):
            u = i / 23
            a = k / 3 * math.tau + u * math.tau * 1.3
            r = 1.9 - 0.6 * u
            pts.append((math.cos(a) * r, u * 4.2, math.sin(a) * r))
        vines.append(tube(pts, [0.28 * (1 - i / 26) for i in range(24)], EMER))
    seal = [ring(3.7, 0.28, EMER, 5), ring(2.4, 0.14, WHITE)]
    snap = Impact(m1=WHITE, m2=EMER, size=0.8)
    dum = dummy()
    stun = [ring(1.1, 0.14, EMER, 6) for _ in range(2)]

    def step(t, P):
        stand(dum, TF)
        live = window(t, 0.14, 0.86, 0.1, 0.14)
        d = P.aim
        center = P.bow + d * 2.2
        rot = frame_of(d, P.up) @ roll(math.radians(-20))
        ph = min((abs(t - s) for s in SHOTS), default=1)
        bend = 0.1 if any(0 <= t - s < 0.035 for s in SHOTS) else 1.0
        bows.update(center, rot, bend, live, 0.68 * (1.0 if live > 0 else 0.0), None, 1 + 0.6 * math.exp(-(ph / 0.03) ** 2))
        for i, (ts, R) in enumerate(zip(SHOTS, poses)):
            arrows[i].fly(t, ts, ts + 0.13, R.bow, spots[i], s=1.35, hold=1.7, arc_h=1.5, spin=12)
            recs[i].play(t, ts, R.bow + R.aim * 2.2, frame_of(R.aim), 0.35)
            k = (t - ts - 0.13) / 0.25
            s = (0.5 + 2.0 * k) * (1 - k) if 0 <= k <= 1 else 0.0
            put(pops[i], at(spots[i] + Vector((0, 0.1, 0)), FLAT), s, s, 1.0 if s > 0.02 else 0.0)
            a = spots[i] + Vector((0, 1.2, 0))
            v = Vector((0, GY + 2.6, -TF)) - a
            on = window(t, 0.78, 2.4, 0.08, 0.2)
            put(chains[i], along_y(a, v), on, v.length * ramp(t, 0.78, 0.9), on)
        base_p = floor_at(TF, 0, 0.05)
        grow = ramp(t, 0.76, 0.98) * (1 - ramp(t, 2.3, 2.6))
        for o in vines:
            put(o, at(base_p, Matrix.Rotation(t * 0.6, 4, "Y")), 1.0 if grow > 0 else 0.0, grow, 1.0 if grow > 0 else 0.0)
        for i, o in enumerate(seal):
            put(o, at(base_p + Vector((0, 0.08 + i * 0.03, 0)), FLAT @ roll(t * (1.5 if i else -1))), window(t, 0.72, 2.5, 0.1, 0.25))
        snap.play(t, 0.9, mid(TF, 0, -0.4), Vector((0, 0, -1)))
        for j, o in enumerate(stun):
            put(o, at(Vector((0, GY + 5.7 + j * 0.35, -TF)), FLAT @ Matrix.Rotation(0.35 * (-1) ** j, 4, "X") @ roll(t * 6 * (-1) ** j)), window(t, 0.95, 2.6))

    return step


def barbed(base):
    SWEEPS, TF = [0.30, 0.64, 0.98], 20
    shots = []
    for k, t0 in enumerate(SWEEPS):
        sgn = 1 if k % 2 == 0 else -1
        for i in range(7):
            shots.append((t0 + 0.04 * i, math.radians(sgn * (-55 + 110 * i / 6)), k))
    poses = [Pose(base + s[0]) for s in shots]
    arrows = [Arrow("barb", head=WHITE, shaft=SKY, fin=RED, s=1.15) for _ in shots]
    bow = GreatBow(edge=SKY, teeth=0.9)
    fans = []
    for k in range(3):
        sweep = arc(9.0 + k * 2.6, 1.5 - k * 0.2, 125, RED if k == 1 else SKY)
        fans.append(sweep)
    claws = [[diamond(0.35, 0.05, rng.uniform(2.2, 3.4), RED) for _ in range(7)] for _ in range(3)]
    dums = [(dummy(), f_, s_, Drips(7, RED), Impact(m1=WHITE, m2=RED, size=0.42)) for f_, s_ in ((17, 0), (13, -9), (13, 9), (20, -7), (20, 7))]

    def step(t, P):
        for o, f_, s_, drips, hit in dums:
            stand(o, f_, s_)
            p = mid(f_, s_, 0.3)
            hit.play(t, 0.52, p, p - P.bow, ground=False)
            drips.play(t, 0.55, p)
        live = window(t, 0.14, 1.46, 0.12, 0.2)
        d = Vector((P.aim.x, P.aim.y, P.aim.z)).normalized()
        center = P.bow + d * 2.4
        rot = frame_of(d, P.up)
        shot_now = any(0 <= t - s[0] < 0.02 for s in shots)
        bow.update(center, rot, 0.25 if shot_now else 1.0, live, 0.66 * (1.0 if live > 0 else 0.0))
        for ar, (ts, a, k), R in zip(arrows, shots, poses):
            out = Vector((math.sin(a), 0, -math.cos(a)))
            end = Vector((R.bow.x, -0.6, R.bow.z)) + out * (17 + 2 * k)
            ar.fly(t, ts, ts + 0.14, R.bow, end, s=1.15, hold=0.18, spin=14)
        for k, t0 in enumerate(SWEEPS):
            s = window(t, t0 + 0.06, t0 + 0.42, 0.1, 0.2)
            g = ramp(t, t0, t0 + 0.28)
            put(fans[k], at(Vector((0, GY + 0.35 + k * 0.05, 0)), FLAT), s * (0.7 + 0.3 * g), s * (0.7 + 0.3 * g), 1.0 if s > 0.02 else 0.0)
            for i, o in enumerate(claws[k]):
                a = math.radians(-55 + 110 * i / 6 + k * 5)
                out = Vector((math.sin(a), 0, -math.cos(a)))
                born = t0 + 0.14 + (i if k % 2 == 0 else 6 - i) * 0.04
                s = ramp(t, born, born + 0.05) * (1 - ramp(t, 2.0 + k * 0.1, 2.5))
                put(o, at(out * (10 + k * 3.0) + Vector((0, GY + 0.1, 0)), frame_of(out) @ Matrix.Rotation(math.radians(18), 4, "Y")), s)

    return step


# ================= BUFFS (user 2026-12-07 "บัพทำไมดูเป็นสกิลโจมตี"): NOTHING leaves the archer - no arrows, targets or aim lines.
# Same grammar for all three: emblem over the head (symbol + turning frames), ring at the feet, light drawn INTO / UP the body,
# and a small piece that stays on the body while the buff lasts.
def flat_shape(pts, m, thick=0.08):
    bm = bmesh.new()
    a = [bm.verts.new(loc3(x, y, -thick / 2)) for x, y in pts]
    b = [bm.verts.new(loc3(x, y, thick / 2)) for x, y in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([a[i], a[j], b[j], b[i]])
    return obj(bm, m, "sym")


def put_screen(o, pivot, x, y, depth, a, s_):
    """a piece of the emblem, in the pivot's SCREEN space (x right, y up, depth toward the viewer)"""
    f = Clock.frame
    if not o["born"]:
        o["born"] = True
        o.parent = pivot
        if Clock.start > 0:
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=0)
            o.keyframe_insert("hide_render", frame=0)
    hide = s_ < 0.02
    o.hide_viewport = o.hide_render = hide
    o.keyframe_insert("hide_viewport", frame=f)
    o.keyframe_insert("hide_render", frame=f)
    if hide:
        return
    o.location = (x * s_, y * s_, depth * s_)
    o.rotation_quaternion = (Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(math.radians(-90), 3, "X")).to_quaternion()
    o.scale = (s_, s_, s_)
    for path in ("location", "rotation_quaternion", "scale"):
        o.keyframe_insert(path, frame=f)


class BuffFrame:
    def __init__(self, symbol):  # symbol = list of (object, offset x, offset y)
        self.symbol = symbol
        self.pivot = bpy.data.objects.new("BR_EmblemPivot", None)  # always turned to the viewer (user 2026-12-07)
        coll.objects.link(self.pivot)
        self.pivot.empty_display_size = 0.01
        self.pivot.constraints.new("COPY_ROTATION")
        self.frames = [ring(2.0, 0.14, GOLD, 8, gaps=False), arc(1.75, 0.16, 180, PALEG), arc(1.5, 0.2, 180, GOLD)]
        self.feet = [ring(2.7, 0.18, GOLD, 8), ring(1.9, 0.08, PALEG)]
        self.rise = [(diamond(0.08, 0.7, 0.08, PALEG if i % 2 else GOLD), i / 12 * math.tau) for i in range(12)]

    def play(self, t, P, on):
        c = Vector((P.head.x, P.head.y + 3.4, P.head.z))
        pop = 1 + 0.4 * math.exp(-((t - on) / 0.07) ** 2)
        s = window(t, on - 0.04, 2.9, 0.1, 0.35) * pop
        self.pivot.location = bl(c)
        self.pivot.keyframe_insert("location", frame=Clock.frame)
        for i, o in enumerate(self.frames):
            put_screen(o, self.pivot, 0.0, 0.0, 0.02 * i, t * (0.5, 2.6, -3.4)[i], s)
        for o, x, y in self.symbol:
            put_screen(o, self.pivot, -x, y, 0.14, 0.0, s)
        k = ramp(t, on - 0.2, on + 0.1)
        for i, o in enumerate(self.feet):
            put(o, at(Vector((P.chest.x, GY + 0.12 + 0.02 * i, P.chest.z)), FLAT @ roll(t * (1.2 if i else -0.8))),
                window(t, on - 0.2, 2.9, 0.12, 0.35) * (1.8 - 0.8 * k))
        for o, a in self.rise:  # light climbing the body
            k = (t - on - (a / math.tau) * 0.25) / 0.5
            v = math.sin(math.pi * k) if 0 <= k <= 1 else 0.0
            p = Vector((P.chest.x + math.cos(a + k * 2.5) * 1.9, GY + 0.4 + k * 6.0, P.chest.z + math.sin(a + k * 2.5) * 1.9))
            put(o, at(p), v)


def hawk_eye(base):
    ON = 0.50
    eye = flat_shape([(-1.25, 0), (-0.6, 0.55), (0, 0.72), (0.6, 0.55), (1.25, 0), (0.6, -0.55), (0, -0.72), (-0.6, -0.55)], GOLD)
    iris = ring(0.28, 0.16, PALEG, gaps=False)
    pupil = diamond(0.13, 0.5, 0.1, NAVY)
    for part, depth in ((iris, 0.16), (pupil, 0.3)):  # toward the viewer, in front of the eye
        for v in part.data.vertices:
            v.co.y -= depth
    frame = BuffFrame([(eye, 0, 0), (iris, 0, 0), (pupil, 0, 0)])
    sight = [ring(0.42, 0.08, GOLD, 4), diamond(0.06, 0.16, 0.06, PALEG)]  # a small monocle that stays on the eye

    def step(t, P):
        frame.play(t, P, ON)
        k = ramp(t, ON, ON + 0.25)
        for i, o in enumerate(sight):
            p = P.head + Vector((0.25, 0.1, -0.85))
            put(o, at(p, frame_of(Vector((0.35, 0, -1))) @ roll(t * 1.5 if not i else 0)), window(t, ON, 2.9) * (2.6 - 1.6 * k))

    return step


def rapid_nock(base):
    ON = 0.52
    def up_arrow():
        return flat_shape([(0, 1.05), (0.46, 0.38), (0.14, 0.45), (0.14, -0.55), (0.4, -0.95), (0, -0.74), (-0.4, -0.95), (-0.14, -0.55), (-0.14, 0.45), (-0.46, 0.38)], PALEG)
    frame = BuffFrame([(up_arrow(), -0.52, 0), (up_arrow(), 0.52, 0.12)])
    held = [Arrow("mini", head=PALEG, shaft=GOLD, fin=GOLD, s=0.8) for _ in range(2)]
    wrist = [ring(0.55, 0.12, GOLD, 4), ring(0.55, 0.12, PALEG, 4)]
    spiral = [(arc(1.9, 0.28, 110, GOLD if i % 2 else PALEG), i) for i in range(6)]

    def step(t, P):
        for i, o in enumerate(held):  # the two arrows of the move itself: held up, then they melt into the bow hand
            d = Vector((0, 1, 0)) if t < 0.4 else Vector((0, 0, -1))
            o.put(P.hand + Vector(((i - 0.5) * 0.45, 0, 0)), d, window(t, 0.2, ON + 0.1, 0.08, 0.1))
        frame.play(t, P, ON)
        for i, o in enumerate(wrist):  # quick hands: bands spinning round both wrists while it lasts
            p = P.bow if i == 0 else P.hand
            put(o, at(p, FLAT @ Matrix.Rotation(0.35 * (-1) ** i, 4, "X") @ roll(t * 13 * (-1) ** i)), window(t, ON, 2.9, 0.1, 0.3))
        for o, i in spiral:  # a fast whirl up the body at the moment it starts
            k = (t - ON - i * 0.05) / 0.45
            s = math.sin(math.pi * k) if 0 <= k <= 1 else 0.0
            put(o, at(Vector((P.chest.x, GY + 0.6 + i * 0.35 + k * 2.4, P.chest.z)), FLAT @ roll(t * 14 + i * 1.7)), s)

    return step


def sniper(base):
    ON = 0.56
    ticks = [flat_shape([(-0.1, 0.45), (0.1, 0.45), (0.2, 1.25), (-0.2, 1.25)], PALEG) for _ in range(4)]
    for i, o in enumerate(ticks):  # four sights around a point
        rot_ = Matrix.Rotation(i * math.pi / 2, 3, "Y")  # blender-local: the symbol plane is XZ
        for v in o.data.vertices:
            v.co = rot_ @ v.co
    dot = diamond(0.26, 0.26, 0.12, GOLD)
    inner = ring(0.72, 0.12, GOLD, gaps=False)
    frame = BuffFrame([(t_, 0, 0) for t_ in ticks] + [(dot, 0, 0), (inner, 0, 0)])
    calm = [ring(1.0, 0.05, GOLD if i % 2 else PALEG) for i in range(4)]  # rings closing INWARD: everything goes still
    anchors = [spike(1.1, 0.24, GOLD) for _ in range(4)]
    sight = [ring(0.34, 0.07, PALEG, 4), diamond(0.05, 0.12, 0.05, GOLD)]
    breath = [ring(2.1, 0.06, GOLD), ring(1.7, 0.05, PALEG)]

    def step(t, P):
        frame.play(t, P, ON)
        for i, o in enumerate(calm):
            k = (t - 0.16 - i * 0.09) / 0.42
            s = 7.0 * (1 - k) + 1.2 if 0 <= k <= 1 else 0.0
            put(o, at(Vector((P.chest.x, GY + 0.16, P.chest.z)), FLAT), s, s, 1.0 if s > 0.02 else 0.0)
        for i, o in enumerate(anchors):  # planted: stays only while standing still
            a = i * math.pi / 2 + math.pi / 4
            put(o, at(Vector((P.chest.x + math.cos(a) * 3.0, GY, P.chest.z + math.sin(a) * 3.0))), window(t, ON, 2.9, 0.12, 0.35))
        for i, o in enumerate(sight):
            put(o, at(P.head + Vector((0.25, 0.1, -0.85)), frame_of(Vector((0.35, 0, -1)))), window(t, ON, 2.9) * (1 + 2.0 * (1 - ramp(t, ON, ON + 0.3))))
        for i, o in enumerate(breath):  # two slow bands sinking down the body, one steady breath
            k = ((t - ON) / 1.1 + i * 0.5) % 1.0
            s = math.sin(math.pi * k) * window(t, ON, 2.9, 0.2, 0.35)
            put(o, at(Vector((P.chest.x, GY + 5.0 - 4.6 * k, P.chest.z)), FLAT), s, s, 1.0 if s > 0.02 else 0.0)

    return step


def evasive_roll(base):
    arcs = [(arc(2.6, 0.85, 160, SILVER if i % 2 else WHITE), i) for i in range(7)]
    after = [GreatBow(body=NAVY, edge=SILVER, core=SILVER, teeth=0.0, string=SILVER) for _ in range(3)]
    feathers = [(diamond(0.14, 0.05, 0.55, SILVER if i % 3 else WHITE), rng.uniform(-3, 3), rng.uniform(-1.5, 2.5), rng.random(), rng.random()) for i in range(40)]
    dust = [ring(1.0, 0.16, SILVER, 8) for _ in range(2)]
    guard = [arc(3.2, 0.5, 70, SILVER) for _ in range(3)]
    blow = Arrow("heavy", head=RED, shaft=NAVY, fin=NAVY, s=0.45)  # an enemy shot that misses

    def step(t, P):
        for o, i in arcs:  # the wheel of the roll
            born = 0.13 + i * 0.045
            pp = Pose(base + min(born, 0.5))
            s = window(t, born, born + 0.24, 0.03, 0.16)
            put(o, at(pp.chest, Matrix.Rotation(math.pi / 2, 4, "Y") @ roll(math.radians(i * 55))), s)
        for i, bow in enumerate(after):  # three bow-shaped after-images left along the way
            born = 0.14 + i * 0.1
            pp = Pose(base + born)
            live = window(t, born, born + 0.5, 0.04, 0.3)
            bow.update(pp.chest + Vector((0, 0.6, 0)), frame_of(Vector((0, 0, -1))) @ roll(math.radians((i - 1) * 25)), 0.4, live, 0.5 * (1.0 if live > 0 else 0.0))
        for o, x, y, kz, kt in feathers:
            t0 = 0.12 + kz * 0.32
            k = (t - t0) / (0.8 + 0.4 * kt)
            s = 1 - ramp(k, 0.6, 1.0) if 0 <= k <= 1 else 0.0
            p = Vector((x * (0.3 + k), y * 0.5 - 1.8 * max(0.0, k) ** 2 + 0.5, kz * 13 + k * 1.5))
            put(o, at(p, Matrix.Rotation(k * 5 + x, 4, "Y") @ Matrix.Rotation(k * 3, 4, "X")), s)
        for i, o in enumerate(dust):
            t0 = 0.12 + i * 0.36
            k = (t - t0) / 0.35
            s = (0.8 + 3.6 * k) * (1 - k) if 0 <= k <= 1 else 0.0
            put(o, at(floor_at(-13 * i, 0, 0.12), FLAT), s, s, 1.0 if s > 0.02 else 0.0)
        for i, o in enumerate(guard):  # while the dodge value lasts
            a = i / 3 * math.tau + t * 3.2
            s = window(t, 0.55, 2.9, 0.1, 0.3)
            put(o, at(P.chest + Vector((0, -0.6, 0)), Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(math.radians(-90), 4, "X")), s)
        blow.fly(t, 0.95, 1.35, mid(26, -1, 0.5), mid(-24, 4, 0.8), s=0.45, hold=0.0)

    return step


def mirage(base):
    ON, BREAK = 0.16, 1.75
    P0 = Pose(base + 0.0)
    # the decoy = a ghost copy of the archer (body + bow) frozen where they stood
    scn.frame_set(int(round(base * FPS)))
    bpy.context.view_layer.update()
    ghosts = []
    for o in list(coll.objects):
        if o.name.startswith("BowC_") and o.type == "MESH" and not o.name.endswith(("Target", "Ground")):
            me = o.data.copy()
            me.materials.clear()
            me.materials.append(GHOST)
            for p in me.polygons:
                p.material_index = 0
            g = bpy.data.objects.new("BR_ghost_" + o.name, me)
            coll.objects.link(g)
            g.matrix_world = o.matrix_world.copy()
            ghosts.append((g, o.matrix_world.copy()))
    bits = [(diamond(0.18, 0.5, 0.18, SILVER if i % 3 else WHITE), Vector((rng.uniform(-1, 1), rng.uniform(-0.6, 1), rng.uniform(-1, 1))).normalized(),
             rng.uniform(-2.4, 2.4)) for i in range(36)]
    rings_ = [ring(2.2, 0.16, SILVER, 8), ring(1.4, 0.08, WHITE)]
    big = GreatBow(body=NAVY, edge=SILVER, core=SILVER, teeth=0.0, string=SILVER)
    streak = [diamond(0.12, 0.12, 2.2, SILVER) for _ in range(8)]
    pop = Impact(m1=WHITE, m2=SILVER, size=0.9)
    foe = Arrow("heavy", head=RED, shaft=NAVY, fin=NAVY, s=0.5)

    def step(t, P):
        f = Clock.frame
        for g, M in ghosts:
            on = ON <= t < BREAK
            g.hide_viewport = g.hide_render = not on
            g.keyframe_insert("hide_viewport", frame=f)
            g.keyframe_insert("hide_render", frame=f)
        here = Vector((P0.chest.x, P0.chest.y, P0.chest.z))
        live = window(t, ON + 0.05, BREAK, 0.18, 0.04)
        big.update(here + Vector((0, 0.6, -2.4)), frame_of(Vector((0, 0, -1))) @ roll(math.radians(-30)), 0.7 + 0.06 * math.sin(t * 9), live, 0.55 * (1.0 if live > 0 else 0.0))
        for i, o in enumerate(rings_):
            put(o, at(floor_at(0, 0, 0.12 + i * 0.03), FLAT @ roll(t * (2 if i else -1.4))), window(t, ON, BREAK + 0.1, 0.1, 0.1))
        for i, o in enumerate(streak):
            s = window(t, 0.16 + i * 0.012, 0.5, 0.02, 0.18)
            put(o, along_y(Vector((-1 - i * 0.85, -1.6 + (i % 4) * 0.8, 0.0)), Vector((0, 0, 1))) @ Matrix.Rotation(math.pi / 2, 4, "Z"), s)
        foe.fly(t, BREAK - 0.35, BREAK, mid(24, 3, 0.8), here, s=0.5, hold=0.0)
        pop.play(t, BREAK, here, Vector((0, 0, 1)))
        for o, d, h in bits:
            k = (t - BREAK) / 0.6
            s = 1 - ramp(k, 0.55, 1.0) if 0 <= k <= 1 else 0.0
            p = here + Vector((0, h * 0.7, 0)) + d * (5.0 * max(0.0, k) ** 0.6) + Vector((0, -3.5 * max(0.0, k) ** 2, 0))
            put(o, along_y(p, d), s)

    return step


SKILLS = [serrated, arrow_rain, shockwave, somersault, pinning, barbed, hawk_eye, rapid_nock, sniper, evasive_roll, mirage]

# ================================================================== build
for o in list(coll.objects):  # the single dummy / grass of the base preview
    if o.name in ("BowC_Target",) or o.name.endswith("Ground"):
        bpy.data.objects.remove(o, do_unlink=True)

for i, make in enumerate(SKILLS):
    base = i * INTERVAL
    f0 = int(round(base * FPS))
    f1 = int(round((base + INTERVAL) * FPS))
    Clock.start = f0
    before = set(o.name for o in coll.objects)
    step = make(base)
    for f in range(f0, f1):
        t = (f - f0) / FPS
        Clock.frame = f
        step(t, Pose(base + t))
    for o in coll.objects:
        if o.name not in before and o.name.startswith("BR_"):
            hide_after(o, f1)
            if o.name.startswith("BR_ghost_") and f0 > 0:
                hide_after(o, 0)

me = bpy.data.meshes.new("BR_Floor")
me.from_pydata([(-24, -42, -0.02), (24, -42, -0.02), (24, 22, -0.02), (-24, 22, -0.02)], [], [(0, 1, 2, 3)])
me.materials.append(mat("BR_Floor", (0.045, 0.06, 0.07), 1.0))
coll.objects.link(bpy.data.objects.new("BR_Floor", me))


def camera(name, loc, look, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


camera("BR_CamWide", (-50.0, -8.0, 18.0), (0.0, -10.0, 5.0), 36)
camera("BR_CamNear", (-22.0, -14.0, 11.0), (0.0, -2.0, 4.5), 32)
camera("BR_CamGame", (-18.0, 24.0, 24.0), (0.0, -10.0, 3.0), 34)
def face_emblems(cam):
    for o in bpy.data.objects:
        if o.name.startswith("BR_EmblemPivot"):
            o.constraints[0].target = cam


scn.camera = bpy.data.objects["BR_CamWide"]
face_emblems(scn.camera)
if not scn.world:
    scn.world = bpy.data.worlds.new("BR_World")
scn.world.color = (0.02, 0.028, 0.05)
STEP = int(round(INTERVAL * FPS))
scn.frame_start, scn.frame_end = 0, STEP - 1
scn.frame_set(int(0.46 * FPS))

for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.02, 0.028, 0.05)
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.show_region_ui = True


class BR_OT_play(bpy.types.Operator):
    bl_idname = "bowrw.play"
    bl_label = "Play"
    skill: bpy.props.IntProperty(default=-1)
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = context.scene
        if self.cam:
            s.camera = bpy.data.objects[self.cam]
            face_emblems(s.camera)
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        if self.skill == -2:
            s.frame_start, s.frame_end = 0, TOTAL - 1
        elif self.skill >= 0:
            s.frame_start, s.frame_end = self.skill * STEP, (self.skill + 1) * STEP - 1
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class BR_PT_panel(bpy.types.Panel):
    bl_label = "Bow rework"
    bl_idname = "BR_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "BowRework"

    def draw(self, context):
        col = self.layout.column()
        col.label(text="play         |  slow")
        for i, title in enumerate(TITLES):
            row = col.row(align=True)
            op = row.operator("bowrw.play", text=title, icon="PLAY")
            op.skill, op.slow = i, False
            op = row.operator("bowrw.play", text="1/3")
            op.skill, op.slow = i, True
        op = col.operator("bowrw.play", text="Play all 11")
        op.skill = -2
        col.separator()
        col.label(text="Camera")
        for text, cam in (("Side (wide)", "BR_CamWide"), ("Close on archer", "BR_CamNear"), ("Like in game", "BR_CamGame")):
            op = col.operator("bowrw.play", text=text, icon="CAMERA_DATA")
            op.cam = cam


for cls in (BR_OT_play, BR_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
print("[BOW REWORK ALL] objects", len(coll.objects), "frames", TOTAL)
