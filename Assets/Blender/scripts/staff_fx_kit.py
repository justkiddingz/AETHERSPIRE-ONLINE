"""
Aetherspire Online - Aether Staff cast VFX meshes (ARCANE / FROST cyan; user 2026-12-02 chose "ฟ้าครามเย็น").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/staff_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/StaffFX/StaffFX.glb (one MeshPart per object, centred). Authored in STUDS.

Design brief (anim-vfx-standard; staff = CAST / HURL a ball of power, not a cut (sword/daggers) and not a pierce (spear/bow)):
  verb: gather -> hurl     hero shape: an ARCANE ORB - a faceted frost-crystal shell round a bright core, trailing a crystal comet tail
  colour: cool arcane cyan family (deep blue body, cyan glow, white only for the core/flash instants)
  FX_OrbShell - spiky faceted crystal geode, radius 1 (alternate vertices pushed out = a "frozen star"); closed solid
  FX_OrbCore  - small faceted core, radius 0.6, white-cyan (the bright heart)
  FX_Tail     - 6-sided faceted comet tail along +Z (Roblox +Y), head radius 0.55 at z=0 tapering to a needle at z=3.0
  FX_RuneRing - broken ring of 6 arcs with outward teeth (radius 1, XY plane): stage 1 gather ring + stage 4 impact ring
  FX_Star     - flat 6-point frost-flake star (long 1.0 / short 0.34), plane XY: the impact flash facing the camera
  FX_Shard    - elongated hexagonal crystal shard 1 long along +Z: dissipation debris
Blender (x, y, z) -> Roblox (-x, z, y): flat meshes lie in Blender XY = Roblox XZ, thickness Blender Z = Roblox Y.
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "StaffFX", "StaffFX.glb")
COLL = "StaffFX"

scn = bpy.data.scenes.get("StaffFX") or bpy.data.scenes.new("StaffFX")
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


FROST = mat("SFX_Frost", (0.35, 0.8, 1.0))


def make(name, bm, x=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(FROST)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def thicken(bm, t):
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.z -= t


def geode(radius, spike, subdiv=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    # original 12 icosahedron vertices (valence 5) = spikes; the in-between vertices stay on the sphere (a faceted frozen star)
    for v in bm.verts:
        if len(v.link_edges) == 5:
            v.co *= spike
    return bm


make("FX_OrbShell", geode(1.0, 1.5), 0)
make("FX_OrbCore", geode(0.6, 1.0, 1), 4)

# ---- comet tail: 6-sided faceted cone, head radius 0.55 at z=0, needle tip at z=3.0 (with a slight twist = crystal look)
bm = bmesh.new()
SIDES = 6
rings = [(0.0, 0.55), (0.7, 0.42), (1.5, 0.24), (2.3, 0.1)]
verts = []
for zi, (z, r) in enumerate(rings):
    verts.append([bm.verts.new((r * math.cos(k * 2 * math.pi / SIDES + zi * 0.25), r * math.sin(k * 2 * math.pi / SIDES + zi * 0.25), z)) for k in range(SIDES)])
tip = bm.verts.new((0, 0, 3.0))
for zi in range(len(rings) - 1):
    for k in range(SIDES):
        bm.faces.new((verts[zi][k], verts[zi][(k + 1) % SIDES], verts[zi + 1][(k + 1) % SIDES], verts[zi + 1][k]))
for k in range(SIDES):
    bm.faces.new((verts[-1][k], verts[-1][(k + 1) % SIDES], tip))
bm.faces.new(list(reversed(verts[0])))  # head cap (hidden inside the orb)
make("FX_Tail", bm, 8)

# ---- rune ring: 6 arc segments with gaps, each carrying an outward tooth; radius 1, XY plane, axis +Z
bm = bmesh.new()
SEG = 8
for kk in range(6):
    a0 = kk * math.pi / 3 + 0.08
    span = math.pi / 3 * 0.72
    outer, inner = [], []
    for i in range(SEG + 1):
        a = a0 + span * i / SEG
        outer.append(bm.verts.new((math.cos(a) * 1.06, math.sin(a) * 1.06, 0)))
        inner.append(bm.verts.new((math.cos(a) * 0.9, math.sin(a) * 0.9, 0)))
    for i in range(SEG):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))
    am = a0 + span / 2  # outward tooth at the middle of the arc
    t0 = bm.verts.new((math.cos(am - 0.1) * 1.06, math.sin(am - 0.1) * 1.06, 0))
    t1 = bm.verts.new((math.cos(am + 0.1) * 1.06, math.sin(am + 0.1) * 1.06, 0))
    t2 = bm.verts.new((math.cos(am) * 1.3, math.sin(am) * 1.3, 0))
    bm.faces.new((t0, t1, t2))
thicken(bm, 0.04)
make("FX_RuneRing", bm, 14)

# ---- frost star: flat 6-point flake (long spikes 1.0 at k*60 deg, short 0.34 between, narrow waist 0.2)
bm = bmesh.new()
c = bm.verts.new((0, 0, 0))
pts = []
for i in range(24):
    a = i * math.pi / 12
    m = i % 4
    r = 1.0 if i % 4 == 0 and (i // 4) % 1 == 0 else 0.0
    if i % 4 == 0:
        r = 1.0 if (i // 4) % 1 == 0 else 0.34
    elif i % 4 == 2:
        r = 0.34
    else:
        r = 0.2
    pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
for i in range(24):
    bm.faces.new((c, pts[i], pts[(i + 1) % 24]))
thicken(bm, 0.03)
make("FX_Star", bm, 20)

# ---- shard: hexagonal bipyramid 1 long along z (crystal debris), widest at 35% of its length
bm = bmesh.new()
mid = [bm.verts.new((0.13 * math.cos(k * math.pi / 3), 0.13 * math.sin(k * math.pi / 3), -0.15)) for k in range(6)]
a_ = bm.verts.new((0, 0, -0.5))
b_ = bm.verts.new((0, 0, 0.5))
for k in range(6):
    bm.faces.new((mid[k], mid[(k + 1) % 6], b_))
    bm.faces.new((mid[(k + 1) % 6], mid[k], a_))
make("FX_Shard", bm, 26)

print("[STAFF FX]", [o.name for o in coll.objects])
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
print("[STAFF FX] exported", OUT)
