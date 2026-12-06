"""
Aetherspire Online - Galewind SPEAR skill VFX kit (user 2026-12-05: "ปั้น mesh ได้เลย").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/spear_skill_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/SpearSkillFX/SpearSkillFX.glb (one MeshPart per object, centred). Authored in STUDS.
Axes: long meshes run along +Z (-> Roblox +Y, use alongY); flat meshes lie in the XY plane (normal +Z -> Roblox +Y),
pointing toward Blender -Y (= Roblox -Z = LookVector). Blender (x, y, z) -> Roblox (-x, z, y).

Design brief (anim-vfx-standard; spear = WIND: pointed straight lines, needles, piercing; never the sword's crescents or the staff's crystals):
  FX_SpLance     faceted wind lance 10 long, leaf head 2.2 + shaft + 3 tail fins, tip +Z (Gale Lunge / Pinning Thrust / Rending Flurry finisher / Skyfall)
  FX_SpShadow    flat spear silhouette 9 long in the XZ plane, normal Y, thin (Razor Gale afterimages: many, fast, fading)
  FX_SpRing      flat ring r1 with 16 outward spear points (ground shock: Skyfall, Pin, landing)
  FX_SpSwirl     1.6-turn tapered spiral band round Z, r1, 6 tall (wind wrapped on the spear / Keen Point / Storm Avatar)
  FX_SpSweep     300 deg tapered wind band r1, sharp at the leading end, three needle tips (Cyclone Sweep)
  FX_SpBurst     impact star: 8 flat spikes + 4 cone spikes (flash on a hit)
  FX_SpFan       90 deg fan toward -Y, apex origin, 7 needle blades r1 (Razor Gale cone ground mark)
  FX_SpWall      cylinder wall of 18 pointed blade strips r1, 1 tall (Gale Wall; scale Y = height)
  FX_SpChevron   3 stacked chevrons pointing -Y (dash / vault speed lines)
  FX_SpShard     small faceted needle chip 0.6 long (debris / sparks)
Thin parts get thickness so they render from both sides (Roblox meshes are single-sided).
"""
import bpy, bmesh, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "SpearSkillFX", "SpearSkillFX.glb")
COLL = "SpearSkillFX"

scn = bpy.data.scenes.get(COLL) or bpy.data.scenes.new(COLL)
bpy.context.window.scene = scn
old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
scn.collection.children.link(coll)


def mat(name, rgb, emit=1.4):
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


M_GREEN = mat("SpK_Green", (0.43, 0.92, 0.59))
M_CORE = mat("SpK_Core", (0.92, 1.0, 0.95))

_slot = [0]


def place(name, bm, m, width):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (_slot[0], 0, 0)
    _slot[0] += width
    return ob


def thicken(bm, t, axis="z"):
    """give a flat sheet thickness: extrude the whole sheet along -axis"""
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        if axis == "z":
            v.co.z -= t
        elif axis == "y":
            v.co.y -= t
        else:
            v.co.x -= t


def poly(bm, pts, z=0.0):
    bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts])


def loft(bm, rings):
    """rings = [(z, [(x, y), ...])] each ring the same vertex count (one point = apex); closed caps"""
    vs = []
    for z, pts in rings:
        if len(pts) == 1:
            vs.append([bm.verts.new((pts[0][0], pts[0][1], z))])
        else:
            vs.append([bm.verts.new((p[0], p[1], z)) for p in pts])
    for i in range(len(vs) - 1):
        a, b = vs[i], vs[i + 1]
        n = max(len(a), len(b))
        for k in range(n):
            k2 = (k + 1) % n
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


def diamond(rx, ry):
    return [(rx, 0), (0, ry), (-rx, 0), (0, -ry)]


# ---------------------------------------------------------------- FX_SpLance
bm = bmesh.new()
loft(bm, [
    (0.0, [(0.0, 0.0)]),                      # tail point
    (0.8, diamond(0.10, 0.10)),
    (5.6, diamond(0.17, 0.17)),               # shaft
    (6.9, diamond(0.20, 0.20)),               # shaft end / socket
    (7.4, diamond(0.62, 0.22)),               # leaf head, widest
    (8.9, diamond(0.34, 0.14)),
    (10.0, [(0.0, 0.0)]),                     # tip
])
# three tail fins (thin closed diamonds standing out of the tail end), z 0.4..3.0
for ang in (90, 210, 330):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    tx, ty = -sa * 0.05, ca * 0.05
    prof = [(0.0, 0.4), (0.62, 1.6), (0.0, 3.0), (0.14, 1.6)]
    lo = [bm.verts.new((ca * r - tx, sa * r - ty, z)) for r, z in prof]
    hi = [bm.verts.new((ca * r + tx, sa * r + ty, z)) for r, z in prof]
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new((lo[k], lo[k2], hi[k2], hi[k]))
bm.verts.ensure_lookup_table()
place("FX_SpLance", bm, M_GREEN, 4)

# ---------------------------------------------------------------- FX_SpShadow  (XZ plane, normal Y, tip +Z)
bm = bmesh.new()
outline = [(0.0, 0.0), (0.12, 0.7), (0.12, 6.4), (0.62, 6.9), (0.0, 9.0), (-0.62, 6.9), (-0.12, 6.4), (-0.12, 0.7)]
vs = [bm.verts.new((x, 0.0, z)) for x, z in outline]
bm.faces.new(vs)
ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
    v.co.y += 0.05
place("FX_SpShadow", bm, M_GREEN, 3)

# ---------------------------------------------------------------- FX_SpRing  (XY plane, normal +Z)
bm = bmesh.new()
n = 16
seg = 64
r_in, r_out = 0.86, 1.0
for k in range(seg):
    a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
    v = [bm.verts.new((math.cos(a0) * r_in, math.sin(a0) * r_in, 0)), bm.verts.new((math.cos(a1) * r_in, math.sin(a1) * r_in, 0)),
         bm.verts.new((math.cos(a1) * r_out, math.sin(a1) * r_out, 0)), bm.verts.new((math.cos(a0) * r_out, math.sin(a0) * r_out, 0))]
    bm.faces.new(v)
for k in range(n):
    a = 2 * math.pi * k / n
    w = 0.07
    p0 = (math.cos(a - w) * r_out, math.sin(a - w) * r_out)
    p1 = (math.cos(a + w) * r_out, math.sin(a + w) * r_out)
    tip = (math.cos(a) * 1.28, math.sin(a) * 1.28)
    poly(bm, [p0, tip, p1, (math.cos(a + w) * 0.97, math.sin(a + w) * 0.97), (math.cos(a - w) * 0.97, math.sin(a - w) * 0.97)])
thicken(bm, 0.04)
place("FX_SpRing", bm, M_GREEN, 3.4)

# ---------------------------------------------------------------- FX_SpSwirl  (spiral band round Z)
bm = bmesh.new()
steps = 60
turns = 1.6
H = 6.0
prev = None
for i in range(steps + 1):
    t = i / steps
    ang = t * turns * 2 * math.pi
    z = t * H
    r = 1.0 - 0.45 * t
    w = 0.28 * math.sin(math.pi * min(1.0, t * 1.15))   # tapered both ends
    ca, sa = math.cos(ang), math.sin(ang)
    lo = bm.verts.new((ca * r, sa * r, z - w))
    hi = bm.verts.new((ca * r, sa * r, z + w))
    if prev:
        bm.faces.new((prev[0], lo, hi, prev[1]))
    prev = (lo, hi)
thicken(bm, 0.04, "x")
place("FX_SpSwirl", bm, M_GREEN, 3.2)

# ---------------------------------------------------------------- FX_SpSweep (300 deg tapered band, sharp leading end at angle 0)
bm = bmesh.new()
steps = 48
sweep = math.radians(300)
prev = None
for i in range(steps + 1):
    t = i / steps                                  # 0 = tail, 1 = leading sharp end
    ang = -sweep + t * sweep
    w = 0.02 + 0.2 * (t ** 1.6)                    # thin tail -> wide, then cut to a point at the very end
    if i == steps:
        w = 0.0
    ri, ro = 1.0 - w, 1.0 + w * 0.6
    ca, sa = math.cos(ang), math.sin(ang)
    a_ = bm.verts.new((ca * ri, sa * ri, 0))
    b_ = bm.verts.new((ca * ro, sa * ro, 0))
    if prev:
        bm.faces.new((prev[0], prev[1], b_, a_))
    prev = (a_, b_)
# three needle tips poking out of the leading end
for k, (dl, wl) in enumerate(((0.55, 0.06), (0.42, 0.045), (0.3, 0.035))):
    ang = -0.12 * (k + 1)
    ca, sa = math.cos(ang), math.sin(ang)
    tx, ty = -sa, ca
    base = Vector((ca * 1.08, sa * 1.08, 0))
    tip = base + Vector((tx, ty, 0)) * dl
    nx, ny = ca * wl, sa * wl
    bm.faces.new([bm.verts.new((base.x - nx, base.y - ny, 0)), bm.verts.new((tip.x, tip.y, 0)), bm.verts.new((base.x + nx, base.y + ny, 0))])
thicken(bm, 0.04)
place("FX_SpSweep", bm, M_GREEN, 3.4)

# ---------------------------------------------------------------- FX_SpBurst (impact star)
bm = bmesh.new()
for k in range(8):
    a = k * math.pi / 4
    L = 1.0 if k % 2 == 0 else 0.62
    w = 0.12
    ca, sa = math.cos(a), math.sin(a)
    poly(bm, [(-sa * w, ca * w), (ca * L, sa * L), (sa * w, -ca * w)])
thicken(bm, 0.05)
# four cone spikes standing out of the plane (+/- Z) so it reads from every angle
for zs in (1, -1):
    loft(bm, [(0.0, diamond(0.1, 0.1)), (0.75 * zs, [(0.0, 0.0)])])
place("FX_SpBurst", bm, M_CORE, 2.4)

# ---------------------------------------------------------------- FX_SpFan (90 deg, apex origin, toward -Y)
bm = bmesh.new()
half = math.radians(45)
blades = 7
for k in range(blades):
    a = -math.pi / 2 - half + k * (2 * half) / (blades - 1)
    ca, sa = math.cos(a), math.sin(a)
    px, py = -sa, ca
    w = 0.05 + 0.03 * (1 - abs(k - 3) / 3)
    poly(bm, [(px * w * 0.2, py * w * 0.2), (ca * 0.55 + px * w, sa * 0.55 + py * w), (ca * 1.0, sa * 1.0), (ca * 0.55 - px * w, sa * 0.55 - py * w)])
# rim
for k in range(blades - 1):
    a0 = -math.pi / 2 - half + k * (2 * half) / (blades - 1)
    a1 = -math.pi / 2 - half + (k + 1) * (2 * half) / (blades - 1)
    poly(bm, [(math.cos(a0) * 0.94, math.sin(a0) * 0.94), (math.cos(a1) * 0.94, math.sin(a1) * 0.94), (math.cos(a1) * 1.0, math.sin(a1) * 1.0), (math.cos(a0) * 1.0, math.sin(a0) * 1.0)])
thicken(bm, 0.03)
place("FX_SpFan", bm, M_GREEN, 2.4)

# ---------------------------------------------------------------- FX_SpWall (cylinder of blade strips, 1 tall along Z)
bm = bmesh.new()
n = 18
for k in range(n):
    a = 2 * math.pi * k / n
    w = math.pi / n * 0.55
    ca, sa = math.cos(a), math.sin(a)
    p0 = bm.verts.new((math.cos(a - w) * 1.0, math.sin(a - w) * 1.0, 0.0))
    p1 = bm.verts.new((math.cos(a + w) * 1.0, math.sin(a + w) * 1.0, 0.0))
    tip = bm.verts.new((ca * 1.0, sa * 1.0, 1.0))
    bm.faces.new((p0, p1, tip))
    q0 = bm.verts.new(p0.co.copy())
    q1 = bm.verts.new(p1.co.copy())
    qt = bm.verts.new(tip.co.copy())
    bm.faces.new((q1, q0, qt))
place("FX_SpWall", bm, M_GREEN, 3.2)

# ---------------------------------------------------------------- FX_SpChevron (3 stacked chevrons, pointing -Y)
bm = bmesh.new()
for k in range(3):
    y0 = k * 0.9
    s = 1.0 - k * 0.22
    poly(bm, [(-1.0 * s, y0 + 0.55), (0.0, y0 - 0.15), (1.0 * s, y0 + 0.55), (1.0 * s, y0 + 0.9), (0.0, y0 + 0.25), (-1.0 * s, y0 + 0.9)])
thicken(bm, 0.04)
place("FX_SpChevron", bm, M_GREEN, 2.6)

# ---------------------------------------------------------------- FX_SpShard
bm = bmesh.new()
loft(bm, [(0.0, [(0.0, 0.0)]), (0.15, diamond(0.07, 0.05)), (0.6, [(0.0, 0.0)])])
place("FX_SpShard", bm, M_CORE, 1.0)

print("[SPEAR SKILL FX]", [(o.name, len(o.data.polygons)) for o in coll.objects])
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
print("[SPEAR SKILL FX] exported", OUT)
