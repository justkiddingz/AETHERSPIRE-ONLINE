"""
Aetherspire Online - TIER 1 EQUIPMENT (Lv 1-15), Modern Anime MMORPG style, fitted on the REAL game character.
User brief 2026-12-02 (+ concept sheet References/art/No_1.png): 9 sets, 3 per stat, 6 pieces each (helmet, armor,
gloves, boots, necklace, ring); no weapons, no icons / import until a set is chosen.

MANNEQUIN = the in-game player character, not a guessed body:
  * body parts = the real R15 body meshes (Roblox asset meshes, Assets/Blender/Character/rbx_mesh/*.mesh, v2.00)
    scaled to the in-game part sizes and placed at the in-game rest pose (SIZES / REST / GROUND from outfit_gen.py,
    measured in Studio: Config.Look.Body Height 0.9 / Width 0.7 / Depth 0.85);
  * head = the game's BlockHead cube + a real face from face_gen.py; base layer = the game's long shirt + long pants
    (outfit_gen.py) in black, like an anime inner suit.
Everything here is authored in ROBLOX HumanoidRootPart space (studs, +X right, +Y up, -Z front) and converted with
outfit_gen.to_bl -> Blender (-x, z, y + GROUND): 1 Blender unit = 1 stud, front = -Y, feet on Z = 0.
Gear clears the body by 0.04-0.1 stud everywhere (no floating, no clipping).

Sets  STR  S1 Crimson Vanguard  S2 Steel Bastion  S3 Obsidian Berserker
      DEX  D1 Shadow Strider     D2 Wind Ranger    D3 Azure Duelist
      INT  I1 Arcane Scholar     I2 Starlight Oracle  I3 Ember Sage
Scene "GearT1": the 9 characters in a line (STR | DEX | INT), each with an enlarged copy of its ring beside it.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/gear_t1.py", encoding="utf-8").read())
"""
import os, math, random, bpy, bmesh
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OG = {"OG_NO_RUN": True}
exec(open(os.path.join(SCR, "outfit_gen.py"), encoding="utf-8").read(), OG)
GM = {}
exec(open(os.path.join(SCR, "game_mannequin.py"), encoding="utf-8").read(), GM)
FG = {"FG_NO_RUN": True}
exec(open(os.path.join(SCR, "face_gen.py"), encoding="utf-8").read(), FG)
SIZES, REST, GROUND, rbox = OG["SIZES"], OG["REST"], OG["GROUND"], OG["rbox"]
RNG = random.Random(11)

SETS = {  # m main, d dark, t trim/secondary, g glow, k accent metal
    "S1": dict(stat="STR", name="Crimson Vanguard", m=(0.13, 0.12, 0.15), d=(0.06, 0.05, 0.07), t=(0.75, 0.08, 0.12),
               g=(1.0, 0.18, 0.2), k=(0.7, 0.72, 0.78), cape=(0.62, 0.05, 0.09)),
    "S2": dict(stat="STR", name="Steel Bastion", m=(0.88, 0.9, 0.94), d=(0.1, 0.11, 0.14), t=(0.2, 0.36, 0.78),
               g=(0.35, 0.78, 1.0), k=(0.62, 0.66, 0.74), cape=(0.92, 0.93, 0.96)),
    "S3": dict(stat="STR", name="Obsidian Berserker", m=(0.14, 0.13, 0.14), d=(0.06, 0.05, 0.06), t=(0.3, 0.27, 0.26),
               g=(1.0, 0.48, 0.08), k=(0.42, 0.4, 0.4), cape=(0.09, 0.08, 0.09)),
    "D1": dict(stat="DEX", name="Shadow Strider", m=(0.09, 0.1, 0.12), d=(0.04, 0.04, 0.05), t=(0.14, 0.42, 0.42),
               g=(0.2, 1.0, 0.88), k=(0.6, 0.66, 0.7), cape=(0.12, 0.3, 0.32)),
    "D2": dict(stat="DEX", name="Wind Ranger", m=(0.9, 0.91, 0.88), d=(0.08, 0.09, 0.09), t=(0.36, 0.66, 0.42),
               g=(0.55, 1.0, 0.6), k=(0.88, 0.72, 0.36), cape=(0.62, 0.84, 0.6)),
    "D3": dict(stat="DEX", name="Azure Duelist", m=(0.1, 0.16, 0.42), d=(0.04, 0.05, 0.1), t=(0.8, 0.82, 0.88),
               g=(0.4, 0.68, 1.0), k=(0.85, 0.87, 0.92), cape=(0.12, 0.2, 0.5)),
    "I1": dict(stat="INT", name="Arcane Scholar", m=(0.93, 0.94, 0.97), d=(0.08, 0.09, 0.14), t=(0.92, 0.72, 0.3),
               g=(0.4, 0.82, 1.0), k=(0.22, 0.4, 0.82), cape=(0.22, 0.4, 0.82)),
    "I2": dict(stat="INT", name="Starlight Oracle", m=(0.24, 0.13, 0.44), d=(0.06, 0.05, 0.1), t=(0.86, 0.74, 0.4),
               g=(0.8, 0.62, 1.0), k=(0.62, 0.5, 0.86), cape=(0.42, 0.24, 0.66)),
    "I3": dict(stat="INT", name="Ember Sage", m=(0.5, 0.06, 0.08), d=(0.07, 0.05, 0.06), t=(0.86, 0.6, 0.26),
               g=(1.0, 0.42, 0.1), k=(0.16, 0.12, 0.12), cape=(0.62, 0.08, 0.1)),
}
GLOW_STRENGTH = 4.0
# NORMAL GEAR NEVER GLOWS (user 2026-12-02): the accent key "g" is a plain polished accent; glow is reserved for the
# future paid skins -> a skin preview sets SKIN_GLOW = True before exec to light the same "g" layer up.
SKIN_GLOW = globals().get("SKIN_GLOW", False)

# ---------------------------------------------------------------- scene
# GT1_SCENE / GT1_NO_RUN let other scripts (gear_mix.py) reuse this kit in their own scene without building the 9 sets
SCENE_NAME = globals().get("GT1_SCENE", "GearT1")
sc = bpy.data.scenes.get(SCENE_NAME) or bpy.data.scenes.new(SCENE_NAME)
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
bpy.context.window.scene = sc
COLL = sc.collection


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def mat(key, rgb, glow=0.0, rough=0.55, metal=0.0):
    m = bpy.data.materials.get("GT1_" + key) or bpy.data.materials.new("GT1_" + key)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(rgb), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*lin(rgb), 1) if glow else (0, 0, 0, 1)
            break
    b.inputs["Emission Strength"].default_value = glow
    m.diffuse_color = (*lin(rgb), 1)
    return m


# ---------------------------------------------------------------- geometry kit (ROBLOX HRP space)
class G:
    """accumulates (verts, faces, material key) pieces of one object"""
    def __init__(self):
        self.parts = []

    def add(self, vf, key):
        v, f = vf
        self.parts.append(([Vector(p) for p in v], [list(x) for x in f], key))
        return self


def mirror_x(vf):
    v, f = vf
    return [Vector((-p.x, p.y, p.z)) for p in map(Vector, v)], [list(reversed(x)) for x in f]


def both(g, vf, key):
    g.add(vf, key)
    g.add(mirror_x(vf), key)


def prism(pts, nrm, t):
    """closed plate: outline pts (3D, roughly planar) extruded both ways along nrm by t/2"""
    nrm = Vector(nrm).normalized()
    n = len(pts)
    lo = [Vector(p) - nrm * t / 2 for p in pts]
    hi = [Vector(p) + nrm * t / 2 for p in pts]
    f = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
    for k in range(n):
        a, b = k, (k + 1) % n
        f.append([a, b, b + n, a + n])
    return lo + hi, f


def tube(pts, r, n=6, closed=False):
    pts = [Vector(p) for p in pts]
    m = len(pts)
    rings = []
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % m] - pts[(i - 1) % m]) if closed else (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)])
        t.normalize()
        ref = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        w = t.cross(u).normalized()
        rr = r[i] if isinstance(r, (list, tuple)) else r
        rings.append([p + (u * math.cos(k * math.tau / n) + w * math.sin(k * math.tau / n)) * rr for k in range(n)])
    v, f = [], []
    for rg in rings:
        v += rg
    segs = m if closed else m - 1
    for i in range(segs):
        a, b = i % m, (i + 1) % m
        for k in range(n):
            f.append([a * n + k, a * n + (k + 1) % n, b * n + (k + 1) % n, b * n + k])
    if not closed:
        f.append(list(range(n - 1, -1, -1)))
        f.append([(m - 1) * n + k for k in range(n)])
    return v, f


def gem(c, r, h, nrm=(0, 0, -1), n=6, stretch=1.0):
    nrm = Vector(nrm).normalized()
    ref = Vector((0, 1, 0)) if abs(nrm.y) < 0.9 else Vector((1, 0, 0))
    u = nrm.cross(ref).normalized()
    w = nrm.cross(u).normalized()
    c = Vector(c)
    rim = [c + u * math.cos(k * math.tau / n) * r + w * math.sin(k * math.tau / n) * r * stretch for k in range(n)]
    v = rim + [c + nrm * h, c - nrm * h * 0.4]
    f = [[k, (k + 1) % n, n] for k in range(n)] + [[(k + 1) % n, k, n + 1] for k in range(n)]
    return v, f


def panel(tl, tr, bl, br, thick, rows=5, cols=4, bulge=(0, 0, 0), wave=0.0, jag=0.0, flare=0.0):
    """cloth / plate sheet between a top edge (tl-tr) and a bottom edge (bl-br), closed with thickness.
    bulge = vector added along the middle rows (belly of the cloth); wave = sideways ripple at the bottom;
    jag = tattered bottom (alternate points pulled up); flare = bottom edge pushed outward from the centre"""
    tl, tr, bl, br = map(Vector, (tl, tr, bl, br))
    grid = []
    for i in range(rows + 1):
        s = i / rows
        row = []
        for j in range(cols + 1):
            t = j / cols
            p = (tl.lerp(tr, t)).lerp(bl.lerp(br, t), s)
            p += Vector(bulge) * math.sin(math.pi * s) * (1 - abs(t - 0.5))
            if wave and i > 0:
                p += Vector((0, 0, math.sin(t * math.pi * 3 + 1) * wave * s))
            if jag and i == rows and j % 2 == 1:
                p += Vector((0, jag, 0))
            if flare and i > 0:
                mid = (tl + tr) / 2
                d = Vector((p.x - mid.x, 0, p.z - mid.z))
                p += d.normalized() * flare * s if d.length > 1e-4 else Vector()
            row.append(p)
        grid.append(row)
    n_ = ((tr - tl).cross(bl - tl)).normalized()
    v, f = [], []
    W = cols + 1
    for layer, off in ((0, -thick / 2), (1, thick / 2)):
        for row in grid:
            v += [p + n_ * off for p in row]
    base = (rows + 1) * W
    for i in range(rows):
        for j in range(cols):
            a = i * W + j
            f.append([a, a + 1, a + W + 1, a + W][::-1])
            f.append([base + a, base + a + 1, base + a + W + 1, base + a + W])
    edge = [(0, j) for j in range(cols)] + [(i, cols) for i in range(rows)] + \
           [(rows, j) for j in range(cols, 0, -1)] + [(i, 0) for i in range(rows, 0, -1)]
    nxt = edge[1:] + edge[:1]
    for (i0, j0), (i1, j1) in zip(edge, nxt):
        a, b = i0 * W + j0, i1 * W + j1
        f.append([a, b, base + b, base + a])
    return v, f


def arc_plate(c, r, a0, a1, depth, thick, seg=7, depth_end=0.55, lift=0.0):
    """curved shell around the front-back (Z) axis: a shoulder guard. Angles in degrees, 90 = straight up,
    0 = outward (+X). depth (Z extent) tapers to depth_end * depth at a1 (pointy anime pauldron)."""
    c = Vector(c)
    outer, inner = [], []
    for k in range(seg + 1):
        s = k / seg
        a = math.radians(a0 + (a1 - a0) * s)
        dz = depth / 2 * (1 - (1 - depth_end) * s)
        dirv = Vector((math.cos(a), math.sin(a), 0))
        for zz in (-dz, dz):
            outer.append(c + dirv * (r + thick / 2) + Vector((0, lift * s, zz)))
            inner.append(c + dirv * (r - thick / 2) + Vector((0, lift * s, zz)))
    v = outer + inner
    n = len(outer)
    f = []
    for k in range(seg):
        a, b = 2 * k, 2 * k + 2
        f.append([a, b, b + 1, a + 1])                 # outer surface
        f.append([n + a + 1, n + b + 1, n + b, n + a])  # inner
        f.append([a, n + a, n + b, b])                  # front edge
        f.append([a + 1, b + 1, n + b + 1, n + a + 1])  # back edge
    f.append([0, 1, n + 1, n])
    e = 2 * seg
    f.append([e, n + e, n + e + 1, e + 1])
    return v, f


def ring_band(c, r, t, n=14, axis="y"):  # axis "y": lies flat, "z": stands facing the front
    pts = []
    for k in range(n):
        a = k * math.tau / n
        if axis == "y":
            pts.append(Vector(c) + Vector((math.cos(a) * r, 0, math.sin(a) * r)))
        else:
            pts.append(Vector(c) + Vector((math.cos(a) * r, math.sin(a) * r, 0)))
    return tube(pts, t, 6, closed=True)


# ---------------------------------------------------------------- body landmarks (in-game rest pose)
def sq_band(cy, hx, hz, h, t, key, g, cz=0.0):
    """square band that hugs a BLOCK (head / neck): 4 closed bars, half sizes hx / hz (sits outside the block)"""
    g.add(rbox((2 * hx + t, h, t), (0, cy, cz - hz), min(0.03, t / 3), 2), key)
    g.add(rbox((2 * hx + t, h, t), (0, cy, cz + hz), min(0.03, t / 3), 2), key)
    for sx in (-1, 1):
        g.add(rbox((t, h, 2 * hz + t), (sx * hx, cy, cz), min(0.03, t / 3), 2), key)


UT, LT, HEAD = REST["UpperTorso"], REST["LowerTorso"], REST["Head"]
SH = Vector((1.05, 0.858, 0))          # top of the right upper arm (shoulder)
ARM_X = 1.05
HAND_Y = REST["RightHand"][1]
LEG_X = 0.35
ZF = -0.425                            # torso front face (z)


# ================================================================ HELMETS
def helmet(S, P):
    g = G()
    hc = Vector(HEAD)
    if P["stat"] == "STR":
        g.add(rbox((1.34, 1.32, 1.34), (hc.x, hc.y + 0.06, hc.z), 0.16, 3), "m")
        # visor: angled face plate with a glowing eye slit
        g.add(prism([(-0.6, 1.2, -0.72), (0.6, 1.2, -0.72), (0.52, 1.62, -0.74), (0, 1.72, -0.78), (-0.52, 1.62, -0.74)],
                    (0, 0, -1), 0.06), "d")
        g.add(tube([(-0.42, 1.5, -0.8), (0, 1.46, -0.82), (0.42, 1.5, -0.8)], 0.03, 4), "g")
        g.add(prism([(0, 2.2, -0.62), (0.07, 2.26, -0.1), (0, 2.25, 0.5), (-0.07, 2.26, -0.1)], (1, 0, 0), 0.05), "t")
        if S == "S1":      # blade wings sweeping back + red crest
            both(g, prism([(0.66, 1.5, -0.3), (0.72, 1.95, 0.2), (0.7, 2.25, 0.85), (0.69, 1.7, 0.35)], (1, 0, 0), 0.05), "t")
            both(g, prism([(0.64, 1.28, -0.6), (0.7, 1.15, -0.2), (0.68, 1.05, 0.3), (0.66, 1.3, 0.1)], (1, 0, 0), 0.05), "k")
        elif S == "S2":    # tall silver wings + blue lines
            both(g, prism([(0.66, 1.55, -0.4), (0.82, 2.15, 0.0), (0.95, 2.75, 0.55), (0.72, 2.05, 0.45), (0.68, 1.7, 0.3)],
                          (1, 0, 0), 0.05), "m")
            both(g, tube([(0.72, 1.62, -0.38), (0.84, 2.1, 0.0), (0.93, 2.6, 0.48)], 0.02, 4), "g")
        else:              # horns + glowing cracks
            both(g, tube([(0.55, 1.95, -0.2), (0.85, 2.25, -0.1), (1.0, 2.6, 0.15), (0.95, 2.85, 0.35)],
                         [0.13, 0.1, 0.06, 0.015], 6), "k")
            g.add(tube([(0.2, 2.18, -0.68), (0.35, 1.95, -0.7), (0.3, 1.75, -0.75)], 0.018, 4), "g")
    else:
        # hood: four thick panels around the head, a framed face opening, a pointed tip falling back
        hy = hc.y
        g.add(rbox((1.44, 0.14, 1.42), (0, hy + 0.67, 0.02), 0.06, 2), "m")
        g.add(rbox((1.44, 1.3, 0.14), (0, hy + 0.04, 0.68), 0.06, 2), "m")
        both(g, rbox((0.14, 1.3, 1.42), (0.71, hy + 0.04, 0.02), 0.06, 2), "m")
        g.add(rbox((1.44, 0.18, 0.16), (0, hy + 0.58, -0.66), 0.05, 2), "t")
        both(g, rbox((0.18, 1.2, 0.16), (0.63, hy - 0.04, -0.66), 0.05, 2), "t")
        g.add(tube([(0, hy + 0.7, 0.5), (0, hy + 0.55, 0.95), (0, hy + 0.1, 1.2), (0, hy - 0.35, 1.25)],
                   [0.32, 0.25, 0.14, 0.02], 8), "m")
        g.add(tube([(-0.55, hy - 0.62, -0.76), (-0.55, hy + 0.5, -0.76), (0.55, hy + 0.5, -0.76), (0.55, hy - 0.62, -0.76)],
                   0.025, 4), "g")
        if S == "D1":      # face mask over the mouth + glow edge
            g.add(prism([(-0.62, hy - 0.62, -0.7), (0.62, hy - 0.62, -0.7), (0.6, hy - 0.08, -0.74), (0, hy + 0.02, -0.8),
                         (-0.6, hy - 0.08, -0.74)], (0, 0, -1), 0.07), "d")
            g.add(tube([(-0.55, hy - 0.1, -0.79), (0, hy, -0.84), (0.55, hy - 0.1, -0.79)], 0.018, 4), "g")
        elif S == "I2":    # star on the brow
            pts = [(math.cos(math.radians(90 + k * 36)) * (0.16 if k % 2 == 0 else 0.07),
                    hy + 0.42 + math.sin(math.radians(90 + k * 36)) * (0.16 if k % 2 == 0 else 0.07), -0.76) for k in range(10)]
            g.add(prism(pts, (0, 0, -1), 0.04), "g")
        elif S in ("I1", "I3"):
            g.add(gem((0, hy + 0.5, -0.76), 0.1, 0.12), "g")
    return g


# ================================================================ ARMOR (torso + shoulders + skirt / cape)
def armor(S, P):
    g = G()
    st = P["stat"]
    # arms: STR = rerebrace plates, DEX = fitted sleeves, INT = sleeves with flared gold-trimmed cuffs
    if st == "STR":
        both(g, rbox((0.82, 0.62, 0.95), (ARM_X, 0.2, 0), 0.08, 2), "d")
        both(g, rbox((0.84, 0.08, 0.97), (ARM_X, -0.08, 0), 0.03, 1), "k")
    elif st == "DEX":
        both(g, rbox((0.8, 1.08, 0.93), (ARM_X, 0.33, 0), 0.07, 2), "m")
        both(g, tube([(ARM_X + 0.41, 0.8, 0.0), (ARM_X + 0.41, -0.15, 0.0)], 0.016, 4), "g")
    else:
        both(g, rbox((0.8, 1.08, 0.93), (ARM_X, 0.33, 0), 0.07, 2), "m")
        both(g, rbox((0.84, 0.62, 0.98), (ARM_X, -0.12, 0), 0.06, 2, taper=(1.22, 1.18)), "m")
        both(g, rbox((1.04, 0.08, 1.18), (ARM_X, -0.43, 0), 0.03, 1), "t")
    if st == "STR":
        g.add(rbox((1.6, 1.02, 1.04), (0, 0.42, 0), 0.14, 3), "m")                       # cuirass
        g.add(rbox((1.48, 0.5, 0.98), (0, -0.25, 0), 0.08, 2), "d")                       # abdomen
        for y in (-0.12, -0.36):
            g.add(rbox((1.52, 0.1, 1.0), (0, y, 0), 0.04, 1), "k")
        g.add(rbox((1.54, 0.18, 1.02), (0, -0.6, 0), 0.05, 2), "t")                       # belt
        g.add(prism([(-0.5, 0.88, -0.56), (0.5, 0.88, -0.56), (0.32, 0.3, -0.58), (0, 0.06, -0.6), (-0.32, 0.3, -0.58)],
                    (0, 0, -1), 0.05), "t")                                                 # chest crest
        g.add(gem((0, 0.42, -0.62), 0.13, 0.12), "g")                                      # aether core
        both(g, tube([(0.12, 0.5, -0.62), (0.42, 0.72, -0.6), (0.68, 0.78, -0.5)], 0.02, 4), "g")
        # layered pauldrons (3 plates, fanning down the arm)
        for i, (r, a0, a1, dy, key) in enumerate(((0.5, 115, -25, 0.0, "m"), (0.6, 100, -35, -0.14, "t"),
                                                  (0.7, 88, -45, -0.28, "m"))):
            both(g, arc_plate((ARM_X - 0.05, 0.78 + dy, 0), r, a0, a1, 1.12 - i * 0.08, 0.07, seg=8, depth_end=0.45), key)
        if S == "S1":
            both(g, tube([(1.15, 1.25, 0), (1.42, 1.62, 0.05), (1.55, 1.85, 0.1)], [0.1, 0.06, 0.01], 5), "t")
        elif S == "S3":
            for zz in (-0.25, 0.25):
                both(g, tube([(1.2, 1.2, zz), (1.45, 1.55, zz * 1.2), (1.6, 1.78, zz * 1.4)], [0.09, 0.05, 0.01], 5), "k")
        # faulds (front / side skirt plates)
        for x0, x1, zz, k in ((-0.72, -0.05, -0.53, "m"), (0.05, 0.72, -0.53, "m")):
            g.add(panel((x0, -0.66, zz), (x1, -0.66, zz), (x0 * 1.1, -1.25, zz - 0.12), (x1 * 1.1, -1.25, zz - 0.12),
                        0.05, rows=2, cols=2), k)
        both(g, panel((0.76, -0.66, -0.4), (0.76, -0.66, 0.4), (0.92, -1.2, -0.42), (0.92, -1.2, 0.42), 0.05, 2, 2), "d")
        if S == "S1":      # long red cape
            g.add(panel((-0.78, 0.9, 0.55), (0.78, 0.9, 0.55), (-1.3, -2.5, 1.05), (1.3, -2.5, 1.05), 0.04,
                        rows=8, cols=6, bulge=(0, 0, 0.12), wave=0.1), "c")
        elif S == "S2":    # white tabards front + back with blue trim
            g.add(panel((-0.42, -0.66, -0.6), (0.42, -0.66, -0.6), (-0.5, -2.35, -0.78), (0.5, -2.35, -0.78), 0.04,
                        rows=6, cols=3, wave=0.04), "c")
            g.add(panel((-0.7, 0.5, 0.56), (0.7, 0.5, 0.56), (-1.0, -2.4, 0.9), (1.0, -2.4, 0.9), 0.04, rows=7, cols=5,
                        wave=0.08), "c")
            g.add(tube([(-0.5, -2.3, -0.82), (0.5, -2.3, -0.82)], 0.03, 4), "t")
        else:              # short tattered cape
            g.add(panel((-0.78, 0.9, 0.55), (0.78, 0.9, 0.55), (-1.15, -1.75, 0.95), (1.15, -1.75, 0.95), 0.04,
                        rows=7, cols=8, bulge=(0, 0, 0.1), wave=0.12, jag=0.35), "c")
            g.add(tube([(-1.1, -1.65, 0.97), (0, -1.75, 1.02), (1.1, -1.65, 0.97)], 0.02, 4), "g")
    elif st == "DEX":
        g.add(rbox((1.52, 1.5, 0.96), (0, 0.17, 0), 0.1, 2), "m")                         # fitted coat body
        both(g, prism([(0.06, 0.88, -0.5), (0.5, 0.86, -0.5), (0.3, 0.2, -0.52), (0.06, -0.3, -0.52)], (0, 0, -1), 0.04),
             "t")                                                                           # lapels
        g.add(rbox((1.56, 0.16, 1.0), (0, -0.55, 0), 0.05, 2), "d")                       # sash / belt
        # (crossing chest straps removed from every set - user 2026-12-02: they made the armor look less cool)
        both(g, arc_plate((ARM_X - 0.05, 0.76, 0), 0.47, 105, 0, 0.9, 0.05, seg=6, depth_end=0.6), "k")   # light guard
        g.add(rbox((0.9, 0.3, 0.7), (0, 1.0, 0), 0.08, 2), "t")                           # high collar
        both(g, tube([(0.74, 0.8, -0.48), (0.74, 0.0, -0.5), (0.7, -0.5, -0.5)], 0.018, 4), "g")
        length = {"D1": -2.35, "D2": -2.2, "D3": -2.45}[S]
        # split coat tails (back + sides)
        both(g, panel((0.06, -0.6, 0.5), (0.76, -0.6, 0.5), (0.2, length, 0.75), (1.05, length + 0.2, 0.7), 0.04,
                      rows=6, cols=3, wave=0.06, flare=0.1), "c")
        both(g, panel((0.78, -0.6, 0.45), (0.78, -0.6, -0.3), (1.0, length + 0.4, 0.6), (0.98, length + 0.6, -0.2), 0.04,
                      rows=5, cols=2, wave=0.05), "m")
        both(g, tube([(0.2, length, 0.77), (1.05, length + 0.2, 0.72)], 0.02, 4), "g")
        if S == "D2":      # scarf with long flowing tails
            sq_band(0.96, 0.66, 0.5, 0.2, 0.14, "c", g)
            g.add(panel((0.2, 0.95, 0.55), (0.45, 0.95, 0.5), (0.5, -0.6, 1.25), (0.8, -0.7, 1.1), 0.04, rows=6, cols=2,
                        wave=0.1), "c")
    else:  # INT long coat
        g.add(rbox((1.52, 1.5, 0.96), (0, 0.17, 0), 0.1, 2), "m")
        g.add(prism([(-0.36, 0.86, -0.5), (0.36, 0.86, -0.5), (0.2, -0.6, -0.52), (-0.2, -0.6, -0.52)], (0, 0, -1), 0.03),
              "d")                                                                           # dark inner vest
        both(g, tube([(0.36, 0.86, -0.53), (0.2, -0.6, -0.55)], 0.025, 4), "t")
        g.add(rbox((1.56, 0.16, 1.0), (0, -0.56, 0), 0.05, 2), "t")
        g.add(gem((0, -0.56, -0.56), 0.1, 0.1), "g")
        # long coat skirt: two front flaps (open in the middle), sides, back - flared
        both(g, panel((0.18, -0.64, -0.52), (0.76, -0.64, -0.5), (0.34, -2.5, -0.78), (1.12, -2.5, -0.62), 0.04,
                      rows=7, cols=3, wave=0.05, flare=0.08), "m")
        g.add(panel((-0.76, -0.64, 0.52), (0.76, -0.64, 0.52), (-1.15, -2.55, 0.85), (1.15, -2.55, 0.85), 0.04, rows=7,
                    cols=5, wave=0.06), "m")
        # side panels start BELOW the hanging hands (hand bottom y -0.90): higher they cut through the hands in game
        both(g, panel((0.74, -0.98, -0.4), (0.74, -0.98, 0.4), (1.15, -2.5, -0.55), (1.15, -2.5, 0.78), 0.04, 7, 3,
                      wave=0.05), "c")
        both(g, tube([(0.18, -0.64, -0.55), (0.34, -2.5, -0.82), (1.12, -2.5, -0.66)], 0.03, 4), "t")   # gold hems
        g.add(tube([(-1.15, -2.55, 0.88), (1.15, -2.55, 0.88)], 0.03, 4), "t")
        # mantle + tall open collar
        for r, a0, a1, key in ((0.55, 110, -40, "c"), (0.66, 95, -55, "m")):
            both(g, arc_plate((ARM_X - 0.15, 0.8, 0), r, a0, a1, 1.15, 0.06, seg=8, depth_end=0.7), key)
        both(g, prism([(0.3, 0.9, -0.42), (0.62, 0.92, -0.3), (0.72, 1.55, 0.05), (0.5, 1.45, 0.4), (0.3, 1.0, 0.45)],
                      (1, 0, 0.3), 0.05), "c")
        g.add(prism([(-0.5, 0.9, 0.46), (0.5, 0.9, 0.46), (0.55, 1.5, 0.5), (-0.55, 1.5, 0.5)], (0, 0, 1), 0.05), "c")
        both(g, tube([(0.3, 0.92, -0.47), (0.72, 1.55, 0.02)], 0.025, 4), "t")
        g.add(gem((0, 0.55, -0.56), 0.13, 0.13), "g")
        both(g, tube([(0.08, 0.3, -0.54), (0.16, -0.5, -0.55)], 0.015, 4), "g")
        if S == "I2":
            for x, y in ((0.6, -1.4), (-0.75, -1.9), (0.9, -2.1), (-0.5, -1.1)):
                pts = [(x + math.cos(math.radians(90 + k * 36)) * (0.1 if k % 2 == 0 else 0.04),
                        y + math.sin(math.radians(90 + k * 36)) * (0.1 if k % 2 == 0 else 0.04),
                        -0.7 if abs(x) < 0.8 else 0.0) for k in range(10)]
                if abs(x) < 0.8:
                    g.add(prism(pts, (0, 0, -1), 0.03), "g")
        elif S == "I3":    # flame runes along the hems
            for x in (0.45, 0.75, 1.0):
                both(g, tube([(x, -2.45, -0.75 + x * 0.1), (x - 0.06, -2.15, -0.7 + x * 0.1), (x + 0.04, -1.9, -0.68 + x * 0.1)],
                             [0.04, 0.025, 0.005], 4), "g")
    return g


# ================================================================ GLOVES / BOOTS
def gloves(S, P):
    g = G()
    st = P["stat"]
    hx = ARM_X
    if st == "STR":
        both(g, rbox((0.86, 1.08, 0.98), (hx, -0.3, 0), 0.1, 2, taper=(0.92, 0.92)), "m")
        both(g, rbox((0.84, 0.36, 0.96), (hx, -0.78, 0), 0.08, 2), "d")
        both(g, arc_plate((hx, 0.12, 0), 0.5, 120, -30, 1.0, 0.06, seg=6, depth_end=0.5), "t")      # elbow guard
        both(g, prism([(hx - 0.32, -0.88, -0.5), (hx + 0.32, -0.88, -0.5), (hx + 0.3, -0.66, -0.52), (hx - 0.3, -0.66, -0.52)],
                      (0, 0, -1), 0.05), "k")
        both(g, tube([(hx, -0.05, -0.52), (hx, -0.55, -0.52)], 0.02, 4), "g")
    elif st == "DEX":
        both(g, rbox((0.8, 0.8, 0.92), (hx, -0.35, 0), 0.08, 2), "m")                     # bracer
        both(g, rbox((0.78, 0.32, 0.9), (hx, -0.78, 0), 0.06, 2), "d")
        for y in (-0.15, -0.5):
            both(g, rbox((0.84, 0.06, 0.96), (hx, y, 0), 0.02, 1), "t")
        both(g, tube([(hx + 0.25, -0.05, -0.48), (hx + 0.25, -0.65, -0.48)], 0.018, 4), "g")
    else:
        both(g, rbox((0.8, 1.0, 0.92), (hx, -0.4, 0), 0.08, 2), "m")
        both(g, rbox((0.86, 0.14, 0.98), (hx, 0.08, 0), 0.04, 2), "t")
        both(g, rbox((0.78, 0.32, 0.9), (hx, -0.78, 0), 0.06, 2), "d")
        both(g, gem((hx, -0.35, -0.49), 0.07, 0.07), "g")
    return g


def boots(S, P):
    g = G()
    st = P["stat"]
    lx = LEG_X
    top = {"STR": -1.35, "DEX": -1.42, "INT": -1.5}[st]
    hgt = top + 2.45
    both(g, rbox((0.8, hgt, 0.94), (lx, top - hgt / 2, 0), 0.08, 2), "m" if st != "STR" else "d")
    both(g, rbox((0.82, 0.32, 1.1), (lx, -2.54, -0.08), 0.08, 2), "d")
    both(g, rbox((0.84, 0.08, 1.14), (lx, -2.66, -0.08), 0.03, 1), "k" if st == "STR" else "d")
    if st == "STR":
        both(g, prism([(lx - 0.36, -2.4, -0.5), (lx + 0.36, -2.4, -0.5), (lx + 0.38, -1.55, -0.52), (lx, -1.25, -0.6),
                       (lx - 0.38, -1.55, -0.52)], (0, 0, -1), 0.07), "m")             # greave + knee point
        both(g, prism([(lx - 0.3, -1.6, -0.6), (lx + 0.3, -1.6, -0.6), (lx, -1.15, -0.68)], (0, 0, -1), 0.06), "t")
        both(g, tube([(lx, -2.3, -0.55), (lx, -1.7, -0.57)], 0.02, 4), "g")
    elif st == "DEX":
        for y in (-1.8, -2.15):
            both(g, rbox((0.84, 0.06, 0.98), (lx, y, 0), 0.02, 1), "t")
        both(g, prism([(lx - 0.25, -1.75, -0.5), (lx + 0.25, -1.75, -0.5), (lx, -1.35, -0.56)], (0, 0, -1), 0.05), "k")
        both(g, tube([(lx + 0.4, -1.5, 0.0), (lx + 0.41, -2.4, -0.05)], 0.016, 4), "g")
    else:
        both(g, rbox((0.86, 0.12, 1.0), (lx, top, 0), 0.04, 2), "t")
        both(g, gem((lx, top - 0.18, -0.49), 0.06, 0.06), "g")
        both(g, tube([(lx, top - 0.3, -0.49), (lx, -2.35, -0.5)], 0.014, 4), "t")
    return g


# ================================================================ NECKLACE + RING
def necklace(S, P):
    g = G()
    st = P["stat"]
    zf = -0.6 if st == "STR" else -0.56
    chain = [(math.cos(math.radians(a)) * 0.42, 0.95 + math.sin(math.radians(a)) * 0.5, zf - 0.02) for a in range(200, 341, 20)]
    g.add(tube(chain, 0.018, 4), "k")
    c = Vector((0, 0.42, zf - 0.06))
    if st == "STR":
        g.add(prism([(-0.12, 0.5, zf - 0.05), (0.12, 0.5, zf - 0.05), (0.1, 0.36, zf - 0.05), (0, 0.24, zf - 0.05),
                     (-0.1, 0.36, zf - 0.05)], (0, 0, -1), 0.04), "k")
        g.add(gem((0, 0.4, zf - 0.08), 0.06, 0.06, stretch=1.4), "g")
    elif st == "DEX":
        g.add(gem((0, 0.38, zf - 0.06), 0.06, 0.06, n=4, stretch=1.8), "g")
    else:
        g.add(gem((0, 0.38, zf - 0.06), 0.075, 0.08, n=6, stretch=1.6), "g")
        g.add(ring_band((0, 0.48, zf - 0.06), 0.06, 0.012, 10, axis="z"), "t")
    return g


# WORN "ring" = a BRACELET on the wrist (user 2026-12-03: the round 0.09-stud ring sat inside the hand block and the
# export inflated it into a nut; then "ขยับเข้ามาให้มันกลายเป็นกำไล ... กำไลข้อมือ"): a square band round the bottom of
# the forearm + the set's setting on the OUTER side (+x, seen from the MMO camera). Built for the BARE wrist; in game
# SkinService widens it over whatever gloves / sleeves are worn at the wrist (it measures them), so one export fits all.
RING_GAP, RING_T = 0.035, 0.06         # gap to the arm block, bar thickness
WRIST_Y = HAND_Y + 0.2                 # bottom of the lower arm, just above the hand (HRP space)


def ring_worn(st, c):
    g = G()
    band = "k" if st != "INT" else "t"
    hx, hz = 0.35 + RING_GAP + RING_T / 2, 0.425 + RING_GAP + RING_T / 2
    h = 0.13 if st == "STR" else 0.11
    for sz in (-1, 1):
        g.add(rbox((2 * hx + RING_T, h, RING_T), (c.x, c.y, c.z + sz * hz), 0.015, 1), band)
    for sx in (-1, 1):
        g.add(rbox((RING_T, h, 2 * hz - RING_T), (c.x + sx * hx, c.y, c.z), 0.015, 1), band)
    o = Vector((c.x + hx + RING_T / 2, c.y, c.z))   # outer face of the band
    if st == "STR":   # square signet + 4-sided stone
        g.add(rbox((0.06, 0.2, 0.24), (o.x + 0.025, o.y, o.z), 0.02, 1), "k")
        g.add(gem(o + Vector((0.055, 0, 0)), 0.085, 0.085, nrm=(1, 0, 0), n=4), "g")
    elif st == "DEX":  # twin stones
        for dz in (-0.1, 0.1):
            g.add(gem(o + Vector((0.005, 0, dz)), 0.062, 0.08, nrm=(1, 0, 0)), "g")
    else:              # one tall crystal
        g.add(gem(o + Vector((0.01, 0, 0)), 0.08, 0.19, nrm=(1, 0, 0), n=6), "g")
    return g


def ring(S, P, big=False, at=Vector()):
    if not big:   # worn: always the wrist bracelet (the old hand position `at` is ignored)
        return ring_worn(P["stat"], Vector((ARM_X, WRIST_Y, 0.0)))
    g = G()
    st = P["stat"]
    k = 5.0 if big else 1.0
    c = Vector(at)
    band = "k" if st != "INT" else "t"
    g.add(ring_band(c, 0.09 * k, (0.024 if st == "STR" else 0.018) * k, 14, axis="z" if big else "y"), band)
    top = c + Vector((0, 0.09 * k, 0))
    if st == "STR":
        g.add(rbox((0.1 * k, 0.04 * k, 0.1 * k), (top.x, top.y + 0.02 * k, top.z), 0.01 * k, 1), "k")
        g.add(gem(top + Vector((0, 0.05 * k, 0)), 0.04 * k, 0.04 * k, nrm=(0, 1, 0), n=4), "g")
    elif st == "DEX":
        for dx in (-0.03, 0.03):
            g.add(gem(top + Vector((dx * k, 0.02 * k, 0)), 0.025 * k, 0.03 * k, nrm=(0, 1, 0)), "g")
    else:
        g.add(gem(top + Vector((0, 0.03 * k, 0)), 0.035 * k, 0.08 * k, nrm=(0, 1, 0), n=6), "g")
    return g


# ================================================================ mannequin (the real game character)
BATCH = {}   # (object name, material) -> list of (verts, faces): merged into ONE mesh per material per character


def place_vf(name, vf, keymat, off):
    """queue a piece; flush() builds one object per (character, material) - keeps Blender light (948 -> ~130 objs)"""
    tag = name.split("_")[0]
    v, f = vf
    pts = [Vector((-p.x + off[0], p.z + off[1], p.y + off[2] + GROUND)) for p in v]
    pts = layer_push(pts, f, keymat.name)
    BATCH.setdefault((tag, keymat.name), (keymat, []))[1].append((pts, f))


# anti z-fighting: every material is its own LAYER pushed out along the surface normals by LAYER_EPS per step, so two
# pieces of different colours never share a plane (that flickers in Blender and in Roblox). Order = what covers what.
LAYER_ORDER = "mcdktg"
LAYER_EPS = 0.003      # step between gear layers
GEAR_BASE = 0.012      # every gear piece floats at least this far above the inner suit (suit itself: +0.004)


def layer_push(pts, faces, mname):
    mname = mname[4:] if mname.startswith("GT1_") else mname
    if mname == "suit":
        d = 0.004
    elif mname[-1:] in LAYER_ORDER and mname not in ("mixlbl", "floorhd", "skin"):
        d = GEAR_BASE + LAYER_EPS * LAYER_ORDER.index(mname[-1])
    else:
        return pts
    span = min(max(p[k] for p in pts) - min(p[k] for p in pts) for k in range(3))
    d = min(d, 0.15 * span)   # thin tubes / gems barely grow (keeps glow lines + straps their real thickness)
    nrm = [Vector() for _ in pts]
    for face in faces:          # Newell face normal, area-weighted, onto its corners
        n = Vector()
        for a, b in zip(face, list(face[1:]) + [face[0]]):
            pa, pb = pts[a], pts[b]
            n += Vector(((pa.y - pb.y) * (pa.z + pb.z), (pa.z - pb.z) * (pa.x + pb.x), (pa.x - pb.x) * (pa.y + pb.y)))
        for i in face:
            nrm[i] += n
    return [p + (n.normalized() * d if n.length > 1e-9 else Vector()) for p, n in zip(pts, nrm)]


def flush():
    for (tag, mname), (keymat, pieces) in BATCH.items():
        allv, allf = [], []
        for pts, f in pieces:
            b = len(allv)
            allv += pts
            allf += [[i + b for i in face] for face in f]
        cen = sum(allv, Vector()) / len(allv)
        me = bpy.data.meshes.new(f"{tag}_{mname}")
        me.from_pydata([p - cen for p in allv], [], allf)
        me.validate()
        me.materials.append(keymat)
        for poly in me.polygons:
            poly.use_smooth = False
        ob = bpy.data.objects.new(f"{tag}_{mname[4:]}", me)
        ob.location = cen
        COLL.objects.link(ob)
    BATCH.clear()


def place_vf_old(name, vf, keymat, off):
    v, f = vf
    pts = [Vector((-p.x + off[0], p.z + off[1], p.y + off[2] + GROUND)) for p in v]
    cen = sum(pts, Vector()) / len(pts)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - cen for p in pts], [], f)
    me.validate()
    me.materials.append(keymat)
    for poly in me.polygons:
        poly.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    ob.location = cen
    COLL.objects.link(ob)
    return ob


def mannequin(tag, off, skin=(0.95, 0.8, 0.68)):
    skin_m = mat("skin", skin, rough=0.7)
    for part, size in SIZES.items():
        path = os.path.join(GM["MESH_DIR"], part + ".mesh")
        if part != "Head" and os.path.exists(path):
            verts, faces = GM["read_mesh_v2"](path)
            lo = [min(v[k] for v in verts) for k in range(3)]
            hi = [max(v[k] for v in verts) for k in range(3)]
            c = [(lo[k] + hi[k]) / 2 for k in range(3)]
            s = [size[k] / max(1e-6, hi[k] - lo[k]) for k in range(3)]
            rc = REST[part]
            v = [Vector(((x - c[0]) * s[0] + rc[0], (y - c[1]) * s[1] + rc[1], (z - c[2]) * s[2] + rc[2])) for x, y, z in verts]
            place_vf(f"{tag}_{part}", (v, [list(reversed(fc)) for fc in faces]), skin_m, off)
        else:   # the game's BlockHead (Cube part) - same as outfit_gen / CharacterLook
            v, f = rbox(size, Vector(REST[part]), 0.0, 1)
            place_vf(f"{tag}_{part}", (v, f), skin_m, off)
    items = OG["all_items"]()
    suit = mat("suit", (0.07, 0.07, 0.09), rough=0.8)
    for it in ("ShirtLong", "PantsLong"):
        for p in items[it]:
            c = Vector(REST[p.body])
            place_vf(f"{tag}_{it}_{p.name}", ([Vector(x) + c for x in p.v], p.f), suit, off)
    for fp in FG["faces"]()["Calm"]:
        c = Vector(REST["Head"])
        place_vf(f"{tag}_face_{fp.name}", ([Vector(x) + c for x in fp.v], fp.f),
                 mat("face_" + str(fp.color), tuple(x / 255 for x in fp.color)), off)


# ================================================================ build all 9
def set_mats(S):
    P = SETS[S]
    return {"m": mat(S + "m", P["m"], metal=0.5 if P["stat"] == "STR" else 0.0, rough=0.4 if P["stat"] == "STR" else 0.6),
            "d": mat(S + "d", P["d"]), "t": mat(S + "t", P["t"], metal=0.6, rough=0.35),
            "g": mat(S + "g", P["g"], glow=GLOW_STRENGTH if SKIN_GLOW else 0.0, metal=0.35, rough=0.3), "k": mat(S + "k", P["k"], metal=0.7, rough=0.3),
            "c": mat(S + "c", P["cape"], rough=0.7)}


PIECE_FN = {"Helmet": lambda S, P: helmet(S, P), "Armor": lambda S, P: armor(S, P), "Gloves": lambda S, P: gloves(S, P),
            "Boots": lambda S, P: boots(S, P), "Necklace": lambda S, P: necklace(S, P)}


def wear(tag, S, pname, off):
    """put ONE piece of set S on the character `tag` (any mix of sets works: every piece is fitted to the same body)"""
    mats = set_mats(S)
    P = SETS[S]
    if pname == "Ring":
        g = ring(S, P, False, Vector((ARM_X, HAND_Y - 0.05, 0.0)))
    else:
        g = PIECE_FN[pname](S, P)
    for j, (v, f, key) in enumerate(g.parts):
        place_vf(f"{tag}_{S}{pname}_{j}", (v, f), mats[key], off)


ORDER = ["S1", "S2", "S3", "D1", "D2", "D3", "I1", "I2", "I3"]
for i, S in enumerate(ORDER if not globals().get("GT1_NO_RUN") else []):
    P = SETS[S]
    off = (i * 4.6 + (i // 3) * 2.5, 0, 0)
    mannequin(S, off)
    mats = {"m": mat(S + "m", P["m"], metal=0.5 if P["stat"] == "STR" else 0.0, rough=0.4 if P["stat"] == "STR" else 0.6),
            "d": mat(S + "d", P["d"]), "t": mat(S + "t", P["t"], metal=0.6, rough=0.35),
            "g": mat(S + "g", P["g"], glow=GLOW_STRENGTH if SKIN_GLOW else 0.0, metal=0.35, rough=0.3), "k": mat(S + "k", P["k"], metal=0.7, rough=0.3),
            "c": mat(S + "c", P["cape"], rough=0.7)}
    for pname, fn in (("Helmet", helmet), ("Armor", armor), ("Gloves", gloves), ("Boots", boots), ("Necklace", necklace)):
        g = fn(S, P)
        for j, (v, f, key) in enumerate(g.parts):
            place_vf(f"{S}_{pname}_{j}", (v, f), mats[key], off)
    # ring: worn on the right hand + an enlarged copy beside the character
    for big, at in ((False, Vector((ARM_X, HAND_Y - 0.05, -0.0))), (True, Vector((-2.4, 0.4, 0)))):
        g = ring(S, P, big, at)
        for j, (v, f, key) in enumerate(g.parts):
            place_vf(f"{S}_Ring{'Big' if big else ''}_{j}", (v, f), mats[key], off)
    tx = bpy.data.curves.new(f"lbl_{S}", "FONT")
    tx.body = f"{S}  {P['name']}"
    tx.size = 0.32
    tx.align_x = "CENTER"
    to = bpy.data.objects.new(f"lbl_{S}", tx)
    COLL.objects.link(to)
    to.location = (off[0], 0, 7.2)
    to.rotation_euler = (math.radians(90), 0, 0)
    to.data.materials.append(mats["t"])
flush()
for k, (stat, col) in enumerate((("STR", (1, 0.25, 0.25)), ("DEX", (0.3, 1, 0.5)), ("INT", (0.6, 0.5, 1)))
                                if not globals().get("GT1_NO_RUN") else []):
    tx = bpy.data.curves.new(f"hd_{stat}", "FONT")
    tx.body = stat
    tx.size = 0.9
    tx.align_x = "CENTER"
    to = bpy.data.objects.new(f"hd_{stat}", tx)
    COLL.objects.link(to)
    to.location = (k * (3 * 4.6 + 2.5) + 4.6, 0, 8.0)
    to.rotation_euler = (math.radians(90), 0, 0)
    to.data.materials.append(mat("hd" + stat, col, glow=1.0))
# light + world
def setup_world():
    if not sc.world:
        sc.world = bpy.data.worlds.new("GT1_World")
    sc.world.use_nodes = True
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.12, 0.13, 0.17, 1)
    bg.inputs[1].default_value = 0.7
    for nm, rot, en in (("GT1_Key", (50, 0, -35), 3.5), ("GT1_Rim", (65, 0, 160), 2.2)):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = en
        lo = bpy.data.objects.new(nm, ld)
        COLL.objects.link(lo)
        lo.rotation_euler = [math.radians(a) for a in rot]


setup_world()
print("[GearT1] built 9 sets on the real game character;", len([o for o in sc.objects if o.type == "MESH"]), "meshes")
