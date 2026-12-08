"""Wider blades for the EXISTING floor greatswords (user 2026-12-08: "make the blade of every greatsword wider, show me first").
Same models as weapon_floors.py, only the blade (and a little of the guard) is widened. Held by the real character at the in-game
size (x1.4). Preview only.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_wide_preview.py", encoding="utf-8").read())
Scene "GS_Wide"; render Assets/Blender/GreatswordRework2/wide_preview.png
"""
import bpy, math, os, io, contextlib
from mathutils import Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "GreatswordRework2")
S_M, GAME = 2.85, 1.4
window = bpy.context.window_manager.windows[0]

# ------------------------------------------------------------------ the real floor greatswords
WF = {"__name__": "wf_wide", "bpy": bpy, "GS_BLADE_WIDE": 1.0}  # the preview widens by itself
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(os.path.join(SCR, "weapon_floors.py"), encoding="utf-8").read(), WF)
GS = WF["CW"]["GREATSWORD_SCALE"]
SWORDS = {fl: [o.data for o in bpy.data.collections["F%dS_Greatsword" % fl].objects if o.type == "MESH"] for fl in range(1, 8)}

# ------------------------------------------------------------------ the character in the idle carry
src = bpy.data.scenes["Idle_GsAll"]
window.scene = src
src.frame_set(0)
bpy.context.view_layer.update()
CHAR, SWORD_M = [], None
for o in src.objects:
    if o.type != "MESH" or not o.name.startswith("GsAl_") or "Ground" in o.name or "Dummy" in o.name or o.hide_render:
        continue
    if "_Greatsword_" in o.name:
        SWORD_M = o.matrix_world.copy()
    else:
        CHAR.append((o.data, o.matrix_world.copy()))


def widened(me, f):
    """blade x f (what sticks out past the edge keeps almost its own size), guard grows less, grip and pommel unchanged."""
    me = me.copy()
    if f == 1.0:
        return me
    half = 0.130 * GS
    guard = 1 + (f - 1) * 0.4
    colour = me.materials[0].name.split("_mat_")[-1]  # weapon_floors makes one object per colour
    blade = colour in ("steel", "ember")  # these two are only used by the blade and its groove
    for v in me.vertices:
        x, y, z = v.co
        zz = z / GS
        ax = abs(x)
        if blade or zz > 0.5:  # the blade from its very root, the back teeth and anything riding on it
            nx = ax * f if ax <= half + 1e-4 else half * f + (ax - half) * 1.25
            v.co.x = math.copysign(nx, x)
            v.co.y = y * (1 + (f - 1) * 0.2)
        elif zz > 0.20 and ax > 0.06 * GS:  # guard and its ornaments
            v.co.x = math.copysign(0.06 * GS + (ax - 0.06 * GS) * guard, x)
    return me


old = bpy.data.scenes.get("GS_Wide")
if old:
    for o in list(old.collection.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    SC = old
else:
    SC = bpy.data.scenes.new("GS_Wide")


def add(me, matrix):
    o = bpy.data.objects.new("gsw", me)
    o.matrix_world = matrix
    SC.collection.objects.link(o)


def flat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*rgb, 1)
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def text(body, x, z, size, mat):
    cu = bpy.data.curves.new("gsw_t", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    f = r"C:\Windows\Fonts\tahomabd.ttf"
    if os.path.exists(f):
        cu.font = bpy.data.fonts.load(f, check_existing=True)
    cu.materials.append(mat)
    o = bpy.data.objects.new("gsw_t", cu)
    o.location = (x, -3, z)
    o.rotation_euler = (math.pi / 2, 0, 0)
    SC.collection.objects.link(o)


WHITE, SOFT, RED = flat("GSW_w", (1, 1, 1)), flat("GSW_s", (0.55, 0.52, 0.66)), flat("GSW_r", (1.0, 0.22, 0.2))
SCALE = Matrix.Scale(S_M * GAME, 4)
LIFT = 0.50 * GS * S_M * GAME  # pommel end just above the line


def held(fl, f, x, z):
    base = Matrix.Translation((x, 0, z))
    for me, M in CHAR:
        add(me, base @ M)
    for me in SWORDS[fl]:
        w = widened(me, f)
        w.transform(Matrix.Scale(S_M * GAME, 4))
        add(w, base @ SWORD_M)


def alone(fl, f, x, z):
    for me in SWORDS[fl]:
        w = widened(me, f)
        w.transform(SCALE)
        add(w, Matrix.Translation((x, 0, z + LIFT)))


# band 1: Floor 1 in four widths
WIDTHS = [(1.0, "ตอนนี้"), (1.5, "กว้าง 1.5 เท่า"), (2.0, "กว้าง 2 เท่า"), (2.5, "กว้าง 2.5 เท่า")]
top = 25.5
text("ดาบใหญ่ชั้น 1 เทียบความกว้างใบ (ขนาดจริงในเกม)", 0, top + 10.6, 1.15, WHITE)
for i, (f, label) in enumerate(WIDTHS):
    x = -18 + i * 12
    held(1, f, x - 2.3, top)
    alone(1, f, x + 3.4, top)
    text(label, x, top + 9.0, 0.9, RED if i else SOFT)
# bands 2 + 3: all seven floors, now and at 2x
for z, f, label in ((12.0, 1.0, "ทั้ง 7 ชั้น ตอนนี้"), (0.0, 2.0, "ทั้ง 7 ชั้น ถ้ากว้าง 2 เท่า")):
    text(label, 0, z + 10.6, 1.0, WHITE)
    for fl in range(1, 8):
        x = -19.5 + (fl - 1) * 6.5
        alone(fl, f, x, z)
        text("ชั้น %d" % fl, x, z - 0.35, 0.65, SOFT)

W, H0, H1 = 50.0, -1.5, top + 12.2
add_bg = bpy.data.meshes.new("gsw_bg")
add_bg.from_pydata([(-40, 5, -10), (40, 5, -10), (40, 5, 60), (-40, 5, 60)], [], [(0, 1, 2, 3)])
add_bg.materials.append(flat("GSW_bg", (0.135, 0.12, 0.19)))
add(add_bg, Matrix())
cam = bpy.data.cameras.new("gsw_cam")
cam.type = "ORTHO"
cam.ortho_scale = W
co = bpy.data.objects.new("gsw_cam", cam)
co.location = (0, -120, (H0 + H1) / 2)
co.rotation_euler = (math.pi / 2, 0, 0)
SC.collection.objects.link(co)
SC.camera = co
for name, rx, rz, energy in (("key", 50, -35, 3.2), ("fill", 65, 45, 1.2), ("rim", -50, 25, 2.2)):
    li = bpy.data.objects.new("gsw_" + name, bpy.data.lights.new("gsw_" + name, "SUN"))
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
SC.render.resolution_x = 2000
SC.render.resolution_y = int(2000 * (H1 - H0) / W)
SC.render.resolution_percentage = 100
SC.render.filepath = os.path.join(OUT, "wide_preview.png")
window.scene = SC
bpy.ops.render.render(write_still=True, scene=SC.name)
im = bpy.data.images.load(os.path.join(OUT, "wide_preview.png"), check_existing=True)
im.reload()
areas = [a for a in window.screen.areas if a.type in ("VIEW_3D", "IMAGE_EDITOR")]
area = max(areas, key=lambda a: a.width * a.height)
area.type = "IMAGE_EDITOR"
area.spaces.active.image = im
region = next(r for r in area.regions if r.type == "WINDOW")
with bpy.context.temp_override(window=window, area=area, region=region):
    bpy.ops.image.view_all(fit_view=True)
print("[GS wide] ok, GS =", GS)
