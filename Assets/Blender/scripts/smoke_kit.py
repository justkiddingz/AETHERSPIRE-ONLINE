"""SMOKE KIT (user 2026-12-05: "ลองวาดควันใน blender") - stylised low-poly smoke for the Smoke Veil bomb (dagger family: black / violet).
Faceted blobs like the rest of the project's angular art (no particles' fuzzy look): each piece is ONE mesh authored in studs, +Z up.
Pieces (game side: spawn, scale up 1 -> 2.2x, drift, fade transparency, destroy):
  SmokePuff_A  : fat cluster of 6 blobs (the cloud body)
  SmokePuff_B  : lopsided cluster of 5 blobs (variant, rotate randomly)
  SmokePuff_C  : small 3-blob wisp (edge of the cloud)
  SmokeRing    : flat rolling ring (the shock of the burst along the ground)
  SmokeColumn  : tall rising column of stacked blobs
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/smoke_kit.py", encoding="utf-8").read())
Output: scene "SmokeKit" (preview, 5 pieces in a row), Assets/Blender/SmokeKit/smoke_kit.glb (after the user approves).
"""
import bpy, bmesh, math, random, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "SmokeKit")
os.makedirs(OUT, exist_ok=True)

if "SmokeKit" in bpy.data.scenes:
    old = bpy.data.scenes["SmokeKit"]
    for o in list(old.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = old
else:
    sc = bpy.data.scenes.new("SmokeKit")
bpy.context.window.scene = sc


def mat(name, col, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.9
    return m


M_SMOKE = mat("SmokeBody", (0.16, 0.12, 0.25))


def blob(bm, center, radius, squash=1.0, seed=0, subdiv=2):
    """one faceted blob: an icosphere with its vertices jittered, squashed in Z"""
    rnd = random.Random(seed)
    res = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    verts = [v for v in res["verts"]]
    for v in verts:
        v.co.x *= 1 + rnd.uniform(-0.07, 0.07)
        v.co.y *= 1 + rnd.uniform(-0.07, 0.07)
        v.co.z *= (1 + rnd.uniform(-0.07, 0.07)) * squash
        v.co += Vector(center)
    return verts


def make(name, blobs, flat_bottom=True):
    bm = bmesh.new()
    for i, (c, r, sq) in enumerate(blobs):
        blob(bm, c, r, sq, seed=hash(name) % 1000 + i)
    if flat_bottom:   # sit on the ground: cut everything below z = 0 flat
        for v in bm.verts:
            v.co.z = max(v.co.z, 0.0)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(M_SMOKE)
    sc.collection.objects.link(ob)
    for p in ob.data.polygons:
        p.use_smooth = True    # soft billowy cloud (the faceted version read as rocks, user preview 2026-12-05)
    return ob


pieces = []
# body: big centre blob + 5 lumps around it
pieces.append(make("SmokePuff_A", [((0, 0, 1.6), 1.7, 0.85), ((1.5, 0.3, 1.1), 1.1, 0.8), ((-1.4, 0.6, 1.0), 1.15, 0.8),
                                   ((0.2, -1.5, 1.2), 1.05, 0.8), ((-0.4, 1.5, 1.7), 0.95, 0.8), ((0.9, 0.6, 2.6), 0.9, 0.85)]))
pieces.append(make("SmokePuff_B", [((0, 0, 1.3), 1.45, 0.8), ((1.3, -0.5, 0.9), 0.95, 0.8), ((-1.2, -0.2, 1.7), 1.05, 0.85),
                                   ((0.3, 1.3, 1.0), 0.9, 0.8), ((-0.5, -1.2, 2.2), 0.8, 0.85)]))
pieces.append(make("SmokePuff_C", [((0, 0, 0.9), 0.95, 0.8), ((0.9, 0.2, 0.6), 0.6, 0.8), ((-0.7, -0.4, 1.3), 0.55, 0.85)]))

# ring: lumps along a circle (radius 3.4) = the burst rolling out along the ground
ring = []
n = 11
for i in range(n):
    a = i / n * math.tau
    r = 0.8 + 0.18 * math.sin(i * 2.3)
    ring.append(((math.cos(a) * 3.4, math.sin(a) * 3.4, 0.55), r, 0.7))
pieces.append(make("SmokeRing", ring))

# column: stacked blobs rising and thinning
col = []
for i in range(6):
    col.append(((0.25 * math.sin(i * 1.7), 0.25 * math.cos(i * 1.3), 0.9 + i * 1.25), 1.15 - i * 0.12, 0.9))
pieces.append(make("SmokeColumn", col))

# preview layout
for i, ob in enumerate(pieces):
    ob.location = ((i - 2) * 6.2, 0, 0)

# ground, light, camera
g = bpy.data.objects.new("SK_Ground", bpy.data.meshes.new("SK_Ground"))
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=22)
bm.to_mesh(g.data)
bm.free()
g.data.materials.append(mat("SK_GroundMat", (0.34, 0.30, 0.24)))
g.location = (0, 0, -0.02)
sc.collection.objects.link(g)
sun = bpy.data.objects.new("SK_Sun", bpy.data.lights.new("SK_Sun", "SUN"))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("SK_Cam", bpy.data.cameras.new("SK_Cam"))
cam.location = (0, -34, 10)
cam.rotation_euler = (Vector((0, 0, 1.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 34
sc.collection.objects.link(cam)
sc.camera = cam
sc.world = sc.world or bpy.data.worlds.new("SK_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.55, 0.68, 0.85, 1)
print("[smoke_kit] pieces:", [o.name for o in pieces])
