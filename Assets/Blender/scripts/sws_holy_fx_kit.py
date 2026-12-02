"""
Aetherspire Online - Dawnguard Sword & Shield basic-attack VFX meshes, HOLY gold-white tone (user 2026-12-03).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sws_holy_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/SwsHolyFX/SwsHolyFX.glb (one MeshPart per object, centred). Authored in STUDS.

Design brief (anim-vfx-standard; sword & shield = a righteous CUT and a SMASH, not the dagger's rake):
  verb: cut / cut / smash      hero shapes: a BROAD light-blade crescent (hits 1-2) and a radiant heater-shield sigil (hit 3)
  colour: holy family  (warm gold body, white-hot core only for instants, pale cream for the long-lived glow)
  FX_HolyBlade     - one wide crescent blade of light, convex edge toward Blender -Y = Roblox -Z (LookVector), radius 4.4, needle tips
  FX_HolyBladeEdge - bright hairline hugging the leading edge (instants only)
  FX_HolyCross     - 4-point holy cross flare (long vertical + horizontal, short diagonals), radius 1, plane XY (impact flash)
  FX_HolyRing      - ring with 12 sun rays pointing outward (radius 1, XY plane): gather ring, impact ring, ground shock
  FX_HolyShield    - heater shield sigil with an engraved cross, 1 stud tall, plane XY facing +Z (bash hero shape)
  FX_HolyFeather   - small feather mote with a spine, 0.9 long along +Z (secondary particles / dissipation)
Thin parts get thickness so they render from both sides (Roblox meshes are single-sided).
Blender (x, y, z) -> Roblox (-x, z, y).
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "SwsHolyFX", "SwsHolyFX.glb")
COLL = "SwsHolyFX"
R0 = 4.4

scn = bpy.data.scenes.get("SwsHolyFX") or bpy.data.scenes.new("SwsHolyFX")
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
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
            break
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = 1.5
    m.diffuse_color = (*rgb, 1)
    return m


GOLD = mat("SFX_Gold", (1.0, 0.72, 0.22))


def make(name, bm, x=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(GOLD)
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


def crescent(bm, radius, half_deg, belly, taper=0.9, notch=0):
    """broad crescent blade: leading (convex) edge on the circle, trailing edge pulled inward by `belly` (fattest mid-way).
    notch > 0 cuts small feather steps into the trailing edge (holy-blade look)."""
    N = 34
    th = math.radians(half_deg)
    outer, inner = [], []
    for i in range(N + 1):
        f = i / N
        a = -th + 2 * th * f
        w = belly * math.sin(math.pi * f) ** taper
        if notch:
            w *= 1.0 - notch * (0.5 + 0.5 * math.cos(f * math.pi * 2 * 5)) * math.sin(math.pi * f)
        outer.append(bm.verts.new((radius * math.sin(a), -radius * math.cos(a), 0)))
        ri = radius - w
        inner.append(bm.verts.new((ri * math.sin(a), -ri * math.cos(a), 0)))
    for i in range(N):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))


# ---- hero blade: a wide crescent + a slim detached echo arc behind it
bm = bmesh.new()
crescent(bm, R0, 66, 0.95, 0.85, 0.22)
crescent(bm, R0 - 1.35, 52, 0.26, 0.9)
thicken(bm, 0.06)
make("FX_HolyBlade", bm, 0)

bm = bmesh.new()
crescent(bm, R0 + 0.02, 66, 0.12, 0.9)
thicken(bm, 0.035)
make("FX_HolyBladeEdge", bm, 10)

# ---- holy cross flare: long vertical/horizontal points (1.0 / 0.72), short diagonals, plane XY
bm = bmesh.new()
c = bm.verts.new((0, 0, 0))
pts = []
for i in range(16):
    a = i * math.pi / 8
    if i % 4 == 0:
        r = 1.0 if i % 8 == 0 else 0.72
    elif i % 4 == 2:
        r = 0.40
    else:
        r = 0.16
    pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
for i in range(16):
    bm.faces.new((c, pts[i], pts[(i + 1) % 16]))
thicken(bm, 0.03)
make("FX_HolyCross", bm, 20)

# ---- sun ring: thin ring (radius 1) + 12 triangular rays pointing outward (to 1.28), plane XY
bm = bmesh.new()
SEG = 48
outer, inner = [], []
for i in range(SEG):
    a = i * 2 * math.pi / SEG
    outer.append(bm.verts.new((math.cos(a) * 1.0, math.sin(a) * 1.0, 0)))
    inner.append(bm.verts.new((math.cos(a) * 0.9, math.sin(a) * 0.9, 0)))
for i in range(SEG):
    j = (i + 1) % SEG
    bm.faces.new((inner[i], inner[j], outer[j], outer[i]))
for k in range(12):
    a = k * 2 * math.pi / 12
    w = 0.06
    p0 = bm.verts.new((math.cos(a - w) * 1.0, math.sin(a - w) * 1.0, 0))
    p1 = bm.verts.new((math.cos(a + w) * 1.0, math.sin(a + w) * 1.0, 0))
    tip = bm.verts.new((math.cos(a) * (1.30 if k % 2 == 0 else 1.16), math.sin(a) * (1.30 if k % 2 == 0 else 1.16), 0))
    bm.faces.new((p0, p1, tip))
thicken(bm, 0.035)
make("FX_HolyRing", bm, 30)

# ---- shield sigil: heater shield OUTLINE (rim band) + a solid cross inside, 1 stud tall, plane XY facing +Z
bm = bmesh.new()
H = 1.0
Wd = 0.42
half = [(Wd, H * 0.5), (Wd, H * 0.12)]
for i in range(1, 10):
    f = i / 10
    half.append((Wd * math.cos(f * math.pi / 2) ** 0.9, H * 0.12 - (H * 0.62) * math.sin(f * math.pi / 2) ** 1.4))
half.append((0.0, -H * 0.5))
pts = [(-Wd, H * 0.5)] + half + [(-x, y) for x, y in reversed(half[1:-1])]
cy0 = 0.03
inner = [(x * 0.74, (y - cy0) * 0.74 + cy0) for x, y in pts]
ov = [bm.verts.new((x, y, 0)) for x, y in pts]
iv = [bm.verts.new((x, y, 0)) for x, y in inner]
for i in range(len(pts)):
    j = (i + 1) % len(pts)
    bm.faces.new((iv[i], iv[j], ov[j], ov[i]))
cw, ch, cs = 0.07, 0.32, 0.10  # arm half-width, half-length, crossbar height offset
cross = [(-cw, ch), (cw, ch), (cw, cs + cw), (ch * 0.72, cs + cw), (ch * 0.72, cs - cw), (cw, cs - cw), (cw, -ch), (-cw, -ch),
         (-cw, cs - cw), (-ch * 0.72, cs - cw), (-ch * 0.72, cs + cw), (-cw, cs + cw)]
cross = [(x, y - 0.06) for x, y in cross]
cv = [bm.verts.new((x, y, 0)) for x, y in cross]
bmesh.ops.triangle_fill(bm, edges=[], use_beauty=False) if False else None
# fan-triangulate the (concave) cross from its centre
cc = bm.verts.new((0, cs - 0.06, 0))
for i in range(len(cv)):
    bm.faces.new((cc, cv[i], cv[(i + 1) % len(cv)]))
thicken(bm, 0.05)
make("FX_HolyShield", bm, 40)

# ---- feather mote: 0.9 long along +Z, leaf shape with a centre spine ridge, thin
bm = bmesh.new()
N = 10
left, mid, right = [], [], []
for i in range(N + 1):
    f = i / N
    z = -0.45 + 0.9 * f
    w = 0.15 * math.sin(math.pi * f ** 0.75) ** 0.9
    left.append(bm.verts.new((-w, 0, z)))
    mid.append(bm.verts.new((0, 0.03, z)))
    right.append(bm.verts.new((w, 0, z)))
for i in range(N):
    bm.faces.new((left[i], left[i + 1], mid[i + 1], mid[i]))
    bm.faces.new((mid[i], mid[i + 1], right[i + 1], right[i]))
bm.normal_update()
ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
    v.co.y -= 0.04
make("FX_HolyFeather", bm, 50)

print("[SWS HOLY FX]", [o.name for o in coll.objects])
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
print("[SWS HOLY FX] exported", OUT)
