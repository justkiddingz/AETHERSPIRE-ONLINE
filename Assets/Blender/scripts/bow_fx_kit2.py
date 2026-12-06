"""
Aetherspire Online - Stormcaller Bow VFX kit 2 (user 2026-12-05: bow effects should reach the dagger's level - more hero SHAPES,
accent colours by skill type, "not too much, not over the top").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/bow_fx_kit2.py", encoding="utf-8").read())
Exports Assets/Blender/BowFX/BowFX2.glb (one MeshPart per object, centred). Authored in STUDS, long axis +Z (-> Roblox +Y).

Design brief (anim-vfx-standard; bow = ARCHERY: feathers, fletching, barbed heads - never a crescent, never lightning):
  FX_Feather     - one slim curved feather 3.2 long: spine + two swept vanes with 5 notches each side (release fans, drifting dissipation)
  FX_FeatherFan  - 5 feathers fanned 70 deg from one root (a WING of light): hawk, release flare, sprint ribbon head
  FX_Quill       - mini arrow 1.6 long (square shaft, barbed head, 3 fins): volleys, rain, light needles that stay readable
  FX_BarbHook    - hooked barb 1.1 long (serrated back, curl at the tip): bleed marks, stuck arrows, serrated arrow
  FX_Reticle     - flat sight mark: ring r1 with 4 gaps + 4 inward chevrons: lock-on / focus / aim (plane XY)
  FX_PinSpike    - ground bind spike cluster: 3 leaning thorns around a collar (plane XY base, up +Z): pinning / bind accent
Colour is applied in game (Neon + family colour); the preview paints each shape in its intended accent.
Blender (x, y, z) -> Roblox (-x, z, y).
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "BowFX", "BowFX2.glb")
COLL = "BowFX2"

scn = bpy.data.scenes.get("BowFX2") or bpy.data.scenes.new("BowFX2")
bpy.context.window.scene = scn
old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
scn.collection.children.link(coll)


def mat(name, rgb, emit=1.2):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
            break
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


M_SKY = mat("B2_Sky", (0.43, 0.67, 1.0))
M_BLUE = mat("B2_Blue", (0.11, 0.24, 0.69))
M_RED = mat("B2_Red", (1.0, 0.28, 0.33))
M_GREEN = mat("B2_Green", (0.35, 0.95, 0.65))
M_GOLD = mat("B2_Gold", (1.0, 0.82, 0.4))
M_SILVER = mat("B2_Silver", (0.85, 0.92, 1.0))


def make(name, bm, x, m):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def thicken(bm, t, axis="y"):
    """give a flat sheet thickness (Roblox meshes are single-sided): extrude the whole sheet along -axis."""
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        if axis == "y":
            v.co.y -= t
        else:
            v.co.z -= t


def feather_geom(bm, length=3.2, width=0.24, bend=0.8, notches=5, ox=0.0, oy=0.0, rot=0.0, scale=1.0):
    """flat feather in the XZ plane (spine along +Z, curving toward +X by `bend`), swept vanes with notches."""
    N = 14
    left, right, spine = [], [], []
    for i in range(N + 1):
        f = i / N
        z = length * f
        x = bend * f * f * length * 0.35
        # vane width: swells in the first third then tapers to the tip
        w = width * math.sin(math.pi * min(1.0, f * 1.12) ** 0.8) ** 0.9
        # notches: periodic bites on both vanes (outer part only)
        bite = 0.0
        if 0.28 < f < 0.97:
            bite = 0.32 * max(0.0, math.sin(f * notches * math.pi * 2 / 0.7 * 0.5)) ** 2
        wl = max(0.004, w * (1 - bite))
        wr = max(0.004, w * (1 - 0.8 * bite))
        spine.append((x, z))
        left.append((x - wl, z - 0.05 * w))
        right.append((x + wr, z + 0.05 * w))

    def T(p):
        x, z = p
        x, z = x * scale, z * scale
        c, s = math.cos(rot), math.sin(rot)
        return (ox + x * c - z * s, oy, x * s + z * c)

    L = [bm.verts.new(T(p)) for p in left]
    R = [bm.verts.new(T(p)) for p in right]
    S = [bm.verts.new(T(p)) for p in spine]
    for i in range(N):
        bm.faces.new((L[i], L[i + 1], S[i + 1], S[i]))
        bm.faces.new((S[i], S[i + 1], R[i + 1], R[i]))


def ring_loft(bm, rings, sides=4, ox=0.0, oy=0.0):
    vs = []
    for i, (z, r) in enumerate(rings):
        if r <= 1e-6:
            vs.append([bm.verts.new((ox, oy, z))])
        else:
            vs.append([bm.verts.new((ox + r * math.cos(k * 2 * math.pi / sides + math.pi / sides),
                                     oy + r * math.sin(k * 2 * math.pi / sides + math.pi / sides), z)) for k in range(sides)])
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


# ---- FX_Feather
bm = bmesh.new()
feather_geom(bm)
thicken(bm, 0.03)
make("FX_Feather", bm, 0, M_SKY)

# ---- FX_FeatherFan: 5 feathers from one root, fanned 70 deg, outer ones shorter
bm = bmesh.new()
for k in range(5):
    a = math.radians((k - 2) * 24)
    sc = 1.0 - 0.14 * abs(k - 2)
    feather_geom(bm, length=3.0, width=0.2, bend=(0.5 if k > 2 else -0.5 if k < 2 else 0.0), rot=-a, scale=sc)
thicken(bm, 0.03)
make("FX_FeatherFan", bm, 5, M_GOLD)

# ---- FX_Quill: mini arrow, tip +Z. shaft -0.8..0.5, barbed head 0.45..0.8, 3 fins at the tail
bm = bmesh.new()
ring_loft(bm, [(-0.85, 0.035), (0.45, 0.035), (0.58, 0.11), (0.74, 0.06), (1.0, 0.0)], sides=4)
for k in range(3):
    a = k * 2 * math.pi / 3
    ca, sa = math.cos(a), math.sin(a)
    bm.faces.new([bm.verts.new((ca * 0.03, sa * 0.03, -0.85)), bm.verts.new((ca * 0.03, sa * 0.03, -0.45)),
                  bm.verts.new((ca * 0.24, sa * 0.24, -0.62)), bm.verts.new((ca * 0.24, sa * 0.24, -0.98))])
make("FX_Quill", bm, 9, M_SKY)

# ---- FX_BarbHook: hooked barb, tip +Z, serrated back (3 teeth), curl at the tip toward +X
bm = bmesh.new()
pts_f, pts_b = [], []
N = 10
for i in range(N + 1):
    f = i / N
    z = 1.1 * f
    x = 0.28 * f ** 2.2                     # curl
    w = 0.13 * (1 - f) ** 0.7 + 0.004
    tooth = 0.09 * (1 if (i % 3 == 1 and 2 < i < 10) else 0)
    pts_f.append(bm.verts.new((x - w, 0, z)))
    pts_b.append(bm.verts.new((x + w + tooth, 0, z)))
for i in range(N):
    bm.faces.new((pts_f[i], pts_f[i + 1], pts_b[i + 1], pts_b[i]))
thicken(bm, 0.05)
make("FX_BarbHook", bm, 12, M_RED)

# ---- FX_Reticle: flat sight, ring r1 (4 gaps) + 4 inward chevrons, plane XY
bm = bmesh.new()
SEG = 48
for q in range(4):
    base = q * math.pi / 2
    a0, a1 = base + 0.22, base + math.pi / 2 - 0.22
    steps = 10
    for i in range(steps):
        t0 = a0 + (a1 - a0) * i / steps
        t1 = a0 + (a1 - a0) * (i + 1) / steps
        bm.faces.new((bm.verts.new((math.cos(t0) * 0.93, math.sin(t0) * 0.93, 0)), bm.verts.new((math.cos(t1) * 0.93, math.sin(t1) * 0.93, 0)),
                      bm.verts.new((math.cos(t1) * 1.03, math.sin(t1) * 1.03, 0)), bm.verts.new((math.cos(t0) * 1.03, math.sin(t0) * 1.03, 0))))
for q in range(4):
    a = q * math.pi / 2 + math.pi / 4
    c, s = math.cos(a), math.sin(a)
    p, n = (-s, c), (c, s)
    tip = (c * 0.52, s * 0.52)
    b1 = (c * 0.78 + p[0] * 0.1, s * 0.78 + p[1] * 0.1)
    b2 = (c * 0.78 - p[0] * 0.1, s * 0.78 - p[1] * 0.1)
    bm.faces.new((bm.verts.new((*tip, 0)), bm.verts.new((*b2, 0)), bm.verts.new((*b1, 0))))
thicken(bm, 0.03, "z")
make("FX_Reticle", bm, 16, M_SILVER)

# ---- FX_PinSpike: collar + 3 leaning thorns, base on XY, up = +Z
bm = bmesh.new()
for k in range(3):
    a = k * 2 * math.pi / 3 + 0.3
    lean = 0.28
    bx, by = math.cos(a) * 0.32, math.sin(a) * 0.32
    ring_loft(bm, [(0.0, 0.13), (0.55, 0.075), (1.15, 0.0)], sides=4, ox=bx, oy=by)
    # lean the thorn outward: shear the top verts
    # (done after the loft by moving the apex)
for v in bm.verts:
    if abs(v.co.z - 1.15) < 1e-4:
        r = math.hypot(v.co.x, v.co.y)
        if r > 1e-6:
            v.co.x += v.co.x / r * 0.28
            v.co.y += v.co.y / r * 0.28
    elif abs(v.co.z - 0.55) < 1e-4:
        r = math.hypot(v.co.x, v.co.y)
        if r > 0.2:
            v.co.x += v.co.x / r * 0.1
            v.co.y += v.co.y / r * 0.1
make("FX_PinSpike", bm, 21, M_GREEN)

print("[BOW FX2]", [o.name for o in coll.objects])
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
print("[BOW FX2] exported", OUT)
