"""SOUL GRIMOIRE REWORK - whole set in one preview (user 2026-12-09: same skills, cooler; new shadows, "ท่าละตัว" = each move
shows its own shadow). Hunters A1 reaper / A2 oni blades / A3 blade wings, giants B1 demon lord / B2 abyss knight / B3 maw
(grim_shadow_concepts_v2.py). 3 basics + 11 skills, one Play button each (N panel, tab GrimRework). Preview only.
    exec(open(r"<repo>/Assets/Blender/scripts/grim_rework_all.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
V = Vector


def read(name):
    return open(os.path.join(SCR, name), encoding="utf-8").read()


# ============================================================================================ rig + character moves
_s = read("grimoire_skills.py")
_s = _s.split("fit_reach()\n\nGS_SPEC")[0].replace('"GrimoireSkills"', '"GrimRework"').replace(
    '.replace("GrimoireCombo", "GrimoireSkills")', '.replace("GrimoireCombo", "GrimRework")')
G = {"__name__": "grimall"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(_s, G)
K, RA, RB, RD, P, FWD, MS = (G[n] for n in ("K", "RA", "RB", "RD", "P", "FWD", "MOVES_SRC"))
OLD = dict(MS)
COMBO_SRC = {}
_c = read("grimoire_combo.py")
_c = _c[_c.index("RF = (0.45"):_c.index('COMBO = ["GrimCast1"')]
exec(_c, {"K": G["_K"]}, COMBO_SRC)
FPS = 30
G["FPS"] = FPS


def idle(t, ease="inout"):
    return {"t": t, "ease": ease, "idle": True}


def old_rel(name):
    return [dict(k) for k in OLD[name]["Keys"][1:]]


def hit_down(t, deep=False):  # right hand commands DOWN
    return K(t, "in", ((0.0, -0.75 if deep else -0.45, -0.20), (20 if deep else 12, 6, 0)), (-8, 6, 0), (0.52, 0.15, -14, 0), (-0.52, -0.45, 14, 0),
             P((0.45, -0.30 if deep else 0.0, -1.25), (0.0, -0.6, -0.8), (0, -1, 0)), P((-0.80, 0.15, -0.95), FWD), neck=(8, 0, 0))


def lift(t):  # right hand drawn back up
    return K(t, "out", ((0.0, -0.14, 0.12), (-10, -8, 0)), (6, -8, 0), (0.50, 0.15, -18, 0), (-0.50, 0.0, 14, 0),
             P((0.95, 1.75, -0.15), (0.1, 1.0, -0.1), (0, 0, -1)), P((-0.80, 0.50, -0.90), FWD), neck=(-12, 6, 0))


def slash_out(t, side=1):  # flat sweep, side 1 = to the right
    return K(t, "in", ((0.05 * side, -0.30, -0.15), (8, -20 * side, 0)), (-5, -18 * side, 0), (0.52, 0.18, -18, 0), (-0.50, -0.35, 12, 0),
             P((1.35 if side > 0 else -0.25, 0.55, -1.05), (0.7 * side, 0.1, -0.7), (0, -1, 0)), P((-0.75, 0.30, -1.00), FWD), neck=(2, 12 * side, 0))


BASIC = {"B1": (0.24, [dict(k) for k in COMBO_SRC["MOVES_SRC"]["GrimCast1"]["Keys"]] if "MOVES_SRC" in COMBO_SRC else None)}
_cm = {}
exec(read("grimoire_combo.py")[read("grimoire_combo.py").index("RF = (0.45"):read("grimoire_combo.py").index('COMBO = ["GrimCast1"')],
     {"K": G["_K"]}, _cm)
BASIC = {}
for n, src in (("B1", "GrimCast1"), ("B2", "GrimCast2"), ("B3", "GrimCast3")):
    keys = []
    for k in _cm["MOVES_SRC"][src]["Keys"]:
        keys.append(idle(k["t"], k.get("ease")) if k.get("idle") else dict(k))
    BASIC[n] = (_cm["MOVES_SRC"][src]["Strike"], keys)

# release moves: (ready style, cast seconds, strike after the release, keys relative to the release, effect length after the cast)
SKILLS = {
    "Swap": ("atk", 0.9, 0.30, old_rel("GrmSwap")[:2] + [slash_out(0.62, -1), slash_out(0.92, 1), lift(1.20), hit_down(1.35, True), hit_down(1.65, True), idle(2.1)], 2.7),
    "Gnaw": ("atk", 0.9, 0.18, old_rel("GrmGnaw")[:-1] + [slash_out(0.90, 1), slash_out(1.08, -1), lift(1.30), hit_down(1.45), idle(2.0)], 2.7),
    "Bind": ("atk", 1.0, 0.28, old_rel("GrmBind")[:3] + [lift(0.75), hit_down(0.92, True), hit_down(1.35, True), idle(1.8)], 2.8),
    "Fist": ("atk", 1.2, 0.40, old_rel("GrmFist")[:2] + [lift(0.70), hit_down(0.85), lift(1.15), hit_down(1.35, True), hit_down(1.75, True), idle(2.2)], 3.0),
    "Mire": ("atk", 1.2, 0.38, old_rel("GrmMire")[:3] + [lift(1.25), hit_down(1.55, True), hit_down(1.9, True), idle(2.35)], 3.2),
    "Clap": ("atk", 1.2, 0.40, old_rel("GrmClap")[:3] + [lift(0.9), hit_down(1.05, True), hit_down(1.45, True), idle(1.9)], 2.9),
    "Pact": ("buff", 0.7, 0.35, old_rel("GrmPact"), 2.4),
    "Twin": ("buff", 0.7, 0.30, old_rel("GrmTwin"), 2.6),
    "Harvest": ("buff", 0.9, 0.45, old_rel("GrmHarvest"), 2.8),
    "Embrace": ("def", 0.7, 0.34, old_rel("GrmEmbrace"), 2.7),
    "Veil": ("def", 0.45, 0.25, old_rel("GrmVeil"), 2.2),
}
LIST = [("Basic", "Basic attack x3"), ("Swap", "1 Shadow Swap  (A3)"), ("Gnaw", "2 Gnawing Shade  (A2)"), ("Bind", "3 Shadow Bind  (A1)"),
        ("Fist", "4 Giant's Fist  (B1)"), ("Mire", "5 Devouring Mire  (B3)"), ("Clap", "6 Night Clap  (B1)"), ("Pact", "7 Dark Pact  (buff)"),
        ("Twin", "8 Twin Shade  (buff)"), ("Harvest", "9 Soul Harvest  (party buff)"), ("Embrace", "10 Giant's Embrace  (B2)"), ("Veil", "11 Umbral Veil  (A3)")]
BASIC_AT = [0.0, 0.95, 1.9]
BASIC_LEN = 3.5

READY = {"atk": RA, "buff": RB, "def": RD}
MS.clear()
for name, (strike, keys) in BASIC.items():
    MS[name] = {"Strike": strike, "Keys": keys}
for name, (style, cast, strike, rel, length) in SKILLS.items():
    R_ = READY[style]
    keys = [idle(0.0, None), R_(0.25)]
    if cast >= 0.9:
        keys.append(R_((0.25 + cast) / 2, "inout", **({"r": (1.05, 0.85, -0.55)} if style == "atk" else {"l": (-0.95, 0.76, -0.70)})))
    keys.append(R_(cast, "inout"))
    keys += [dict(k, t=round(k["t"] + cast, 4)) for k in rel]
    MS[name] = {"Strike": cast + strike, "Keys": keys}
G["warnings"].clear()
G["fit_reach"]()
MOVES = G["build_moves"]()
WARN = list(G["warnings"])

START, BLOCK, t0 = {}, {}, 0.0
for sid, _ in LIST:
    dur = BASIC_LEN if sid == "Basic" else SKILLS[sid][1] + SKILLS[sid][4]
    START[sid], BLOCK[sid] = t0, dur
    t0 = round(t0 + dur, 4)
TOTAL = t0
IDLE0 = G["IDLE0"]
seq_keys = []


def push(key):
    if seq_keys and key["t"] <= seq_keys[-1]["t"] + 1e-3:
        seq_keys.pop()
    seq_keys.append(key)


for sid, _ in LIST:
    parts = [("B1", BASIC_AT[0]), ("B2", BASIC_AT[1]), ("B3", BASIC_AT[2])] if sid == "Basic" else [(sid, 0.0)]
    for name, off in parts:
        for i, k in enumerate(MOVES[name]["Keys"]):
            push(dict(k, t=round(START[sid] + off + k["t"], 4), ease="linear" if i == 0 else k["ease"]))
    push({"t": round(START[sid] + BLOCK[sid] - 0.04, 4), "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE0.items()}})
SEQ = {"Strike": 0, "Keys": seq_keys}

T = G["T"]
_iwa = G["idle_world_at"]
TZ = -16.0  # the locked target, studs ahead


def body_off(t):
    """warps are code in the game: Shadow Swap puts the caster next to the target, Umbral Veil steps back"""
    for sid, z, delay in (("Swap", -12.0, 0.34), ("Veil", 10.0, 0.18)):
        a = START[sid] + SKILLS[sid][1] + delay
        if a <= t < START[sid] + BLOCK[sid] - 0.05:
            return V((0, 0, z))
    return V((0, 0, 0))


def moved(spec_, move, t):
    W = _iwa(spec_, move, t)
    off = body_off(t)
    if off.length > 0:
        B = T(off.x, off.y, off.z)
        W = {k: B @ v for k, v in W.items()}
    return W


G["idle_world_at"] = moved
spec = G["IdleSpec"]("GrimRework", "Summoner grimoire rework", TOTAL, 1, G["gri_pose"], meshesL=("GrimoireBack", "GrimoireFront"),
                     floatLW=G["gri_float_world"], camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
spec.ref_torso = None
G["build_idle_preview"](spec, SEQ)

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, GY = G["PB"], G["to_bl"], G["GROUND_Y"]
for o in list(coll.objects):
    if o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)

# ============================================================================================ effect kit (staff kit, purple palette)
_h = read("staff_rework_concepts.py")
_h = _h[_h.index("def mat(name"):_h.index("# ------------------------------------------------------------------ A: your staff")].replace("STW_", "GRW_")
rng = random.Random(23)
UPV = V((0, 1, 0))
FW = V((0, 0, -1))
V0 = V((0, 0, 0))
TARGET, R, END, CAST, STRIKE = 16.0, 8.0, 3.0, 1.0, 1.3
FLOOR = V((0.0, GY + 0.1, -TARGET))
exec(_h)


def recolour(m, rgb, glow):
    m.diffuse_color = (*rgb, 1)
    em = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = glow


VOID, DEEPC, VIOLET, PURPLE, PALE = NIGHT, DEEP, BLUE, CYAN, WHITE
for m_, rgb, glow in ((NIGHT, (0.035, 0.008, 0.085), 1.0), (DEEP, (0.13, 0.03, 0.34), 1.0), (BLUE, (0.42, 0.10, 1.0), 1.4),
                      (CYAN, (0.85, 0.36, 1.0), 2.4), (WHITE, (1.0, 0.9, 1.0), 3.0)):
    recolour(m_, rgb, glow)
STRAW = mat("GRW_Straw", (0.30, 0.21, 0.08), 1.0)
ALLY = mat("GRW_Ally", (0.06, 0.22, 0.25), 1.0)


def bell(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


def lerpk(t, table):
    """piecewise smooth interpolation of floats / tuples / Vectors"""
    if t <= table[0][0]:
        return table[0][1]
    for (a, va), (b, vb) in zip(table, table[1:]):
        if t <= b:
            k = sm((t - a) / (b - a))
            if isinstance(va, tuple):
                return tuple(x + (y - x) * k for x, y in zip(va, vb))
            if isinstance(va, Vector):
                return va.lerp(vb, k)
            return va + (vb - va) * k
    return table[-1][1]


def at_floor(x, z, h=0.0):
    return V((x, GY + h, z))


# ============================================================================================ the six shadows, as small rigs
S_UNIT = (to_bl(T(0, 0, -1)).translation - to_bl(T(0, 0, 0)).translation).length  # blender units per stud
SPM = 2.85  # studs per concept metre

_v2 = read("grim_shadow_concepts_v2.py")
_v2 = _v2.split("# ---------------------------------------------------------------- stage")[0]
_v1 = read("grim_shadow_concepts.py")
_pool = _v1[_v1.index("def pool("):_v1.index("def big_arm(")]
_base = _v1.split("# ---------------------------------------------------------------- HUNTERS")[0]
_base = _base[_base.index("def lin(h)"):]
SH_G = {"bpy": bpy, "bmesh": bmesh, "math": math, "random": random, "os": os, "Vector": Vector, "V": Vector, "SC": scn}
exec(_base + _pool, SH_G)
exec(_v2[_v2.index('PLATE = mat("plate"'):], SH_G)
for m_ in bpy.data.materials:
    if m_.name.startswith("GS_") and m_.use_nodes:
        b = next((n for n in m_.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            c = b.inputs["Base Color"].default_value
            e = b.inputs["Emission Strength"].default_value
            m_.diffuse_color = tuple(min(1.0, c[i] * (1.5 + 0.7 * min(e, 3.0)) + (0.03, 0.018, 0.06)[i]) for i in range(3)) + (1,)

SHADOW_FN = {"A1": "h_reaper", "A2": "h_oni", "A3": "h_wing", "B1": "g_lord", "B2": "g_knight", "B3": "g_titan"}
# weapons ride on an arm; wings / halo turn round their own pivot
ATTACH = {"scythe": "armR", "swordL": "armL", "swordR": "armR", "sword": "armR"}
PIVOT = {"wingL": (-0.25, 0.3, 2.25), "wingR": (0.25, 0.3, 2.25), "halo": (0.0, 0.8, 3.3)}
_sh_n = [0]


def new_empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    coll.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def join_part(part):
    """all meshes under one pivot -> a single mesh (keeps the materials)"""
    meshes = [c for c in part.children if c.type == "MESH"]
    if not meshes:
        return None
    mats, bm = [], bmesh.new()
    for o in meshes:
        tmp = o.data.copy()
        tmp.transform(Matrix.Translation(o.location))
        m = o.data.materials[0]
        if m not in mats:
            mats.append(m)
        n0 = len(bm.faces)
        bm.from_mesh(tmp)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.material_index = mats.index(m)
        bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new("GRW_part")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for o in meshes:
        bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new("GRW_part", me)
    coll.objects.link(ob)
    ob.parent = part
    return ob


class Shadow:
    def __init__(self, kind):
        _sh_n[0] += 1
        self.kind, self.giant = kind, kind[0] == "B"
        self.root = new_empty("GRW_%s_%d" % (kind, _sh_n[0]))
        rr = random.Random(5)
        before = set(o.name for o in coll.objects)
        keep_pool = SH_G["pool"]
        SH_G["pool"] = lambda *a, **k: None
        SH_G[SHADOW_FN[kind]](self.root)
        SH_G["pool"] = keep_pool
        SH_G["motes"](new_empty("motes", self.root), rr, (0, 0.1, 1.6), (1.6 if self.giant else 0.9, 0.5, 1.2), 14, 0.04)
        self.parts, self.meshes, self.born = {}, [], False
        kids = list(self.root.children)
        for part in kids:
            self.parts[part.name.split(".")[0]] = part
        bpy.context.view_layer.update()
        for name, host in ATTACH.items():
            if name in self.parts and host in self.parts:
                w = self.parts[name]
                w.parent = self.parts[host]
                w.location = -self.parts[host].location
        for name, piv in PIVOT.items():
            if name in self.parts:
                e = self.parts[name]
                for c in list(e.children):
                    c.location = V(c.location) - V(piv)
                e.location = piv
        # one torso pivot at the waist: body, head, arms and wings lean TOGETHER (the head used to stay behind)
        waist = 1.2 if self.giant else 1.45
        torso = new_empty("torso", self.root, (0, 0, waist))
        for name in ("body", "head", "armL", "armR", "armL2", "armR2", "wingL", "wingR", "halo"):
            e = self.parts.get(name)
            if e:
                e.parent = torso
                e.location = V(e.location) - V((0, 0, waist))
        for part in list(self.parts.values()):
            part.rotation_mode = "XYZ"
            ob = join_part(part)
            if ob:
                self.meshes.append(ob)
        torso.rotation_mode = "XYZ"
        self.parts["torso"] = torso
        self.state = None

    def _vis(self, on):
        f = C.frame
        if not self.born:
            self.born = True
            if C.start > 0:
                for o in self.meshes:
                    o.hide_viewport = o.hide_render = True
                    o.keyframe_insert("hide_viewport", frame=0)
                    o.keyframe_insert("hide_render", frame=0)
        if on != self.state:
            self.state = on
            for o in self.meshes:
                o.hide_viewport = o.hide_render = not on
                o.keyframe_insert("hide_viewport", frame=f)
                o.keyframe_insert("hide_render", frame=f)

    def play(self, pos, face, s=1.0, armR=(0, 0, 0), armL=(0, 0, 0), lean=0.0, head=0.0, arm2R=(0, 0, 0), arm2L=(0, 0, 0), wing=0.0, tilt=0.0):
        """pos = feet in roblox studs, face = direction it looks, s = size (1 = concept size); angles in degrees"""
        on = s > 0.03
        self._vis(on)
        if not on:
            return
        f = C.frame
        p0_ = to_bl(T(pos.x, pos.y, pos.z)).translation
        d = to_bl(T(pos.x + face.x, pos.y, pos.z + face.z)).translation - p0_
        r = self.root
        r.location = p0_
        r.rotation_euler = (math.radians(tilt), 0, math.atan2(d.x, -d.y))
        r.scale = (s * SPM * S_UNIT,) * 3
        for path in ("location", "rotation_euler", "scale"):
            r.keyframe_insert(path, frame=f)
        t = f / FPS
        for name, ang in (("armR", armR), ("armL", armL), ("armR2", arm2R), ("armL2", arm2L), ("torso", (lean * 0.85, 0, 0)),
                          ("head", (head * 0.5, 0, 0)), ("wingR", (0, -wing, 0)), ("wingL", (0, wing, 0)), ("halo", (0, t * 40, 0))):
            e = self.parts.get(name)
            if e:
                e.rotation_euler = tuple(math.radians(a) for a in ang)
                e.keyframe_insert("rotation_euler", frame=f)

    def gone(self):
        self._vis(False)


# ============================================================================================ effect pieces
def crescent(radius, width, sweep, m, thick=0.12):
    """tapered arc blade in the XZ plane, centred on +Z"""
    bm = bmesh.new()
    n, rows = 24, []
    for i in range(n + 1):
        u = i / n
        a = math.radians(90 - sweep / 2 + sweep * u)
        w = width * max(0.03, math.sin(math.pi * u) ** 0.8)
        mid = radius - w / 2
        c, s = math.cos(a), math.sin(a)
        rows.append([bm.verts.new((c * radius, 0, s * radius)), bm.verts.new((c * mid, thick, s * mid)),
                     bm.verts.new((c * (radius - w), 0, s * (radius - w))), bm.verts.new((c * mid, -thick, s * mid))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
    return obj(bm, m)


class Slash:
    """a sweeping crescent: pale core + purple halo, rolls round the attack line"""

    def __init__(self, r, sweep=150):
        self.r = r
        self.a, self.b = crescent(r, r * 0.16, sweep, PALE), crescent(r * 1.1, r * 0.36, sweep, PURPLE, 0.05)

    def play(self, t, t0, centre, roll, turn=110, flat=False, life=0.26):
        on = t0 <= t < t0 + life
        k = ramp(t, t0, t0 + life * 0.55)
        s = (0.55 + 0.45 * k) * (1 - ramp(t, t0 + life * 0.55, t0 + life)) if on else 0.0
        yaw = math.radians(roll - turn / 2 + turn * k)
        if flat:
            M = Matrix.Translation(centre) @ Matrix.Rotation(yaw, 4, "Y")
        else:
            M = Matrix.Translation(centre) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        put(self.a, M, s)
        put(self.b, M, s)


class Cut:
    """a glowing cut line left across the target; it bursts at t1"""

    def __init__(self, length=4.6):
        self.o, self.g, self.l = rod(0.09, PALE), rod(0.22, PURPLE), length

    def play(self, t, t0, t1, centre, ang):
        d = V((math.cos(ang), math.sin(ang), 0))
        v = ramp(t, t0, t0 + 0.07) * (1 - ramp(t, t1, t1 + 0.18))
        w = (1 + 2.2 * bell(t, t1, 0.05)) * v
        a = centre - d * self.l / 2
        for o, wk in ((self.o, 1.0), (self.g, 0.6)):
            put(o, along(a, d), w * wk, self.l * v, w * wk) if v > 0.02 else put(o, at(a), 0)


class Burst:
    def __init__(self, size, n=9):
        self.s = size
        self.a, self.b = torus(1.0, 0.09, PALE, 28), torus(1.0, 0.06, PURPLE, 28)
        self.bits = [(crystal(rng.uniform(0.6, 1.2) * size, 0.13 * size, (PURPLE, VIOLET, PALE)),
                      V((rng.uniform(-1, 1), rng.uniform(-0.3, 1), rng.uniform(-1, 1))).normalized()) for _ in range(n)]

    def play(self, t, t0, p, d=FW):
        on = t0 <= t < t0 + 0.45
        k = ramp(t, t0, t0 + 0.22)
        r = (0.3 + 2.0 * self.s * k) * (1 - ramp(t, t0 + 0.14, t0 + 0.3)) if on else 0.0
        put(self.a, along(p, d), r)
        put(self.b, along(p, d.orthogonal() + d * 0.4), r * 0.75)
        for o, u in self.bits:
            v = 1 - ramp(t, t0 + 0.18, t0 + 0.42) if on else 0.0
            put(o, along(p + u * (0.3 + 2.4 * self.s * ramp(t, t0, t0 + 0.35)), u), v)


class Smoke:
    """dark chunks boiling up (dissolve / appear / veil)"""

    def __init__(self, n=18, size=1.0):
        self.bits = []
        for i in range(n):
            self.bits.append((crystal(rng.uniform(0.9, 1.8) * size, rng.uniform(0.28, 0.55) * size, (VOID, DEEPC), 5, 0.4),
                              rng.uniform(0, math.tau), rng.uniform(0.2, 1.0), rng.uniform(0.0, 1.0)))

    def play(self, t, t0, p, radius, rise, life=0.6):
        for o, a, r, h in self.bits:
            u = (t - t0 - h * 0.12) / life
            v = math.sin(math.pi * u) if 0 < u < 1 else 0.0
            q = p + V((math.cos(a + u) * radius * r * (0.4 + max(0, u)), h * rise * max(0, u), math.sin(a + u) * radius * r * (0.4 + max(0, u))))
            put(o, along(q, V((math.cos(a), 1.5, math.sin(a))), a + u * 3), v)


class Pool:
    """the shadow pool: dark jagged disc, glowing rim, thorns round the edge"""

    def __init__(self, radius, thorns=14):
        self.r = radius
        bm = bmesh.new()
        r_ = random.Random(int(radius * 10))
        pts = []
        for i in range(34):
            a = i / 34 * math.tau
            rr = radius * (r_.uniform(0.8, 0.9) if i % 2 else r_.uniform(0.98, 1.16))
            pts.append(bm.verts.new((math.cos(a) * rr, 0, math.sin(a) * rr)))
        bm.faces.new(pts)
        self.disc = obj(bm, VOID)
        self.rim = torus(radius * 0.93, 0.12, VIOLET, 64, gaps=7)
        self.thorns = [(crystal(r_.uniform(1.4, 3.2), r_.uniform(0.25, 0.45), (VOID, DEEPC, VIOLET), 5, 0.12), i / thorns * math.tau, r_.uniform(0.85, 1.02))
                       for i in range(thorns)]

    def play(self, centre, s, t):
        put(self.disc, at(centre + V((0, 0.03, 0)), t * 0.2), s)
        put(self.rim, at(centre + V((0, 0.1, 0)), -t * 0.9), s)
        for o, a, r in self.thorns:
            out = V((math.cos(a), 0, math.sin(a)))
            p = centre + out * self.r * r * s
            put(o, along(p, V((out.x * 0.35, 1, out.z * 0.35))), s * (0.85 + 0.15 * math.sin(t * 5 + a * 3)))


class Sigil:
    def __init__(self, r, pts=7, skip=3):
        self.p = [torus(r, 0.09, PURPLE, 64), torus(r * 0.84, 0.05, VIOLET, 64, gaps=6), star(r * 0.84, 0.06, VIOLET, pts, skip),
                  torus(r * 0.36, 0.05, PALE, 32, gaps=4)]

    def play(self, centre, s, t):
        for i, o in enumerate(self.p):
            put(o, at(centre + V((0, 0.12 + 0.02 * i, 0)), t * (0.7, -1.1, 0.5, 1.8)[i]), s)


class Chain:
    def __init__(self, n=14):
        self.links = [torus(0.34, 0.09, VIOLET if i % 3 else PURPLE, 10) for i in range(n)]

    def play(self, a, b, grow, t, sag=0.0):
        n = len(self.links)
        d = b - a
        for i, o in enumerate(self.links):
            u = (i + 0.5) / n
            p = a + d * u + V((0, -sag * math.sin(math.pi * u), 0))
            M = along(p, d) @ Matrix.Rotation(math.radians(90 if i % 2 else 0), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "X")
            put(o, M, 1.0 if u <= grow else 0.0)


class Hand:
    """a clawed hand bursting out of the ground"""

    def __init__(self, h=3.4, th=0.45):
        bm_pts = [(0, 0, 0), (0.25, h * 0.45, 0), (-0.1, h * 0.75, -0.15), (0, h, -0.3)]
        rad = [th * 1.2, th * 0.8, th * 0.62, th * 0.95]
        bm = bmesh.new()
        rings = []
        for (x, y, z), r in zip(bm_pts, rad):
            rings.append([bm.verts.new((x + math.cos(k / 6 * math.tau) * r, y, z + math.sin(k / 6 * math.tau) * r)) for k in range(6)])
        for a, b in zip(rings, rings[1:]):
            for k in range(6):
                bm.faces.new([a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]])
        bm.faces.new(rings[-1])
        self.arm = obj(bm, (VOID, DEEPC))
        self.claws = [crystal(th * 4.0, th * 0.3, (PURPLE, VIOLET), 4, 0.15) for _ in range(4)]
        self.h, self.th = h, th

    def play(self, base, s, yaw=0.0, bend=0.0):
        M = Matrix.Translation(base) @ Matrix.Rotation(yaw, 4, "Y") @ Matrix.Rotation(bend, 4, "X")
        put(self.arm, M, s)
        for i, o in enumerate(self.claws):
            x = (i - 1.5) * self.th * 0.8
            p = (M @ T(x * s, (self.h - 0.1) * s, -0.3 * s)).translation
            d = M.to_3x3() @ V((x * 0.35, 1.0, -0.85))
            put(o, along(p, d), s)


class Dummies:
    def __init__(self, spots, m=None):
        self.items = []
        for x, z in spots:
            bm = bmesh.new()
            for cx, cy, cz, sx, sy, sz in ((0, 2.0, 0, 0.45, 4.0, 0.45), (0, 2.8, 0, 1.6, 1.8, 1.0), (0, 4.4, 0, 1.1, 1.1, 1.1), (0, 3.2, 0, 3.6, 0.4, 0.4)):
                res = bmesh.ops.create_cube(bm, size=1.0)
                bmesh.ops.transform(bm, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)), verts=res["verts"])
            self.items.append((obj(bm, m or STRAW), V((x, GY - 0.05, z))))

    def play(self, hits=(), t=0.0, offs=None):
        for i, (o, p) in enumerate(self.items):
            shake = sum(bell(t, h + 0.04, 0.05) for h in hits)
            q = p + (offs[i] if offs else V0)
            put(o, at(q) @ Matrix.Rotation(0.16 * shake, 4, "X"))


class Cast:
    """casting: the sigil under the feet, pages tearing out of the book, shadow wisps rising"""

    def __init__(self, r=3.4):
        self.sigil = Sigil(r)
        self.pages = [(rod(0.03, PALE), crystal(0.9, 0.3, (PALE, PURPLE), 4, 0.5), i / 9 * math.tau, i * 0.11) for i in range(9)]

    def play(self, t, cast, tg):
        v = ramp(t, 0.1, 0.4) * (1 - ramp(t, cast + 0.15, cast + 0.5))
        self.sigil.play(at_floor(0, 0) + body_off(tg), v, t)
        centre = book(tg)
        for _, page, a, ph in self.pages:
            u = (t * 1.1 + ph) % 1.0
            s = ramp(u, 0, 0.2) * (1 - ramp(u, 0.75, 1.0)) * window(t, 0.15, cast + 0.2, 0.1, 0.1)
            aa = a + t * 5
            p = centre + V((math.cos(aa) * (0.6 + 1.6 * u), 0.2 + 2.4 * u, math.sin(aa) * (0.6 + 1.6 * u)))
            put(page, along(p, V((-math.sin(aa), 0.5, math.cos(aa)))), s, s * 1.0, s * 0.18)


def book(tg):
    return G["idle_world_at"](spec, SEQ, tg)["MountL"].translation.copy()


HITP = V((0.0, GY + 3.0, TZ))
FEETT = V((0.0, GY, TZ))
PACK = ((0.0, TZ), (-7.5, TZ - 3.0), (6.5, TZ - 5.0), (-4.0, TZ + 5.0), (5.5, TZ + 4.0))


def facing(a, b):
    d = b - a
    return V((d.x, 0, d.z)).normalized() if V((d.x, 0, d.z)).length > 0.01 else V((0, 0, 1))


# ============================================================================================ BASIC: page blades only, NO shadow
# (user 2026-12-09: a shadow on the basic attack is too much). 1 = one blade, 2 = two crossed, 3 = one bigger blade.
def fx_basic(tg0):
    strikes = [BASIC_AT[0] + MOVES["B1"]["Strike"], BASIC_AT[1] + MOVES["B2"]["Strike"], BASIC_AT[2] + MOVES["B3"]["Strike"]]
    dm = Dummies(((0.0, TZ),))
    shots = []
    for i, s in enumerate(strikes):
        size = (1.5, 1.5, 2.4)[i]
        rolls = ((55,), (45, -45), (90,))[i]
        blades = [Slash(size, 170) for _ in rolls]
        trail = [crystal(1.7 * size, 0.2 * size, (VOID, DEEPC, VIOLET), 5, 0.6) for _ in range(3)]
        shots.append((s, size, rolls, blades, trail, Burst(1.2 if i == 2 else 0.8, 11 if i == 2 else 8), book(tg0 + s)))

    def step(t, tg):
        dm.play([s + 0.18 for s in strikes], t)
        for s, size, rolls, blades, trail, hit, a in shots:
            k = max(0.0, min(1.0, (t - s) / 0.2))
            on = s - 0.04 <= t < s + 0.2
            p = a.lerp(HITP, k)
            d = (HITP - a).normalized()
            for roll, bl in zip(rolls, blades):
                M = along(p, d) @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "X")
                for o in (bl.a, bl.b):
                    put(o, M, 1.0 if on else 0.0)
            for j, o in enumerate(trail):
                put(o, along(p - d * (0.8 + j * 0.7) * size, -d), (1 - 0.25 * j) if on and k > 0.15 else 0.0)
            hit.play(t, s + 0.19, HITP, d)

    return step


# ============================================================================================ 1 Shadow Swap (A3): wings, swap, triple cut
def fx_swap(tg0):
    cast = SKILLS["Swap"][1]
    S = cast + 0.30
    beats = [cast + 0.62, cast + 0.92]
    fin = cast + 1.35
    dm, c = Dummies(((0.0, TZ),)), Cast()
    wing = Shadow("A3")
    mark = Sigil(2.6, 5, 2)
    comet = [crystal(3.4, 0.8, (VOID, DEEPC, VIOLET), 6, 0.65), crystal(2.2, 0.35, (PALE,), 5, 0.6)]
    a_smoke, b_smoke, w_smoke = Smoke(18, 0.9), Smoke(14, 0.8), Smoke(20, 1.0)
    cuts = [Slash(3.6, 160), Slash(3.6, 160), Slash(5.0, 190)]
    lines = [Cut(6.0), Cut(6.0), Cut(7.5)]
    hits = [Burst(0.9), Burst(0.9), Burst(2.0, 18)]
    pillar = [crystal(9.0, 1.1, (VOID, DEEPC, VIOLET), 6, 0.1) for _ in range(5)]

    def step(t, tg):
        c.play(t, cast, tg)
        dm.play([S + 0.05] + beats + [fin], t)
        mark.play(FEETT, window(t, 0.3, fin + 0.4, 0.2, 0.25), t * 2)
        # the mark flies, then caster and shadow trade places
        a = V((1.2, GY + 3.0, -1.5))
        b = V((0.0, GY + 3.0, TZ + 3.0))
        k = ramp(t, cast + 0.12, S)
        d = (b - a).normalized()
        for i, o in enumerate(comet):
            put(o, along(a.lerp(b, k) - d * (2.4 - i * 0.8), d, t * 14), 1.0 if cast + 0.12 <= t < S else 0.0)
        a_smoke.play(t, S, at_floor(0, 0, 0.5), 2.6, 4.5)
        b_smoke.play(t, S, at_floor(0, TZ + 4.0, 0.5), 2.4, 4.0)
        # the winged hunter circles: behind -> right -> above
        pos = lerpk(t, [(S - 0.05, V((0.0, GY + 3.5, TZ - 6.0))), (beats[0] - 0.1, V((-3.6, GY + 1.0, TZ - 2.5))), (beats[0] + 0.1, V((-3.2, GY + 1.0, TZ - 1.5))),
                        (beats[1] - 0.1, V((4.0, GY + 1.0, TZ - 1.0))), (beats[1] + 0.1, V((3.4, GY + 1.0, TZ))), (fin - 0.18, V((0.0, GY + 7.5, TZ - 3.0))),
                        (fin + 0.03, V((0.0, GY + 0.4, TZ - 3.2))), (fin + 0.9, V((0.0, GY + 1.2, TZ - 3.6)))])
        sz = 1.2 * window(t, S - 0.02, fin + 0.9, 0.14, 0.25)
        wing.play(pos, facing(pos, FEETT + V((0, 0, 0.5))), sz,
                  armR=lerpk(t, [(S, (-50, 0, 40)), (beats[0] - 0.1, (-40, 0, 80)), (beats[0] + 0.04, (-10, 0, -70)), (beats[1] - 0.1, (-20, 0, -30)),
                                 (beats[1] + 0.04, (-60, 0, 80)), (fin - 0.18, (-160, 0, 20)), (fin + 0.03, (10, 0, -20))]),
                  armL=lerpk(t, [(S, (-50, 0, -40)), (beats[0] - 0.1, (-20, 0, 30)), (beats[0] + 0.04, (-60, 0, -80)), (beats[1] - 0.1, (-40, 0, -80)),
                                 (beats[1] + 0.04, (-10, 0, 70)), (fin - 0.18, (-160, 0, -20)), (fin + 0.03, (10, 0, 20))]),
                  lean=lerpk(t, [(fin - 0.2, -15.0), (fin + 0.03, 30.0)]),
                  wing=lerpk(t, [(S, 35.0), (S + 0.18, -8.0), (beats[1], 15.0), (fin - 0.2, 40.0), (fin + 0.1, -25.0), (fin + 0.7, 5.0)]))
        w_smoke.play(t, fin + 0.75, pos + V((0, 2, 0)), 3.5, 4.0)
        angs = (0.55, -0.55, 1.57)
        for i, (sl, ln, hit, b_) in enumerate(zip(cuts, lines, hits, beats + [fin])):
            sl.play(t, b_ - 0.05, HITP, (50, -50, 0)[i], (150, -150, 200)[i])
            ln.play(t, b_, fin + 0.18, HITP + V((0, 0, 1.2)), angs[i])
            hit.play(t, b_ + (0.18 if i == 2 else 0.02), HITP)
        for i, o in enumerate(pillar):
            aa = i / 5 * math.tau
            v = window(t, fin + 0.02, fin + 0.6, 0.06, 0.25)
            p = FEETT + V((math.cos(aa) * 2.4, -0.5, math.sin(aa) * 2.4))
            put(o, along(p, V((math.cos(aa) * 0.4, 1, math.sin(aa) * 0.4))), v, v, v)

    return step


# ============================================================================================ 2 Gnawing Shade (A2): the oni cuts from everywhere
def fx_gnaw(tg0):
    cast = SKILLS["Gnaw"][1]
    S = cast + 0.18
    times = [S, S + 0.2, S + 0.4, S + 0.72, S + 0.9]
    fin = cast + 1.45
    dm, c = Dummies(((0.0, TZ),)), Cast()
    onis = [Shadow("A2") for _ in range(3)]
    puffs = [Smoke(9, 0.7) for _ in range(3)]
    slashes = [Slash(3.4, 165) for _ in times]
    lines = [Cut(5.4) for _ in times]
    hits = [Burst(0.7, 6) for _ in times]
    boom = Burst(2.0, 20)
    maw = [crystal(2.4, 0.42, (PURPLE, VIOLET, VOID), 4, 0.15) for _ in range(12)]
    wisps = [(crystal(1.2, 0.26, (VOID, VIOLET, PURPLE), 5, 0.6), i / 7 * math.tau) for i in range(7)]
    mark = Sigil(3.0, 7, 3)

    def step(t, tg):
        c.play(t, cast, tg)
        dm.play(times + [fin], t)
        mark.play(FEETT, window(t, cast, cast + 2.6, 0.15, 0.3), t * 3)
        # three copies of the oni flash in from three sides
        for i, (oni, puff) in enumerate(zip(onis, puffs)):
            a = (2.4, 0.75, -1.57)[i]
            out = V((math.cos(a), 0, math.sin(a)))
            born = times[i] - 0.16
            reach = lerpk(t, [(born, 7.5), (times[i], 2.4), (times[i] + 0.15, -1.0), (fin - 0.2, -1.5)])
            p0_ = at_floor(0, TZ, 0.5) + out * reach
            last = i == 2
            if t >= S + 0.62:  # all three come back for the X
                born = S + 0.58 + 0.06 * i
                reach = lerpk(t, [(born, 6.5), (born + 0.2, 3.2), (fin - 0.12, 3.0), (fin + 0.06, 1.4)])
                p0_ = at_floor(0, TZ, 0.5) + out * reach
            sz = 1.0 * (window(t, born, born + 0.42, 0.08, 0.12) if t < S + 0.58 else window(t, born, fin + 0.55, 0.1, 0.25))
            oni.play(p0_, -out, sz,
                     armR=lerpk(t, [(born, (-100, 0, 60)), (times[i] - 0.04, (-120, 0, 50)), (times[i] + 0.06, (30, 0, -75)), (fin - 0.2, (-140, 0, 40)), (fin + 0.04, (25, 0, -60))]),
                     armL=lerpk(t, [(born, (-20, 0, -80)), (times[i] - 0.04, (-30, 0, -85)), (times[i] + 0.06, (-50, 0, 70)), (fin - 0.2, (-140, 0, -40)), (fin + 0.04, (25, 0, 60))]),
                     lean=lerpk(t, [(born, -6.0), (times[i] + 0.06, 24.0), (fin - 0.2, -10.0), (fin + 0.04, 30.0)]))
            puff.play(t, times[i] - 0.2, at_floor(0, TZ, 0.5) + out * 6.0, 1.8, 3.0, 0.45)
        for i, (sl, ln, hit, b_) in enumerate(zip(slashes, lines, hits, times)):
            sl.play(t, b_ - 0.04, HITP, (55, -55, 90, -20, 20)[i], (150, -150, 130, 160, -160)[i])
            ln.play(t, b_, fin, HITP + V((0, 0, 1.3)), (0.6, -0.6, 1.5, -0.2, 0.2)[i])
            hit.play(t, b_ + 0.02, HITP)
        # the gnaw: a ring of fangs closes on the target
        close = ramp(t, fin - 0.22, fin)
        v = window(t, fin - 0.35, fin + 0.45, 0.12, 0.2)
        for i, o in enumerate(maw):
            aa = i / 12 * math.tau + (0.26 if i % 2 else 0)
            out = V((math.cos(aa), math.sin(aa), 0.15))
            p = HITP + out * (4.4 - 2.2 * close)
            put(o, along(p, -out), v)
        boom.play(t, fin + 0.02, HITP)
        for o, a in wisps:  # damage over time: shades keep gnawing
            v = window(t, fin + 0.1, cast + 2.65, 0.2, 0.25)
            aa = a + t * 6
            p = FEETT + V((math.cos(aa) * 2.1, 2.4 + math.sin(aa * 2.0 + a) * 1.4, math.sin(aa) * 2.1))
            put(o, along(p, V((-math.sin(aa), 0.2, math.cos(aa)))), v * (0.8 + 0.35 * bell((t * 2.2) % 1, 0.5, 0.15)))

    return step


# ============================================================================================ 3 Shadow Bind (A1): chains, then the scythe nails it down
def fx_bind(tg0):
    cast = SKILLS["Bind"][1]
    S = cast + 0.28
    fin = cast + 0.92
    dm, c = Dummies(((0.0, TZ),)), Cast()
    reaper = Shadow("A1")
    seals = [Sigil(1.7, 5, 2) for _ in range(4)]
    chains = [Chain(16) for _ in range(4)]
    hands = [Hand(3.0, 0.42) for _ in range(4)]
    wraps = [torus(1.9, 0.14, PURPLE, 36, gaps=5) for _ in range(3)]
    lock = Sigil(5.2, 8, 3)
    boom, smoke, r_smoke = Burst(1.8, 18), Smoke(18, 1.0), Smoke(18, 1.0)
    stars = [crystal(0.8, 0.22, (PALE, PURPLE), 4, 0.5) for _ in range(5)]
    spikes = [crystal(3.6, 0.5, (VOID, DEEPC, VIOLET), 5, 0.12) for _ in range(8)]

    def step(t, tg):
        c.play(t, cast, tg)
        dm.play([S, fin], t)
        for i in range(4):
            a = i / 4 * math.tau + 0.78
            base = FEETT + V((math.cos(a) * 5.6, 0, math.sin(a) * 5.6))
            born = cast - 0.15 + i * 0.07
            seals[i].play(base, window(t, born, cast + 2.55, 0.12, 0.25), t * 3)
            up = ramp(t, born + 0.12, born + 0.26) * (1 - ramp(t, cast + 2.4, cast + 2.65))
            hands[i].play(base, up, math.atan2(math.cos(a), math.sin(a)), -0.35 * ramp(t, S - 0.1, S + 0.1))
            grab = ramp(t, born + 0.24, S) if t < cast + 2.45 else 0.0
            top = base + V((0, 3.0, 0))
            chains[i].play(top, FEETT + V((math.cos(a) * 0.9, 2.2 + 0.6 * (i % 2), math.sin(a) * 0.9)), grab, t, sag=1.6 * (1 - ramp(t, S, S + 0.12)))
        squeeze = 1.45 - 0.5 * ramp(t, S, S + 0.15) - 0.12 * bell(t, fin, 0.08)
        for i, o in enumerate(wraps):
            v = window(t, S - 0.05, cast + 2.55, 0.1, 0.2)
            put(o, at(FEETT + V((0, 1.4 + i * 1.25, 0)), t * (2.5 if i % 2 else -2.5)) @ Matrix.Rotation(0.18 * (-1) ** i, 4, "X"), v * squeeze)
        # the reaper drops from above and drives the scythe into the seal in front of the target
        pos = lerpk(t, [(cast + 0.35, V((0.0, GY + 12.0, TZ - 5.0))), (fin - 0.18, V((0.0, GY + 6.0, TZ - 4.2))), (fin, V((0.0, GY - 0.1, TZ - 3.8))),
                        (cast + 2.3, V((0.0, GY + 0.2, TZ - 3.8)))])
        reaper.play(pos, V((0, 0, 1)), 1.35 * window(t, cast + 0.3, cast + 2.4, 0.18, 0.25),
                    armR=lerpk(t, [(cast + 0.4, (-40, 0, 20)), (fin - 0.18, (-120, 0, 10)), (fin, (35, 0, -35))]),
                    armL=lerpk(t, [(cast + 0.4, (-30, 0, -20)), (fin - 0.18, (-110, 0, -10)), (fin, (15, 0, 40))]),
                    lean=lerpk(t, [(fin - 0.2, -14.0), (fin, 26.0), (cast + 2.0, 18.0)]))
        r_smoke.play(t, cast + 2.2, pos + V((0, 2.5, 0)), 3.0, 4.0)
        smoke.play(t, fin, FEETT + V((0, 0.3, -3.0)), 4.0, 2.0)
        lock.play(FEETT, ramp(t, fin, fin + 0.15) * (1 - ramp(t, cast + 2.5, cast + 2.75)), t * 0.6)
        boom.play(t, fin, FEETT + V((0, 1.0, -2.5)), UPV)
        for i, o in enumerate(spikes):
            aa = i / 8 * math.tau
            out = V((math.cos(aa), 0, math.sin(aa)))
            v = ramp(t, fin + 0.02 * (i % 3), fin + 0.12) * (1 - ramp(t, cast + 2.35, cast + 2.65))
            put(o, along(FEETT + out * 4.6, V((out.x * -0.45, 1, out.z * -0.45))), v)
        for i, o in enumerate(stars):
            aa = t * 6 + i / 5 * math.tau
            put(o, along(FEETT + V((math.cos(aa) * 1.3, 6.0 + 0.2 * math.sin(aa * 2), math.sin(aa) * 1.3)), UPV, aa),
                window(t, fin + 0.15, cast + 2.65, 0.1, 0.2))

    return step


# ============================================================================================ 4 Giant's Fist (B1)
def fx_fist(tg0):
    cast = SKILLS["Fist"][1]
    beats = [cast + 0.40, cast + 0.85]
    fin = cast + 1.35
    dm, c = Dummies(PACK), Cast()
    lord = Shadow("B1")
    pool = Pool(8.5, 16)
    shocks = [torus(1.0, 0.07, PALE, 56), torus(1.0, 0.11, PURPLE, 56), torus(1.0, 0.08, VIOLET, 56)]
    hits = [Burst(1.6, 14), Burst(1.6, 14), Burst(3.0, 26)]
    smokes = [Smoke(16, 1.1) for _ in range(3)]
    spikes = [(crystal(rng.uniform(3.0, 5.5), rng.uniform(0.55, 0.9), (VOID, DEEPC, VIOLET), 5, 0.12), i / 16 * math.tau, rng.uniform(5.0, 9.0)) for i in range(16)]
    back = V((0.0, GY, TZ - 9.0))

    def step(t, tg):
        c.play(t, cast, tg)
        dm.play(beats + [fin], t)
        pool.play(back, window(t, 0.35, fin + 1.2, 0.35, 0.35), t)
        y = lerpk(t, [(cast - 0.55, -13.0), (cast + 0.08, -0.5), (fin + 0.75, -0.5), (fin + 1.25, -13.0)])
        lord.play(back + V((0, y, 0)), V((0, 0, 1)), 1.45 if cast - 0.55 <= t < fin + 1.25 else 0.0,
                  armR=lerpk(t, [(cast, (0, 0, 20)), (beats[0] - 0.16, (-130, 0, 20)), (beats[0], (-18, 0, -22)), (beats[1] - 0.2, (-40, 0, 25)),
                                 (beats[1], (-50, 0, 0)), (fin - 0.22, (-150, 0, 5)), (fin, (-12, 0, -26)), (fin + 0.6, (-14, 0, -24))]),
                  armL=lerpk(t, [(cast, (0, 0, -20)), (beats[0], (-40, 0, -25)), (beats[1] - 0.16, (-130, 0, -20)), (beats[1], (-18, 0, 22)),
                                 (fin - 0.22, (-150, 0, -5)), (fin, (-12, 0, 26)), (fin + 0.6, (-14, 0, 24))]),
                  lean=lerpk(t, [(cast, -8.0), (beats[0], 16.0), (beats[1] - 0.18, -4.0), (beats[1], 16.0), (fin - 0.24, -18.0), (fin, 30.0), (fin + 0.6, 26.0)]),
                  head=lerpk(t, [(cast, -14.0), (beats[0], 6.0), (fin - 0.25, -16.0), (fin, 8.0)]))
        spots = (V((3.4, GY, TZ - 0.5)), V((-3.4, GY, TZ - 0.5)), V((0.0, GY, TZ + 0.5)))
        for i, (hit, sm_, b_, p) in enumerate(zip(hits, smokes, beats + [fin], spots)):
            hit.play(t, b_, p + V((0, 1.2, 0)), UPV)
            sm_.play(t, b_, p, 4.0 + 2.0 * (i == 2), 3.0)
            on = b_ <= t < b_ + 0.5
            k = ramp(t, b_, b_ + 0.4)
            put(shocks[i], at(p + V((0, 0.25, 0))), (1 + (6 if i < 2 else 13) * k) if on else 0.0, 1.0 - k if on else 0.0,
                (1 + (6 if i < 2 else 13) * k) if on else 0.0)
        for o, a, r in spikes:
            out = V((math.cos(a), 0, math.sin(a)))
            v = ramp(t, fin + (r - 5.0) * 0.03, fin + (r - 5.0) * 0.03 + 0.1) * (1 - ramp(t, fin + 0.8, fin + 1.2))
            put(o, along(FEETT + out * r, V((out.x * 0.55, 1, out.z * 0.55))), v)

    return step


# ============================================================================================ 5 Devouring Mire (B3)
def fx_mire(tg0):
    cast = SKILLS["Mire"][1]
    S = cast + 0.38
    waves = [S + 0.05, S + 0.4, S + 0.75]
    fin = cast + 1.55
    dm, c = Dummies(PACK), Cast()
    titan = Shadow("B3")
    pool = Pool(11.5, 22)
    sig = Sigil(11.0, 9, 4)
    hands = [(Hand(rng.uniform(3.0, 5.0), rng.uniform(0.42, 0.62)), i, rng.uniform(0, 1)) for i in range(18)]
    jaws = []
    for s in (-1, 1):
        gum = [torus(0.9, 0.28, DEEPC, 8) for _ in range(9)]
        teeth = [crystal(4.4 if i % 2 else 3.0, 0.55, (PALE, PURPLE, VIOLET), 4, 0.15) for i in range(9)]
        jaws.append((s, gum, teeth))
    boom, smoke = Burst(3.2, 28), Smoke(26, 1.4)
    bubbles = [(torus(0.6, 0.1, VIOLET, 14), rng.uniform(0, math.tau), rng.uniform(2, 10), rng.uniform(0, 1)) for _ in range(14)]
    back = V((0.0, GY, TZ - 11.0))

    def step(t, tg):
        c.play(t, cast, tg)
        dm.play(waves + [fin], t)
        v = window(t, cast - 0.1, cast + 3.1, 0.35, 0.3)
        pool.play(FEETT, v, t)
        sig.play(FEETT, v, t * 0.5)
        for o, a, r, ph in bubbles:
            u = (t * 1.6 + ph) % 1
            put(o, at(FEETT + V((math.cos(a) * r, 0.2 + u * 0.8, math.sin(a) * r))), v * math.sin(math.pi * u))
        y = lerpk(t, [(cast, -14.0), (cast + 0.55, -2.0), (fin + 0.7, -2.0), (fin + 1.3, -14.0)])
        titan.play(back + V((0, y, 0)), V((0, 0, 1)), 1.4 if cast <= t < fin + 1.3 else 0.0,
                   armR=lerpk(t, [(S, (0, 0, 0)), (S + 0.3, (-20, 25, 25)), (fin - 0.3, (-25, 30, 30)), (fin, (20, -45, -25))]),
                   armL=lerpk(t, [(S, (0, 0, 0)), (S + 0.3, (-20, -25, -25)), (fin - 0.3, (-25, -30, -30)), (fin, (20, 45, 25))]),
                   arm2R=lerpk(t, [(S, (0, 0, 0)), (waves[0], (-60, 0, 25)), (waves[1], (-20, 0, 0)), (waves[2], (-60, 0, 25)), (fin, (-30, 0, -35))]),
                   arm2L=lerpk(t, [(S, (0, 0, 0)), (waves[0], (-20, 0, 0)), (waves[1], (-60, 0, -25)), (waves[2], (-20, 0, 0)), (fin, (-30, 0, 35))]),
                   lean=lerpk(t, [(S, -6.0), (fin - 0.25, -16.0), (fin, 24.0)]))
        for hand, i, ph in hands:
            w = i % 3
            a = i / 18 * math.tau * 3 + w
            r = 2.6 + (i % 6) * 1.35
            born = waves[w] - 0.14 + ph * 0.1
            s = ramp(t, born, born + 0.12) * (1 - ramp(t, born + 0.3, born + 0.55))
            hand.play(FEETT + V((math.cos(a) * r, 0, math.sin(a) * r)), s, a + 1.57, -0.5 * ramp(t, born + 0.1, born + 0.35))
        close = ramp(t, fin - 0.12, fin + 0.02)
        up = window(t, fin - 0.65, fin + 0.65, 0.2, 0.25)
        for s, gum, teeth in jaws:
            tiltz = math.radians(s * (46 - 46 * close))
            for i in range(9):
                u = (i - 4) / 4
                base = FEETT + V((s * (8.5 - 6.6 * close - u * u * 2.2), 0.4, u * 6.0))
                put(gum[i], at(base), up * 1.3)
                d = V((-s * math.sin(math.radians(20 + 38 * close)), math.cos(math.radians(20 + 38 * close)), 0))
                put(teeth[i], along(base, d), up, up * (1.0 + 0.25 * close), up)
        boom.play(t, fin + 0.02, FEETT + V((0, 3.5, 0)), UPV)
        smoke.play(t, fin + 0.35, FEETT + V((0, 0.5, 0)), 8.0, 4.0, 0.8)

    return step


# ============================================================================================ 6 Night Clap (B1): drag them in, then CLAP
def fx_clap(tg0):
    cast = SKILLS["Clap"][1]
    S = cast + 0.40
    clap = cast + 1.05
    dm, c = Dummies(PACK), Cast()
    lord = Shadow("B1")
    pool = Pool(8.0, 14)
    palms = [Hand(6.5, 1.15), Hand(6.5, 1.15)]
    vortex = [crescent(r, 0.9, 130, VIOLET, 0.08) for r in (9.5, 7.5, 5.5, 8.5, 6.5)]
    walls = [torus(1.0, 0.07, PALE, 56), torus(1.0, 0.12, PURPLE, 56)]
    floor_ring = torus(1.0, 0.12, PURPLE, 64)
    boom, smoke = Burst(3.4, 28), Smoke(24, 1.3)
    stars = [[crystal(0.7, 0.2, (PALE, PURPLE), 4, 0.5) for _ in range(3)] for _ in PACK]
    back = V((0.0, GY, TZ - 10.0))
    centre = V((0.0, GY, TZ))
    offs_in = ((0.0, 0.0), (-1.6, -0.6), (1.6, -0.8), (-1.0, 1.4), (1.2, 1.3))

    def step(t, tg):
        c.play(t, cast, tg)
        k = ramp(t, S - 0.1, clap - 0.12)
        offs = [V((ox - x, 0, TZ + oz - z)) * k for (x, z), (ox, oz) in zip(PACK, offs_in)]
        dm.play([clap], t, offs)
        pool.play(back, window(t, 0.4, clap + 1.2, 0.35, 0.35), t)
        y = lerpk(t, [(cast - 0.6, -13.0), (cast + 0.05, -0.5), (clap + 0.75, -0.5), (clap + 1.25, -13.0)])
        lord.play(back + V((0, y, 0)), V((0, 0, 1)), 1.45 if cast - 0.6 <= t < clap + 1.25 else 0.0,
                  armR=lerpk(t, [(cast, (0, 0, 20)), (S, (-45, 0, 85)), (clap - 0.2, (-55, 0, 100)), (clap, (-62, 0, -48)), (clap + 0.7, (-60, 0, -46))]),
                  armL=lerpk(t, [(cast, (0, 0, -20)), (S, (-45, 0, -85)), (clap - 0.2, (-55, 0, -100)), (clap, (-62, 0, 48)), (clap + 0.7, (-60, 0, 46))]),
                  lean=lerpk(t, [(S, -14.0), (clap - 0.2, -18.0), (clap, 22.0), (clap + 0.7, 18.0)]),
                  head=lerpk(t, [(S, -16.0), (clap, 8.0)]))
        # two colossal palms close on the crowd with the giant's own
        gap = lerpk(t, [(cast + 0.1, 14.0), (clap - 0.2, 15.0), (clap, 1.4), (clap + 0.25, 1.6), (clap + 0.7, 8.0)])
        up = window(t, cast + 0.05, clap + 0.75, 0.2, 0.25)
        for s, hand in zip((-1, 1), palms):
            hand.play(centre + V((s * gap, -0.3, 0)), up, math.radians(90 * s), -0.12 * ramp(t, clap - 0.2, clap))
        for i, o in enumerate(vortex):
            u = ((t - S) * 1.5 + i * 0.2) % 1
            v = window(t, S - 0.1, clap, 0.15, 0.08)
            put(o, at(centre + V((0, 0.5 + i * 0.5, 0)), u * 7 + i * 1.3), (1.25 - u) * v, v, (1.25 - u) * v)
        on = clap <= t < clap + 0.45
        kk = ramp(t, clap, clap + 0.35)
        for i, o in enumerate(walls):
            r = (1 + (9 - i * 2) * kk) * (1 - ramp(t, clap + 0.25, clap + 0.45)) if on else 0.0
            put(o, along(centre + V((0, 4.0, 0)), V((1, 0, 0))), r)
        put(floor_ring, at(centre + V((0, 0.3, 0))), (1 + 16 * kk) if on else 0.0, (1 - kk) if on else 0.0, (1 + 16 * kk) if on else 0.0)
        boom.play(t, clap, centre + V((0, 4.0, 0)))
        smoke.play(t, clap, centre, 6.0, 4.0, 0.8)
        for j, group in enumerate(stars):
            p = V((PACK[j][0], GY + 6.0, PACK[j][1])) + offs[j]
            for i, o in enumerate(group):
                aa = t * 7 + i / 3 * math.tau
                put(o, along(p + V((math.cos(aa) * 1.0, 0, math.sin(aa) * 1.0)), UPV, aa), window(t, clap + 0.2, cast + 2.8, 0.1, 0.2))

    return step


# ============================================================================================ 7 / 8 / 9 BUFFS: no shadow, nothing is shot
# (user 2026-12-09: "they are only buffs"). Each one = its own aura round the caster + an emblem that faces the screen.
EMBLEMS = []


# the emblems are the ORIGINAL in-game ones (user 2026-12-09): shapes = grim_buff_emblems.py, layers / colours / timing = GrimoireSkillClient
_sws = read("sws_buff_emblems.py")
EM = {"bpy": bpy, "bmesh": bmesh, "math": math}
exec(_sws[_sws.index("def P(x, z"):_sws.index("def make_core(kind):")], EM)
_gbe = read("grim_buff_emblems.py")
exec(_gbe[_gbe.index("def eye(w, h)"):_gbe.index('for k in ("Pact", "Twin", "Harvest"):')], EM)


def srgb(r, g, b):
    return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 for v in (r, g, b))


EM_MAIN = mat("GRW_EmMain", srgb(165, 85, 255), 2.2)
EM_LIGHT = mat("GRW_EmLight", srgb(232, 205, 255), 2.2)
EM_DEEP = mat("GRW_EmDeep", srgb(60, 20, 140), 1.4)
EM_VOID = mat("GRW_EmVoid", srgb(14, 6, 28), 1.0)
EM_CORE = mat("GRW_EmCore", srgb(105, 40, 190), 1.0)


def em_bm(kind, piece):
    if piece in ("Core", "Detail"):
        base, det = EM["make_core"](kind)
        keep, drop = (base, det) if piece == "Core" else (det, base)
        drop.free()
        return keep
    bm = bmesh.new()
    if piece == "Outer":
        EM["band"](bm, 1.66, 1.75, 0, 2 * math.pi, 0.0, 0.05, 72)
    elif piece == "HalfA":
        EM["band"](bm, 1.485, 1.555, math.radians(25), math.radians(205), 0.0, 0.05, 40)
    else:
        EM["band"](bm, 1.28, 1.36, math.radians(-55), math.radians(125), 0.0, 0.05, 40)
    return bm


class Emblem:
    """the in-game buff emblem on an empty that copies the camera's rotation (it lies parallel to the screen)"""
    # piece, material, depth toward the camera, scale, spin (rad/s), start angle
    LAYERS = (("Outer", "main", 0.02, 1.0, 0.5, 0.0), ("HalfA", "light", 0.03, 1.0, 2.6, 0.0), ("HalfB", "deep", 0.04, 1.0, -3.4, math.pi / 2),
              ("Core", "void", -0.12, 1.14, 0.0, 0.0), ("Core", "core", 0.0, 1.0, 0.0, 0.0), ("Detail", "light", 0.05, 1.0, 0.0, 0.0))

    def __init__(self, kind):
        mats = {"main": EM_MAIN, "light": EM_LIGHT, "deep": EM_DEEP, "void": EM_VOID, "core": EM_CORE}
        self.e = new_empty("GRW_emblem")
        con = self.e.constraints.new("COPY_ROTATION")
        EMBLEMS.append(con)
        self.pieces = []
        for piece, mn, depth, sc, spin, rot0 in self.LAYERS:
            bm = em_bm(kind, piece)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me_ = bpy.data.meshes.new("GRW_em")
            bm.to_mesh(me_)
            bm.free()
            me_.transform(Matrix.Rotation(math.radians(-90), 4, "X"))  # authored in XZ -> screen plane XY, depth toward the camera
            me_.materials.clear()
            me_.materials.append(mats[mn])
            for poly in me_.polygons:
                poly.material_index = 0
            o = bpy.data.objects.new("GRW_em", me_)
            coll.objects.link(o)
            o.parent = self.e
            o.location = (0, 0, depth)
            o.scale = (sc, sc, 1)
            if C.start > 0:
                o.hide_viewport = o.hide_render = True
                o.keyframe_insert("hide_viewport", frame=0)
                o.keyframe_insert("hide_render", frame=0)
            o.hide_viewport = o.hide_render = False
            o.keyframe_insert("hide_viewport", frame=C.start)
            o.keyframe_insert("hide_render", frame=C.start)
            self.pieces.append((o, spin, rot0))

    def play(self, pos, s, t=0.0):
        self.e.location = to_bl(T(pos.x, pos.y, pos.z)).translation
        self.e.scale = (max(0.0001, s * S_UNIT),) * 3
        self.e.keyframe_insert("location", frame=C.frame)
        self.e.keyframe_insert("scale", frame=C.frame)
        for o, spin, rot0 in self.pieces:
            o.rotation_euler = (0, 0, rot0 + spin * t)
            o.keyframe_insert("rotation_euler", frame=C.frame)


def emblem_pop(emblem, t, t0, hold=0.9):
    a = t - t0
    s = lerpk(a, [(0.0, 0.5), (0.07, 1.12), (0.15, 1.0), (hold, 1.0), (hold + 0.3, 1.25)]) if 0 <= a < hold + 0.3 else 0.0
    emblem.play(V((0, GY + 10.6, 0)), s, max(0.0, a))


CHEST = V((0, GY + 3.2, 0))


# ---------------------------------------------------------------- 7 Dark Pact: chains from the book bind round the caster's heart
def fx_pact(tg0):
    cast = SKILLS["Pact"][1]
    S = cast + 0.35
    c = Cast(3.8)
    tethers = [Chain(12), Chain(12)]
    rings = [torus(2.2 - i * 0.2, 0.12, PURPLE if i % 2 else PALE, 40, gaps=6) for i in range(3)]
    halo, boom = Sigil(2.6, 6, 2), Burst(1.1, 12)
    orbit = [(Chain(7), i / 3 * math.tau) for i in range(3)]
    smoke = Smoke(12, 0.7)
    # two linked rings pierced by a blade
    mark = Emblem("Pact")

    def step(t, tg):
        c.play(t, cast, tg)
        b_ = book(tg)
        for s_, ch in zip((-1, 1), tethers):
            g = ramp(t, cast - 0.05, S) if t < S + 0.45 else 0.0
            ch.play(b_, CHEST + V((s_ * 0.55, 0.4 * s_, 0.3)), g, t, sag=-1.8 * s_)
        boom.play(t, S, CHEST)
        smoke.play(t, S, V((0, GY + 0.4, 0)), 2.4, 4.5)
        for i, o in enumerate(rings):
            u = ramp(t, S + i * 0.12, S + 0.6 + i * 0.12)
            put(o, at(V((0, GY + 0.3 + 6.0 * u, 0)), t * 4), math.sin(math.pi * u) if 0 < u < 1 else 0.0)
        halo.play(V((0, GY, 0)), window(t, S, cast + 2.3, 0.2, 0.3), t * 1.5)
        for ch, a in orbit:
            aa = a + t * 3.2
            on = ramp(t, S + 0.2, S + 0.5) if t < cast + 2.15 else 0.0
            p = CHEST + V((math.cos(aa) * 2.5, -0.6 + 0.5 * math.sin(aa), math.sin(aa) * 2.5))
            q = CHEST + V((math.cos(aa + 1.3) * 2.5, -0.6 + 0.5 * math.sin(aa + 1.3), math.sin(aa + 1.3) * 2.5))
            ch.play(p, q, on, t)
        emblem_pop(mark, t, S)

    return step


# ---------------------------------------------------------------- 8 Twin Shade: a mirrored pair of shadow blades guards the shoulders
def fx_twin(tg0):
    cast = SKILLS["Twin"][1]
    S = cast + 0.30
    c = Cast()
    sigs = [Sigil(1.9, 5, 2), Sigil(1.9, 5, 2)]
    pair = [(crescent(2.1, 0.55, 150, PURPLE, 0.1), crescent(2.2, 0.16, 150, PALE, 0.12)) for _ in range(2)]
    swirl = [crescent(2.6, 0.45, 120, VIOLET, 0.08) for _ in range(2)]
    boom, smoke = Burst(1.0, 10), Smoke(14, 0.8)
    mark = Emblem("Twin")

    def step(t, tg):
        c.play(t, cast, tg)
        boom.play(t, S, CHEST)
        smoke.play(t, S - 0.05, V((0, GY + 0.4, 0)), 2.6, 4.0)
        v = window(t, S - 0.1, cast + 2.5, 0.25, 0.3)
        apart = lerpk(t, [(S - 0.1, 0.0), (S + 0.25, 2.7)])
        for s_, sig, (o1, o2) in zip((-1, 1), sigs, pair):
            sig.play(V((s_ * apart * 0.8, GY, 0)), v, t * 2 * s_)
            M = Matrix.Translation(V((s_ * apart * 0.18, GY + 3.6 + 0.2 * math.sin(t * 4 + s_), 0.9))) \
                @ Matrix.Rotation(math.radians(s_ * (96 + 6 * math.sin(t * 3))), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
            put(o1, M, v)
            put(o2, M, v)
        for i, o in enumerate(swirl):
            u = ramp(t, S - 0.15, S + 0.75)
            put(o, at(V((0, GY + 1.0 + i * 2.2, 0)), (t * 8) * (1 if i else -1) + i * math.pi), math.sin(math.pi * u) if 0 < u < 1 else 0.0)
        emblem_pop(mark, t, S)

    return step


# ---------------------------------------------------------------- 9 Soul Harvest (party): souls rise out of the ground into the book
def fx_harvest(tg0):
    cast = SKILLS["Harvest"][1]
    S = cast + 0.45
    c = Cast()
    allies = Dummies(((-8.0, -3.0), (8.0, -2.0), (6.0, 6.0)), ALLY)
    big = Sigil(12.0, 8, 3)
    souls = [(crystal(1.2, 0.3, (PALE, PURPLE), 5, 0.65), i / 21 * math.tau, 4.0 + (i % 5) * 1.9, (i % 7) * 0.07) for i in range(21)]
    ally_rings = [Sigil(2.2, 5, 2) for _ in range(3)]
    ally_up = [[torus(1.6, 0.1, PALE, 32, gaps=5) for _ in range(2)] for _ in range(3)]
    own_up = [torus(1.8, 0.11, PURPLE, 32, gaps=5) for _ in range(2)]
    wave = torus(1.0, 0.05, PALE, 64)
    boom = Burst(1.2, 14)
    # a harvest sickle holding a soul
    mark = Emblem("Harvest")

    def step(t, tg):
        c.play(t, cast, tg)
        allies.play((), t)
        big.play(V((0, GY, 0)), window(t, cast - 0.3, cast + 2.7, 0.35, 0.35), t * 0.4)
        k = ramp(t, S, S + 0.5)
        put(wave, at(V((0, GY + 0.35, 0))), (1 + 11.5 * k) if S <= t < S + 0.5 else 0.0, (1 - k) if S <= t < S + 0.5 else 0.0,
            (1 + 11.5 * k) if S <= t < S + 0.5 else 0.0)
        tip = book(tg) + V((0, 0.5, 0))
        for o, a, r, ph in souls:
            u = (t - cast + 0.25 - ph) / 0.85
            if 0 <= u < 1:
                start = V((math.cos(a) * r, GY + 0.4, math.sin(a) * r))
                mid = start * 0.6 + V((math.sin(a) * 2.0, 8.0, -math.cos(a) * 2.0))
                p = start.lerp(mid, sm(u)).lerp(mid.lerp(tip, sm(u)), sm(u))
                put(o, along(p, V((start.x * 0.3, -1.0, start.z * 0.3))), math.sin(math.pi * u) * 0.8 + 0.15)
            else:
                put(o, at(V0), 0)
        boom.play(t, S + 0.45, tip)
        for i, o in enumerate(own_up):
            u = ramp(t, S + 0.5 + i * 0.18, S + 1.1 + i * 0.18)
            put(o, at(V((0, GY + 0.4 + 5.5 * u, 0)), t * 3), math.sin(math.pi * u) if 0 < u < 1 else 0.0)
        for (o_, p), ring_, ups in zip(allies.items, ally_rings, ally_up):
            ring_.play(V((p.x, GY, p.z)), window(t, S + 0.35, cast + 2.7, 0.2, 0.3), t * 2)
            for i, o in enumerate(ups):
                u = ramp(t, S + 0.55 + i * 0.18, S + 1.15 + i * 0.18)
                put(o, at(V((p.x, GY + 0.4 + 5.5 * u, p.z)), t * 3), math.sin(math.pi * u) if 0 < u < 1 else 0.0)
        emblem_pop(mark, t, S)

    return step


# ============================================================================================ 10 Giant's Embrace (B2): the knight kneels round you
def fx_embrace(tg0):
    cast = SKILLS["Embrace"][1]
    S = cast + 0.34
    blow = S + 0.9
    c = Cast()
    knight = Shadow("B2")
    pool = Pool(5.5, 12)
    ribs = [torus(5.6, 0.16, VIOLET if i % 2 else PURPLE, 48) for i in range(4)]
    plates = [(crystal(3.4, 1.0, (DEEPC, VIOLET, VOID), 4, 0.5), i / 10 * math.tau) for i in range(10)]
    caps = [torus(5.6 * math.cos(math.radians(a)), 0.09, PALE, 40, gaps=6) for a in (32, 62)]
    enemy = Dummies(((0.0, -9.0),))
    swing = Slash(3.4, 140)
    boom = Burst(1.8, 18)
    back = V((0.0, GY, 7.0))

    def step(t, tg):
        c.play(t, cast, tg)
        enemy.play((), t)
        pool.play(back, window(t, 0.3, cast + 2.55, 0.3, 0.3), t)
        y = lerpk(t, [(cast - 0.35, -12.0), (S, 0.6), (cast + 2.2, 0.6), (cast + 2.6, -12.0)])
        knight.play(back + V((0, y, 0)), V((0, 0, -1)), 1.15 if cast - 0.35 <= t < cast + 2.6 else 0.0,
                    armR=lerpk(t, [(cast, (0, 0, 20)), (S - 0.14, (-40, 0, 80)), (S + 0.06, (-38, 0, 6))]),
                    armL=lerpk(t, [(cast, (0, 0, -20)), (S - 0.14, (-40, 0, -80)), (S + 0.06, (-38, 0, -6))]),
                    lean=lerpk(t, [(S - 0.14, -8.0), (S + 0.06, 20.0), (blow, 20.0), (blow + 0.08, 12.0), (blow + 0.3, 20.0)]),
                    head=-6.0)
        v = ramp(t, S, S + 0.16) * (1 - ramp(t, cast + 2.3, cast + 2.55))
        flinch = 1 + 0.08 * bell(t, blow + 0.03, 0.06)
        for i, o in enumerate(ribs):
            put(o, at(V((0, GY + 0.2, 0))) @ Matrix.Rotation(i * math.pi / 4 + t * 0.7, 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "X"), v * flinch)
        for o, a in plates:
            aa = a + t * 1.4
            p = V((math.cos(aa) * 5.4, GY + 0.3, math.sin(aa) * 5.4))
            put(o, along(p, V((-math.cos(aa) * 0.28, 1, -math.sin(aa) * 0.28))), v * flinch * (1 + 0.1 * math.sin(t * 5 + a * 3)))
        for ang, o in zip((32, 62), caps):
            put(o, at(V((0, GY + 5.6 * math.sin(math.radians(ang)), 0)), -t * 1.5), v * flinch)
        swing.play(t, blow - 0.14, V((0, GY + 3.2, -6.6)), 30, 150)
        boom.play(t, blow, V((0, GY + 3.2, -5.6)), V((0, 0, 1)))

    return step


# ============================================================================================ 11 Umbral Veil (A3): wings fold over you, you are gone
def fx_veil(tg0):
    cast = SKILLS["Veil"][1]
    S = cast + 0.25
    c = Cast(2.8)
    wing = Shadow("A3")
    s1, s2, s3 = Smoke(24, 1.3), Smoke(20, 1.1), Smoke(14, 0.8)
    swirl = [(crescent(3.0 - i * 0.2, 0.7, 150, (PURPLE if i % 2 else VIOLET)), i / 5 * math.tau) for i in range(5)]
    feathers = [(crystal(2.2, 0.26, (PURPLE, VIOLET, PALE), 4, 0.35), rng.uniform(0, math.tau), rng.uniform(1.0, 4.0), rng.uniform(1.0, 6.0), rng.uniform(0, 0.25)) for _ in range(22)]
    enemy = Dummies(((0.0, -8.0),))
    miss = Slash(3.2, 140)
    new = V((0.0, GY, 10.0))

    def step(t, tg):
        c.play(t, cast, tg)
        enemy.play((), t)
        pos = lerpk(t, [(0.1, V((0, GY + 6.0, 3.0))), (cast, V((0, GY + 1.2, 1.6))), (S, V((0, GY + 0.3, 1.2)))])
        wing.play(pos, V((0, 0, -1)), 1.25 * window(t, 0.1, S + 0.2, 0.25, 0.14),
                  armR=lerpk(t, [(cast - 0.15, (0, 0, 30)), (S - 0.02, (-60, 0, -55))]),
                  armL=lerpk(t, [(cast - 0.15, (0, 0, -30)), (S - 0.02, (-60, 0, 55))]),
                  wing=lerpk(t, [(0.15, -20.0), (cast - 0.1, 30.0), (S, -62.0)]), lean=lerpk(t, [(cast, 0.0), (S, 18.0)]))
        s1.play(t, S - 0.08, V((0, GY + 0.5, 0)), 3.4, 5.5, 0.8)
        s2.play(t, S + 0.05, new + V((0, 0.4, 0)), 2.8, 4.5, 0.7)
        for i, (o, a) in enumerate(swirl):
            u = ramp(t, S - 0.1, S + 0.7)
            put(o, at(V((0, GY + 0.6 + i * 1.0, 0)), a + t * 11), math.sin(math.pi * u) if 0 < u < 1 else 0.0)
        for o, a, r, h, ph in feathers:
            u = (t - S - ph) / 1.2
            v = math.sin(math.pi * u) if 0 < u < 1 else 0.0
            p = V((math.cos(a + u * 2) * r, GY + h - 2.2 * max(0, u), math.sin(a + u * 2) * r))
            put(o, along(p, V((math.sin(a), -0.7, math.cos(a)))), v)
        miss.play(t, S + 0.3, V((0, GY + 3.0, -2.0)), 20, 150)
        s3.play(t, cast + 1.5, new + V((0, 0.3, 0)), 2.0, 3.0)

    return step


FX = {"Basic": fx_basic, "Swap": fx_swap, "Gnaw": fx_gnaw, "Bind": fx_bind, "Fist": fx_fist, "Mire": fx_mire, "Clap": fx_clap, "Pact": fx_pact,
      "Twin": fx_twin, "Harvest": fx_harvest, "Embrace": fx_embrace, "Veil": fx_veil}

# ============================================================================================ bake
SPANS = {}
for sid, _ in LIST:
    a = int(round(START[sid] * FPS))
    b = int(round((START[sid] + BLOCK[sid]) * FPS))
    SPANS[sid] = (a, b - 1)
    C.start, C.frame = a, a
    before = set(o.name for o in coll.objects)
    step = FX[sid](START[sid])
    for f in range(a, b):
        C.frame = f
        step((f - a) / FPS, f / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)
scn.timeline_markers.clear()
for sid, label in LIST:
    scn.timeline_markers.new(label, frame=SPANS[sid][0])

me = bpy.data.meshes.new("GRW_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-55, 0, 45), (55, 0, 45), (55, 0, -65), (-55, 0, -65))], [], [(0, 1, 2, 3)])
me.materials.append(mat("GRW_Ground", (0.17, 0.15, 0.25), 1.0))
floor_ob = bpy.data.objects.new("GRW_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))

p0 = to_bl(T(0, GY, 0)).translation
fwd = (to_bl(T(0, GY, -10)).translation - p0).normalized()
side = fwd.cross(V((0, 0, 1))).normalized()
up = V((0, 0, 1))


def camera(name, loc, look_, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = p0 + (loc - p0) * 1.0
    cam.rotation_euler = (look_ - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_end = 2000
    return cam


def cam_pair(name, ahead, dist, height, aim_h):
    u = S_UNIT
    return {("side", name): camera("GRA_Side_" + name, p0 + (fwd * ahead + side * dist + up * height) * u, p0 + (fwd * ahead + up * aim_h) * u, 36),
            ("game", name): camera("GRA_Game_" + name, p0 + (fwd * (ahead - dist * 0.78) + side * dist * 0.42 + up * dist * 0.62) * u,
                                   p0 + (fwd * ahead + up * aim_h * 0.7) * u, 34)}


CAMS = {}
CAMS.update(cam_pair("mid", 10, 34, 11, 4.8))
CAMS.update(cam_pair("basic", 8, 28, 9, 3.6))
CAMS.update(cam_pair("giant", 15, 60, 21, 8.5))
CAMS.update(cam_pair("mire", 15, 70, 30, 6.0))
CAMS.update(cam_pair("near", 1, 32, 11, 5.0))


def front_pair(name, ahead, dist, height, aim_h):
    u = S_UNIT
    aim = p0 + (fwd * ahead + up * aim_h) * u
    return {("side", name): camera("GRA_Side_" + name, p0 + (fwd * ahead + side * dist + up * height) * u, aim, 36),
            ("game", name): camera("GRA_Game_" + name, p0 + (fwd * (ahead + dist * 0.8) + side * dist * 0.45 + up * dist * 0.42) * u, aim, 34)}


CAMS.update(cam_pair("buff", 0, 27, 9, 6.0))
CAMS.update(front_pair("front", -3, 44, 7, 6.5))
CAMS.update(cam_pair("party", 0, 44, 18, 5.5))
CAMS.update(cam_pair("veil", -3, 40, 13, 4.5))
SIZE = {"Basic": "basic", "Swap": "mid", "Gnaw": "mid", "Bind": "mid", "Fist": "giant", "Mire": "mire", "Clap": "giant", "Pact": "buff",
        "Twin": "buff", "Harvest": "party", "Embrace": "front", "Veil": "veil"}
STATE = {"view": "game", "sid": "Basic"}


def use_camera():
    s = bpy.data.scenes["Idle_GrimRework"]
    s.camera = CAMS[(STATE["view"], SIZE[STATE["sid"]])]
    for con in EMBLEMS:
        con.target = s.camera


use_camera()
scn.sync_mode = "FRAME_DROP"
scn.render.fps = FPS
if not scn.world:
    scn.world = bpy.data.worlds.new("GRW_World")


def setup_view():
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "SOLID"
            sp.shading.light = "STUDIO"
            sp.shading.color_type = "MATERIAL"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (0.20, 0.17, 0.32)
            sp.overlay.show_overlays = False
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 28
            sp.region_3d.view_camera_offset = (0.0, 0.0)
            sp.show_region_ui = True
            area.tag_redraw()
    s = bpy.data.scenes["Idle_GrimRework"]
    sh = s.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.background_type, sh.background_color = "VIEWPORT", (0.20, 0.17, 0.32)
    s.view_settings.view_transform = "Standard"


class GRW_OT_play(bpy.types.Operator):
    bl_idname = "grimrw.play"
    bl_label = "Play"
    sid: bpy.props.StringProperty(default="")
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_GrimRework"]
        context.window.scene = s
        if self.cam:
            STATE["view"] = self.cam
            use_camera()
            return {"FINISHED"}
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        STATE["sid"] = self.sid
        use_camera()
        s.frame_start, s.frame_end = SPANS[self.sid]
        s.render.fps = FPS // 3 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GRW_PT_panel(bpy.types.Panel):
    bl_label = "Grimoire rework (all moves)"
    bl_idname = "GRW_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "GrimRework"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("Swap", "Pact", "Embrace"):
                col.separator()
            row = col.row(align=True)
            op = row.operator("grimrw.play", text=label, icon="PLAY")
            op.sid, op.slow, op.cam = sid, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("grimrw.play", text="1/3")
            op.sid, op.slow, op.cam = sid, True, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "side"), ("Game view", "game")):
            op = row.operator("grimrw.play", text=text, icon="CAMERA_DATA")
            op.sid, op.slow, op.cam = "", False, cam
        self.layout.label(text="Space = pause")


# old preview panels point at scenes that are gone: unregister them
for name in dir(bpy.types):
    if name.endswith("_PT_panel") and name.split("_")[0] in ("BR", "BRW", "SRW", "STW", "GSJ", "GRIM", "GRIMC", "DAG", "DGR", "SWS", "SPR", "GS", "GRW", "BOW"):
        try:
            bpy.utils.unregister_class(getattr(bpy.types, name))
        except Exception:
            pass
for cls in (GRW_OT_play, GRW_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        try:
            bpy.utils.unregister_class(old)
        except Exception:
            pass
    bpy.utils.register_class(cls)
setup_view()
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "GrimRework"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = SPANS["Basic"]
scn.frame_set(SPANS["Basic"][0])
print("[GRIM REWORK] objects", len(coll.objects), "| IK warnings:", WARN or "none", "| frames", int(TOTAL * FPS))
print("[GRIM REWORK] spans", SPANS)
