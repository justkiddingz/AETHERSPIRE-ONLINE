"""
Aetherspire Online - FLOOR 6 roster v5 (Cogfang, Rain Wraith, Belfry Crab, Skyray, Tempest Stag, Orrery Eye): IDLE preview
(user 2026-12-10 "ทำ idle"). Builds f6_rework_concepts_v5.py, pivots every moving part, keys a 48-frame looping idle.
Side panel N > "F6 Monsters": one Play button per monster. Preview only, nothing goes in game.
Axes: front = -Y, +rx = nod forward.
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f6_rework_concepts_v5.py"), encoding="utf-8").read())
sc = bpy.data.scenes["F6Rework5"]
bpy.context.window.scene = sc
S = math.sin
TAU = math.tau
FPS = 24


def T(l=(0, 0, 0), r=(0, 0, 0), s=1.0):
    return (l, r, (s, s, s) if isinstance(s, (int, float)) else s)


def sq(v):
    w = 1.0 / math.sqrt(max(1 + v, 0.2))
    return (w, w, 1 + v)


def pr(n, x, z, y=0.0):
    return {n + "L": ((-x, y, z), "Body"), n + "R": ((x, y, z), "Body")}


RIGS = {
    "A_Cogfang": {"Body": ((0, 0, 0.62), None), "Head": ((0, -0.45, 0.8), "Body"), **pr("Leg", 0.14, 0.52), "Tail": ((0, 0.34, 0.62), "Body")},
    "B_Wraith": {"Body": ((0, 0, 0.3), None), "Head": ((0, 0, 1.4), "Body"), **pr("Arm", 0.2, 1.22)},
    "C_Crab": {"Body": ((0, -0.1, 0.3), None), **pr("Arm", 0.42, 0.38, -0.26), **pr("Leg", 0.38, 0.32), "Shell": ((0, 0.3, 0.62), "Body")},
    "D_Skyray": {"Body": ((0, 0, 1.25), None), **pr("Wing", 0.3, 1.27, -0.18), "Tail": ((0, 0.46, 1.23), "Body")},
    "E_Stag": {"Body": ((0, 0, 0.95), None), "Head": ((0, -0.62, 1.55), "Body"), **pr("Leg", 0.17, 0.86), "Tail": ((0, 0.5, 1.0), "Body")},
    "F_Orrery": {"Body": ((0, 0, 0.3), None), "Eye": ((0, 0, 1.3), None), "Ring": ((0, 0, 1.3), "Eye"), "RingR": ((0, 0, 1.3), "Eye"),
                 "RingL": ((0, 0, 1.3), "Eye"), "Tent": ((0, 0, 1.0), "Eye")},
}


exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f6_rework_moves_v5.py"), encoding="utf-8").read())
CLIPS = {"idle": (1, 48), "walk": (61, 84), "attack": (171, 230), "death": (321, 360)}


def build_rig(name):
    root = next(o for o in sc.objects if o.parent is None and o.type == "EMPTY" and o.name.split(".")[0] == name)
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
    return nodes, {pn: n.location.copy() for pn, n in nodes.items()}


for name in IDLES:
    nodes, rest = build_rig(name)
    for clip, (fa, fb) in CLIPS.items():
        n = fb - fa + 1
        for f in range(fa, fb + 1):
            t = (f - fa) / n if clip in ("idle", "walk") else min(1.0, (f - fa) / (n - 1) * 1.1)
            p = IDLES[name](t) if clip == "idle" else MOVES[name](clip, t)
            for pn, node in nodes.items():
                l, r, s_ = p.get(pn, ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
                node.location = rest[pn] + Vector(l)
                node.rotation_euler = [math.radians(v) for v in r]
                node.scale = s_
                for path in ("location", "rotation_euler", "scale"):
                    node.keyframe_insert(path, frame=f)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 48
sc.frame_set(1)

HEIGHT = {"A_Cogfang": 1.2, "B_Wraith": 2.0, "C_Crab": 2.0, "D_Skyray": 2.0, "E_Stag": 2.2, "F_Orrery": 2.2}
for fn, name, x, y, yaw, lab, sub in LINE:
    h = HEIGHT[name]
    cam = camera("STAGE_solo_" + name, (0, 0, 0), 1, 0, 45)
    a = math.radians(yaw - 52)
    fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    target = Vector((x, y, h * 0.46)) + fwd * 0.6
    cam.location = target + Vector((math.sin(a), -math.cos(a), 0.30)).normalized() * (2.5 + h * 2.0)
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
ALLCAM = next(o for o in sc.objects if o.type == "CAMERA" and o.name.split(".")[0] == "STAGE_cam")


def show(only):
    for o in sc.objects:
        if o.name.startswith("STAGE_solo_"):
            continue
        top = o
        while top.parent:
            top = top.parent
        owner = next((n for n in IDLES if top.name.split(".")[0] == n or o.name.split(".")[0].endswith("_" + n)), None)
        o.hide_set(bool(only and owner and owner != only))


class F6M_OT_play(bpy.types.Operator):
    bl_idname = "f6m.play"
    bl_label = "Play"
    who: bpy.props.StringProperty(default="")
    clip: bpy.props.StringProperty(default="idle")

    def execute(self, context):
        scene = bpy.data.scenes["F6Rework5"]
        context.window.scene = scene
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        show(self.who)
        scene.camera = scene.objects["STAGE_solo_" + self.who] if self.who else ALLCAM
        for area in context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        scene.frame_start, scene.frame_end = CLIPS[self.clip]
        scene.frame_set(CLIPS[self.clip][0])
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class F6M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 6 monsters"
    bl_idname = "F6M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F6 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        row = col.row(align=True)
        row.scale_y = 1.5
        row.operator("f6m.play", text="Idle - ALL", icon="PLAY").who = ""
        for name in IDLES:
            col.separator()
            col.label(text=name.split("_")[0] + "  " + name.split("_")[1])
            row = col.row(align=True)
            for clip, txt in (("idle", "Idle"), ("walk", "Walk"), ("attack", "Attack"), ("death", "Death")):
                op = row.operator("f6m.play", text=txt)
                op.who, op.clip = name, clip
        self.layout.label(text="Space = pause")


for old_name in ("F6M_PT_panel", "F6M_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (F6M_OT_play, F6M_PT_panel):
    bpy.utils.register_class(cls)
sc.camera = ALLCAM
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

GIF = os.path.join(REPO, "Assets", "Blender", "Floor6Rework", "v5", "idle_frames")
os.makedirs(GIF, exist_ok=True)
if not globals().get("SKIP_FRAMES"):
    sc.render.resolution_x, sc.render.resolution_y = 2400, 800
    sc.camera = bpy.data.objects.get("L6") or ALLCAM
    for tag, frames in (("idle", (1, 25)), ("walk", (65, 77)), ("attack", (171, 190, 199, 215)), ("death", (330, 345, 360))):
      for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(GIF, "%s_%03d.png" % (tag, f))
        bpy.ops.render.render(write_still=True, scene=sc.name)
    sc.camera = ALLCAM
sc.frame_set(1)
print("F6 v5 idle ready")
