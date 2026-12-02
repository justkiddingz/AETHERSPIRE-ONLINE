"""
Aetherspire Online - Nightfang dual dagger basic-attack VFX meshes (SHADOW / black tone; user 2026-12-02).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/dagger_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/DaggerFX/DaggerFX.glb (one MeshPart per object, centred). Authored in STUDS.

Design brief (anim-vfx-standard; daggers = SLICE, not the sword's cleave and not the spear's pierce):
  verb: slice / rake     hero shape: a CLAW RAKE - three parallel needle-tipped crescent strands, outer strand longest
  colour: shadow family  (black body, a thin violet rim only where the shape must read on dark ground)
  FX_Claw       - 3 strands, outer radius 4.2 (leading/convex edge toward Blender -Y = Roblox -Z = LookVector), tips needle sharp
  FX_ClawCore   - hairline hugging the outer strand (the lit rim; instants/limited area only)
  FX_FangRing   - ring of 4 curved fangs (radius 1, XY plane, axis +Z): stage 1 gather ring + stage 4 impact ring
  FX_Burst      - flat 8-point claw star (long/short spikes) for the impact flash, radius 1
  FX_Wisp       - small curved teardrop, 0.9 long: secondary particles / dissipation debris
Thin parts get thickness so they render from both sides (Roblox meshes are single-sided).
Blender (x, y, z) -> Roblox (-x, z, y): meshes are flat in Blender XY = Roblox XZ, thickness Blender Z = Roblox Y.
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "DaggerFX", "DaggerFX.glb")
COLL = "DaggerFX"
R0 = 4.2

scn = bpy.data.scenes.get("DaggerFX") or bpy.data.scenes.new("DaggerFX")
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


SHADOW = mat("SFX_Shadow", (0.05, 0.03, 0.09))


def make(name, bm, x=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(SHADOW)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def thicken(bm, t):
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.z -= t


def strand(bm, radius, half_deg, belly, skew=0.0):
    """needle-tipped crescent ribbon on a circle of `radius` (convex = leading edge at the outside).
    skew > 0 moves the thickest point toward +angle (a raked, hooked look)."""
    N = 28
    th = math.radians(half_deg)
    outer, inner = [], []
    for i in range(N + 1):
        f = i / N
        a = -th + 2 * th * f
        g = f ** (1.0 - skew) if skew else f
        w = belly * math.sin(math.pi * g) ** 0.85
        outer.append(bm.verts.new((radius * math.sin(a), -radius * math.cos(a), 0)))
        ri = radius - w
        inner.append(bm.verts.new((ri * math.sin(a), -ri * math.cos(a), 0)))
    for i in range(N):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))


def claw(r0, scale_belly=1.0, thick=0.05):
    bm = bmesh.new()
    # outer strand longest and fattest, inner strands shorter / thinner and slightly behind (claw rake)
    for i, (dr, deg, belly, skew) in enumerate(((0.0, 62, 0.46, 0.25), (-0.62, 52, 0.34, 0.25), (-1.22, 42, 0.24, 0.25))):
        strand(bm, r0 + dr, deg, belly * scale_belly, skew)
    thicken(bm, thick)
    return bm


make("FX_Claw", claw(R0), 0)
bmc = bmesh.new()
strand(bmc, R0 + 0.02, 62, 0.11, 0.25)
thicken(bmc, 0.035)
make("FX_ClawCore", bmc, 10)

# ---- fang ring: 4 curved fangs round a ring (radius 1, XY plane, axis +Z); fat at the root, needle at the tip, all same turning direction
bm = bmesh.new()
SEG = 14
for kk in range(4):
    a0 = kk * math.pi / 2
    span = math.pi / 2 * 0.86
    outer, inner = [], []
    for i in range(SEG + 1):
        f = i / SEG
        a = a0 + f * span
        w = 0.24 * (1 - f) ** 0.9 * math.sin(math.pi * min(1.0, f * 6 + 0.0001) / 2) + 0.004
        outer.append(bm.verts.new((math.cos(a) * (1.0 + w * 0.3), math.sin(a) * (1.0 + w * 0.3), 0)))
        inner.append(bm.verts.new((math.cos(a) * (1.0 - w), math.sin(a) * (1.0 - w), 0)))
    for i in range(SEG):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))
thicken(bm, 0.035)
make("FX_FangRing", bm, 20)

# ---- burst: flat 8-point claw star, radius 1 (long spikes 1.0, short 0.34), plane XY
bm = bmesh.new()
c = bm.verts.new((0, 0, 0))
pts = []
for i in range(16):
    a = i * math.pi / 8
    r = 1.0 if i % 4 == 0 else (0.62 if i % 4 == 2 else 0.30)
    if i % 2 == 1:
        r = 0.22
    pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
for i in range(16):
    bm.faces.new((c, pts[i], pts[(i + 1) % 16]))
thicken(bm, 0.03)
make("FX_Burst", bm, 28)

# ---- wisp: small curved teardrop 0.9 long along +Z (a shadow shard)
bm = bmesh.new()
N = 10
left, right = [], []
for i in range(N + 1):
    f = i / N
    z = -0.45 + 0.9 * f
    bend = 0.16 * math.sin(math.pi * f)
    w = 0.13 * math.sin(math.pi * f ** 0.7) ** 0.9
    left.append(bm.verts.new((bend - w, 0, z)))
    right.append(bm.verts.new((bend + w, 0, z)))
for i in range(N):
    bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
# thickness along Y for this one (mesh lies in XZ)
bm.normal_update()
ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
    v.co.y -= 0.03
make("FX_Wisp", bm, 35)

print("[DAGGER FX]", [o.name for o in coll.objects])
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
print("[DAGGER FX] exported", OUT)
