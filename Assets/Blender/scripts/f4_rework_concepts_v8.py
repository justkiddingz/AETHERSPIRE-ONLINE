"""
Aetherspire Online - FLOOR 4 full roster in the v6 style (user 2026-12-09: "v6 ลองปั้นให้ครบทุกตัว").
A Hoarstalker, B Rimeback, C Tuskmaw (v6 versions, unchanged) + three NEW anatomies:
D Rimecrane (ice heron, long legs + S-neck, ranged), E Drift Wyrm (arched burrowing worm, ring maw, melee), F Gloomwing (hovering aurora moth, ranged).
Output -> Assets/Blender/Floor4Rework/v8.
"""
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_v6 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_concepts_v6.py"), encoding="utf-8").read()
exec(_v6[:_v6.index("LINE6 = [")].replace('SCENE = "F4Rework6"', 'SCENE = "F4Rework8"').replace('"v6")', '"v8")'))
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v8")
os.makedirs(OUT, exist_ok=True)
SKIND = M("wSkinDark", (0.28, 0.32, 0.44), 0.9)
SKINW = M("wSkin", (0.46, 0.50, 0.62), 0.85)
WING = M("wingIce", (0.70, 0.88, 1.0), 0.3, 0, 0.25, 0.8)
WINGD = M("wingDeep", (0.30, 0.45, 0.78), 0.4, 0, 0.1)


# ================================================================ D  RIMECRANE
def rimecrane():
    tube([(0, 0.75, 1.55), (0, 0.05, 1.68), (0, -0.40, 1.88)], [(0.32, 0.30), (0.48, 0.50), (0.38, 0.38)], FUR_D, n=11, jit=0.02, name="body")
    for k in range(7):                                                           # breast ruff
        a = (k - 3) * 0.22
        tuft((math.sin(a) * 0.3, -0.45 - math.cos(a) * 0.05, 1.7 - abs(a) * 0.1), (math.sin(a) * 0.5, -0.3, -1), 0.5, 0.14, FUR_L)
    # S-curved neck, small head, spear beak
    P("Head")
    tube([(0, -0.40, 1.95), (0, -0.72, 2.40), (0, -0.40, 2.85), (0, -0.95, 3.20)], [0.17, 0.12, 0.10, 0.10], FUR, n=8, name="neck")
    for z in (2.2, 2.6):
        tuft((0, -0.55, z), (0, -0.3, -1), 0.35, 0.12, FUR_L)
    tube([(0, -0.95, 3.22), (0, -1.20, 3.18)], [(0.11, 0.12), (0.10, 0.10)], SLATE, n=8, name="head")
    horn((0, -1.20, 3.17), (0, -1, -0.12), 1.0, 0.075, BONEI, segs=5, n=6, name="beak")
    horn((0, -1.20, 3.12), (0, -1, -0.30), 0.85, 0.05, ICE, segs=5, n=5, name="lowerbeak")
    for k in range(5):
        crystal((0, -1.5 - 0.12 * k, 3.11 - 0.03 * k), (0, -0.2, -1), 0.1, 0.02, BONEI, 4)
    for s in (-1, 1):
        eye((s * 0.09, -1.10, 3.27), 0.05, GLOWC, (s * 0.5, -1, 0), glow=True, slant=0.5)
        blade((s * 0.05, -1.0, 3.34), (s * 0.5, 0.9, 0.45), (0, 0, 1), 0.55, 0.06, ICE, th=0.03)          # icicle crest
    for k in range(5):
        blade((0, -0.95 + 0.06 * k, 3.34 - 0.0), (0, 0.9, 0.5 - 0.1 * k), (1, 0, 0), 0.45 - 0.04 * k, 0.05, ICE_D, th=0.03)
    ball((0, -0.48, 2.0), (0.10, 0.07, 0.14), GLOWC, 1, name="throat")
    # mantled wings: bone arm + layered feather rows, ice-tipped
    for s in (-1, 1):
        P("Wing", s)
        horn((s * 0.50, -0.10, 2.05), (s * 0.45, 0.65, -0.15), 1.1, 0.07, BONEI, bend=(s * 0.06, 0.45, -0.55), segs=5, n=6, name="wingarm")
        for r, (ln, wd, dz) in enumerate(((1.8, 0.30, 0.0), (1.55, 0.34, -0.16), (1.3, 0.34, -0.32), (1.0, 0.30, -0.48))):
            for k in range(5):
                x0 = s * (0.46 + k * 0.10)
                blade((x0, 0.0 + 0.16 * k, 2.05 + dz), (s * (0.10 + 0.05 * k), 0.9, -0.55 - 0.05 * k), (s, 0, 0), ln * (1 - k * 0.07), wd, FUR_D if r % 2 else FUR, th=0.04, belly=0.4)
        for k in range(5):
            x0 = s * (0.55 + k * 0.10)
            crystal((x0, 1.3 + 0.18 * k, 1.35 - 0.12 * k), (s * 0.1, 0.8, -0.7), 0.38, 0.05, ICE, 4)
    P("Tail")
    # tail feathers
    for k in range(5):
        a = (k - 2) * 0.25
        blade((math.sin(a) * 0.15, 0.78, 1.55), (math.sin(a) * 0.7, 1, -0.45), (1, 0, 0), 1.1 - abs(k - 2) * 0.12, 0.18, FUR if k % 2 else FUR_D, th=0.04)
    # long digitigrade stilt legs
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.25, 0.25, 1.50), (s * 0.30, -0.05, 0.98), (s * 0.30, 0.42, 0.55), (s * 0.30, 0.15, 0.04)], [(0.17, 0.16), (0.09, 0.08), (0.06, 0.06), (0.045, 0.045)], SLATE, n=7, name="leg")
        ball((s * 0.30, -0.05, 0.98), 0.10, ICE_D, 1, name="knee")
        for z in (1.3, 1.1):
            tuft((s * 0.36, 0.2, z), (s * 0.3, 0.4, -1), 0.3, 0.09, FUR)
        for k in (-1, 0, 1):
            horn((s * 0.30, 0.12, 0.05), (k * 0.4, -1, -0.05), 0.42, 0.028, BONEI)
        horn((s * 0.30, 0.18, 0.05), (0, 1, 0.1), 0.2, 0.025, BONEI)


# ================================================================ E  DRIFT WYRM
def driftwyrm():
    pts = [(0, 3.0, 0.05), (0, 2.2, 0.55), (0, 1.3, 1.25), (0, 0.3, 1.70), (0, -0.55, 1.45), (0, -1.05, 0.85), (0, -1.30, 0.50)]
    rad = [(0.22, 0.20), (0.42, 0.38), (0.58, 0.52), (0.60, 0.54), (0.55, 0.50), (0.50, 0.46), (0.46, 0.44)]
    tube(pts, rad, SKIND, n=12, jit=0.02, name="wyrm")
    P("Body")
    for i in (1, 2, 3, 4, 5):                                   # armour bands: segmented, ice grown between
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        d = (b - a)
        for t in (0.0, 0.5):
            c = a + d * t
            ring_r = (rad[i][0] + (rad[i + 1][0] - rad[i][0]) * t) * 1.04
            torus(c, ring_r, 0.07, GLAC if i % 2 else SLATE, normal=d, n=18, m=5, name="band")
    for i in range(10):                                         # dorsal ice fins along the arch
        t = i / 9
        k = min(5, int(t * 5.99))
        a, b = Vector(pts[k]), Vector(pts[k + 1])
        p = a.lerp(b, (t * 6 - k) if k < 5 else 0.5)
        up = V(0, 0.3, 1) if k < 4 else V(0, -0.5, 0.8)
        blade(p + V(0, 0, 0.45), up, (1, 0, 0), 0.5 + 0.35 * math.sin(math.pi * t), 0.22, GLAC if i % 2 else ICE, th=0.1, belly=0.45)
    for s in (-1, 1):                                           # digging fore-claws
        P("Arm", s)
        tube([(s * 0.5, -0.45, 1.25), (s * 0.85, -0.85, 0.75), (s * 0.95, -1.25, 0.18)], [0.17, 0.15, 0.12], SKIND, n=8, name="foreleg")
        for k in (-1, 0, 1):
            horn((s * 0.95 + k * 0.09, -1.28, 0.14), (k * 0.2, -1, -0.2), 0.5, 0.05, BONEI, bend=(0, -0.1, -0.12))
        for z in (1.0, 0.6):
            tuft((s * 0.75, -0.7, z + 0.1), (s * 0.5, 0.0, -1), 0.3, 0.1, FUR)
    # head: ring mouth with inward teeth
    P("Head")
    hd = V(0, -0.8, -0.5)
    hc = V(0, -1.42, 0.52)
    torus(hc, 0.50, 0.11, SLATE, normal=hd, n=24, m=6, name="lips")
    for k in range(12):
        t = math.tau * k / 12
        a, b = _basis(hd)
        radial = a * math.cos(t) + b * math.sin(t)
        crystal(hc + radial * 0.46, -radial + hd * 0.35, 0.40, 0.055, BONEI, 4)
    for k in range(8):
        t = math.tau * (k + 0.5) / 8
        a, b = _basis(hd)
        radial = a * math.cos(t) + b * math.sin(t)
        crystal(hc + radial * 0.34 + hd * 0.15, -radial * 0.8 + hd * 0.4, 0.28, 0.04, ICE, 4)
    ball(hc + hd * 0.1, (0.32, 0.32, 0.18), INK, 1, name="throat")
    ball(hc + hd * 0.18, (0.18, 0.18, 0.08), GLOWC, 1, name="throatglow")
    for s in (-1, 1):
        for k in range(2):
            eye((s * (0.22 + 0.13 * k), -0.85 - 0.15 * k, 1.12 - 0.1 * k + 0.0), 0.06 - 0.01 * k, GLOWC, (s * 0.6, -0.8, 0.3), glow=True, slant=0.4)
        blade((s * 0.22, -0.8, 1.22), (s * 0.7, -0.5, 0.2), (0, 0, 1), 0.4, 0.09, SLATE, th=0.07)
        horn((s * 0.3, -0.7, 1.15), (s * 0.7, -0.4, 0.6), 0.55, 0.07, BONEI, bend=(s * 0.15, -0.1, 0.1), segs=4, n=6)
    for k in range(6):                                          # frost barbels
        x = (k - 2.5) * 0.16
        horn((x, -1.55, 0.05), (x * 0.4, -0.2, -1), 0.28, 0.025, ICE)
    P("Tail")
    crystal((0, 3.0, 0.2), (0, 1, 0.6), 0.45, 0.07, ICE, 5)      # tail tip


# ================================================================ F  GLOOMWING
def gloomwing():
    tube([(0, 0.15, 1.30), (0, 0.0, 1.90), (0, -0.10, 2.45)], [(0.24, 0.24), (0.32, 0.32), (0.26, 0.26)], FUR, n=10, jit=0.015, name="thorax")
    tube([(0, 0.15, 1.30), (0, 0.65, 0.95), (0, 1.20, 0.62), (0, 1.70, 0.40)], [(0.22, 0.22), (0.20, 0.20), (0.14, 0.14), (0.03, 0.03)], FUR_D, n=9, name="abdomen")
    for i, (y, z) in enumerate(((0.45, 1.08), (0.80, 0.84), (1.15, 0.66))):
        torus((0, y, z), 0.22 - i * 0.03, 0.04, ICE, normal=(0, 0.6, -0.5), n=14, m=5, name="seg")
    for k in range(8):                                          # frost fur ruff
        a = (k - 3.5) * 0.28
        tuft((math.sin(a) * 0.3, -0.3 - math.cos(a) * 0.1, 2.35), (math.sin(a), -0.5, -0.5), 0.45, 0.13, FUR_L)
    P("Head")
    ball((0, -0.22, 2.68), (0.20, 0.18, 0.18), FUR_D, 2, name="head")
    for s in (-1, 1):
        ball((s * 0.13, -0.36, 2.72), (0.10, 0.07, 0.11), GLOWC, 1, name="compound")
        horn((s * 0.08, -0.25, 2.82), (s * 0.5, -0.1, 1), 0.85, 0.03, BONEI, bend=(s * 0.3, -0.35, 0.1), segs=6, n=5, name="antenna")
        for k in range(6):                                      # feathered antennae
            t = 0.2 + k * 0.13
            p = V(s * 0.08, -0.25, 2.82) + V(s * 0.5, -0.1, 1).normalized() * 0.85 * t + V(s * 0.3, -0.35, 0.1) * t * t
            blade(p, (s * 0.2, -0.3, 0.1), (0, 0, 1), 0.28 - k * 0.025, 0.03, ICE, th=0.015)
            blade(p, (s * 0.2, 0.3, 0.1), (0, 0, 1), 0.28 - k * 0.025, 0.03, ICE, th=0.015)
    horn((0, -0.38, 2.62), (0, -1, -0.5), 0.35, 0.03, BONEI, bend=(0, -0.05, -0.15), segs=4, n=5, name="proboscis")
    # wings: big forewing + hindwing, glowing veins, eye-spots
    for s in (-1, 1):
        P("Wing", s)
        blade((s * 0.22, 0.05, 2.30), (s * 1, 0.25, 0.45), (0, 0, 1), 2.4, 1.15, WING, th=0.03, belly=0.45)
        blade((s * 0.22, 0.12, 2.0), (s * 0.85, 0.65, -0.35), (0, 0, 1), 1.8, 0.85, WINGD, th=0.03, belly=0.4)
        for t, dz in ((0.55, 0.35), (1.15, 0.5), (1.75, 0.55)):                 # veins
            tube([(s * 0.25, 0.05, 2.28), (s * t, 0.15, 2.42 + dz * 0.0 + 0.3 * t), (s * (t + 0.45), 0.3, 2.45 + 0.35 * t)], [0.022] * 3, GLOWC, n=4, name="vein")
        tube([(s * 0.25, 0.1, 2.0), (s * 0.9, 0.55, 1.75), (s * 1.5, 0.95, 1.55)], [0.02] * 3, GLOWC, n=4, name="vein")
        ball((s * 1.25, 0.18, 2.62), (0.30, 0.03, 0.22), GLOWC, 2, name="eyespot")
        ball((s * 1.25, 0.16, 2.62), (0.14, 0.04, 0.10), INK, 1, name="eyespotpupil")
        for k in range(6):                                                      # frosted scale fringe on wing edge
            crystal((s * (1.5 + k * 0.17), 0.45 + k * 0.05, 2.52 + k * 0.05 - 0.2), (s * 0.4, 0.2, 1), 0.22, 0.03, ICE, 4)
    # dangling legs
    for s in (-1, 1):
        P("Leg", s)
        for i, x in enumerate((0.1, 0.18, 0.24)):
            tube([(s * x * 0.5, -0.10, 1.95 - 0.1 * i), (s * x, -0.25, 1.45 - 0.15 * i), (s * x * 1.1, -0.45, 1.0 - 0.15 * i)], [0.04, 0.03, 0.02], SLATE, n=5, name="leg")


ROW = [(hoarstalker, "A_Hoarstalker", -5.6, 6.5, 14, "A  HOARSTALKER", "predator stalker - ranged"),
       (rimeback, "B_Rimeback", 0.0, 6.5, 22, "B  RIMEBACK", "glacier-shell crab - melee"),
       (tuskmaw, "C_Tuskmaw", 5.6, 6.5, -18, "C  TUSKMAW", "tusked brute - tank"),
       (rimecrane, "D_Rimecrane", -5.6, -2.5, 12, "D  RIMECRANE", "ice heron - ranged"),
       (driftwyrm, "E_Driftwyrm", 0.0, -2.5, 18, "E  DRIFT WYRM", "arched burrower - melee"),
       (gloomwing, "F_Gloomwing", 5.6, -2.5, 0, "F  GLOOMWING", "aurora moth - ranged caster")]
for fn, name, x, y, yaw, lab, sub in ROW:
    start(name, x, y, yaw)
    fn()
CUR["root"] = None


def link(o):
    sc.collection.objects.link(o)
    return o


def flat(name, verts, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [tuple(range(len(verts)))])
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def label(name, text, x, y, size, mat):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x = text, size, "CENTER"
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    o.location = (x, y, 0.12)
    o.rotation_euler = (math.radians(52), 0, 0)


floor_m = M("s8Floor", (0.30, 0.37, 0.48), 0.9)
pad_m = M("s8Pad", (0.55, 0.65, 0.78), 0.9)
title_m = M("s8Title", (1.0, 1.0, 1.0), 0.5, 0, 1.2)
flat("STAGE_ground", [(-60, -40, -0.02), (60, -40, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in ROW:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 2.7, y + math.sin(TAU * i / 48) * 2.7, 0.0) for i in range(48)], pad_m)
    label("STAGE_l_" + name, lab, x, y - 3.9, 0.34, title_m)
    label("STAGE_s_" + name, sub, x, y - 4.4, 0.22, title_m)
world = sc.world or bpy.data.worlds.new("F4R8_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.35, 0.45, 0.62, 1)
bg.inputs[1].default_value = 0.9
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 3.6, (1.0, 0.96, 0.9)), ("STAGE_fill", (68, 0, 50), 1.0, (0.7, 0.82, 1.0)),
                               ("STAGE_rim", (55, 0, 160), 3.0, (0.6, 0.88, 1.0))):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy, ld.color, ld.angle = energy, col, math.radians(8)
    link(bpy.data.objects.new(name, ld)).rotation_euler = [math.radians(a) for a in rot]
sc.view_settings.view_transform = "Standard"


def camera(name, target, dist, elev, lens, az=0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    o = link(bpy.data.objects.new(name, cd))
    t, e, a = Vector(target), math.radians(elev), math.radians(az)
    o.location = t + V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)) * dist
    o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def shot(cam, file, w, h, only=None):
    if globals().get("NO_RENDER"):
        return
    names = [r[1] for r in ROW]
    for o in sc.objects:
        top = o.parent.name if o.parent else o.name
        owner = next((n for n in names if top == n or o.name.endswith("_" + n)), None)
        o.hide_render = bool(only and owner and owner not in only)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True, scene=sc.name)


shot(camera("cam_all", (0, 2.0, 1.7), 36, 20, 50), "roster_all.png", 2600, 1500)
for nm, tx, ty, az, tz in (("D_Rimecrane", -5.6, -2.5, 20, 1.7), ("E_Driftwyrm", 0.0, -2.5, 22, 1.0), ("F_Gloomwing", 5.6, -2.5, -15, 1.7)):
    shot(camera("cam_" + nm, (tx, ty - 0.3, tz), 14.5, 10, 50, az), "close_%s.png" % nm, 1500, 1100, [nm])
for o in sc.objects:
    o.hide_render = False
print("F4 v8 built")
