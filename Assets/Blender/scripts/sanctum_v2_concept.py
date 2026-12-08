"""
Aetherspire Online - Floor 7 "Aether Sanctum", GRAND version (user 2026-12-07: the first kit looked too plain for the last
floor, "try it"). Same A1 layout + A3 mood, with giant landmarks; THIS FLOOR ONLY may have floating things.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/sanctum_v2_concept.py", encoding="utf-8").read(), {})
Renders Assets/Blender/Floor7Sanctum/Concept_H.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["SANCTUM_TAGS"] = ""
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sanctum_concepts.py"), encoding="utf-8").read(), _ns)
PAL.update({"glassB": hexc("4FA8FF"), "glassR": hexc("FF6FA8"), "glassG": hexc("FFC93C"), "glassC": hexc("5FF0E0"),
            "vein": hexc("FFC445"), "sigil": hexc("FFDF7A"), "rockSky": hexc("B7AE9C"), "rockSkyD": hexc("877E70")})
GLOW.update({"glassB", "glassR", "glassG", "glassC", "vein", "sigil"})
GLASS = ("glassB", "glassC", "glassG", "glassR")


def V(*p):
    return Vector(p)


def window(acc, x, y, z, w, h):
    """pointed stained-glass window with a gold frame"""
    cell = h / 5
    for i in range(5):
        for j in range(2):
            box(acc, GLASS[(i + j * 2) % 4], (x + (j - 0.5) * w / 2, y, z + cell * (i + 0.5)), (w / 2 - 0.12, 0.12, cell - 0.12))
    crystal(acc, x, y, z + h, w * 0.75, w * 0.5, "glassG")
    pts = [V(x - w / 2, y - 0.15, z), V(x - w / 2, y - 0.15, z + h), V(x, y - 0.15, z + h + w * 0.85), V(x + w / 2, y - 0.15, z + h),
           V(x + w / 2, y - 0.15, z)]
    tube(acc, "gild", pts, [0.22] * 5, sides=5)


def spire_tower(acc, x, y, z, r, h):
    """white tower in three tiers with gold crowns and a tall blue roof"""
    for k, (f, hk) in enumerate(((1.0, 0.5), (0.8, 0.3), (0.6, 0.2))):
        zz = z + h * (0, 0.5, 0.8)[k]
        spun_at(acc, "marbleP", x, y, [(r * f, zz), (r * f * 0.93, zz + h * hk), (0.0, zz + h * hk)], segs=8)
        spun_at(acc, "gild", x, y, [(r * f * 1.18, zz + h * hk - 0.4), (r * f * 1.18, zz + h * hk + 0.3), (0.0, zz + h * hk + 0.3)], segs=8)
        for i in range(6):
            a = i * math.tau / 6
            crystal(acc, x + math.cos(a) * r * f * 1.1, y + math.sin(a) * r * f * 1.1, zz + h * hk, 2.0, 0.3, "gild")
        box(acc, "glassB" if k % 2 == 0 else "glassG", (x, y - r * f * 0.95, zz + h * hk * 0.5), (r * f * 0.35, 0.12, h * hk * 0.55))
    spun_at(acc, "royal", x, y, [(r * 0.78, z + h), (r * 0.4, z + h + r * 2.0), (0.0, z + h + r * 5.2)], segs=8)
    tube(acc, "gild", [V(x, y, z + h + r * 5.0), V(x, y, z + h + r * 6.6)], [0.25, 0.03], sides=5)
    ball(acc, "halo", (x, y, z + h + r * 6.7), 0.45)


def gable(acc, y, z, w, h):
    bm = bmesh.new()
    f = [bm.verts.new((px, y, pz)) for px, pz in ((-w / 2, z), (w / 2, z), (0, z + h))]
    b = [bm.verts.new((px, y + 2.0, pz)) for px, pz in ((-w / 2, z), (w / 2, z), (0, z + h))]
    bm.faces.new(f)
    bm.faces.new(list(reversed(b)))
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((f[i], b[i], b[j], f[j]))
    acc.add("royal", bm)
    for sx in (-1, 1):
        tube(acc, "gild", [V(sx * w / 2, y - 0.3, z), V(0, y - 0.3, z + h)], [0.45, 0.45], sides=5)
        for i in range(1, 6):
            t = i / 6
            crystal(acc, sx * w / 2 * (1 - t), y - 0.3, z + h * t, 1.5, 0.3, "gild")


def hall(acc, y, z):
    """the throne cathedral"""
    box(acc, "marbleP", (0, y + 3, z + 10), (22, 6, 20))
    for sx in (-1, 1):
        box(acc, "gild", (sx * 2.5, y - 0.2, z + 6), (4.6, 0.4, 12))
        box(acc, "royal", (sx * 2.5, y - 0.45, z + 6), (3.4, 0.2, 10.6))
        box(acc, "gild", (sx * 2.5, y - 0.6, z + 6.5), (1.1, 0.15, 1.1), roty=math.pi / 4)
        window(acc, sx * 8.0, y - 0.15, z + 4.0, 3.4, 9.0)
        for i in range(3):  # flying buttresses
            x0 = sx * (11 + i * 3.4)
            box(acc, "stoneH", (x0, y + 2, z + 7 - i * 1.8), (1.6, 2.6, 14 - i * 3.6), taper=0.85)
            crystal(acc, x0, y + 2, z + 14 - i * 3.6, 2.6, 0.55, "gild")
            tube(acc, "marbleP", [V(x0, y + 2, z + 12.5 - i * 3.6), V(x0 - sx * 1.8, y + 2, z + 15.2 - i * 3.0), V(sx * 11, y + 2, z + 17 - i * 2.2)],
                 [0.45, 0.4, 0.35], sides=5)
        spire_tower(acc, sx * 12.6, y + 4, z, 3.0, 26)
        spire_tower(acc, sx * 21.5, y + 8, z, 2.2, 17)
    pointed_arch(acc, 0, y - 0.6, 10.6, 12.2, 1.4, "gild", "gildD")
    for k in range(-4, 5):
        box(acc, GLASS[k % 4], (k * 1.15, y - 0.25, z + 17.6), (0.8, 0.15, 2.4))
    box(acc, "gild", (0, y + 3, z + 20.2), (23.4, 6.8, 0.6))
    gable(acc, y + 0.2, z + 20.4, 21, 11)
    # rose window in the gable
    torus(acc, "gild", (0, y - 0.1, z + 24.4), 2.7, 0.35, 0.0, 0.0, 30)
    for i in range(12):
        a = i * math.tau / 12
        blade(acc, GLASS[i % 4], (math.cos(a) * 0.5, y - 0.15, z + 24.4 + math.sin(a) * 0.5),
              (math.cos(a) * 2.5, y - 0.15, z + 24.4 + math.sin(a) * 2.5), 0.45, 0.12)
    ball(acc, "haloCore", (0, y - 0.35, z + 24.4), 0.6, (1, 0.4, 1))


def great_halo(acc, y, z, R):
    """the sun ring of the sanctum, carried by two stone wings"""
    c = V(0, y, z)
    torus(acc, "gild", c, R, 1.0, 0.0, 0.0, 72)
    torus(acc, "halo", c, R - 2.0, 0.3, 0.0, 0.0, 72)
    torus(acc, "gildD", c, R + 2.2, 0.35, 0.0, 0.0, 72)
    for k in range(36):
        a = k * math.tau / 36
        if math.sin(a) > -0.45:
            d = V(math.cos(a), 0, math.sin(a))
            blade(acc, "gild", c + d * (R + 2.4), c + d * (R + (8.0 if k % 3 == 0 else 5.0)), 0.75 if k % 3 == 0 else 0.45, 0.35)
        if k % 3 == 0:
            ball(acc, "glassG", tuple(c + V(math.cos(a) * R, -1.1, math.sin(a) * R)), 0.7, (1, 0.4, 1))
    for sx in (-1, 1):
        root = V(sx * 12, y + 0.5, z - R * 0.75)
        tube(acc, "gild", [root, root + V(sx * 9, 0, 9), root + V(sx * 16, 0, 19), root + V(sx * 19, 0, 30)], [1.5, 1.1, 0.7, 0.15], sides=6)
        for i in range(13):
            t = i / 12
            p = root + V(sx * (2 + 17 * t), 0.2 * i % 0.8, 2 + 25 * t)
            a = math.radians(-38 + 84 * t)
            L = 9 + 7 * math.sin(t * math.pi * 0.8)
            blade(acc, "marbleP" if i % 2 else "ivoryL", p, p + V(sx * math.cos(a) * L, 0, math.sin(a) * L), 1.25, 0.4)


def colossus(acc, x, y, s, sx):
    """guardian angel as tall as a tower; golden spears held high, leaning slightly to the road"""
    box(acc, "stoneH", (x, y, 1.0), (6.0 * s, 5.4 * s, 2.0))
    box(acc, "gild", (x, y, 2.15), (6.2 * s, 5.6 * s, 0.35))
    box(acc, "royal", (x, y - 2.75 * s, 1.0), (2.4 * s, 0.12, 1.4))
    angel(acc, x, y, 1.1, s, sx)
    for k in range(-3, 4):  # folds of the robe
        tube(acc, "ivoryL" if k % 2 else "marbleP",
             [V(x + k * 0.28 * s, y - 0.85 * s, 1.1 + 6.4 * s), V(x + k * 0.46 * s, y - 1.3 * s, 1.1 + 3.8 * s),
              V(x + k * 0.66 * s, y - 1.85 * s, 1.1 + 1.25 * s)], [0.14 * s, 0.24 * s, 0.34 * s], sides=5)
    tube(acc, "royal", [V(x - sx * 0.9 * s, y - 0.8 * s, 1.1 + 8.8 * s), V(x, y - 1.15 * s, 1.1 + 6.7 * s), V(x + sx * 1.1 * s, y - 1.0 * s, 1.1 + 5.2 * s),
                        V(x + sx * 2.4 * s, y - 0.4 * s, 1.1 + 2.0 * s)], [0.3 * s, 0.36 * s, 0.42 * s, 0.06 * s], sides=5)
    torus(acc, "gild", (x, y - 1.9 * s, 1.1 + 1.35 * s), 0.01, 0.01, 0.0, 0.0, 6)
    ball(acc, "glassC", (x, y - 0.85 * s, 1.1 + 7.9 * s), 0.35 * s)
    foot = V(x - sx * 3.0 * s, y - 1.8 * s, 2.2)
    tip = V(x - sx * 4.8 * s, y - 1.8 * s, 1.1 + 15.0 * s)
    tube(acc, "gild", [foot, tip], [0.2 * s, 0.16 * s], sides=7)
    blade(acc, "haloCore", tuple(tip), tuple(tip + (tip - foot).normalized() * 3.2 * s), 0.55 * s, 0.2 * s)


def grand_tree(acc, rng, ty, k):
    """three trunks twisted together with veins of light"""
    for i in range(3):
        pts = []
        for j in range(9):
            t = j / 8
            a = i * math.tau / 3 + t * 3.6
            r = 6.5 * (1 - t) + 1.8
            pts.append(V(math.cos(a) * r, ty + math.sin(a) * r, t * 40 * k))
        tube(acc, "barkW" if i != 1 else "barkWD", pts, [5.2 - 0.38 * j for j in range(9)], sides=8)
        tube(acc, "vein", [p + V(math.cos(i * 2.1 + n * 0.45) * (5.3 - 0.38 * n), -abs(5.3 - 0.38 * n) * 0.92, 0) for n, p in enumerate(pts)],
             [0.34] * 9, sides=5)
        a = i * math.tau / 3 + 0.6
        for da in (0.0, 0.9):
            b = a + da
            tube(acc, "barkW", [V(math.cos(b) * 6, ty + math.sin(b) * 6, 6), V(math.cos(b) * 13, ty + math.sin(b) * 12, 2),
                                V(math.cos(b) * 20, ty + math.sin(b) * 17, -0.5)], [2.6, 1.3, 0.3], sides=7)
    top = V(0, ty, 38 * k)
    tips = ((-36, 0, 48), (-25, -3, 62), (-12, 0, 70), (6, -3, 73), (21, 0, 64), (37, -1, 49), (-45, 3, 37), (46, 3, 38),
            (-18, -5, 52), (18, -5, 53), (0, -5, 59), (-31, 4, 52), (31, 4, 52), (0, 5, 78))
    for i, (dx, dy, z) in enumerate(tips):
        end = V(dx, ty + dy, z * k)
        tube(acc, "barkW", [top, top.lerp(end, 0.55) + V(0, 0, 4), end], [2.4, 1.3, 0.45], sides=6)
        for _ in range(6):
            lift(acc, z * k - 4.5 + rng.uniform(-3, 3), shrub, rng, dx + rng.uniform(-6.5, 6.5), ty + dy + rng.uniform(-3, 3),
                 rng.uniform(7.4, 10.4), ("goldDark", "goldMid", "goldMid", "goldLeaf", "goldLeaf"))


def island(acc, rng, x, y, z, r, fall_len):
    """floating rock with a golden tree and a thread of water falling off it"""
    spun_at(acc, "rockSky", x, y, [(0.0, z - r * 2.1), (r * 0.4, z - r * 1.35), (r * 0.78, z - r * 0.55), (r, z), (0.0, z)], segs=7)
    for i in range(3):
        a = i * 2.2 + x
        crystal(acc, x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, z - r * 1.5, -r * 0.45, r * 0.1, "glassC")
    spun_at(acc, "gild", x, y, [(r * 1.04, z - 0.35), (r * 1.04, z + 0.1), (0.0, z + 0.1)], segs=7)
    spun_at(acc, "grassE", x, y, [(r * 0.97, z), (r * 0.9, z + 0.7), (0.0, z + 0.9)], segs=7)
    lift(acc, z + 0.6, tree, rng, x - r * 0.15, y, r * 0.36, GOLDEN if int(x) % 2 else WHITE)
    for i in range(3):
        lift(acc, z + 0.7, shrub, rng, x + rng.uniform(-0.6, 0.6) * r, y - r * 0.4, r * 0.28, WHITE)
    if fall_len:
        fx = x + r * 0.45
        tube(acc, "aqua", [V(fx, y - r * 0.85, z + 0.5), V(fx, y - r * 1.12, z - 1.2), V(fx, y - r * 1.12, z - fall_len)],
             [r * 0.08, r * 0.07, r * 0.025], sides=5)
        for i in range(14):
            ball(acc, "foam", (fx + rng.uniform(-0.6, 0.6), y - r * 1.12, z - fall_len - rng.uniform(0, 2.5)), rng.uniform(0.1, 0.3))


def sigil(acc, y, r):
    torus(acc, "sigil", (0, y, 0.2), r, 0.09, math.pi / 2, 0, 40)
    torus(acc, "sigil", (0, y, 0.2), r * 0.7, 0.06, math.pi / 2, 0, 32)
    for k in range(8):
        a = k * math.tau / 8
        box(acc, "sigil", (math.cos(a) * r * 0.84, y + math.sin(a) * r * 0.84, 0.2), (r * 0.24, 0.14, 0.06), rotz=a)
        box(acc, "sigil", (math.cos(a) * r * 0.34, y + math.sin(a) * r * 0.34, 0.2), (r * 0.68, 0.07, 0.05), rotz=a)


def scene_H(acc, rng):
    top = stair(acc, 22.0, 9.0, 15.0, "marbleP", "gild")
    box(acc, "stoneH", (0, top + 14, 4.4), (52, 28, 8.8))
    box(acc, "marbleP", (0, top + 14, 8.97), (52.6, 28.6, 0.3))
    n = int(9.0 / 0.45)
    for sx in (-1, 1):
        for k in range(0, n, 4):  # water running down both sides of the great stair
            z = 0.45 * (k + 4)
            y = 22.0 + k * 0.8
            box(acc, "marbleP", (sx * 10.4, y + 1.6, z / 2 - 0.2), (5.0, 3.2, z - 0.4))
            box(acc, "aqua", (sx * 10.4, y + 1.6, z - 0.32), (3.6, 3.2, 0.12))
            box(acc, "aqua", (sx * 10.4, y - 0.06, z - 1.2), (3.2, 0.14, 1.8))
            for j in (-1, 1):
                box(acc, "gild", (sx * 10.4 + j * 2.3, y + 1.6, z - 0.1), (0.45, 3.2, 0.5))
            for i in range(5):
                ball(acc, "foam", (sx * 10.4 + rng.uniform(-1.4, 1.4), y - 0.25, z - 2.0), rng.uniform(0.2, 0.4), (1.2, 1, 0.7))
        spun_at(acc, "marbleP", sx * 10.4, 18.0, [(4.4, 0), (4.2, 0.6), (3.6, 0.6), (3.6, 0.1)], segs=14)
        spun_at(acc, "aqua", sx * 10.4, 18.0, [(3.6, 0.1), (3.6, 0.3), (0.0, 0.3)], segs=14)
        colossus(acc, sx * 20.0, 15.0, 2.0, sx)
    hall(acc, top + 12, 9.0)
    great_halo(acc, top + 22, 43.0, 17.0)
    grand_tree(acc, rng, top + 50, 1.32)
    for x, y, z, r, f in ((-44, 26, 27, 5.6, 17), (45, 34, 36, 6.0, 20), (-64, 66, 58, 7.5, 28), (70, 70, 62, 6.5, 24),
                          (-33, 12, 47, 2.4, 0), (31, 10, 20, 2.0, 0), (-92, 90, 30, 8.0, 20), (94, 80, 22, 7.0, 14)):
        island(acc, rng, x, y, z, r, f)
    for r, z, tilt in ((11.0, 20.0, 1.35), (14.5, 28.0, 1.8)):  # rings turning round the world tree
        torus(acc, "gild", (0, top + 50, z + 38), r + 10, 0.4, tilt, 0.5, 60)
    for sx in (-1, 1):
        for i in range(4):  # the processional way
            y = -16 + i * 9.0
            box(acc, "stoneH", (sx * 6.4, y, 0.4), (1.6, 1.6, 0.8))
            spun_at(acc, "marbleP", sx * 6.4, y, [(0.55, 0.8), (0.34, 6.2), (0.0, 6.2)], segs=4)
            crystal(acc, sx * 6.4, y, 6.2, 1.6, 0.46, "gild")
            torus(acc, "halo", (sx * 6.4, y, 8.5), 0.7, 0.08, 0.0, 0.0, 18)
            ball(acc, "halo", (sx * 6.4, y, 8.5), 0.3)
            box(acc, "royal", (sx * 5.75, y, 3.9), (0.08, 0.9, 3.0))
    for sx in (-1, 1):
        for i in range(5):
            tree(acc, rng, sx * rng.uniform(29, 40), -12 + i * 9, 3.0 if i % 2 else 2.0, (WHITE, GOLDEN, ("lilDeep", "lilDeep", "lilDark", "lil", "lilLight"))[i % 3])
        for i in range(16):
            shrub(acc, rng, sx * rng.uniform(8.5, 28), rng.uniform(-20, 6), rng.uniform(0.9, 2.0), WHITE if i % 3 else GOLDEN)
            boulder(acc, rng, sx * rng.uniform(9, 28), rng.uniform(-18, 8), rng.uniform(0.35, 1.1), ("ivory", "ivoryD", "ivoryL"))
    road(acc, rng, "pathH", "marbleP")
    box(acc, "royal", (0, 0, 0.1), (3.0, 44, 0.04))
    for y, r in ((-12, 4.6), (5, 3.4), (17, 5.2)):
        sigil(acc, y, r)
    ground_cover(acc, rng, ("grassF", "grassF", "goldDark"), ("ivoryL", "goldLeaf", "halo"), 130)
    for _ in range(150):  # golden feathers drifting down
        p = V(rng.uniform(-34, 34), rng.uniform(-18, 34), rng.uniform(2, 34))
        a = rng.uniform(0, math.tau)
        blade(acc, "goldLeaf" if rng.random() < 0.7 else "ivoryL", tuple(p), tuple(p + V(math.cos(a) * 0.7, 0, math.sin(a) * 0.4)), 0.12, 0.03)
    for _ in range(120):
        glow_orb(acc, "halo", V(rng.uniform(-28, 28), rng.uniform(-12, 44), rng.uniform(1.0, 22)), rng.uniform(0.05, 0.13))
    person(acc, 1.8, -17.0)


def beam_material(name, color, strength, alpha):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    mix.inputs["Fac"].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    for prop, value in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, prop, value)
        except (AttributeError, TypeError):
            pass
    return m


def add_beams():
    """soft shafts of light (preview of Roblox beams), then render again"""
    scn = bpy.data.scenes["CinderConceptH"]
    mat = beam_material("SN_Beam", (1.0, 0.85, 0.5), 1.15, 0.05)
    for i, (x, y, r0, r1, z0, z1, lean) in enumerate(((0, 62, 3.0, 5.0, 40, 130, 0), (-20, 15, 4.6, 1.2, 0, 90, -22), (21, 15, 4.6, 1.2, 0, 90, 22),
                                                      (0, 5, 3.4, 1.0, 0, 70, 8))):
        n = 14
        verts = [(x + math.cos(k * math.tau / n) * r0, y + math.sin(k * math.tau / n) * r0, z0) for k in range(n)]
        verts += [(x + lean + math.cos(k * math.tau / n) * r1, y + math.sin(k * math.tau / n) * r1, z1) for k in range(n)]
        faces = [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]
        me = bpy.data.meshes.new(f"SN_Shaft{i}")
        me.from_pydata(verts, [], faces)
        me.materials.append(mat)
        ob = bpy.data.objects.new(f"SN_Shaft{i}", me)
        ob.visible_shadow = False
        scn.collection.objects.link(ob)
    scn.render.resolution_x, scn.render.resolution_y = 1700, 1000
    bpy.ops.render.render(write_still=True)


vignette("H", scene_H, "5E9BE6", "A8A04E", (math.radians(50), 0, math.radians(-36)), (1.0, 0.88, 0.64), 2.3, (0, -56, 18.0),
         (0, 22, 29.0), lens=22, world=0.62, lamps=(((0, 36, 20), (1.0, 0.8, 0.4), 6000), ((0, 70, 30), (1.0, 0.8, 0.4), 12000)))
add_beams()
