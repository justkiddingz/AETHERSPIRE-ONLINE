"""CLOUD PUFF KIT (user 2026-12-05: "ปั้นควันสีขาวเหมือนก้อนเมฆ ... ตอนกดขี่ แล้วก็กดลง"): soft white cumulus puffs for mounting / dismounting the horse.
Smooth-shaded blobs like smoke_kit.py but WHITE. Pieces (studs, +Z up, flat bottom): CloudPuff_A (fat 6-blob cluster), CloudPuff_B (5 blobs),
CloudPuff_C (small wisp), CloudRing (low ring that rolls out along the ground).
Game side: spawn a few at the horse, scale up 0.6 -> 2.0x, drift up, fade the transparency, destroy.
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/cloud_puff_kit.py", encoding="utf-8").read())
Output: scene "CloudPuff", Assets/Blender/CloudPuff/cloud_puff.glb
"""
import bpy, bmesh, math, random, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "CloudPuff")
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes.get("CloudPuff") or bpy.data.scenes.new("CloudPuff")
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.context.window.scene = sc
m = bpy.data.materials.get("CloudWhite") or bpy.data.materials.new("CloudWhite")
m.use_nodes = True
b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (1, 1, 1, 1)
b.inputs["Roughness"].default_value = 1.0
m.diffuse_color = (1, 1, 1, 1)


def blob(bm, c, r, sq, seed):
    rnd = random.Random(seed)
    for v in bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)["verts"]:
        v.co.x *= 1 + rnd.uniform(-0.05, 0.05)
        v.co.y *= 1 + rnd.uniform(-0.05, 0.05)
        v.co.z *= (1 + rnd.uniform(-0.05, 0.05)) * sq
        v.co += Vector(c)


def make(name, blobs):
    bm = bmesh.new()
    for i, (c, r, sq) in enumerate(blobs):
        blob(bm, c, r, sq, i + len(name))
    for v in bm.verts:
        v.co.z = max(v.co.z, 0.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    sc.collection.objects.link(ob)
    return ob


ps = [make("CloudPuff_A", [((0, 0, 1.0), 1.1, 0.9), ((1.0, 0.2, 0.7), 0.75, 0.85), ((-0.95, 0.4, 0.65), 0.8, 0.85),
                           ((0.1, -1.0, 0.75), 0.7, 0.85), ((-0.3, 1.0, 1.0), 0.65, 0.85), ((0.6, 0.4, 1.6), 0.6, 0.9)]),
      make("CloudPuff_B", [((0, 0, 0.8), 0.95, 0.85), ((0.9, -0.3, 0.55), 0.62, 0.85), ((-0.8, -0.1, 0.9), 0.7, 0.9),
                           ((0.2, 0.9, 0.6), 0.6, 0.85), ((-0.3, -0.8, 1.2), 0.5, 0.9)]),
      make("CloudPuff_C", [((0, 0, 0.5), 0.6, 0.85), ((0.55, 0.1, 0.35), 0.38, 0.85), ((-0.45, -0.25, 0.7), 0.34, 0.9)])]
ring = [((math.cos(i / 10 * math.tau) * 2.2, math.sin(i / 10 * math.tau) * 2.2, 0.35), 0.5 + 0.1 * math.sin(i * 2.3), 0.7) for i in range(10)]
ps.append(make("CloudRing", ring))
for i, o in enumerate(ps):
    o.location = ((i - 1.5) * 5.0, 0, 0)
for o in ps:
    o.select_set(False)
bpy.context.view_layer.update()
# export each piece at the origin (one object each, origin on the ground)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
saved = {o.name: o.location.copy() for o in ps}
for o in ps:
    o.location = (0, 0, 0)
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "cloud_puff.glb"), export_format="GLB", use_selection=True, use_active_scene=True,
                          export_animations=False, export_yup=True, export_apply=True)
for o in ps:
    o.location = saved[o.name]
print("[cloud_puff_kit] exported", [o.name for o in ps])
