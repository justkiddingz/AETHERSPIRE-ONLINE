"""
Aetherspire Online - FLOOR 4 MONSTERS (Frostveil Peaks): IDLE preview of the v2 concepts (user 2026-12-09: "ไหนขอดู idle").
Builds the concepts (f4_rework_concepts_v2.py), gives every moving part a pivot and keys the idle on the timeline (48 frames, loops).
Side panel: N > "F4 Monsters" - one Play button per monster. Preview only: no export, nothing goes in game yet.
Axes: front = -Y. +rx = lean / nod forward. Walk / attacks come after the idle is approved.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f3_rework_anim.py", encoding="utf-8").read())
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_concepts_v2.py"), encoding="utf-8").read())

sc = bpy.data.scenes["F4Rework"]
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


# ------------------------------------------------------------------ rigs : part -> (pivot, parent part)
RIGS = {
    "Yetling": {"Legs": ((0, 0, 0.9), None), "Body": ((0, 0.05, 0.9), None), "Head": ((0, -0.02, 1.52), "Body"),
                "ArmL": ((-0.26, 0, 1.45), "Body"), "ArmR": ((0.26, 0, 1.45), "Body"), "Chain": ((0.5, -0.3, 0.7), "Body")},
    "Frostquill": {"Bar": ((0, 0, 3.0), None), "Strings": ((0, 0, 3.0), None), "Body": ((0, 0, 1.5), None), "Head": ((0, 0, 1.9), "Body"),
                   "ArmL": ((-0.28, 0, 1.72), "Body"), "ArmR": ((0.28, 0, 1.72), "Body"), "LegL": ((-0.12, 0, 1.1), "Body"),
                   "LegR": ((0.12, 0, 1.1), "Body"), "Needles": ((0, -0.2, 1.4), None)},
    "RimeElk": {"Wheels": ((0, 0, 0.55), None), "Cart": ((0, 0.05, 0.7), None), "Ram": ((0, 0.3, 1.25), "Cart"),
                "Rider": ((0, 0.9, 1.5), "Cart"), "Banner": ((0, 1.25, 1.3), "Cart")},
    "RimeWraith": {"Legs": ((0, 0, 0.62), None), "Frame": ((0, 0, 0.62), None), "Glass": ((0, 0, 1.55), "Frame"),
                   "Hands": ((0, -0.05, 1.3), "Frame"), "Snowball": ((0, -0.95, 1.45), "Frame")},
    "Shardback": {"Wheel": ((0, 0, 0.0), None), "Body": ((0, 0, 1.6), "Wheel"), "Chains": ((0, 0, 1.1), "Wheel")},
    "GlacierBrute": {"Legs": ((0, 0.1, 1.7), None), "Body": ((0, 0.25, 1.8), None), "Creel": ((0, 0.82, 2.3), "Body"),
                     "Head": ((0, -0.1, 3.3), "Body"), "ArmL": ((-0.5, 0.1, 2.9), "Body"), "ArmR": ((0.5, 0.1, 2.9), "Body"),
                     "Sling": ((0.9, -0.2, 3.7), "ArmR")},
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
def step(x, n=6):
    """puppet-like: hold, then snap (quantised)"""
    return math.floor(x * n + 0.5) / n


def idle_bellringer(t):
    w = t * TAU
    return {"Body": T(r=(2 * S(w * 2), 0, 3 * S(w)), s=sq(0.012 * S(w * 2))),
            "Head": T(r=(7 * S(w + 0.6), 0, 9 * S(w))),                                          # the bell tolls slowly side to side
            "ArmL": T(r=(6 * S(w + 1), 0, 3 * S(w))), "ArmR": T(r=(-4 * S(w + 2), 0, -3 * S(w))),
            "Chain": T(r=(3 * S(w + 2), 2 * S(w), 0)),
            "Legs": T(r=(0, 0, 1.5 * S(w)))}


def idle_marionette(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.03 * S(w * 2)), r=(2 * S(w * 2), 0, 6 * S(step(t, 8) * TAU))),
            "Head": T(r=(10 * S(step(t * 3, 6) * TAU / 3 + 1), 0, 22 * S(step(t, 12) * TAU))),                # jerky puppet head
            "ArmL": T(r=(8 * S(w * 2 + 1), 0, -10 * S(w * 2))), "ArmR": T(r=(8 * S(w * 2), 0, 10 * S(w * 2 + 1))),
            "Needles": T(r=(0, 0, 360 * t)),
            "LegL": T(r=(10 * S(w * 2), 0, 3 * S(w))), "LegR": T(r=(10 * S(w * 2 + 1.4), 0, 3 * S(w)))}      # legs dangle


def idle_ram(t):
    w = t * TAU
    return {"Cart": T(r=(0.8 * S(w * 2), 0.8 * S(w), 0), l=(0, 0, 0.012 * S(w * 4))),
            "Ram": T(r=(2.5 * S(w * 2 + 1), 0, 1.2 * S(w))),                                     # beam swings on its chains
            "Rider": T(r=(2 * S(w * 2), 0, 6 * S(w + 0.5)), s=sq(0.01 * S(w * 2))),
            "Banner": T(r=(6 * S(w * 2 + 1), 5 * S(w * 3), 8 * S(w + 2)))}


def idle_mirror(t):
    w = t * TAU
    return {"Frame": T(r=(1.5 * S(w * 2), 3 * S(w), 0), l=(0, 0, 0.01 * S(w * 4))),
            "Glass": T(s=(1, 1 + 0.01 * S(w * 3), 1 + 0.015 * S(w * 2))),
            "Hands": T(l=(0, -0.04 * S(w * 2), 0.04 * S(w * 2 + 1)), r=(4 * S(w * 2), 0, 3 * S(w))),
            "Snowball": T(l=(0, 0, 0.06 * S(w * 2 + 1)), s=1 + 0.05 * S(w * 4))}


def idle_wheel(t):
    w = t * TAU
    return {"Wheel": T(r=(1.5 * S(w * 2), 0, 2.5 * S(w))),                                        # creaks on its rim
            "Body": T(r=(5 * S(w + 0.5), 0, 4 * S(w * 2))),                                      # the bound knight slumps and stirs
            "Chains": T(r=(3 * S(w * 2 + 1), 0, 5 * S(w + 1)))}


def idle_fisher(t):
    w = t * TAU
    return {"Legs": T(r=(0, 0, 0.8 * S(w))),
            "Body": T(r=(2 * S(w * 2), 0, 3 * S(w)), s=sq(0.012 * S(w * 2))),
            "Creel": T(r=(2 * S(w * 2 + 1), 0, 2 * S(w))),
            "Head": T(r=(3 * S(w * 2 + 1), 0, 14 * S(w + 0.3))),                                 # slow scan of the ice
            "ArmL": T(r=(1.0 * S(w * 2), 0, 0.8 * S(w))),
            "ArmR": T(r=(-5 * S(w * 2), 0, -3 * S(w))),
            "Sling": T(r=(6 * S(w * 2 + 1), 4 * S(w * 2), 8 * S(w)))}


exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_moves.py"), encoding="utf-8").read())
POSES = {"Yetling": idle_bellringer, "Frostquill": idle_marionette, "RimeElk": idle_ram, "RimeWraith": idle_mirror,
         "Shardback": idle_wheel, "GlacierBrute": idle_fisher}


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


CAM_ALL_NAME = CAM_ALL.name
for name in POSES:
    key_monster(name)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = CLIPS["idle"]
sc.frame_set(1)

# ------------------------------------------------------------------ cameras per monster + side panel
LABELS = {name: lab.title() for _, name, _x, _y, _yaw, lab, _s in LINE}
HEIGHT = {"Yetling": 2.4, "Frostquill": 3.3, "RimeElk": 3.4, "RimeWraith": 2.8, "Shardback": 2.5, "GlacierBrute": 4.6}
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


class F4M_OT_play(bpy.types.Operator):
    bl_idname = "f4m.play"
    bl_label = "Play"
    who: bpy.props.StringProperty(default="")
    clip: bpy.props.StringProperty(default="idle")

    def execute(self, context):
        scene = bpy.data.scenes["F4Rework"]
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


class F4M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 4 monsters"
    bl_idname = "F4M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F4 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        row = col.row(align=True)
        row.scale_y = 1.5
        op = row.operator("f4m.play", text="Idle - ALL", icon="PLAY")
        op.who, op.clip = "", "idle"
        for name in POSES:
            col.separator()
            col.label(text=LABELS[name])
            row = col.row(align=True)
            for clip, txt in (("idle", "Idle"), ("walk", "Walk"), ("attack", "Attack"), ("death", "Death")):
                op = row.operator("f4m.play", text=txt)
                op.who, op.clip = name, clip
        self.layout.label(text="Space = pause")


for old_name in ("F4M_PT_panel", "F4M_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (F4M_OT_play, F4M_PT_panel):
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

print("F4 anim ready")
