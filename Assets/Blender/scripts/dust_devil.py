"""
Dust devil (sand whirlwind) PROP for Floor 3 "Sunscar Dunes" (user 2026-12-06: "where is the desert storm as a prop? faint, I can't see any").
A tall funnel built from ~20 spiralling sand RIBBONS (each winds 1.2-2 turns around the axis, narrow at the ground, wide and ragged at the
top) in 3 sand shades. Every ribbon is double sided (front + flipped copy) because the prop is rendered translucent in Roblox
(MeshPart.Transparency ~0.7-0.9) and seen from inside and outside. In game: spins slowly, drifts across the dunes, fades in/out on a
20 s cycle (same method as the tumbleweeds), a few sand particles at the foot.
Scene "DustDevil", objects DustDevil_sand / _sandLight / _sandDeep, origin = ground centre, Z up, metres (Roblox x 2.85).
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/dust_devil.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, random

H = 7.0          # height in metres (x2.85 = ~20 studs)
R0, R1 = 0.28, 2.3   # radius at the foot / at the top
SEED = 5
rng = random.Random(SEED)


def srgb_to_lin(c):
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]


sc = bpy.data.scenes.get("DustDevil") or bpy.data.scenes.new("DustDevil")
bpy.context.window.scene = sc
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)

MATS = {}
for name, rgb in (("sand", (0.89, 0.75, 0.47)), ("sandLight", (0.96, 0.87, 0.62)), ("sandDeep", (0.73, 0.54, 0.27))):
    m = bpy.data.materials.get("DD_" + name) or bpy.data.materials.new("DD_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb_to_lin(rgb), 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Alpha"].default_value = 0.28      # preview only: Roblox sets MeshPart.Transparency itself
    m.diffuse_color = (*srgb_to_lin(rgb), 1)
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    MATS[name] = m

bms = {k: bmesh.new() for k in MATS}


def ribbon(bm, phase, turns, width0, width1, r_scale, lift):
    """spiral strip from the foot to the top; width in radians of arc, grows with height and gets ragged at the top"""
    segs = 22
    rows = []
    for i in range(segs + 1):
        t = i / segs
        ang = phase + turns * math.tau * t
        r = (R0 + (R1 - R0) * (t ** 0.85)) * r_scale * (1 + 0.06 * math.sin(t * 11 + phase))
        z = H * t * (0.96 + 0.04 * lift)
        w = (width0 + (width1 - width0) * t) * (0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.05))) * (1 + 0.3 * math.sin(t * 17 + phase * 3))
        a0, a1 = ang - w / 2, ang + w / 2
        rows.append((bm.verts.new((math.cos(a0) * r, math.sin(a0) * r, z)), bm.verts.new((math.cos(a1) * r, math.sin(a1) * r, z))))
    back = [(bm.verts.new(a.co), bm.verts.new(b.co)) for a, b in rows]   # own vertices: bmesh refuses two faces on the same verts
    for i in range(segs):
        (a0, a1), (b0, b1) = rows[i], rows[i + 1]
        bm.faces.new((a0, a1, b1, b0))        # front
        (c0, c1), (d0, d1) = back[i], back[i + 1]
        bm.faces.new((c0, d0, d1, c1))        # flipped copy (double sided)


N = 12
for k in range(N):
    col = ("sandLight", "sand", "sand", "sandDeep")[k % 4]
    ribbon(bms[col], phase=k * math.tau / N * 1.0 + rng.uniform(-0.2, 0.2), turns=rng.uniform(1.2, 2.0),
           width0=rng.uniform(0.12, 0.2), width1=rng.uniform(0.3, 0.5), r_scale=rng.uniform(0.82, 1.1), lift=rng.uniform(0, 1))
# a thin dark-ish dust skirt hugging the ground at the foot
for k in range(4):
    ribbon(bms["sandDeep"], phase=k * math.tau / 4, turns=0.5, width0=0.25, width1=0.35, r_scale=1.4, lift=0)

for name, bm in bms.items():
    me = bpy.data.meshes.new("DustDevil_" + name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("DustDevil_" + name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(MATS[name])
    for p in me.polygons:
        p.use_smooth = False

# preview-only ground, camera, light
import mathutils
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
g = bpy.context.active_object
g.name = "PREVIEW_ground"
gm = bpy.data.materials.get("PREVIEW_sand2") or bpy.data.materials.new("PREVIEW_sand2")
gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*srgb_to_lin((0.89, 0.72, 0.46)), 1)
g.data.materials.append(gm)
cam = bpy.data.objects.new("PREVIEW_cam", bpy.data.cameras.new("PREVIEW_cam"))
sc.collection.objects.link(cam)
cam.location = (9.0, -10.0, 3.2)
cam.rotation_euler = (mathutils.Vector((0, 0, 3.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 45
sc.camera = cam
sun = bpy.data.objects.new("PREVIEW_sun", bpy.data.lights.new("PREVIEW_sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
sc.collection.objects.link(sun)
w = sc.world or bpy.data.worlds.new("DD_W")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.55, 0.72, 0.95, 1)
bg.inputs["Strength"].default_value = 1.0
tris = sum(len(p.vertices) - 2 for n in MATS for p in bpy.data.objects["DustDevil_" + n].data.polygons)
print("[DUSTDEVIL] built, triangles:", tris)
