"""Enhance (+) effect preview (user 2026-12-09): the item lies on an anvil in the middle of the screen, a hammer hits it
TWICE (about 2 s), then SUCCESS (green) or FAIL (red) pops up above it.

Run in Blender through the MCP:   exec(open(r"C:/Users/taego/Desktop/AETHERSPIRE ONLINE/Assets/Blender/scripts/enhance_anvil.py").read())
It builds the scene, two takes on the timeline, and a side panel (N panel, tab "Enhance") with one Play button per take:
  take SUCCESS = frames   1..48   (24 fps, 2 s)
  take FAIL    = frames  61..108
Look: Stylized 3D Game Asset (docs/ASSET_ART_DIRECTION.md): 3/4 orthographic camera, key light top-left, cool fill, rim light.
"""
import bpy, math, random
from mathutils import Vector

OUT_DIR = r"C:/Users/taego/Desktop/AETHERSPIRE ONLINE/Assets/Blender/EnhanceAnvil"
FPS = 24
TAKES = {"SUCCESS": (1, 48), "FAIL": (61, 108)}

# ---------------------------------------------------------------- clean scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.actions):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)
sc = bpy.context.scene
sc.render.fps = FPS


# ---------------------------------------------------------------- helpers
def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def make_mat(name, color, metallic=0.0, rough=0.5, emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = principled(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


M_IRON = make_mat("AnvilIron", (0.075, 0.085, 0.11), 0.9, 0.3)
M_IRON_TOP = make_mat("AnvilTop", (0.28, 0.31, 0.37), 1.0, 0.2)
M_WOOD = make_mat("Wood", (0.16, 0.085, 0.045), 0.0, 0.7)
M_STEEL = make_mat("HammerSteel", (0.55, 0.58, 0.64), 0.7, 0.25)
M_BLADE = make_mat("Blade", (0.85, 0.9, 0.97), 0.65, 0.22)
M_GOLD = make_mat("Gold", (0.95, 0.7, 0.2), 1.0, 0.25)
M_LEATHER = make_mat("Leather", (0.1, 0.06, 0.045), 0.0, 0.8)
M_SPARK = make_mat("Spark", (1, 0.7, 0.25), 0.0, 0.4, (1, 0.62, 0.15), 14.0)
M_GREEN = make_mat("TextGreen", (0.05, 0.8, 0.2), 0.0, 0.4, (0.05, 0.95, 0.25), 1.6)
M_RED = make_mat("TextRed", (0.8, 0.04, 0.06), 0.0, 0.4, (1.0, 0.05, 0.08), 1.6)
M_FLASH_G = make_mat("FlashGreen", (0.3, 1, 0.5), 0.0, 0.5, (0.3, 1.0, 0.5), 5.0)
M_FLASH_R = make_mat("FlashRed", (1, 0.25, 0.25), 0.0, 0.5, (1.0, 0.2, 0.2), 5.0)
for m in (M_FLASH_G, M_FLASH_R):
    b = principled(m)
    b.inputs["Alpha"].default_value = 0.55


def box(name, size, loc, mat, bevel=0.03, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 3
        md.limit_method = "ANGLE"
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def cyl(name, r, depth, loc, rot, mat, verts=24, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def key(o, prop, frame, value, interp="BEZIER"):
    setattr(o, prop, value)
    o.keyframe_insert(data_path=prop, frame=frame)
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points:
            if kp.co[0] == frame:
                kp.interpolation = interp


# ---------------------------------------------------------------- anvil (top surface z = 0.72)
anvil = bpy.data.objects.new("Anvil", None)
sc.collection.objects.link(anvil)
box("AnvilBase", (1.7, 1.0, 0.2), (0, 0, 0.1), M_IRON, 0.05, parent=anvil)
box("AnvilBase2", (1.35, 0.8, 0.14), (0, 0, 0.27), M_IRON, 0.05, parent=anvil)
box("AnvilWaist", (0.78, 0.56, 0.3), (0, 0, 0.45), M_IRON, 0.06, parent=anvil)
box("AnvilBody", (2.1, 0.86, 0.24), (0.05, 0, 0.6), M_IRON, 0.05, parent=anvil)
box("AnvilFace", (1.95, 0.86, 0.06), (0.05, 0, 0.72), M_IRON_TOP, 0.025, parent=anvil)
box("AnvilTail", (0.34, 0.86, 0.16), (1.2, 0, 0.66), M_IRON, 0.04, parent=anvil)
horn = cyl("AnvilHorn", 0.43, 0.95, (-1.5, 0, 0.6), (0, math.radians(90), 0), M_IRON, parent=anvil)
# taper the horn: scale the far end smaller through a simple cone instead
bpy.data.objects.remove(horn, do_unlink=True)
bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.4, radius2=0.07, depth=1.0, location=(-1.55, 0, 0.62), rotation=(0, math.radians(-90), 0))
horn = bpy.context.active_object
horn.name = "AnvilHorn"
bpy.ops.object.shade_smooth()
horn.data.materials.append(M_IRON)
horn.parent = anvil
box("HardyHole", (0.12, 0.12, 0.02), (0.78, 0, 0.752), M_IRON, 0.01, parent=anvil)
# a stand under the anvil (log)
cyl("Stump", 0.95, 0.5, (0, 0, -0.25), (0, 0, 0), M_WOOD, 40, parent=anvil)

# ---------------------------------------------------------------- the item (a sword lying on the anvil face)
item = bpy.data.objects.new("Item", None)
item.location = (0.05, 0, 0.75)
sc.collection.objects.link(item)
box("Blade", (1.25, 0.2, 0.05), (0.2, 0, 0.03), M_BLADE, 0.012, parent=item)
box("BladeTip", (0.28, 0.14, 0.04), (0.9, 0, 0.03), M_BLADE, 0.01, rot=(0, 0, math.radians(0)), parent=item)
box("Fuller", (1.0, 0.04, 0.056), (0.15, 0, 0.034), M_STEEL, 0.006, parent=item)
box("Guard", (0.1, 0.55, 0.07), (-0.46, 0, 0.04), M_GOLD, 0.02, parent=item)
cyl("Grip", 0.045, 0.34, (-0.7, 0, 0.04), (0, math.radians(90), 0), M_LEATHER, 16, parent=item)
sph = bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(-0.9, 0, 0.04), segments=20, ring_count=12)
pommel = bpy.context.active_object
pommel.name = "Pommel"
bpy.ops.object.shade_smooth()
pommel.data.materials.append(M_GOLD)
pommel.parent = item

# ---------------------------------------------------------------- hammer (pivot = the hand; head at local -X)
H_POS = Vector((1.6, 0, 1.55))
L = 1.61
hammer = bpy.data.objects.new("Hammer", None)
hammer.location = H_POS
sc.collection.objects.link(hammer)
cyl("HammerHandle", 0.06, L - 0.15, (-(L - 0.15) / 2, 0, 0), (0, math.radians(90), 0), M_WOOD, 16, parent=hammer)
cyl("HammerGrip", 0.075, 0.42, (-0.18, 0, 0), (0, math.radians(90), 0), M_LEATHER, 16, parent=hammer)
box("HammerHead", (0.5, 0.42, 0.42), (-L, 0, 0), M_STEEL, 0.045, parent=hammer)
box("HammerFace", (0.06, 0.34, 0.34), (-L - 0.26, 0, 0), M_IRON_TOP, 0.02, parent=hammer)
box("HammerPeen", (0.22, 0.26, 0.26), (-L + 0.33, 0, 0), M_STEEL, 0.035, parent=hammer)
hammer.rotation_euler = (0, math.radians(40), 0)

STRIKE, UP, WIND = -25.5, 62.0, 72.0
HIT_POINT = Vector((0.2, 0, 0.82))

# ---------------------------------------------------------------- flash / sparks / text per take
def text_obj(name, body, mat, loc):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.align_x = "CENTER"
    cu.size = 0.62
    cu.extrude = 0.07
    cu.bevel_depth = 0.02
    cu.bevel_resolution = 2
    o = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(o)
    o.data.materials.append(mat)
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, math.radians(28))
    return o


def pop(o, f0, base=1.0):
    """scale 0 -> overshoot -> settle"""
    for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f0 + 3, base * 1.35), (f0 + 6, base * 0.92), (f0 + 9, base)):
        o.scale = (v, v, v)
        o.keyframe_insert("scale", frame=f)


def hide_until(o, f_end):
    o.scale = (0, 0, 0)
    o.keyframe_insert("scale", frame=f_end - 1)


sparks_rng = random.Random(11)


def spark_burst(f0, count, color_mat, power=1.0):
    for i in range(count):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.035 + sparks_rng.random() * 0.025, subdivisions=1, location=HIT_POINT)
        s = bpy.context.active_object
        s.name = "Spark"
        s.data.materials.append(color_mat)
        ang = sparks_rng.random() * math.tau
        spd = (0.9 + sparks_rng.random() * 1.6) * power
        vx, vy, vz = math.cos(ang) * spd, math.sin(ang) * spd * 0.6, 1.6 + sparks_rng.random() * 1.6
        s.scale = (0, 0, 0)
        s.keyframe_insert("scale", frame=f0 - 1)
        s.keyframe_insert("location", frame=f0 - 1)
        for k in range(1, 9):
            t = k / FPS * 1.0
            s.location = (HIT_POINT.x + vx * t, HIT_POINT.y + vy * t, HIT_POINT.z + vz * t - 6.0 * t * t)
            sz = max(0.0, 1.0 - k / 8.5)
            s.scale = (sz, sz, sz)
            s.keyframe_insert("location", frame=f0 - 1 + k)
            s.keyframe_insert("scale", frame=f0 - 1 + k)


def flash(f0, mat, size):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0.05, 0, 0.8), segments=24, ring_count=14)
    o = bpy.context.active_object
    o.name = "Flash"
    o.data.materials.append(mat)
    o.scale = (0, 0, 0)
    o.keyframe_insert("scale", frame=f0 - 1)
    o.scale = (size, size * 0.7, size * 0.35)
    o.keyframe_insert("scale", frame=f0 + 2)
    o.scale = (size * 1.8, size * 1.3, size * 0.6)
    o.keyframe_insert("scale", frame=f0 + 8)
    o.scale = (0, 0, 0)
    o.keyframe_insert("scale", frame=f0 + 11)


def build_take(f1, success):
    # hammer: wind-up, hit 1, bounce, raise, hit 2 (heavier), recoil
    seq = [(0, 38), (6, WIND), (11, STRIKE), (13, 8), (19, UP + 4), (26, STRIKE), (28, 14), (36, 6), (47, 4)]
    for df, ang in seq:
        hammer.rotation_euler = (0, math.radians(ang), 0)
        hammer.keyframe_insert("rotation_euler", frame=f1 + df)
    # after the second hit the hammer slides out to the right, away from the word
    for df, dx, dz in ((0, 0, 0), (28, 0, 0), (38, 1.6, -0.5), (47, 3.2, -0.9)):
        hammer.location = (H_POS.x + dx, H_POS.y, H_POS.z + dz)
        hammer.keyframe_insert("location", frame=f1 + df)
    # the item jumps a little on each hit
    base = item.location.copy()
    for df, dz, rx in ((0, 0, 0), (10, 0, 0), (11, -0.025, 0.0), (13, 0.02, 0.02), (15, 0, 0), (25, 0, 0), (26, -0.04, 0), (28, 0.035, -0.03), (31, 0, 0), (47, 0, 0)):
        item.location = (base.x, base.y, base.z + dz)
        item.rotation_euler = (rx, 0, 0)
        item.keyframe_insert("location", frame=f1 + df)
        item.keyframe_insert("rotation_euler", frame=f1 + df)
    spark_burst(f1 + 11, 10, M_SPARK, 0.8)
    spark_burst(f1 + 26, 16 if success else 18, M_SPARK, 1.15)
    flash(f1 + 26, M_FLASH_G if success else M_FLASH_R, 0.7)
    t = text_obj("SUCCESS" if success else "FAIL", "SUCCESS" if success else "FAIL", M_GREEN if success else M_RED, (0.0, 0, 2.85))
    pop(t, f1 + 29)
    if not success:
        # the red word shakes once, then drops a little
        for df, dx in ((33, 0.0), (34, 0.07), (35, -0.07), (36, 0.05), (37, -0.04), (38, 0)):
            t.location = (dx, 0, 2.85)
            t.keyframe_insert("location", frame=f1 + df)
    return t


bpy.context.scene.frame_start = 1
for name, (a, b) in TAKES.items():
    t = build_take(a, name == "SUCCESS")
    t.scale = (0, 0, 0)  # (before its own take the word is hidden)
    t.keyframe_insert("scale", frame=max(1, a - 2))
    t.scale = (0, 0, 0)
    t.keyframe_insert("scale", frame=b + 1)

# keep every channel smooth, but make the hammer hit hard (ease-in on the way down)
for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        fcs = getattr(ad.action, "fcurves", None)
        if fcs:
            for fc in fcs:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"

# ---------------------------------------------------------------- world, ground, lights, camera
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.1, 0.13, 0.22, 1)
bg.inputs["Strength"].default_value = 1.3

bpy.ops.mesh.primitive_circle_add(vertices=64, radius=3.2, fill_type="NGON", location=(0, 0, -0.5))
ground = bpy.context.active_object
ground.name = "Ground"
ground.data.materials.append(make_mat("Ground", (0.06, 0.07, 0.11), 0.0, 0.9))


def area(name, loc, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    o.location = loc
    d = Vector((0, 0, 0.9)) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


area("Key", (-4.0, -3.5, 5.5), 900, (1.0, 0.93, 0.82), 3.5)
area("Fill", (4.5, -4.0, 2.5), 260, (0.7, 0.8, 1.0), 4.0)
area("Rim", (2.0, 4.5, 3.5), 520, (0.6, 0.75, 1.0), 2.5)

cam_d = bpy.data.cameras.new("Cam")
cam_d.type = "ORTHO"
cam_d.ortho_scale = 6.6
cam = bpy.data.objects.new("Cam", cam_d)
sc.collection.objects.link(cam)
cam.location = (4.6, -6.6, 5.3)
cam.rotation_euler = (Vector((0.0, 0.0, 1.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam

sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.view_settings.view_transform = "Standard"
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        continue

# ---------------------------------------------------------------- side panel: one Play button per take
class ENH_OT_play(bpy.types.Operator):
    bl_idname = "enhance.play"
    bl_label = "Play take"
    take: bpy.props.StringProperty()

    def execute(self, context):
        a, b = TAKES[self.take]
        s = context.scene
        s.frame_start, s.frame_end = a, b
        s.frame_current = a
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class ENH_PT_panel(bpy.types.Panel):
    bl_label = "Enhance (+) effect"
    bl_idname = "ENH_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Enhance"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.6
        col.operator("enhance.play", text="Play  SUCCESS (green)").take = "SUCCESS"
        col.operator("enhance.play", text="Play  FAIL (red)").take = "FAIL"


for cls in (ENH_PT_panel, ENH_OT_play):
    try:
        bpy.utils.unregister_class(cls)
    except Exception:
        pass
    bpy.utils.register_class(cls)

sc.frame_start, sc.frame_end = TAKES["SUCCESS"]
sc.frame_current = 1
print("enhance_anvil ready")
