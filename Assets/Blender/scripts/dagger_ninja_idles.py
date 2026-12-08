"""The picked ninja blade B (SHINOBI TANTO) as the real dual-dagger model + THREE hold / idle options on the real character
(user 2026-12-09: "ทำมีดจริงๆ พร้อมท่า idle 3 ท่า ให้ฉันเลือก"; not tied to the skills). Preview only.
Scene "Idle_NinjaPick" (3 characters looping side by side), N panel tab "Ninja": play + one camera per pose.
    exec(open(r"<repo>/Assets/Blender/scripts/dagger_ninja_idles.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, contextlib, io
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "DaggerNinja")
os.makedirs(OUT, exist_ok=True)


def read(n):
    return open(os.path.join(SCR, n), encoding="utf-8").read()


G = {"__name__": "ninja_idle"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(read("class_idle_common.py"), G)
FPS = 30
G["FPS"] = FPS
_cw = read("class_weapons.py")
CW = {"__name__": "cw_lib"}
exec(_cw[:_cw.index('if __name__ == "__main__" or True:')], CW)

SC = bpy.data.scenes.get("Idle_NinjaPick")
if SC:
    for o in list(SC.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    SC = bpy.data.scenes.new("Idle_NinjaPick")
bpy.context.window.scene = SC

# ============================================================================================ the blade (metres, +Z = blade)
CW["PALETTE"].update({
    "nb_flat": ((0.27, 0.31, 0.34), 0.35, 0), "nb_edge": ((0.86, 0.91, 0.92), 0.2, 0.1), "nb_spine": ((0.07, 0.08, 0.09), 0.4, 0),
    "nb_fit": ((0.36, 0.40, 0.33), 0.6, 0), "nb_wrap": ((0.09, 0.10, 0.11), 0.0, 0), "nb_cross": ((0.24, 0.27, 0.22), 0.3, 0),
    "nb_venom": ((0.35, 0.95, 0.25), 0.0, 2.0),
})


NL = {"__name__": "ninja_dagger_lib"}
exec(open(os.path.join(SCRIPTS, "ninja_dagger_lib.py"), encoding="utf-8").read(), NL)


def ninja_blade(name, sgn):
    C = {r: "nb_" + r for r in ("flat", "edge", "spine", "fit", "wrap", "cross", "venom")}
    return NL["ninja_geometry"](CW["Weapon"](name, 0.0), sgn, C, CW["octa"])


for nm, sg in (("NinjaR", 1), ("NinjaL", -1)):
    ninja_blade(nm, sg)
SRC_COLLS = [bpy.data.collections["NinjaR"], bpy.data.collections["NinjaL"]]

# ============================================================================================ the three idles
S, TAU = math.sin, math.tau
HOLD = dict(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1))


def pose_cross(ph):  # 1 CROSSED FANGS: side-on, blades crossed in an X in front of the chest
    b, sw = S(ph * TAU * 2), S(ph * TAU)
    return {"root": ((0.04 * sw, -0.34 + 0.03 * b, 0.05), (4 + b, -14 + 2 * sw, 0)), "waist": (-6 - b, -6 + 2 * sw, 0), "neck": (4, 16, 0),
            "rf": (0.55, 0.45, -35, 0), "lf": (-0.55, -0.45, 12, 0),
            "R": ((0.42, 0.05 + 0.025 * b, -1.02), (-0.72, 0.68, -0.14)), "L": ((-0.42, -0.12 + 0.025 * b, -1.14), (0.72, 0.68, -0.14)),
            "rpole": (1, -0.7, 0.2), "lpole": (-1, -0.7, 0.2)}


def pose_crouch(ph):  # 2 SHADOW CROUCH: low and wide, one blade out front, the other raised behind the shoulder, about to spring
    b, sw = S(ph * TAU * 2), S(ph * TAU + 0.4)
    return {"root": ((0.07 * sw, -0.80 + 0.045 * b, 0.1), (12 + b, -24 + 3 * sw, 0)), "waist": (-16 - b, -12 + 3 * sw, 0), "neck": (14, 30 + 6 * sw, 0),
            "rf": (0.72, 0.72, -55, 0), "lf": (-0.68, -0.68, 20, 0),
            "R": ((1.30, -0.55 + 0.03 * b, -0.30), (0.12, -0.12, -1.0)), "L": ((-0.62, -0.30 + 0.025 * b, -1.0), (0.72, 0.18, -0.68)),
            "rpole": (1, -0.2, 0.6), "lpole": (-1, -0.8, 0.2)}


def pose_calm(ph):  # 3 SILENT REAPER: upright and relaxed, both blades reversed along the arms, head low, slow breath
    b, sw = S(ph * TAU), S(ph * TAU + 0.9)
    return {"root": ((0.04 * sw, -0.08 + 0.025 * b, 0.0), (-1, -10 + 2 * sw, 1.2 * sw)), "waist": (-3 - b, -6 + 2 * sw, 0), "neck": (14, 10 - 3 * sw, 0),
            "rf": (0.42, 0.18, -18, 0), "lf": (-0.40, -0.22, 6, 0),
            "R": ((1.22 + 0.02 * b, -0.70 + 0.02 * b, -0.10), (0.34, -0.66, 0.68)), "L": ((-1.22 - 0.02 * b, -0.70 + 0.02 * b, -0.10), (-0.34, -0.66, 0.68)),
            "rpole": (0.7, -0.3, 1.0), "lpole": (-0.7, -0.3, 1.0)}


# user 2026-12-09: likes 2; two more with the RIGHT hand BEHIND the body, ninja style, so its blade shows from the back
def pose_back_cross(ph):  # 2B: right hand at the small of the back, blade slanting up across the back
    k = pose_crouch(ph)
    b = S(ph * TAU * 2)
    k["R"] = ((0.62, -1.08 + 0.02 * b, 0.78), (-0.70, 0.66, 0.26))
    k["rpole"] = (1.0, -0.2, 0.6)
    return k


def pose_back_trail(ph):  # 2C: right arm stretched out behind, blade trailing back and outward
    k = pose_crouch(ph)
    b = S(ph * TAU * 2)
    k["R"] = ((1.22, -0.98 + 0.035 * b, 0.68), (0.46, 0.04, 0.89))
    k["rpole"] = (0.9, 0.1, 0.8)
    return k


# user 2026-12-09 (later): left = classic ninja reverse grip - forearm points diagonally front-right, blade runs back past the elbow, downward
def pose_now(ph):  # what is in the game
    k = pose_back_cross(ph)
    k["grips"] = (1, 1)
    return k


def pose_rev_high(ph):  # 2D: forearm raised to the chest, blade sloping down past the elbow
    k = pose_back_cross(ph)
    b = S(ph * TAU * 2)
    k["L"], k["lpole"], k["grips"] = ((-0.50, 0.0 + 0.025 * b, -0.75), (-0.82, -0.57, 0.05)), (-1, 0.1, -0.6), (1, -1)
    k["rollL"] = 4.974
    return k


def pose_rev_low(ph):  # 2E: hand lower and further out, blade flatter along the forearm
    k = pose_back_cross(ph)
    b = S(ph * TAU * 2)
    k["L"], k["lpole"], k["grips"] = ((-0.20, -0.30 + 0.025 * b, -1.0), (-0.97, -0.17, -0.17)), (-1, 0.1, -0.6), (1, -1)
    k["rollL"] = 5.498
    return k


# user 2026-12-09 (last): "yes 2D - but try it on the RIGHT arm, and the cutting edge facing forward"
def mx(v):
    return (-v[0], v[1], v[2])


def pose_2d(ph):
    k = pose_rev_high(ph)
    k["edgeFwd"] = 1  # the front (left) blade turns its edge forward
    return k


def swap_arms(k, d):
    k["R"], k["L"] = (mx(d["L"][0]), mx(d["L"][1])), (mx(d["R"][0]), mx(d["R"][1]))
    k["rpole"], k["lpole"] = mx(d["lpole"]), mx(d["rpole"])
    k["grips"], k["edgeFwd"] = (-1, 1), 0
    k.pop("rollL", None)
    return k


def pose_right_full(ph):  # 2F: the whole 2D stance mirrored (right arm in front, left hand behind)
    d = pose_rev_high(ph)
    flip = lambda r: (r[0], -r[1], -r[2])
    k = dict(d)
    k["root"] = (mx(d["root"][0]), flip(d["root"][1]))
    k["waist"], k["neck"] = flip(d["waist"]), flip(d["neck"])
    k["rf"] = (-d["lf"][0], d["lf"][1], -d["lf"][2], d["lf"][3])
    k["lf"] = (-d["rf"][0], d["rf"][1], -d["rf"][2], d["rf"][3])
    return swap_arms(k, d)


def pose_right_arms(ph):  # 2G: same legs and body as 2D, only the arms swap
    d = pose_rev_high(ph)
    return swap_arms(dict(d), d)


LIST = [("2D  LEFT ARM", pose_2d), ("2F  RIGHT ARM", pose_right_full), ("2G  RIGHT, SAME LEGS", pose_right_arms)]
LENGTH, SAMPLES = 3.6, 36


def edge_for(head, ang):
    h = Vector(head).normalized()
    ref = Vector((0, 1, 0)) if abs(h.y) < 0.9 else Vector((0, 0, 1))
    p = h.cross(ref).normalized()
    return tuple(Matrix.Rotation(ang, 3, h) @ p)


def key_of(base, ang_r, ang_l):
    k = {n: base[n] for n in ("root", "waist", "neck", "rf", "lf", "rpole", "lpole")}
    for side, key, ang in (("R", "Rhold", ang_r), ("L", "Lhold", ang_l)):
        grip, head = base[side]
        k[key] = (grip, head, edge_for(head, ang))
    return k


def build(fn, label):
    spec = G["IdleSpec"]("Ninja", label, LENGTH, SAMPLES, None, holdR=HOLD, holdL=HOLD)
    k0 = fn(0.0)
    spec.ref_torso = G["fk"]({"Root": G["T"](*k0["root"][0]) @ G["A"](*k0["root"][1]), "Waist": G["A"](*k0["waist"])})["UpperTorso"]
    best = []
    for joint, idx in (("RightWrist", 0), ("LeftWrist", 1)):  # grip (forward / reverse) + blade roll that bend the wrist least
        scores = []
        for sh in ((k0["grips"][idx],) if "grips" in k0 else (1, -1)):
            setattr(spec, "holdR" if idx == 0 else "holdL", dict(HOLD, shaft=(0, sh, 0)))
            for i in range(48):
                a = i / 48 * math.tau
                G["warnings"].clear()
                tr = G["solve_idle_key"](key_of(k0, a if idx == 0 else 0, a if idx == 1 else 0), spec, "probe")
                q = abs(tr[joint].to_quaternion().angle)
                side = "Right" if idx == 0 else "Left"
                W = G["fk"](tr)
                M = W[side + "Hand"] @ G["mount_of"](**getattr(spec, "holdR" if idx == 0 else "holdL"))
                n_in = 0
                for z in (0.24, 0.34, 0.44, 0.54, 0.64, 0.72):
                    p = M @ Vector((0, z * 2.85, 0))
                    for part in (side + "LowerArm", side + "UpperArm", "UpperTorso", "Head"):
                        loc = W[part].inverted() @ p
                        n_in += all(abs(loc[k]) < G["SIZES"][part][k] / 2 for k in range(3))
                scores.append((min(q, math.tau - q) + 10 * n_in, a, sh))
        best.append(min(scores))
        setattr(spec, "holdR" if idx == 0 else "holdL", dict(HOLD, shaft=(0, best[-1][2], 0)))
    G["warnings"].clear()
    keys = []
    for i in range(SAMPLES + 1):
        ph = (i % SAMPLES) / SAMPLES
        tr = G["solve_idle_key"](key_of(fn(ph), best[0][1], best[1][1]), spec, "%s[%d]" % (label, i))
        keys.append({"t": round(LENGTH * i / SAMPLES, 4), "ease": None, "twoHand": 0, "pose": tr})
    move = {"Strike": 0, "Keys": keys}
    spec.rollR = spec.rollL = 0.0
    if "edgeFwd" in k0:  # roll the front blade about its own axis so the cutting edge looks forward (the hand does not move)
        side, e = (("R", Vector((-1, 0, 0))) if k0["edgeFwd"] == 0 else ("L", Vector((1, 0, 0))))
        M = G["idle_world_at"](spec, move, 0.0)["Mount" + side].to_3x3()
        axis, ew = (M @ Vector((0, 1, 0))).normalized(), (M @ e).normalized()
        fwd = Vector((0, 0, -1))
        tgt = (fwd - axis * fwd.dot(axis)).normalized()
        setattr(spec, "roll" + side, math.atan2(axis.dot(ew.cross(tgt)), ew.dot(tgt)))
    return spec, move, [(round(math.degrees(b[0] % 10)), "fwd" if b[2] > 0 else "rev") for b in best], list(G["warnings"])


BLADE_PTS = [Vector((0, z * 2.85, 0)) for z in (0.24, 0.34, 0.44, 0.54, 0.64, 0.72)]


def clipping(spec, move):
    hits = set()
    for i in range(0, 36, 6):
        W = G["idle_world_at"](spec, move, LENGTH * i / 36)
        for side, mount in (("Right", W["MountR"]), ("Left", W["MountL"])):
            for q in BLADE_PTS:
                p = mount @ q
                for part, size in G["SIZES"].items():
                    if part == "HRP" or part.startswith(side + "Hand"):
                        continue
                    loc = W[part].inverted() @ p
                    if all(abs(loc[k]) < size[k] / 2 for k in range(3)):
                        hits.add((side, part))
    return sorted(hits)


def make_mat(name, rgb):
    return G["make_mat"](name, rgb)


coll = SC.collection
skin, shirt, pants = make_mat("SC_Skin", (0.95, 0.78, 0.6)), make_mat("NJ_Shirt", (0.13, 0.15, 0.17)), make_mat("NJ_Pants", (0.09, 0.10, 0.11))
SPOTS = [-5.4, 0.0, 5.4]  # Blender X


def text(body, loc, size, name="front", turn=0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x = body, size, "CENTER"
    o = bpy.data.objects.new(name, cu)
    coll.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, math.radians(turn))
    o.data.materials.append(make_mat("NJ_Text", (0.95, 0.97, 0.95)))


report = []
nframes = int(round(LENGTH * FPS))
for n, (label, fn) in enumerate(LIST):
    spec, move, wrist, warn = build(fn, label)
    pre = "n%d_" % n
    off = G["T"](-SPOTS[n], 0, 0)
    parts, faces = {}, []
    for p, size in G["SIZES"].items():
        if p == "HRP":
            continue
        m = skin if (p == "Head" or "Hand" in p) else (shirt if ("Torso" in p and p == "UpperTorso") or "Arm" in p else pants)
        parts[p], ex = G["make_real_part"](pre + p, p, m, coll)
        faces += ex
    items = {}
    for side, src in (("MountR", "NinjaR"), ("MountL", "NinjaL")):
        items[side] = G["_bake_meshes"](pre + side, (src,))
        for o in items[side]:
            coll.objects.link(o)
    for f in range(nframes + 1):
        W = G["idle_world_at"](spec, move, f / FPS)
        W["MountR"] = W["MountR"] @ Matrix.Rotation(spec.rollR, 4, "Y")
        W["MountL"] = W["MountL"] @ Matrix.Rotation(spec.rollL, 4, "Y")
        for p, ob in parts.items():
            G["_anim"](ob, off @ W[p], f)
        for ob in faces:
            G["_anim"](ob, off @ W["Head"], f)
        for side, obs in items.items():
            for ob in obs:
                G["_anim"](ob, off @ W[side], f)
    text(label, (SPOTS[n], -1.2, 0.06), 0.46)
    text(label, (SPOTS[n], 1.9, 0.06), 0.46, "back", 180)
    report.append((label, "wrist", wrist, "warn", warn[:3], "clip", clipping(spec, move)))

for c in SRC_COLLS:  # the source meshes stay hidden
    for o in c.objects:
        o.hide_viewport = o.hide_render = True

me = bpy.data.meshes.new("ground")
me.from_pydata([(-16, -14, 0), (16, -14, 0), (16, 10, 0), (-16, 10, 0)], [], [(0, 1, 2, 3)])
me.materials.append(make_mat("NJ_Ground", (0.30, 0.33, 0.36)))
coll.objects.link(bpy.data.objects.new("ground", me))
for name, rot, energy, col in (("sun", (50, 0, 30), 3.0, (1, 0.97, 0.93)), ("rim", (60, 0, 205), 2.0, (0.6, 1.0, 0.65))):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    l.data.energy, l.data.color = energy, col
    l.rotation_euler = [math.radians(a) for a in rot]
    coll.objects.link(l)
w = SC.world or bpy.data.worlds.new("NJ_world")
SC.world = w
w.use_nodes = True
bg = next(nd for nd in w.node_tree.nodes if nd.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.09, 0.11, 0.13, 1)
SC.view_settings.view_transform = "Standard"


def camera(name, loc, look, lens):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(c)
    c.location = loc
    c.rotation_euler = (Vector(look) - c.location).to_track_quat("-Z", "Y").to_euler()
    c.data.lens = lens
    return c


SC.camera = camera("camAll", (-5.0, -22.0, 7.0), (0.0, 0.0, 3.7), 42)
camera("camBack", (4.0, 21.0, 9.5), (0.0, 0.0, 2.6), 42)
for n, x in enumerate(SPOTS):
    camera("cam%d" % (n + 1), (x - 4.6, -8.6, 4.4), (x, 0.0, 2.7), 46)
    camera("cam%dback" % (n + 1), (x + 2.6, 9.4, 6.4), (x, -0.3, 2.4), 48)
SC.render.fps = FPS
SC.frame_start, SC.frame_end = 0, nframes - 1
SC.frame_set(0)
SC.render.resolution_x, SC.render.resolution_y = 1500, 900


class NJ_OT_view(bpy.types.Operator):
    bl_idname = "ninja.view"
    bl_label = "View"
    cam: bpy.props.StringProperty()

    def execute(self, context):
        scn = context.scene
        scn.camera = scn.objects.get(self.cam)
        for area in context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        if not context.screen.is_animation_playing:
            bpy.ops.screen.animation_play()
        return {"FINISHED"}


class NJ_PT_panel(bpy.types.Panel):
    bl_label = "Ninja idle"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Ninja"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.operator("ninja.view", text="Play: all (front)").cam = "camAll"
        col.operator("ninja.view", text="Play: all (back)").cam = "camBack"
        for n, (label, _) in enumerate(LIST):
            row = col.row(align=True)
            row.operator("ninja.view", text=label).cam = "cam%d" % (n + 1)
            row.operator("ninja.view", text="back").cam = "cam%dback" % (n + 1)
        col.operator("screen.animation_cancel", text="Stop").restore_frame = False


for cls in (NJ_OT_view, NJ_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.shading.type = "MATERIAL"
        area.spaces.active.show_region_ui = True

for cam_name, fname, hide in (("camAll", "ninja_idles4_front.png", "back"), ("camBack", "ninja_idles4_back.png", "front")):
    for o in SC.collection.objects:
        if o.type == "FONT":
            o.hide_render = o.name.startswith(hide)
    SC.camera = SC.objects[cam_name]
    SC.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)
SC.camera = SC.objects["camAll"]
for r in report:
    print(r)
