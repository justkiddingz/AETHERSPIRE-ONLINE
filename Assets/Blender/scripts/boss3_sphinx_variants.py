"""
Aetherspire Online - Floor 3 boss: the user picked concept B (Sphinx Regent) "but make it cooler, give me options" (2026-12-11).
Three upgraded sphinx variants on the same sun-temple dais. New, stronger build for all three: long low lion body with heavy
forelegs in gold gauntlets, a heroic human torso rising from the chest, big three-layer feather wings (raised, ~10 m span),
armour plates along the spine, weapon in hand, a distinct crown per variant.
  B1  SUN WARLORD      - sandstone + heavy gold armour, ram horns, blazing sun disc crown, red war banners, lapis->gold wings, sun glaive
  B2  OBSIDIAN ECLIPSE - black basalt body with glowing gold cracks, ivory mask, ECLIPSE disc behind the head, black-gold wings, cobra tail
  B3  MIRAGE SPHINX    - sandstone body whose armour floats off it in pieces, FOUR turquoise-glass wings, floating sun orb between horns
Front = -Y, metres (x 2.85 = studs). Player-sized figure for scale.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss3_sphinx_variants.py", encoding="utf-8").read(), {})
Scene "Boss3Sphinx"; renders Boss3Rework/Boss3_B123.png + Boss3_B<n>.png + Boss3_B<n>_side.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B3C_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau

PAL.update({
    "x_ivory": hexc("F3EAD2"), "x_black": hexc("1E1C22"), "x_blackL": hexc("3A3640"), "x_crack": hexc("FFC24A"),
    "x_eclipse": hexc("FFF0B8"), "x_banner": hexc("B8402E"), "x_bannerD": hexc("7E2A20"), "x_glassT": hexc("6FE3D6"),
    "x_glassL": hexc("C8FFF6"),
})
GLOW.update({"x_crack", "x_eclipse", "x_glassL"})

VARIANTS = {
    "B1": dict(body="s_sand", bodyL="s_sandL", bodyD="s_sandD", armour="n_gold", trim="s_lapis", skin="s_sandL",
               wing=("s_lapisD", "s_lapis", "s_goldL"), eye="s_sun", wings=2),
    "B2": dict(body="x_black", bodyL="x_blackL", bodyD="x_black", armour="n_gold", trim="s_turq", skin="x_ivory",
               wing=("x_black", "x_blackL", "n_gold"), eye="x_crack", wings=2),
    # B2 + B1's lapis blue (user 2026-12-11 "B2 แต่เติมสีน้ำเงินเหมือน B1"): A = blue wings, B = black wings with blue inner layer
    "B2A": dict(body="x_black", bodyL="x_blackL", bodyD="x_black", armour="n_gold", trim="s_lapis", skin="x_ivory",
                wing=("s_lapis", "s_lapisD", "n_gold"), eye="x_crack", wings=2),
    "B2B": dict(body="x_black", bodyL="x_blackL", bodyD="x_black", armour="n_gold", trim="s_lapis", skin="x_ivory",
                wing=("x_black", "s_lapis", "n_gold"), eye="x_crack", wings=2),
    "B3": dict(body="s_sand", bodyL="s_sandL", bodyD="s_sandD", armour="n_gold", trim="s_turq", skin="s_sandL",
               wing=("s_turq", "x_glassT", "x_glassL"), eye="s_glass", wings=4),
}


def wing(acc, sx, base, cols, span=1.0, lift=0.0, back=0.0):
    """raised feather wing: a leading-edge arm + three layers of feathers fanning from 'down-out' to 'up-out'"""
    base = V(base)
    a1 = base + P(sx * 1.4, 0.5 + back, 1.2 + lift) * span
    a2 = base + P(sx * 3.0, 1.1 + back * 2, 2.6 + lift * 1.5) * span
    limb(acc, cols[1], [base, a1, a2], [0.09 * span, 0.07 * span, 0.03 * span], 5)
    n = 9
    for i in range(n):
        t = i / (n - 1)
        at = base.lerp(a1, min(1, t * 2)) if t < 0.5 else a1.lerp(a2, (t - 0.5) * 2)
        th = math.radians(-75 + 140 * t)
        d = V((sx * math.cos(th), 0.3 + back * 0.3, math.sin(th))).normalized()
        L = (1.5 + 2.9 * t) * span
        leaf(acc, cols[0], at + P(0, 0.06, 0), d, L, 0.42 * span, up=V((0, -1, 0)))                  # primaries
        leaf(acc, cols[2], at + d * L * 0.78 + P(0, 0.02, 0), d, L * 0.3, 0.3 * span, up=V((0, -1, 0)))  # bright tips
        leaf(acc, cols[1], at + P(0, -0.04, 0), d, L * 0.58, 0.38 * span, up=V((0, -1, 0)))          # coverts
        if i % 2 == 0:
            leaf(acc, cols[2], at + P(0, -0.08, 0), d, L * 0.28, 0.3 * span, up=V((0, -1, 0)))       # small scale feathers


def sphinx_body(acc, rng, v, tag):
    B, A = v["body"], v["armour"]
    # lion body: long, low, chest raised
    rock(acc, B, P(0, 0.7, 2.2), 1.45, (0.82, 1.7, 0.66), sub=2, jit=0.04, seed=2)
    rock(acc, B, P(0, -0.85, 2.75), 1.1, (1.0, 0.95, 0.95), sub=2, jit=0.04, seed=3)
    for sx in (-1, 1):
        rock(acc, B, P(sx * 0.75, 1.9, 2.15), 0.85, (0.8, 1.0, 1.0), sub=2, jit=0.04, seed=4)     # haunches
        # forelegs: heavy, gold gauntlets, basalt claws
        fl = [P(sx * 0.85, -1.1, 2.6), P(sx * 1.05, -1.55, 1.3), P(sx * 1.0, -1.95, 0.28)]
        limb(acc, B, fl, [0.55, 0.42, 0.32], 7)
        for k, t in enumerate((0.55, 0.85)):
            ring(acc, A, fl[1].lerp(fl[2], t), 0.36 - k * 0.03, 0.07, 12, 0.25)
        plate(acc, A, [fl[0] + P(sx * 0.45, -0.3, 0.3), fl[0] + P(sx * 0.6, 0.3, 0.2), fl[1] + P(sx * 0.45, 0.1, 0.1), fl[1] + P(sx * 0.42, -0.35, 0.2)], 0.1)
        claw(acc, fl[2] + P(0, -0.3, 0.02), P(0, -1, 0), 4, "s_basalt", 0.42, 0.24)
        # hind legs folded, ready to pounce
        hl = [P(sx * 0.95, 1.9, 2.1), P(sx * 1.25, 2.6, 1.15), P(sx * 1.15, 2.2, 0.55), P(sx * 1.15, 1.75, 0.22)]
        limb(acc, B, hl, [0.55, 0.38, 0.28, 0.26], 7)
        ring(acc, A, hl[2], 0.3, 0.06, 10, 0.0)
        claw(acc, hl[3] + P(0, -0.3, 0.0), P(0, -1, 0), 3, "s_basalt", 0.35, 0.22)
    # armour: gold plates down the spine + barding over the shoulders, lapis/turquoise trim
    for k in range(6):
        y = -0.4 + k * 0.55
        z = 3.0 - k * 0.07
        plate(acc, A if k % 2 == 0 else v["trim"], [P(-0.5, y - 0.22, z), P(0.5, y - 0.22, z), P(0.42, y + 0.25, z - 0.05), P(-0.42, y + 0.25, z - 0.05)], 0.08)
        spike(acc, A, P(0, y, z + 0.04), P(0, y + 0.3, z + 0.45 - k * 0.04), 0.1, 4)
    for sx in (-1, 1):
        plate(acc, A, [P(sx * 0.95, -1.5, 3.1), P(sx * 1.1, -0.2, 3.0), P(sx * 1.15, -0.1, 2.3), P(sx * 1.05, -1.6, 2.35)], 0.1)
        for k in range(3):
            limb(acc, v["trim"], [P(sx * 1.12, -1.5 + k * 0.45, 2.45), P(sx * 1.12, -1.5 + k * 0.45, 2.95)], [0.04, 0.04], 4)


def sphinx_upper(acc, rng, v, tag):
    A, S = v["armour"], v["skin"]
    # human torso rising from the chest
    Wst = P(0, -1.45, 3.35)
    T = P(0, -1.6, 4.1)
    rock(acc, S, T, 0.7, (1.2, 0.78, 1.05), sub=2, jit=0.03, seed=5)
    rock(acc, S, Wst, 0.6, (1.1, 0.8, 0.6), seed=6)
    for k in range(3):
        ring(acc, (A, v["trim"], A)[k], T + P(0, -0.05, 0.6 - k * 0.14), 0.85 - k * 0.09, 0.07, 22, math.pi / 2 - 0.3)
    rock(acc, v["eye"] if tag != "B1" else "s_sun", T + P(0, -0.72, 0.05), 0.17, seed=1, jit=0.0)
    for sx in (-1, 1):                                                                             # spiked pauldrons
        Pd = T + P(sx * 0.95, 0, 0.5)
        rock(acc, A, Pd, 0.4, (1.15, 1.0, 0.75), sub=1, jit=0.03, seed=7)
        for k in range(3):
            spike(acc, A, Pd + P(sx * 0.15, -0.1 + k * 0.12, 0.2), Pd + P(sx * 0.6, -0.1 + k * 0.15, 0.75 - k * 0.15), 0.07, 4)
    # head + mask + nemes
    H = T + P(0, -0.12, 1.3)
    rock(acc, S, H, 0.4, (0.95, 0.9, 1.12), sub=2, jit=0.02, seed=8)
    nemes(acc, H, 1.08)
    box(acc, v["eye"], (H[0] - 0.15, H[1] - 0.37, H[2] + 0.06), (0.15, 0.04, 0.05))
    box(acc, v["eye"], (H[0] + 0.15, H[1] - 0.37, H[2] + 0.06), (0.15, 0.04, 0.05))
    limb(acc, "s_lapisD" if (tag != "B2" or v["trim"] == "s_lapis") else A, [H + P(0, -0.33, -0.35), H + P(0, -0.37, -0.8)], [0.07, 0.04], 5)
    return T, H


def crown_B1(acc, H):
    for sx in (-1, 1):                                                                             # ram horns curling out
        pts = [H + P(sx * 0.35, 0.05, 0.35)]
        for i in range(1, 9):
            a = i * 0.75
            pts.append(H + P(sx * (0.45 + 0.08 * i), 0.1 + math.sin(a) * 0.35, 0.4 + math.cos(a) * 0.35 - 0.04 * i))
        limb(acc, "s_sandL", pts, [0.16 - i * 0.016 for i in range(9)], 5)
        for i in (2, 5):
            ring(acc, "n_gold", pts[i], 0.15 - i * 0.012, 0.03, 8, 0.6)
    sun_disc(acc, H + P(0, 0.25, 1.35), 0.75, rays=18)
    for k in range(5):
        spike(acc, "n_gold", H + P(-0.3 + k * 0.15, 0.0, 0.6), H + P(-0.4 + k * 0.2, 0.05, 1.0 - abs(k - 2) * 0.12), 0.05, 4)


def crown_B2(acc, H):
    # eclipse: black disc with a glowing corona ring and long thin rays behind the head
    c = H + P(0, 0.6, 0.6)
    pts = [c + V((math.cos(i * TAU / 20) * 1.15, 0, math.sin(i * TAU / 20) * 1.15)) for i in range(20)]
    plate(acc, "x_black", pts, 0.1)
    ring(acc, "x_eclipse", c + P(0, -0.06, 0), 1.2, 0.07, 32, 0.0)
    ring(acc, "x_crack", c + P(0, -0.04, 0), 1.45, 0.03, 32, 0.0)
    for k in range(16):
        a = k * TAU / 16
        L = 2.0 if k % 2 == 0 else 1.65
        spike(acc, "x_crack", c + V((math.cos(a) * 1.5, 0.02, math.sin(a) * 1.5)), c + V((math.cos(a) * L, 0.02, math.sin(a) * L)), 0.04, 4)
    spike(acc, "n_gold", H + P(0, -0.45, 0.55), H + P(0, -0.58, 0.9), 0.08, 4)                     # uraeus


def crown_B3(acc, H, rng):
    for sx in (-1, 1):                                                                             # lyre horns
        limb(acc, "n_gold", [H + P(sx * 0.3, 0.05, 0.4), H + P(sx * 0.75, 0.1, 0.9), H + P(sx * 0.65, 0.1, 1.5), H + P(sx * 0.35, 0.05, 1.8)], [0.09, 0.08, 0.06, 0.02], 5)
    rock(acc, "s_sun", H + P(0, 0.05, 1.3), 0.38, seed=2, jit=0.0)                                 # floating sun orb
    ring(acc, "s_sunW", H + P(0, 0.05, 1.3), 0.6, 0.03, 24, 0.3)
    ring(acc, "s_sunW", H + P(0, 0.05, 1.3), 0.68, 0.025, 24, 1.3)
    for k in range(6):
        a = k * TAU / 6
        shard(acc, rng, H + P(math.cos(a) * 0.95, 0.05 + math.sin(a) * 0.3, 1.3 + math.sin(a) * 0.4), 0.11)


def weapon_glaive(acc, T, col="n_gold", edge="s_sun", tag="B1"):
    sh = T + P(0.95, 0, 0.35)
    limb(acc, "s_sandL" if tag != "B2" else "x_ivory", [sh, sh + P(0.35, -0.45, -0.55), sh + P(0.5, -0.9, -0.2)], [0.2, 0.16, 0.13], 6)
    g = sh + P(0.55, -0.95, -0.2)
    limb(acc, "s_basalt", [g + P(0, 0.2, -2.8), g + P(0, -0.2, 2.2)], [0.07, 0.07], 6)
    for k in range(3):
        ring(acc, col, g + P(0, 0, -0.6 + k * 0.7), 0.1, 0.035, 8, math.pi / 2)
    top = g + P(0, -0.2, 2.2)
    blade(acc, col, edge, top, top + P(0, -0.15, 1.3), 0.36, 0.08)                                 # spear tip
    blade(acc, col, edge, top + P(0, 0, -0.1), top + P(0.0, -0.95, 0.55), 0.55, 0.08, side=V((0, 0, 1)))  # crescent axe blade
    sl = T + P(-0.95, 0, 0.35)
    limb(acc, "s_sandL" if tag != "B2" else "x_ivory", [sl, sl + P(-0.5, -0.3, 0.3), sl + P(-0.65, -0.6, 0.85)], [0.2, 0.16, 0.13], 6)
    return sl + P(-0.7, -0.75, 1.15)


def tail(acc, v, tag, rng):
    pts = [P(0, 2.5, 2.2), P(0.4, 3.5, 2.6), P(1.0, 4.1, 3.4), P(1.2, 3.9, 4.3), P(0.9, 3.5, 4.8)]
    limb(acc, v["body"], pts, [0.24, 0.19, 0.14, 0.1, 0.06], 6)
    for i in (1, 2, 3):
        ring(acc, v["armour"], pts[i], [0.24, 0.19, 0.14, 0.1][i] + 0.02, 0.04, 8, 0.4)
    e = pts[-1]
    if tag == "B1":
        blade(acc, "n_gold", "s_sun", e, e + P(-0.3, -0.5, 1.0), 0.45, 0.08)
    elif tag == "B2":
        rock(acc, "n_gold", e + P(-0.05, -0.25, 0.15), 0.22, (0.8, 1.4, 0.6), seed=3)               # cobra head
        plate(acc, "n_gold", [e + P(-0.35, 0.05, -0.1), e + P(-0.4, 0.05, 0.45), e + P(0, 0.05, 0.6), e + P(0.4, 0.05, 0.45), e + P(0.35, 0.05, -0.1)], 0.06)
        eyes(acc, e + P(-0.05, -0.5, 0.2), 0.08, 0.04, "x_crack")
    else:
        shard(acc, rng, e + P(0, 0, 0.45), 0.3, "x_glassL")


def sphinx_variant(acc, rng, full):
    v = VARIANTS[full]
    tag = full[:2]
    sphinx_body(acc, rng, v, tag)
    T, H = sphinx_upper(acc, rng, v, tag)
    hand = weapon_glaive(acc, T, tag=tag, edge=("s_sun", "x_crack", "s_glass")[int(tag[1]) - 1])
    tail(acc, v, tag, rng)
    # wings
    for sx in (-1, 1):
        wing(acc, sx, P(sx * 0.7, 0.2, 3.2), v["wing"], span=1.15, lift=0.1, back=0.25)
        if v["wings"] == 4:
            wing(acc, sx, P(sx * 0.6, 0.4, 2.9), (v["wing"][1], v["wing"][0], v["wing"][2]), span=0.8, lift=-0.9, back=0.4)
    if tag == "B1":
        crown_B1(acc, H)
        rock(acc, "s_sun", hand, 0.2, seed=1, jit=0.0)
        for sx in (-1, 1):                                                                         # red war banners from the barding
            plate(acc, "x_banner", [P(sx * 1.17, -1.3, 2.35), P(sx * 1.17, -0.5, 2.35), P(sx * 1.2, -0.55, 1.2), P(sx * 1.2, -0.9, 1.0), P(sx * 1.2, -1.25, 1.2)], 0.05)
            sun_disc(acc, P(sx * 1.25, -0.9, 1.85), 0.18, rays=8)
        plate(acc, "x_banner", [T + P(-0.45, -0.7, -0.45), T + P(0.45, -0.7, -0.45), T + P(0.35, -1.0, -1.6), T + P(0, -1.05, -1.8), T + P(-0.35, -1.0, -1.6)], 0.05)
    elif tag == "B2":
        crown_B2(acc, H)
        if v["trim"] == "s_lapis":                                                                 # blue ring inside the corona
            ring(acc, "s_lapis", H + P(0, 0.52, 0.6), 1.02, 0.08, 32, 0.0)
            for sx in (-1, 1):
                for k, t in enumerate((0.3, 0.7)):
                    ring(acc, "s_lapis", P(sx * 1.02, -1.75 + t * 0.4, 1.0 - t * 0.6), 0.36, 0.05, 12, 0.25)
        rock(acc, "x_crack", hand, 0.2, seed=1, jit=0.0)
        ring(acc, "x_eclipse", hand, 0.36, 0.025, 20, 0.5)
        # glowing gold cracks over the black body (kintsugi)
        for k in range(14):
            y = rng.uniform(-1.6, 2.4)
            sx = rng.choice((-1, 1))
            z = rng.uniform(1.4, 2.9)
            p0 = P(sx * (0.95 + rng.uniform(0, 0.25)), y, z)
            crack(acc, [p0, p0 + P(sx * 0.05, rng.uniform(-0.4, 0.4), rng.uniform(-0.45, 0.45)), p0 + P(sx * 0.08, rng.uniform(-0.6, 0.6), rng.uniform(-0.7, 0.7))], 0.035, "x_crack")
        for sx in (-1, 1):
            crack(acc, [T + P(sx * 0.2, -0.75, 0.4), T + P(sx * 0.55, -0.68, 0.0), T + P(sx * 0.4, -0.7, -0.5)], 0.03, "x_crack")
    else:
        crown_B3(acc, H, rng)
        rock(acc, "s_glass", hand, 0.2, seed=1, jit=0.0)
        # armour pieces floating just off the body
        for k in range(10):
            y = -1.6 + k * 0.45
            sx = (-1, 1)[k % 2]
            rock(acc, ("n_gold", "s_turq")[k % 2], P(sx * rng.uniform(1.4, 1.8), y, rng.uniform(2.4, 3.6)), rng.uniform(0.15, 0.28), (1.4, 1.0, 0.5), sub=1, jit=0.1, seed=30 + k)
        for k in range(8):
            a = rng.uniform(0, TAU)
            shard(acc, rng, P(math.cos(a) * 2.6, 0.5 + math.sin(a) * 2.6, rng.uniform(1.0, 4.5)), 0.15)


# ---------------------------------------------------------------- scene
TAGS = tuple(globals().get("B3S_TAGS") or ("B1", "B2", "B3"))
STEPX = 17.0


def build():
    scn = bpy.data.scenes.get("Boss3Sphinx") or bpy.data.scenes.new("Boss3Sphinx")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, tag in enumerate(TAGS):
        rng = random.Random(47)
        acc = Acc("b3s" + tag)
        dais3(acc, random.Random(43))
        sphinx_variant(acc, rng, tag)
        hero(acc, -3.9, -3.6)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B3S{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B3S{tag}_{col}", me)
            ob.location.x = i * STEPX
            scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B3C_World") or bpy.data.worlds.new("B3C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.62, 0.52, 0.42, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.4, (1.0, 0.94, 0.84), (52, 0, -38)), ("rim", 3.8, (1.0, 0.8, 0.55), (68, 0, 145)),
                                      ("fill", 2.0, (0.75, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B3S_" + name, bpy.data.lights.new("B3S_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B3S_Cam", bpy.data.cameras.new("B3S_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run():
    scn, cam = build()
    scn.render.resolution_x, scn.render.resolution_y = 1100, 1100
    for i, tag in enumerate(TAGS):
        for ob in scn.objects:
            if ob.name.startswith("B3S") and ob.type == "MESH":
                ob.hide_render = not ob.name.startswith("B3S" + tag + "_")
        aim(cam, V((i * STEPX, -0.3, 3.4)), V((-8.0, -19.0, 4.0)), 50)
        scn.render.filepath = os.path.join(OUT3, f"Boss3_{tag}.png")
        bpy.ops.render.render(write_still=True)
        aim(cam, V((i * STEPX, 0.3, 3.2)), V((20.0, -3.0, 3.5)), 50)
        scn.render.filepath = os.path.join(OUT3, f"Boss3_{tag}_side.png")
        bpy.ops.render.render(write_still=True)
    for ob in scn.objects:
        ob.hide_render = False
    print("rendered sphinx variants")


if not globals().get("B3S_HELPERS_ONLY"):
    run()
