"""
Aetherspire Online - FLOOR 4 roster (v8 concepts: A Hoarstalker, B Rimeback, C Tuskmaw, D Rimecrane, E Drift Wyrm, F Gloomwing): IDLE preview
(user 2026-12-09: "ขอดู idle"). Builds the concepts (f4_rework_concepts_v8.py), gives every moving part a pivot and keys the idle (48 frames, loops).
Side panel N > "F4 Monsters": one Play button per monster. Preview only: no export, nothing goes in game.
Axes: front = -Y, +rx = nod forward.
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_concepts_v8.py"), encoding="utf-8").read())
sc = bpy.data.scenes["F4Rework8"]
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
    "A_Hoarstalker": {"Body": ((0, 0.5, 1.6), None), "Head": ((0, -0.25, 2.2), "Body"), "Jaw": ((0, -1.05, 2.5), "Head"), "Tail": ((0, 0.55, 1.3), "Body"),
                      **pair("Arm", 0.6, -0.12, 2.18, "Body"), **pair("Leg", 0.28, 0.48, 1.4, "Body")},
    "B_Rimeback": {"Body": ((0, 0, 0.8), None), "ClawL": ((-0.95, -0.65, 0.85), "Body"), "ClawR": ((0.95, -0.55, 0.85), "Body"),
                   **{f"Leg{i}{'L' if s < 0 else 'R'}": ((s * 0.95, (-0.35 + i * 0.5) * 0.8, 0.68), "Body") for i in range(3) for s in (-1, 1)}},
    "C_Tuskmaw": {"Body": ((0, 0.1, 1.0), None), "Head": ((0, -0.3, 2.5), "Body"), "Jaw": ((0, -0.5, 2.45), "Head"),
                  **pair("Arm", 1.0, 0.0, 2.3, "Body"), **pair("Leg", 0.46, 0.05, 1.1, None)},
    "D_Rimecrane": {"Body": ((0, 0.1, 1.6), None), "Head": ((0, -0.4, 1.95), "Body"), "Tail": ((0, 0.78, 1.55), "Body"),
                    **pair("Wing", 0.45, -0.05, 2.0, "Body"), **pair("Leg", 0.25, 0.25, 1.5, None)},
    "E_Driftwyrm": {"Body": ((0, 1.3, 0.6), None), "Head": ((0, -0.6, 1.3), "Body"), "Tail": ((0, 3.0, 0.1), "Body"), **pair("Arm", 0.5, -0.45, 1.25, "Body")},
    "F_Gloomwing": {"Body": ((0, 0, 1.5), None), "Head": ((0, -0.2, 2.6), "Body"), **pair("Wing", 0.22, 0.05, 2.3, "Body"), **pair("Leg", 0.1, -0.1, 1.95, "Body")},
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
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_moves_v8.py"), encoding="utf-8").read())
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

HEIGHT = {"A_Hoarstalker": 3.4, "B_Rimeback": 1.8, "C_Tuskmaw": 4.2, "D_Rimecrane": 3.4, "E_Driftwyrm": 2.4, "F_Gloomwing": 3.2}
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


class F4M_OT_play(bpy.types.Operator):
    bl_idname = "f4m.play"
    bl_label = "Play"
    who: bpy.props.StringProperty(default="")
    clip: bpy.props.StringProperty(default="idle")

    def execute(self, context):
        scene = bpy.data.scenes["F4Rework8"]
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


class F4M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 4 monsters (idle)"
    bl_idname = "F4M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F4 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        row = col.row(align=True)
        row.scale_y = 1.5
        row.operator("f4m.play", text="Idle - ALL", icon="PLAY").who = ""
        for name in POSES:
            col.separator()
            col.label(text=name.split("_")[0] + "  " + name.split("_")[1])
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
GIF = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v8", "idle_frames")
os.makedirs(GIF, exist_ok=True)
sc.render.resolution_x, sc.render.resolution_y = 1500, 900
for f in ([] if globals().get('SKIP_FRAMES') else range(1, 49, 4)):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(GIF, "f%02d.png" % f)
    bpy.ops.render.render(write_still=True, scene=sc.name)
sc.frame_set(1)
print("F4 v8 idle ready")
