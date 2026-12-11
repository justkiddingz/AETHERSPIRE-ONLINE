"""
Aetherspire Online - Floor 4 boss: LUNAR IDOL picked from round 2 (boss4_concepts2.py B). User 2026-12-11: "B ลองปรับให้เท่กว่านี้สัก 3 แบบ".
Cooler = more menace: an ANGULAR faceted mask (not a round blob) with an angry brow and slanted eye slits, clawed gauntlet hands,
a stronger backdrop shape, dark vs light contrast.
  B1 ECLIPSE IDOL     - mask split half moon-silver / half night-navy with a glowing seam, crescent horns, an eclipse disc behind
                        with a corona of ice blades, navy gauntlets with ice claws
  B2 SHATTERED MOON   - the mask broken into floating fragments round a glowing core face, a floating shard crown, two big + two
                        small hands, chains of light binding the hands to the mask
  B3 MOON QUEEN IDOL  - tall fan of stacked crescents + silver spike crown, a long navy veil flowing to the ground, long elegant hands
                        with very long ice claws, a floating crescent scythe
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss4_idol_variants.py", encoding="utf-8").read(), {})
Scene "Boss4Idols"; renders Boss4Rework/Idol_<B1|B2|B3>.png
"""
import bpy, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B4V_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_concepts2.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau


def outline(c, w, h, y=0.0, chin=0.62):
    """angular mask outline (XZ plane, faces -Y): wide brow, sharp cheekbones, pointed chin"""
    half = [(0.0, 0.52), (0.3, 0.5), (0.5, 0.36), (0.56, 0.08), (0.46, -0.18), (0.3, -0.42), (0.1, -0.58), (0.0, -chin)]
    pts = [V(c) + P(x * w, y, z * h) for x, z in half] + [V(c) + P(-x * w, y, z * h) for x, z in reversed(half[1:-1])]
    return pts


def mask(acc, c, w, h, col="f_silver", back="f_silverD", eye="f_glowW", split=None):
    c = V(c)
    plate(acc, back, outline(c + P(0, 0.25, 0), w * 1.08, h * 1.06), 0.35)
    if split:                                                               # two halves in different colours with a seam
        o = outline(c, w, h)
        n = len(o)
        right = o[:8]
        left = [o[0]] + o[8:] + [o[7]]
        plate(acc, split[0], [c + P(0, 0, 0.52 * h)] + right[1:] + [c + P(0, 0, -0.62 * h)], 0.22)
        plate(acc, split[1], [c + P(0, 0, -0.62 * h)] + left[1:-1] + [c + P(0, 0, 0.52 * h)], 0.22)
        limb(acc, "f_glow", [c + P(0, -0.13, 0.52 * h), c + P(0.05, -0.14, 0.1 * h), c + P(-0.04, -0.14, -0.25 * h), c + P(0, -0.13, -0.62 * h)],
             [0.04, 0.05, 0.05, 0.03], 4)
    else:
        plate(acc, col, outline(c, w, h), 0.22)
    limb(acc, back, [c + P(0, -0.13, 0.15 * h), c + P(0, -0.2, -0.1 * h), c + P(0, -0.14, -0.28 * h)], [0.05, 0.08, 0.04], 4)   # nose ridge
    for sx in (-1, 1):
        # angry brow: a thick plate slanting down to the centre
        plate(acc, back, [c + P(sx * 0.06 * w, -0.16, 0.12 * h), c + P(sx * 0.5 * w, -0.16, 0.34 * h), c + P(sx * 0.52 * w, -0.16, 0.24 * h),
                          c + P(sx * 0.08 * w, -0.16, 0.02 * h)], 0.12)
        # slanted eye slits (inner low, outer high)
        plate(acc, "f_void", [c + P(sx * 0.12 * w, -0.17, 0.0), c + P(sx * 0.44 * w, -0.17, 0.14 * h), c + P(sx * 0.42 * w, -0.17, 0.06 * h),
                              c + P(sx * 0.14 * w, -0.17, -0.06 * h)], 0.05)
        plate(acc, eye, [c + P(sx * 0.17 * w, -0.2, -0.01 * h), c + P(sx * 0.39 * w, -0.2, 0.1 * h), c + P(sx * 0.38 * w, -0.2, 0.07 * h),
                         c + P(sx * 0.18 * w, -0.2, -0.04 * h)], 0.03)
        # cheek cuts
        limb(acc, back, [c + P(sx * 0.3 * w, -0.13, -0.15 * h), c + P(sx * 0.22 * w, -0.13, -0.38 * h)], [0.03, 0.02], 4)
    plate(acc, "f_void", [c + P(-0.18 * w, -0.15, -0.4 * h), c + P(0.18 * w, -0.15, -0.4 * h), c + P(0.1 * w, -0.15, -0.46 * h), c + P(-0.1 * w, -0.15, -0.46 * h)], 0.04)
    box(acc, "f_glow", tuple(c + P(0, -0.18, -0.43 * h)), (0.26 * w, 0.02, 0.03 * h))


def clawhand(acc, palm, s=1.0, col="f_navyL", claw="f_iceL", up=V((0, 0, 1)), face=V((0, -1, 0)), L=1.0):
    palm, up, face = V(palm), V(up).normalized(), V(face).normalized()
    side = up.cross(face).normalized()
    rock(acc, col, palm, 0.5 * s, (1.0, 0.5, 1.05), sub=1, jit=0.04, seed=3)
    ring(acc, "f_silver", palm - up * 0.55 * s, 0.42 * s, 0.07 * s, 12, math.pi / 2)            # gauntlet cuff
    for k in range(3):
        spike(acc, claw, palm - up * 0.55 * s + side * (k - 1) * 0.3 * s, palm - up * 0.8 * s + side * (k - 1) * 0.45 * s + face * 0.25 * s, 0.08 * s, 4)
    for i in range(4):
        u = (i - 1.5) / 1.5
        b = palm + up * 0.45 * s + side * u * 0.34 * s
        m = b + up * 0.42 * s + side * u * 0.1 * s
        e = m + up * 0.3 * s - face * 0.22 * s
        limb(acc, col, [b, m, e], [0.12 * s, 0.1 * s, 0.08 * s], 5)
        rock(acc, "f_silver", m, 0.1 * s, seed=i)
        spike(acc, claw, e, e + (up * 0.4 - face * 0.6).normalized() * 0.6 * s * L, 0.08 * s, 4)
    t0 = palm + side * 0.45 * s
    limb(acc, col, [t0, t0 + side * 0.3 * s + up * 0.25 * s - face * 0.2 * s], [0.12 * s, 0.09 * s], 5)
    spike(acc, claw, t0 + side * 0.3 * s + up * 0.25 * s - face * 0.2 * s, t0 + side * 0.4 * s + up * 0.5 * s - face * 0.6 * s, 0.07 * s, 4)
    ring(acc, "f_rune", palm - face * 0.27 * s, 0.3 * s, 0.03, 16, 0.0)


# ---------------------------------------------------------------- B1 ECLIPSE IDOL
def eclipse(acc, rng):
    E = P(0, 1.0, 4.4)
    spun = [(0.0, 0.0)]
    for k in range(3):                                                      # eclipse disc = stacked dark rings + glowing rim
        ring(acc, "f_navy", E, 2.25 - k * 0.45, 0.24, 40, 0.0)
    rock(acc, "f_navy", E + P(0, 0.05, 0), 1.2, (1.0, 0.12, 1.0), seed=1, jit=0.0)
    ring(acc, "f_glowW", E + P(0, -0.05, 0), 2.55, 0.06, 48, 0.0)
    crescent(acc, "f_glow", E + P(0, -0.06, 0), 2.6, 0.32, a0=0.55, a1=0.95, depth=0.05)
    for k in range(18):                                                     # corona of ice blades
        a = k * TAU / 18
        d = P(math.cos(a), 0, math.sin(a))
        Lb = 1.3 if k % 2 == 0 else 0.75
        blade(acc, "f_iceL", "f_glow", E + d * 2.6, E + d * (2.6 + Lb), 0.22, 0.05, side=V((0, 1, 0)))
    M = P(0, -0.2, 4.3)
    mask(acc, M, 2.3, 2.8, split=("f_moon", "f_navyL"))
    for sx in (-1, 1):                                                      # crescent horns from the temples
        crescent(acc, ("f_moon", "f_navyL")[sx < 0], M + P(sx * 1.55, -0.05, 1.05), 0.95, 0.32, a0=0.0 if sx > 0 else 0.25,
                 a1=0.4 if sx > 0 else 0.65, depth=0.15)
    rock(acc, "f_glowW", M + P(0, -0.2, 1.55), 0.17, (0.8, 0.5, 1.5), seed=2, jit=0.0)
    clawhand(acc, P(-2.7, -0.9, 2.2), 1.15, up=V((0.3, 0, 1)))
    clawhand(acc, P(2.8, -1.2, 3.4), 1.15, up=V((-0.4, -0.3, 1)))
    for k in range(10):
        a = rng.uniform(0, TAU)
        rock(acc, "f_navyL", P(math.cos(a) * 2.4, 0.3 + math.sin(a) * 1.0, rng.uniform(1.2, 6.5)), rng.uniform(0.12, 0.26), sub=1, jit=0.2, seed=k)


# ---------------------------------------------------------------- B2 SHATTERED MOON
def shattered(acc, rng):
    M = P(0, -0.2, 4.3)
    rock(acc, "f_navy", M + P(0, 0.35, 0), 1.15, (1.0, 0.4, 1.2), sub=2, jit=0.0, seed=1)
    rock(acc, "f_glow", M + P(0, 0.2, -0.1), 0.6, (1.0, 0.5, 1.2), sub=2, jit=0.0, seed=1)      # the light inside the mask
    rock(acc, "f_glowW", M + P(0, 0.05, 0.1), 0.45, (1, 0.5, 1.2), sub=1, jit=0.0, seed=2)
    # the mask built as a full mask, then each region pushed outward as a separate fragment
    o = outline(M, 2.3, 2.8)
    frags = [(0, 1, 2, 13, 14), (2, 3, 4), (4, 5, 6), (6, 7, 8), (8, 9, 10), (10, 11, 12), (12, 13, 1)]
    for i, idx in enumerate(frags):
        pts = [M] + [o[j % len(o)] for j in idx]
        cen = sum(pts, V((0, 0, 0))) / len(pts)
        push = (cen - M) * 0.28 + P(0, -0.1 * (i % 2), 0)
        plate(acc, ("f_silver", "f_navyL")[i % 2], [p + push for p in pts], 0.24)
        crack(acc, [p + push + P(0, -0.13, 0) for p in pts[1:]], 0.03, "f_glow")
        plate(acc, "f_silverD", [p + push + P(0, 0.22, 0) for p in pts], 0.12)
    for sx in (-1, 1):                                                      # angry eye light on the core face
        plate(acc, "f_void", [M + P(sx * 0.2, -0.45, 0.05), M + P(sx * 1.05, -0.45, 0.45), M + P(sx * 1.0, -0.45, 0.15), M + P(sx * 0.25, -0.45, -0.2)], 0.05)
        plate(acc, "f_glowW", [M + P(sx * 0.3, -0.5, 0.0), M + P(sx * 0.95, -0.5, 0.33), M + P(sx * 0.9, -0.5, 0.2), M + P(sx * 0.32, -0.5, -0.1)], 0.04)
    C = M + P(0, 0.1, 2.25)                                                 # floating shard crown
    for k in range(9):
        a = math.pi * (0.1 + 0.8 * k / 8)
        h = 0.9 + 0.8 * math.sin(math.pi * k / 8)
        crystal(acc, C + P(-math.cos(a) * 1.3, 0, math.sin(a) * 0.3), h, 0.16, ("f_iceL", "f_glow")[k == 4], lean=(-math.cos(a) * 0.5, 0))
    ring(acc, "f_glow", C, 1.35, 0.03, 30, math.pi / 2)
    hands = [(P(-2.8, -0.9, 2.2), 1.2, V((0.3, 0, 1))), (P(2.9, -1.1, 3.0), 1.2, V((-0.3, -0.2, 1))),
             (P(-2.3, -0.2, 6.0), 0.7, V((0.5, 0, 0.8))), (P(2.3, -0.2, 6.1), 0.7, V((-0.5, 0, 0.8)))]
    for i, (p, s, up) in enumerate(hands):
        clawhand(acc, p, s, col=("f_silverD", "f_silverD", "f_navyL", "f_navyL")[i], up=up)
        a, b = p - V(up).normalized() * 0.6 * s, M + (p - M).normalized() * 1.2
        pts = [a.lerp(b, t) + P(0, 0, -0.25 * math.sin(math.pi * t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        for j in range(len(pts) - 1):                                       # chains of light
            ring(acc, "f_glow", pts[j].lerp(pts[j + 1], 0.5), 0.1, 0.025, 8, 0.6 if j % 2 else 2.2)
    for k in range(14):
        a = rng.uniform(0, TAU)
        rock(acc, ("f_moon", "f_silver")[k % 2], M + P(math.cos(a) * rng.uniform(1.6, 2.6), rng.uniform(-0.3, 0.6), math.sin(a) * rng.uniform(1.6, 2.4)),
             rng.uniform(0.08, 0.2), (1, 0.4, 1), sub=1, jit=0.25, seed=k)


# ---------------------------------------------------------------- B3 MOON QUEEN IDOL
def queen(acc, rng):
    M = P(0, -0.2, 4.4)
    for k, (r, a0, a1, col) in enumerate(((3.1, 0.05, 0.45, "f_moon"), (2.6, 0.1, 0.4, "f_iceD"), (2.1, 0.13, 0.37, "f_navyL"))):
        crescent(acc, col, M + P(0, 1.0 - k * 0.15, -0.6), r, 0.45, a0=a0, a1=a1, depth=0.12)
    for k in range(7):                                                      # silver spike crown fanning above the mask
        a = math.pi * (0.2 + 0.6 * k / 6)
        h = 1.0 + 1.0 * math.sin(math.pi * k / 6)
        base = M + P(-math.cos(a) * 0.95, 0.15, 1.25 + math.sin(a) * 0.25)
        spike(acc, "f_silver", base, base + P(-math.cos(a) * h * 0.55, 0.0, h), 0.13, 4)
        rock(acc, "f_glow", base + P(-math.cos(a) * h * 0.3, -0.05, h * 0.55), 0.06, seed=k, jit=0.0)
    # long navy veil from behind the mask down to the ground
    for k in range(9):                                                      # veil = ragged strips fanning down, pointed ends
        u = (k - 4) / 4
        top = M + P(u * 1.0, 0.4 + abs(u) * 0.2, 0.9)
        bot = M + P(u * 2.3, 0.7 + abs(u) * 0.5, -3.6 + abs(u) * 0.9 - (k % 2) * 0.5)
        w = 0.32
        plate(acc, ("f_navy", "f_navyL")[k % 2], [top + P(-w, 0, 0), top + P(w, 0, 0), bot + P(w * 0.8, 0, 0.5), bot, bot + P(-w * 0.8, 0, 0.5)], 0.04)
        rock(acc, "f_glow", bot + P(0, -0.04, 0.15), 0.05, seed=k, jit=0.0)
    mask(acc, M, 2.0, 2.7, col="f_moon")
    limb(acc, "f_glow", [M + P(-0.5, -0.19, 0.95), M + P(0, -0.2, 1.1), M + P(0.5, -0.19, 0.95)], [0.03, 0.03, 0.03], 4)   # brow circlet
    rock(acc, "f_glowW", M + P(0, -0.22, 1.1), 0.12, (0.8, 0.5, 1.4), seed=2, jit=0.0)
    clawhand(acc, P(-2.5, -0.9, 2.6), 1.0, col="f_silver", up=V((0.2, -0.1, 1)), L=1.8)
    clawhand(acc, P(2.6, -1.0, 3.2), 1.0, col="f_silver", up=V((-0.3, -0.2, 1)), L=1.8)
    S = P(2.9, -1.3, 2.0)                                                   # floating crescent scythe beside the right hand
    limb(acc, "f_navyL", [S + P(0.1, 0.1, -1.9), S + P(-0.1, -0.1, 2.2)], [0.06, 0.06], 6)
    crescent(acc, "f_iceL", S + P(-0.75, -0.1, 2.0), 1.2, 0.4, a0=0.02, a1=0.33, depth=0.08)
    limb(acc, "f_glow", [S + P(-0.1, -0.15, 2.0), S + P(-0.1, -0.15, 2.3)], [0.05, 0.05], 4)
    for k in range(8):
        a = rng.uniform(0, TAU)
        rock(acc, "f_iceL", P(math.cos(a) * 2.6, 0.3 + math.sin(a) * 1.2, rng.uniform(1.5, 6.5)), 0.12, (0.5, 0.5, 1.6), sub=1, jit=0.2, seed=k)


IDOLS = (("B1", eclipse), ("B2", shattered), ("B3", queen))
STEPI = 18.0


def run3():
    scn = bpy.data.scenes.get("Boss4Idols") or bpy.data.scenes.new("Boss4Idols")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(IDOLS):
        rng = random.Random(83)
        acc = Acc("b4i" + tag)
        dais4(acc, rng)
        fn(acc, rng)
        hero(acc, -3.9, -3.4)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B4I{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B4I{tag}_{col}", me)
            ob.location.x = i * STEPI
            scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B4C_World") or bpy.data.worlds.new("B4C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.3, 0.36, 0.48, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (0.95, 0.97, 1.0), (52, 0, -38)), ("rim", 4.0, (0.6, 0.85, 1.0), (68, 0, 145)),
                                      ("fill", 1.6, (0.8, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B4I_" + name, bpy.data.lights.new("B4I_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B4I_Cam", bpy.data.cameras.new("B4I_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
    for i, (tag, _) in enumerate(IDOLS):
        aim(cam, V((i * STEPI, -0.3, 3.6)), V((-5.0, -17.5, 3.2)), 44)
        scn.render.filepath = os.path.join(OUT4, f"Idol_{tag}.png")
        bpy.ops.render.render(write_still=True)
    print("rendered idols")


if not globals().get("B4I_HELPERS_ONLY"):
    run3()
