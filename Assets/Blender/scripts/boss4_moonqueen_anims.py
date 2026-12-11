"""
Aetherspire Online - Floor 4 boss MOON QUEEN IDOL: every clip on the jointed final model (boss4_moonqueen_final.py) with the skill
areas drawn at game size (studs -> metres). Draft skills 2026-12-11 (the claws are the weapon; crystals-to-break are NOT used here -
user: only bosses 6 and 7 get crystals):
  Idle, Float (move loop), ClawRake (basic: rake arc then stab line), CrescentRend (X on the target), GlacialTalons (DONUT - run in),
  MoonfallShove (KNOCKBACK toward the spiked edge), LunarEclipse (HP<60%: hide behind ice PILLARS), FrozenDecree (DON'T MOVE),
  HaloReaping (HP<30%: the three crescents fly out as boomerangs and come back), Death
Side panel N > "MoonQueen": one Play button per clip, cameras, labels. Red = warning, dark fill = time left, white = hit,
green = safe, blue block = player.
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss4_moonqueen_anims.py", encoding="utf-8").read(), {})   (scene "Boss4MoonQueenAnims")
Clip table -> Boss4Rework/moonqueen_clips.json
"""
import bpy, bmesh, math, os, random, json
from mathutils import Vector, Quaternion, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["Q4_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_moonqueen_final.py"), encoding="utf-8").read(), _ns)
Z = {"B2MM_HELPERS_ONLY": True}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_mantis_moves.py"), encoding="utf-8").read(), Z)
key, vis, face_yaw, fwd, flat_mat, shape_mesh, txt, zone, label = (Z[n] for n in
    ("key", "vis", "face_yaw", "fwd", "flat_mat", "shape_mesh", "txt", "zone", "label"))
V = Vector
SCENE = "Boss4MoonQueenAnims"
rad = math.radians
ST = 1 / 2.85
FPS = 24


def sec(s):
    return int(round(s * FPS))


# areas (studs -> metres; placeholders) and warnings (s)
ARENA_R = 69 * ST
RAKE_A, RAKE_L = 110, 16 * ST          # basic rake arc
STAB_W, STAB_L = 5 * ST, 22 * ST       # basic stab line
X_W, X_L = 7 * ST, 44 * ST             # Crescent Rend X arms
DONUT_IN = 10 * ST                     # Glacial Talons: safe inside r10
SHOVE_A, SHOVE_L, SHOVE_PUSH = 180, 34 * ST, 26 * ST
EDGE_W = 5 * ST                        # spiked edge band
PILLAR_D = 30 * ST                     # Lunar Eclipse pillars 30 studs out
LANE_W = 7 * ST                        # Halo Reaping lanes
W_REND, W_TALON, W_SHOVE, W_ECLIPSE, W_DECREE, W_HALO = 1.6, 2.6, 1.8, 4.0, 3.0, 1.6

CLIPS, O, BEATS, REST = {}, {}, {}, {}
JOINTS = ["Mask", "Halo", "VeilA", "VeilB", "HandR_Claw", "HandL_Claw", "Motes"]
HANDK = ("R", "L")
SIDE = {k: v[2].normalized().cross(v[3].normalized()).normalized() for k, v in HANDS.items()}


def basis(u, face):
    """hand frame: u = finger / claw direction, face = palm normal (claws hook toward -face), s = blade width axis"""
    u = V(u).normalized()
    f = V(face)
    f = (f - u * f.dot(u)).normalized()
    s = u.cross(f).normalized()
    return Matrix((s, u, f)).transposed()


HANDREST = {k: basis(v[2], v[3]) for k, v in HANDS.items()}
LASTQ = {}


def R(n, f, x=0.0, y=0.0, z=0.0, d=(0, 0, 0)):
    """rotation in degrees + location offset from rest (mask, halo, veils, claws, motes)"""
    key(O[n], f, loc=tuple(REST[n] + V(d)), rot=(rad(x), rad(y), rad(z)))


def CL(k, f, ang):
    """claw curl (deg) round the hand's own side axis: + = clench, - = splay open"""
    e = Quaternion(SIDE[k], rad(ang)).to_euler()
    key(O[f"Hand{k}_Claw"], f, loc=tuple(REST[f"Hand{k}_Claw"]), rot=tuple(e))


def H(k, f, pos, u, face=None, m=None, curl=None, hint=(0, 0, 1)):
    """place hand k: world position, claw direction u, face = direction the BACK of the hand looks (palm = -face, claws
    curl toward the palm). For a cut give the motion m: the blades turn edge-first along it (face = +-(u x m)), with the
    back of the hand toward `hint` (default up = palm DOWN)"""
    if face is None:
        face = V(u).cross(V(m))
        if face.dot(V(hint)) < 0:
            face = -face
    q = (basis(u, face) @ HANDREST[k].transposed()).to_quaternion()
    last = LASTQ.get(k)
    if last is not None and last.dot(q) < 0:
        q.negate()
    LASTQ[k] = q.copy()
    ob = O["Hand" + k]
    ob.location = V(pos)
    ob.keyframe_insert("location", frame=f)
    ob.rotation_quaternion = q
    ob.keyframe_insert("rotation_quaternion", frame=f)
    if curl is not None:
        CL(k, f, curl)


def hands_idle(f, s=0.0):
    """guard pose: both hands hover PALM DOWN in front of the veil, claws reaching forward and down"""
    H("R", f, (2.9, -1.3, 3.3 + 0.25 * s), u=(0.15, -0.75, -0.65), face=(0, 0.2, 1), curl=10 * s)
    H("L", f, (-2.9, -1.3, 3.1 + 0.25 * (1 - s)), u=(-0.15, -0.75, -0.65), face=(0, 0.2, 1), curl=10 * (1 - s))


def rest(f, loc=(0, 0, 0), yaw=0.0):
    key(O["Root"], f, loc=loc, rot=(0, 0, yaw))
    for j in JOINTS:
        R(j, f)
    key(O["Halo"], f, sc=1.0)
    hands_idle(f)


def seal(f1):
    sc = bpy.context.window.scene
    sc.frame_set(f1)
    for ob in [O["Root"]] + [O[j] for j in JOINTS]:
        ob.keyframe_insert("location", frame=f1)
        ob.keyframe_insert("rotation_euler", frame=f1)
    for k in HANDK:
        O["Hand" + k].keyframe_insert("location", frame=f1)
        O["Hand" + k].keyframe_insert("rotation_quaternion", frame=f1)
    O["Halo"].keyframe_insert("scale", frame=f1)


def breathe(f, s):
    R("Mask", f, x=-2 * s, d=(0, 0, 0.12 * s))
    R("VeilA", f, x=4 * s)
    R("VeilB", f, x=-3 * s)
    R("Motes", f, z=8 * s)


# ---------------------------------------------------------------- clips
def c_idle(pl, f0):
    f1 = f0 + 72
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    for f, s in ((f0, 0), (f0 + 36, 1), (f1, 0)):
        breathe(f, s)
        R("Halo", f, y=3 * s)
        hands_idle(f, s)
    CLIPS["Idle"] = (f0, f1, "Idle (hover, loop)")
    label("Idle", "MOON QUEEN IDOL  -  idle (claws down, hooked at you)", f0, f1)


def c_float(pl, f0):
    f1 = f0 + 48
    rest(f0)
    key(pl, f0, loc=(0, -11, 0))
    for f, s in ((f0, 0), (f0 + 24, 1), (f1, 0)):
        R("Mask", f, x=8, d=(0, 0, 0.1 * s))
        R("VeilA", f, x=22 + 4 * s)
        R("VeilB", f, x=6 - 4 * s)
        R("Halo", f, x=-6)
        H("R", f, (2.6, 0.9, 3.5 + 0.2 * s), u=(0.25, 1, -0.5), face=(0, 0, 1), curl=15)       # claws trail behind, palm down
        H("L", f, (-2.6, 1.1, 3.7 - 0.2 * s), u=(-0.25, 1, -0.5), face=(0, 0, 1), curl=15)
        R("Motes", f, z=20 * s)
    CLIPS["Float"] = (f0, f1, "Float (move loop, in place)")
    label("Float", "FLOAT  (in place - the game moves it; claws trail behind)", f0, f1)


def c_rake(pl, f0):
    h1, h2 = f0 + 20, f0 + 40
    f1 = f0 + 66
    rest(f0)
    key(pl, f0, loc=(0.5, -5.0, 0))
    # 1: right claws cock out to the right, then RAKE across the front, blades edge-first, tips low
    H("R", f0 + 12, (4.4, -0.4, 2.6), u=(0.35, -1, -0.3), m=(-1, -0.2, 0), curl=25)
    R("Mask", f0 + 12, z=-10)
    H("R", h1 - 3, (2.2, -3.7, 1.6), u=(0.1, -1, -0.35), m=(-1, 0, 0), curl=15)
    H("R", h1, (-1.6, -4.2, 1.2), u=(-0.35, -1, -0.35), m=(-1, 0.3, 0), curl=25)
    R("Mask", h1, z=8, x=4)
    H("R", h1 + 10, (-3.4, -2.8, 1.4), u=(-0.8, -0.7, -0.3), m=(-0.6, 1, 0), curl=30)
    # 2: left claws draw back, then STAB straight ahead (all tips together, palm down)
    H("L", h1 + 4, (-2.6, 0.4, 2.4), u=(0.2, -1, -0.15), face=(0, 0, 1), curl=15)
    H("L", h2, (-0.4, -5.6, 1.3), u=(0.1, -1, -0.1), face=(0, 0, 1), curl=0)
    R("Mask", h2, z=-6, x=6)
    H("L", h2 + 8, (-0.5, -5.3, 1.35), u=(0.1, -1, -0.1), face=(0, 0, 1), curl=5)
    R("Mask", f1)
    hands_idle(f1)
    zone("Z_Rake", "sector", RAKE_L, RAKE_A, (0, 0, 0), 0.0, h1, h1, flash=7, fill=False)
    zone("Z_Stab", "rect", STAB_W, STAB_L, (0, -STAB_L / 2, 0), 0.0, h2, h2, flash=7, fill=False)
    BEATS["ClawRake"] = dict(start=f0, hit1=h1, hit2=h2, end=f1)
    CLIPS["ClawRake"] = (f0, f1, "Basic: Claw Rake (rake + stab)")
    label("ClawRake", "CLAW RAKE (basic)  -  claw rake 110 deg x 16 studs, then claw stab 5 x 22, no warning", f0, f1)


def c_rend(pl, f0):
    w = sec(W_REND)
    warn = f0 + 8
    hit = warn + w
    f1 = hit + 30
    tgt = V((2.0, -8.5, 0))
    rest(f0)
    key(pl, f0, loc=tuple(tgt))
    key(pl, warn + 8, loc=tuple(tgt))
    key(pl, hit - 6, loc=tuple(tgt + V((4.2, 0.2, 0))))
    key(pl, f1, loc=tuple(tgt + V((4.2, 0.2, 0))))
    # both claws raised high and crossed over the crown, then each slashes DOWN diagonally through the target (the X)
    for f, z in ((warn + 10, 0.0), (hit - 4, 0.3)):
        H("R", f, (-1.6, -1.0, 6.6 + z), u=(-0.35, 0.25, 1), face=(0, -1, 0.3), curl=30)
        H("L", f, (1.6, -0.9, 6.4 + z), u=(0.35, 0.25, 1), face=(0, -1, 0.3), curl=30)
        R("Mask", f, x=-10)
    H("R", hit, (3.6, -6.6, 0.9), u=(0.35, -0.55, -1), m=(1, -0.5, -1), curl=25)
    H("L", hit, (0.4, -6.8, 1.3), u=(-0.35, -0.55, -1), m=(-1, -0.5, -1), curl=25)
    R("Mask", hit, x=10)
    H("R", hit + 8, (4.2, -7.0, 0.7), u=(0.4, -0.5, -1), m=(1, -0.5, -1), curl=30)
    H("L", hit + 8, (-0.2, -7.2, 1.1), u=(-0.4, -0.5, -1), m=(-1, -0.5, -1), curl=30)
    R("Mask", f1)
    hands_idle(f1)
    for i, a in enumerate((45, -45)):
        zone(f"Z_Rend{i}", "rect", X_W, X_L, tuple(tgt), rad(a), warn, hit, flash=7)
    BEATS["CrescentRend"] = dict(start=f0, warn=warn, hit=hit, end=f1)
    CLIPS["CrescentRend"] = (f0, f1, "Skill 1: Crescent Rend (X on you)")
    label("CrescentRend", f"CRESCENT REND  -  two crossing claw slashes, X of 7 x 44 studs on the target  (warn {W_REND}s)", f0, f1)


def c_talons(pl, f0):
    w = sec(W_TALON)
    warn = f0 + 10
    hit = warn + w
    f1 = hit + 34
    rest(f0)
    # both claws climb high over the crown pointing at the sky, then dive tip-first into the floor far out on either side
    for f, s in ((warn + 6, 0.0), (hit - 6, 0.6)):
        H("R", f, (1.6, 0.4, 6.8 + s), u=(0.15, 0.1, 1), face=(0, -1, 0.3), curl=35)
        H("L", f, (-1.6, 0.5, 7.0 + s), u=(-0.15, 0.1, 1), face=(0, -1, 0.3), curl=35)
        R("Mask", f, x=-14, d=(0, 0, 0.4))
        R("Halo", f, x=-10)
        R("VeilA", f, x=-10)
    H("R", hit, (6.2, -4.4, 0.9), u=(0.1, -0.2, -1), face=(0, -1, 0.3), curl=40)
    H("L", hit, (-6.4, -3.6, 0.9), u=(-0.1, -0.2, -1), face=(0, -1, 0.3), curl=40)
    R("Mask", hit, x=14, d=(0, 0, -0.3))
    R("VeilA", hit, x=18)
    H("R", hit + 12, (6.2, -4.4, 0.75), u=(0.1, -0.2, -1), face=(0, -1, 0.3), curl=45)
    H("L", hit + 12, (-6.4, -3.6, 0.75), u=(-0.1, -0.2, -1), face=(0, -1, 0.3), curl=45)
    for j in ("Mask", "Halo", "VeilA"):
        R(j, f1)
    hands_idle(f1)
    zone("Z_Donut", "ring", (DONUT_IN + ARENA_R) / 2, ARENA_R - DONUT_IN, (0, 0, 0), 0.0, warn, hit, flash=8)
    safe = Z["new_ob"]("Z_DonutSafe", shape_mesh("Z_DonutSafe", "ring", DONUT_IN, 0.18, 0.06, segs=48))
    safe.data.materials.append(flat_mat("X_SafeRing", (0.85, 1.0, 0.9), 1.0, 3.0))
    vis(safe, [(warn, hit + 8)])
    key(pl, f0, loc=(1.0, -12.0, 0))
    key(pl, warn + 10, loc=(1.0, -12.0, 0))
    key(pl, hit - 8, loc=(0.6, -2.6, 0))
    key(pl, f1, loc=(0.6, -2.6, 0))
    BEATS["GlacialTalons"] = dict(start=f0, warn=warn, hit=hit, end=f1)
    CLIPS["GlacialTalons"] = (f0, f1, "Skill 2: Glacial Talons (donut - run in)")
    label("GlacialTalons", f"GLACIAL TALONS  -  claws dive into the floor: DONUT, everything outside r10 studs is hit, run IN  (warn {W_TALON}s)", f0, f1)


def spike_ring():
    acc = Acc("q4edge")
    for k in range(40):
        a = k * TAU / 40
        r = ARENA_R - EDGE_W * 0.4
        crystal(acc, P(math.cos(a) * r, math.sin(a) * r, 0), 1.4 + (k % 3) * 0.5, 0.35, ("f_ice", "f_iceL")[k % 2],
                lean=(-math.cos(a) * 0.3, -math.sin(a) * 0.3))
    return Z["new_ob"]("Q4_EdgeSpikes", mesh_from_acc("Q4_EdgeSpikes", acc))


def c_shove(pl, f0, spikes):
    w = sec(W_SHOVE)
    warn = f0 + 8
    hit = warn + w
    f1 = hit + 34
    rest(f0)
    # the right claws reach far out to the right, then SWEEP round the whole front low and wide, tips pointing outward,
    # blades edge-first, hurling whoever they catch
    for f, p in ((warn + 8, (5.0, 1.0, 1.6)), (hit - 4, (5.2, 1.3, 1.6))):
        H("R", f, p, u=(1, -0.1, -0.2), m=(0, -1, 0), curl=35)
    R("Mask", warn + 8, z=-14)
    H("R", hit - 2, (3.6, -3.8, 1.4), u=(0.7, -0.7, -0.15), m=(-0.7, -0.7, 0), curl=30)
    H("R", hit, (0.0, -5.4, 1.3), u=(0, -1, -0.15), m=(-1, 0, 0), curl=30)
    R("Mask", hit, z=12, x=6)
    H("R", hit + 6, (-3.8, -3.6, 1.4), u=(-0.7, -0.7, -0.15), m=(-0.7, 0.7, 0), curl=20)
    H("R", hit + 12, (-5.0, -0.6, 1.6), u=(-1, -0.1, -0.2), m=(0, 1, 0), curl=10)
    R("Mask", f1)
    hands_idle(f1)
    zone("Z_Shove", "sector", SHOVE_L, SHOVE_A, (0, 0, 0), 0.0, warn, hit, flash=7)
    band = Z["new_ob"]("Z_EdgeBand", shape_mesh("Z_EdgeBand", "ring", ARENA_R - EDGE_W / 2, EDGE_W, 0.05, segs=64))
    band.data.materials.append(Z["RED"])
    vis(band, [(warn, f1)])
    key(spikes, warn, sc=(1, 1, 0.02))
    key(spikes, warn + 10, sc=(1, 1, 1))
    key(spikes, f1 - 6, sc=(1, 1, 1))
    key(spikes, f1, sc=(1, 1, 0.02))
    vis(spikes, [(warn, f1)])
    p0 = V((-1.5, -5.5, 0))
    p1 = p0 + V((0, -SHOVE_PUSH, 0)) * 0.6 + V((-SHOVE_PUSH * 0.2, 0, 0))
    key(pl, f0, loc=(-1.5, -14, 0))
    key(pl, warn + 6, loc=(-1.5, -14, 0))
    key(pl, hit - 4, loc=tuple(p0))
    key(pl, hit, loc=tuple(p0))
    key(pl, hit + 9, loc=tuple(p1 + V((0, 0, 0.8))))
    key(pl, hit + 14, loc=tuple(p1))
    key(pl, f1, loc=tuple(p1))
    t = txt("KNOCKBACK 26 studs  >>>", (-1.5, -9.0, 0.12), 0.75, flat=True, name="T_Shove")
    t.rotation_euler = (0, 0, rad(90))
    vis(t, [(warn, hit + 14)])
    BEATS["MoonfallShove"] = dict(start=f0, warn=warn, hit=hit, end=f1)
    CLIPS["MoonfallShove"] = (f0, f1, "Skill 3: Moonfall Sweep (knockback to the edge)")
    label("MoonfallShove", f"MOONFALL SWEEP  -  claws sweep a half circle 34 studs, KNOCKBACK 26 toward the spiked edge  (warn {W_SHOVE}s)", f0, f1)


def pillar_mesh(i):
    acc = Acc(f"q4pil{i}")
    crystal(acc, P(0, 0, 0), 4.6, 0.85, "f_iceD")
    crystal(acc, P(0.4, 0.2, 0), 3.2, 0.5, "f_ice", lean=(0.4, 0.2))
    crystal(acc, P(-0.4, -0.1, 0), 2.6, 0.45, "f_iceL", lean=(-0.3, -0.2))
    return mesh_from_acc(f"Q4_Pillar{i}", acc)


def c_eclipse(pl, f0):
    w = sec(W_ECLIPSE)
    rise = f0 + 8
    warn = rise + 14
    hit = warn + w
    f1 = hit + 40
    rest(f0)
    angs = [rad(30), rad(120), rad(210), rad(300)]
    green = flat_mat("X_Safe", (0.1, 0.85, 0.35), 0.9, 0.6)
    for i, a in enumerate(angs):
        d = V((math.sin(a), -math.cos(a), 0))
        c = d * PILLAR_D
        pob = Z["new_ob"](f"Q4_Pillar{i}", pillar_mesh(i), loc=tuple(c))
        key(pob, rise, sc=(1, 1, 0.02))
        key(pob, warn, sc=(1, 1, 1))
        key(pob, hit + 10, sc=(1, 1, 1))
        key(pob, hit + 16, sc=(1.4, 1.4, 0.02))
        vis(pob, [(rise, hit + 16)])
        Ls = ARENA_R - PILLAR_D - 1.0
        sh = Z["new_ob"](f"Z_Shadow{i}", shape_mesh(f"Z_Shadow{i}", "rect", 2.4, Ls, 0.08), loc=tuple(c + d * (Ls / 2 + 0.9)))
        sh.rotation_euler = (0, 0, a)
        sh.data.materials.append(green)
        vis(sh, [(warn, hit + 6)])
    zone("Z_Eclipse", "disc", ARENA_R, 0, (0, 0, 0), 0.0, warn, hit, flash=10, hit_mat=flat_mat("X_HitMoon", (0.8, 0.95, 1.0), 0.55, 1.6))
    key(O["Root"], warn, loc=(0, 0, 1.4), rot=(0, 0, 0))
    key(O["Root"], hit, loc=(0, 0, 1.8), rot=(0, 0, 0))
    key(O["Root"], f1, loc=(0, 0, 0), rot=(0, 0, 0))
    R("Halo", warn, y=0)
    R("Halo", hit, y=360)
    R("Halo", hit + 1, y=0)
    # claws raised wide to the sky, splayed, while the moonlight builds
    for f in (warn, hit - 2):
        R("Mask", f, x=18)
        H("R", f, (3.2, 0.0, 6.4), u=(0.35, 0, 1), face=(0, -1, 0.3), curl=35)
        H("L", f, (-3.2, 0.0, 6.6), u=(-0.35, 0, 1), face=(0, -1, 0.3), curl=35)
        R("VeilA", f, x=-12)
    R("Mask", hit, x=24)
    for j in ("Mask", "VeilA", "Halo"):
        R(j, f1)
    hands_idle(f1)
    a = angs[0]
    d = V((math.sin(a), -math.cos(a), 0))
    key(pl, f0, loc=(-2, -11, 0))
    key(pl, warn + 20, loc=(-2, -11, 0))
    key(pl, hit - 12, loc=tuple(d * (PILLAR_D + 3.0)))
    key(pl, f1, loc=tuple(d * (PILLAR_D + 3.0)))
    BEATS["LunarEclipse"] = dict(start=f0, rise=rise, warn=warn, hit=hit, end=f1)
    CLIPS["LunarEclipse"] = (f0, f1, "Skill 4: Lunar Eclipse (HP<60%, hide behind a pillar)")
    label("LunarEclipse", f"LUNAR ECLIPSE (HP < 60%)  -  4 ice pillars rise, moonlight hits the whole arena: hide in a pillar's shadow  (warn {W_ECLIPSE}s)", f0, f1)


def c_decree(pl, f0):
    w = sec(W_DECREE)
    mark = f0 + 16
    end = mark + w
    f1 = end + 30
    rest(f0)
    # claws cross into an X in front of the mask (the decree), then rip apart wide, blades out, as the mark seals
    H("R", mark - 4, (-0.8, -1.9, 4.8), u=(-0.55, -0.1, 1), face=(0, -1, 0.3), curl=10)
    H("L", mark - 4, (0.8, -2.0, 4.5), u=(0.55, -0.1, 1), face=(0, -1, 0.3), curl=10)
    R("Mask", mark - 4, x=-6)
    H("R", mark + 6, (3.6, -1.4, 4.6), u=(0.85, -0.35, 0.5), m=(1, 0, -0.3), curl=35, hint=(0, -1, 0.5))
    H("L", mark + 6, (-3.6, -1.4, 4.4), u=(-0.85, -0.35, 0.5), m=(-1, 0, -0.3), curl=35, hint=(0, -1, 0.5))
    R("Mask", mark + 6, x=6)
    H("R", end, (3.5, -1.4, 4.5), u=(0.85, -0.35, 0.5), m=(1, 0, -0.3), curl=30, hint=(0, -1, 0.5))
    H("L", end, (-3.5, -1.4, 4.3), u=(-0.85, -0.35, 0.5), m=(-1, 0, -0.3), curl=30, hint=(0, -1, 0.5))
    R("Mask", end, x=6)
    R("Mask", f1)
    hands_idle(f1)
    p = V((3.0, -9.0, 0))
    key(pl, f0, loc=tuple(p + V((-2.5, 0, 0))))
    key(pl, mark - 2, loc=tuple(p))
    key(pl, f1, loc=tuple(p))
    sig = Z["new_ob"]("Z_Decree", shape_mesh("Z_Decree", "ring", 1.1, 0.12, 0.0, segs=32))
    sig.data.materials.append(flat_mat("X_Decree", (0.55, 0.95, 1.0), 1.0, 3.0))
    sig.parent = pl
    sig.location = (0, 0, 2.6)
    key(sig, mark, sc=1.4)
    key(sig, end, sc=0.4)
    vis(sig, [(mark, end)])
    t = txt("DON'T MOVE (3 s) - moving = frozen", tuple(p + V((0, 0, 3.6))), 0.6, name="T_Decree")
    vis(t, [(mark, end)])
    BEATS["FrozenDecree"] = dict(start=f0, mark=mark, end=end, f1=f1)
    CLIPS["FrozenDecree"] = (f0, f1, "Skill 5: Frozen Decree (don't move)")
    label("FrozenDecree", f"FROZEN DECREE  -  everyone marked {W_DECREE}s: whoever moves is frozen (stun + damage)", f0, f1)


def blade_mesh(i, r, col):
    acc = Acc(f"q4blade{i}")
    crescent(acc, col, P(0, 0, 0), r, 0.45, a0=0.0, a1=0.5, depth=0.12)
    me = mesh_from_acc(f"Q4_Blade{i}", acc)
    for v in me.vertices:
        v.co = V((v.co.x, v.co.z, v.co.y))
    return me


def c_halo(pl, f0):
    w = sec(W_HALO)
    warn = f0 + 10
    go = warn + w
    out = go + sec(1.0)
    back = out + sec(1.0)
    f1 = back + 30
    rest(f0)
    yaws = [rad(0), rad(120), rad(240)]
    # claws raised beside the crown, then flung outward (the throw) as the crescents leave, raised again to catch them
    for f in (warn, go - 3):
        R("Mask", f, x=-12)
        H("R", f, (2.6, -0.4, 5.8), u=(0.4, 0.1, 1), face=(0, -1, 0.3), curl=25)
        H("L", f, (-2.6, -0.4, 5.9), u=(-0.4, 0.1, 1), face=(0, -1, 0.3), curl=25)
    H("R", go + 3, (4.2, -2.2, 4.4), u=(0.8, -0.6, 0.0), m=(1, -0.5, -0.4), curl=35, hint=(0, -1, 0.5))
    H("L", go + 3, (-4.2, -2.2, 4.5), u=(-0.8, -0.6, 0.0), m=(-1, -0.5, -0.4), curl=35, hint=(0, -1, 0.5))
    H("R", back - 4, (2.6, -0.4, 5.8), u=(0.4, 0.1, 1), face=(0, -1, 0.3), curl=25)
    H("L", back - 4, (-2.6, -0.4, 5.9), u=(-0.4, 0.1, 1), face=(0, -1, 0.3), curl=25)
    key(O["Halo"], go - 1, sc=1.0)
    key(O["Halo"], go, sc=0.01)
    key(O["Halo"], back, sc=0.01)
    key(O["Halo"], back + 2, sc=1.0)
    R("Mask", go, x=8)
    R("Mask", back, x=-6)
    R("Mask", f1)
    hands_idle(f1)
    Lr = ARENA_R - 1.5
    for i, (y, (r, col)) in enumerate(zip(yaws, ((1.6, "f_moon"), (1.35, "f_iceD"), (1.1, "f_navyL")))):
        d = V((math.sin(y), -math.cos(y), 0))
        lane = Z["new_ob"](f"Z_Lane{i}", shape_mesh(f"Z_Lane{i}", "rect", LANE_W, Lr, 0.04), loc=tuple(d * Lr / 2))
        lane.rotation_euler = (0, 0, y)
        lane.data.materials.append(Z["RED"])
        vis(lane, [(warn, back)])
        b = Z["new_ob"](f"Q4_Fly{i}", blade_mesh(i, r, col))
        prefs = bpy.context.preferences.edit
        prefs.keyframe_new_interpolation_type = "LINEAR"
        key(b, go, loc=(0, 0, 4.4), rot=(0, 0, 0))
        key(b, out, loc=tuple(d * Lr + V((0, 0, 1.0))), rot=(0, 0, rad(900)))
        key(b, back, loc=(0, 0, 4.4), rot=(0, 0, rad(1800)))
        prefs.keyframe_new_interpolation_type = "BEZIER"
        vis(b, [(go, back)])
        for hf in (go + (out - go) // 2, out + (back - out) // 2):
            hm = Z["new_ob"](f"Z_LaneHit{i}_{hf}", shape_mesh(f"Z_LaneHit{i}_{hf}", "rect", LANE_W, Lr, 0.07), loc=tuple(d * Lr / 2))
            hm.rotation_euler = (0, 0, y)
            hm.data.materials.append(Z["HIT"])
            vis(hm, [(hf - 3, hf + 3)])
    key(pl, f0, loc=(0, -11, 0))
    key(pl, warn + 6, loc=(0, -11, 0))
    key(pl, go - 2, loc=(5.5, -9.0, 0))
    key(pl, f1, loc=(5.5, -9.0, 0))
    BEATS["HaloReaping"] = dict(start=f0, warn=warn, go=go, out=out, back=back, end=f1)
    CLIPS["HaloReaping"] = (f0, f1, "Skill 6: Halo Reaping (HP<30%, boomerangs)")
    label("HaloReaping", f"HALO REAPING (HP < 30%)  -  3 crescents fly out along 3 lanes 7 studs wide and COME BACK  (warn {W_HALO}s)", f0, f1)


def c_death(pl, f0):
    f1 = f0 + 90
    rest(f0)
    key(pl, f0, loc=(0, -12, 0))
    R("Mask", f0 + 14, x=-20, d=(0, 0, 0.4))
    H("R", f0 + 14, (3.2, -0.6, 4.6), u=(0.4, 0, 1), face=(0, -1, 0.3), curl=35)       # claws thrown up in a spasm
    H("L", f0 + 14, (-3.2, -0.6, 5.0), u=(-0.4, 0, 1), face=(0, -1, 0.3), curl=35)
    R("Halo", f0 + 14, x=-10)
    R("Mask", f1, x=35, z=10, d=(0, -0.4, -3.2))
    R("Halo", f1, x=60, d=(0, 0.6, -0.8))
    R("VeilA", f1, x=-25)
    R("VeilB", f1, x=10)
    H("R", f1, (3.4, -2.0, 0.35), u=(0.5, -1, 0), face=(0, 0, 1), curl=15)          # fall flat, claws spread on the floor
    H("L", f1, (-3.0, -2.6, 0.35), u=(-0.4, -1, 0), face=(0, 0, 1), curl=15)
    R("Motes", f1, d=(0, 0, -1.5))
    CLIPS["Death"] = (f0, f1, "Death")
    label("Death", "DEATH  (mask drops, claws fall flat)", f0, f1)


# ---------------------------------------------------------------- build
def build_arena():
    snow = flat_mat("Q4_Snow", (0.86, 0.9, 0.95), 1.0, 0.0)
    snow_d = flat_mat("Q4_SnowD", (0.45, 0.5, 0.6), 1.0, 0.0)
    ice = flat_mat("Q4_Ice", (0.4, 0.75, 0.95), 1.0, 0.5)
    fl = Z["new_ob"]("Arena", shape_mesh("Arena", "disc", ARENA_R + 1.2, 0, -0.02, segs=64))
    fl.data.materials.append(snow_d)
    fi = Z["new_ob"]("ArenaIn", shape_mesh("ArenaIn", "disc", ARENA_R, 0, 0.0, segs=64))
    fi.data.materials.append(snow)
    for nm, r, th in (("ArenaRing", ARENA_R, 0.25), ("ArenaMoon", 6.0, 0.12), ("ArenaMoon2", 12.0, 0.08)):
        o = Z["new_ob"](nm, shape_mesh(nm, "ring", r, th, 0.015, segs=64))
        o.data.materials.append(ice)
    acc = Acc("q4_peaks")
    for k in range(12):
        t = k * TAU / 12 + 0.2
        crystal(acc, P(math.cos(t) * (ARENA_R + 1.6), math.sin(t) * (ARENA_R + 1.6), 0), 4.0 + (k % 3) * 1.5, 1.0, ("f_ice", "f_iceD", "f_iceL")[k % 3])
    Z["new_ob"]("Peaks", mesh_from_acc("Peaks", acc))
    rul = Z["new_ob"]("Ruler10", shape_mesh("Ruler10", "rect", 10 * ST, 0.25, 0.03), loc=(-6, -21.5, 0))
    rul.data.materials.append(flat_mat("Q_White", (1, 1, 1), 1.0, 1.0))
    txt(" 10 studs", (-6, -22.6, 0.05), 0.7, flat=True)


def build_player():
    acc = Acc("q4_player")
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
        root = build_queen()
        O["Root"] = root
        for ch in root.children_recursive:
            O[ch.name.split(".")[0][3:]] = ch
        assert all(j in O for j in JOINTS), [j for j in JOINTS if j not in O]
        for j in JOINTS:
            REST[j] = V(O[j].location)
        for k in HANDK:
            O["Hand" + k].rotation_mode = "QUATERNION"
        LASTQ.clear()
        pl = build_player()
        spikes = spike_ring()
        f = 1
        for fn in (c_idle, c_float, c_rake, c_rend, c_talons):
            fn(pl, f)
            seal(max(c[1] for c in CLIPS.values()))
            f = max(c[1] for c in CLIPS.values()) + 20
        c_shove(pl, f, spikes)
        seal(max(c[1] for c in CLIPS.values()))
        f = max(c[1] for c in CLIPS.values()) + 20
        for fn in (c_eclipse, c_decree, c_halo, c_death):
            fn(pl, f)
            seal(max(c[1] for c in CLIPS.values()))
            f = max(c[1] for c in CLIPS.values()) + 20
    finally:
        prefs.keyframe_new_interpolation_type = old
    w = bpy.data.worlds.get("B4C_World") or bpy.data.worlds.new("B4C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.3, 0.36, 0.48, 1.0)
    scn.world = w
    for name, energy, colour, rot in (("key", 3.0, (0.95, 0.97, 1.0), (52, 0, -38)), ("rim", 2.6, (0.6, 0.85, 1.0), (68, 0, 145)),
                                      ("fill", 1.2, (0.8, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("Q4A_" + name, bpy.data.lights.new("Q4A_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        sun.data.use_shadow = name == "key"
        scn.collection.objects.link(sun)
    for cn, target, off, lens in (("Q_CamWide", V((0, -1, 0)), V((0, -38, 32)), 28), ("Q_CamClose", V((0, -0.5, 3.8)), V((-6, -15, 3.0)), 38),
                                  ("Q_CamTop", V((0, 0, 0)), V((0, -0.01, 66)), 32), ("Q_CamSide", V((0, 0, 3.8)), V((16, -4, 3.0)), 40)):
        cam = bpy.data.objects.new(cn, bpy.data.cameras.new(cn))
        scn.collection.objects.link(cam)
        aim(cam, target, off, lens)
    scn.camera = bpy.data.objects["Q_CamClose"]
    json.dump({k: {"start": v[0], "end": v[1], "beats": BEATS.get(k, {})} for k, v in CLIPS.items()},
              open(os.path.join(OUT4, "moonqueen_clips.json"), "w"), indent=1)
    return scn


ORDERQ = ["Idle", "Float", "ClawRake", "CrescentRend", "GlacialTalons", "MoonfallShove", "LunarEclipse", "FrozenDecree", "HaloReaping", "Death"]
CAM_FOR = {"Idle": "Q_CamClose", "Float": "Q_CamSide", "ClawRake": "Q_CamClose", "CrescentRend": "Q_CamWide", "GlacialTalons": "Q_CamWide",
           "MoonfallShove": "Q_CamWide", "LunarEclipse": "Q_CamWide", "FrozenDecree": "Q_CamClose", "HaloReaping": "Q_CamTop", "Death": "Q_CamClose"}


class MOONQ_OT_play(bpy.types.Operator):
    bl_idname = "moonq.play"
    bl_label = "Play moon queen clip"
    clip: bpy.props.StringProperty(default="Idle")

    def execute(self, context):
        sc = bpy.data.scenes[SCENE]
        context.window.scene = sc
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        a, b, _ = CLIPS[self.clip]
        sc.frame_start, sc.frame_end = a, b
        if sc.get("moonq_auto_cam", True):
            sc.camera = bpy.data.objects[CAM_FOR.get(self.clip, "Q_CamWide")]
        sc.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class MOONQ_OT_cam(bpy.types.Operator):
    bl_idname = "moonq.cam"
    bl_label = "Moon queen camera"
    cam: bpy.props.StringProperty(default="Q_CamWide")

    def execute(self, context):
        sc = bpy.data.scenes[SCENE]
        sc.camera = bpy.data.objects[self.cam]
        sc["moonq_auto_cam"] = False
        return {"FINISHED"}


class MOONQ_OT_autocam(bpy.types.Operator):
    bl_idname = "moonq.autocam"
    bl_label = "Auto camera per clip"

    def execute(self, context):
        bpy.data.scenes[SCENE]["moonq_auto_cam"] = True
        return {"FINISHED"}


class MOONQ_OT_labels(bpy.types.Operator):
    bl_idname = "moonq.labels"
    bl_label = "Toggle labels"

    def execute(self, context):
        for ob in bpy.data.scenes[SCENE].objects:
            if ob.name.startswith("Label_"):
                ob.hide_set(not ob.hide_get())
        return {"FINISHED"}


class MOONQ_PT_panel(bpy.types.Panel):
    bl_label = "Moon Queen Idol: clips"
    bl_idname = "MOONQ_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "MoonQueen"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.35
        for k in ORDERQ:
            if k in CLIPS:
                col.operator("moonq.play", text=CLIPS[k][2], icon="PLAY").clip = k
        self.layout.label(text="Space = pause / play")
        self.layout.label(text="Red = warning, dark fill = time left")
        self.layout.label(text="White = hit, green = safe")
        self.layout.separator()
        self.layout.label(text="Camera")
        c2 = self.layout.column(align=True)
        c2.operator("moonq.autocam", text="Auto (best per clip)")
        for lab, cn in (("Close", "Q_CamClose"), ("Side", "Q_CamSide"), ("Wide (arena)", "Q_CamWide"), ("Top view", "Q_CamTop")):
            c2.operator("moonq.cam", text=lab).cam = cn
        self.layout.operator("moonq.labels", text="Show / hide labels", icon="HIDE_OFF")


def register_q():
    for n in ("MOONQ_PT_panel", "MOONQ_OT_play", "MOONQ_OT_cam", "MOONQ_OT_autocam", "MOONQ_OT_labels"):
        old = getattr(bpy.types, n, None)
        if old:
            bpy.utils.unregister_class(old)
    for cls in (MOONQ_OT_play, MOONQ_OT_cam, MOONQ_OT_autocam, MOONQ_OT_labels, MOONQ_PT_panel):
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


if not globals().get("Q4A_HELPERS_ONLY"):
    build_anims()
    register_q()
    print("moon queen anims ready: N > MoonQueen;", {k: v[:2] for k, v in CLIPS.items()})
