"""
Aetherspire Online - FLOOR 7 roster v6 (Dawnblade, Skyarcher, Bulwark Seraph, Choirmage, Fourfold Duelist, Veil Warden): IDLE preview
(user 2026-12-10 "ลองทำ idle หน่อย"). Builds f7_rework_concepts_v6.py, pivots every moving part, keys a 48-frame looping idle.
Side panel N > "F7 Monsters": one Play button per monster. Preview only, nothing goes in game.
Axes: front = -Y, +rx = nod forward.
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f7_rework_concepts_v6.py"), encoding="utf-8").read())
sc = bpy.data.scenes["F7Rework6"]
bpy.context.window.scene = sc
S = math.sin
TAU = math.tau
FPS = 24


def T(l=(0, 0, 0), r=(0, 0, 0), s=1.0):
    return (l, r, (s, s, s) if isinstance(s, (int, float)) else s)


def sq(v):
    w = 1.0 / math.sqrt(max(1 + v, 0.2))
    return (w, w, 1 + v)


def wings(w, amp, ph=0.0):
    return {"WingL": T(r=(0, -amp * S(w + ph), 3 * S(w + 1))), "WingR": T(r=(0, amp * S(w + ph), -3 * S(w + 1)))}


RIGS = {
    "A_Dawnblade": {"Body": ((0, 0, 1.2), None), "Head": ((0, 0, 2.7), "Body"), "ArmL": ((-0.72, 0, 2.2), "Body"), "ArmR": ((0.72, 0, 2.2), "Body"),
                    "LegL": ((-0.26, 0, 1.2), "Body"), "LegR": ((0.26, 0, 1.2), "Body"), "WingL": ((-0.5, 0.42, 2.2), "Body"), "WingR": ((0.5, 0.42, 2.2), "Body")},
    "B_Skyarcher": {"Body": ((0, 0, 1.15), None), "Head": ((0, 0, 2.4), "Body"), "ArmL": ((-0.55, 0, 2.05), "Body"), "ArmR": ((0.55, 0, 2.05), "Body"),
                    "LegL": ((-0.2, 0, 1.15), "Body"), "LegR": ((0.2, 0, 1.15), "Body"), "WingL": ((-0.3, 0.38, 2.1), "Body"), "WingR": ((0.3, 0.38, 2.1), "Body")},
    "C_Bulwark": {"Body": ((0, 0, 1.0), None), "Head": ((0, 0, 2.6), "Body"), "ArmL": ((-0.98, 0, 2.15), "Body"), "ArmR": ((0.98, 0, 2.15), "Body"),
                  "LegL": ((-0.34, 0, 1.0), "Body"), "LegR": ((0.34, 0, 1.0), "Body"), "WingL": ((-0.5, 0.45, 2.2), "Body"), "WingR": ((0.5, 0.45, 2.2), "Body")},
    "D_Choirmage": {"Body": ((0, 0, 0.1), None), "Head": ((0, 0, 2.55), "Body"), "ArmL": ((-0.62, 0, 2.2), "Body"), "ArmR": ((0.62, 0, 2.2), "Body"),
                    "Tail": ((0, 0, 1.7), None)},
    "E_Duelist": {"Body": ((0, 0.1, 1.5), None), "Head": ((0, 0, 3.0), "Body"), "ArmL": ((-0.66, 0, 2.6), "Body"), "ArmR": ((0.66, 0, 2.6), "Body"),
                  "LegL": ((-0.3, 0.1, 1.5), "Body"), "LegR": ((0.3, 0.1, 1.5), "Body"), "WingL": ((-0.3, 0.35, 2.5), "Body"), "WingR": ((0.3, 0.35, 2.5), "Body")},
    "F_Veilwarden": {"Body": ((0, 0, 1.9), None), "Head": ((0, 0, 3.55), "Body"), "ArmL": ((-0.55, 0, 3.2), "Body"), "ArmR": ((0.55, 0, 3.2), "Body"),
                     "LegL": ((-0.2, 0, 1.9), "Body"), "LegR": ((0.2, 0, 1.9), "Body"), "Tail": ((0, 0.7, 3.5), "Body")},
}


def idle_A(t):
    w = t * TAU
    d = {"Body": T(l=(0, 0, 0.03 * S(w * 2)), r=(1.5 * S(w * 2), 0, 2 * S(w)), s=sq(0.015 * S(w * 2))),
         "Head": T(r=(3 * S(w * 2 + 0.6), 0, 10 * S(w + 0.4))),
         "ArmR": T(r=(2 * S(w * 2 + 1), 0, 3 * S(w * 2))), "ArmL": T(r=(-2 * S(w * 2 + 1), 0, -2 * S(w))),
         "LegL": T(r=(1.5 * S(w * 2), 0, 0)), "LegR": T(r=(-1.5 * S(w * 2), 0, 0))}
    d.update(wings(w * 2, 7))
    return d


def idle_B(t):
    w = t * TAU
    d = {"Body": T(l=(0, 0, 0.025 * S(w * 2)), r=(1.5 * S(w * 2), 0, 3 * S(w)), s=sq(0.012 * S(w * 2))),
         "Head": T(r=(2 * S(w * 2), 0, 14 * S(w + 0.2))),
         "ArmL": T(r=(2.5 * S(w * 2 + 1), 0, 2 * S(w))), "ArmR": T(r=(3 * S(w * 2 + 3), 0, -2 * S(w))),
         "LegL": T(r=(1 * S(w * 2), 0, 0)), "LegR": T(r=(-1 * S(w * 2), 0, 0))}
    d.update(wings(w * 3, 9, 1))
    return d


def idle_C(t):
    w = t * TAU
    d = {"Body": T(l=(0, 0, 0.03 * S(w * 2)), r=(1.5 * S(w * 2), 0, 2 * S(w)), s=sq(0.02 * S(w * 2))),
         "Head": T(r=(2 * S(w * 2), 0, 8 * S(w))),
         "ArmL": T(r=(2 * S(w * 2 + 1), 0, 2 * S(w * 2))), "ArmR": T(r=(3 * S(w * 2 + 2), 0, -2 * S(w * 2))),
         "LegL": T(r=(0, 0, 0)), "LegR": T(r=(0, 0, 0))}
    d.update(wings(w * 2, 4))
    return d


def idle_D(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.1 + 0.07 * S(w)), r=(1 * S(w * 2), 0, 3 * S(w))),
            "Head": T(r=(3 * S(w * 2 + 0.7), 0, 12 * S(w + 0.9))),
            "ArmL": T(r=(4 * S(w * 2), 0, 3 * S(w))), "ArmR": T(r=(3 * S(w * 2 + 2), 0, -3 * S(w))),
            "Tail": T(l=(0, 0, 0.12 * S(w)), r=(0, 0, 40 * S(w * 0.0 + 0) + t * 360))}


def idle_E(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.05 * S(w * 2)), r=(2 * S(w * 2), 0, 5 * S(w)), s=sq(0.02 * S(w * 2))),
            "Head": T(r=(3 * S(w * 2 + 0.5), 0, 12 * S(w + 0.8))),
            "ArmL": T(r=(5 * S(w * 2), 0, -9 * S(w * 2 + 0.5))), "ArmR": T(r=(5 * S(w * 2 + 1.6), 0, 9 * S(w * 2 + 0.5 + 3.1))),
            "LegL": T(r=(2 * S(w * 2), 0, 0)), "LegR": T(r=(-2 * S(w * 2), 0, 0)),
            **wings(w * 2, 6, 2)}


def idle_F(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.03 * S(w * 2)), r=(1 * S(w * 2), 0, 2 * S(w)), s=sq(0.01 * S(w * 2))),
            "Head": T(r=(2 * S(w * 2), 0, 12 * S(w + 0.3))),
            "ArmL": T(r=(2 * S(w * 2), 0, 2 * S(w))), "ArmR": T(r=(2 * S(w * 2 + 2), 0, -2 * S(w))),
            "Tail": T(l=(0, 0, 0.1 * S(w)), r=(0, 0, 4 * S(w * 2)))}


IDLES = {"A_Dawnblade": idle_A, "B_Skyarcher": idle_B, "C_Bulwark": idle_C, "D_Choirmage": idle_D, "E_Duelist": idle_E, "F_Veilwarden": idle_F}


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
    for f in range(1, 49):
        p = IDLES[name]((f - 1) / 48)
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

HEIGHT = {"A_Dawnblade": 3.4, "B_Skyarcher": 3.4, "C_Bulwark": 3.2, "D_Choirmage": 3.6, "E_Duelist": 4.2, "F_Veilwarden": 5.2}
for fn, name, x, y, yaw, lab, sub in ROW:
    h = HEIGHT[name]
    cam = camera("STAGE_solo_" + name, (0, 0, 0), 1, 0, 45)
    a = math.radians(yaw - 52)
    fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    target = Vector((x, y, h * 0.46)) + fwd * 0.6
    cam.location = target + Vector((math.sin(a), -math.cos(a), 0.30)).normalized() * (5.0 + h * 2.2)
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
ALLCAM = next(o for o in sc.objects if o.type == "CAMERA" and o.name.startswith("cam_all"))


def show(only):
    for o in sc.objects:
        if o.name.startswith("STAGE_solo_"):
            continue
        top = o
        while top.parent:
            top = top.parent
        owner = next((n for n in IDLES if top.name.split(".")[0] == n or o.name.split(".")[0].endswith("_" + n)), None)
        o.hide_set(bool(only and owner and owner != only))


class F7M_OT_play(bpy.types.Operator):
    bl_idname = "f7m.play"
    bl_label = "Play"
    who: bpy.props.StringProperty(default="")

    def execute(self, context):
        scene = bpy.data.scenes["F7Rework6"]
        context.window.scene = scene
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        show(self.who)
        scene.camera = scene.objects["STAGE_solo_" + self.who] if self.who else ALLCAM
        for area in context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        scene.frame_start, scene.frame_end = 1, 48
        scene.frame_set(1)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class F7M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 7 monsters (idle)"
    bl_idname = "F7M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F7 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        row = col.row(align=True)
        row.scale_y = 1.5
        row.operator("f7m.play", text="Idle - ALL", icon="PLAY").who = ""
        for name in IDLES:
            col.separator()
            col.operator("f7m.play", text="Idle  " + name.split("_")[0] + "  " + name.split("_")[1]).who = name
        self.layout.label(text="Space = pause")


for old_name in ("F7M_PT_panel", "F7M_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (F7M_OT_play, F7M_PT_panel):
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

GIF = os.path.join(REPO, "Assets", "Blender", "Floor7Rework", "v6", "idle_frames")
os.makedirs(GIF, exist_ok=True)
sc.render.resolution_x, sc.render.resolution_y = 1500, 900
for f in (1, 13, 25, 37):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(GIF, "f%02d.png" % f)
    bpy.ops.render.render(write_still=True, scene=sc.name)
sc.frame_set(1)
print("F7 v6 idle ready")
