"""
Aetherspire Online - Stormcaller Bow basic-attack VFX meshes (AMBER / EMBER; user 2026-12-02 chose "ส้มอำพัน").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/bow_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/BowFX/BowFX.glb (one MeshPart per object, centred). Authored in STUDS.

Design brief (anim-vfx-standard; bow = DRAW -> LOOSE, a precise fast bolt; not a cut, not a lob):
  verb: loose / pierce      hero shape: an EMBER ARROW - a faceted needle lance with a leaf head and three fletch fins, trailing a flame-tongue streamer
  colour: amber family (deep ember body, amber glow, cream-white only for the core / flash instants)
  FX_ArrowLance - 5 studs long along +Z (Roblox +Y), tip at +Z: square shaft, leaf-shaped head, 3 fins at the tail
  FX_EmberTail  - flame-tongue streamer, two crossed ribbons, head at z=0 (width 0.55) waving to a needle at z=4.2 (use behind the arrow)
  FX_EmberRing  - ring radius 1 (XY) with 8 inward ticks: stage 1 nock/gather ring + stage 4 impact ring
  FX_Flare      - flat 4-point sparkle (long 1.0 on the axes, short 0.3 diagonals), plane XY: impact flash facing the camera
  FX_Cinder     - small flat rhombus 0.8 long along +Z: sparks / debris
Blender (x, y, z) -> Roblox (-x, z, y): flat meshes lie in Blender XY = Roblox XZ, thickness = Blender Z = Roblox Y.
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "BowFX", "BowFX.glb")
COLL = "BowFX"

scn = bpy.data.scenes.get("BowFX") or bpy.data.scenes.new("BowFX")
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


AMBER = mat("BFX_Amber", (1.0, 0.55, 0.12))


def make(name, bm, x=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(AMBER)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def thicken(bm, t, axis="z"):
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        if axis == "z":
            v.co.z -= t
        else:
            v.co.y -= t


def ring_loft(bm, rings, sides=4, twist=0.0):
    """rings = [(z, radius)], closed prism with caps at the first / last ring (radius 0 = a point)."""
    vs = []
    for i, (z, r) in enumerate(rings):
        if r <= 1e-6:
            vs.append([bm.verts.new((0, 0, z))])
        else:
            vs.append([bm.verts.new((r * math.cos(k * 2 * math.pi / sides + math.pi / sides + twist * i),
                                     r * math.sin(k * 2 * math.pi / sides + math.pi / sides + twist * i), z)) for k in range(sides)])
    for i in range(len(vs) - 1):
        a, b = vs[i], vs[i + 1]
        for k in range(sides):
            k2 = (k + 1) % sides
            if len(a) == 1:
                bm.faces.new((a[0], b[k2], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[k2], b[0]))
            else:
                bm.faces.new((a[k], a[k2], b[k2], b[k]))
    if len(vs[0]) > 1:
        bm.faces.new(list(reversed(vs[0])))
    if len(vs[-1]) > 1:
        bm.faces.new(vs[-1])


# ---- arrow lance: tip +Z. shaft z -2.2..1.2, leaf head 1.1..2.5, fins at the tail
bm = bmesh.new()
ring_loft(bm, [(-2.3, 0.07), (1.15, 0.07), (1.5, 0.21), (1.85, 0.12), (2.5, 0.0)], sides=4)
for k in range(3):
    a = k * 2 * math.pi / 3
    ca, sa = math.cos(a), math.sin(a)
    f = [bm.verts.new((ca * 0.05, sa * 0.05, -2.3)), bm.verts.new((ca * 0.05, sa * 0.05, -1.55)),
         bm.verts.new((ca * 0.42, sa * 0.42, -1.75)), bm.verts.new((ca * 0.42, sa * 0.42, -2.55))]
    bm.faces.new(f)
make("FX_ArrowLance", bm, 0)

# ---- ember tail: two crossed flame-tongue ribbons along +Z (head at z=0)
bm = bmesh.new()
N = 12
for cross in (0, 1):
    left, right = [], []
    for i in range(N + 1):
        f = i / N
        z = 4.2 * f
        w = 0.28 * (1 - f) ** 0.8 * (1 - 0.35 * math.sin(f * 9)) + 0.003
        wave = 0.18 * math.sin(f * 7 + cross * 1.7) * f
        if cross == 0:
            left.append(bm.verts.new((wave - w, 0, z)))
            right.append(bm.verts.new((wave + w, 0, z)))
        else:
            left.append(bm.verts.new((0, wave - w, z)))
            right.append(bm.verts.new((0, wave + w, z)))
    for i in range(N):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
make("FX_EmberTail", bm, 8)

# ---- ember ring: radius 1, XY, 8 inward ticks
bm = bmesh.new()
SEG = 32
outer = [bm.verts.new((math.cos(i * 2 * math.pi / SEG) * 1.05, math.sin(i * 2 * math.pi / SEG) * 1.05, 0)) for i in range(SEG)]
inner = [bm.verts.new((math.cos(i * 2 * math.pi / SEG) * 0.92, math.sin(i * 2 * math.pi / SEG) * 0.92, 0)) for i in range(SEG)]
for i in range(SEG):
    j = (i + 1) % SEG
    bm.faces.new((inner[i], inner[j], outer[j], outer[i]))
for k in range(8):
    a = k * math.pi / 4
    t0 = bm.verts.new((math.cos(a - 0.09) * 0.92, math.sin(a - 0.09) * 0.92, 0))
    t1 = bm.verts.new((math.cos(a + 0.09) * 0.92, math.sin(a + 0.09) * 0.92, 0))
    t2 = bm.verts.new((math.cos(a) * 0.66, math.sin(a) * 0.66, 0))
    bm.faces.new((t0, t2, t1))
thicken(bm, 0.04)
make("FX_EmberRing", bm, 14)

# ---- flare: 4-point sparkle
bm = bmesh.new()
c = bm.verts.new((0, 0, 0))
pts = []
for i in range(16):
    a = i * math.pi / 8
    m = i % 4
    r = 1.0 if m == 0 else (0.3 if m == 2 else 0.14)
    pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
for i in range(16):
    bm.faces.new((c, pts[i], pts[(i + 1) % 16]))
thicken(bm, 0.03)
make("FX_Flare", bm, 20)

# ---- cinder: flat rhombus 0.8 long along +Z with a slight bend
bm = bmesh.new()
a_ = bm.verts.new((0, 0, -0.4))
l_ = bm.verts.new((-0.09, 0, -0.1))
r_ = bm.verts.new((0.09, 0, -0.1))
m_ = bm.verts.new((0.03, 0, 0.12))
b_ = bm.verts.new((0.07, 0, 0.4))
bm.faces.new((a_, r_, m_, l_))
bm.faces.new((l_, m_, r_, bm.verts.new((0.0, 0, 0.0))))  # (tiny overlap keeps one welded surface)
bm.faces.new((l_, m_, b_, bm.verts.new((-0.0, 0, 0.0))))
thicken(bm, 0.04, "y")
make("FX_Cinder", bm, 26)

print("[BOW FX]", [o.name for o in coll.objects])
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
print("[BOW FX] exported", OUT)
