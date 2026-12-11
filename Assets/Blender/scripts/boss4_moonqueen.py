"""
Aetherspire Online - Floor 4 boss = MOON QUEEN IDOL (user 2026-12-11 picked B3 of boss4_idol_variants.py: "แบบ3 ดูดีมาก").
Changes asked: more detail, NO scythe - the CLAWS are the weapon.
Design brief:
  verb       : a floating idol of the frozen kingdom's moon queen that rakes and stabs with two huge clawed hands
  shapes     : angular mask (angry brow, slanted eyes) / three stacked crescents / spike crown / ragged veil / blade claws
  colours    : moon white + silver (mask, crown), night navy (veil), glacier ice (claws, crescents), cyan glow (eyes, seams, claw edges)
  detail pass: silver filigree round the mask, tear cracks of light, forehead gem in a setting, layered cheek guards, a spiked collar
               joining mask and veil, crescent trims + hanging crystal drops, double crown row, veil strips with silver bands and
               rune dots, armoured hands (back plates, knuckle guards, floating forearm with rings fading into frost), claws = blades
               with a glowing edge (right hand raised to rake, left hand low and forward to stab).
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss4_moonqueen.py", encoding="utf-8").read(), {})
Scene "Boss4MoonQueen"; renders Boss4Rework/MoonQueen_front.png, _side.png, _face.png
"""
import bpy, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B4I_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_idol_variants.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau


def weapon_hand(acc, palm, s, up, face, spread=1.0, curl=0.0, cacc=None):
    """armoured clawed hand: floating forearm with rings, back plates, knuckle guards, 4 fingers + thumb ending in glowing blade claws"""
    palm, up, face = V(palm), V(up).normalized(), V(face).normalized()
    side = up.cross(face).normalized()
    back = face          # armour plates / knuckle guards on the BACK of the hand; claws curl the other way (toward the palm)
    # floating forearm: gauntlet segment, rings, frost wisp tail
    w0 = palm - up * 0.55 * s
    limb(acc, "f_navyL", [w0, w0 - up * 0.9 * s, w0 - up * 1.6 * s], [0.42 * s, 0.36 * s, 0.12 * s], 7)
    for k in range(3):
        ring(acc, ("f_silver", "f_glow", "f_silver")[k], w0 - up * (0.15 + 0.38 * k) * s, (0.45 - 0.06 * k) * s, 0.05 * s, 14,
             math.pi / 2 if abs(up.z) > 0.7 else 0.0)
    for k in range(3):
        spike(acc, "f_iceL", w0 - up * 0.3 * s + back * 0.3 * s + side * (k - 1) * 0.25 * s, w0 + back * 0.55 * s + side * (k - 1) * 0.35 * s - up * 0.1 * s,
              0.08 * s, 4)
    spike(acc, "f_iceL", w0 - up * 1.5 * s, w0 - up * 2.4 * s, 0.14 * s, 4)
    # palm + layered back-of-hand plates
    rock(acc, "f_navyL", palm, 0.5 * s, (1.05, 0.5, 1.05), sub=1, jit=0.04, seed=3)
    for k in range(3):
        c = palm + back * (0.25 + 0.02 * k) * s + up * (-0.25 + 0.25 * k) * s
        plate(acc, ("f_silver", "f_moon", "f_silver")[k], [c - side * 0.4 * s, c + side * 0.4 * s, c + side * 0.3 * s + up * 0.3 * s, c - side * 0.3 * s + up * 0.3 * s], 0.06)
    rock(acc, "f_glow", palm + back * 0.32 * s, 0.1 * s, (1, 0.5, 1.3), seed=1, jit=0.0)
    ring(acc, "f_rune", palm - face * 0.27 * s, 0.3 * s, 0.03, 16, 0.0)
    acc0 = acc
    acc = cacc or acc0
    for i in range(4):
        u = (i - 1.5) / 1.5
        b = palm + up * 0.45 * s + side * u * 0.36 * s
        d1 = (up + side * u * 0.25 * spread).normalized()
        d2 = (up * (1 - curl) - face * (0.35 + curl) + side * u * 0.2 * spread).normalized()
        m = b + d1 * 0.42 * s
        e = m + d2 * 0.34 * s
        limb(acc, "f_navyL", [b, m, e], [0.13 * s, 0.11 * s, 0.09 * s], 5)
        rock(acc, "f_silver", b + back * 0.08 * s, 0.12 * s, (1, 0.7, 0.8), seed=i)          # knuckle guard
        rock(acc, "f_silver", m + back * 0.06 * s, 0.09 * s, seed=i + 4)
        dc = (d2 * 1.2 - face * 0.4).normalized()
        blade(acc, "f_iceL", "f_glow", e, e + dc * (1.25 - abs(u) * 0.2) * s, 0.16 * s, 0.05 * s, side=side)
    t0 = palm + side * 0.48 * s
    t1 = t0 + (side * 0.6 + up * 0.5 - face * 0.4).normalized() * 0.42 * s
    limb(acc, "f_navyL", [t0, t1], [0.13 * s, 0.1 * s], 5)
    rock(acc, "f_silver", t0 + back * 0.08 * s, 0.11 * s, seed=9)
    blade(acc, "f_iceL", "f_glow", t1, t1 + (up * 0.6 - face * 0.6 + side * 0.3).normalized() * 0.9 * s, 0.14 * s, 0.05 * s, side=side)


MQ_M = P(0, -0.2, 4.4)
HANDS = {"R": (P(3.0, -1.0, 4.0), 1.2, V((0.15, -0.2, 1)), V((-0.3, 1, 0.1)), 1.4, 0.2),
         "L": (P(-2.9, -1.3, 3.0), 1.2, V((0.3, -1, 0.35)), V((0, 0.35, 1)), 0.8, 0.05)}


def mq_crescents(acc):
    M = MQ_M
    # ---- three stacked crescents with glowing trims + hanging crystal drops from the tips
    for k, (r, a0, a1, col) in enumerate(((3.1, 0.05, 0.45, "f_moon"), (2.6, 0.1, 0.4, "f_iceD"), (2.1, 0.13, 0.37, "f_navyL"))):
        c = M + P(0, 1.0 - k * 0.15, -0.6)
        crescent(acc, col, c, r, 0.45, a0=a0, a1=a1, depth=0.12)
        pts = [c + P(math.cos(TAU * (a0 + (a1 - a0) * i / 20)) * (r + 0.02), -0.08, math.sin(TAU * (a0 + (a1 - a0) * i / 20)) * (r + 0.02)) for i in range(21)]
        limb(acc, ("f_glow", "f_silver", "f_glow")[k], pts, [0.03] * 21, 4)
        for a in (a0, a1):
            tip = c + P(math.cos(TAU * a) * (r - 0.05), -0.05, math.sin(TAU * a) * (r - 0.05))
            for j in range(3):
                ring(acc, "f_silverD", tip + P(0, 0, -0.12 - 0.13 * j), 0.05, 0.015, 8, 0.6 if j % 2 else 2.2)
            rock(acc, "f_glowW", tip + P(0, 0, -0.55), 0.09, (0.7, 0.7, 1.6), seed=k, jit=0.0)
    for k in range(5):                                                      # small moon ornaments floating along the big crescent
        a = TAU * (0.12 + 0.065 * k)
        q = M + P(math.cos(a) * 3.55, 0.8, -0.6 + math.sin(a) * 3.55)
        crescent(acc, "f_iceL", q, 0.22, 0.09, a0=0.6, a1=1.0, depth=0.04)


def mq_crown(acc):
    M = MQ_M
    # ---- crown: inner row of ice spikes, outer row of silver spikes with gems
    for k in range(9):
        a = math.pi * (0.15 + 0.7 * k / 8)
        h = 0.7 + 0.8 * math.sin(math.pi * k / 8)
        base = M + P(-math.cos(a) * 0.75, 0.05, 1.25 + math.sin(a) * 0.2)
        spike(acc, "f_iceL", base, base + P(-math.cos(a) * h * 0.4, 0.0, h), 0.1, 4)
    for k in range(7):
        a = math.pi * (0.2 + 0.6 * k / 6)
        h = 1.1 + 1.1 * math.sin(math.pi * k / 6)
        base = M + P(-math.cos(a) * 0.95, 0.2, 1.25 + math.sin(a) * 0.25)
        spike(acc, "f_silver", base, base + P(-math.cos(a) * h * 0.55, 0.0, h), 0.13, 4)
        rock(acc, "f_glow", base + P(-math.cos(a) * h * 0.3, -0.07, h * 0.55), 0.07, seed=k, jit=0.0)
    ring(acc, "f_silver", M + P(0, 0.1, 1.3), 1.0, 0.06, 24, math.pi / 2 - 0.15)


def mq_veil(acc, only=None):
    M = MQ_M
    # ---- veil: two layers of ragged strips, silver bands, rune dots, glowing tips
    for layer, (n, wid, yb, colset, zl) in enumerate(((11, 2.7, 0.95, ("f_navyL", "f_iceD"), -3.3), (9, 2.3, 0.7, ("f_navy", "f_navyL"), -3.6))):
        if only is not None and layer != only:
            continue
        for k in range(n):
            u = (k - (n - 1) / 2) / ((n - 1) / 2)
            top = M + P(u * 1.0, yb - 0.3 + abs(u) * 0.2, 0.9)
            bot = M + P(u * wid, yb + abs(u) * 0.5, zl + abs(u) * 0.9 - (k % 2) * 0.5)
            w = 0.3 if layer else 0.26
            plate(acc, colset[k % 2], [top + P(-w, 0, 0), top + P(w, 0, 0), bot + P(w * 0.8, 0, 0.5), bot, bot + P(-w * 0.8, 0, 0.5)], 0.04)
            if layer == 1:
                for t in (0.35, 0.65):
                    q = top.lerp(bot, t)
                    ww = w * (1 - 0.2 * t)
                    box(acc, "f_silver", tuple(q + P(0, -0.04, 0)), (ww * 2, 0.03, 0.06))
                rock(acc, "f_rune", top.lerp(bot, 0.5) + P(0, -0.05, 0), 0.05, seed=k, jit=0.0)
                rock(acc, "f_glow", bot + P(0, -0.04, 0.15), 0.06, seed=k, jit=0.0)


def mq_collar(acc):
    M = MQ_M
    # ---- spiked collar joining mask and veil
    for k in range(11):
        a = math.pi * (1.1 + 0.8 * k / 10)
        q = M + P(math.cos(a) * 0.95, 0.05 + math.sin(a) * -0.25, -1.45)
        spike(acc, ("f_silver", "f_iceL")[k % 2], q, q + P(math.cos(a) * 0.5, -0.15, -0.55 - (k % 2) * 0.25), 0.11, 4)
    ring(acc, "f_silver", M + P(0, 0.05, -1.4), 0.95, 0.07, 24, math.pi / 2)


def mq_mask(acc):
    M = MQ_M
    # ---- the mask + detail
    mask(acc, M, 2.0, 2.7, col="f_moon")
    o = outline(M + P(0, -0.13, 0), 2.0, 2.7)
    limb(acc, "f_silver", o + [o[0]], [0.035] * (len(o) + 1), 4)                         # silver rim
    for sx in (-1, 1):
        # filigree swirl on the forehead + cheek guards + tear cracks of light
        limb(acc, "f_silver", [M + P(sx * 0.1, -0.17, 0.75), M + P(sx * 0.45, -0.17, 0.9), M + P(sx * 0.7, -0.16, 0.75), M + P(sx * 0.6, -0.16, 0.6)],
             [0.025] * 4, 4)
        plate(acc, "f_silver", [M + P(sx * 0.62, -0.12, -0.05), M + P(sx * 1.12, -0.05, 0.15), M + P(sx * 1.05, -0.02, -0.55), M + P(sx * 0.55, -0.1, -0.7)], 0.08)
        plate(acc, "f_silverD", [M + P(sx * 0.7, -0.17, -0.15), M + P(sx * 1.0, -0.12, -0.05), M + P(sx * 0.95, -0.1, -0.45), M + P(sx * 0.65, -0.15, -0.55)], 0.04)
        crack(acc, [M + P(sx * 0.42, -0.19, -0.05), M + P(sx * 0.45, -0.19, -0.45), M + P(sx * 0.38, -0.18, -0.85), M + P(sx * 0.42, -0.16, -1.15)], 0.03, "f_glow")
        crescent(acc, "f_glow", M + P(sx * 0.82, -0.2, -0.3), 0.13, 0.05, a0=0.3 if sx < 0 else 0.8, a1=0.7 if sx < 0 else 1.2, depth=0.02)
    rock(acc, "f_silver", M + P(0, -0.2, 1.08), 0.2, (1.0, 0.4, 1.3), seed=5)            # gem setting
    rock(acc, "f_glowW", M + P(0, -0.27, 1.1), 0.12, (0.8, 0.5, 1.4), seed=2, jit=0.0)
    limb(acc, "f_glow", [M + P(-0.6, -0.19, 0.95), M + P(-0.2, -0.2, 1.05), M + P(0.2, -0.2, 1.05), M + P(0.6, -0.19, 0.95)], [0.025] * 4, 4)


def mq_motes(acc, rng):
    # ---- frost motes + floating shards
    for k in range(12):
        a = rng.uniform(0, TAU)
        rock(acc, ("f_iceL", "f_glowW")[k % 4 == 0], P(math.cos(a) * rng.uniform(2.2, 3.2), 0.3 + math.sin(a) * 1.3, rng.uniform(1.2, 7.0)),
             0.11 if k % 4 else 0.06, (0.5, 0.5, 1.6), sub=1, jit=0.2, seed=k)


def moon_queen(acc, rng):
    mq_crescents(acc)
    mq_crown(acc)
    mq_veil(acc)
    mq_collar(acc)
    mq_mask(acc)
    for k, (p, sc, up, face, sp, cu) in HANDS.items():
        weapon_hand(acc, p, sc, up=up, face=face, spread=sp, curl=cu)
    mq_motes(acc, rng)


def run_mq():
    scn = bpy.data.scenes.get("Boss4MoonQueen") or bpy.data.scenes.new("Boss4MoonQueen")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    rng = random.Random(83)
    acc = Acc("b4mq")
    dais4(acc, rng)
    moon_queen(acc, rng)
    hero(acc, -3.9, -3.4)
    for col, (verts, faces) in acc.acc.items():
        me = bpy.data.meshes.new(f"MQ_{col}")
        me.from_pydata([tuple(v) for v in verts], [], faces)
        me.materials.append(material(col))
        ob = bpy.data.objects.new(f"MQ_{col}", me)
        scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B4C_World") or bpy.data.worlds.new("B4C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.3, 0.36, 0.48, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (0.95, 0.97, 1.0), (52, 0, -38)), ("rim", 4.0, (0.6, 0.85, 1.0), (68, 0, 145)),
                                      ("fill", 1.6, (0.8, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("MQ_" + name, bpy.data.lights.new("MQ_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("MQ_Cam", bpy.data.cameras.new("MQ_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1100, 1100
    for tag, tgt, off, lens in (("front", V((0, -0.5, 3.9)), V((-4.5, -13.5, 2.4)), 40), ("side", V((0, -0.3, 3.9)), V((-12.0, -7.5, 2.8)), 40),
                                ("face", V((0, -0.3, 4.6)), V((-2.5, -9.0, 0.6)), 50)):
        aim(cam, tgt, off, lens)
        scn.render.filepath = os.path.join(OUT4, f"MoonQueen_{tag}.png")
        bpy.ops.render.render(write_still=True)
    print("rendered moon queen")


if not globals().get("B4MQ_HELPERS_ONLY"):
    run_mq()
