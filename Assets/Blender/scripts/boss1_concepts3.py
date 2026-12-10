"""
Aetherspire Online - Floor 1 boss, round 3: the user picked D "Antler Beetle King" (2026-12-11) and asked for 3 versions with different
details. The body was rebuilt first (round-2 beetle had spider legs and floated): low heavy shell, chunky bent legs, antler mandibles.
  D1  CRYSTAL CARAPACE  - emerald shell, cyan crystal spires, glowing rune seams, gold filigree legs, crystal-tipped mandibles
  D2  ANCIENT MOSSBACK  - weathered bark shell overgrown with moss, mushrooms, a sapling with hanging vines, spore glow, gnarled mandibles
  D3  ROYAL WARBEETLE   - black-green + gold war armour, crown spikes, red thorn edge, wings spread, banner on its back, front legs raised
Front = -Y, metres (x 2.85 = studs). Run: exec(open(r"<repo>/Assets/Blender/scripts/boss1_concepts3.py", encoding="utf-8").read(), {})
Scene "Boss1Concepts3"; renders Boss1Rework/Boss1_v3_D123.png (+ Boss1_v3_D1..D3.png with B1_CLOSEUPS)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B2_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss1_concepts2.py"), encoding="utf-8").read(), _ns)
V = Vector

PAL.update({"n_barkD2": hexc("4A3322"), "n_black": hexc("0F1A16"), "n_capC": hexc("F2E6CF"), "n_gnarl": hexc("8C6A48"),
            "n_wingT": hexc("9FE8C0"), "n_banner": hexc("2F8E64")})


def legs(acc, S, raise_front=False, rng=None):
    for sx in (-1, 1):
        for idx, y in enumerate((-1.7, -0.2, 1.4)):
            if raise_front and idx == 0:
                pts = [P(sx * 1.0, y, 2.4), P(sx * 2.0, y - 0.8, 4.0), P(sx * 1.6, y - 2.1, 4.9), P(sx * 1.3, y - 2.8, 4.1)]
            else:
                kx = 2.5 + 0.3 * idx
                pts = [P(sx * 1.0, y, 2.2), P(sx * kx, y - 0.3 - idx * 0.1, 3.1), P(sx * (kx + 0.8), y - 0.7, 1.5), P(sx * (kx + 1.0), y - 0.8, 0.14)]
            limb(acc, S["shell"], pts, [0.46, 0.4, 0.3, 0.2], 7)
            ring(acc, S["trim"], pts[1], 0.42, 0.06, 8, 0.0)
            for k in range(3):
                a = pts[2].lerp(pts[3], 0.25 + 0.25 * k)
                spike(acc, "n_ivory", a, a + P(sx * 0.4, -0.15, 0.2), 0.07)
            rock(acc, S["shellD"], pts[3] + P(0, -0.05, 0.05), 0.3, (1.0, 1.2, 0.55), seed=idx, jit=0.03)
            claw(acc, pts[3] + P(0, -0.25, 0.1), P(0, -1, 0), 3, L=0.45, spread=0.2)


def body(acc, S, eye, rng):
    rock(acc, S["shellD"], (0, 1.5, 2.0), 1.6, (0.8, 1.7, 0.6), seed=2)                      # belly
    rock(acc, S["shell"], (0, -1.3, 2.7), 1.35, (1.2, 0.95, 0.7), sub=2, jit=0.05, seed=3)   # pronotum
    for sx in (-1, 1):
        rock(acc, S["shell"], (sx * 0.8, 2.0, 3.1), 2.1, (0.6, 1.6, 0.8), sub=2, jit=0.05, seed=4 + sx)   # elytra
        ridge(acc, S["trim"], [P(sx * 0.12, -0.1, 3.85), P(sx * 0.14, 2.0, 4.0), P(sx * 0.12, 4.3, 3.15)], 0.07)
        ridge(acc, S["trim"], [P(sx * 1.4, 0.2, 3.45), P(sx * 1.62, 2.0, 3.6), P(sx * 1.3, 4.0, 2.85)], 0.045)
    H = P(0, -2.65, 2.35)
    rock(acc, S["shellD"], H, 0.85, (1.05, 1.0, 0.8), sub=2, jit=0.04, seed=5)
    eyes(acc, H + P(0, -0.72, 0.18), 0.45, 0.15, eye)
    return H


def mandibles(acc, H, col, tip, tines=3):
    for sx in (-1, 1):
        antler(acc, col, H + P(sx * 0.45, -0.5, 0.05), P(sx * 0.1, -1.0, 0.7), 3.3, 0.24, tines, side=-sx * 0.9, tipcol=tip, lift=0.45)


# ---------------------------------------------------------------- D1 CRYSTAL CARAPACE
def d1(acc, rng):
    S = dict(shell="n_chit", shellD="n_chitD", trim="n_gold")
    H = body(acc, S, "n_crys", rng)
    legs(acc, S)
    mandibles(acc, H, "n_ivory", "n_crys", 3)
    rock(acc, "n_crys", H + P(0, -0.55, 0.62), 0.28, (0.8, 0.6, 1.3), seed=2, jit=0.0)      # forehead gem
    for sx in (-1, 1):
        crack(acc, [P(sx * 0.4, -0.2, 3.9), P(sx * 0.8, 1.2, 4.0), P(sx * 1.0, 2.4, 3.8), P(sx * 0.9, 3.7, 3.0)], 0.05, "n_crys")   # rune seams
        crack(acc, [P(sx * 1.2, 0.0, 3.1), P(sx * 1.9, 1.2, 3.0), P(sx * 2.0, 2.6, 2.6)], 0.04, "n_crys")
    big = [(0.0, 1.4, 4.0, 2.6, 0.6, (0, 0.1)), (-0.9, 0.2, 3.7, 1.7, 0.42, (-0.12, 0)), (0.9, 0.3, 3.7, 1.8, 0.42, (0.12, 0)),
           (-0.9, 2.8, 3.5, 1.6, 0.4, (-0.1, 0.08)), (0.9, 2.9, 3.5, 1.5, 0.4, (0.1, 0.08)), (0.0, 3.4, 3.4, 1.3, 0.36, (0, 0.2))]
    for x, y, z, h, w, t in big:
        crystal(acc, x, y, z, h, w, "n_crys", t)
    for k in range(10):
        a = rng.uniform(0, TAU)
        crystal(acc, math.cos(a) * 0.9, 1.6 + math.sin(a) * 1.6, 3.8 - abs(math.cos(a)) * 0.4, rng.uniform(0.5, 1.0), 0.2, "n_crys", (math.cos(a) * 0.15, 0))
    for sx in (-1, 1):                                                                       # shoulder crystals + gold filigree
        crystal(acc, sx * 1.5, -1.3, 3.0, 1.1, 0.3, "n_crys", (sx * 0.3, 0))
        for k in range(3):
            ring(acc, "n_gold", P(sx * 0.1, -1.3 - k * 0.0, 3.3 + 0.0), 1.15 - k * 0.0, 0.0, 3, 0.0) if False else None
    ring(acc, "n_gold", P(0, -1.3, 3.33), 1.1, 0.07, 20, math.pi / 2)
    ring(acc, "n_crys", P(0, 1.6, 0.04), 3.0, 0.04, 36, math.pi / 2)


# ---------------------------------------------------------------- D2 ANCIENT MOSSBACK
def d2(acc, rng):
    S = dict(shell="n_wood", shellD="n_barkD2", trim="n_moss")
    H = body(acc, S, "n_flameG", rng)
    legs(acc, S)
    mandibles(acc, H, "n_gnarl", "n_flame", 3)
    for sx in (-1, 1):                                                                       # moss on the mandibles + head
        rock(acc, "n_moss", H + P(sx * 0.5, -1.1, 0.5), 0.3, (1.2, 1.0, 0.5), seed=3)
    for k in range(16):                                                                      # moss patches on the shell
        a = rng.uniform(0, TAU)
        r = rng.uniform(0.2, 1.0)
        rock(acc, "n_moss", (math.cos(a) * 0.95, 2.0 + math.sin(a) * 2.0, 3.55 + (0.4 if abs(math.cos(a)) < 0.4 else 0.0)), r * 0.6, (1.3, 1.2, 0.35), seed=k)
    for k in range(9):                                                                       # mushrooms
        x = rng.uniform(-1.1, 1.1)
        y = rng.uniform(0.0, 3.8)
        h = rng.uniform(0.5, 1.3)
        z0 = 3.6
        limb(acc, "n_capC", [P(x, y, z0), P(x + 0.05, y, z0 + h)], [0.13, 0.1], 6)
        rock(acc, "w_spore" if k % 2 else "w_pink", P(x + 0.05, y, z0 + h), 0.38 + 0.1 * (k % 3), (1.0, 1.0, 0.55), seed=k)
        rock(acc, "w_sporeC", P(x + 0.05, y, z0 + h + 0.2), 0.08, seed=1, jit=0.0)
    root = P(0, 1.8, 3.9)                                                                    # sapling growing from the back
    limb(acc, "n_wood", [root, P(0.1, 1.7, 5.0), P(-0.1, 1.9, 6.4)], [0.3, 0.2, 0.1], 6)
    for k in range(8):
        a = k * TAU / 8
        leaf(acc, "n_scaleL", P(0, 1.9, 5.6 + (k % 3) * 0.4), P(math.cos(a), math.sin(a) * 0.8, 0.5), 1.5, 0.7, up=P(0, 0, 1))
    antler(acc, "n_gnarl", P(0, 1.9, 6.0), P(0.3, 0.1, 1.0), 1.7, 0.1, 2, tipcol="n_flame")
    for sx in (-1, 1):                                                                       # hanging vines
        for k in range(4):
            y = 0.4 + k * 1.1
            limb(acc, "n_scale", [P(sx * 1.6, y, 3.3), P(sx * 1.85, y, 2.4), P(sx * 1.8, y + 0.1, 1.5 - 0.2 * k)], [0.06, 0.06, 0.03], 4)
            leaf(acc, "n_scaleL", P(sx * 1.85, y, 2.2), P(sx * 0.3, 0, -1.0), 0.6, 0.3, up=P(0, 1, 0))
    for k in range(14):                                                                      # drifting spores
        rock(acc, "w_sporeC", P(rng.uniform(-3.2, 3.2), rng.uniform(-3.0, 4.5), rng.uniform(0.6, 4.5)), 0.07, seed=1, jit=0.0)


# ---------------------------------------------------------------- D3 ROYAL WARBEETLE
def d3(acc, rng):
    S = dict(shell="n_chitD", shellD="n_black", trim="n_gold")
    H = body(acc, S, "w_thorn", rng)
    legs(acc, S, raise_front=True)
    mandibles(acc, H, "n_gold", "w_thorn", 3)
    for k in range(7):                                                                       # crown
        a = (k - 3) * 0.38
        spike(acc, "n_gold", H + P(math.sin(a) * 0.55, 0.1, 0.65), H + P(math.sin(a) * 0.8, 0.05, 1.45 - abs(a) * 0.5), 0.1)
    rock(acc, "w_thorn", H + P(0, -0.2, 0.7), 0.17, seed=1, jit=0.0)
    for sx in (-1, 1):                                                                       # pronotum pauldrons
        rock(acc, "n_gold", P(sx * 1.45, -1.3, 3.0), 0.8, (0.8, 1.1, 0.6), seed=3 + sx)
        for k in range(3):
            spike(acc, "w_thorn", P(sx * (1.7 + k * 0.1), -1.6 + k * 0.5, 3.3), P(sx * (2.3 + k * 0.1), -1.7 + k * 0.5, 3.9), 0.1)
    plate(acc, "n_gold", [P(-0.8, -2.0, 3.35), P(0.8, -2.0, 3.35), P(0.55, -2.35, 2.65), P(-0.55, -2.35, 2.65)], 0.1)
    for sx in (-1, 1):                                                                       # thorn edge along the elytra
        for k in range(8):
            y = 0.1 + k * 0.55
            spike(acc, "w_thorn", P(sx * (1.38 - abs(k - 3.5) * 0.04), y, 3.1), P(sx * (1.9 - abs(k - 3.5) * 0.04), y, 3.55), 0.09)
        for k in range(8):                                                                   # wings spread
            a = k / 7.0
            leaf(acc, "n_wingT", P(sx * 0.9, 0.6 + a * 2.6, 4.0), P(sx * (1.0 - a * 0.15), 0.1 - a * 0.1, 0.55 - a * 0.1), 4.2 - a * 1.4, 0.95, up=P(0, 1, 0))
        crack(acc, [P(sx * 1.0, 0.8, 4.1), P(sx * 3.9, 1.0, 4.8)], 0.03, "n_flameG")
    pole = P(0, 3.0, 3.9)                                                                    # banner
    limb(acc, "n_gold", [pole, pole + P(0, 0, 4.6)], [0.09, 0.07], 5)
    plate(acc, "n_banner", [pole + P(0, 0, 4.4), pole + P(0, 1.9, 4.2), pole + P(0, 1.7, 3.2), pole + P(0, 2.0, 2.3), pole + P(0, 0, 2.5)], 0.05)
    plate(acc, "n_gold", [pole + P(0.02, 0.35, 3.85), pole + P(0.02, 1.0, 3.55), pole + P(0.02, 0.35, 3.0), pole + P(0.02, 0.1, 3.5)], 0.04)
    rock(acc, "n_gold", pole + P(0, 0, 4.7), 0.14, seed=2, jit=0.0)
    for k in range(3):
        ring(acc, "n_gold", pole + P(0, 0, 0.35 + k * 0.0), 0.0, 0.0, 3, 0.0) if False else None
    ring(acc, "w_thorn", P(0, 1.6, 0.04), 3.0, 0.05, 36, math.pi / 2)


BOSSES3 = (("D1", d1), ("D2", d2), ("D3", d3))


def build3():
    scn = bpy.data.scenes.get("Boss1Concepts3") or bpy.data.scenes.new("Boss1Concepts3")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BOSSES3):
        rng = random.Random(31)
        acc = Acc("b1v3" + tag)
        dais1(acc, rng)
        fn(acc, rng)
        hero(acc, -3.9, -3.4)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B3{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B3{tag}_{col}", me)
            ob.location.x = i * STEP
            scn.collection.objects.link(ob)
    scn.world = bpy.data.worlds.get("B1_World")
    for name, energy, colour, rot in (("key", 4.4, (1.0, 0.97, 0.88), (52, 0, -38)), ("rim", 4.2, (0.6, 1.0, 0.8), (68, 0, 145)),
                                      ("fill", 2.4, (0.85, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B3_" + name, bpy.data.lights.new("B3_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B3_Cam", bpy.data.cameras.new("B3_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run3(closeups=False):
    scn, cam = build3()
    scn.render.resolution_x, scn.render.resolution_y = 2000, 800
    aim(cam, V((STEP, 0, 3.6)), V((0, -50, 6.5)), 40)
    scn.render.filepath = os.path.join(OUT1, "Boss1_v3_D123.png")
    bpy.ops.render.render(write_still=True)
    if closeups:
        scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
        for i, (tag, _) in enumerate(BOSSES3):
            aim(cam, V((i * STEP, 0.6, 3.3)), V((-6.5, -22.0, 3.5)), 50)
            scn.render.filepath = os.path.join(OUT1, f"Boss1_v3_{tag}.png")
            bpy.ops.render.render(write_still=True)
    print("rendered v3")


if not globals().get("B3_HELPERS_ONLY"):
    run3(bool(globals().get("B1_CLOSEUPS")))
