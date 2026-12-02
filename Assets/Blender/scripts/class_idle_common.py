"""Shared helpers for the CLASS WEAPON idle animations (axe, sword + shield, dual daggers, staff, grimoire).

Usage inside a script (run in Blender):
    exec(open(os.path.join(REPO, "Assets/Blender/scripts/class_idle_common.py"), encoding="utf-8").read())

Same R15 rig measurements / IK / playback as sword_combo.py + spear_anim_common.py, but:
  - an idle is a LOOP: a pose function of the phase (0..1) is sampled into N keys, last key = first key.
  - every held item has a MOUNT = (hand -> item pivot) CFrame, the same idea as CombatService.mountWeapon (GRIP_OFFSET for
    the sword / spear). The mount is derived from "hold" parameters (grip point in the item, shaft direction, forearm
    direction, all in item space) so one item can be held right, left or by both hands (left hand "on" the shaft).
  - the preview uses the REAL class_weapons.py meshes (scaled x2.85, 1 m = 2.85 studs) instead of boxes.
Roblox character space: +X right, +Y up, -Z forward, 1 unit = 1 stud. Shoulders y ~0.69, hips y ~-0.9, ground -2.7.
Signs: root / waist Y + = turn LEFT, X + = lean BACK.
Item space (what a Blender mesh becomes): Blender (x, y, z) -> item (-x, z, y), so the Blender +Z long axis is item +Y, the
flat face normal -Y (Blender) is item -Z.
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "skill_anim_common.py"), encoding="utf-8").read())

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

IDLE_OUT_DIR = os.path.join(REPO, "Assets", "Blender", "ClassIdles")
S_M = 2.85
HAND_BACK = 0.05  # hand origin -> grip axis along the fingers. CLASS weapons: the handle passes through the palm (user 2026-12-02). The old game mount (CombatService GRIP_OFFSET) uses 0.45 and leaves the hand beside the handle.

IDLE_JOINTS = ["Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow", "LeftWrist",
               "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"]


def _unit(v):
    return Vector(v).normalized()


def hand_rot(shaft, forearm):
    """hand orientation in ITEM space: the grip axis (hand -Z) lies along `shaft`, the forearm (hand +Y) points `forearm`."""
    z = -_unit(shaft)
    y = Vector(forearm)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_4x4()


def hold_hand(piv, grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1), slide=0.0):
    """hand frame (roblox, world = character space) that grips item `piv` at `grip` (+ `slide` studs along +Y of the item)."""
    g = Vector(grip) + Vector((0, slide, 0))
    return piv @ T(*g) @ hand_rot(shaft, forearm) @ T(0, HAND_BACK, 0)


def mount_of(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1)):
    """hand -> item pivot CFrame (what the game welds with)."""
    return (T(*grip) @ hand_rot(shaft, forearm) @ T(0, HAND_BACK, 0)).inverted()


def free_hand(wrist, finger, up=(0, 1, 0)):
    """a free hand: wrist position, finger direction and the direction the palm's back faces (hand +Z)."""
    y = -_unit(finger)
    z = Vector(up)
    z = (z - y * z.dot(y)).normalized()
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(wrist) - y * 0.113
    return m


def palm_hand(wrist, finger, palm, side="Right"):
    """open hand: wrist position, finger direction, direction the PALM faces. R15 hand: +Y toward the elbow, palm normal =
    -X for the right hand / +X for the left hand (thumb forward, +Z)."""
    y = -_unit(finger)
    n = Vector(palm)
    n = (n - y * n.dot(y)).normalized()
    x = -n if side == "Right" else n
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(wrist) - y * 0.113
    return m


def item_frame(grip, head, edge):
    return sword_frame(grip, head, edge)


def solve_legs(tr, W, k, label):
    for side, sx, key in (("Right", 1, "rf"), ("Left", -1, "lf")):
        fx, fz, yaw, lift = k[key]
        foot = T(fx, GROUND_Y + FOOT_HALF + lift, fz) @ Ry(yaw)
        target = (foot @ T(0, 0.092, 0)).translation
        pole = Ry(yaw).to_3x3() @ Vector((0, 0, -1))
        S, K, ok, d = solve_chain(W["LowerTorso"], (sx * 0.35, -0.18, 0), (0, 0.379, 0), (0, -0.361, 0),
                                  (0, 0.341, 0), (0, -0.492, 0), target, pole, -1)
        if not ok:
            warnings.append(f"{label}: {side} foot out of reach ({d:.2f})")
        tr[side + "Hip"], tr[side + "Knee"] = S, K
        W = fk(tr)
        tr[side + "Ankle"] = rot_only((W[side + "LowerLeg"] @ T(0, -0.492, 0)).inverted() @ foot @ T(0, 0.092, 0))
    return W


def solve_arm(tr, W, side, hand, pole, label):
    sx = 1 if side == "Right" else -1
    target = (hand @ T(0, 0.113, 0)).translation
    S, E, ok, d = solve_chain(W["UpperTorso"], (sx * 0.7, 0.507, 0), (-sx * 0.35, 0.355, 0), (0, -0.301, 0),
                              (0, 0.233, 0), (0, -0.451, 0), target, pole, 1)
    if not ok:
        warnings.append(f"{label}: {side} hand out of reach ({d:.2f})")
    tr[side + "Shoulder"], tr[side + "Elbow"] = S, E
    W = fk(tr)
    tr[side + "Wrist"] = rot_only((W[side + "LowerArm"] @ T(0, -0.451, 0)).inverted() @ hand @ T(0, 0.113, 0))
    return W


class IdleSpec:
    """holdR / holdL = dict(grip, shaft, forearm) of the item in that hand. A key has:
         root, waist, [neck], rf, lf  - like the other move scripts
         Rhold: (grip, head, edge)    - right item frame     |  Rfree: (wrist, finger, up)  - empty right hand
         Lhold: (grip, head, edge)    - left item frame      |  Lfree: (wrist, finger, up)  - empty left hand
         Lon: slide                   - left hand also grips the RIGHT item `slide` studs further along +Y
         rpole / lpole                - elbow direction hints"""

    def __init__(self, name, title, length, samples, pose_fn, holdR=None, holdL=None, meshesR=(), meshesL=(),
                 camera=((-7.5, -10.5, 3.8), (0.0, 0.0, 2.6), 34), floatR=None, floatL=None, floatLW=None, meshesB=(), backCF=None):
        self.meshesB, self.backCF = tuple(meshesB), backCF  # item worn on the back (follows UpperTorso): collections + torso->item matrix
        self.floatLW = floatLW
        self.floatL = floatL
        self.floatR = floatR  # fn(phase) -> hand -> item matrix, for an item hovering above the right hand
        self.name, self.title, self.length, self.samples, self.pose_fn = name, title, length, samples, pose_fn
        self.holdR = holdR or dict(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1))
        self.holdL = holdL or dict(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1))
        self.meshesR, self.meshesL = tuple(meshesR), tuple(meshesL)  # collections from class_weapons.py
        self.camera = camera
        self.end = length


def solve_idle_key(k, spec, label):
    tr = {}
    rp, rr = k["root"]
    tr["Root"] = T(*rp) @ A(*rr)
    tr["Waist"] = A(*k["waist"])
    if "neck" in k:
        tr["Neck"] = A(*k["neck"])
    W = fk(tr)
    W = solve_legs(tr, W, k, label)
    # items / free hands are authored in the rest chest frame and FOLLOW the chest (breathing, sway, twist), not the HRP
    F = W["UpperTorso"] @ spec.ref_torso.inverted() if getattr(spec, "ref_torso", None) is not None else I4
    Rpiv = None
    if "Rhold" in k:
        Rpiv = F @ item_frame(*k["Rhold"])
        W = solve_arm(tr, W, "Right", hold_hand(Rpiv, **spec.holdR), k.get("rpole", (0.8, -1, 0.4)), label)
    elif "Rpalm" in k:
        W = solve_arm(tr, W, "Right", F @ palm_hand(*k["Rpalm"], side="Right"), k.get("rpole", (0.8, -1, 0.4)), label)
    elif "Rfree" in k:
        W = solve_arm(tr, W, "Right", F @ free_hand(*k["Rfree"]), k.get("rpole", (0.8, -1, 0.4)), label)
    if "Lhold" in k:
        W = solve_arm(tr, W, "Left", hold_hand(F @ item_frame(*k["Lhold"]), **spec.holdL), k.get("lpole", (-0.8, -1, 0.2)), label)
    elif "Lon" in k and Rpiv is not None:
        W = solve_arm(tr, W, "Left", hold_hand(Rpiv, slide=k["Lon"], **spec.holdR), k.get("lpole", (-0.8, -1, 0.2)), label)
    elif "Lpalm" in k:
        W = solve_arm(tr, W, "Left", F @ palm_hand(*k["Lpalm"], side="Left"), k.get("lpole", (-0.8, -1, 0.2)), label)
    elif "Lfree" in k:
        W = solve_arm(tr, W, "Left", F @ free_hand(*k["Lfree"]), k.get("lpole", (-0.8, -1, 0.2)), label)
    return tr


def build_idle(spec):
    warnings.clear()
    k0 = spec.pose_fn(0.0)
    tr0 = {"Root": T(*k0["root"][0]) @ A(*k0["root"][1]), "Waist": A(*k0["waist"])}
    spec.ref_torso = fk(tr0)["UpperTorso"]
    keys = []
    n = spec.samples
    for i in range(n + 1):
        ph = (i % n) / n  # last key = first key (loop)
        k = spec.pose_fn(ph)
        keys.append({"t": round(spec.length * i / n, 4), "ease": None, "twoHand": 0,
                     "pose": solve_idle_key(k, spec, f"{spec.name}[{i}]")})
    return {"Strike": 0, "Keys": keys}


def idle_world_at(spec, move, t):
    tr, _ = pose_at(move, t % spec.length if t < spec.length else spec.length)
    W = fk(tr)
    W["MountR"] = W["RightHand"] @ mount_of(**spec.holdR)
    W["MountL"] = W["LeftHand"] @ mount_of(**spec.holdL)
    if getattr(spec, "backCF", None) is not None:
        W["MountB"] = W["UpperTorso"] @ spec.backCF
    if getattr(spec, "floatR", None) is not None:  # item floats above the open right hand (not gripped)
        W["MountR"] = W["RightHand"] @ spec.floatR((t % spec.length) / spec.length)
    if getattr(spec, "floatLW", None) is not None:  # item hovers at a CHARACTER-space offset from the left hand (world up, not hand axes)
        hp = W["LeftHand"].translation
        W["MountL"] = T(hp.x, hp.y, hp.z) @ spec.floatLW((t % spec.length) / spec.length)
    elif getattr(spec, "floatL", None) is not None:  # item floats above the open LEFT hand
        W["MountL"] = W["LeftHand"] @ spec.floatL((t % spec.length) / spec.length)
    return W


def export_idle(spec, move):
    lines = [f"-- ===== generated by Assets/Blender/scripts/class_idles.py ({spec.title}) =====",
             f"-- mount (hand -> item pivot) right: {lua_cf(mount_of(**spec.holdR))}  left: {lua_cf(mount_of(**spec.holdL))}",
             f"{spec.name} = {{", "\tLoop = true,", f"\tLength = {spec.length},", "\tKeys = {"]
    for k in move["Keys"]:
        body = ", ".join(f"{j} = {lua_cf(k['pose'][j])}" for j in IDLE_JOINTS if j in k["pose"])
        lines.append(f"\t\t{{ t = {k['t']}, pose = {{ {body} }} }},")
    lines += ["\t},", "}"]
    return "\n".join(lines) + "\n"


def _bake_meshes(name, collections):
    """one preview object per source object: a copy of the class_weapons mesh, scaled to studs, rotation baked in."""
    out = []
    for cn in collections:
        coll = bpy.data.collections.get(cn)
        if coll is None:
            continue
        for src in coll.objects:
            me = src.data.copy()
            me.transform(Matrix.Scale(S_M, 4) @ src.matrix_basis.to_3x3().to_4x4())
            ob = bpy.data.objects.new(f"{name}_{src.name}", me)
            ob.rotation_mode = "QUATERNION"
            out.append(ob)
    return out


_REAL = {}


def _real_loaders():
    """the REAL game character (rule: user 2026-12-02 'always use the real Roblox character model as the mannequin'):
    R15 body meshes (Assets/Blender/Character/rbx_mesh/*.mesh) scaled to outfit_gen SIZES, BlockHead cube + real face."""
    if not _REAL:
        scr = os.path.join(REPO, "Assets", "Blender", "scripts")
        og = {"OG_NO_RUN": True}
        exec(open(os.path.join(scr, "outfit_gen.py"), encoding="utf-8").read(), og)
        gm = {}
        exec(open(os.path.join(scr, "game_mannequin.py"), encoding="utf-8").read(), gm)
        fg = {"FG_NO_RUN": True}
        exec(open(os.path.join(scr, "face_gen.py"), encoding="utf-8").read(), fg)
        _REAL.update(og=og, gm=gm, fg=fg)
    return _REAL


def make_real_part(name, part, mat, coll):
    """one body part as an object whose local mesh is in the same convention as make_box (blender local = (-x, z, y))."""
    R = _real_loaders()
    og, gm, fg = R["og"], R["gm"], R["fg"]
    size = og["SIZES"][part]
    path = os.path.join(gm["MESH_DIR"], part + ".mesh")
    pts, faces = [], []
    if part != "Head" and os.path.exists(path):
        verts, fcs = gm["read_mesh_v2"](path)
        lo = [min(v[k] for v in verts) for k in range(3)]
        hi = [max(v[k] for v in verts) for k in range(3)]
        c = [(lo[k] + hi[k]) / 2 for k in range(3)]
        sc = [size[k] / max(1e-6, hi[k] - lo[k]) for k in range(3)]
        pts = [Vector((-(x - c[0]) * sc[0], (z - c[2]) * sc[2], (y - c[1]) * sc[1])) for x, y, z in verts]
        faces = [list(reversed(f)) for f in fcs]
    else:
        v, f = og["rbox"](size, Vector((0, 0, 0)), 0.0, 1)
        pts = [Vector((-p.x, p.z, p.y)) for p in v]
        faces = [list(x) for x in f]
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], faces)
    me.validate()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    ob.rotation_mode = "QUATERNION"
    coll.objects.link(ob)
    extra = []
    if part == "Head":  # real face (calm)
        for fp in fg["faces"]()["Calm"]:
            fm = bpy.data.meshes.new(name + "_f")
            fm.from_pydata([Vector((-p[0], p[2], p[1])) for p in fp.v], [], [list(f) for f in fp.f])
            fm.validate()
            fm.materials.append(make_mat("face_" + str(fp.color), tuple(x / 255 for x in fp.color)))
            fo = bpy.data.objects.new(name + "_f", fm)
            fo.rotation_mode = "QUATERNION"
            coll.objects.link(fo)
            extra.append(fo)
    return ob, extra


def build_idle_preview(spec, move):
    scn = bpy.data.scenes.get("Idle_" + spec.name)
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new("Idle_" + spec.name)
    bpy.context.window.scene = scn
    scn.render.fps = FPS
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    coll = scn.collection
    pre = spec.name[:4] + "_"
    skin = make_mat("SC_Skin", (0.95, 0.78, 0.6))
    shirt = make_mat("CI_Shirt", (0.30, 0.34, 0.50))
    pants = make_mat("SC_Pants", (0.2, 0.2, 0.25))
    mats = {"Head": skin, "UpperTorso": shirt, "LowerTorso": pants}
    parts = {}
    face_parts = []
    for p, size in SIZES.items():
        if p == "HRP":
            continue
        m = mats.get(p) or (skin if "Hand" in p else shirt if "Arm" in p else pants)
        parts[p], ex = make_real_part(pre + p, p, m, coll)
        face_parts += ex
    itemsR = _bake_meshes(pre + "R", spec.meshesR)
    itemsL = _bake_meshes(pre + "L", spec.meshesL)
    itemsB = _bake_meshes(pre + "B", spec.meshesB)
    for ob in itemsR + itemsL + itemsB:
        coll.objects.link(ob)
    me = bpy.data.meshes.new(pre + "Ground")
    me.from_pydata([(-14, -22, 0), (14, -22, 0), (14, 10, 0), (-14, 10, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(make_mat("SC_Grass", (0.30, 0.46, 0.26)))
    coll.objects.link(bpy.data.objects.new(pre + "Ground", me))
    sun = bpy.data.objects.new(pre + "Sun", bpy.data.lights.new(pre + "Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    coll.objects.link(sun)
    if not scn.world:
        scn.world = bpy.data.worlds.new(pre + "World")
    nframes = int(round(spec.length * FPS))
    for f in range(nframes + 1):
        t = f / FPS
        W = idle_world_at(spec, move, t)
        for p, ob in parts.items():
            _anim(ob, W[p], f)
        for ob in face_parts:
            _anim(ob, W["Head"], f)
        for ob in itemsR:
            _anim(ob, W["MountR"], f)
        for ob in itemsL:
            _anim(ob, W["MountL"], f)
        for ob in itemsB:
            _anim(ob, W["MountB"], f)
    loc, look, lens = spec.camera
    cam = bpy.data.objects.new(pre + "Camera", bpy.data.cameras.new(pre + "Camera"))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    scn.camera = cam
    scn.frame_start, scn.frame_end = 0, nframes
    scn.frame_set(0)
    return scn


def run_idle(spec):
    move = build_idle(spec)
    os.makedirs(IDLE_OUT_DIR, exist_ok=True)
    with open(os.path.join(IDLE_OUT_DIR, f"idle_{spec.name.lower()}.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_idle(spec, move))
    build_idle_preview(spec, move)
    print(f"[IDLE {spec.name}] warnings:", warnings or "none")
    return move
