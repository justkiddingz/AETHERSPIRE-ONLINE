"""
Aetherspire Online - Moss Slime body (Blender 5.x, headless)
  blender --background --factory-startup --python slime.py -- <out_dir>

Gumdrop jelly blob like monster_ref/slime.png: wide rounded base that bulges slightly,
narrowing dome with a small soft tip on top (tip leans a little backward).
Two meshes:
  SlimeBody - outer jelly shell (translucent in Roblox)
  SlimeCore - smaller darker blob inside (gives depth through the translucent shell)
Eyes / expressions / squash-stretch animation are done in Roblox (procedural), so the
meshes stay static and the animation is driven by MeshPart size + CFrame.
Units: metres, Z up, base at Z=0, front = -Y. ~1.0 m wide, ~0.8 m tall.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

argv = sys.argv
out_dir = argv[argv.index("--") + 1] if "--" in argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(out_dir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def profile(width, height, tip, n_rim=8, n_dome=40):
    """(r, z) points from the bottom centre, round the soft rim, up the dome to the top centre."""
    R = width / 2
    rim = 0.09 * width  # rounded bottom edge radius
    pts = [(0.0, 0.0)]
    # flat underside
    for i in range(1, 6):
        pts.append(((R - rim) * i / 5, 0.0))
    # quarter-circle rim (slight outward bulge like a settled jelly)
    for i in range(1, n_rim + 1):
        a = -math.pi / 2 + (math.pi / 2) * i / n_rim
        pts.append(((R - rim + rim * math.cos(a)) * 1.07, rim + rim * math.sin(a)))
    # superellipse dome (n > 2 = fuller shoulders) from the rim up to the crown
    dome_h = height - rim - tip
    n = 2.1
    for i in range(1, n_dome + 1):
        phi = (math.pi / 2) * i / n_dome
        r = R * (math.cos(phi) ** (2 / n))
        z = rim + dome_h * (math.sin(phi) ** (2 / n))
        # soft nub on the crown
        z += tip * math.exp(-((r / (0.13 * width)) ** 2))
        r *= 1.0 + 0.07 * (1.0 - (z - rim) / dome_h) ** 2  # base bulges out a little
        pts.append((r, z))
    pts[-1] = (0.0, pts[-1][1])
    return pts


def gumdrop(name, width, height, tip, lean, segs=64, rings=40):
    pts = profile(width, height, tip)
    bm = bmesh.new()
    grid = []
    for s in range(segs):
        a = 2 * math.pi * s / segs
        ring = []
        for (r, z) in pts[1:-1]:
            crown = math.exp(-((r / (0.2 * width)) ** 2)) * (z / height) ** 4
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r + lean * crown, z)))
        grid.append(ring)
    bottom = bm.verts.new((0, 0, 0))
    top = bm.verts.new((0, lean, pts[-1][1]))
    m = len(pts) - 2
    for s in range(segs):
        a, b = grid[s], grid[(s + 1) % segs]
        bm.faces.new((bottom, b[0], a[0]))
        for k in range(m - 1):
            bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
        bm.faces.new((a[m - 1], b[m - 1], top))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(name + "_Mat")
    ob.data.materials.append(mat)
    return ob


body = gumdrop("SlimeBody", width=1.0, height=0.74, tip=0.07, lean=0.03)
core = gumdrop("SlimeCore", width=0.72, height=0.46, tip=0.0, lean=0.0, segs=40)
core.location = (0, 0.02, 0.05)
body.data.materials[0].diffuse_color = (0.25, 0.6, 1.0, 1)
core.data.materials[0].diffuse_color = (0.1, 0.35, 0.85, 1)

deps = bpy.context.evaluated_depsgraph_get()
for ob in (body, core):
    me = ob.evaluated_get(deps).to_mesh()
    me.calc_loop_triangles()
    print(f"[SLIME] {ob.name}: tris={len(me.loop_triangles)} dims={tuple(round(d, 3) for d in ob.dimensions)}")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "Slime.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "Slime.glb"), export_format="GLB", export_apply=True)

# preview renders: front + side
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_object_outline = True
scene.render.resolution_x, scene.render.resolution_y = 900, 600
scene.world = bpy.data.worlds.new("W")
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.lens = 50
core.hide_render = True
for tag, loc in (("front", (0, -3.2, 0.5)), ("side", (3.2, 0, 0.5))):
    cam.location = loc
    d = Vector((0, 0, 0.38)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out_dir, f"preview_slime_{tag}.png")
    bpy.ops.render.render(write_still=True)
print("[SLIME] done ->", out_dir)
