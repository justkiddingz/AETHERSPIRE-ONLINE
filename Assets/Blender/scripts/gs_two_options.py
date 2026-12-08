"""All 7 floor greatswords, the two things "number 2" can mean (user 2026-12-08): row A = the existing model with a blade 2x as
wide, row B = the "giant slab" shape (option 2 of gs_plain_models.py) in each floor's colours and ornaments.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_two_options.py", encoding="utf-8").read())
Scene "GS_Two"; render Assets/Blender/GreatswordRework2/two_options_all_floors.png
"""
import bpy, math, os
from mathutils import Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
# reuse the loading, the character, widened() and the drawing helpers of gs_wide_preview.py
base = open(os.path.join(SCR, "gs_wide_preview.py"), encoding="utf-8").read()
exec(base[base.index("import bpy"):base.index("# band 1: Floor 1")].replace('"GS_Wide"', '"GS_Two"'))

CW, CUR = WF["CW"], WF["CUR"]
mirrored, octa = CW["mirrored"], CW["octa"]
WF["ANCHORS"]["Slab"] = dict(c=(0.0, 0.27), span=0.34, s=1.0, faces=(-0.040, 0.040))


def slab_sword():
    w = CW["Weapon"]("Slab", 0.0)
    w.loft("leather", [(-0.24, octa(0.036)), (-0.05, octa(0.040)), (0.22, octa(0.036))])
    for z in (-0.21, 0.19):
        w.loft("gold", [(z - 0.012, octa(0.05)), (z + 0.012, octa(0.05))])
    for k in range(3):  # cloth wraps in the set's cape colour
        z = 0.06 + k * 0.045
        w.loft("ribbon", [(z - 0.019, octa(0.05)), (z + 0.019, octa(0.048))])
    for i in range(10):  # ring pommel
        a, b = i / 10 * math.tau, (i + 1) / 10 * math.tau
        w.prism("iron", [(math.cos(t) * r, -0.32 + math.sin(t) * r) for t, r in ((a, 0.085), (b, 0.085), (b, 0.05), (a, 0.05))], -0.022, 0.022)
    w.prism("iron", [(x, z + 0.27) for x, z in mirrored([(0.0, -0.045), (0.30, -0.04), (0.32, 0.035), (0.0, 0.035)])], -0.044, 0.044, bevel=0.008)
    w.prism("steel", [(-0.25, 0.30), (0.25, 0.30), (0.265, 1.80), (0.17, 1.98), (-0.265, 1.66)], -0.034, 0.034, bevel=0.016)
    w.prism("darksteel", [(-0.115, 0.34), (0.115, 0.34), (0.08, 1.52), (-0.08, 1.45)], -0.039, 0.039, bevel=0.004)
    w.prism("ember", [(-0.022, 0.44), (0.022, 0.44), (0.018, 1.34), (0.0, 1.42), (-0.018, 1.32)], -0.043, 0.043)
    for z in (0.50, 0.70):
        for d in (-1, 1):
            w.gem("gold", (d * 0.17, 0.0, z), (0.026, 0.046, 0.026), segs=6, rings=4)
    w.gem("ruby", (0, 0, 0.27), (0.034, 0.058, 0.042), segs=6, rings=4)
    w.finish()
    for ob in w.coll.objects:
        ob.data.transform(Matrix.Scale(GS, 4))
    return [o.data.copy() for o in w.coll.objects if o.type == "MESH"]


SLABS = {}
for fl in range(1, 8):
    name, pal = WF["SETS7"][fl]["STR"]
    CUR["pal"], CUR["L"], CUR["prefix"] = WF["weapon_palette"](pal), fl, "F%dS_" % fl
    SLABS[fl] = slab_sword()
    coll = bpy.data.collections.get("F%dS_Slab" % fl)
    if coll:  # keep it out of the other scenes
        for o in list(coll.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(coll)

WIDE = {fl: [widened(me, 2.0) for me in SWORDS[fl]] for fl in range(1, 8)}
STEP = 9.4
for z, meshes, title in ((22.0, WIDE, "ก)  ดาบทรงเดิม ใบกว้าง 2 เท่า"), (0.0, SLABS, "ข)  ทรงแบบ 2 แผ่นเหล็กยักษ์ (สีและลวดลายตามชั้น)")):
    text(title, 0, z + 20.2, 1.5, RED)
    for fl in range(1, 8):
        x = (fl - 4) * STEP
        for me in meshes[fl]:  # on its own
            w = me.copy()
            w.transform(SCALE)
            add(w, Matrix.Translation((x, 0, z + 9.3 + LIFT)))
        origin = Matrix.Translation((x, 0, z))  # in the hand
        for me, M in CHAR:
            add(me, origin @ M)
        for me in meshes[fl]:
            w = me.copy()
            w.transform(SCALE)
            add(w, origin @ SWORD_M)
        text("ชั้น %d" % fl, x, z + 8.6, 0.95, WHITE)

W, H0, H1 = 68.0, -1.5, 44.5
bg = bpy.data.meshes.new("gsw_bg")
bg.from_pydata([(-60, 5, -10), (60, 5, -10), (60, 5, 80), (-60, 5, 80)], [], [(0, 1, 2, 3)])
bg.materials.append(flat("GSW_bg", (0.135, 0.12, 0.19)))
add(bg, Matrix())
cam = bpy.data.cameras.new("gs2_cam")
cam.type = "ORTHO"
cam.ortho_scale = W
co = bpy.data.objects.new("gs2_cam", cam)
co.location = (0, -150, (H0 + H1) / 2)
co.rotation_euler = (math.pi / 2, 0, 0)
SC.collection.objects.link(co)
SC.camera = co
for name, rx, rz, energy in (("key", 50, -35, 3.2), ("fill", 65, 45, 1.2), ("rim", -50, 25, 2.2)):
    li = bpy.data.objects.new("gs2_" + name, bpy.data.lights.new("gs2_" + name, "SUN"))
    li.data.energy = energy
    li.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    SC.collection.objects.link(li)
SC.world = bpy.data.worlds.get("GSM_World") or bpy.data.worlds.new("GSM_World")
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        SC.render.engine = engine
        break
    except TypeError:
        pass
SC.view_settings.view_transform = "Standard"
SC.render.resolution_x = 2400
SC.render.resolution_y = int(2400 * (H1 - H0) / W)
SC.render.resolution_percentage = 100
path = os.path.join(OUT, "two_options_all_floors.png")
SC.render.filepath = path
window.scene = SC
bpy.ops.render.render(write_still=True, scene=SC.name)
im = bpy.data.images.load(path, check_existing=True)
im.reload()
areas = [a for a in window.screen.areas if a.type in ("VIEW_3D", "IMAGE_EDITOR")]
area = max(areas, key=lambda a: a.width * a.height)
area.type = "IMAGE_EDITOR"
area.spaces.active.image = im
region = next(r for r in area.regions if r.type == "WINDOW")
with bpy.context.temp_override(window=window, area=area, region=region):
    bpy.ops.image.view_all(fit_view=True)
print("[GS two] ok")
