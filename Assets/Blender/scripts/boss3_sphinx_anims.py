"""
Aetherspire Online - Floor 3 boss ECLIPSE SPHINX: every clip on the jointed final model (boss3_sphinx_final.py), with the skill
areas drawn at real game size (Floor 1 sizes, user rule for floors 1-3). Name + skills approved by the user 2026-12-11.
  Idle, Walk, Run, GlaiveSweep (basic), EclipseSweep, SunfallSequence, WingGale, DyingSun, MirageCourt, Death
Idle / Walk / Run are IN PLACE (the game moves the model).
Side panel N > "Sphinx": one Play button per clip, cameras, labels. Red = warning, dark fill = time left, white = hit,
green = safe, blue block = player.
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss3_sphinx_anims.py", encoding="utf-8").read(), {})   (scene "Boss3SphinxAnims")
Clip table -> Boss3Rework/sphinx_clips.json
"""
import bpy, bmesh, math, os, random, json
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["SF_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_sphinx_final.py"), encoding="utf-8").read(), _ns)
# zone / label / key helpers from the Floor 2 preview, kept in their own namespace
Z = {"B2MM_HELPERS_ONLY": True}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_mantis_moves.py"), encoding="utf-8").read(), Z)
key, vis, face_yaw, fwd, flat_mat, shape_mesh, txt, zone, label = (Z[n] for n in
    ("key", "vis", "face_yaw", "fwd", "flat_mat", "shape_mesh", "txt", "zone", "label"))
V = Vector
SCENE = "Boss3SphinxAnims"
rad = math.radians
ST = 1 / 2.85
FPS = 24


def sec(s):
    return int(round(s * FPS))


# areas (studs -> metres) = Floor 1 sizes;  warnings (s)
ARC_A, ARC_L = 100, 15 * ST            # basic Glaive Sweep
SWEEP_A, SWEEP_CONE, SWEEP_L = 270, 60, 48 * ST
SUN_R = 11 * ST                        # Sunfall circles (AoE radius 11)
LINE_W = 7 * ST                        # Wing Gale band thickness
GAP_W = 16 * ST
SAFE_R0, SAFE_R1 = 18 * ST, 7 * ST     # Dying Sun circles shrink
CONE_A, CONE_L = 70, 48 * ST           # Mirage Court cones
ARENA_R = 69 * ST
W_SWEEP, ROT_SWEEP, W_SUN, W_GALE, T_GALE, W_DYING, W_MIRAGE = 1.6, 2.4, 2.0, 1.2, 2.2, 4.0, 2.4

CLIPS, O, BEATS = {}, {}, {}


def R(n, f, x=0.0, y=0.0, z=0.0):
    key(O[n], f, rot=(rad(x), rad(y), rad(z)))


JOINTS = ["Body", "Torso", "Head", "Tail1", "Tail2"] + [f"Arm{s}_{p}" for s in "LR" for p in ("Up", "Low")] + \
         [f"Wing{s}_{p}" for s in "LR" for p in ("In", "Out")] + [f"Leg{fh}{s}_{p}" for fh in "FH" for s in "LR" for p in ("Up", "Low")]


def rest(f, loc=(0, 0, 0), yaw=0.0):
    key(O["Root"], f, loc=loc, rot=(0, 0, yaw))
    for j in JOINTS:
        R(j, f)


def lift(sx, deg):            # Y rotation that raises an arm / wing on side sx
    return deg if sx < 0 else -deg


def fold(sx, deg):            # Z rotation that sweeps a wing back
    return sx * deg


SIDES = (("L", -1), ("R", 1))


def wings(f, up=0.0, back=0.0, out_up=0.0, out_back=0.0):
    for s, sx in SIDES:
        R(f"Wing{s}_In", f, y=lift(sx, up), z=fold(sx, back))
        R(f"Wing{s}_Out", f, y=lift(sx, out_up), z=fold(sx, out_back))


def gait(f0, period, cycles, amp, knee, bob, wing_up=0.0, wing_back=35.0):
    """diagonal pairs: FL + HR, FR + HL; X rotation: negative = leg forward"""
    pairs = {("F", "L"): 0, ("H", "R"): 0, ("F", "R"): 1, ("H", "L"): 1}
    for c in range(cycles + 1):
        for half in (0, 1):
            f = f0 + c * period + half * period // 2
            if c == cycles and half == 1:
                break
            for (fh, s), g in pairs.items():
                fwd_ = (half + g) % 2 == 0
                R(f"Leg{fh}{s}_Up", f, x=-amp if fwd_ else amp)
                R(f"Leg{fh}{s}_Low", f, x=knee if fwd_ else 0)
            key(O["Root"], f, loc=(0, 0, bob if half == 0 else 0), rot=(0, 0, 0))
            R("Body", f, y=2 if half else -2)
            R("Torso", f, x=2, z=-4 if half else 4)
            R("Tail1", f, z=10 if half else -10)
            R("Tail2", f, z=-14 if half else 14)
            wings(f, up=wing_up + (3 if half else -3), back=wing_back, out_back=wing_back * 0.6)
    return f0 + cycles * period


def seal(f1):
    """key EVERY joint (and the root) at the clip's last frame with its held value, so nothing drifts toward the
    next clip's first pose (the idle leg twitch, user 2026-12-11)"""
    sc = bpy.context.window.scene
    sc.frame_set(f1)
    for ob in [O["Root"]] + [O[j] for j in JOINTS]:
        ob.keyframe_insert("location", frame=f1)
        ob.keyframe_insert("rotation_euler", frame=f1)


# ---------------------------------------------------------------- clips
def c_idle(pl, f0):
    f1 = f0 + 60
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    for f, s in ((f0, 0), (f0 + 30, 1), (f1, 0)):
        R("Body", f, x=-1.5 * s)
        R("Torso", f, x=-3 * s)
        R("Head", f, x=-4 * s, z=8 * s)
        R("ArmL_Up", f, y=lift(-1, 5 * s))
        R("ArmR_Low", f, x=-4 * s)
        R("Tail1", f, z=-12 + 24 * s)
        R("Tail2", f, z=18 - 36 * s, x=-8 * s)
        wings(f, up=6 * s, back=-3 * s, out_up=4 * s)
    CLIPS["Idle"] = (f0, f1, "Idle (breathing, loop)")
    label("Idle", "ECLIPSE SPHINX  -  idle", f0, f1)


def c_walk(pl, f0):
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    f1 = gait(f0, 32, 2, 16, 30, 0.06)
    for f in range(f0, f1 + 1, 16):
        R("Head", f, z=5 if (f - f0) % 32 else -5)
    CLIPS["Walk"] = (f0, f1, "Walk (loop, in place, wings folded)")
    label("Walk", "WALK  (in place - the game moves it)", f0, f1)


def c_run(pl, f0):
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    f1 = gait(f0, 18, 3, 30, 55, 0.22, wing_up=12, wing_back=15)
    for f in range(f0, f1 + 1, 9):
        R("Torso", f, x=14)
        R("Head", f, x=-10)
        R("ArmR_Up", f, z=25)
        R("ArmR_Low", f, x=55)          # glaive held low, pointing forward
    CLIPS["Run"] = (f0, f1, "Run (loop, wings half open)")
    label("Run", "RUN  (in place, wings half open)", f0, f1)


def c_glaive(pl, f0):
    f1 = f0 + 54
    hit = f0 + 22
    rest(f0)
    key(pl, f0, loc=(0.6, -4.6, 0))
    R("Torso", f0 + 12, x=-6, z=38)           # wind up: twist right, glaive cocked back
    R("ArmR_Up", f0 + 12, y=lift(1, 55), z=25)
    R("ArmR_Low", f0 + 12, x=-35)
    R("Head", f0 + 12, z=-10)
    R("Torso", hit, x=10, z=-42)              # slash across the front
    R("ArmR_Up", hit, y=lift(1, 5), z=-45)
    R("ArmR_Low", hit, x=75)
    R("Head", hit, z=12)
    R("Body", hit, x=4)
    R("LegFL_Up", hit, x=-12)
    R("LegFR_Up", hit, x=-6)
    for j in ("Torso", "ArmR_Up", "ArmR_Low", "Head", "Body", "LegFL_Up", "LegFR_Up"):
        R(j, hit + 8, **({"x": 10, "z": -40} if j == "Torso" else {}))
        R(j, f1)
    wings(f0 + 12, up=10, back=-8)
    wings(hit, up=-6, back=10)
    wings(f1)
    zone("Z_Glaive", "sector", ARC_L, ARC_A, (0, 0, 0), 0.0, hit, hit, flash=7, fill=False)
    BEATS["GlaiveSweep"] = dict(start=f0, hit=hit, end=f1)
    CLIPS["GlaiveSweep"] = (f0, f1, "Basic: Glaive Sweep (1 slash)")
    label("GlaiveSweep", "GLAIVE SWEEP  (basic)  -  one front arc 100 deg x 15 studs, no warning", f0, f1)


def c_sweep(pl, f0):
    w, r = sec(W_SWEEP), sec(ROT_SWEEP)
    c = 0.0                                    # centre of the 270-degree area = boss front; gap behind
    a0, a1 = c - rad(SWEEP_A / 2 - SWEEP_CONE / 2), c + rad(SWEEP_A / 2 - SWEEP_CONE / 2)
    warn = f0 + 6
    go = warn + w
    end = go + r
    f1 = end + 26
    rest(f0)
    key(O["Root"], warn, rot=(0, 0, 0))
    key(O["Root"], go - 6, rot=(0, 0, a0 - rad(20)))          # turns to the start edge
    key(O["Root"], end, rot=(0, 0, a1 + rad(10)))             # follows the cone round
    key(O["Root"], f1, rot=(0, 0, a1 + rad(10)))
    for f, cr, ar, gl in ((warn, 0, 0, 0), (go - 6, 12, 85, 80), (end, 12, 85, 80), (f1, 0, 0, 0)):
        R("Body", f, x=cr * 0.3)
        R("Torso", f, x=cr, z=-cr * 2)
        R("ArmR_Up", f, y=lift(1, ar * 0.4), z=-ar * 0.5)
        R("ArmR_Low", f, x=gl)                  # glaive held flat, blade leading
        R("ArmL_Up", f, y=lift(-1, ar * 0.5))
        R("Head", f, x=-cr * 0.5)
        wings(f, up=cr * 1.5, back=-cr)
    for f in range(go, end, 8):
        R("Tail1", f, z=-25)
    R("Tail1", f1)
    zone("Z_SweepArea", "sector", SWEEP_L, SWEEP_A, (0, 0, 0), c, warn, go, flash=0)
    cone = Z["new_ob"]("Z_SweepCone", shape_mesh("Z_SweepCone", "sector", SWEEP_L, SWEEP_CONE, 0.08))
    cone.data.materials.append(Z["HIT"])
    prefs = bpy.context.preferences.edit
    prefs.keyframe_new_interpolation_type = "LINEAR"          # steady spin
    key(cone, go, rot=(0, 0, a0))
    key(cone, end, rot=(0, 0, a1))
    prefs.keyframe_new_interpolation_type = "BEZIER"
    vis(cone, [(go, end + 2)])
    arrow = txt("START  >>>  rotates  >>>", tuple(fwd(a0) * 9 + V((0, 0, 0.1))), 0.8, flat=True, name="T_SweepStart")
    arrow.rotation_euler = (0, 0, a0 + math.pi / 2)
    vis(arrow, [(warn, go)])
    safe = txt("SAFE (behind)", (0, 6.5, 0.1), 1.0, flat=True, name="T_SweepSafe")
    vis(safe, [(warn, end + 2)])
    key(pl, f0, loc=(-3.5, -8, 0))
    key(pl, warn + 10, loc=(-3.5, -8, 0))
    key(pl, go - 2, loc=(-2.0, 7.0, 0))
    key(pl, f1, loc=(-2.0, 7.0, 0))
    BEATS["EclipseSweep"] = dict(start=f0, warn=warn, go=go, end=end, f1=f1)
    CLIPS["EclipseSweep"] = (f0, f1, "Skill 1: Eclipse Sweep (rotating cone)")
    label("EclipseSweep", f"ECLIPSE SWEEP  -  cone 60 deg x 48 studs ROTATES through 270 deg  (warn {W_SWEEP}s, spin {ROT_SWEEP}s)", f0, f1)


def c_sunfall(pl, f0):
    w = sec(W_SUN)
    pts = [V((-4.5, -9, 0)), V((-0.5, -10.5, 0)), V((3.8, -9.5, 0)), V((6.5, -6.0, 0))]
    marks = [f0 + 10 + k * 9 for k in range(4)]                 # each circle drops where the player is
    hits = [marks[0] + w + k * 12 for k in range(4)]             # bursts IN ORDER 1-2-3-4
    f1 = hits[-1] + 30
    rest(f0)
    for k, p in enumerate(pts):
        key(pl, marks[k] - 4, loc=p)
        key(pl, marks[k] + 2, loc=p)
    key(pl, hits[0] - 2, loc=pts[3] + V((0.5, 0.5, 0)))
    key(pl, hits[0] + 4, loc=pts[3] + V((0.5, 0.5, 0)))
    key(pl, hits[0] + 14, loc=pts[0])                            # walks into circle 1 after it burst
    key(pl, f1, loc=pts[0])
    R("Torso", f0 + 8, x=-14)                                    # orb raised to the sky
    R("Head", f0 + 8, x=-20)
    R("ArmL_Up", f0 + 8, y=lift(-1, 70))
    R("ArmL_Low", f0 + 8, y=lift(-1, 20))
    R("ArmR_Low", f0 + 8, x=-20)
    wings(f0 + 8, up=14, back=-10)
    for k, h in enumerate(hits):
        R("ArmL_Up", h - 3, y=lift(-1, 70))
        R("ArmL_Up", h + 2, y=lift(-1, 55))                     # pulse per burst
        R("Body", h, x=-2 if k % 2 else 2)
    for j in ("Torso", "Head", "ArmL_Up", "ArmL_Low", "ArmR_Low", "Body"):
        R(j, f1)
    wings(f1)
    for k, p in enumerate(pts):
        zone(f"Z_Sun{k}", "disc", SUN_R, 0, tuple(p), 0.0, marks[k], hits[k], flash=7)
        n = txt(str(k + 1), tuple(p + V((0, -0.5, 0.12))), 1.8, flat=True, name=f"T_Sun{k}")
        vis(n, [(marks[k], hits[k])])
    BEATS["SunfallSequence"] = dict(start=f0, marks=marks, hits=hits, end=f1)
    CLIPS["SunfallSequence"] = (f0, f1, "Skill 2: Sunfall Sequence (1-2-3-4)")
    label("SunfallSequence", f"SUNFALL SEQUENCE  -  4 circles r11 drop on you, burst in order 1-2-3-4  (first {W_SUN}s)", f0, f1)


def slab(name, w, l, h, mat):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= l
        v.co.z = (v.co.z + 0.5) * h
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = Z["new_ob"](name, me)
    ob.data.materials.append(mat)
    return ob


def gale_wave(tag, f_warn, f_go, f_end, axis, gap_c):
    """a band LINE_W thick sweeps across the arena; one gap GAP_W wide (centre gap_c on the other axis)"""
    D = ARENA_R * 2
    green = flat_mat("X_SafeLane", (0.1, 0.85, 0.35), 0.8, 0.6)
    wall = flat_mat("X_GaleWall", (1.0, 0.55, 0.45), 0.55, 1.6)
    for side in (-1, 1):
        lo, hi = (-ARENA_R, gap_c - GAP_W / 2) if side < 0 else (gap_c + GAP_W / 2, ARENA_R)
        ln, mid = hi - lo, (lo + hi) / 2
        if axis == "Y":             # band lies along X, moves along -Y
            w_, l_, at0, at1, lane = ln, LINE_W, V((mid, ARENA_R, 0)), V((mid, -ARENA_R, 0)), (GAP_W, D, (gap_c, 0, 0))
        else:                       # band lies along Y, moves along +X
            w_, l_, at0, at1, lane = LINE_W, ln, V((-ARENA_R, mid, 0)), V((ARENA_R, mid, 0)), (D, GAP_W, (0, gap_c, 0))
        path = Z["new_ob"](f"Z_{tag}Path{side}", shape_mesh(f"Z_{tag}Path{side}", "rect", w_ if axis == "Y" else D, D if axis == "Y" else l_, 0.03),
                           loc=(mid, 0, 0) if axis == "Y" else (0, mid, 0))
        path.data.materials.append(Z["RED"])
        vis(path, [(f_warn, f_end)])
        b = slab(f"Z_{tag}Wall{side}", w_, l_, 1.6, wall)
        key(b, f_go, loc=at0)
        key(b, f_end, loc=at1)
        vis(b, [(f_go, f_end)])
    ln_ob = Z["new_ob"](f"Z_{tag}Lane", shape_mesh(f"Z_{tag}Lane", "rect", lane[0], lane[1], 0.05), loc=lane[2])
    ln_ob.data.materials.append(green)
    vis(ln_ob, [(f_warn, f_end)])


def c_gale(pl, f0):
    w, t = sec(W_GALE), sec(T_GALE)
    w1, g1 = f0 + 8, f0 + 8 + w
    e1 = g1 + t
    w2, g2 = e1 - 10, e1 - 10 + w
    e2 = g2 + t
    f1 = e2 + 24
    rest(f0)
    for a, g, e in ((w1, g1, e1), (w2, g2, e2)):               # big wing beat that sends each wave
        R("Body", a, x=-10)
        R("Torso", a, x=-12)
        R("Head", a, x=-10)
        wings(a, up=35, back=25, out_up=15, out_back=10)
        R("Body", g, x=6)
        R("Torso", g, x=10)
        R("Head", g, x=6)
        wings(g, up=-30, back=-25, out_up=-15, out_back=-15)
        wings(g + 14, up=8)
        R("Body", g + 14)
        R("Torso", g + 14)
        R("Head", g + 14)
    rest(f1)
    gale_wave("Gale1", w1, g1, e1, "Y", 5.5)
    gale_wave("Gale2", w2, g2, e2, "X", -6.0)
    key(pl, f0, loc=(-2.0, -10.0, 0))
    key(pl, w1 + 6, loc=(-2.0, -10.0, 0))
    key(pl, g1 + 8, loc=(5.5, -10.0, 0))                      # steps into the first gap lane
    key(pl, w2 + 6, loc=(5.5, -10.0, 0))
    key(pl, g2 + 10, loc=(5.5, -6.0, 0))                      # then into the second (across) lane
    key(pl, f1, loc=(5.5, -6.0, 0))
    BEATS["WingGale"] = dict(start=f0, w1=w1, g1=g1, e1=e1, w2=w2, g2=g2, e2=e2, end=f1)
    CLIPS["WingGale"] = (f0, f1, "Skill 3: Wing Gale (find the gap)")
    label("WingGale", f"WING GALE  -  wind walls 7 studs thick sweep in from the edge, one gap 16 studs  (warn {W_GALE}s)", f0, f1)


def c_dying(pl, f0):
    w = sec(W_DYING)
    a = f0 + 16
    hit = a + w
    f1 = hit + 36
    rest(f0)
    key(O["Root"], a, loc=(0, 0, 0.9), rot=(0, 0, 0))           # rears up, wings wide, eclipse to the sky
    key(O["Root"], hit - 4, loc=(0, 0, 1.1), rot=(0, 0, 0))
    key(O["Root"], hit, loc=(0, 0, -0.1), rot=(0, 0, 0))        # slams down
    key(O["Root"], f1, loc=(0, 0, 0), rot=(0, 0, 0))
    for f, s in ((a, 1.0), (hit - 4, 1.15)):
        R("Body", f, x=-26 * s)
        R("LegHL_Up", f, x=26 * s)
        R("LegHR_Up", f, x=26 * s)
        R("LegFL_Up", f, x=-35 * s)
        R("LegFR_Up", f, x=-30 * s)
        R("LegFL_Low", f, x=55)
        R("LegFR_Low", f, x=50)
        R("Torso", f, x=-10)
        R("Head", f, x=-22)
        R("ArmR_Up", f, y=lift(1, 60))
        R("ArmL_Up", f, y=lift(-1, 75))
        wings(f, up=22 * s, back=-20, out_up=12)
    R("Body", hit, x=6)
    for j in ("LegHL_Up", "LegHR_Up", "LegFL_Up", "LegFR_Up", "LegFL_Low", "LegFR_Low", "Torso", "Head", "ArmR_Up", "ArmL_Up"):
        R(j, hit, **({"x": 15} if j == "Torso" else {}))
    wings(hit, up=-20, back=10)
    rest(f1)
    zone("Z_Dying", "disc", ARENA_R, 0, (0, 0, 0), 0.0, a, hit, flash=10, hit_mat=flat_mat("X_HitSoft", (1.0, 0.75, 0.45), 0.5, 1.4))
    safe_m = flat_mat("X_Safe", (0.1, 0.85, 0.35), 0.9, 0.6)
    ring_m = flat_mat("X_SafeRing", (0.8, 1.0, 0.85), 1.0, 3.0)
    cs = [V((-9, -9, 0)), V((10, -4, 0)), V((-2, 11, 0))]
    for i, c in enumerate(cs):
        d = Z["new_ob"](f"X3_Safe{i}", shape_mesh(f"X3_Safe{i}", "disc", SAFE_R0, 0, 0.09), loc=c)
        d.data.materials.append(safe_m)
        r = Z["new_ob"](f"X3_SafeRing{i}", shape_mesh(f"X3_SafeRing{i}", "ring", SAFE_R0, 0.2, 0.1), loc=c)
        r.data.materials.append(ring_m)
        for ob in (d, r):
            key(ob, a, sc=1.0)
            key(ob, hit, sc=SAFE_R1 / SAFE_R0)
            vis(ob, [(a, hit + 10)])
    key(pl, f0, loc=(3, -11, 0))
    key(pl, a + 30, loc=(3, -11, 0))
    key(pl, hit - 10, loc=(-8.6, -9.2, 0))
    key(pl, f1, loc=(-8.6, -9.2, 0))
    BEATS["DyingSun"] = dict(start=f0, a=a, hit=hit, end=f1)
    CLIPS["DyingSun"] = (f0, f1, "Skill 4: Dying Sun (HP<60%, shrinking safe)")
    label("DyingSun", f"DYING SUN  (HP < 60%)  -  whole arena, 3 safe circles shrink r18 -> r7  (warn {W_DYING}s)", f0, f1)


def ghost_mesh():
    acc = Acc("x3ghost")
    part_body(acc)
    part_torso(acc)
    part_head(acc)
    for sx in (-1, 1):
        part_arm_up(acc, sx)
        part_arm_low(acc, sx)
        part_wing(acc, sx, "In")
        part_wing(acc, sx, "Out")
        part_fore_up(acc, sx)
        part_fore_low(acc, sx)
        part_hind_up(acc, sx)
        part_hind_low(acc, sx)
    part_tail1(acc)
    part_tail2(acc)
    me = mesh_from_acc("X3_Ghost", acc)
    gm = flat_mat("X_GhostMat", (0.18, 0.2, 0.32), 0.4, 0.0)    # see-through, NO glowing cracks
    me.materials.clear()
    me.materials.append(gm)
    for p in me.polygons:
        p.material_index = 0
    return me


def c_mirage(pl, f0, gme):
    """the arena is split into 3 slices of 120 deg (one per sphinx) that cover EVERYTHING: all three warn the same, only
    the REAL one's slice hurts, so the only safe ground is a FAKE's slice. Two rounds; they swap places in between
    (user 2026-12-11: standing outside the red must not be a way out)"""
    w = sec(W_MIRAGE)
    RAD = 13.0
    angs = [rad(90), rad(210), rad(330)]
    posts = [V((math.cos(t) * RAD, math.sin(t) * RAD, 0)) for t in angs]
    yaws = [face_yaw(p, (0, 0, 0)) for p in posts]               # facing the centre
    outs = [face_yaw((0, 0, 0), p) for p in posts]               # slice direction (centre -> sphinx)
    split = f0 + 14
    rounds = []
    t = split + 10
    for real, safe_i in ((0, 1), (2, 0)):                        # round 1 real at post 0, round 2 real at post 2
        rounds.append(dict(real=real, safe=safe_i, a=t, hit=t + w))
        t = t + w + 26
    f1 = rounds[-1]["hit"] + 34
    rest(f0)
    key(O["Root"], split - 1, loc=(0, 0, 0), rot=(0, 0, 0))
    fakes = [Z["new_ob"](f"X3_Fake{i}", gme) for i in (1, 2)]
    for ri, r in enumerate(rounds):
        a, hit = r["a"], r["hit"]
        start = split if ri == 0 else rounds[ri - 1]["hit"] + 12  # (re)appear spot for this round
        pr = r["real"]
        key(O["Root"], start - 1 if ri else split - 1, loc=tuple(O["Root"].location) if ri else (0, 0, 0),
            rot=tuple(O["Root"].rotation_euler) if ri else (0, 0, 0))
        key(O["Root"], start, loc=tuple(posts[pr]), rot=(0, 0, yaws[pr]))
        key(O["Root"], hit + 10, loc=tuple(posts[pr]), rot=(0, 0, yaws[pr]))
        for f, s in ((a, 1), (hit - 3, 1), (hit + 4, -0.4), (hit + 10, 0)):   # same rear + slam on all three
            R("Body", f, x=-12 * s)
            R("Torso", f, x=-10 * s)
            R("ArmR_Up", f, y=lift(1, 60 * max(s, 0)))
            R("ArmR_Low", f, x=-30 * s if s > 0 else 70)
            wings(f, up=20 * s, back=-10 * s)
        others = [i for i in range(3) if i != pr]
        for g, pi in zip(fakes, others):
            if ri:
                key(g, start - 1, loc=tuple(g.location), rot=tuple(g.rotation_euler))
            key(g, start, loc=tuple(posts[pi]), rot=(0, 0, yaws[pi]))
            key(g, a, loc=tuple(posts[pi]), rot=(0, 0, yaws[pi]))
            key(g, hit - 3, loc=tuple(posts[pi] + V((0, 0, 0.35))), rot=(rad(-10), 0, yaws[pi]))
            key(g, hit + 4, loc=tuple(posts[pi]), rot=(rad(4), 0, yaws[pi]))
            key(g, hit + 10, loc=tuple(posts[pi]), rot=(0, 0, yaws[pi]))
        end_vis = hit + 12 if ri < len(rounds) - 1 else f1
        for pi in range(3):
            tx = txt("REAL  (gold cracks glow)" if pi == pr else "FAKE  (see-through)", tuple(posts[pi] + V((0, 0, 8.2))), 0.9,
                     name=f"T_Mirage{ri}_{pi}")
            vis(tx, [(start, end_vis)])
            zone(f"Z_Mirage{ri}_{pi}", "sector", ARENA_R, 120, (0, 0, 0), outs[pi], a, hit, flash=8 if pi == pr else 0)
        r["spot"] = posts[r["safe"]] * 0.55                      # inside a FAKE's slice
    for g in fakes:
        vis(g, [(split, f1)])
    key(pl, f0, loc=(0, -10, 0))
    key(pl, rounds[0]["a"] + 6, loc=(0, -10, 0))
    key(pl, rounds[0]["hit"] - 8, loc=tuple(rounds[0]["spot"]))
    key(pl, rounds[1]["a"] + 6, loc=tuple(rounds[0]["spot"]))
    key(pl, rounds[1]["hit"] - 8, loc=tuple(rounds[1]["spot"]))
    key(pl, f1, loc=tuple(rounds[1]["spot"]))
    rest(f1, loc=tuple(posts[rounds[-1]["real"]]), yaw=yaws[rounds[-1]["real"]])
    BEATS["MirageCourt"] = dict(start=f0, split=split, rounds=[{k: v for k, v in r.items() if k != "spot"} for r in rounds], end=f1)
    CLIPS["MirageCourt"] = (f0, f1, "Skill 5: Mirage Court (HP<30%, real vs fake)")
    label("MirageCourt", f"MIRAGE COURT  (HP < 30%)  -  arena split in 3: only the REAL one's slice hurts, 2 rounds  (warn {W_MIRAGE}s)", f0, f1)


def c_death(pl, f0):
    f1 = f0 + 84
    rest(f0)
    key(pl, f0, loc=(0, -12, 0))
    R("Body", f0 + 12, x=-14)                                   # recoils up
    R("Torso", f0 + 12, x=-20)
    R("Head", f0 + 12, x=-30, z=10)
    R("ArmR_Up", f0 + 12, y=lift(1, 50))
    R("ArmL_Up", f0 + 12, y=lift(-1, 50))
    wings(f0 + 12, up=30, back=-15)
    key(O["Root"], f0 + 40, loc=(0, 0, -0.3), rot=(0, rad(6), 0))
    key(O["Root"], f1, loc=(0, 0, -1.0), rot=(0, rad(14), rad(6)))
    R("Body", f1, x=5, y=10)
    R("Torso", f1, x=40, z=-10)
    R("Head", f1, x=40, z=-20)
    R("ArmR_Up", f1, y=lift(1, -30), z=-20)
    R("ArmR_Low", f1, x=85)                                     # glaive falls flat
    R("ArmL_Up", f1, y=lift(-1, -40))
    for s in "LR":
        R(f"LegF{s}_Up", f1, x=45)
        R(f"LegF{s}_Low", f1, x=-85)
        R(f"LegH{s}_Up", f1, x=-25)
        R(f"LegH{s}_Low", f1, x=40)
    R("Tail1", f1, z=30, x=40)
    R("Tail2", f1, z=-20, x=50)
    wings(f1, up=-40, back=35, out_up=-25, out_back=20)
    CLIPS["Death"] = (f0, f1, "Death")
    label("Death", "DEATH", f0, f1)


# ---------------------------------------------------------------- build
def build_arena():
    sand = flat_mat("X_Sand", (0.62, 0.5, 0.34), 1.0, 0.0)
    sand_d = flat_mat("X_SandD", (0.42, 0.32, 0.22), 1.0, 0.0)
    lap = flat_mat("X_Lapis", (0.14, 0.27, 0.72), 1.0, 0.3)
    gold = flat_mat("X_Gold", (0.95, 0.72, 0.25), 1.0, 0.4)
    fl = Z["new_ob"]("Arena", shape_mesh("Arena", "disc", ARENA_R + 1.2, 0, -0.02, segs=64))
    fl.data.materials.append(sand_d)
    fi = Z["new_ob"]("ArenaIn", shape_mesh("ArenaIn", "disc", ARENA_R, 0, 0.0, segs=64))
    fi.data.materials.append(sand)
    for nm, r, th, m in (("ArenaRing", ARENA_R, 0.25, lap), ("ArenaSun", 6.0, 0.12, gold), ("ArenaSun2", 12.0, 0.08, gold)):
        o = Z["new_ob"](nm, shape_mesh(nm, "ring", r, th, 0.015, segs=64))
        o.data.materials.append(m)
    acc = Acc("x3_obel")
    for k in range(10):
        t = k * TAU / 10 + 0.31
        x, y = math.cos(t) * (ARENA_R + 0.8), math.sin(t) * (ARENA_R + 0.8)
        limb(acc, "s_sandL", [P(x, y, 0), P(x, y, 4.6)], [0.55, 0.32], 4)
        spike(acc, "n_gold", P(x, y, 4.6), P(x, y, 5.5), 0.34, 4)
    Z["new_ob"]("Obelisks", mesh_from_acc("Obelisks", acc))
    rul = Z["new_ob"]("Ruler10", shape_mesh("Ruler10", "rect", 10 * ST, 0.25, 0.03), loc=(-6, -21.5, 0))
    rul.data.materials.append(flat_mat("Q_White", (1, 1, 1), 1.0, 1.0))
    txt(" 10 studs", (-6, -22.6, 0.05), 0.7, flat=True)


def build_player():
    acc = Acc("x3_player")
    hero(acc, 0, 0)
    return Z["new_ob"]("Player", mesh_from_acc("Player", acc))


def build_anims():
    scn = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    scn.render.fps = FPS
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    Z["RED"] = flat_mat("Q_Red", (0.95, 0.12, 0.1), 0.38, 0.6)
    Z["FILL"] = flat_mat("Q_RedFill", (0.75, 0.05, 0.04), 0.5, 0.4)
    Z["HIT"] = flat_mat("Q_Hit", (1.0, 0.96, 0.9), 0.75, 2.5)
    Z["EDGE"] = flat_mat("Q_Edge", (1.0, 0.35, 0.3), 1.0, 1.5)
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "BEZIER"
    try:
        build_arena()
        PIVOT.clear()
        root = build_sphinx()
        O["Root"] = root
        for ch in root.children_recursive:
            O[ch.name.split(".")[0][3:]] = ch
        assert all(j in O for j in JOINTS), [j for j in JOINTS if j not in O]
        pl = build_player()
        gme = ghost_mesh()
        f = 1
        for fn in (c_idle, c_walk, c_run, c_glaive, c_sweep, c_sunfall, c_gale, c_dying):
            fn(pl, f)
            seal(max(c[1] for c in CLIPS.values()))
            f = max(c[1] for c in CLIPS.values()) + 20
        c_mirage(pl, f, gme)
        seal(max(c[1] for c in CLIPS.values()))
        f = max(c[1] for c in CLIPS.values()) + 20
        c_death(pl, f)
        seal(max(c[1] for c in CLIPS.values()))
    finally:
        prefs.keyframe_new_interpolation_type = old
    w = bpy.data.worlds.get("B3C_World") or bpy.data.worlds.new("B3C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.62, 0.52, 0.42, 1.0)
    scn.world = w
    for name, energy, colour, rot in (("key", 2.6, (1.0, 0.94, 0.84), (52, 0, -38)), ("rim", 2.2, (1.0, 0.8, 0.55), (68, 0, 145)),
                                      ("fill", 1.1, (0.75, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("X3A_" + name, bpy.data.lights.new("X3A_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        sun.data.use_shadow = name == "key"
        scn.collection.objects.link(sun)
    for cn, target, off, lens in (("X_CamWide", V((0, -1, 0)), V((0, -38, 32)), 28), ("X_CamClose", V((0, -0.5, 3.4)), V((12, -17, 6.5)), 38),
                                  ("X_CamTop", V((0, 0, 0)), V((0, -0.01, 66)), 32), ("X_CamSide", V((0, 0.5, 3.0)), V((21, -1, 3.2)), 40)):
        cam = bpy.data.objects.new(cn, bpy.data.cameras.new(cn))
        scn.collection.objects.link(cam)
        aim(cam, target, off, lens)
    scn.camera = bpy.data.objects["X_CamClose"]
    json.dump({k: {"start": v[0], "end": v[1], "beats": BEATS.get(k, {})} for k, v in CLIPS.items()},
              open(os.path.join(OUT3, "sphinx_clips.json"), "w"), indent=1)
    return scn


ORDERX = ["Idle", "Walk", "Run", "GlaiveSweep", "EclipseSweep", "SunfallSequence", "WingGale", "DyingSun", "MirageCourt", "Death"]
CAM_FOR = {"Idle": "X_CamClose", "Walk": "X_CamSide", "Run": "X_CamSide", "GlaiveSweep": "X_CamClose", "EclipseSweep": "X_CamTop",
           "SunfallSequence": "X_CamWide", "WingGale": "X_CamTop", "DyingSun": "X_CamWide", "MirageCourt": "X_CamTop", "Death": "X_CamClose"}


class SPHINX_OT_play(bpy.types.Operator):
    bl_idname = "sphinx.play"
    bl_label = "Play sphinx clip"
    clip: bpy.props.StringProperty(default="Idle")

    def execute(self, context):
        sc = bpy.data.scenes[SCENE]
        context.window.scene = sc
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        a, b, _ = CLIPS[self.clip]
        sc.frame_start, sc.frame_end = a, b
        if sc.get("sphinx_auto_cam", True):
            sc.camera = bpy.data.objects[CAM_FOR.get(self.clip, "X_CamWide")]
        sc.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class SPHINX_OT_cam(bpy.types.Operator):
    bl_idname = "sphinx.cam"
    bl_label = "Sphinx camera"
    cam: bpy.props.StringProperty(default="X_CamWide")

    def execute(self, context):
        sc = bpy.data.scenes[SCENE]
        sc.camera = bpy.data.objects[self.cam]
        sc["sphinx_auto_cam"] = False
        return {"FINISHED"}


class SPHINX_OT_autocam(bpy.types.Operator):
    bl_idname = "sphinx.autocam"
    bl_label = "Auto camera per clip"

    def execute(self, context):
        bpy.data.scenes[SCENE]["sphinx_auto_cam"] = True
        return {"FINISHED"}


class SPHINX_OT_labels(bpy.types.Operator):
    bl_idname = "sphinx.labels"
    bl_label = "Toggle labels"

    def execute(self, context):
        for ob in bpy.data.scenes[SCENE].objects:
            if ob.name.startswith("Label_"):
                ob.hide_set(not ob.hide_get())
        return {"FINISHED"}


class SPHINX_PT_panel(bpy.types.Panel):
    bl_label = "Eclipse Sphinx: clips"
    bl_idname = "SPHINX_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Sphinx"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.35
        for k in ORDERX:
            if k in CLIPS:
                col.operator("sphinx.play", text=CLIPS[k][2], icon="PLAY").clip = k
        self.layout.label(text="Space = pause / play")
        self.layout.label(text="Red = warning, dark fill = time left")
        self.layout.label(text="White = hit, green = safe")
        self.layout.separator()
        self.layout.label(text="Camera")
        c2 = self.layout.column(align=True)
        c2.operator("sphinx.autocam", text="Auto (best per clip)")
        for lab, cn in (("Close", "X_CamClose"), ("Side", "X_CamSide"), ("Wide (arena)", "X_CamWide"), ("Top view", "X_CamTop")):
            c2.operator("sphinx.cam", text=lab).cam = cn
        self.layout.operator("sphinx.labels", text="Show / hide labels", icon="HIDE_OFF")


def register_x():
    for n in ("SPHINX_PT_panel", "SPHINX_OT_play", "SPHINX_OT_cam", "SPHINX_OT_autocam", "SPHINX_OT_labels"):
        old = getattr(bpy.types, n, None)
        if old:
            bpy.utils.unregister_class(old)
    for cls in (SPHINX_OT_play, SPHINX_OT_cam, SPHINX_OT_autocam, SPHINX_OT_labels, SPHINX_PT_panel):
        bpy.utils.register_class(cls)
    sc = bpy.data.scenes[SCENE]
    for area in bpy.context.window.screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "MATERIAL"
            sp.region_3d.view_perspective = "CAMERA"
            sp.show_region_ui = True
            for r in area.regions:
                r.tag_redraw()
    sc.frame_start, sc.frame_end = CLIPS["Idle"][0], CLIPS["Idle"][1]
    sc.frame_set(CLIPS["Idle"][0])


if not globals().get("XA_HELPERS_ONLY"):
    build_anims()
    register_x()
    print("sphinx anims ready: N > Sphinx;", {k: v[:2] for k, v in CLIPS.items()})
