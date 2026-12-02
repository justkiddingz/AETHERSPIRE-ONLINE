"""
Aetherspire Online - ranged basic-attack GROUND BLOOM meshes for Staff / Bow / Grimoire (user 2026-12-03: "make them as cool as the daggers").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/ranged_bloom_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/RangedBloomFX/RangedBloomFX.glb (one MeshPart per object, centred). Authored in STUDS, rising along +Z (= Roblox +Y).

Design brief (anim-vfx-standard; the ranged hit gets a shape that ERUPTS out of the ground under the target):
  FX_FrostBloom  (Staff, arcane/frost cyan)  - 9 straight faceted ice spikes (3 heights) in a ring, radius ~1.1, tallest 2.2
  FX_EmberThorns (Bow, amber ember)          - 8 slim thorns curving OUTWARD, radius ~0.9, tallest 2.0
  FX_SoulFlames  (Grimoire, purple spirit)   - 6 wavy flame tongues that sway in a spiral, tallest 2.3
  FX_CastCircle  (all three, ground)         - flat double ring + 6 notches, radius 1, plane XY (gather circle under the caster)
Thin parts get thickness so they render from both sides.  Blender (x, y, z) -> Roblox (-x, z, y).
"""
import bpy, bmesh, math, os, random

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "RangedBloomFX", "RangedBloomFX.glb")
COLL = "RangedBloomFX"

scn = bpy.data.scenes.get("RangedBloomFX") or bpy.data.scenes.new("RangedBloomFX")
bpy.context.window.scene = scn
old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
scn.collection.children.link(coll)


def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    m.diffuse_color = (*rgb, 1)
    return m


MAT = mat("SFX_Bloom", (0.55, 0.85, 1.0))


def make(name, bm, x=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(MAT)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def spike(bm, cx, cy, base_r, height, lean=(0.0, 0.0), sides=4, twist=0.0):
    """faceted spike: `sides`-gon base at z=0 (radius base_r), tip at height (leaning by `lean` in xy)."""
    ring = []
    for i in range(sides):
        a = twist + i * 2 * math.pi / sides
        ring.append(bm.verts.new((cx + math.cos(a) * base_r, cy + math.sin(a) * base_r, 0)))
    tip = bm.verts.new((cx + lean[0], cy + lean[1], height))
    for i in range(sides):
        bm.faces.new((ring[i], ring[(i + 1) % sides], tip))
    bm.faces.new(list(reversed(ring)))


# ---- frost bloom: ring of straight ice spikes, heights vary 0.9 .. 2.2, a few lean outward
random.seed(7)
bm = bmesh.new()
n = 9
for i in range(n):
    a = i * 2 * math.pi / n + 0.2
    r = 0.95 + 0.25 * (i % 2)
    h = (2.2, 1.4, 1.8, 1.0, 2.0, 1.2, 1.6, 0.9, 1.5)[i]
    lean = (math.cos(a) * 0.25, math.sin(a) * 0.25)
    spike(bm, math.cos(a) * r, math.sin(a) * r, 0.2 + 0.05 * h, h, lean, 5, a)
spike(bm, 0, 0, 0.3, 2.6, (0, 0), 5, 0.4)  # central shard
make("FX_FrostBloom", bm, 0)

# ---- ember thorns: slim thorns curving outward (built as 6-segment bent cones)
bm = bmesh.new()
n = 8
for i in range(n):
    a = i * 2 * math.pi / n
    r0 = 0.45
    h = 2.0 if i % 2 == 0 else 1.35
    segs = 6
    rings = []
    for s in range(segs + 1):
        f = s / segs
        z = h * f
        out = 0.9 * f ** 1.8  # curves outward
        w = 0.17 * (1 - f) ** 0.9 + 0.003
        cx = math.cos(a) * (r0 + out)
        cy = math.sin(a) * (r0 + out)
        vs = []
        for k in range(3):
            b = a + k * 2 * math.pi / 3
            vs.append(bm.verts.new((cx + math.cos(b) * w, cy + math.sin(b) * w, z)))
        rings.append(vs)
    for s in range(segs):
        for k in range(3):
            bm.faces.new((rings[s][k], rings[s][(k + 1) % 3], rings[s + 1][(k + 1) % 3], rings[s + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
make("FX_EmberThorns", bm, 10)

# ---- soul flames: wavy tapered tongues spiralling up (flat ribbons with thickness)
bm = bmesh.new()
n = 6
for i in range(n):
    a = i * 2 * math.pi / n
    h = 2.3 if i % 2 == 0 else 1.6
    segs = 12
    left, right = [], []
    for s in range(segs + 1):
        f = s / segs
        z = h * f
        sway = 0.28 * math.sin(f * math.pi * 2 + a)
        r = 0.7 - 0.25 * f
        cx = math.cos(a + f * 0.9) * r + sway * math.cos(a + 1.57)
        cy = math.sin(a + f * 0.9) * r + sway * math.sin(a + 1.57)
        w = 0.26 * math.sin(math.pi * min(1.0, f * 1.15)) ** 0.8 * (1 - f * 0.6) + 0.004
        tx, ty = -math.sin(a + f * 0.9), math.cos(a + f * 0.9)
        left.append(bm.verts.new((cx - tx * w, cy - ty * w, z)))
        right.append(bm.verts.new((cx + tx * w, cy + ty * w, z)))
    for s in range(segs):
        bm.faces.new((left[s], left[s + 1], right[s + 1], right[s]))
bm.normal_update()
ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
    v.co.x += 0.03
make("FX_SoulFlames", bm, 20)

# ---- cast circle: flat double ring (r 1.0 / 0.82) + 6 outward notches + 6 inner ticks, plane XY, thin
bm = bmesh.new()
SEG = 56
def band(r_out, r_in):
    o = [bm.verts.new((math.cos(i * 2 * math.pi / SEG) * r_out, math.sin(i * 2 * math.pi / SEG) * r_out, 0)) for i in range(SEG)]
    ii = [bm.verts.new((math.cos(i * 2 * math.pi / SEG) * r_in, math.sin(i * 2 * math.pi / SEG) * r_in, 0)) for i in range(SEG)]
    for i in range(SEG):
        j = (i + 1) % SEG
        bm.faces.new((ii[i], ii[j], o[j], o[i]))
band(1.0, 0.94)
band(0.80, 0.77)
for k in range(6):
    a = k * math.pi / 3
    w = 0.07
    p0 = bm.verts.new((math.cos(a - w) * 1.0, math.sin(a - w) * 1.0, 0))
    p1 = bm.verts.new((math.cos(a + w) * 1.0, math.sin(a + w) * 1.0, 0))
    tip = bm.verts.new((math.cos(a) * 1.18, math.sin(a) * 1.18, 0))
    bm.faces.new((p0, p1, tip))
    q0 = bm.verts.new((math.cos(a + math.pi / 6 - 0.05) * 0.77, math.sin(a + math.pi / 6 - 0.05) * 0.77, 0))
    q1 = bm.verts.new((math.cos(a + math.pi / 6 + 0.05) * 0.77, math.sin(a + math.pi / 6 + 0.05) * 0.77, 0))
    qt = bm.verts.new((math.cos(a + math.pi / 6) * 0.55, math.sin(a + math.pi / 6) * 0.55, 0))
    bm.faces.new((q0, q1, qt))
bm.normal_update()
ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
    v.co.z -= 0.03
make("FX_CastCircle", bm, 30)

print("[RANGED BLOOM FX]", [(o.name, tuple(round(v, 2) for v in o.dimensions)) for o in coll.objects])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for o in list(bpy.context.view_layer.objects):
    try:
        o.select_set(False)
    except Exception:
        pass
bpy.context.view_layer.update()
for o in coll.objects:
    try:
        o.select_set(True)
    except Exception as e:
        print("select failed", o.name, e)
saved = {o.name: o.location.copy() for o in coll.objects}
for o in coll.objects:
    o.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in coll.objects:
    o.location = saved[o.name]
print("[RANGED BLOOM FX] exported", OUT)
