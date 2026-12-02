"""
Aetherspire Online - Greatsword basic-attack VFX meshes (crimson, NOT elemental; user 2026-12-02).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sword_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/SwordFX/SwordFX.glb (one MeshPart per object, centred). Authored in STUDS.

Design brief (anim-vfx-standard, sword = CLEAVE, not the spear's thrust):
  verb: cleave   hero shape: a CRESCENT blade-wave (thick belly, needle tips)   colour: crimson family
  FX_Crescent      - arc ribbon, radius 5 (outer/leading edge), +-35 deg wide, belly 1.3 thick, needle tips.
                     Convex edge faces Blender -Y (= Roblox -Z / LookVector). Circle centre = origin (NOT mesh centre):
                     in Roblox the circle centre is at meshCentre + (0,0,(R0+R0*cos35)/2*scale).
  FX_CrescentCore  - same arc, hairline hot edge hugging the leading edge (white-hot core, instants only)
  FX_Shard         - angular 6-vertex shard 0.9 long along +Z, flung as debris / embers
Thin parts get thickness so they render from both sides (Roblox meshes are single-sided).
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "SwordFX", "SwordFX.glb")
COLL = "SwordFX"
R0 = 5.0

scn = bpy.data.scenes.get("SwordFX") or bpy.data.scenes.new("SwordFX")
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


RED = mat("SFX_Crimson", (0.85, 0.1, 0.15))


def make(name, bm, x=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(RED)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def thicken(bm, t):
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.z -= t  # thickness along Z (the mesh is flat in XY)


def crescent(belly, edge_pull, thick, deg):
    """TRUE crescent: outer circle R0 (convex edge toward -Y) minus a larger, shifted inner circle R2 that passes
    through the two tips. `belly` = thickness at the middle, `deg` = half-angle of the tips on the outer circle."""
    bm = bmesh.new()
    N = 30
    th = math.radians(deg)
    h = -R0 + belly                                  # inner circle bottom (y)
    k = R0 * math.cos(th) + h
    R2 = -(R0 ** 2 * math.sin(th) ** 2 + k ** 2) / (2 * k)   # inner circle radius through the tips
    cy = h + R2                                      # inner circle centre y
    phi = math.asin(R0 * math.sin(th) / R2)
    outer, inner = [], []
    for i in range(N + 1):
        f = i / N
        a = -th + 2 * th * f
        b2 = -phi + 2 * phi * f
        outer.append(bm.verts.new((R0 * math.sin(a), -R0 * math.cos(a), 0)))
        inner.append(bm.verts.new((R2 * math.sin(b2), cy - R2 * math.cos(b2), 0)))
    for i in range(N):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))
    thicken(bm, thick)
    return bm


# real crescent-moon proportions: arc +-65 deg, belly 1.7 on R 5, inner circle R~9 (a real crescent moon), needle tips. Code scales UNIFORMLY only.
make("FX_Crescent", crescent(1.7, 0, 0.06, 65), 0)        # body
make("FX_CrescentCore", crescent(0.45, 0, 0.04, 65), 14)  # white-hot leading edge
make("FX_CrescentGlow", crescent(2.3, 0, 0.04, 68), 21)   # soft outer halo (a bit fatter + longer)

# ---- slash ring: 3 sharp blade arcs around a ring (radius 1, XY plane, axis +Z) - the "swirl" of the cleave, counterpart of FX_WindRing
bm = bmesh.new()
SEG = 16
for kk in range(3):
    a0 = kk * 2 * math.pi / 3
    span = 2 * math.pi / 3 * 0.82
    outer, inner = [], []
    for i in range(SEG + 1):
        f = i / SEG
        a = a0 + f * span
        w = 0.20 * math.sin(math.pi * f) ** 0.6 + 0.004
        outer.append(bm.verts.new((math.cos(a) * (1.0 + w * 0.35), math.sin(a) * (1.0 + w * 0.35), 0)))
        inner.append(bm.verts.new((math.cos(a) * (1.0 - w), math.sin(a) * (1.0 - w), 0)))
    for i in range(SEG):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))
thicken(bm, 0.035)
make("FX_SlashRing", bm, 28)

# ---- slash cone: open burst cone with a JAGGED rim (r 0.5 -> 1.2/1.7 alternating), length 1 along +Z, counterpart of FX_WindCone
bm = bmesh.new()
S2 = 18
r0v = [bm.verts.new((0.5 * math.cos(i * 2 * math.pi / S2), 0.5 * math.sin(i * 2 * math.pi / S2), -0.5)) for i in range(S2)]
r1v = [bm.verts.new(((1.75 if i % 2 == 0 else 1.1) * math.cos(i * 2 * math.pi / S2), (1.75 if i % 2 == 0 else 1.1) * math.sin(i * 2 * math.pi / S2), 0.5)) for i in range(S2)]
for i in range(S2):
    bm.faces.new((r0v[i], r0v[(i + 1) % S2], r1v[(i + 1) % S2], r1v[i]))
thicken(bm, 0.04)
make("FX_SlashCone", bm, 35)

# shard: elongated faceted diamond along +Z
bm = bmesh.new()
top = bm.verts.new((0, 0, 0.45))
bot = bm.verts.new((0, 0, -0.45))
ring = [bm.verts.new(p) for p in ((0.16, 0, 0.1), (0, 0.07, 0.0), (-0.16, 0, -0.05), (0, -0.07, 0.05))]
for i in range(4):
    a, b = ring[i], ring[(i + 1) % 4]
    bm.faces.new((a, b, top))
    bm.faces.new((b, a, bot))
make("FX_Shard", bm, 42)

print("[SWORD FX]", [o.name for o in coll.objects])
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
        print('select failed', o.name, e)
saved = {o.name: o.location.copy() for o in coll.objects}
for o in coll.objects:
    o.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in coll.objects:
    o.location = saved[o.name]
print("[SWORD FX] exported", OUT)
