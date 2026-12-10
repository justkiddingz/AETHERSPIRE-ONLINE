"""
Aetherspire Online - FLOOR 5 MONSTERS (Cinder Depths): IDLE preview of the concepts (user 2026-12-09: "ขอดู idle").
Builds the concepts (f5_rework_concepts.py), gives every moving part a pivot and keys the idle on the timeline (48 frames, loops).
Side panel: N > "F5 Monsters" - one Play button per monster. Preview only: no export, nothing goes in game yet.
Axes: front = -Y. +rx = lean / nod forward. Walk / attacks come after the idle is approved.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f3_rework_anim.py", encoding="utf-8").read())
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f5_rework_concepts.py"), encoding="utf-8").read())

sc = bpy.data.scenes["F5Rework"]
bpy.context.window.scene = sc
S, C = math.sin, math.cos
FPS = 24
CLIPS = {"idle": (1, 48), "walk": (61, 84), "attack": (171, 230), "death": (321, 360)}
ZERO = 0.001


def T(l=(0, 0, 0), r=(0, 0, 0), s=1.0):
    return (l, r, (s, s, s) if isinstance(s, (int, float)) else s)


def sq(v):
    w = 1.0 / math.sqrt(max(1 + v, 0.2))
    return (w, w, 1 + v)


def pair(name, x, y, z, parent):
    return {name + "L": ((-x, y, z), parent), name + "R": ((x, y, z), parent)}


# ------------------------------------------------------------------ rigs : part -> (pivot, parent part)   (Sparkwright is built x1.35: pivots scaled)
RIGS = {
    "Kilnback": {"Legs": ((0, 0, 0.85), None), "Body": ((0, 0, 0.9), None), "Chimney": ((0.1, 0.15, 2.3), "Body"),
                 "ArmL": ((-0.55, 0, 1.8), "Body"), "ArmR": ((0.55, 0, 1.8), "Body")},
    "Sparkwright": {"Legs": ((0, 0, 0.95), None), "Body": ((0, 0, 0.9), None), "Pack": ((0, 0.36, 1.05), "Body"), "Head": ((0, -0.03, 1.75), "Body"),
                    "ArmL": ((-0.27, 0, 1.5), "Body"), "ArmR": ((0.27, 0, 1.5), "Body"), "Gun": ((0, -0.47, 1.35), "Body")},
    "LadleKnight": {"Legs": ((0, 0, 1.15), None), "Body": ((0, 0, 1.15), None), "Head": ((0, -0.02, 2.05), "Body"),
                    "ArmL": ((-0.5, 0, 2.0), "Body"), "ArmR": ((0.5, 0, 2.0), "Body")},
    "FurnaceLantern": {"Frame": ((0, 0, 1.6), None), "Ring": ((0, 0, 2.9), "Frame"), "Core": ((0, 0, 1.6), "Frame"),
                       "ArmL": ((-0.35, 0, 0.9), "Frame"), "ArmR": ((0.35, 0, 0.9), "Frame")},
    "Tongwalker": {"Legs": ((0, 0.05, 2.0), None), "Body": ((0, 0, 2.6), None), "Head": ((0, 0, 3.3), "Body"),
                   "ArmL": ((-0.5, 0, 2.9), "Body"), "ArmR": ((0.5, 0, 2.9), "Body")},
    "SmelterSaint": {"Robe": ((0, 0, 0.7), None), "Head": ((0, 0, 2.3), "Robe"), "ArmL": ((-0.4, 0, 2.1), "Robe"),
                     "ArmR": ((0.4, 0, 2.1), "Robe"), "Halo": ((0, 0.35, 2.5), "Robe")},
}


def build_rig(name):
    root = sc.objects[name]
    meshes = [o for o in root.children if "part" in o]
    bpy.context.view_layer.update()

    def empty(n, parent, loc):
        e = bpy.data.objects.new(f"{name}__{n}", None)
        sc.collection.objects.link(e)
        e.empty_display_size = 0.05
        e.parent = parent
        e.location = loc
        return e

    nodes = {"Move": empty("Move", root, (0, 0, 0))}
    pivots = {"Move": Vector((0, 0, 0))}
    todo = dict(RIGS[name])
    while todo:
        for pn, (piv, par) in list(todo.items()):
            par = par or "Move"
            if par in nodes:
                nodes[pn] = empty(pn, nodes[par], Vector(piv) - pivots[par])
                pivots[pn] = Vector(piv)
                del todo[pn]
    for o in meshes:
        pn = o["part"] if o["part"] in nodes else "Body"
        o.parent = nodes[pn]
        o.matrix_parent_inverse.identity()
        o.location = o.location - pivots[pn]
    rest = {pn: n.location.copy() for pn, n in nodes.items()}
    return nodes, rest


# ------------------------------------------------------------------ idle poses (t = 0..1, loops)
def idle_kiln(t):
    w = t * TAU
    return {"Body": T(r=(1.5 * S(w * 2), 0, 2 * S(w)), s=sq(0.015 * S(w * 2))),                                      # the kiln breathes (bellows in and out)
            "Chimney": T(r=(3 * S(w * 2 + 1), 2 * S(w), 0)),
            "ArmL": T(r=(3 * S(w * 2), 0, 2 * S(w))), "ArmR": T(r=(-5 * S(w * 2 + 1), 0, -3 * S(w))),
            "Legs": T(r=(0, 0, 1.5 * S(w)))}


def idle_tinker(t):
    w = t * TAU
    return {"Move": T(l=(0, 0, 0.02 * abs(S(w * 2)))),
            "Body": T(r=(2 * S(w * 2), 0, 3 * S(w))),
            "Head": T(r=(4 * S(w * 2 + 1), 0, 14 * S(w + 0.4))),                                                     # looks around through the goggles
            "Pack": T(s=sq(0.05 * S(w * 2)), r=(2 * S(w * 2), 0, 0)),                                                # bellows pump
            "ArmL": T(r=(-4 * S(w * 2), 0, 2 * S(w))), "ArmR": T(r=(-3 * S(w * 2 + 1), 0, -2 * S(w))),
            "Gun": T(r=(3 * S(w * 2 + 1), 0, 4 * S(w))),
            "Legs": T(r=(0, 0, 2 * S(w)))}


def idle_knight(t):
    w = t * TAU
    return {"Body": T(r=(1.5 * S(w * 2), 0, 2 * S(w)), s=sq(0.012 * S(w * 2))),
            "Head": T(r=(2 * S(w * 2 + 1), 0, 8 * S(w + 0.8))),
            "ArmL": T(r=(2 * S(w * 2), 0, 1.5 * S(w))),
            "ArmR": T(r=(-5 * S(w * 2 + 1), 0, -3 * S(w))),                                                          # the ladle sways, slag sloshes
            "Legs": T(r=(0, 0, 1 * S(w)))}


def idle_lantern(t):
    w = t * TAU
    return {"Move": T(l=(0, 0, 0.12 * S(w))),                                                                         # floats up and down
            "Frame": T(r=(3 * S(w * 2), 4 * S(w), 5 * S(w + 1))),                                                    # the cage swings on its hook
            "Ring": T(r=(0, 6 * S(w), 0)),
            "Core": T(s=1 + 0.08 * S(w * 4)),                                                                         # the heart pulses
            "ArmL": T(r=(8 * S(w * 2), 0, 6 * S(w * 2 + 1))), "ArmR": T(r=(8 * S(w * 2 + 1.5), 0, -6 * S(w * 2)))}  # chains swing


def idle_tongs(t):
    w = t * TAU
    return {"Body": T(r=(1 * S(w * 2), 0, 1.5 * S(w)), s=sq(0.01 * S(w * 2))),
            "Head": T(r=(2 * S(w * 2 + 1), 0, 8 * S(w + 1))),
            "ArmL": T(r=(3 * S(w * 2), 0, 2 * S(w))), "ArmR": T(r=(-6 * S(w * 2 + 1), 0, -4 * S(w))),                # the tong-claw opens and closes
            "Legs": T(r=(0, 0, 1 * S(w * 2)))}


def idle_saint(t):
    w = t * TAU
    return {"Move": T(l=(0, 0, 0.08 * S(w))),
            "Robe": T(r=(2 * S(w * 2), 3 * S(w), 3 * S(w + 1))),
            "Head": T(r=(2 * S(w * 2 + 1), 0, 6 * S(w + 0.5))),
            "ArmL": T(r=(4 * S(w * 2), 0, 3 * S(w))), "ArmR": T(r=(-4 * S(w * 2 + 1), 0, -3 * S(w))),
            "Halo": T(r=(0, 360 * t, 0))}                                                                             # the ring of nails turns


exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f5_rework_moves.py"), encoding="utf-8").read())
POSES = {"Kilnback": idle_kiln, "Sparkwright": idle_tinker, "LadleKnight": idle_knight, "FurnaceLantern": idle_lantern,
         "Tongwalker": idle_tongs, "SmelterSaint": idle_saint}


def key_monster(name):
    nodes, rest = build_rig(name)
    for clip, (a, b) in CLIPS.items():
        n = b - a + 1
        for f in range(a, b + 1):
            t = (f - a) / n if clip in ("idle", "walk") else min(1.0, (f - a) / (n - 1) * 1.1)
            p = POSES[name](t) if clip == "idle" else MOVES[name](clip, t)
            for pn, node in nodes.items():
                l, r, sc_ = p.get(pn, ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
                node.location = rest[pn] + Vector(l)
                node.rotation_euler = [math.radians(v) for v in r]
                node.scale = sc_
                for path in ("location", "rotation_euler", "scale"):
                    node.keyframe_insert(path, frame=f)


# ------------------------------------------------------------------ small ambient effects (user 2026-12-09: floor 4+, every monster gets a little effect)
# (start, drift, size, material, phase, grow): each particle loops u = 0..1 along its drift, fading in and out (scale), tiny and sparse.
FXDEF = {
    "Kilnback": [((0.1, 0.15, 3.05), (0.15, 0.1, 0.9), 0.05, SLAG, 0.0, 0), ((0.1, 0.15, 3.05), (-0.1, 0.12, 0.8), 0.04, SLAG, 0.35, 0),
                 ((0.1, 0.15, 3.05), (0.05, -0.1, 1.0), 0.045, SLAG, 0.7, 0), ((0.0, -0.55, 1.15), (0.0, -0.25, 0.35), 0.045, SLAG, 0.2, 0),
                 ((0.0, -0.55, 1.2), (0.1, -0.2, 0.4), 0.035, SLAG, 0.65, 0)],
    "Sparkwright": [((0.0, -1.42, 1.38), (0.0, -0.5, 0.15), 0.035, SLAG, 0.0, 0), ((0.0, -1.42, 1.38), (0.12, -0.45, 0.25), 0.03, SLAG, 0.33, 0),
                    ((0.0, -1.42, 1.38), (-0.12, -0.5, 0.1), 0.03, BRASS, 0.66, 0)],
    "LadleKnight": [((0.85, -0.68, 2.72), (0.0, 0.0, -1.9), 0.05, SLAG, 0.0, 0), ((0.9, -0.68, 2.72), (0.0, 0.0, -1.7), 0.04, SLAG, 0.5, 0),
                    ((0.85, -0.68, 2.8), (0.05, 0.05, 0.6), 0.09, STEAM, 0.25, 1)],
    "FurnaceLantern": [((0.0, 0.0, 2.45), (0.2, 0.05, 0.9), 0.045, SLAG, 0.0, 0), ((0.0, 0.0, 2.45), (-0.2, 0.1, 0.8), 0.04, SLAG, 0.3, 0),
                       ((0.0, 0.0, 2.45), (0.0, -0.15, 1.0), 0.04, SLAG, 0.6, 0), ((0.0, 0.0, 0.8), (0.0, 0.0, -0.5), 0.04, SLAG, 0.45, 0)],
    "Tongwalker": [((0.0, -0.36, 2.6), (0.05, -0.2, 0.7), 0.04, SLAG, 0.0, 0), ((-0.15, -0.36, 2.55), (-0.05, -0.2, 0.6), 0.035, SLAG, 0.4, 0),
                   ((0.15, -0.36, 2.65), (0.1, -0.15, 0.7), 0.035, SLAG, 0.75, 0)],
    "SmelterSaint": [((0.0, -0.02, 2.7), (0.1, 0.0, 0.8), 0.04, SLAG, 0.0, 0), ((0.0, -0.02, 2.7), (-0.12, 0.05, 0.7), 0.035, SLAG, 0.5, 0),
                     ((0.62, -0.5, 2.05), (0.0, 0.0, 0.7), 0.04, SLAG, 0.25, 0), ((0.1, -0.33, 2.3), (0.0, -0.05, -1.3), 0.035, SLAG, 0.7, 0)],
}
FXPARTS = {}
for _n, _lst in FXDEF.items():
    CUR["root"] = sc.objects[_n]
    FXPARTS[_n] = []
    for _i, (_p, _v, _r, _m, _ph, _g) in enumerate(_lst):
        _pn = "Fx%d" % _i
        P(_pn)
        ball(_p, _r, _m, 1)
        RIGS[_n][_pn] = (_p, None)
        FXPARTS[_n].append((_pn, _v, _ph, _g))
CUR["root"] = None


def _fxadd(n, t, p):
    for pn, v, ph, g in FXPARTS[n]:
        u = (t + ph) % 1.0
        kk = S(math.pi * u)
        p[pn] = T(l=(v[0] * u, v[1] * u, v[2] * u), s=max(0.01, (0.4 + 1.4 * u) * kk if g else kk))
    return p


def _wrap(n, base):
    return lambda t: _fxadd(n, t, base(t))


for _n in list(POSES):
    POSES[_n] = _wrap(_n, POSES[_n])
    MOVES[_n] = (lambda n, base: (lambda clip, t: _fxadd(n, t, base(clip, t))))(_n, MOVES[_n])


CAM_ALL_NAME = CAM_ALL.name
for name in POSES:
    key_monster(name)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = CLIPS["idle"]
sc.frame_set(1)

# ------------------------------------------------------------------ cameras per monster + side panel
LABELS = {name: lab.title() for _, name, _x, _y, _yaw, lab, _s in LINE}
HEIGHT = {"Kilnback": 3.4, "Sparkwright": 2.4, "LadleKnight": 3.0, "FurnaceLantern": 3.2, "Tongwalker": 3.9, "SmelterSaint": 3.0}
for _, name, x, y, yaw, _l, _s in LINE:
    h = HEIGHT[name]
    cam = camera("STAGE_solo_" + name, (0, 0, 0), 1, 0, 45)
    a = math.radians(yaw - 52)
    fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    target = Vector((x, y, h * 0.46)) + fwd * 0.6
    cam.location = target + Vector((math.sin(a), -math.cos(a), 0.30)).normalized() * (5.0 + h * 1.9)
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def show(only):
    for o in sc.objects:
        if o.name.startswith("STAGE_solo_"):
            continue
        top = o
        while top.parent:
            top = top.parent
        owner = next((n for n in POSES if top.name == n or o.name.endswith("_" + n)), None)
        o.hide_set(bool(only and owner and owner != only))


class F5M_OT_play(bpy.types.Operator):
    bl_idname = "f5m.play"
    bl_label = "Play"
    who: bpy.props.StringProperty(default="")
    clip: bpy.props.StringProperty(default="idle")

    def execute(self, context):
        scene = bpy.data.scenes["F5Rework"]
        context.window.scene = scene
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        show(self.who)
        scene.camera = scene.objects["STAGE_solo_" + self.who if self.who else CAM_ALL_NAME]
        for area in context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        scene.frame_start, scene.frame_end = CLIPS[self.clip]
        scene.frame_set(CLIPS[self.clip][0])
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class F5M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 5 monsters"
    bl_idname = "F5M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F5 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        row = col.row(align=True)
        row.scale_y = 1.5
        op = row.operator("f5m.play", text="Idle - ALL", icon="PLAY")
        op.who, op.clip = "", "idle"
        for name in POSES:
            col.separator()
            col.label(text=LABELS[name])
            row = col.row(align=True)
            for clip, txt in (("idle", "Idle"), ("walk", "Walk"), ("attack", "Attack"), ("death", "Death")):
                op = row.operator("f5m.play", text=txt)
                op.who, op.clip = name, clip
        self.layout.label(text="Space = pause")


for old_name in ("F5M_PT_panel", "F5M_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (F5M_OT_play, F5M_PT_panel):
    bpy.utils.register_class(cls)

sc.camera = CAM_ALL
for window in bpy.context.window_manager.windows:
    for area in window.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.show_region_ui = True
            space.region_3d.view_perspective = "CAMERA"
            space.shading.type = "SOLID"
            space.shading.color_type = "MATERIAL"
            space.shading.light = "STUDIO"
            space.overlay.show_overlays = False

print("F5 anim ready")
