"""
Aetherspire Online - Floor 1 boss beetle: sidebar panel (3D viewport, press N > "Beetle") with ONE Play button per clip.
Needs boss1_beetle_anims.py to have been run first (scene "Boss1BeetleFinal", clip table in beetle_clips.json). Space = pause.
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss1_beetle_panel.py", encoding="utf-8").read(), {})
"""
import bpy, os, json

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
CLIPS = json.load(open(os.path.join(REPO, "Assets", "Blender", "Boss1Rework", "beetle_clips.json")))
LABELS = [("Idle", "Idle (breathing, wings folded)"), ("Walk", "Walk"), ("Attack", "Attack: Antler Swipe (basic)"),
          ("SporeGust", "Skill: Spore Gust (cone 90)"), ("AntlerSlam", "Skill: Antler Slam (circle r20)"),
          ("Charge", "Skill: Charge Lines (<60% HP)"), ("BloomStorm", "Skill: Bloom Storm (<30% HP)"), ("Death", "Death")]


CAM_FOR = {"SporeGust": "FX_CamMid", "AntlerSlam": "FX_CamMid", "Charge": "FX_CamMid", "BloomStorm": "FX_CamWide"}
CAMS = [("Close", "F_Cam"), ("Mid", "FX_CamMid"), ("Wide (arena)", "FX_CamWide"), ("Top view", "FX_CamTop")]
TOGGLES = [("Range outlines + labels", "FX_Ranges"), ("Red warning zones", "FX_Telegraph"), ("Skill effects", None)]
FXC = ["FX_Swipe", "FX_SporeGust", "FX_AntlerSlam", "FX_ChargeLines", "FX_BloomStorm"]


class BEETLE_OT_cam(bpy.types.Operator):
    bl_idname = "beetle.cam"
    bl_label = "Beetle camera"
    cam: bpy.props.StringProperty(default="F_Cam")

    def execute(self, context):
        bpy.data.scenes["Boss1BeetleFinal"].camera = bpy.data.objects[self.cam]
        return {"FINISHED"}


class BEETLE_OT_toggle(bpy.types.Operator):
    bl_idname = "beetle.toggle"
    bl_label = "Toggle"
    coll: bpy.props.StringProperty(default="FX_Ranges")

    def execute(self, context):
        names = FXC if self.coll == "" else [self.coll]
        new = not bpy.data.collections[names[0]].hide_viewport
        for n in names:
            bpy.data.collections[n].hide_viewport = new
            bpy.data.collections[n].hide_render = new
        return {"FINISHED"}


class BEETLE_OT_play(bpy.types.Operator):
    bl_idname = "beetle.play"
    bl_label = "Play beetle clip"
    clip: bpy.props.StringProperty(default="Idle")

    def execute(self, context):
        sc = bpy.data.scenes["Boss1BeetleFinal"]
        context.window.scene = sc
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        c = CLIPS[self.clip]
        sc.frame_start, sc.frame_end = c["start"], c["end"]
        sc.camera = bpy.data.objects[CAM_FOR.get(self.clip, "F_Cam")]
        sc.frame_set(c["start"])
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class BEETLE_PT_panel(bpy.types.Panel):
    bl_label = "Mossback Beetle: clips"
    bl_idname = "BEETLE_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Beetle"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.35
        for k, label in LABELS:
            col.operator("beetle.play", text=label, icon="PLAY").clip = k
        self.layout.label(text="Space = pause / play")
        self.layout.separator()
        self.layout.label(text="Camera")
        row = self.layout.column(align=True)
        for label, cn in CAMS:
            row.operator("beetle.cam", text=label).cam = cn
        self.layout.label(text="Show / hide")
        col2 = self.layout.column(align=True)
        for label, cn in TOGGLES:
            col2.operator("beetle.toggle", text=label, icon="HIDE_OFF").coll = cn or ""


for n in ("BEETLE_PT_panel", "BEETLE_OT_play", "BEETLE_OT_cam", "BEETLE_OT_toggle"):
    old = getattr(bpy.types, n, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (BEETLE_OT_play, BEETLE_OT_cam, BEETLE_OT_toggle, BEETLE_PT_panel):
    bpy.utils.register_class(cls)

# show the scene through its camera, lit, in the user's 3D viewport
sc = bpy.data.scenes["Boss1BeetleFinal"]
bpy.context.window.scene = sc
for area in bpy.context.window.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "MATERIAL"
        sp.region_3d.view_perspective = "CAMERA"
        sp.show_region_ui = True
        for r in area.regions:
            r.tag_redraw()
sc.frame_start, sc.frame_end = 1, 49
sc.frame_set(1)
print("beetle panel ready: N > Beetle")
