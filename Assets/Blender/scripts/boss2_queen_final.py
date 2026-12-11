"""
Aetherspire Online - Floor 2 boss MIST WING QUEEN, final model (user 2026-12-11 picked concept E3 "Mist Wing Queen" + the draft-2
skills shown in boss2_mantis_moves.py). Built as separate rigid parts in a hierarchy (like the Floor 1 beetle) so the clips can
move every joint:
  Q2_Root > Thorax > Head
                   > ArmL_Up > ArmL_Low (tibia + lotus scythe + rune ring)      (same for R)
                   > WingL_Fore, WingL_Hind                                     (same for R)
                   > LegL1_Up > LegL1_Low, LegL2_Up > LegL2_Low                (same for R)
          > Abdomen
Pale glassy body (e_pale / e_paleD), lotus-pink trim + joints, cyan glow veins / edges, gold-yellow eyes. ~6.5 m tall
(x 2.85 = ~18.5 studs). Front = -Y, metres.
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss2_queen_final.py", encoding="utf-8").read(), {})
Scene "Boss2QueenFinal"; renders Boss2Rework/Boss2_final_front.png, _side.png, _back.png, _sheet.png (QF_RENDER = True)
"""
import bpy, bmesh, math, os, random, array
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B2MM_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_mantis_moves.py"), encoding="utf-8").read(), _ns)
V = Vector
SCENE_F = "Boss2QueenFinal"
TAU = math.tau

S = dict(body="e_pale", bodyD="e_paleD", plate="e_paleD", trim="m_lotus", glow="m_glow", eye="m_lure", blade="e_silk",
         joint="m_lotus", wingA="m_wing", wingB="e_wingP")

# joint positions (world, rest pose)
WAIST = P(0, 0.8, 2.85)
NECK = P(0, -0.95, 5.15)
SHOULDER = {sx: P(sx * 0.46, -0.45, 4.3) for sx in (-1, 1)}
ELBOW = {sx: SHOULDER[sx] + P(sx * 0.75, -1.6, 1.62) for sx in (-1, 1)}
WRIST = {sx: ELBOW[sx] + P(sx * 0.15, -0.55, -1.55) for sx in (-1, 1)}
HIP = {(sx, i): P(sx * 0.48, y, 2.9) for sx in (-1, 1) for i, y in ((1, 0.35), (2, 1.2))}
KNEE = {(sx, i): P(sx * 2.0, y + ky, 3.5) for sx in (-1, 1) for i, y, ky in ((1, 0.35, -0.45), (2, 1.2, 0.55))}
FOOT = {(sx, i): P(sx * 2.75, y + ky * 1.6, 0.1) for sx in (-1, 1) for i, y, ky in ((1, 0.35, -0.45), (2, 1.2, 0.55))}
WING_BASE = {("F", sx): P(sx * 0.36, 0.6, 3.5) for sx in (-1, 1)}
WING_BASE.update({("H", sx): P(sx * 0.32, 0.95, 3.32) for sx in (-1, 1)})


# ---------------------------------------------------------------- parts
def part_abdomen(acc):
    for i in range(7):
        t = i / 6
        c = P(0, 1.0 + t * 4.6, 2.78 - t * 1.55 + math.sin(t * math.pi) * 0.25)
        r = 1.3 - t * 0.72
        rock(acc, S["body"], c, r, (0.95, 0.62, 0.78), sub=2, jit=0.03, seed=20 + i)
        rock(acc, S["plate"], c + P(0, -0.05, r * 0.42), r * 0.86, (1.0, 0.5, 0.42), sub=1, jit=0.02, seed=30 + i)
        ring(acc, S["trim"], c + P(0, -r * 0.3, 0), r * 0.98, 0.05, 16, 1.25)
        ring(acc, S["glow"], c + P(0, -r * 0.28, 0), r * 0.9, 0.022, 16, 1.25)
        for sx in (-1, 1):                                                 # side gill fins
            leaf(acc, S["wingB"] if i % 2 else S["wingA"], c + P(sx * r * 0.85, 0, -r * 0.1), V((sx, 0.35, -0.25)), 0.55 * r + 0.15, 0.3 * r + 0.1, up=V((0, 0, 1)))
        spike(acc, S["trim"], c + P(0, 0.05, r * 0.6), c + P(0, 0.3, r * 0.6 + 0.3 - t * 0.15), 0.07, 4)   # small dorsal tips
    end = P(0, 1.0 + 4.6, 2.78 - 1.55)
    spike(acc, S["plate"], end + P(0, 0.2, 0), end + P(0, 1.0, -0.25), 0.2, 6)
    for sx in (-1, 1):
        leaf(acc, S["wingB"], end + P(sx * 0.2, 0.6, 0), V((sx * 0.6, 1.0, -0.1)), 0.9, 0.35)        # tail plumes


def part_thorax(acc):
    T = [P(0, 0.75, 2.85), P(0, 0.0, 3.4), P(0, -0.55, 4.3), P(0, -0.9, 5.1)]
    limb(acc, S["body"], T, [0.8, 0.66, 0.55, 0.46], 8)
    for k, p in enumerate(T[1:]):
        rock(acc, S["plate"], p + P(0, 0.12, 0.25), 0.5 - k * 0.06, (1.1, 1.0, 0.45), sub=1, jit=0.02, seed=40 + k)
        ring(acc, S["trim"], p, 0.48 - k * 0.04, 0.05, 14, 0.5)
    for sx in (-1, 1):                                                     # glowing vein lines along the chest
        crack(acc, [T[1] + P(sx * 0.35, -0.3, 0.1), T[2] + P(sx * 0.33, -0.33, 0.05), T[3] + P(sx * 0.25, -0.3, 0.0)], 0.03, S["glow"])
        rock(acc, S["joint"], SHOULDER[sx], 0.3, seed=3)                   # shoulder sockets
        for i in (1, 2):
            rock(acc, S["joint"], HIP[(sx, i)], 0.26, seed=4)
    for k in range(8):                                                     # orchid collar at the neck
        a = k * TAU / 8
        leaf(acc, S["trim"] if k % 2 else "m_lotusL", NECK + P(0, 0.15, -0.35), V((math.cos(a), 0.5, math.sin(a) * 0.6 + 0.2)), 0.7, 0.32)
    rock(acc, S["glow"], T[2] + P(0, -0.5, 0.0), 0.16, seed=2, jit=0.0)     # chest gem
    ring(acc, "n_gold", T[2] + P(0, -0.52, 0.0), 0.24, 0.035, 12, 0.0)


def part_head(acc):
    H = P(0, -1.3, 5.7)
    rock(acc, S["body"], H, 0.55, (1.55, 0.75, 0.95), sub=2, jit=0.03, seed=3)
    rock(acc, S["plate"], H + P(0, 0.05, 0.32), 0.42, (1.4, 0.8, 0.45), seed=4)
    rock(acc, S["bodyD"], H + P(0, -0.4, -0.45), 0.26, (0.9, 0.8, 1.1), seed=5)
    for sx in (-1, 1):
        rock(acc, S["eye"], H + P(sx * 0.72, -0.12, 0.08), 0.28, (0.9, 0.85, 1.15), sub=2, jit=0.0, seed=1)
        rock(acc, S["trim"], H + P(sx * 0.72, 0.02, 0.08), 0.3, (0.6, 0.5, 1.2), seed=2)
        spike(acc, S["blade"], H + P(sx * 0.14, -0.52, -0.6), H + P(sx * 0.04, -0.75, -0.95), 0.06, 4)
        limb(acc, S["trim"], [H + P(sx * 0.18, -0.3, 0.42), H + P(sx * 0.6, -1.1, 1.3), H + P(sx * 1.2, -1.5, 1.7),
                              H + P(sx * 1.7, -1.4, 1.6)], [0.035, 0.025, 0.015, 0.006], 4)
        rock(acc, S["glow"], H + P(sx * 1.7, -1.4, 1.6), 0.06, seed=1, jit=0.0)
    for k in range(3):
        rock(acc, S["eye"], H + P(-0.12 + k * 0.12, -0.25, 0.42), 0.05, seed=1, jit=0.0)
    for k in range(7):                                                     # orchid crown
        a = math.pi / 2 + (k - 3) * 0.36
        leaf(acc, S["trim"] if k % 2 else "m_lotusL", H + P(0, 0.1, 0.45), V((math.cos(a) * 0.75, 0.3, 1.0)), 1.15 - abs(k - 3) * 0.17, 0.36)
    rock(acc, S["eye"], H + P(0, 0.05, 0.62), 0.13, seed=2, jit=0.0)
    ring(acc, S["glow"], H + P(0, 0.35, 0.75), 0.75, 0.02, 30, 0.25)       # faint halo


def part_arm_up(acc, sx):
    c, e = SHOULDER[sx], ELBOW[sx]
    limb(acc, S["body"], [c, c.lerp(e, 0.5) + P(0, 0, 0.12), e], [0.34, 0.3, 0.22], 7)
    rock(acc, S["plate"], c.lerp(e, 0.5) + P(0, 0.08, 0.2), 0.3, (0.8, 1.8, 0.6), seed=11)
    ring(acc, S["trim"], c.lerp(e, 0.15), 0.32, 0.05, 12, 0.9)
    for k in range(7):
        a = c.lerp(e, 0.25 + 0.7 * k / 6)
        spike(acc, S["blade"], a + P(-sx * 0.08, -0.05, -0.12), a + P(-sx * 0.24, -0.12, -0.46), 0.05, 4)
    rock(acc, S["joint"], e, 0.22, seed=6)


def part_arm_low(acc, sx):
    e, w = ELBOW[sx], WRIST[sx]
    limb(acc, S["body"], [e, w], [0.22, 0.16], 7)
    ring(acc, S["trim"], e.lerp(w, 0.2), 0.2, 0.05, 10, 0.4)
    for k in range(4):
        a = e.lerp(w, 0.25 + k * 0.2)
        spike(acc, S["joint"], a, a + P(sx * 0.1, 0.18, -0.12), 0.05, 4)
    tip = w + P(sx * 0.35, -0.75, -2.1)
    blade(acc, S["blade"], S["glow"], w, tip, 0.66, 0.14)
    blade(acc, S["blade"], S["glow"], w + P(0, 0.05, -0.1), w + P(-sx * 0.15, 0.55, -1.1), 0.3, 0.1)
    rock(acc, S["joint"], w, 0.16, seed=7)
    lotus(acc, w + P(0, 0.05, 0.12), 0.32)
    mid = w.lerp(tip, 0.45)
    ring(acc, S["glow"], mid, 0.78, 0.03, 28, 1.1)
    ring(acc, S["trim"], mid, 0.6, 0.02, 24, 1.1)
    for k in range(6):
        a = k * TAU / 6
        rock(acc, S["glow"], mid + P(math.cos(a) * 0.78, 0, math.sin(a) * 0.78), 0.05, seed=1, jit=0.0)


def part_leg_up(acc, sx, i):
    h, k = HIP[(sx, i)], KNEE[(sx, i)]
    limb(acc, S["bodyD"], [h, k], [0.3, 0.24], 6)
    rock(acc, S["plate"], h.lerp(k, 0.5) + P(0, 0, 0.12), 0.3, (1.6, 0.8, 0.6), seed=9)
    rock(acc, S["joint"], k, 0.2, seed=5)


def part_leg_low(acc, sx, i):
    k, f = KNEE[(sx, i)], FOOT[(sx, i)]
    limb(acc, S["bodyD"], [k, k.lerp(f, 0.55) + P(sx * 0.1, 0, 0), f], [0.22, 0.16, 0.09], 6)
    ring(acc, S["trim"], k.lerp(f, 0.12), 0.22, 0.05, 8, 0.0)
    for j in range(3):
        a = k.lerp(f, 0.2 + j * 0.22)
        spike(acc, S["blade"], a, a + P(sx * 0.18, 0, 0.15), 0.035, 4)
    claw(acc, f + P(0, -0.1, 0.05), P(0, -1, 0), 2, S["blade"], 0.3, 0.3)


def part_wing(acc, which, sx):
    base = WING_BASE[(which, sx)]
    if which == "F":
        wing(acc, S["wingA"], S["glow"], base, V((sx * 1.0, 0.55, 0.75)), 5.0, 1.5, veins=6)
        leaf(acc, S["trim"], base + V((sx * 1.0, 0.55, 0.75)).normalized() * 4.6, V((sx * 1.0, 0.55, 0.75)), 0.5, 0.35)
    else:
        wing(acc, S["wingB"], S["glow"], base, V((sx * 1.0, 0.9, 0.3)), 4.1, 1.2, veins=5)
    rock(acc, S["joint"], base, 0.14, seed=8)


# ---------------------------------------------------------------- build
PIVOT = {}   # object name -> world pivot (rest pose)


def mkpart(name, fn, pivot, parent, *args):
    """mesh verts relative to its own pivot; object location relative to the parent's pivot (no parent inverse)"""
    acc = Acc("q2" + name)
    fn(acc, *args)
    ob = new_ob("Q2_" + name, mesh_from_acc("Q2_" + name, acc, pivot))
    ob.parent = parent
    ob.location = pivot - PIVOT.get(parent.name, V((0, 0, 0)))
    PIVOT[ob.name] = V(pivot)
    return ob


def build_queen(at=V((0, 0, 0))):
    root = empty("Q2_Root", None, (0, 0, 0))
    PIVOT[root.name] = V((0, 0, 0))
    thor = mkpart("Thorax", part_thorax, WAIST, root)
    mkpart("Abdomen", part_abdomen, WAIST, root)
    mkpart("Head", part_head, NECK, thor)
    for sx, s in ((-1, "L"), (1, "R")):
        up = mkpart("Arm" + s + "_Up", part_arm_up, SHOULDER[sx], thor, sx)
        mkpart("Arm" + s + "_Low", part_arm_low, ELBOW[sx], up, sx)
        mkpart("Wing" + s + "_Fore", part_wing, WING_BASE[("F", sx)], thor, "F", sx)
        mkpart("Wing" + s + "_Hind", part_wing, WING_BASE[("H", sx)], thor, "H", sx)
        for i in (1, 2):
            lu = mkpart(f"Leg{s}{i}_Up", part_leg_up, HIP[(sx, i)], thor, sx, i)
            mkpart(f"Leg{s}{i}_Low", part_leg_low, KNEE[(sx, i)], lu, sx, i)
    root.location = at
    return root


def build_final():
    scn = bpy.data.scenes.get(SCENE_F) or bpy.data.scenes.new(SCENE_F)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    rng = random.Random(53)
    acc = Acc("q2dais")
    dais2(acc, rng)
    hero(acc, -4.3, -3.6)
    new_ob("Q2_Dais", mesh_from_acc("Q2_Dais", acc))
    root = build_queen()
    w = bpy.data.worlds.get("B2C_World") or bpy.data.worlds.new("B2C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.42, 0.56, 0.6, 1.0)
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (1.0, 0.97, 0.9), (52, 0, -38)), ("rim", 4.2, (0.55, 1.0, 0.9), (68, 0, 145)),
                                      ("fill", 2.2, (0.8, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("Q2_" + name, bpy.data.lights.new("Q2_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        sun.data.use_shadow = name == "key"
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("Q2_Cam", bpy.data.cameras.new("Q2_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam, root


def render_views(scn, cam):
    out = OUT2
    scn.render.resolution_x, scn.render.resolution_y = 1000, 1000
    views = (("front", V((-6.5, -14.5, 4.2))), ("side", V((-16.0, 1.0, 3.0))), ("back", V((7.5, 15.0, 5.0))))
    files = []
    for tag, off in views:
        aim(cam, V((0, 0.6, 3.1)), off, 48)
        fp = os.path.join(out, f"Boss2_final_{tag}.png")
        scn.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        files.append(fp)
    imgs = [bpy.data.images.load(f, check_existing=False) for f in files]
    W, H = imgs[0].size
    sheet = bpy.data.images.new("Q2sheet", W * 3, H)
    px = array.array("f", [0.0]) * (W * 3 * H * 4)
    for k, im in enumerate(imgs):
        src = array.array("f", [0.0]) * (W * H * 4)
        im.pixels.foreach_get(src)
        for y in range(H):
            o = (y * W * 3 + k * W) * 4
            px[o:o + W * 4] = src[y * W * 4:(y + 1) * W * 4]
    sheet.pixels.foreach_set(px)
    sheet.filepath_raw = os.path.join(out, "Boss2_final_sheet.png")
    sheet.file_format = "PNG"
    sheet.save()


if not globals().get("QF_HELPERS_ONLY"):
    scn_, cam_, root_ = build_final()
    if globals().get("QF_RENDER", True):
        render_views(scn_, cam_)
    print("queen final built:", len([o for o in scn_.objects if o.name.startswith("Q2_")]), "objects")
