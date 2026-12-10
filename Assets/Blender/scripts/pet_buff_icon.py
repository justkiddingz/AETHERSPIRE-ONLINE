"""
Pet buff icon (user 2026-12-10): ONE icon shared by every pet, shown bottom-left (ShopBoostBuffClient) while a pet is worn.
A glossy peach-pink paw print (same pink family as the Peach Poling) with a small gold sparkle. Stylized 3D game-asset render
(ASSET_ART_DIRECTION): 3/4 camera, top-left key light, rim light, transparent background.
Output: Assets/Icons/Buffs/pet_buff.png (256 px). Run in Blender: exec(open(path).read()); the render runs from a timer and writes
Assets/Icons/Buffs/pet_buff.DONE when finished.
"""
import bpy, bmesh, math, os
from mathutils import Vector

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Icons\Buffs"
os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.name = "PetBuffIcon"


def lin(c):
    f = lambda x: ((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92
    return tuple(f(x) for x in c)


def mat(name, col, rough=0.28, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k in ("Coat Weight", "Clearcoat"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.5
            break
    if emit:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                b.inputs[k].default_value = (*lin(col), 1)
                break
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = emit
    return m


def blob(name, loc, dims, m, rot=0.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.location = loc
    ob.scale = dims
    ob.rotation_euler = (0, 0, math.radians(rot))
    for p in me.polygons:
        p.use_smooth = True
    ob.data.materials.append(m)
    return ob


PINK = mat("Pink", (1.0, 0.56, 0.70), 0.22)
PINK_D = mat("PinkDark", (0.92, 0.38, 0.55), 0.3)
GOLD = mat("Gold", (1.0, 0.80, 0.25), 0.22, 0.8, 0.15)

# a paw print lying on the XZ plane facing the camera (Y = depth)
blob("Pad", (0, 0, -0.22), (0.62, 0.30, 0.50), PINK)
for i, (x, z, rw, rh, rot) in enumerate([(-0.78, 0.18, 0.21, 0.30, 24), (-0.27, 0.62, 0.21, 0.31, 8), (0.27, 0.62, 0.21, 0.31, -8), (0.78, 0.18, 0.21, 0.30, -24)]):
    blob(f"Toe{i}", (x, 0, z), (rw, 0.24, rh), PINK, rot)
# soft inner shade so the pad reads as a pad
blob("PadShade", (0, -0.12, -0.18), (0.40, 0.12, 0.32), PINK_D)
# gold sparkle (4-point star) top right
bm = bmesh.new()
pts = []
for i in range(8):
    a = math.radians(i * 45)
    r = 0.30 if i % 2 == 0 else 0.085
    pts.append(bm.verts.new((math.cos(a) * r, 0, math.sin(a) * r)))
bm.faces.new(pts)
bmesh.ops.solidify(bm, geom=bm.faces[:] + bm.edges[:] + bm.verts[:], thickness=0.10)
me = bpy.data.meshes.new("Spark")
bm.to_mesh(me)
bm.free()
sp = bpy.data.objects.new("Spark", me)
sc.collection.objects.link(sp)
sp.location = (0.98, -0.2, 0.92)
sp.data.materials.append(GOLD)
bev = sp.modifiers.new("Bev", "BEVEL")
bev.width = 0.025
bev.segments = 3

# world / lights / camera
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (*lin((0.75, 0.80, 0.95)), 1)
bg.inputs["Strength"].default_value = 0.5


def area(name, loc, energy, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, col
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


area("Key", (-3.5, -5.0, 4.5), 520, 3.5, (1.0, 0.95, 0.9))
area("Fill", (4.0, -4.0, 1.0), 160, 4.0, (0.85, 0.92, 1.0))
area("Rim", (2.5, 4.0, 3.0), 380, 2.5, (1.0, 0.85, 0.95))
cd = bpy.data.cameras.new("Cam")
cd.type = "ORTHO"
cd.ortho_scale = 2.9
cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam)
cam.location = (0.7, -6.0, 1.4)  # 3/4: slightly from above and to the right
cam.rotation_euler = (Vector((0, 0, 0.15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam

sc.render.engine = "CYCLES"
sc.cycles.samples = 96
sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 256
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = os.path.join(OUT, "pet_buff.png")
try:
    sc.cycles.device = "GPU"
except Exception:
    pass

done = os.path.join(OUT, "pet_buff.DONE")
if os.path.exists(done):
    os.remove(done)


def _render():
    bpy.ops.render.render(write_still=True)
    open(done, "w").write("ok")
    return None


bpy.app.timers.register(_render, first_interval=0.5)
print("render scheduled")
