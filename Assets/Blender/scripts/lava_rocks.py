"""
Aetherspire Online - Lava rock spikes for the Leap Slam skill (Blender 5.x, headless)
  blender --background --factory-startup --python lava_rocks.py -- <out_dir>

Builds 4 jagged low-poly rock spikes (LavaSpike_1..4): irregular faceted cross-section,
leaning/bent shaft, uneven chipped tip, wide broken base. Flat-shaded, one mesh each.
Colour/texture comes from Roblox's CrackedLava material in-game.
Units: metres, Z up. Base sits at Z=0, spike grows +Z. ~1 m wide, 2-3 m tall.
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, noise

argv = sys.argv
out_dir = argv[argv.index("--") + 1] if "--" in argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(out_dir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def make_spike(name, seed, height, radius, sides, rings, lean, bend, tip_cut):
    rnd = random.Random(seed)
    bm = bmesh.new()
    loops = []
    for r in range(rings + 1):
        t = r / rings
        # profile: wide broken base -> bulge -> tapering, chipped tip
        prof = (1.0 - t) ** 0.85 * (1 + 0.25 * math.sin(t * math.pi * 0.9))
        rad = radius * max(prof, 0.06)
        z = height * t
        # lean + bend: shaft curves to one side
        off = Vector((lean * t + bend * t * t, 0.15 * bend * t, 0))
        ring = []
        for s in range(sides):
            a = 2 * math.pi * s / sides + rnd.uniform(-0.25, 0.25) + r * 0.35
            # jagged facets: per-vertex radial noise, stronger near the base
            jag = 1 + rnd.uniform(-0.28, 0.28) * (1.2 - 0.6 * t)
            p = Vector((math.cos(a) * rad * jag, math.sin(a) * rad * jag * rnd.uniform(0.8, 1.0), z))
            p += off
            p.z += rnd.uniform(-0.12, 0.12) * height / rings
            ring.append(bm.verts.new(p))
        loops.append(ring)
    # side faces
    for r in range(rings):
        a, b = loops[r], loops[r + 1]
        for s in range(sides):
            s2 = (s + 1) % sides
            bm.faces.new((a[s], a[s2], b[s2], b[s]))
    # base cap
    bm.faces.new(list(reversed(loops[0])))
    # chipped tip: a few uneven points instead of a single needle
    top = loops[-1]
    centre = sum((v.co for v in top), Vector()) / len(top)
    tip = bm.verts.new(centre + Vector((rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), height * tip_cut)))
    for s in range(sides):
        bm.faces.new((top[s], top[(s + 1) % sides], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False  # faceted, stylised low-poly rock
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    mat = bpy.data.materials.get("LavaRock") or bpy.data.materials.new("LavaRock")
    mat.diffuse_color = (0.09, 0.04, 0.03, 1)
    ob.data.materials.append(mat)
    return ob


specs = [
    # name, seed, height, radius, sides, rings, lean, bend, tip_cut
    ("LavaSpike_1", 11, 2.6, 0.55, 6, 5, 0.25, 0.10, 0.10),
    ("LavaSpike_2", 23, 2.1, 0.60, 7, 4, -0.15, 0.25, 0.08),
    ("LavaSpike_3", 37, 3.0, 0.50, 5, 6, 0.10, -0.30, 0.12),
    ("LavaSpike_4", 51, 1.7, 0.70, 7, 4, 0.30, 0.05, 0.06),
]
objs = []
for i, sp in enumerate(specs):
    ob = make_spike(*sp)
    ob.location.x = i * 2.2
    objs.append(ob)

deps = bpy.context.evaluated_depsgraph_get()
for ob in objs:
    me = ob.evaluated_get(deps).to_mesh()
    me.calc_loop_triangles()
    print(f"[ROCK] {ob.name}: tris={len(me.loop_triangles)} dims={tuple(round(d, 2) for d in ob.dimensions)}")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "LavaRocks.blend"))
# export each spike centred at the origin (base at z=0) as one GLB with 4 meshes
for ob in objs:
    ob.location.x = 0
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "LavaRocks.glb"), export_format="GLB", export_apply=True)
for i, ob in enumerate(objs):
    ob.location.x = i * 2.2

# preview render
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "SINGLE"
scene.display.shading.single_color = (0.35, 0.16, 0.1)
scene.display.shading.show_cavity = True
scene.display.shading.show_object_outline = True
scene.render.resolution_x, scene.render.resolution_y = 1100, 650
scene.world = bpy.data.worlds.new("W")
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (3.3, -7.5, 2.6)
d = Vector((3.3, 0, 1.2)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam_data.lens = 40
scene.render.filepath = os.path.join(out_dir, "preview_lava_rocks.png")
bpy.ops.render.render(write_still=True)
print("[ROCK] done ->", out_dir)
