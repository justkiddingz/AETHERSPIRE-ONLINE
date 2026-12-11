"""
Aetherspire Online - Floor 4 boss, THREE "ancient glacier beast" concepts (user 2026-12-11 brief, after the 5 humanoid concepts of
boss4_concepts.py):
  - an ancient giant beast with a GLACIER growing over its body
  - a huge four-legged shape, but with its own anatomy (not a real animal)
  - ice ARMOUR PLATES GROW OUT of the spine and shoulders (rooted in bone, not ice blocks stuck on)
  - a blue ENERGY CORE in the middle of the chest
  A  GLACIER BEHEMOTH  - massive and low-slung, a mountain-range ridge of glacier plates down the back, four forward ice tusks
  B  RIME STRIDER      - tall: long front legs, sloping back, long neck, a sail of swept-back blade plates from head to tail
  C  BASTION WARDEN    - wide and flat, three rows of overlapping plates like a fortress roof, horn crown, glacier club tail
Front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss4_beast_concepts.py", encoding="utf-8").read(), {})
Scene "Boss4Beasts"; renders Boss4Rework/Beast_<A|B|C>.png + Beast_ABC.png
"""
import bpy, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B4C_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau

PAL.update({"f_hide": hexc("3B4658"), "f_hideL": hexc("56637A"), "f_hideD": hexc("252D3B"), "f_bone": hexc("D9D2C2"),
            "f_boneD": hexc("A9A08E")})


# ---------------------------------------------------------------- growing plates (rooted in a bone ridge, glow vein along the plate)
def gplate(acc, root, d, L, w, side=V((0, 1, 0)), sweep=V((0, 1, 0)), depth=0.14, col="f_ice", vein=True):
    """an ice plate GROWING out of the body: wide bone-rooted base, curves back along `sweep`, pointed tip.
    The plate lies in the plane of d (growth direction) and side (its width direction)."""
    root, d, side, sweep = V(root), V(d).normalized(), V(side).normalized(), V(sweep).normalized()
    tip = root + d * L + sweep * L * 0.35
    mid = root + d * L * 0.55 + sweep * L * 0.12
    pts = [root - side * w * 0.5, mid - side * w * 0.32, tip, mid + side * w * 0.38, root + side * w * 0.5]
    plate(acc, col, pts, depth)
    plate(acc, "f_iceL", [root - side * w * 0.3 + d * 0.05, mid - side * w * 0.12, tip, mid + side * w * 0.05, root + side * w * 0.1 + d * 0.05],
          depth * 1.25)                                                     # brighter inner layer = growth rings
    rock(acc, "f_bone", root, w * 0.32, (1.0, 1.0, 0.7), sub=1, jit=0.05, seed=int(abs(root.x * 7 + root.y * 13)) % 50)
    if vein:
        limb(acc, "f_glow", [root + d * 0.1, mid, tip - (tip - mid) * 0.15], [0.03, 0.025, 0.01], 4)


def spine_ridge(acc, pts, r=0.18):
    limb(acc, "f_boneD", pts, [r] * len(pts), 6)


def core(acc, c, r, facing=V((0, -1, 0))):
    """the blue energy core in the chest: glowing gem in a bone socket, cracks of light running out over the hide"""
    c = V(c)
    rock(acc, "f_boneD", c - facing * 0.12, r * 1.45, (1.0, 0.6, 1.0), sub=1, jit=0.05, seed=3)
    rock(acc, "f_glow", c, r, sub=2, jit=0.0, seed=1)
    rock(acc, "f_glowW", c + facing * r * 0.5, r * 0.45, sub=1, jit=0.0, seed=2)
    ring(acc, "f_glow", c + facing * 0.02, r * 1.6, 0.04, 20, 0.0)
    for k in range(7):
        a = k * TAU / 7 + 0.3
        q = c + V((math.cos(a) * r * 1.4, 0, math.sin(a) * r * 1.4))
        crack(acc, [q, q + V((math.cos(a) * r * 1.6, -0.05, math.sin(a) * r * 1.6)), q + V((math.cos(a + 0.4) * r * 2.6, -0.02, math.sin(a + 0.4) * r * 2.6))],
              0.03, "f_glow")


def leg_col(acc, top, knee, foot, r, col="f_hide"):
    limb(acc, col, [V(top), V(knee), V(foot)], [r, r * 0.8, r * 0.85], 7)
    rock(acc, "f_iceD", V(foot) + P(0, -0.05, -0.05), r * 1.05, (1.05, 1.15, 0.55), sub=1, jit=0.08, seed=4)   # ice-crusted foot
    for k in range(3):
        a = -0.6 + k * 0.6
        spike(acc, "f_bone", V(foot) + P(math.sin(a) * r * 0.7, -r * 0.8, -0.2), V(foot) + P(math.sin(a) * r * 0.9, -r * 1.35, -0.32), 0.09, 4)


def snow_ground(acc, R=6.8):
    spun_at(acc, "f_stoneD", 0, 0, [(R + 0.3, -0.5), (R, 0.0), (0.0, 0.0)], segs=20)
    spun_at(acc, "f_snow", 0, 0, [(R - 0.2, 0.0), (R - 0.2, 0.02), (0.0, 0.02)], segs=28)
    ring(acc, "f_iceD", (0, 0, 0.03), R - 1.0, 0.07, 40, math.pi / 2)


# ---------------------------------------------------------------- A  GLACIER BEHEMOTH
def behemoth(acc, rng):
    B = P(0, 0.6, 3.0)
    rock(acc, "f_hide", B, 2.1, (1.0, 1.55, 0.8), sub=2, jit=0.04, seed=2)
    rock(acc, "f_hideL", B + P(0, -0.2, -0.75), 1.75, (0.95, 1.4, 0.45), seed=3)                 # belly
    for sx in (-1, 1):
        leg_col(acc, B + P(sx * 1.35, -1.6, -0.6), B + P(sx * 1.55, -1.85, -1.8), P(sx * 1.6, -1.2, 0.35), 0.62)
        leg_col(acc, B + P(sx * 1.3, 2.0, -0.5), B + P(sx * 1.5, 2.3, -1.7), P(sx * 1.55, 2.6, 0.35), 0.58)
    # head: heavy, low, a broad brow plate, four ice tusks curving forward and up
    H = P(0, -2.75, 2.75)
    limb(acc, "f_hide", [B + P(0, -1.7, 0.3), H + P(0, 0.4, 0.1)], [1.0, 0.75], 7)
    rock(acc, "f_hide", H, 0.85, (1.15, 1.1, 0.85), sub=2, jit=0.03, seed=5)
    rock(acc, "f_bone", H + P(0, -0.1, 0.55), 0.7, (1.25, 1.0, 0.4), seed=6)                       # brow plate
    eyes(acc, H + P(0, -0.72, 0.22), 0.42, 0.08, "f_glow")
    for sx in (-1, 1):
        for i, (dx, dz, L) in enumerate(((0.45, -0.35, 1.0), (0.75, -0.15, 0.8))):
            pts = [H + P(sx * dx, -0.55, dz)]
            for k in range(1, 6):
                t = k / 5
                pts.append(pts[0] + P(sx * (0.25 * t), -1.6 * L * t, 0.9 * L * t * t))
            limb(acc, "f_iceL" if i else "f_bone", pts, [0.17 - i * 0.03 - k * 0.025 for k in range(6)], 6)
    gplate(acc, H + P(0, 0.2, 0.75), P(0, 0.2, 1), 0.9, 0.6, side=P(1, 0, 0), sweep=P(0, 1, 0))
    # spine: a bone ridge with a MOUNTAIN RANGE of glacier plates growing from it (big in the middle)
    ridge = [B + P(0, -1.8 + 3.9 * t, 1.55 + math.sin(t * math.pi) * 0.35) for t in (i / 8 for i in range(9))]
    spine_ridge(acc, ridge, 0.2)
    for i, q in enumerate(ridge):
        t = i / 8
        L = 0.8 + 1.7 * math.sin(t * math.pi) ** 1.3
        gplate(acc, q, P(0, 0.15, 1), L, 0.95, side=P(0, 1, 0), sweep=P(0, 1, 0), col=("f_ice", "f_iceD")[i % 2])
        if 1 <= i <= 7:                                                      # smaller flanking plates leaning out
            for sx in (-1, 1):
                gplate(acc, q + P(sx * 0.55, 0.1, -0.25), P(sx * 0.7, 0.1, 1), L * 0.5, 0.7, side=P(0, 1, 0), sweep=P(sx * 0.3, 1, 0), vein=False)
    # shoulders: three plates fanning out over each front leg
    for sx in (-1, 1):
        S = B + P(sx * 1.55, -1.25, 0.6)
        rock(acc, "f_boneD", S, 0.45, (1, 1.2, 0.8), seed=7)
        for k in range(3):
            gplate(acc, S + P(0, k * 0.35, 0), P(sx * 1.0, 0.2 * k - 0.3, 0.55 + 0.25 * k), 1.3 - 0.2 * k, 0.8, side=P(0, 1, 0),
                   sweep=P(sx * 0.2, 1, 0.2))
    # glacier crust spilling down the flanks (grown, layered) + icicles under the belly
    for sx in (-1, 1):
        for k in range(5):
            rock(acc, ("f_ice", "f_iceL")[k % 2], B + P(sx * 1.85, -1.0 + k * 0.75, 0.55 - (k % 2) * 0.2), 0.45, (0.45, 1.0, 0.8), sub=1, jit=0.08, seed=10 + k)
    for k in range(9):
        icicle(acc, B + P(rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.8), -1.35), rng.uniform(0.3, 0.6), 0.08)
    # short tail with ice spikes
    tl = [B + P(0, 3.1, 0.6), B + P(0, 3.9, 0.2), B + P(0, 4.5, -0.4)]
    limb(acc, "f_hide", tl, [0.45, 0.3, 0.15], 6)
    for k, q in enumerate(tl):
        gplate(acc, q, P(0, 0.4, 1), 0.6 - k * 0.15, 0.45, side=P(0, 1, 0), vein=False)
    rock(acc, "f_hideL", P(0, -1.75, 1.85), 0.75, (1.0, 0.7, 0.9), seed=9)          # chest under the head
    core(acc, P(0, -2.3, 1.8), 0.36)


# ---------------------------------------------------------------- B  RIME STRIDER
def strider(acc, rng):
    B = P(0, 0.9, 4.1)
    rock(acc, "f_hide", B, 1.5, (0.85, 1.6, 0.7), sub=2, jit=0.04, seed=2)
    rock(acc, "f_hideL", B + P(0, -0.3, -0.5), 1.2, (0.8, 1.3, 0.45), seed=3)
    rock(acc, "f_hide", B + P(0, -1.6, 0.35), 1.2, (0.95, 0.9, 0.95), sub=2, jit=0.03, seed=4)    # deep chest
    for sx in (-1, 1):                                                       # long front legs, shorter hind legs (sloped back)
        leg_col(acc, B + P(sx * 1.0, -1.7, -0.3), B + P(sx * 1.2, -2.1, -2.2), P(sx * 1.25, -1.6, 0.35), 0.56)
        leg_col(acc, B + P(sx * 0.9, 1.9, -0.2), B + P(sx * 1.1, 2.8, -1.8), P(sx * 1.15, 2.3, 0.35), 0.52)
    # long neck rising forward, a long narrow head
    N = [B + P(0, -1.9, 0.9), B + P(0, -2.6, 1.6), B + P(0, -3.0, 2.1)]
    limb(acc, "f_hide", N, [0.8, 0.62, 0.5], 7)
    H = B + P(0, -3.45, 2.3)
    rock(acc, "f_hide", H, 0.7, (0.95, 1.35, 0.75), sub=2, jit=0.03, seed=5)
    rock(acc, "f_bone", H + P(0, -0.15, 0.3), 0.45, (0.8, 1.4, 0.35), seed=6)
    eyes(acc, H + P(0, -0.55, 0.15), 0.3, 0.07, "f_glow")
    for sx in (-1, 1):                                                       # crest: swept-back blade plates (not antlers)
        for k in range(3):
            gplate(acc, H + P(sx * 0.25, 0.2 + k * 0.2, 0.35), P(sx * 0.35, 1.0, 0.5 - 0.1 * k), 1.6 - 0.35 * k, 0.4, side=P(0, 0, 1),
                   sweep=P(0, 1, -0.2))
    # the SAIL: a continuous row of tall swept-back blade plates from the head down the neck, back and tail
    ridge = N[::-1][:-1] + [B + P(0, -1.2 + 3.0 * t, 1.0 - 0.45 * t) for t in (i / 6 for i in range(7))]
    spine_ridge(acc, ridge, 0.16)
    for i, q in enumerate(ridge):
        t = i / (len(ridge) - 1)
        L = 1.0 + 1.6 * math.sin(min(1, t * 1.3) * math.pi) ** 0.9
        gplate(acc, q + P(0, 0, 0.1), P(0, 0.75, 1), L, 0.7, side=P(0, 1, 0), sweep=P(0, 1, -0.1), col=("f_ice", "f_iceL")[i % 2])
    # shoulders: big curved pauldron plates
    for sx in (-1, 1):
        S = B + P(sx * 1.05, -1.6, 0.6)
        rock(acc, "f_boneD", S, 0.4, (1, 1.2, 0.8), seed=7)
        for k in range(2):
            gplate(acc, S + P(0, k * 0.4, 0.1), P(sx * 1.0, -0.2 + 0.4 * k, 0.35), 1.5 - 0.3 * k, 0.9, side=P(0, 1, 0.3), sweep=P(0, 1, -0.4))
    # long thin tail ending in an ice blade
    tl = [B + P(0, 2.3, 0.3), B + P(0, 3.4, -0.2), B + P(0, 4.4, -0.2), B + P(0, 5.2, 0.4)]
    limb(acc, "f_hide", tl, [0.3, 0.2, 0.12, 0.06], 6)
    gplate(acc, tl[-1], P(0, 1, 0.4), 1.2, 0.5, side=P(0, 0, 1), sweep=P(0, 0, 1))
    for k in range(6):
        icicle(acc, B + P(rng.uniform(-0.8, 0.8), rng.uniform(-1.0, 1.6), -1.0), rng.uniform(0.25, 0.5), 0.06)
    core(acc, B + P(0, -2.75, 0.2), 0.32)


# ---------------------------------------------------------------- C  BASTION WARDEN
def bastion(acc, rng):
    B = P(0, 0.6, 2.2)
    rock(acc, "f_hide", B, 2.3, (1.15, 1.35, 0.5), sub=2, jit=0.04, seed=2)
    rock(acc, "f_hideD", B + P(0, 0, -0.55), 2.0, (1.1, 1.25, 0.3), seed=3)
    for sx in (-1, 1):                                                       # splayed legs, elbows out
        leg_col(acc, B + P(sx * 1.9, -1.6, -0.2), B + P(sx * 2.9, -1.9, -0.6), P(sx * 2.9, -2.0, 0.35), 0.55)
        leg_col(acc, B + P(sx * 1.9, 2.0, -0.2), B + P(sx * 2.9, 2.4, -0.6), P(sx * 2.9, 2.6, 0.35), 0.52)
    # head: low and wide, a heavy crown of forward ice horns
    H = P(0, -3.1, 2.4)
    limb(acc, "f_hide", [B + P(0, -2.2, 0.0), H + P(0, 0.4, 0)], [0.95, 0.8], 7)
    rock(acc, "f_hide", H, 0.85, (1.4, 1.0, 0.7), sub=2, jit=0.03, seed=5)
    rock(acc, "f_bone", H + P(0, -0.05, 0.45), 0.8, (1.4, 1.0, 0.35), seed=6)
    eyes(acc, H + P(0, -0.8, 0.12), 0.5, 0.08, "f_glow")
    for k in range(5):
        a = -0.8 + k * 0.4
        gplate(acc, H + P(math.sin(a) * 0.9, -0.2, 0.6), P(math.sin(a) * 0.6, -1.0, 0.55), 1.1 - abs(k - 2) * 0.15, 0.4, side=P(1, 0, 0),
               sweep=P(0, -0.3, 1), col="f_iceL")
    # back: THREE rows of overlapping plates like a fortress roof (middle row tall, side rows lean outward)
    for row, sx in ((0, 0), (1, -1), (1, 1)):
        n = 7
        for i in range(n):
            t = i / (n - 1)
            q = B + P(sx * 1.25, -1.9 + 3.8 * t, 1.0 - row * 0.3 + math.sin(t * math.pi) * 0.25)
            if row == 0:
                gplate(acc, q, P(0, 0.35, 1), 1.0 + 0.9 * math.sin(t * math.pi), 1.0, side=P(0, 1, 0), sweep=P(0, 1, 0), col=("f_ice", "f_iceD")[i % 2])
            else:
                gplate(acc, q, P(sx * 1.0, 0.3, 0.7), 1.1, 0.95, side=P(0, 1, 0), sweep=P(sx * 0.3, 1, 0), vein=i % 2 == 0)
    spine_ridge(acc, [B + P(0, -2.0 + 4.0 * t, 1.0 + math.sin(t * math.pi) * 0.25) for t in (i / 6 for i in range(7))], 0.2)
    # shoulders: wide flaring plates over each front leg
    for sx in (-1, 1):
        S = B + P(sx * 2.0, -1.5, 0.35)
        rock(acc, "f_boneD", S, 0.45, (1, 1.2, 0.8), seed=7)
        for k in range(3):
            gplate(acc, S + P(0, k * 0.35, 0), P(sx * 1.0, -0.4 + 0.2 * k, 0.25 + 0.15 * k), 1.2, 0.75, side=P(0, 1, 0), sweep=P(0, 1, 0.1))
    # tail ending in a glacier club
    tl = [B + P(0, 2.8, 0.2), B + P(0, 3.9, 0.0), B + P(0, 4.8, 0.2)]
    limb(acc, "f_hide", tl, [0.55, 0.4, 0.3], 6)
    Cb = tl[-1] + P(0, 0.5, 0.1)
    rock(acc, "f_iceD", Cb, 0.75, (1.2, 1.0, 0.85), sub=1, jit=0.1, seed=8)
    for k in range(6):
        a = k * TAU / 6
        crystal(acc, Cb + P(math.cos(a) * 0.55, 0.0, math.sin(a) * 0.45), 0.6, 0.14, "f_iceL", lean=(math.cos(a) * 0.4, 0.0))
    for k in range(8):
        icicle(acc, B + P(rng.uniform(-1.6, 1.6), rng.uniform(-1.4, 2.0), -0.9), rng.uniform(0.2, 0.45), 0.07)
    core(acc, P(0, -2.75, 1.3), 0.36)


# ---------------------------------------------------------------- scene
BEASTS = (("A", behemoth), ("B", strider), ("C", bastion))
STEPB = 32.0


def build():
    scn = bpy.data.scenes.get("Boss4Beasts") or bpy.data.scenes.new("Boss4Beasts")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BEASTS):
        rng = random.Random(53)
        acc = Acc("b4b" + tag)
        snow_ground(acc)
        fn(acc, rng)
        hero(acc, -4.6, -4.0)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B4B{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B4B{tag}_{col}", me)
            ob.location.x = i * STEPB
            scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B4C_World") or bpy.data.worlds.new("B4C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.36, 0.43, 0.55, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (0.95, 0.97, 1.0), (52, 0, -38)), ("rim", 3.8, (0.6, 0.85, 1.0), (68, 0, 145)),
                                      ("fill", 2.0, (0.8, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B4B_" + name, bpy.data.lights.new("B4B_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B4B_Cam", bpy.data.cameras.new("B4B_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run():
    scn, cam = build()
    scn.render.resolution_x, scn.render.resolution_y = 1100, 900
    for i, (tag, _) in enumerate(BEASTS):
        aim(cam, V((i * STEPB, -0.3, 2.8)), V((-8.5, -19.0, 5.5)), 42)
        scn.render.filepath = os.path.join(OUT4, f"Beast_{tag}.png")
        bpy.ops.render.render(write_still=True)
    print("rendered boss4 beasts")


if not globals().get("B4B_HELPERS_ONLY"):
    run()
