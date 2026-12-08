"""ALL SKILLS VIEWER (user 2026-12-08: "เปิดทุกสกิลของทุกอาวุธใน blender ให้ฉันกดดูง่ายๆ").
One Blender session with every weapon's current (in-game) skill preview, each holding a PLAIN silver + wood weapon (plain_weapons.py).
Side panel (N) tab "AllSkills": one button per weapon jumps to its scene; then that weapon's own tab has one Play button per move.

Full build (slow machine: ~10 min; on a slow PC run the steps one call at a time, BUILD_STEPS = ["sws"] etc.):
    exec(open(r"<repo>/Assets/Blender/scripts/all_skills_viewer.py", encoding="utf-8").read())
Only the panel (scenes already built):  PANEL_ONLY = True  before exec.
"""
import bpy, os, io, contextlib, time

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# weapon -> (scene, its own tab, preview script)
WEAPONS = [
    ("Sword & Shield", "Idle_SwsJudge", "SwsJudge", "sws_judge_all.py"),
    ("Spear", "Idle_SpearDragon", "SpearDragon", "spear_dragon_all.py"),
    ("Daggers", "Idle_DaggerReworkAll", "DaggerRework", "dagger_rework_all.py"),
    ("Staff", "Idle_StaffReworkAll", "StaffRework", "staff_rework_all.py"),
    ("Bow", "Idle_BowCombo", "BowRework", "bow_rework_all.py"),
    ("Greatsword", "Idle_GsAll", "Moves", "gs_all_fx.py"),
    ("Grimoire (6 attack skills)", "GrimSkillFX", "Grimoire", "grim_skill_view.py"),
]


def _run(fname):
    with contextlib.redirect_stdout(io.StringIO()):
        exec(open(os.path.join(SCR, fname), encoding="utf-8").read(), {"__name__": "__main__"})


def build(steps=None):
    if "Scene" in bpy.data.scenes:
        bpy.context.window.scene = bpy.data.scenes["Scene"]
    _run("plain_weapons.py")  # must come first: the previews copy these meshes
    for label, scene, tab, fname in WEAPONS:
        if steps and fname not in steps:
            continue
        t = time.time()
        _run(fname)
        print(f"[ALL SKILLS] {label}: {time.time() - t:.0f} s")
    src = open(os.path.join(SCR, "plain_weapons.py"), encoding="utf-8").read()
    ns = {"__name__": "pw"}
    exec(src[:src.rindex('if __name__ == "__main__" or True:')], ns)
    for sc in ("Idle_BowCombo", "Idle_SpearDragon"):
        if sc in bpy.data.scenes:
            ns["plain_recolor"](bpy.data.scenes[sc])
    m = bpy.data.materials.get("GS_cover")  # grimoire preview book: plain brown leather
    if m and m.node_tree:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Base Color"].default_value = (0.13, 0.07, 0.035, 1)
        m.diffuse_color = (0.13, 0.07, 0.035, 1)


def brighten():
    """viewport only (user 2026-12-08 "มันมืดไป"): +0.8 exposure, light grey ground + background; renders are not touched."""
    for s in bpy.data.scenes:
        if not (s.name.startswith("Idle_") or s.name == "GrimSkillFX"):
            continue
        s.view_settings.exposure = 0.8
        for o in s.objects:
            n = o.name.lower()
            if o.type == "MESH" and ("ground" in n or "floor" in n):
                for m in o.data.materials:
                    if m:
                        m.diffuse_color = (0.55, 0.56, 0.58, 1)
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == "VIEW_3D":
                sh = a.spaces.active.shading
                sh.type, sh.color_type, sh.light = "SOLID", "MATERIAL", "STUDIO"
                sh.background_type, sh.background_color = "VIEWPORT", (0.42, 0.44, 0.48)


class ALLSK_OT_go(bpy.types.Operator):
    bl_idname = "allsk.go"
    bl_label = "Open weapon"
    index: bpy.props.IntProperty(default=0)

    def execute(self, context):
        label, scene, tab, _ = WEAPONS[self.index]
        sc = bpy.data.scenes.get(scene)
        if not sc:
            self.report({"WARNING"}, f"{scene} not built yet")
            return {"CANCELLED"}
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        context.window.scene = sc
        for area in context.screen.areas:
            if area.type == "VIEW_3D":
                sp = area.spaces.active
                sp.region_3d.view_perspective = "CAMERA"
                sp.shading.type = "SOLID"  # (Material Preview = EEVEE every frame: blurry + slow on this PC, user 2026-12-08)
                sp.shading.color_type = "MATERIAL"
        self.report({"INFO"}, f"{label}: open the '{tab}' tab for the move buttons")
        return {"FINISHED"}


class ALLSK_PT_panel(bpy.types.Panel):
    bl_label = "All weapon skills"
    bl_idname = "ALLSK_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "AllSkills"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.5
        cur = context.window.scene.name
        for i, (label, scene, tab, _) in enumerate(WEAPONS):
            ok = scene in bpy.data.scenes
            row = col.row(align=True)
            row.enabled = ok
            row.operator("allsk.go", text=label, icon="RADIOBUT_ON" if cur == scene else "PLAY").index = i
        self.layout.separator()
        for label, scene, tab, _ in WEAPONS:
            if scene == cur:
                self.layout.label(text=f"Move buttons: tab '{tab}'")
        self.layout.label(text="Space = play / pause")


for cls in (ALLSK_OT_go, ALLSK_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)

if not globals().get("PANEL_ONLY"):
    build(globals().get("BUILD_STEPS"))
brighten()
print("[ALL SKILLS] panel ready: N > AllSkills")
