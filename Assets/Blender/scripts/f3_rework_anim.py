"""
Aetherspire Online - FLOOR 3 MONSTERS (Sunscar Dunes): IDLE preview of the concepts (user 2026-12-09: "ดูดีนะลองทำ idle หน่อย").
Builds the concepts (f3_rework_concepts.py), gives every moving part a pivot and keys the idle on the timeline (48 frames, loops).
Side panel: N > "F3 Monsters" - one Play button per monster. Preview only: no export, nothing goes in game yet.
Axes: front = -Y. +rx = lean / nod forward. Walk / attacks come after the idle is approved.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f3_rework_anim.py", encoding="utf-8").read())
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f3_rework_concepts.py"), encoding="utf-8").read())

sc = bpy.data.scenes["F3Rework"]
bpy.context.window.scene = sc
S, C = math.sin, math.cos
FPS = 24
CLIPS = {"idle": (1, 48), "walk": (61, 84), "attack": (171, 230), "attack2": (241, 300)}
ZERO = 0.001


def T(l=(0, 0, 0), r=(0, 0, 0), s=1.0):
    return (l, r, (s, s, s) if isinstance(s, (int, float)) else s)


def sq(v):
    w = 1.0 / math.sqrt(max(1 + v, 0.2))
    return (w, w, 1 + v)


def pair(name, x, y, z, parent):
    return {name + "L": ((-x, y, z), parent), name + "R": ((x, y, z), parent)}


# ------------------------------------------------------------------ rigs : part -> (pivot, parent part)
RIGS = {
    "DuneScuttler": {"Body": ((0, 0.1, 0.60), None), "Head": ((0, -0.52, 1.10), "Body"), **pair("Claw", 0.30, -0.45, 0.78, "Body"),
                     **pair("Legs", 0.46, 0.22, 0.58, None)},
    "SandJerboa": {"Body": ((0, 0, 0.60), None), "Head": ((0, -0.04, 1.10), "Body"), "ArmL": ((-0.2, 0, 0.92), "Body"),
                   "ArmR": ((0.2, 0, 0.92), "Body"), **pair("Leg", 0.12, 0, 0.55, None), "Shards": ((0, 0, 0.9), None)},
    "Pricklet": {"Body": ((0, 0, 0.5), None), "Poncho": ((0, 0, 1.34), "Body"), "Head": ((0, 0, 1.50), "Body"),
                 **pair("Arm", 0.36, 0, 1.18, "Body"), **pair("Legs", 0.18, 0, 0.55, None), "Staff": ((0.74, -0.46, 1.0), None),
                 "Needles": ((0, 0, 1.3), None)},
    "SunscaleLizard": {**pair("Leg", 0.22, 0, 1.0, None), "Body": ((0, 0.1, 1.0), None), "Tail": ((0, 0.18, 1.0), "Body"),
                       "Head": ((0, -0.05, 2.0), "Body"), **pair("Arm", 0.46, 0, 1.78, "Body"), "Staff": ((-0.72, -0.4, 1.5), None),
                       "Orb": ((0.62, -0.46, 1.5), "Body")},
    "DustJackal": {**pair("Leg", 0.2, 0, 1.0, None), "Body": ((0, 0.05, 1.0), None), "Head": ((0, -0.02, 1.9), "Body"),
                   "ArmR": ((0.36, 0, 1.7), "Body"), "ArmL": ((-0.36, 0, 1.7), "Body"), "Tail": ((0, 0.2, 1.0), "Body")},
    "ScorchScorpion": {"Body": ((0, 0.05, 0.4), None), "Brazier": ((0, 0.1, 0.7), "Body"), "Head": ((0, -0.72, 0.46), "Body"),
                       **pair("Claw", 0.36, -0.66, 0.42, "Body"), **pair("Legs", 0.42, 0.1, 0.38, "Body"), "Tail": ((0, 0.55, 0.48), "Body")},
    "SandstoneSentinel": {**pair("Leg", 0.36, 0, 1.1, None), "Body": ((0, 0, 1.15), None), "Torso": ((0, 0, 1.5), "Body"),
                          **pair("Shoulder", 0.78, 0, 2.3, "Torso"), **pair("Arm", 0.94, 0, 2.0, "Torso"),
                          "Head": ((0, 0, 2.4), "Torso"), "Float": ((0, 0, 1.8), None), "Halo": ((0, 0.42, 2.8), "Head")},
    "MirageDjinn": {"Body": ((0, 0, 0.9), None), "Smoke": ((0, 0, 0.65), "Body"), "Torso": ((0, 0, 1.5), "Body"),
                    "Head": ((0, 0, 2.2), "Torso"), **pair("Arm", 0.82, -0.18, 1.7, "Torso"), "Ground": ((0, 0, 0.03), None)},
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
def idle_scuttler(t):
    w = t * TAU
    p = {"Body": T(s=sq(0.02 * S(w * 2))),
         "Head": T(r=(2 * S(w * 2), 0, 14 * S(w))),                                              # the hermit peers left / right
         "ClawL": T(r=(4 * S(w * 2), 0, 10 * S(w * 2))), "ClawR": T(r=(4 * S(w * 2 + 2), 0, -10 * S(w * 2 + 1)))}
    for n, ph in (("L", 0), ("R", 1.6)):
        p["Legs" + n] = T(r=(0, 0, 5 * S(w * 2 + ph)), l=(0, 0, 0.012 * S(w * 4 + ph)))
    return p


def idle_jerboa(t):
    w = t * TAU
    bob = abs(S(w * 2))
    p = {"Move": T(l=(0, 0, 0.05 * bob)),
         "Body": T(r=(3 * S(w * 2), 0, 3 * S(w)), s=sq(-0.03 * bob)),
         "Head": T(r=(4 * S(w * 2 + 1), 0, 16 * S(w))),                                          # twitchy look-around
         "ArmL": T(r=(8 * S(w * 2), 0, 0)), "ArmR": T(r=(14 * S(w * 2 + 1.2), 0, 8 * S(w))),     # dagger flourish
         "Shards": T(r=(0, 0, 360 * t))}
    for n, ph in (("L", 0), ("R", 0.5)):
        p["Leg" + n] = T(r=(6 * S(w * 2 + ph), 0, 0))
    return p


def idle_pricklet(t):
    w = t * TAU
    return {"Body": T(r=(1.5 * S(w * 2), 2 * S(w), 0), s=sq(0.015 * S(w * 2))),
            "Poncho": T(r=(5 * S(w * 2 + 1), 3 * S(w), 0)),
            "Head": T(r=(2 * S(w * 2), 0, 8 * S(w + 1))),
            "ArmL": T(r=(4 * S(w * 2), 0, 3 * S(w))), "ArmR": T(r=(-5 * S(w * 2 + 1), 0, -3 * S(w))),
            "Staff": T(r=(2 * S(w), 3 * S(w * 2), 0), l=(0, 0, 0.02 * S(w * 2))),
            "Needles": T(r=(0, 0, 360 * t), l=(0, 0, 0.05 * S(w * 2)))}


def idle_lizard(t):
    w = t * TAU
    return {"Body": T(r=(1.5 * S(w * 2), 0, 2 * S(w)), s=sq(0.012 * S(w * 2))),
            "Head": T(r=(4 * S(w * 2 + 1), 0, 10 * S(w))),
            "Tail": T(r=(0, 0, 14 * S(w + 0.6)), l=(0, 0, 0)),
            "ArmL": T(r=(3 * S(w * 2), 0, 2 * S(w))), "ArmR": T(r=(-5 * S(w * 2 + 1), 0, -4 * S(w))),
            "Staff": T(r=(2 * S(w), 0, 2 * S(w * 2))),
            "Orb": T(l=(0, 0, 0.07 * S(w * 2)), s=1 + 0.12 * S(w * 4)),
            "LegL": T(r=(2 * S(w * 2), 0, 0)), "LegR": T(r=(-2 * S(w * 2), 0, 0))}


def idle_jackal(t):
    w = t * TAU
    return {"Body": T(r=(2 * S(w * 2), 0, 3 * S(w)), s=sq(0.015 * S(w * 2))),
            "Head": T(r=(3 * S(w * 2 + 1), 0, 12 * S(w + 0.4))),                                 # sniffs the air
            "ArmR": T(r=(10 * S(w * 2), 0, 6 * S(w))),                                           # restless blade
            "ArmL": T(r=(3 * S(w * 2 + 2), 0, 0)),
            "Tail": T(r=(0, 0, 18 * S(w * 2))),
            "LegL": T(r=(3 * S(w * 2), 0, 0)), "LegR": T(r=(-3 * S(w * 2), 0, 0))}


def idle_scorpion(t):
    w = t * TAU
    p = {"Body": T(r=(1 * S(w * 2), 0, 2 * S(w)), s=sq(0.012 * S(w * 2))),
         "Brazier": T(s=1 + 0.03 * S(w * 4), r=(0, 0, 3 * S(w))),
         "Head": T(r=(2 * S(w * 2), 0, 6 * S(w))),
         "ClawL": T(r=(3 * S(w * 2), 0, 8 * S(w * 2 + 1))), "ClawR": T(r=(3 * S(w * 2 + 1), 0, -8 * S(w * 2))),
         "Tail": T(r=(7 * S(w + 0.4), 0, 5 * S(w * 2)))}
    for n, ph in (("L", 0), ("R", 2.4)):
        p["Legs" + n] = T(r=(0, 0, 4 * S(w * 4 + ph)))
    return p


def idle_sentinel(t):
    w = t * TAU
    return {"Body": T(s=sq(0.012 * S(w * 2))),
            "Torso": T(r=(1.5 * S(w * 2), 0, 2.5 * S(w))),
            "Head": T(r=(2 * S(w * 2 + 1), 0, 9 * S(w + 0.8))),                                  # slow turning of the mask
            "ArmL": T(l=(0, 0, 0.04 * S(w * 2)), r=(2 * S(w * 2), 0, 1.5 * S(w))),               # floating forearms bob
            "ArmR": T(l=(0, 0, 0.04 * S(w * 2 + 1.5)), r=(-2 * S(w * 2), 0, -1.5 * S(w))),
            "Float": T(r=(0, 0, 360 * t), l=(0, 0, 0.05 * S(w * 2))),                            # orbiting fragments
            "Halo": T(r=(0, 6 * S(w), 5 * S(w * 2)), s=1 + 0.02 * S(w * 2))}


def idle_djinn(t):
    w = t * TAU
    return {"Body": T(),
            "Smoke": T(r=(0, 0, 360 * t)),
            "Torso": T(l=(0, 0, 0.06 * S(w)), r=(3 * S(w * 2), 0, 5 * S(w))),
            "Head": T(r=(3 * S(w * 2 + 1), 0, 8 * S(w + 1))),
            "ArmL": T(l=(0, 0.02 * S(w * 2), 0.07 * S(w * 2)), r=(5 * S(w * 2), 0, 4 * S(w))),
            "ArmR": T(l=(0, 0.02 * S(w * 2 + 1.5), 0.07 * S(w * 2 + 1.5)), r=(-5 * S(w * 2), 0, -4 * S(w))),
            "Ground": T(r=(0, 0, -360 * t))}


exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f3_rework_moves.py"), encoding="utf-8").read())
POSES = {"DuneScuttler": idle_scuttler, "SandJerboa": idle_jerboa, "Pricklet": idle_pricklet, "SunscaleLizard": idle_lizard,
         "DustJackal": idle_jackal, "ScorchScorpion": idle_scorpion, "SandstoneSentinel": idle_sentinel, "MirageDjinn": idle_djinn}


def key_monster(name):
    nodes, rest = build_rig(name)
    has2 = HEAVY.get(name, ("",))[0] == "attack2"
    for clip, (a, b) in CLIPS.items():
        n = b - a + 1
        use = clip if clip != "attack2" or has2 else "attack"
        for f in range(a, b + 1):
            if clip in ("idle", "walk"):
                t = (f - a) / n
            else:
                t = min(1.0, (f - a) / (n - 1) * 1.1)      # a short rest on the last pose
            p = POSES[name](t) if clip == "idle" else MOVES[name](use, t)
            for pn, node in nodes.items():
                l, r, sc_ = p.get(pn, ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
                node.location = rest[pn] + Vector(l)
                node.rotation_euler = [math.radians(v) for v in r]
                node.scale = sc_
                for path in ("location", "rotation_euler", "scale"):
                    node.keyframe_insert(path, frame=f)


CAM_ALL_NAME = CAM_ALL.name
for name in POSES:
    key_monster(name)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = CLIPS["idle"]
sc.frame_set(1)

# ------------------------------------------------------------------ cameras per monster + side panel
LABELS = {name: lab.title() for _, name, _x, _y, _yaw, lab, _s in LINE}
HEIGHT = {"DuneScuttler": 1.9, "SandJerboa": 1.8, "Pricklet": 2.5, "SunscaleLizard": 2.8, "DustJackal": 2.5,
          "ScorchScorpion": 1.9, "SandstoneSentinel": 3.4, "MirageDjinn": 3.0}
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


class F3M_OT_play(bpy.types.Operator):
    bl_idname = "f3m.play"
    bl_label = "Play"
    who: bpy.props.StringProperty(default="")
    clip: bpy.props.StringProperty(default="idle")

    def execute(self, context):
        scene = bpy.data.scenes["F3Rework"]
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


class F3M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 3 monsters"
    bl_idname = "F3M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F3 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        row = col.row(align=True)
        row.scale_y = 1.5
        op = row.operator("f3m.play", text="Idle - ALL", icon="PLAY")
        op.who, op.clip = "", "idle"
        for name in POSES:
            col.separator()
            col.label(text=LABELS[name])
            row = col.row(align=True)
            for clip, txt in (("idle", "Idle"), ("walk", "Walk"), ("attack", "Attack"), ("attack2", "Attack 2")):
                if clip == "attack2" and HEAVY.get(name, ("",))[0] != "attack2":
                    continue
                op = row.operator("f3m.play", text=txt)
                op.who, op.clip = name, clip
        self.layout.label(text="Space = pause")


for old_name in ("F3M_PT_panel", "F3M_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (F3M_OT_play, F3M_PT_panel):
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

print("F3 anim ready")
