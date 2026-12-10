"""
Aetherspire Online - Floor 1 boss: ANCIENT MOSSBACK beetle (D2), version with SEPARATE PARTS (user 2026-12-11: "D2 looks good, remove the tree,
keep only flowers, and split the wings into parts so they really open like a beetle").
- sapling removed; the pink / violet caps are now real flowers (petals + stem), moss patches, hanging vines and spores stay.
- every moving piece is its own object with its origin on the hinge, in a parent chain (ready to rig / bake):
    D2_Root > Body, Head (the antler horns / mandibles are part of the head, not separate), ElytraL/R (hard wing cases, hinge at the outer front shoulder), Abdomen (the rear end, 7 segments, lifts when flying), HindWingL/R inner > outer (thin green wings, fold in two),
    legs: Leg<F|M|R><L|R>_Up > _Low (hinge at the hip / the knee)
- pose "closed": cases shut, wings folded away under them.  pose "open": cases lifted out and up, wings unfolded, mandibles apart.
Front = -Y, metres (x 2.85 = studs).  Run: exec(open(r"<repo>/Assets/Blender/scripts/boss1_beetle_d2.py", encoding="utf-8").read(), {})
Scene "Boss1BeetleD2"; renders Boss1Rework/Boss1_D2_parts_*.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B3_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss1_concepts3.py"), encoding="utf-8").read(), _ns)
V = Vector

S = dict(shell="n_wood", shellD="n_barkD2", trim="n_moss")
HEAD_H = P(0, -2.45, 2.4)
ELY_H = {sx: P(sx * 1.41, 0.0, 3.0) for sx in (-1, 1)}   # hinge on the OUTER edge near the shoulder: the seam edge lifts like a real beetle
WING_H = {sx: P(sx * 0.55, 0.5, 3.15) for sx in (-1, 1)}
WING_E1 = {sx: WING_H[sx] + P(sx * 2.7, -0.1, 0.1) for sx in (-1, 1)}
LEG_Y = {"F": -1.7, "M": -0.2, "R": 1.4}


ELY_Y0, ELY_LEN = -0.9, 6.0


def ely_pt(sx, u, v, off=0.0):
    """a point on the wing case: u 0..1 front to back, v 0 = seam .. 1 = outer edge. Thin curved shell, blunt shoulder, long tapering rear."""
    t = (u - 0.38) / (0.38 if u < 0.38 else 0.62)
    w = 1.65 * math.sqrt(max(0.0, 1 - abs(t) ** 2.2))
    h = 0.95 * max(0.0, 1 - abs(t) ** 2.0) ** 0.6
    z = 3.05 - 0.25 * u + h * max(0.0, math.cos(v * math.pi / 2)) ** 0.7 - off
    return V((sx * (0.06 + v * w), ELY_Y0 + u * ELY_LEN, z))


def ely_shell(acc, sx, col, N=22, M=9, thick=0.17):
    bm = bmesh.new()
    top = [[bm.verts.new(ely_pt(sx, 0.02 + 0.96 * i / N, j / M)) for j in range(M + 1)] for i in range(N + 1)]
    bot = [[bm.verts.new(ely_pt(sx, 0.02 + 0.96 * i / N, j / M, thick * (0.55 + 0.45 * (1 - j / M)))) for j in range(M + 1)] for i in range(N + 1)]
    for i in range(N):
        for j in range(M):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]))
    for i in range(N):
        bm.faces.new((top[i][0], bot[i][0], bot[i + 1][0], top[i + 1][0]))
        bm.faces.new((top[i + 1][M], bot[i + 1][M], bot[i][M], top[i][M]))
    for j in range(M):
        bm.faces.new((top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j]))
        bm.faces.new((top[N][j + 1], top[N][j], bot[N][j], bot[N][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    acc.add(col, bm)


def flower(acc, col, base, h, r=0.42, petals=6):
    top = base + P(0, 0, h)
    limb(acc, "n_scale", [base - P(0, 0, 0.15), top], [0.07, 0.05], 5)
    leaf(acc, "n_scaleL", base + P(0, 0, h * 0.4), P(0.9, 0.2, 0.35), 0.55, 0.24, up=P(0, 0, 1))
    leaf(acc, "n_scaleL", base + P(0, 0, h * 0.55), P(-0.9, -0.1, 0.35), 0.5, 0.22, up=P(0, 0, 1))
    for k in range(petals):
        a = k * TAU / petals
        leaf(acc, col, top, P(math.cos(a), math.sin(a), 0.5), r * 1.7, r * 0.75, up=P(0, 0, 1))
    rock(acc, "n_flameG", top + P(0, 0, 0.06), 0.13, (1, 1, 0.8), seed=2, jit=0.0)


# ------------------------------------------------------------------ part builders (world coordinates of the rest pose)
def b_body(acc, rng):
    rock(acc, S["shellD"], (0, 0.0, 2.6), 1.15, (1.0, 0.9, 0.7), seed=2)                      # middle body (the wings and the abdomen join here)
    rock(acc, S["shellD"], (0, -0.3, 1.9), 1.2, (0.9, 1.6, 0.5), seed=7)                      # chest underside
    rock(acc, S["shell"], (0, -1.3, 2.7), 1.35, (1.2, 0.95, 0.7), sub=2, jit=0.05, seed=3)   # pronotum
    for sx in (-1, 1):
        ridge(acc, S["trim"], [P(sx * 0.9, -2.0, 3.1), P(sx * 1.2, -1.2, 3.25), P(sx * 1.0, -0.5, 3.1)], 0.07)
    for sx, (fx, fy) in ((-1, (-0.6, -1.7)), (1, (0.7, -1.3))):                              # two flowers on the pronotum
        flower(acc, "w_pink" if sx < 0 else "w_spore", P(fx, fy, 3.25), 0.55, 0.32)
    for k in range(5):
        a = rng.uniform(0, TAU)
        rock(acc, "n_moss", (math.cos(a) * 0.9, -1.3 + math.sin(a) * 0.7, 3.25), 0.3, (1.3, 1.1, 0.35), seed=k)


def b_abdomen(acc, rng):
    """the rear end: 7 overlapping segments, shrinking to a tip that peeks out behind the closed cases; lifts when the wings spread"""
    for k in range(7):
        y = 0.55 + k * 0.78
        r = 1.28 - k * 0.1
        rock(acc, "n_barkD2" if k % 2 == 0 else S["shell"], (0, y, 2.75 - k * 0.05), r, (0.92, 0.62, 0.62), seed=k, jit=0.04)
        ridge(acc, "n_gnarl", [P(-r * 0.86, y + 0.32, 2.7 - k * 0.05), P(0, y + 0.32, 2.75 - k * 0.05 + r * 0.6), P(r * 0.86, y + 0.32, 2.7 - k * 0.05)], 0.04)
        for sx in (-1, 1):
            rock(acc, "n_gnarl", (sx * r * 0.88, y + 0.1, 2.45 - k * 0.05), 0.1, (1, 1.4, 0.8), seed=1, jit=0.0)   # breathing spots
    tip = P(0, 6.15, 2.45)
    rock(acc, S["shellD"], tip, 0.5, (0.8, 1.0, 0.7), seed=3)
    for sx in (-1, 1):
        spike(acc, "n_ivory", tip + P(sx * 0.2, 0.2, 0.1), tip + P(sx * 0.45, 1.0, 0.45), 0.06)
    rock(acc, "n_moss", P(0, 2.0, 3.35), 0.35, (1.3, 1.5, 0.3), seed=4)
    return P(0, 0.3, 2.9)


def b_head(acc, rng):
    rock(acc, S["shellD"], HEAD_H + P(0, -0.2, 0), 0.85, (1.05, 1.0, 0.8), sub=2, jit=0.04, seed=5)
    eyes(acc, HEAD_H + P(0, -0.92, 0.18), 0.45, 0.15, "n_flameG")
    for sx in (-1, 1):
        rock(acc, "n_moss", HEAD_H + P(sx * 0.3, -0.5, 0.65), 0.26, (1.2, 1.0, 0.45), seed=3)
        b_mandible(acc, sx)   # the antler horns grow out of the head: one piece (user 2026-12-11)


def b_mandible(acc, sx):
    base = HEAD_H + P(sx * 0.45, -0.5, 0.05)
    antler(acc, "n_gnarl", base, P(sx * 0.1, -1.0, 0.7), 3.3, 0.24, 3, side=-sx * 0.9, tipcol="n_flame", lift=0.45)
    rock(acc, "n_moss", base + P(sx * 0.05, -0.8, 0.3), 0.3, (1.2, 1.0, 0.5), seed=3)
    return base


def b_elytra(acc, sx, rng):
    ely_shell(acc, sx, S["shell"])
    for v in (0.0, 1.0):                                                                     # seam + outer rim trim
        ridge(acc, S["trim"], [ely_pt(sx, 0.03 + 0.94 * i / 24.0, v) + P(0, 0, 0.03) for i in range(25)], 0.06 if v == 0 else 0.045)
    for v in (0.2, 0.4, 0.6, 0.8):                                                           # grooves along the case, like a real beetle
        ridge(acc, "n_barkD2", [ely_pt(sx, 0.1 + 0.8 * i / 18.0, v) + P(0, 0, 0.025) for i in range(19)], 0.03)
    for k in range(14):                                                                      # moss patches
        u, v = rng.uniform(0.12, 0.85), rng.uniform(0.08, 0.85)
        rock(acc, "n_moss", ely_pt(sx, u, v) - P(0, 0, 0.05), rng.uniform(0.14, 0.32), (1.3, 1.2, 0.3), seed=k)
    spots = ((0.18, 0.3), (0.3, 0.6), (0.45, 0.25), (0.6, 0.55), (0.75, 0.35))
    for k, (u, v) in enumerate(spots):                                                       # flowers
        flower(acc, ("w_pink", "w_spore", "n_capC", "w_pink", "w_spore")[(k + (1 if sx > 0 else 0)) % 5], ely_pt(sx, u, v) - P(0, 0, 0.06),
               0.45 + 0.3 * (k % 3) * 0.5, 0.28 + 0.06 * (k % 2))
    for k in range(4):                                                                       # hanging vines along the outer edge
        u = 0.2 + k * 0.2
        e = ely_pt(sx, u, 1.0)
        limb(acc, "n_scale", [e, e + P(sx * 0.25, 0, -0.9), e + P(sx * 0.2, 0.1, -1.7 - 0.2 * k)], [0.06, 0.06, 0.03], 4)
        leaf(acc, "n_scaleL", e + P(sx * 0.25, 0, -1.0), P(sx * 0.3, 0, -1.0), 0.6, 0.3, up=P(0, 1, 0))
    return ELY_H[sx]


def b_wing_inner(acc, sx):
    H, E1 = WING_H[sx], WING_E1[sx]
    plate(acc, "n_wingT", [H + P(0, -0.35, 0), E1 + P(0, -0.7, 0), E1 + P(0, 1.7, 0), H + P(0, 1.5, 0)], 0.035)
    limb(acc, "n_barkD2", [H, E1], [0.1, 0.07], 5)
    for k, dy in enumerate((-0.5, 0.2, 0.9, 1.5)):
        ridge(acc, "n_gnarl", [H + P(0, 0.1, 0.03), E1 + P(0, dy, 0.03)], 0.03)
    ridge(acc, "n_flameG", [H + P(0, 1.45, 0.03), E1 + P(0, 1.65, 0.03)], 0.035)


def b_wing_outer(acc, sx):
    E1 = WING_E1[sx]
    E2 = E1 + P(sx * 3.1, 0.6, 0.15)
    plate(acc, "n_wingT", [E1 + P(0, -0.7, 0), E1 + P(sx * 1.6, -1.05, 0.03), E2, E1 + P(sx * 1.9, 2.1, 0.03), E1 + P(0, 1.7, 0)], 0.035)
    limb(acc, "n_barkD2", [E1, E2], [0.07, 0.015], 5)
    for k, t in enumerate((-0.9, -0.3, 0.4, 1.0, 1.6)):
        ridge(acc, "n_gnarl", [E1 + P(0, 0.1, 0.03), E1 + P(sx * (1.6 + 0.35 * (k % 2)), t + 0.3, 0.03)], 0.025)
    ridge(acc, "n_flameG", [E1 + P(0, 1.65, 0.03), E1 + P(sx * 1.9, 2.1, 0.03), E2], 0.03)
    return E1


def leg_pts(sx, key):
    idx = "FMR".index(key)
    y = LEG_Y[key]
    kx = 2.5 + 0.3 * idx
    return [P(sx * 1.0, y, 2.2), P(sx * kx, y - 0.3 - idx * 0.1, 3.1), P(sx * (kx + 0.8), y - 0.7, 1.5), P(sx * (kx + 1.0), y - 0.8, 0.14)]


def b_leg_up(acc, sx, key):
    p = leg_pts(sx, key)
    limb(acc, S["shell"], p[:2] + [p[1].lerp(p[2], 0.35)], [0.46, 0.4, 0.34], 7)
    ring(acc, S["trim"], p[1], 0.42, 0.06, 8, 0.0)
    rock(acc, S["shellD"], p[0], 0.5, (1, 1, 0.9), seed=3)
    return p[0]


def b_leg_low(acc, sx, key):
    p = leg_pts(sx, key)
    k0 = p[1].lerp(p[2], 0.35)
    limb(acc, S["shell"], [k0, p[2], p[3]], [0.34, 0.3, 0.2], 7)
    for k in range(3):
        a = p[2].lerp(p[3], 0.25 + 0.25 * k)
        spike(acc, "n_ivory", a, a + P(sx * 0.4, -0.15, 0.2), 0.07)
    rock(acc, S["shellD"], p[3] + P(0, -0.05, 0.05), 0.3, (1.0, 1.2, 0.55), seed=2, jit=0.03)
    claw(acc, p[3] + P(0, -0.25, 0.1), P(0, -1, 0), 3, L=0.45, spread=0.2)
    return p[1].lerp(p[2], 0.35)


# ------------------------------------------------------------------ object assembly
def mk(scn, name, acc, hinge, parent, parent_hinge, offx):
    verts, faces, mids, cols = [], [], [], []
    for col, (vs, fs) in acc.acc.items():
        base = len(verts)
        verts += [tuple(V(v) - V(hinge)) for v in vs]
        cols.append(col)
        for f in fs:
            faces.append(tuple(i + base for i in f))
            mids.append(len(cols) - 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for col in cols:
        me.materials.append(material(col))
    me.update()
    for poly, mi in zip(me.polygons, mids):
        poly.material_index = mi
    ob = bpy.data.objects.new(name, me)
    scn.collection.objects.link(ob)
    ob.parent = parent
    ob.location = (V(hinge) - V(parent_hinge)) if parent_hinge is not None else V(hinge) + V((offx, 0, 0))
    ob.rotation_mode = "XYZ"
    return ob


def build_beetle(scn, tag, offx, pose):
    rng = random.Random(41)
    pre = f"D2{tag}_"
    root = bpy.data.objects.new(pre + "Root", None)
    root.empty_display_type = "ARROWS"
    root.location = (offx, 0, 0)
    scn.collection.objects.link(root)
    ob = {}

    def part(name, builder_args, hinge, parent, parent_hinge):
        acc = Acc(pre + name)
        builder, args = builder_args
        builder(acc, *args)
        if not acc.acc:
            return None
        o = mk(scn, pre + name, acc, hinge, parent, parent_hinge, 0.0)
        ob[name] = o
        return o
    o_body = part("Body", (b_body, (rng,)), P(0, 0, 0), root, P(0, 0, 0))
    part("Abdomen", (b_abdomen, (rng,)), P(0, 0.3, 2.9), root, P(0, 0, 0))
    o_head = part("Head", (b_head, (rng,)), HEAD_H, root, P(0, 0, 0))
    for sx, s in ((-1, "L"), (1, "R")):
        mh = HEAD_H + P(sx * 0.45, -0.5, 0.05)
        part("Elytra" + s, (b_elytra, (sx, random.Random(50 + sx))), ELY_H[sx], root, P(0, 0, 0))
        wi = part("HindWing" + s + "_Inner", (b_wing_inner, (sx,)), WING_H[sx], root, P(0, 0, 0))
        part("HindWing" + s + "_Outer", (b_wing_outer, (sx,)), WING_E1[sx], wi, WING_H[sx])
        for key in "FMR":
            hip = leg_pts(sx, key)[0]
            up = part(f"Leg{key}{s}_Up", (b_leg_up, (sx, key)), hip, root, P(0, 0, 0))
            knee = leg_pts(sx, key)[1].lerp(leg_pts(sx, key)[2], 0.35)
            part(f"Leg{key}{s}_Low", (b_leg_low, (sx, key)), knee, up, hip)
    rad = math.radians
    for sx, s in ((-1, "L"), (1, "R")):
        e, wi, wo = ob["Elytra" + s], ob["HindWing" + s + "_Inner"], ob["HindWing" + s + "_Outer"]
        if pose == "open":
            ob["Abdomen"].rotation_euler = (rad(18), 0, 0)
            e.rotation_euler = (rad(14), sx * rad(46), -sx * rad(6))   # lifted diagonally up and back, not splayed flat out to the sides (user 2026-12-11)
            wi.rotation_euler = (0, -sx * rad(16), sx * rad(40))   # hind wings swept back and up, running along the same line as the raised cases (user 2026-12-11)
            wo.rotation_euler = (0, 0, 0)
        else:
            wi.rotation_euler = (0, 0, sx * rad(90))
            wo.rotation_euler = (0, 0, sx * rad(172))
            wi.scale = (1, 0.4, 1)   # the membrane also pleats lengthwise when it is folded away
    return root


def run(closeups=True):
    scn = bpy.data.scenes.get("Boss1BeetleD2") or bpy.data.scenes.new("Boss1BeetleD2")
    bpy.context.window.scene = scn
    for o in list(scn.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    rng = random.Random(7)
    for i in range(2):
        acc = Acc("d2dais")
        dais1(acc, rng)
        hero(acc, -3.9, -3.4)
        mk(scn, f"Dais{i}", acc, P(0, 0, 0), None, None, i * STEP)
    build_beetle(scn, "closed", 0.0, "closed")
    build_beetle(scn, "open", STEP, "open")
    scn.world = bpy.data.worlds.get("B1_World")
    for name, energy, colour, rot in (("key", 4.4, (1.0, 0.97, 0.88), (52, 0, -38)), ("rim", 4.2, (0.6, 1.0, 0.8), (68, 0, 145)),
                                      ("fill", 2.4, (0.85, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("D2_" + name, bpy.data.lights.new("D2_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("D2_Cam", bpy.data.cameras.new("D2_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 2000, 900
    aim(cam, V((STEP / 2, 0.5, 3.4)), V((-3, -42, 9.5)), 40)
    scn.render.filepath = os.path.join(OUT1, "Boss1_D2_parts_overview.png")
    bpy.ops.render.render(write_still=True)
    if closeups:
        scn.render.resolution_x, scn.render.resolution_y = 1100, 1000
        for tag, x, off, f in (("closed", 0.0, V((-7.5, -20.0, 5.0)), 50), ("open", STEP, V((-9.5, -20.0, 6.5)), 46)):
            aim(cam, V((x, 0.8, 3.4)), off, f)
            scn.render.filepath = os.path.join(OUT1, f"Boss1_D2_parts_{tag}.png")
            bpy.ops.render.render(write_still=True)
        aim(cam, V((STEP, 1.5, 3.8)), V((6.0, 20.0, 9.5)), 46)
        scn.render.filepath = os.path.join(OUT1, "Boss1_D2_parts_open_back.png")
        bpy.ops.render.render(write_still=True)
    print("rendered D2 parts")


if not globals().get("D2_HELPERS_ONLY"):
    run(bool(globals().get("B1_CLOSEUPS", True)))
