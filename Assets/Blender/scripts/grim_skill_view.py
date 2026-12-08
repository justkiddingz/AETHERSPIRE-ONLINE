"""Play the Soul Grimoire skill previews LIVE in the Blender viewport (no rendering).
exec this file: builds scene "GrimSkillFX", shows it through its camera, and adds a side panel (N key > tab "Grimoire")
with one button per skill. Space = play / stop."""
import bpy, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NS = {"__name__": "gview"}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "grim_skill_preview2.py"), encoding="utf-8").read(), NS)
SC = NS["SC"]
NAMES = ["1 Shadow Swap", "2 Giant's Fist", "3 Gnawing Shade", "4 Shadow Bind", "5 Devouring Mire", "6 Night Clap"]
RANGES, start = [], 0
for length, _ in NS["CLIPS"]:
    RANGES.append((start, start + length - 1))
    start += length


WISPS = {o.name for o in NS["H_FLAMES"] + NS["G_FLAMES"] + NS["SMK"] + [x for g in NS["M_SMOKE"] for x in g] + [NS["h_glow"]]}
# flat colours for the solid viewport
FLAT = {"fxHBody": "3A1766", "fxHDark": "24104A", "fxHVeil": "5B2A9E", "fxGBody": "3A1766", "fxGDark": "24104A", "fxGVeil": "5B2A9E",
        "fxSolid": "3A1766", "fxSolid2": "24104A", "fxPool": "1A0A33", "fxNeon": "C46BFF", "fxWhite": "FFF2FF", "fxSlash": "D79BFF"}
for m in bpy.data.materials:
    if m.name in FLAT:
        m.diffuse_color = NS["lin"](FLAT[m.name])
    elif m.name.startswith("GS_"):
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            m.diffuse_color = b.inputs["Base Color"].default_value
bpy.data.materials["GS_floor"].diffuse_color = NS["lin"]("9C98B4")
# meshes left over from earlier builds of this preview
for me in [m for m in bpy.data.meshes if m.users == 0 and m.name.split(".")[0] in
           ("limb", "blob", "blade", "ring", "floor", "bpool", "page", "s1", "s2", "x1", "x2", "x1c", "x2c", "pull0", "pull1", "pull2")]:
    bpy.data.meshes.remove(me)


def update(scene, *_):
    if scene.name != "GrimSkillFX":
        return
    NS["pose"](min(scene.frame_current, RANGES[-1][1]))
    for o in scene.collection.all_objects:
        if o.type in ("MESH", "FONT"):
            # light mode: no smoke wisps, and things that are almost faded out are simply hidden
            hide = o.hide_render or o.get("fx", 1.0) < 0.25 or o.name in WISPS
            if o.hide_viewport != hide:
                o.hide_viewport = hide


handlers = bpy.app.handlers.frame_change_pre
for h in [h for h in handlers if getattr(h, "__module__", "") == "gview" or h.__name__ == "update"]:
    handlers.remove(h)
update.__module__ = "gview"
handlers.append(update)


class GRIM_OT_play(bpy.types.Operator):
    bl_idname = "grim.play"
    bl_label = "Play skill"
    index: bpy.props.IntProperty(default=0)

    def execute(self, context):
        scene = context.scene
        a, b = (RANGES[0][0], RANGES[-1][1]) if self.index < 0 else RANGES[self.index]
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        scene.frame_start, scene.frame_end = a, b
        scene.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GRIM_PT_panel(bpy.types.Panel):
    bl_label = "Grimoire skills"
    bl_idname = "GRIM_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Grimoire"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.6
        for i, name in enumerate(NAMES):
            col.operator("grim.play", text=name, icon="PLAY").index = i
        col.separator()
        col.operator("grim.play", text="All six", icon="PLAY").index = -1
        self.layout.label(text="Space = pause")


for cls in (GRIM_OT_play, GRIM_PT_panel):
    old = getattr(bpy.types, cls.bl_idname.replace("grim.play", "GRIM_OT_play"), None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)

SC.render.fps = 30
SC.sync_mode = "FRAME_DROP"
SC.frame_start, SC.frame_end = RANGES[0]
SC.timeline_markers.clear()
for name, (a, _) in zip(NAMES, RANGES):
    SC.timeline_markers.new(name, frame=a)
window = bpy.context.window_manager.windows[0]
window.scene = SC
for area in window.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.region_3d.view_perspective = "CAMERA"
        space.region_3d.view_camera_zoom = 28
        space.shading.type = "SOLID"
        space.shading.light = "STUDIO"
        space.shading.color_type = "MATERIAL"
        space.shading.show_cavity = False
        space.shading.show_shadows = False
        space.shading.show_object_outline = True
        space.overlay.show_overlays = False
        space.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Grimoire"
                except (AttributeError, TypeError):
                    pass
SC.frame_set(0)
update(SC)
print("ready", RANGES)
