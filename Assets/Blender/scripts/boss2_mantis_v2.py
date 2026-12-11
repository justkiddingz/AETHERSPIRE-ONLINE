"""
Aetherspire Online - Floor 2 boss, round 2: the user liked E "Reed Mantis Empress" (2026-12-11: "E น่าสนใจนะแต่เติมรายละเอียดเพิ่มความเท่ๆ
หน่อยให้ฉันดูสัก 3 แบบ"). The body was rebuilt with more detail (armoured abdomen segments, long prothorax, raised raptorial arms in a
battle stance, jointed legs, veined wings, bigger: ~6.5 m tall) and dressed three ways:
  E1  LOTUS BLADE EMPRESS - jade + gold armour, glowing lotus scythes, lotus crown + halo, folded veined wings, silk ribbons
  E2  BONE REAPER         - dark marsh body under bone-white armour plates (the arena's bone cage), serrated bone scythes with
                            cyan edges, moss + hanging vines, violet spore eyes, back spines
  E3  MIST WING QUEEN     - pale glassy body, FOUR wings spread wide with glowing veins, lotus-pink accents, rune rings round the
                            scythes, floating mist orbs
Front = -Y, metres (x 2.85 = studs). Run: exec(open(r"<repo>/Assets/Blender/scripts/boss2_mantis_v2.py", encoding="utf-8").read(), {})
Scene "Boss2Mantis"; renders Boss2Rework/Boss2_E123.png + Boss2_E1..E3.png + Boss2_E123_closeups.png
"""
import bpy, bmesh, math, os, random, array
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B2C_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector

PAL.update({"e_jade": hexc("2F9C7E"), "e_jadeD": hexc("17594A"), "e_dark": hexc("15302E"), "e_darkL": hexc("24504A"),
            "e_pale": hexc("BFEDE0"), "e_paleD": hexc("7FC7B4"), "e_silk": hexc("E9F7F0"), "e_wingP": hexc("FFD0E2"),
            "e_vine": hexc("4F7A3A")})


def vec(t):
    return V(t)


# ---------------------------------------------------------------- the body (shared), S = dict of colour roles
def abdomen(acc, S, rng, back_spines=False):
    segs = []
    for i in range(7):
        t = i / 6
        c = P(0, 0.9 + t * 4.6, 2.75 - t * 1.55 + math.sin(t * math.pi) * 0.25)
        r = 1.3 - t * 0.72
        rock(acc, S["body"], c, r, (0.95, 0.62, 0.78), sub=2, jit=0.03, seed=20 + i)
        rock(acc, S["plate"], c + P(0, -0.05, r * 0.42), r * 0.86, (1.0, 0.5, 0.42), sub=1, jit=0.02, seed=30 + i)   # dorsal plate
        ring(acc, S["trim"], c + P(0, -r * 0.3, 0), r * 0.98, 0.05, 14, 1.25)
        if back_spines:
            spike(acc, S["spine"], c + P(0, 0, r * 0.62), c + P(0, 0.35, r * 0.62 + 0.55 - t * 0.3), 0.12, 5)
        segs.append((c, r))
    spike(acc, S["plate"], segs[-1][0] + P(0, 0.2, 0), segs[-1][0] + P(0, 0.9, -0.2), 0.18, 6)      # tip
    return segs


def thorax(acc, S):
    T = [P(0, 0.75, 2.85), P(0, 0.0, 3.4), P(0, -0.55, 4.3), P(0, -0.9, 5.1)]
    limb(acc, S["body"], T, [0.8, 0.66, 0.55, 0.46], 8)
    for k, p in enumerate(T[1:]):
        rock(acc, S["plate"], p + P(0, 0.12, 0.25), 0.48 - k * 0.06, (1.1, 1.0, 0.45), sub=1, jit=0.02, seed=40 + k)
        ring(acc, S["trim"], p, 0.47 - k * 0.04, 0.05, 12, 0.5)
    return T


def head(acc, S, eye):
    H = P(0, -1.3, 5.7)
    rock(acc, S["body"], H, 0.55, (1.55, 0.75, 0.95), sub=2, jit=0.03, seed=3)
    rock(acc, S["plate"], H + P(0, 0.05, 0.32), 0.42, (1.4, 0.8, 0.45), seed=4)
    rock(acc, S["bodyD"], H + P(0, -0.4, -0.45), 0.26, (0.9, 0.8, 1.1), seed=5)                       # face plate
    for sx in (-1, 1):
        rock(acc, eye, H + P(sx * 0.72, -0.12, 0.08), 0.27, (0.9, 0.85, 1.15), sub=2, jit=0.0, seed=1)   # compound eyes
        rock(acc, S["trim"], H + P(sx * 0.72, 0.02, 0.08), 0.29, (0.6, 0.5, 1.2), seed=2)
        spike(acc, S["blade"], H + P(sx * 0.14, -0.52, -0.6), H + P(sx * 0.04, -0.75, -0.95), 0.06, 4)      # mandibles
        limb(acc, S["trim"], [H + P(sx * 0.18, -0.3, 0.42), H + P(sx * 0.6, -1.1, 1.3), H + P(sx * 1.2, -1.5, 1.7),
                              H + P(sx * 1.7, -1.4, 1.6)], [0.035, 0.025, 0.015, 0.006], 4)          # antennae
    for k in range(3):
        rock(acc, eye, H + P(-0.12 + k * 0.12, -0.25, 0.42), 0.05, seed=1, jit=0.0)                    # ocelli
    return H


def raptorial(acc, S, sx, raise_=1.0, serr=6):
    """battle stance: femur forward + up, tibia folds down, scythe blade below. Returns (elbow, wrist, tip)"""
    c = P(sx * 0.42, -0.45, 4.3)
    e = c + P(sx * 0.75, -1.6, 1.25 * raise_)
    w = e + P(sx * 0.15, -0.55, -1.55)
    limb(acc, S["arm"], [c, c.lerp(e, 0.5) + P(0, 0, 0.12), e], [0.34, 0.3, 0.22], 7)
    rock(acc, S["plate"], c.lerp(e, 0.5) + P(0, 0.08, 0.2), 0.3, (0.8, 1.8, 0.6), seed=11)              # femur
    limb(acc, S["arm"], [e, w], [0.22, 0.16], 7)                                                      # tibia
    ring(acc, S["trim"], e, 0.2, 0.06, 10, 0.4)
    ring(acc, S["trim"], c, 0.27, 0.06, 10, 0.9)
    for k in range(serr):                                                                             # femur spines (inner side)
        a = c.lerp(e, 0.25 + 0.7 * k / max(1, serr - 1))
        spike(acc, S["blade"], a + P(-sx * 0.08, -0.05, -0.12), a + P(-sx * 0.22, -0.12, -0.42), 0.05, 4)
    tip = w + P(sx * 0.35, -0.75, -2.1)
    blade(acc, S["blade"], S["edge"], w, tip, 0.62, 0.14)
    blade(acc, S["blade"], S["edge"], w + P(0, 0.05, -0.1), w + P(-sx * 0.15, 0.55, -1.1), 0.3, 0.1)   # back hook
    return e, w, tip


def walk_legs(acc, S):
    feet = []
    for sx in (-1, 1):
        for y, ky in ((0.35, -0.4), (1.25, 0.5)):
            h = P(sx * 0.45, y, 2.85)
            k = P(sx * 2.0, y + ky, 3.5)
            f = P(sx * 2.75, y + ky * 1.6, 0.1)
            limb(acc, S["leg"], [h, k], [0.3, 0.24], 6)
            limb(acc, S["leg"], [k, k.lerp(f, 0.55) + P(sx * 0.1, 0, 0), f], [0.22, 0.16, 0.09], 6)
            ring(acc, S["trim"], k, 0.26, 0.06, 8, 0.0)
            rock(acc, S["plate"], h.lerp(k, 0.5) + P(0, 0, 0.12), 0.3, (1.6, 0.8, 0.6), seed=9)
            for j in range(3):
                a = k.lerp(f, 0.2 + j * 0.22)
                spike(acc, S["blade"], a, a + P(sx * 0.18, 0, 0.15), 0.035, 4)
            claw(acc, f + P(0, -0.1, 0.05), P(0, -1, 0), 2, S["blade"], 0.3, 0.3)
            feet.append(f)
    return feet


def wing(acc, col, vein, base, d, L, w, up=V((0, 0, 1)), veins=4, glowvein=False):
    base, d = V(base), V(d).normalized()
    leaf(acc, col, base, d, L, w, up=up, depth=0.02)
    side = d.cross(up).normalized()
    limb(acc, vein, [base, base + d * L], [0.03, 0.008], 4)
    for k in range(veins):
        t = (k + 1) / (veins + 1)
        a = base + d * L * t * 0.75
        for s in (-1, 1):
            b = a + d * L * 0.22 + side * s * w * 0.42 * math.sin(t * math.pi)
            limb(acc, vein, [a, b], [0.016, 0.006], 3)


# ---------------------------------------------------------------- E1 LOTUS BLADE EMPRESS
def e1(acc, rng):
    S = dict(body="e_jade", bodyD="e_jadeD", plate="e_jadeD", trim="n_gold", spine="n_gold", arm="e_jade", leg="e_jadeD",
             blade="m_tealL", edge="m_glow")
    abdomen(acc, S, rng)
    T = thorax(acc, S)
    H = head(acc, S, "m_glow")
    for sx in (-1, 1):
        e, w, tip = raptorial(acc, S, sx)
        lotus(acc, e + P(0, 0, 0.2), 0.45)
        rock(acc, "n_gold", w, 0.13, seed=2)
    walk_legs(acc, S)
    for sx in (-1, 1):                                                                                # folded wings along the back
        wing(acc, "m_wing", "n_gold", P(sx * 0.35, 0.75, 3.35), V((sx * 0.28, 1.0, 0.12)), 4.4, 1.3, veins=5)
        wing(acc, "m_tealL", "n_gold", P(sx * 0.3, 0.95, 3.25), V((sx * 0.4, 1.0, 0.05)), 3.6, 1.0, veins=4)
    for k in range(7):                                                                                # lotus crown + halo
        a = math.pi / 2 + (k - 3) * 0.33
        spike(acc, "n_gold", H + P(math.cos(a) * 0.35, 0.12, 0.45), H + P(math.cos(a) * 0.6, 0.18, 1.3 - abs(k - 3) * 0.17), 0.05)
    lotus(acc, H + P(0, 0.12, 0.6), 0.7)
    ring(acc, "n_gold", H + P(0, 0.55, 0.6), 1.05, 0.05, 30, 0.15)
    ring(acc, "m_glow", H + P(0, 0.6, 0.6), 0.9, 0.025, 30, 0.15)
    for k in range(10):
        a = k * TAU / 10
        spike(acc, "n_gold", H + P(math.cos(a) * 1.05, 0.55, 0.6 + math.sin(a) * 1.05),
              H + P(math.cos(a) * 1.32, 0.58, 0.6 + math.sin(a) * 1.32), 0.04, 4)
    for sx in (-1, 1):                                                                                # silk ribbons from the shoulders
        p = T[1] + P(sx * 0.5, 0.2, 0.3)
        prev = p
        for k in range(6):
            q = prev + P(sx * (0.25 + k * 0.05), 0.55, -0.25 + 0.12 * math.sin(k * 1.4))
            leaf(acc, "e_silk" if k % 2 else "n_gold", prev, q - prev, 0.62, 0.28, up=V((0, 0, 1)), depth=0.02)
            prev = q


# ---------------------------------------------------------------- E2 BONE REAPER
def e2(acc, rng):
    S = dict(body="e_dark", bodyD="e_dark", plate="m_bone", trim="m_boneD", spine="m_bone", arm="e_darkL", leg="e_dark",
             blade="m_bone", edge="m_glow")
    segs = abdomen(acc, S, rng, back_spines=True)
    T = thorax(acc, S)
    H = head(acc, S, "m_violet")
    for sx in (-1, 1):
        e, w, tip = raptorial(acc, S, sx, raise_=1.15, serr=8)
        rock(acc, "m_bone", e + P(0, 0.05, 0.12), 0.3, (1.2, 1.0, 0.7), seed=6)                       # elbow guard
        spike(acc, "m_bone", e + P(sx * 0.1, 0.1, 0.25), e + P(sx * 0.35, 0.45, 0.95), 0.1)
        for k in range(4):                                                                            # hanging vines
            a = e.lerp(w, 0.1 + k * 0.25)
            limb(acc, "e_vine", [a, a + P(sx * 0.05, 0.05, -0.5), a + P(sx * 0.1, 0.1, -1.1 - k * 0.2)], [0.04, 0.03, 0.01], 4)
        rock(acc, "m_moss", e + P(0, 0.1, 0.3), 0.28, (1.2, 1.0, 0.4), seed=7)
    walk_legs(acc, S)
    for sx in (-1, 1):                                                                                # tattered wings, half raised
        wing(acc, "e_darkL", "m_bone", P(sx * 0.35, 0.75, 3.4), V((sx * 0.55, 1.0, 0.45)), 4.0, 1.25, veins=5)
        wing(acc, "m_tealD", "m_boneD", P(sx * 0.3, 0.95, 3.3), V((sx * 0.7, 1.0, 0.3)), 3.2, 0.9, veins=3)
    for c, r in segs[:5]:                                                                             # moss on the back plates
        rock(acc, "m_moss", c + P(rng.uniform(-0.3, 0.3), 0, r * 0.8), r * 0.35, (1.2, 1.0, 0.3), seed=8)
    for k in range(5):                                                                                # bone crest on the head
        a = math.pi / 2 + (k - 2) * 0.42
        spike(acc, "m_bone", H + P(math.cos(a) * 0.3, 0.2, 0.42), H + P(math.cos(a) * 0.65, 0.65, 1.35 - abs(k - 2) * 0.2), 0.08)
    for k in range(6):                                                                                # violet spore motes
        a = rng.uniform(0, TAU)
        rock(acc, "m_violet", H + P(math.cos(a) * 1.5, 0.6 + math.sin(a) * 1.0, rng.uniform(-1.5, 0.8)), 0.07, seed=1, jit=0.0)
    for sx in (-1, 1):
        crack(acc, [T[1] + P(sx * 0.35, -0.2, 0.2), T[2] + P(sx * 0.32, -0.25, 0.1), T[3] + P(sx * 0.25, -0.2, 0.0)], 0.03, "m_violet")


# ---------------------------------------------------------------- E3 MIST WING QUEEN
def e3(acc, rng):
    S = dict(body="e_pale", bodyD="e_paleD", plate="e_paleD", trim="m_lotus", spine="m_lotus", arm="e_pale", leg="e_paleD",
             blade="e_silk", edge="m_glow")
    abdomen(acc, S, rng)
    T = thorax(acc, S)
    H = head(acc, S, "m_lure")
    for sx in (-1, 1):
        e, w, tip = raptorial(acc, S, sx, raise_=1.3)
        mid = w.lerp(tip, 0.45)
        ring(acc, "m_glow", mid, 0.75, 0.03, 26, 1.1)                                                 # rune rings round the scythes
        ring(acc, "m_lotus", mid, 0.58, 0.02, 22, 1.1)
        for k in range(6):
            a = k * TAU / 6
            rock(acc, "m_glow", mid + P(math.cos(a) * 0.75, 0, math.sin(a) * 0.75), 0.05, seed=1, jit=0.0)
    walk_legs(acc, S)
    for sx in (-1, 1):                                                                                # four wings spread wide
        wing(acc, "m_wing", "m_glow", P(sx * 0.35, 0.65, 3.45), V((sx * 1.0, 0.55, 0.75)), 5.0, 1.5, veins=6)
        wing(acc, "e_wingP", "m_glow", P(sx * 0.32, 0.95, 3.3), V((sx * 1.0, 0.9, 0.3)), 4.1, 1.2, veins=5)
    for k in range(5):                                                                                # orchid crown
        a = math.pi / 2 + (k - 2) * 0.45
        leaf(acc, "m_lotus" if k % 2 else "m_lotusL", H + P(0, 0.1, 0.45), V((math.cos(a) * 0.7, 0.3, 1.0)), 1.0 - abs(k - 2) * 0.15, 0.35)
    rock(acc, "m_lure", H + P(0, 0.05, 0.62), 0.12, seed=2, jit=0.0)
    for k in range(8):                                                                                # floating mist orbs
        a = rng.uniform(0, TAU)
        c = P(math.cos(a) * 3.0, 1.0 + math.sin(a) * 2.6, rng.uniform(2.5, 5.5))
        rock(acc, "m_glow", c, rng.uniform(0.08, 0.16), seed=1, jit=0.0)
        ring(acc, "m_wing", c, 0.28, 0.015, 12, rng.uniform(0, 1.5))


# ---------------------------------------------------------------- scene
VERS = (("E1", e1), ("E2", e2), ("E3", e3))
STEPM = 17.0


def build():
    scn = bpy.data.scenes.get("Boss2Mantis") or bpy.data.scenes.new("Boss2Mantis")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(VERS):
        rng = random.Random(53)
        acc = Acc("b2m" + tag)
        dais2(acc, rng)
        fn(acc, rng)
        hero(acc, -4.3, -3.6)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B2M{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B2M{tag}_{col}", me)
            ob.location.x = i * STEPM
            scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B2C_World") or bpy.data.worlds.new("B2C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.42, 0.56, 0.6, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (1.0, 0.97, 0.9), (52, 0, -38)), ("rim", 4.2, (0.55, 1.0, 0.9), (68, 0, 145)),
                                      ("fill", 2.2, (0.8, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B2M_" + name, bpy.data.lights.new("B2M_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B2M_Cam", bpy.data.cameras.new("B2M_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run():
    scn, cam = build()
    scn.render.resolution_x, scn.render.resolution_y = 1100, 1100
    for i, (tag, _) in enumerate(VERS):
        aim(cam, V((i * STEPM, -0.2, 3.3)), V((-7.5, -16.5, 4.2)), 48)
        scn.render.filepath = os.path.join(OUT2, f"Boss2_{tag}.png")
        bpy.ops.render.render(write_still=True)
    # side views (so the scythes + wings read)
    scn.render.resolution_x, scn.render.resolution_y = 1100, 800
    for i, (tag, _) in enumerate(VERS):
        for ob in scn.objects:
            if ob.name.startswith("B2ME"):
                ob.hide_render = not ob.name.startswith("B2M" + tag + "_")
        aim(cam, V((i * STEPM, 1.2, 3.0)), V((-19.0, -3.5, 3.4)), 48)
        scn.render.filepath = os.path.join(OUT2, f"Boss2_{tag}_side.png")
        bpy.ops.render.render(write_still=True)
    for ob in scn.objects:
        ob.hide_render = False
    imgs = [bpy.data.images.load(os.path.join(OUT2, f"Boss2_{t}.png"), check_existing=False) for t, _ in VERS]
    W, Hh = imgs[0].size
    sheet = bpy.data.images.new("B2Msheet", W * 3, Hh)
    px = array.array("f", [0.0]) * (W * 3 * Hh * 4)
    for k, im in enumerate(imgs):
        src = array.array("f", [0.0]) * (W * Hh * 4)
        im.pixels.foreach_get(src)
        for y in range(Hh):
            o = (y * W * 3 + k * W) * 4
            i0 = y * W * 4
            px[o:o + W * 4] = src[i0:i0 + W * 4]
    sheet.pixels.foreach_set(px)
    sheet.filepath_raw = os.path.join(OUT2, "Boss2_E123_closeups.png")
    sheet.file_format = "PNG"
    sheet.save()
    print("rendered mantis v2")


if not globals().get("B2M_HELPERS_ONLY"):
    run()
