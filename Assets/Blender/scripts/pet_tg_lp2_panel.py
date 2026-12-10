"""
Viewing panel for the angel-cat animations (user 2026-12-10: "ไม่เห็นมีท่าให้กดดูใน blender"; rule: one Play button per move, see feedback-blender-per-move-buttons).
Open the 3D viewport sidebar (press N) > tab "TG Cat": buttons Idle / Jump + fast wing flap / Lick right paw / Fly, each plays on ALL THREE cats
(grey TG_Rig, white TG_Rig_White, orange TG_Rig_Orange) at once, looping. "Stop" pauses. Space also pauses/plays.
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/pet_tg_lp2_panel.py", encoding="utf-8").read())
"""
import bpy

MOVES = [("TG_Idle", "Idle (breathing, wings, ears)"), ("TG_Jump", "Jump + fast wing flap"), ("TG_Lick", "Lick right paw"), ("TG_Fly", "Fly (wing beat)"), ("TG_Pickup", "Pick up item")]
RIGS = ("TG_Rig", "TG_Rig_White", "TG_Rig_Orange")


class TGCAT_OT_play(bpy.types.Operator):
    bl_idname = "tgcat.play"
    bl_label = "Play move"
    move: bpy.props.StringProperty(default="TG_Idle")

    def execute(self, context):
        sc = bpy.data.scenes["Poling_Anim"]
        context.window.scene = sc
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        act = bpy.data.actions.get(self.move)
        if act is None:
            self.report({"ERROR"}, "action %s not found" % self.move)
            return {"CANCELLED"}
        for n in RIGS:
            r = bpy.data.objects.get(n)
            if r is not None:
                if r.animation_data is None:
                    r.animation_data_create()
                r.animation_data.action = act
        a, b = int(round(act.frame_range[0])), int(round(act.frame_range[1])) - 1     # last key = first key (loop), so stop one frame early
        sc.frame_start, sc.frame_end = a, b
        sc.frame_set(a)
        sc.sync_mode = "FRAME_DROP"
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class TGCAT_OT_stop(bpy.types.Operator):
    bl_idname = "tgcat.stop"
    bl_label = "Stop"

    def execute(self, context):
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        return {"FINISHED"}


class TGCAT_PT_panel(bpy.types.Panel):
    bl_label = "TG Cat: moves (all 3 colours)"
    bl_idname = "TGCAT_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "TG Cat"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.5
        for key, label in MOVES:
            col.operator("tgcat.play", text=label, icon="PLAY").move = key
        col.separator()
        col.operator("tgcat.stop", text="Stop", icon="PAUSE")
        self.layout.label(text="Space = pause / play")


for old_name in ("TGCAT_PT_panel", "TGCAT_OT_play", "TGCAT_OT_stop"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (TGCAT_OT_play, TGCAT_OT_stop, TGCAT_PT_panel):
    bpy.utils.register_class(cls)

bpy.context.window.scene = bpy.data.scenes["Poling_Anim"]
for area_ in bpy.context.window_manager.windows[0].screen.areas:
    if area_.type == "VIEW_3D":
        area_.spaces.active.show_region_ui = True           # sidebar (N) open
        for region in area_.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "TG Cat"
                except Exception:
                    pass
        area_.tag_redraw()
print("TG Cat panel ready: N > TG Cat")
