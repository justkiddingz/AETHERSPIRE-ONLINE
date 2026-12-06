"""
Tumbleweed v2 (user 2026-12-06: "it doesn't look like a hay pile" - the old one was 28 hair-thin twigs + flat cards).
A dense, chunky ROUND BALL OF STRAW: ~150 curved golden strands crossing a sphere (radius 0.7 m, sits on z = 0), a few dark twigs
inside and a dark tangled core so it reads as a tangled haystack ball from 20+ studs. Three materials = three MeshParts in Roblox:
    straw (gold) / strawLight (pale) / strawDark (brown + core)
Scene "Tumbleweed". Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/tumbleweed_hay.py", encoding="utf-8").read())
Export (after the user approves): tumbleweed_hay_export.py-style, same GLB / _parts.json / _palette.json format as export_desert_glb.py.
"""
import bpy, bmesh, math, random
from mathutils import Vector

R = 0.7          # ball radius in metres (x 2.85 = studs, the in-game model is then scaled per tumbleweed)
SEED = 11
rng = random.Random(SEED)

# ---------------------------------------------------------------- scene + materials
sc = bpy.data.scenes.get("Tumbleweed") or bpy.data.scenes.new("Tumbleweed")
bpy.context.window.scene = sc
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def srgb_to_lin(c):
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]


MATS = {}
for name, rgb in (("straw", (0.83, 0.64, 0.27)), ("strawLight", (0.95, 0.83, 0.50)), ("strawDark", (0.66, 0.46, 0.20))):
    m = bpy.data.materials.get("TW_" + name) or bpy.data.materials.new("TW_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb_to_lin(rgb), 1)
    b.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (*srgb_to_lin(rgb), 1)
    MATS[name] = m


# ---------------------------------------------------------------- geometry helpers
class Acc:
    def __init__(self):
        self.bm = {k: bmesh.new() for k in MATS}


def tube(bm, pts, radii, sides=4):
    """square-ish tube along pts (parallel-transport frames); radii per point"""
    rings = []
    t0 = (pts[1] - pts[0]).normalized()
    up = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nrm = t0.cross(up).normalized()
    prev_t = t0
    for i, p in enumerate(pts):
        t = ((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])).normalized()
        axis = prev_t.cross(t)
        if axis.length > 1e-6:
            ang = prev_t.angle(t)
            nrm = nrm.copy()
            nrm.rotate(__import__("mathutils").Matrix.Rotation(ang, 3, axis.normalized()))
        prev_t = t
        bin_ = t.cross(nrm).normalized()
        ring = []
        for s in range(sides):
            a = s * math.tau / sides + math.pi / 4
            ring.append(bm.verts.new(p + (nrm * math.cos(a) + bin_ * math.sin(a)) * radii[i]))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(sides):
            try:
                bm.faces.new((rings[i][s], rings[i][(s + 1) % sides], rings[i + 1][(s + 1) % sides], rings[i + 1][s]))
            except ValueError:
                pass
    try:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    except ValueError:
        pass


def rand_unit():
    return Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()


def slerp(a, b, t):
    ang = a.angle(b)
    if ang < 1e-4:
        return a.copy()
    return (a * math.sin((1 - t) * ang) + b * math.sin(t * ang)) / math.sin(ang)


C = Vector((0, 0, R))
acc = Acc()

# v3 (user: "it looks like a sea urchin, not a pile of straw"): NO stiff spikes. A soft, FLUFFY ball: ~300 curved curved straw strands
# lying along the surface at many depths (like a nest of straw), short loose golden ends fraying out of the silhouette, and a warm
# brown-gold core (not black) so there are no dark holes.
def shell_strand(a, tdir, span, r_lo, r_hi):
    """arc on the sphere shell: from direction a, sweeping `span` radians towards tdir"""
    n = 4
    wob = rng.uniform(0, math.tau)
    rr = rng.uniform(r_lo, r_hi)
    out = []
    for i in range(n):
        t = i / (n - 1)
        ang = (t - 0.5) * span
        d = (a * math.cos(ang) + tdir * math.sin(ang)).normalized()
        out.append(C + d * R * (rr + 0.05 * math.sin(wob + t * 7) + 0.04 * math.sin(math.pi * t)))
    return out


N = 300  # perf (user 2026-12-06): ~7k triangles per ball (560 strands = 20k was too heavy)
for k in range(N):
    a = rand_unit()
    t = rand_unit()
    t = (t - a * t.dot(a))
    if t.length < 1e-3:
        continue
    t.normalize()
    pts = shell_strand(a, t, rng.uniform(0.9, 1.9), 0.62, 0.98)
    x = k % 20
    col = "strawLight" if x < 5 else ("strawDark" if x >= 17 else "straw")
    r0 = rng.uniform(0.024, 0.036)
    tube(acc.bm[col], pts, [r0 * 0.4, r0, r0, r0 * 0.3], sides=3)

# 2) short loose straw ends fraying out of the silhouette (soft, golden, NOT dark spikes)
for k in range(40):
    d = rand_unit()
    base = C + d * R * rng.uniform(0.85, 1.0)
    side = rand_unit() * 0.35
    tip = C + (d + side).normalized() * R * rng.uniform(1.06, 1.2)
    mid = (base + tip) / 2 + rand_unit() * 0.03
    tube(acc.bm["straw" if k % 3 else "strawLight"], [base, mid, tip], [0.018, 0.014, 0.004], sides=3)

# 3) warm core so the inside is shade, not a see-through hole
core = bmesh.new()
bmesh.ops.create_icosphere(core, subdivisions=1, radius=R * 0.7)
for v in core.verts:
    v.co += C
acc.bm["strawDark"].from_mesh  # (keep reference style simple)
tmp = bpy.data.meshes.new("tw_core_tmp")
core.to_mesh(tmp)
core.free()
acc.bm["strawDark"].from_mesh(tmp)
bpy.data.meshes.remove(tmp)

# ---------------------------------------------------------------- objects
for name, bm in acc.bm.items():
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Tumbleweed_" + name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Tumbleweed_" + name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(MATS[name])
    for p in me.polygons:
        p.use_smooth = False

# ground disc + camera + light for the preview only (named PREVIEW_*, never exported)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
g = bpy.context.active_object
g.name = "PREVIEW_ground"
gm = bpy.data.materials.get("PREVIEW_sand") or bpy.data.materials.new("PREVIEW_sand")
gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*srgb_to_lin((0.80, 0.66, 0.45)), 1)
g.data.materials.append(gm)
cam_d = bpy.data.cameras.new("PREVIEW_cam")
cam = bpy.data.objects.new("PREVIEW_cam", cam_d)
sc.collection.objects.link(cam)
cam.location = (2.6, -2.8, 1.7)
direction = Vector((0, 0, R)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sun_d = bpy.data.lights.new("PREVIEW_sun", "SUN")
sun_d.energy = 3.5
sun = bpy.data.objects.new("PREVIEW_sun", sun_d)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
sc.collection.objects.link(sun)
print("[TUMBLEWEED] built", {k: len(o.data.polygons) for k, o in ((n, bpy.data.objects["Tumbleweed_" + n]) for n in MATS)})
