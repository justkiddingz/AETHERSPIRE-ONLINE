"""
Aetherspire Online - Floor 2 boss MIST WING QUEEN: the 9 clips on the jointed final model (boss2_queen_final.py), with the skill
ranges at real scale (same timings / areas as the approved preview boss2_mantis_moves.py). Clips are IN PLACE for Idle / Walk / Run
(the game moves the model); skills move the root where the move itself travels (pounce, flight).
  Idle, Walk, Run, TwinScythe (basic), GalePursuit, LotusPounce, MirageGrid, MoonveilDrift, Death
Side panel N > "Queen": one Play button per clip, cameras, labels. Red = warning, dark fill = time left, white = hit, blue = player.
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss2_queen_anims.py", encoding="utf-8").read(), {})   (scene "Boss2QueenAnims")
Clip table -> Boss2Rework/queen_clips.json
"""
import bpy, math, os, random, json
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["QF_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_queen_final.py"), encoding="utf-8").read(), _ns)
V = Vector
SCENE = "Boss2QueenAnims"
rad = math.radians
CLIPS.clear()
O = {}
BEATS = {}


def R(n, f, x=0.0, y=0.0, z=0.0):
    key(O[n], f, rot=(rad(x), rad(y), rad(z)))


def L(n, f, loc):
    key(O[n], f, loc=loc)


JOINTS = ["Thorax", "Abdomen", "Head"] + [f"Arm{s}_{p}" for s in "LR" for p in ("Up", "Low")] + \
         [f"Wing{s}_{p}" for s in "LR" for p in ("Fore", "Hind")] + [f"Leg{s}{i}_{p}" for s in "LR" for i in (1, 2) for p in ("Up", "Low")]


def rest(f, loc=(0, 0, 0), yaw=0.0):
    key(O["Root"], f, loc=loc, rot=(0, 0, yaw))
    for j in JOINTS:
        R(j, f)


def lift(sx, deg):            # Y rotation that raises a leg / wing on side sx
    return deg if sx < 0 else -deg


def fold(sx, deg):            # Z rotation that sweeps a wing back
    return sx * deg


def swing(sx, deg):           # Z rotation that swings a leg forward
    return -sx * deg


def gait(f0, period, cycles, amp_swing, amp_lift, wing_open=0.0):
    """tripod gait: L1 + R2 together, R1 + L2 together; returns the end frame"""
    groups = {("L", 1): 0, ("R", 2): 0, ("R", 1): 1, ("L", 2): 1}
    for c in range(cycles + 1):
        for half in (0, 1):
            f = f0 + c * period + half * period // 2
            if c == cycles and half == 1:
                break
            for (s, i), g in groups.items():
                sx = -1 if s == "L" else 1
                phase = (half + g) % 2            # 0 = swinging forward (lifted), 1 = pushing back (planted)
                if phase == 0:
                    R(f"Leg{s}{i}_Up", f, y=lift(sx, amp_lift), z=swing(sx, amp_swing))
                    R(f"Leg{s}{i}_Low", f, y=lift(sx, -amp_lift * 0.6))
                else:
                    R(f"Leg{s}{i}_Up", f, y=0, z=swing(sx, -amp_swing))
                    R(f"Leg{s}{i}_Low", f, y=0)
            bob = 0.06 if half == 0 else 0.0
            key(O["Thorax"], f, rot=(rad(2 if half else -2), 0, rad(3 if half else -3)))
            key(O["Abdomen"], f, rot=(rad(3 if half else 0), 0, rad(-3 if half else 3)))
            for s, sx in (("L", -1), ("R", 1)):
                R(f"Wing{s}_Fore", f, y=lift(sx, wing_open + (4 if half else -2)), z=fold(sx, -wing_open * 0.6))
                R(f"Wing{s}_Hind", f, y=lift(sx, wing_open * 0.7), z=fold(sx, -wing_open * 0.4))
    return f0 + cycles * period


# ---------------------------------------------------------------- clips
def c_idle(pl, f0):
    f1 = f0 + 48
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    for f, s in ((f0, 0), (f0 + 24, 1), (f1, 0)):
        R("Thorax", f, x=-3 * s)
        R("Abdomen", f, x=2 * s)
        R("Head", f, x=-4 * s, z=6 * s)
        for side, sx in (("L", -1), ("R", 1)):
            R(f"Arm{side}_Up", f, x=-4 * s)
            R(f"Arm{side}_Low", f, x=-5 * s)
            R(f"Wing{side}_Fore", f, y=lift(sx, 4 * s))
            R(f"Wing{side}_Hind", f, y=lift(sx, 3 * s))
    CLIPS["Idle"] = (f0, f1, "Idle (breathing, loop)")
    label("Idle", "MIST WING QUEEN  -  idle", f0, f1)


def c_walk(pl, f0):
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    f1 = gait(f0, 24, 2, 14, 18)
    for f in (f0, f0 + 12, f0 + 24, f0 + 36, f1):
        R("Head", f, z=4 if (f - f0) % 24 else -4)
    CLIPS["Walk"] = (f0, f1, "Walk (loop, in place)")
    label("Walk", "WALK  (in place - the game moves her)", f0, f1)


def c_run(pl, f0):
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    f1 = gait(f0, 14, 3, 22, 28, wing_open=25)
    for f in range(f0, f1 + 1, 7):
        R("Thorax", f, x=10)
        for side in ("L", "R"):
            R(f"Arm{side}_Up", f, x=12)
            R(f"Arm{side}_Low", f, x=-25)
    CLIPS["Run"] = (f0, f1, "Run (loop, wings half open)")
    label("Run", "RUN  (in place, wings half open)", f0, f1)


def c_twin(pl, f0):
    f1 = f0 + 60
    rest(f0)
    key(pl, f0, loc=(0, -4.2, 0))
    hR, hL = f0 + 16, f0 + 28
    R("ArmR_Up", f0 + 8, x=-45, z=-15)
    R("ArmR_Low", f0 + 8, x=-55)
    R("ArmR_Up", hR, x=20, z=30)
    R("ArmR_Low", hR, x=35)
    R("ArmR_Up", f0 + 40)
    R("ArmR_Low", f0 + 40)
    R("ArmL_Up", f0 + 12)
    R("ArmL_Up", f0 + 20, x=-45, z=15)
    R("ArmL_Low", f0 + 20, x=-55)
    R("ArmL_Up", hL, x=20, z=-30)
    R("ArmL_Low", hL, x=35)
    R("ArmL_Up", f0 + 50)
    R("ArmL_Low", f0 + 50)
    R("Thorax", hR, x=8, z=-12)
    R("Thorax", hL, x=8, z=12)
    R("Thorax", f0 + 50)
    R("Head", hR, z=-8)
    R("Head", hL, z=8)
    R("Head", f0 + 50)
    for side, sx in (("L", -1), ("R", 1)):
        R(f"Wing{side}_Fore", hR, y=lift(sx, 10))
        R(f"Wing{side}_Fore", f0 + 50)
    zone("Z_Basic1", "sector", ARC_L, ARC_A, (0, 0, 0), 0.0, hR, hR, flash=6, fill=False)
    zone("Z_Basic2", "sector", ARC_L, ARC_A, (0, 0, 0), 0.0, hL, hL, flash=6, fill=False)
    BEATS["TwinScythe"] = dict(start=f0, hit1=hR, hit2=hL, end=f1)
    CLIPS["TwinScythe"] = (f0, f1, "Basic: Twin Scythe (R then L)")
    label("TwinScythe", "TWIN SCYTHE  (basic)  -  arc 100 deg x 15 studs, right then left, no warning", f0, f1)


def c_gale(pl, f0):
    w = sec(W_GALE)
    P1, P2, P3 = V((0, -9, 0)), V((9, -6, 0)), V((-2.5, -10, 0))
    a1 = f0 + 6
    h1 = a1 + w
    yaw2 = face_yaw((0, 0, 0), P2)
    a2 = h1 + 14
    h2 = a2 + w
    f1 = h2 + 30
    rest(f0)
    key(pl, f0, loc=P1)
    key(pl, h1 - 16, loc=P1)
    key(pl, h1 - 2, loc=P2)
    key(pl, a2 + 14, loc=P2)
    key(pl, h2 - 4, loc=P3)
    key(pl, f1, loc=P3)
    for a, h, yaw in ((a1, h1, 0.0), (a2, h2, yaw2)):
        key(O["Root"], a, rot=(0, 0, yaw))
        key(O["Root"], h, rot=(0, 0, yaw))
        R("Thorax", a)
        R("Thorax", h - 4, x=-16)           # rears up
        R("Thorax", h + 2, x=8)             # beats forward
        R("Thorax", h + 12)
        R("Abdomen", h - 4, x=10)
        R("Abdomen", h + 12)
        R("Head", h - 4, x=-10)
        R("Head", h + 12)
        for side, sx in (("L", -1), ("R", 1)):
            R(f"Wing{side}_Fore", a)
            R(f"Wing{side}_Fore", h - 4, y=lift(sx, 45), z=fold(sx, 25))     # cocked up + back
            R(f"Wing{side}_Fore", h + 2, y=lift(sx, -25), z=fold(sx, -30))   # beat down + forward
            R(f"Wing{side}_Fore", h + 12)
            R(f"Wing{side}_Hind", a)
            R(f"Wing{side}_Hind", h - 3, y=lift(sx, 35), z=fold(sx, 20))
            R(f"Wing{side}_Hind", h + 3, y=lift(sx, -20), z=fold(sx, -25))
            R(f"Wing{side}_Hind", h + 12)
            R(f"Arm{side}_Up", h - 4, x=-20, z=-sx * 20)
            R(f"Arm{side}_Low", h - 4, x=-40)
            R(f"Arm{side}_Up", h + 12)
            R(f"Arm{side}_Low", h + 12)
    key(O["Root"], f1, rot=(0, 0, yaw2))
    zone("Z_Gale1", "sector", CONE_L, CONE_A, tuple(fwd(0) * 1.5), 0.0, a1, h1)
    zone("Z_Gale2", "sector", CONE_L, CONE_A, tuple(fwd(yaw2) * 1.5), yaw2, a2, h2)
    BEATS["GalePursuit"] = dict(start=f0, a1=a1, h1=h1, a2=a2, h2=h2, end=f1)
    CLIPS["GalePursuit"] = (f0, f1, "Skill 1: Gale Pursuit (cone x2)")
    label("GalePursuit", f"GALE PURSUIT  -  cone 90 deg x 48 studs, TWICE: 2nd aims where you moved  (warn {W_GALE}s each)", f0, f1)


def c_pounce(pl, f0):
    w = sec(W_POUNCE)
    T = V((-2.5, -10, 0))
    yaw = face_yaw((0, 0, 0), T)
    a = f0 + 6
    hit = a + w
    f1 = hit + 36
    rest(f0, yaw=yaw)
    key(pl, f0, loc=T)
    key(pl, a + 8, loc=T)
    key(pl, hit - 4, loc=T + V((8.5, -3.5, 0)))
    key(pl, f1, loc=T + V((8.5, -3.5, 0)))
    mid = (V((0, 0, 0)) + T) / 2
    key(O["Root"], a, loc=(0, 0, 0), rot=(0, 0, yaw))
    key(O["Root"], a + 10, loc=(0, 0, -0.45), rot=(0, 0, yaw))
    key(O["Root"], a + 23, loc=mid + V((0, 0, 7.5)), rot=(rad(-8), 0, yaw))
    key(O["Root"], hit, loc=T, rot=(rad(6), 0, yaw))
    key(O["Root"], hit + 14, loc=T, rot=(0, 0, yaw))
    key(O["Root"], f1, loc=T, rot=(0, 0, yaw))
    R("Thorax", a + 10, x=14)
    R("Thorax", a + 23, x=-18)
    R("Thorax", hit, x=22)
    R("Thorax", hit + 20)
    R("Abdomen", a + 10, x=-6)
    R("Abdomen", a + 23, x=18)
    R("Abdomen", hit, x=-4)
    R("Abdomen", hit + 20)
    for side, sx in (("L", -1), ("R", 1)):
        R(f"Arm{side}_Up", a + 10, x=-50)
        R(f"Arm{side}_Low", a + 10, x=-60)
        R(f"Arm{side}_Up", hit, x=30)
        R(f"Arm{side}_Low", hit, x=45)       # both scythes stab down
        R(f"Arm{side}_Up", hit + 18, x=30)
        R(f"Arm{side}_Low", hit + 18, x=45)
        R(f"Arm{side}_Up", f1)
        R(f"Arm{side}_Low", f1)
        R(f"Wing{side}_Fore", a + 12)
        R(f"Wing{side}_Fore", a + 20, y=lift(sx, 40), z=fold(sx, -15))
        R(f"Wing{side}_Fore", hit, y=lift(sx, -10), z=fold(sx, 10))
        R(f"Wing{side}_Fore", hit + 10)
        R(f"Wing{side}_Hind", a + 20, y=lift(sx, 30))
        R(f"Wing{side}_Hind", hit + 10)
        for i in (1, 2):                     # legs fold in the air, splay on landing
            R(f"Leg{side}{i}_Up", a + 10, y=lift(sx, -10))
            R(f"Leg{side}{i}_Up", a + 23, y=lift(sx, 25), z=swing(sx, 10 if i == 1 else -10))
            R(f"Leg{side}{i}_Low", a + 23, y=lift(sx, -40))
            R(f"Leg{side}{i}_Up", hit, y=lift(sx, -12))
            R(f"Leg{side}{i}_Low", hit)
            R(f"Leg{side}{i}_Up", hit + 14)
    zone("Z_Pounce", "disc", NOVA_R, 0, tuple(T), 0.0, a, hit)
    BEATS["LotusPounce"] = dict(start=f0, a=a, crouch=a + 10, apex=a + 23, hit=hit, end=f1)
    CLIPS["LotusPounce"] = (f0, f1, "Skill 2: Lotus Pounce (onto you)")
    label("LotusPounce", f"LOTUS POUNCE  -  leaps onto your spot, circle radius 20 studs  (warn {W_POUNCE}s)", f0, f1)


def c_grid(pl, f0, ghost_me):
    w = sec(W_GRID)
    a1 = f0 + 8
    h1 = a1 + w
    a2 = h1 + 4
    h2 = a2 + w
    f1 = h2 + 30
    B = V((0, 7, 0))
    rest(f0, loc=B)
    key(pl, f0, loc=(3.5, -8, 0))
    key(pl, h1 + 2, loc=(3.5, -8, 0))
    key(pl, h2 - 14, loc=(3.5, -5, 0))
    key(pl, f1, loc=(3.5, -5, 0))
    for f in (a1, a2):                       # raise the scythes, a sharp "command" each wave
        R("Thorax", f - 4)
        R("Thorax", f + 6, x=-12)
        R("Head", f + 6, x=-14)
        for side, sx in (("L", -1), ("R", 1)):
            R(f"Arm{side}_Up", f - 4)
            R(f"Arm{side}_Up", f + 6, x=-70, z=-sx * 10)
            R(f"Arm{side}_Low", f + 6, x=-70)
            R(f"Wing{side}_Fore", f + 6, y=lift(sx, 30), z=fold(sx, -10))
            R(f"Wing{side}_Hind", f + 6, y=lift(sx, 20))
    for f in (h1, h2):
        R("Thorax", f, x=6)
        for side in ("L", "R"):
            R(f"Arm{side}_Up", f, x=10)
            R(f"Arm{side}_Low", f, x=20)
    R("Thorax", f1)
    R("Head", f1)
    for side in ("L", "R"):
        for p in ("Arm{}_Up", "Arm{}_Low", "Wing{}_Fore", "Wing{}_Hind"):
            R(p.format(side), f1)
    cy = -6.0
    xs = (-7.0, 0.0, 7.0)
    for i, x in enumerate(xs):
        zone(f"Z_GridV{i}", "rect", LINE_W, LINE_L, (x, cy, 0), 0.0, a1, h1)
    ys = (-8.5, -1.5)
    for i, y in enumerate(ys):
        zone(f"Z_GridH{i}", "rect", LINE_L, LINE_W, (0, y, 0), 0.0, a2, h2)
    for i, x in enumerate(xs):
        g = new_ob(f"Q2_CloneV{i}", ghost_me)
        g.scale = (0.8, 0.8, 0.8)
        key(g, h1 - 6, loc=(x, cy + LINE_L / 2, 0), rot=(0, 0, 0))
        key(g, h1 + 6, loc=(x, cy - LINE_L / 2, 0), rot=(0, 0, 0))
        vis(g, [(h1 - 6, h1 + 8)])
    for i, y in enumerate(ys):
        g = new_ob(f"Q2_CloneH{i}", ghost_me)
        g.scale = (0.8, 0.8, 0.8)
        key(g, h2 - 6, loc=(-LINE_L / 2, y, 0), rot=(0, 0, math.pi / 2))
        key(g, h2 + 6, loc=(LINE_L / 2, y, 0), rot=(0, 0, math.pi / 2))
        vis(g, [(h2 - 6, h2 + 8)])
    BEATS["MirageGrid"] = dict(start=f0, a1=a1, h1=h1, a2=a2, h2=h2, end=f1)
    CLIPS["MirageGrid"] = (f0, f1, "Skill 3: Mirage Grid (2 waves)")
    label("MirageGrid", f"MIRAGE GRID  -  lines 7 x 66 studs: 3 down, then 2 across  (warn {W_GRID}s each)", f0, f1)


def c_drift(pl, f0):
    w = sec(W_DRIFT)
    up = f0 + 24
    a = f0 + 20
    hit = a + w
    f1 = hit + 50
    rest(f0)
    key(O["Root"], up, loc=(0, 0, 7.0), rot=(rad(-12), 0, 0))
    key(O["Root"], hit + 14, loc=(0, 0, 7.0), rot=(rad(-12), 0, 0))
    key(O["Root"], f1 - 6, loc=(0, 0, 0), rot=(0, 0, 0))
    R("Abdomen", up, x=-14)
    R("Abdomen", hit + 14, x=-14)
    R("Abdomen", f1 - 6)
    R("Head", up, x=10)
    R("Head", f1 - 6)
    for side, sx in (("L", -1), ("R", 1)):
        for k, ff in enumerate(range(f0 + 4, hit + 14, 6)):        # fast hovering beats
            R(f"Wing{side}_Fore", ff, y=lift(sx, 50 if k % 2 else 5), z=fold(sx, -20))
            R(f"Wing{side}_Hind", ff + 2, y=lift(sx, 40 if k % 2 else 0), z=fold(sx, -15))
        R(f"Wing{side}_Fore", f1)
        R(f"Wing{side}_Hind", f1)
        R(f"Arm{side}_Up", up, x=-75, z=-sx * 25)
        R(f"Arm{side}_Low", up, x=-30)
        R(f"Arm{side}_Up", hit - 4, x=-80, z=-sx * 30)
        R(f"Arm{side}_Up", hit, x=25, z=0)                         # slashes down: the blades fall
        R(f"Arm{side}_Low", hit, x=40)
        R(f"Arm{side}_Up", f1)
        R(f"Arm{side}_Low", f1)
        for i in (1, 2):                                           # legs dangle in flight
            R(f"Leg{side}{i}_Up", up, y=lift(sx, -30))
            R(f"Leg{side}{i}_Low", up, y=lift(sx, 25))
            R(f"Leg{side}{i}_Up", hit + 14, y=lift(sx, -30))
            R(f"Leg{side}{i}_Low", hit + 14, y=lift(sx, 25))
            R(f"Leg{side}{i}_Up", f1 - 6)
            R(f"Leg{side}{i}_Low", f1 - 6)
    zone("Z_Drift", "disc", ARENA_R, 0, (0, 0, 0), 0.0, a, hit, flash=10, fill=False,
         hit_mat=flat_mat("Q_HitSoft", (1.0, 0.55, 0.5), 0.45, 1.2))
    starts = [V((-8, -8, 0)), V((8, -6, 0)), V((0, 9, 0))]
    ends = [V((-3.5, -13, 0)), V((13, -1.5, 0)), V((-6, 11, 0))]
    safe_m = flat_mat("Q_Safe", (0.2, 0.95, 0.55), 0.8, 1.0)
    ring_m = flat_mat("Q_Rune", (0.6, 1.0, 0.95), 1.0, 3.0)
    for i, (s0, s1) in enumerate(zip(starts, ends)):
        d = new_ob(f"Q2_Safe{i}", shape_mesh(f"Q2_Safe{i}", "disc", SAFE_R, 0, 0.09))
        d.data.materials.append(safe_m)
        r = new_ob(f"Q2_SafeRing{i}", shape_mesh(f"Q2_SafeRing{i}", "ring", SAFE_R, 0.18, 0.1))
        r.data.materials.append(ring_m)
        sky = new_ob(f"Q2_SkyRune{i}", shape_mesh(f"Q2_SkyRune{i}", "ring", SAFE_R, 0.12, 0.0))
        sky.data.materials.append(ring_m)
        for ob, z in ((d, 0), (r, 0), (sky, 11.0)):
            key(ob, a, loc=s0 + V((0, 0, z)))
            key(ob, hit, loc=s1 + V((0, 0, z)))
            vis(ob, [(a, hit + 10)])
    key(pl, f0, loc=(-8, -9, 0))
    key(pl, a + 10, loc=(-8, -8.5, 0))
    key(pl, hit - 2, loc=(-3.7, -13, 0))
    key(pl, f1, loc=(-3.7, -13, 0))
    bl = Acc("q2_blades")
    rng = random.Random(11)
    n = 0
    while n < 70:
        x, y = rng.uniform(-ARENA_R, ARENA_R), rng.uniform(-ARENA_R, ARENA_R)
        q = V((x, y, 0))
        if q.length > ARENA_R - 0.5 or any((q - e).length < SAFE_R + 0.6 for e in ends):
            continue
        spike(bl, "m_glow", (x, y, 0.0), (x, y, 2.6), 0.18, 4)
        n += 1
    blades = new_ob("Q2_Blades", mesh_from_acc("Q2_Blades", bl))
    key(blades, hit - 6, loc=(0, 0, 14))
    key(blades, hit, loc=(0, 0, 0))
    vis(blades, [(hit - 6, hit + 12)])
    BEATS["MoonveilDrift"] = dict(start=f0, a=a, up=up, hit=hit, end=f1)
    CLIPS["MoonveilDrift"] = (f0, f1, "Skill 4: Moonveil Drift (drifting safe circles)")
    label("MoonveilDrift", f"MOONVEIL DRIFT  -  whole arena except safe circles r9 that DRIFT  (warn {W_DRIFT}s)", f0, f1)


def c_death(pl, f0):
    f1 = f0 + 72
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    R("Thorax", f0 + 10, x=-20)                       # recoils up
    R("Head", f0 + 10, x=-25, z=10)
    for side, sx in (("L", -1), ("R", 1)):
        R(f"Arm{side}_Up", f0 + 10, x=-60, z=-sx * 30)
        R(f"Wing{side}_Fore", f0 + 10, y=lift(sx, 55))
        R(f"Wing{side}_Hind", f0 + 10, y=lift(sx, 45))
    key(O["Root"], f0 + 36, loc=(0, 0, -0.3), rot=(0, rad(20), rad(8)))
    key(O["Root"], f1, loc=(0, 0, -1.1), rot=(0, rad(78), rad(12)))
    R("Thorax", f1, x=30)
    R("Head", f1, x=35, z=-15)
    R("Abdomen", f1, x=-10, z=12)
    for side, sx in (("L", -1), ("R", 1)):
        R(f"Arm{side}_Up", f1, x=40, z=sx * 20)
        R(f"Arm{side}_Low", f1, x=-70)
        R(f"Wing{side}_Fore", f1, y=lift(sx, -35), z=fold(sx, 20))
        R(f"Wing{side}_Hind", f1, y=lift(sx, -30), z=fold(sx, 15))
        for i in (1, 2):                              # legs curl in
            R(f"Leg{side}{i}_Up", f1, y=lift(sx, 30), z=swing(sx, 15 if i == 1 else -15))
            R(f"Leg{side}{i}_Low", f1, y=lift(sx, -70))
    CLIPS["Death"] = (f0, f1, "Death")
    label("Death", "DEATH", f0, f1)


# ---------------------------------------------------------------- build
def ghost_mesh():
    acc = Acc("q2ghost")
    part_thorax(acc)
    part_abdomen(acc)
    part_head(acc)
    for sx in (-1, 1):
        part_arm_up(acc, sx)
        part_arm_low(acc, sx)
        part_wing(acc, "F", sx)
        part_wing(acc, "H", sx)
        for i in (1, 2):
            part_leg_up(acc, sx, i)
            part_leg_low(acc, sx, i)
    return mesh_from_acc("Q2_Ghost", acc, single_mat=flat_mat("Q_GhostMat", (0.55, 1.0, 0.95), 0.35, 1.5))


def build_anims():
    global RED, FILL, HIT, EDGE
    scn = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    scn.render.fps = FPS
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    _ns_g = globals()
    _ns_g["RED"] = flat_mat("Q_Red", (0.95, 0.12, 0.1), 0.38, 0.6)
    _ns_g["FILL"] = flat_mat("Q_RedFill", (0.75, 0.05, 0.04), 0.5, 0.4)
    _ns_g["HIT"] = flat_mat("Q_Hit", (1.0, 0.96, 0.9), 0.75, 2.5)
    _ns_g["EDGE"] = flat_mat("Q_Edge", (1.0, 0.35, 0.3), 1.0, 1.5)
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "BEZIER"
    try:
        build_arena()
        PIVOT.clear()
        root = build_queen()
        O["Root"] = root
        for ch in root.children_recursive:          # names may carry .001 when the final scene also exists
            O[ch.name.split(".")[0][3:]] = ch
        assert all(j in O for j in JOINTS), [j for j in JOINTS if j not in O]
        pl = build_player()
        gm = ghost_mesh()
        f = 1
        for fn in (c_idle, c_walk, c_run, c_twin, c_gale, c_pounce):
            fn(pl, f)
            f = max(c[1] for c in CLIPS.values()) + 20
        c_grid(pl, f, gm)
        f = max(c[1] for c in CLIPS.values()) + 20
        for fn in (c_drift, c_death):
            fn(pl, f)
            f = max(c[1] for c in CLIPS.values()) + 20
    finally:
        prefs.keyframe_new_interpolation_type = old
    w = bpy.data.worlds.get("B2C_World") or bpy.data.worlds.new("B2C_World")
    w.use_nodes = True
    scn.world = w
    for name, energy, colour, rot in (("key", 4.0, (1.0, 0.97, 0.9), (52, 0, -38)), ("rim", 3.6, (0.55, 1.0, 0.9), (68, 0, 145)),
                                      ("fill", 2.0, (0.8, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("Q2A_" + name, bpy.data.lights.new("Q2A_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        sun.data.use_shadow = name == "key"
        scn.collection.objects.link(sun)
    for cn, target, off, lens in (("Q_CamWide", V((0, -2, 0)), V((0, -36, 30)), 30), ("Q_CamClose", V((0, -0.5, 3.4)), V((11, -16, 6.5)), 40),
                                  ("Q_CamTop", V((0, -1, 0)), V((0, -0.01, 62)), 33), ("Q_CamSide", V((0, 1.0, 3.0)), V((-19, -1, 3.0)), 42)):
        cam = bpy.data.objects.new(cn, bpy.data.cameras.new(cn))
        scn.collection.objects.link(cam)
        aim(cam, target, off, lens)
    scn.camera = bpy.data.objects["Q_CamClose"]
    json.dump({k: {"start": v[0], "end": v[1], "beats": BEATS.get(k, {})} for k, v in CLIPS.items()}, open(os.path.join(OUT2, "queen_clips.json"), "w"), indent=1)
    return scn


ORDERQ = ["Idle", "Walk", "Run", "TwinScythe", "GalePursuit", "LotusPounce", "MirageGrid", "MoonveilDrift", "Death"]
CAM_FOR = {"Idle": "Q_CamClose", "Walk": "Q_CamSide", "Run": "Q_CamSide", "TwinScythe": "Q_CamClose", "GalePursuit": "Q_CamWide",
           "LotusPounce": "Q_CamWide", "MirageGrid": "Q_CamWide", "MoonveilDrift": "Q_CamWide", "Death": "Q_CamClose"}


class QUEEN_OT_play(bpy.types.Operator):
    bl_idname = "queen.play"
    bl_label = "Play queen clip"
    clip: bpy.props.StringProperty(default="Idle")

    def execute(self, context):
        sc = bpy.data.scenes[SCENE]
        context.window.scene = sc
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        a, b, _ = CLIPS[self.clip]
        sc.frame_start, sc.frame_end = a, b
        if context.scene.get("queen_auto_cam", True):
            sc.camera = bpy.data.objects[CAM_FOR.get(self.clip, "Q_CamWide")]
        sc.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class QUEEN_OT_cam(bpy.types.Operator):
    bl_idname = "queen.cam"
    bl_label = "Queen camera"
    cam: bpy.props.StringProperty(default="Q_CamWide")

    def execute(self, context):
        sc = bpy.data.scenes[SCENE]
        sc.camera = bpy.data.objects[self.cam]
        sc["queen_auto_cam"] = False
        return {"FINISHED"}


class QUEEN_OT_autocam(bpy.types.Operator):
    bl_idname = "queen.autocam"
    bl_label = "Auto camera per clip"

    def execute(self, context):
        bpy.data.scenes[SCENE]["queen_auto_cam"] = True
        return {"FINISHED"}


class QUEEN_OT_labels(bpy.types.Operator):
    bl_idname = "queen.labels"
    bl_label = "Toggle labels"

    def execute(self, context):
        for ob in bpy.data.scenes[SCENE].objects:
            if ob.name.startswith("Label_"):
                ob.hide_set(not ob.hide_get())
        return {"FINISHED"}


class QUEEN_PT_panel(bpy.types.Panel):
    bl_label = "Mist Wing Queen: clips"
    bl_idname = "QUEEN_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Queen"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.35
        for k in ORDERQ:
            if k in CLIPS:
                col.operator("queen.play", text=CLIPS[k][2], icon="PLAY").clip = k
        self.layout.label(text="Space = pause / play")
        self.layout.label(text="Red = warning, dark fill = time left, white = hit")
        self.layout.separator()
        self.layout.label(text="Camera")
        c2 = self.layout.column(align=True)
        c2.operator("queen.autocam", text="Auto (best per clip)")
        for lab, cn in (("Close", "Q_CamClose"), ("Side", "Q_CamSide"), ("Wide (arena)", "Q_CamWide"), ("Top view", "Q_CamTop")):
            c2.operator("queen.cam", text=lab).cam = cn
        self.layout.operator("queen.labels", text="Show / hide labels", icon="HIDE_OFF")


def register_q():
    for n in ("QUEEN_PT_panel", "QUEEN_OT_play", "QUEEN_OT_cam", "QUEEN_OT_autocam", "QUEEN_OT_labels"):
        old = getattr(bpy.types, n, None)
        if old:
            bpy.utils.unregister_class(old)
    for cls in (QUEEN_OT_play, QUEEN_OT_cam, QUEEN_OT_autocam, QUEEN_OT_labels, QUEEN_PT_panel):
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


if not globals().get("QA_HELPERS_ONLY"):
    build_anims()
    register_q()
    print("queen anims ready: N > Queen;", {k: v[:2] for k, v in CLIPS.items()})
