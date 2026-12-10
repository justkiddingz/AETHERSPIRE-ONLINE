"""
Aetherspire Online - FLOOR 5 roster v3 (A Ashmole, B Cinderspine, C Basalt Ram, D Lavafin, E Slag Titan, F Crucible Wisp): IDLE preview
(user 2026-12-09: "ขอดู idle"). Builds the concepts (f5_rework_concepts_v3.py), gives every moving part a pivot and keys the idle (48 frames, loops).
Side panel N > "F5 Monsters": one Play button per monster. Preview only: no export, nothing goes in game.
Axes: front = -Y, +rx = nod forward.
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f5_rework_concepts_v3.py"), encoding="utf-8").read())
sc = bpy.data.scenes["F5Rework3"]
bpy.context.window.scene = sc
S = math.sin
FPS = 24
CLIP = (1, 48)


def T(l=(0, 0, 0), r=(0, 0, 0), s=1.0):
    return (l, r, (s, s, s) if isinstance(s, (int, float)) else s)


def sq(v):
    w = 1.0 / math.sqrt(max(1 + v, 0.2))
    return (w, w, 1 + v)


def pair(n, x, y, z, parent):
    return {n + "L": ((-x, y, z), parent), n + "R": ((x, y, z), parent)}


RIGS = {
    "A_Ashmole": {"Body": ((0, 0.4, 0.9), None), "Head": ((0, -0.4, 0.95), "Body"), "Jaw": ((0, -0.7, 0.6), "Head"), "Tail": ((0, 1.05, 0.72), "Body"),
                  **pair("Arm", 0.65, -0.1, 1.15, "Body"), **pair("Leg", 0.45, 0.85, 0.85, "Body")},
    "B_Cinderspine": {"Body": ((0, 0.1, 1.2), None), "Head": ((0, -0.3, 1.8), "Body"), "Tail": ((0, 0.6, 1.0), "Body"),
                      **pair("Arm", 0.3, -0.1, 1.7, "Body"), **pair("Leg", 0.22, 0.45, 1.05, "Body")},
    "C_Basaltram": {"Body": ((0, 0.3, 1.3), None), "Head": ((0, -0.55, 1.35), "Body"), "Tail": ((0, 1.0, 1.2), "Body"),
                    **pair("Leg0", 0.55, 0.75, 1.15, "Body"), **pair("Leg1", 0.55, -0.35, 1.15, "Body")},
    "D_Lavafin": {"Body": ((0, 0.8, 0.62), None), "Head": ((0, -0.75, 0.62), "Body"), "Tail": ((0, 2.45, 0.95), "Body"),
                  **pair("Leg0", 0.38, -0.25, 0.6, "Body"), **pair("Leg1", 0.38, 1.2, 0.6, "Body")},
    "E_Slagtitan": {"Body": ((0, 0, 1.75), None), "Head": ((0, -0.1, 3.3), "Body"), "ArmR": ((0.95, 0, 3.05), "Body"), "ArmL": ((-0.95, 0, 3.05), "Body"),
                    **pair("Leg", 0.42, 0, 1.55, None)},
    "F_Crucible": {"Body": ((0, 0, 2.7), None), "Head": ((0, 0, 3.0), "Body"), "Arm": ((0, 0, 2.3), "Body"), "Tail": ((0, 0, 2.3), "Body")},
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
    return nodes, {pn: n.location.copy() for pn, n in nodes.items()}


TAU = math.tau
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f5_rework_moves_v3.py"), encoding="utf-8").read())
POSES = IDLES
CLIPS = {"idle": (1, 48), "walk": (61, 84), "attack": (171, 230), "death": (321, 360)}
for name in POSES:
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
sc.frame_start, sc.frame_end = CLIP
sc.frame_set(1)

HEIGHT = {"A_Ashmole": 1.8, "B_Cinderspine": 3.0, "C_Basaltram": 2.6, "D_Lavafin": 3.0, "E_Slagtitan": 4.6, "F_Crucible": 4.4}
for fn, name, x, y, yaw, lab, sub in ROW:
    h = HEIGHT[name]
    cam = camera("STAGE_solo_" + name, (0, 0, 0), 1, 0, 45)
    a = math.radians(yaw - 52)
    fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    target = Vector((x, y, h * 0.46)) + fwd * 0.6
    cam.location = target + Vector((math.sin(a), -math.cos(a), 0.30)).normalized() * (5.0 + h * 2.2)
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
ALLCAM = next(o for o in sc.objects if o.type == "CAMERA" and o.name.startswith("cam_all"))
print("cams", [o.name for o in sc.objects if o.type == "CAMERA"])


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
        scene = bpy.data.scenes["F5Rework3"]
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


class F5M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 5 monsters (idle)"
    bl_idname = "F5M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F5 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        row = col.row(align=True)
        row.scale_y = 1.5
        row.operator("f5m.play", text="Idle - ALL", icon="PLAY").who = ""
        for name in POSES:
            col.separator()
            col.label(text=name.split("_")[0] + "  " + name.split("_")[1])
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

# preview GIF frames (every 4th frame) so the idle can be watched outside Blender
GIF = os.path.join(REPO, "Assets", "Blender", "Floor5Rework", "v3", "idle_frames")
os.makedirs(GIF, exist_ok=True)
sc.render.resolution_x, sc.render.resolution_y = 1500, 900
for f in ([] if globals().get('SKIP_FRAMES') else range(1, 49, 4)):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(GIF, "f%02d.png" % f)
    bpy.ops.render.render(write_still=True, scene=sc.name)
sc.frame_set(1)
print("F5 v3 idle ready")
