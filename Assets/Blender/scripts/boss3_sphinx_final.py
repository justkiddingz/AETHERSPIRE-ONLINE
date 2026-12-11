"""
Aetherspire Online - Floor 3 boss, final jointed model: winged SPHINX "Obsidian Eclipse" variant B2B (user 2026-12-11 picked B2 + B1's
lapis blue, black wings with a lapis inner layer). Same look as boss3_sphinx_variants.py VARIANTS["B2B"], rebuilt as rigid parts in a
hierarchy (like the queen / beetle) so the clips can move every joint:
  X3_Root > Body (lion body, haunches, spine armour, barding, kintsugi cracks)
            > Torso (human chest) > Head (mask, nemes, eclipse disc)
                                  > ArmR_Up > ArmR_Low (sun glaive)      ArmL_Up > ArmL_Low (eclipse orb)
            > WingL_In > WingL_Out          WingR_In > WingR_Out
            > LegFL_Up > LegFL_Low  LegFR_Up > LegFR_Low  (fore)   LegHL_Up > LegHL_Low  LegHR_Up > LegHR_Low (hind)
            > Tail1 > Tail2 (gold cobra head)
Front = -Y, metres (x 2.85 = studs).
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss3_sphinx_final.py", encoding="utf-8").read(), {})
Scene "Boss3SphinxFinal"; renders Boss3Rework/Boss3_final_front/side/back.png (SF_RENDER = True)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B3S_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_sphinx_variants.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau
SCENE_F = "Boss3SphinxFinal"
VV = VARIANTS["B2B"]
BODY, ARM, TRIM, SKIN, EYE = VV["body"], VV["armour"], VV["trim"], VV["skin"], VV["eye"]
WCOL = VV["wing"]
PAL["x_mask"] = hexc("0A090C")   # jackal mask black: kept apart from the eclipse disc colour so the disc stays its own part


# ---------------------------------------------------------------- mesh helpers (same as the queen's)
def mesh_from_acc(name, acc, pivot=V((0, 0, 0))):
    bm_all = bmesh.new()
    mats = []
    for col, data in acc.acc.items():
        me = bpy.data.meshes.new("tmp")
        if isinstance(data, tuple):
            me.from_pydata([tuple(v) for v in data[0]], [], data[1])
        else:
            data.to_mesh(me)
        idx = len(mats)
        mats.append(material(col))
        for p in me.polygons:
            p.material_index = idx
        bm_all.from_mesh(me)
        bpy.data.meshes.remove(me)
    bmesh.ops.translate(bm_all, vec=-pivot, verts=bm_all.verts)
    me = bpy.data.meshes.new(name)
    bm_all.to_mesh(me)
    bm_all.free()
    for m in mats:
        me.materials.append(m)
    return me


def new_ob(name, me, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, me)
    bpy.context.window.scene.collection.objects.link(ob)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------- joints (world, rest pose)
CHEST = P(0, 0.3, 2.3)
WAIST = P(0, -1.45, 3.35)
T_C = P(0, -1.6, 4.1)
NECK = P(0, -1.7, 4.85)
H_C = T_C + P(0, -0.12, 1.3)
SH = {1: T_C + P(0.95, 0, 0.35), -1: T_C + P(-0.95, 0, 0.35)}
EL = {1: SH[1] + P(0.35, -0.45, -0.55), -1: SH[-1] + P(-0.5, -0.3, 0.3)}
HAND = {1: SH[1] + P(0.55, -0.95, -0.2), -1: SH[-1] + P(-0.65, -0.6, 0.85)}
FL = {sx: [P(sx * 0.85, -1.1, 2.6), P(sx * 1.05, -1.55, 1.3), P(sx * 1.0, -1.95, 0.28)] for sx in (-1, 1)}
HL = {sx: [P(sx * 0.95, 1.9, 2.1), P(sx * 1.25, 2.6, 1.15), P(sx * 1.15, 2.2, 0.55), P(sx * 1.15, 1.75, 0.22)] for sx in (-1, 1)}
SPAN, LIFT, BACK = 1.15, 0.1, 0.25
WB = {sx: P(sx * 0.7, 0.2, 3.2) for sx in (-1, 1)}
WA1 = {sx: WB[sx] + P(sx * 1.4, 0.5 + BACK, 1.2 + LIFT) * SPAN for sx in (-1, 1)}
WA2 = {sx: WB[sx] + P(sx * 3.0, 1.1 + BACK * 2, 2.6 + LIFT * 1.5) * SPAN for sx in (-1, 1)}
TAIL = [P(0, 2.5, 2.2), P(0.4, 3.5, 2.6), P(1.0, 4.1, 3.4), P(1.2, 3.9, 4.3), P(0.9, 3.5, 4.8)]


# ---------------------------------------------------------------- parts
def part_body(acc):
    rock(acc, BODY, P(0, 0.7, 2.2), 1.45, (0.82, 1.7, 0.66), sub=2, jit=0.04, seed=2)
    rock(acc, BODY, P(0, -0.85, 2.75), 1.1, (1.0, 0.95, 0.95), sub=2, jit=0.04, seed=3)
    for sx in (-1, 1):
        rock(acc, BODY, P(sx * 0.75, 1.9, 2.15), 0.85, (0.8, 1.0, 1.0), sub=2, jit=0.04, seed=4)
        plate(acc, ARM, [P(sx * 0.95, -1.5, 3.1), P(sx * 1.1, -0.2, 3.0), P(sx * 1.15, -0.1, 2.3), P(sx * 1.05, -1.6, 2.35)], 0.1)
        for k in range(3):
            limb(acc, TRIM, [P(sx * 1.12, -1.5 + k * 0.45, 2.45), P(sx * 1.12, -1.5 + k * 0.45, 2.95)], [0.04, 0.04], 4)
        rock(acc, BODY, WB[sx], 0.22, seed=9)                                                     # wing sockets
    for k in range(6):
        y = -0.4 + k * 0.55
        z = 3.0 - k * 0.07
        plate(acc, ARM if k % 2 == 0 else TRIM, [P(-0.5, y - 0.22, z), P(0.5, y - 0.22, z), P(0.42, y + 0.25, z - 0.05), P(-0.42, y + 0.25, z - 0.05)], 0.08)
        spike(acc, ARM, P(0, y, z + 0.04), P(0, y + 0.3, z + 0.45 - k * 0.04), 0.1, 4)
    rng = random.Random(47)
    for k in range(16):                                                                           # kintsugi cracks (glow)
        y = rng.uniform(-1.4, 2.4)
        sx = rng.choice((-1, 1))
        z = rng.uniform(1.75, 2.85)
        p0 = P(sx * (0.98 + rng.uniform(0, 0.18)), y, z)
        crack(acc, [p0, p0 + P(sx * 0.05, rng.uniform(-0.4, 0.4), rng.uniform(-0.35, 0.35)),
                    p0 + P(sx * 0.07, rng.uniform(-0.6, 0.6), rng.uniform(-0.55, 0.55))], 0.035, "x_crack")
    rock(acc, BODY, WAIST + P(0, 0.1, -0.15), 0.62, (1.1, 0.85, 0.65), seed=6)                       # waist joint fill


def part_torso(acc):
    rock(acc, SKIN, T_C, 0.7, (1.2, 0.78, 1.05), sub=2, jit=0.03, seed=5)
    rock(acc, SKIN, WAIST, 0.6, (1.1, 0.8, 0.6), seed=6)
    for k in range(3):
        ring(acc, (ARM, TRIM, ARM)[k], T_C + P(0, -0.05, 0.6 - k * 0.14), 0.85 - k * 0.09, 0.07, 22, math.pi / 2 - 0.3)
    rock(acc, EYE, T_C + P(0, -0.66, 0.05), 0.17, seed=1, jit=0.0)                                 # chest sun gem
    ring(acc, TRIM, T_C + P(0, -0.68, 0.05), 0.26, 0.04, 14, 0.0)
    for sx in (-1, 1):
        crack(acc, [T_C + P(sx * 0.2, -0.66, 0.4), T_C + P(sx * 0.5, -0.6, 0.0), T_C + P(sx * 0.38, -0.62, -0.5)], 0.03, "x_crack")
        Pd = T_C + P(sx * 0.95, 0, 0.5)
        rock(acc, ARM, Pd, 0.4, (1.15, 1.0, 0.75), sub=1, jit=0.03, seed=7)
        ring(acc, TRIM, Pd + P(0, 0, -0.12), 0.38, 0.04, 12, math.pi / 2)
        for k in range(3):
            spike(acc, ARM, Pd + P(sx * 0.15, -0.1 + k * 0.12, 0.2), Pd + P(sx * 0.6, -0.1 + k * 0.15, 0.75 - k * 0.15), 0.07, 4)


def part_head(acc):
    # JACKAL WAR MASK (user 2026-12-11 picked option C of boss3_sphinx_masks.py: "เอาแบบ 3"); was an ivory pharaoh face.
    # Same colours as before (black / gold / lapis / glow gold / eclipse) so the in-game part names stay; the ivory face is gone.
    H = H_C
    rock(acc, "x_mask", H, 0.36, (0.95, 0.9, 1.1), sub=2, jit=0.02, seed=8)
    nemes(acc, H, 1.08)
    crown_B2(acc, H)  # its black disc stays "x_black" = in-game part Head_1E1C22 (SphinxFXClient corona anchor)
    ring(acc, "s_lapis", H + P(0, 0.52, 0.6), 1.02, 0.08, 32, 0.0)
    for sx in (-1, 1):  # the mask's two face planes
        plate(acc, "x_mask", [H + P(0, -0.44, 0.38), H + P(sx * 0.36, -0.3, 0.3), H + P(sx * 0.36, -0.32, -0.1), H + P(0, -0.46, -0.05)], 0.06)
    snout = [H + P(0, -0.48, -0.05), H + P(0, -0.75, -0.18), H + P(0, -1.02, -0.26)]
    limb(acc, "x_mask", snout, [0.17, 0.13, 0.07], 6)
    for k, t in enumerate((0.3, 0.6)):
        ring(acc, "n_gold", snout[0].lerp(snout[2], t), 0.15 - k * 0.04, 0.025, 10, math.pi / 2 - 0.35)
    rock(acc, "x_mask", H + P(0, -1.04, -0.27), 0.06, seed=3)                                       # nose tip
    for sx in (-1, 1):
        e0, e1, e2 = H + P(sx * 0.18, -0.2, 0.36), H + P(sx * 0.42, -0.15, 0.36), H + P(sx * 0.36, -0.1, 1.05)   # tall ears
        plate(acc, "x_mask", [e0, e1, e2], 0.07)
        plate(acc, "s_lapis", [e0.lerp(e1, 0.2) + P(0, -0.04, 0.06), e0.lerp(e1, 0.8) + P(0, -0.04, 0.06), e2.lerp(e0.lerp(e1, 0.5), 0.15) + P(0, -0.04, 0)], 0.03)
        limb(acc, "n_gold", [e1, e2], [0.025, 0.015], 4)
        limb(acc, "n_gold", [e0, e2], [0.025, 0.015], 4)
        plate(acc, EYE, [H + P(sx * 0.08, -0.5, 0.14), H + P(sx * 0.27, -0.42, 0.2), H + P(sx * 0.25, -0.43, 0.13)], 0.03)   # glowing eyes
    plate(acc, "n_gold", [H + P(-0.3, -0.42, -0.12), H + P(0.3, -0.42, -0.12), H + P(0.2, -0.45, -0.3), H + P(-0.2, -0.45, -0.3)], 0.05)  # collar
    rock(acc, "x_mask", NECK + P(0, 0.05, 0.05), 0.24, (1, 1, 1.3), seed=9)                           # neck


def part_arm_up(acc, sx):
    s, e = SH[sx], EL[sx]
    limb(acc, SKIN, [s, e], [0.2, 0.16], 6)
    ring(acc, ARM, s.lerp(e, 0.55), 0.18, 0.04, 10, 0.4)


def part_arm_low(acc, sx):
    e, h = EL[sx], HAND[sx]
    limb(acc, SKIN, [e, h], [0.16, 0.13], 6)
    ring(acc, TRIM, e.lerp(h, 0.75), 0.15, 0.04, 10, 0.4)
    rock(acc, SKIN, h, 0.15, seed=3)
    if sx == 1:                                                                                   # sun glaive
        g = h
        limb(acc, "s_basalt", [g + P(0, 0.2, -2.8), g + P(0, -0.2, 2.2)], [0.07, 0.07], 6)
        for k in range(3):
            ring(acc, ARM, g + P(0, 0, -0.6 + k * 0.7), 0.1, 0.035, 8, math.pi / 2)
        ring(acc, TRIM, g + P(0, 0.0, -0.95), 0.1, 0.035, 8, math.pi / 2)
        top = g + P(0, -0.2, 2.2)
        blade(acc, ARM, "x_crack", top, top + P(0, -0.15, 1.3), 0.36, 0.08)
        blade(acc, ARM, "x_crack", top + P(0, 0, -0.1), top + P(0.0, -0.95, 0.55), 0.55, 0.08, side=V((0, 0, 1)))
    else:                                                                                         # eclipse orb over the palm
        o = h + P(-0.05, -0.15, 0.3)
        rock(acc, "x_crack", o, 0.2, seed=1, jit=0.0)
        ring(acc, "x_eclipse", o, 0.36, 0.025, 20, 0.5)
        ring(acc, "s_lapis", o, 0.44, 0.02, 20, 1.4)


def part_wing(acc, sx, seg):
    base, a1, a2 = WB[sx], WA1[sx], WA2[sx]
    if seg == "In":
        limb(acc, WCOL[1], [base, a1], [0.09 * SPAN, 0.07 * SPAN], 5)
    else:
        limb(acc, WCOL[1], [a1, a2], [0.07 * SPAN, 0.03 * SPAN], 5)
    n = 9
    for i in range(n):
        t = i / (n - 1)
        if (t < 0.5) != (seg == "In"):
            continue
        at = base.lerp(a1, min(1, t * 2)) if t < 0.5 else a1.lerp(a2, (t - 0.5) * 2)
        th = math.radians(-75 + 140 * t)
        d = V((sx * math.cos(th), 0.3 + BACK * 0.3, math.sin(th))).normalized()
        L = (1.5 + 2.9 * t) * SPAN
        leaf(acc, WCOL[0], at + P(0, 0.06, 0), d, L, 0.42 * SPAN, up=V((0, -1, 0)))
        leaf(acc, WCOL[2], at + d * L * 0.78 + P(0, 0.02, 0), d, L * 0.3, 0.3 * SPAN, up=V((0, -1, 0)))
        leaf(acc, WCOL[1], at + P(0, -0.04, 0), d, L * 0.58, 0.38 * SPAN, up=V((0, -1, 0)))
        if i % 2 == 0:
            leaf(acc, WCOL[2], at + P(0, -0.08, 0), d, L * 0.28, 0.3 * SPAN, up=V((0, -1, 0)))
    rock(acc, ARM, base if seg == "In" else a1, 0.13, seed=8)


def part_fore_up(acc, sx):
    a, b = FL[sx][0], FL[sx][1]
    limb(acc, BODY, [a, b], [0.55, 0.42], 7)
    plate(acc, ARM, [a + P(sx * 0.45, -0.3, 0.3), a + P(sx * 0.6, 0.3, 0.2), b + P(sx * 0.45, 0.1, 0.1), b + P(sx * 0.42, -0.35, 0.2)], 0.1)


def part_fore_low(acc, sx):
    b, c = FL[sx][1], FL[sx][2]
    limb(acc, BODY, [b, c], [0.42, 0.32], 7)
    for k, t in enumerate((0.55, 0.85)):
        ring(acc, ARM, b.lerp(c, t), 0.36 - k * 0.03, 0.07, 12, 0.25)
    for k, t in enumerate((0.3, 0.7)):
        ring(acc, "s_lapis", P(sx * 1.02, -1.75 + t * 0.4, 1.0 - t * 0.6), 0.36, 0.05, 12, 0.25)
    claw(acc, c + P(0, -0.3, 0.02), P(0, -1, 0), 4, "s_basalt", 0.42, 0.24)
    rock(acc, BODY, b, 0.4, seed=5)


def part_hind_up(acc, sx):
    a, b = HL[sx][0], HL[sx][1]
    limb(acc, BODY, [a, b], [0.55, 0.38], 7)


def part_hind_low(acc, sx):
    b, c, d = HL[sx][1], HL[sx][2], HL[sx][3]
    limb(acc, BODY, [b, c, d], [0.38, 0.28, 0.26], 7)
    ring(acc, ARM, c, 0.3, 0.06, 10, 0.0)
    claw(acc, d + P(0, -0.3, 0.0), P(0, -1, 0), 3, "s_basalt", 0.35, 0.22)
    rock(acc, BODY, b, 0.36, seed=6)


def part_tail1(acc):
    limb(acc, BODY, TAIL[:3], [0.24, 0.19, 0.14], 6)
    ring(acc, ARM, TAIL[1], 0.21, 0.04, 8, 0.4)


def part_tail2(acc):
    limb(acc, BODY, TAIL[2:], [0.14, 0.1, 0.06], 6)
    for i in (2, 3):
        ring(acc, ARM if i == 2 else TRIM, TAIL[i], [0, 0, 0.16, 0.12][i], 0.04, 8, 0.4)
    e = TAIL[-1]
    rock(acc, ARM, e + P(-0.05, -0.25, 0.15), 0.22, (0.8, 1.4, 0.6), seed=3)
    plate(acc, ARM, [e + P(-0.35, 0.05, -0.1), e + P(-0.4, 0.05, 0.45), e + P(0, 0.05, 0.6), e + P(0.4, 0.05, 0.45), e + P(0.35, 0.05, -0.1)], 0.06)
    plate(acc, "s_lapis", [e + P(-0.22, 0.0, 0.0), e + P(-0.25, 0.0, 0.35), e + P(0, 0.0, 0.45), e + P(0.25, 0.0, 0.35), e + P(0.22, 0.0, 0.0)], 0.07)
    eyes(acc, e + P(-0.05, -0.5, 0.2), 0.08, 0.04, "x_crack")


# ---------------------------------------------------------------- build
PIVOT = {}


def mkpart(name, fn, pivot, parent, *args):
    acc = Acc("x3" + name)
    fn(acc, *args)
    ob = new_ob("X3_" + name, mesh_from_acc("X3_" + name, acc, pivot))
    ob.parent = parent
    ob.location = pivot - PIVOT.get(parent.name, V((0, 0, 0)))
    PIVOT[ob.name] = V(pivot)
    return ob


def build_sphinx(at=V((0, 0, 0))):
    root = new_ob("X3_Root", None)
    PIVOT[root.name] = V((0, 0, 0))
    body = mkpart("Body", part_body, CHEST, root)
    torso = mkpart("Torso", part_torso, WAIST, body)
    mkpart("Head", part_head, NECK, torso)
    for sx, s in ((-1, "L"), (1, "R")):
        up = mkpart("Arm" + s + "_Up", part_arm_up, SH[sx], torso, sx)
        mkpart("Arm" + s + "_Low", part_arm_low, EL[sx], up, sx)
        wi = mkpart("Wing" + s + "_In", part_wing, WB[sx], body, sx, "In")
        mkpart("Wing" + s + "_Out", part_wing, WA1[sx], wi, sx, "Out")
        fu = mkpart("LegF" + s + "_Up", part_fore_up, FL[sx][0], body, sx)
        mkpart("LegF" + s + "_Low", part_fore_low, FL[sx][1], fu, sx)
        hu = mkpart("LegH" + s + "_Up", part_hind_up, HL[sx][0], body, sx)
        mkpart("LegH" + s + "_Low", part_hind_low, HL[sx][1], hu, sx)
    t1 = mkpart("Tail1", part_tail1, TAIL[0], body)
    mkpart("Tail2", part_tail2, TAIL[2], t1)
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
    acc = Acc("x3dais")
    dais3(acc, random.Random(43))
    hero(acc, -4.3, -3.8)
    new_ob("X3_Dais", mesh_from_acc("X3_Dais", acc))
    root = build_sphinx()
    w = bpy.data.worlds.get("B3C_World") or bpy.data.worlds.new("B3C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.62, 0.52, 0.42, 1.0)
    scn.world = w
    for name, energy, colour, rot in (("key", 4.4, (1.0, 0.94, 0.84), (52, 0, -38)), ("rim", 3.8, (1.0, 0.8, 0.55), (68, 0, 145)),
                                      ("fill", 2.0, (0.75, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("X3_" + name, bpy.data.lights.new("X3_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        sun.data.use_shadow = name == "key"
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("X3_Cam", bpy.data.cameras.new("X3_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam, root


def render_views(scn, cam):
    scn.render.resolution_x, scn.render.resolution_y = 1000, 1000
    for tag, off in (("front", V((-7.5, -17.0, 4.0))), ("side", V((19.0, -1.0, 3.2))), ("back", V((8.0, 17.0, 5.0)))):
        aim(cam, V((0, 0.2, 3.4)), off, 48)
        scn.render.filepath = os.path.join(OUT3, f"Boss3_final_{tag}.png")
        bpy.ops.render.render(write_still=True)


if not globals().get("SF_HELPERS_ONLY"):
    scn_, cam_, root_ = build_final()
    if globals().get("SF_RENDER", True):
        render_views(scn_, cam_)
    print("sphinx final built:", len([o for o in scn_.objects if o.name.startswith("X3_") and o.type == "MESH"]), "meshes")
