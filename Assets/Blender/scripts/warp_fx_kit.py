"""
Aetherspire Online - WARP VFX meshes (waystone teleport, user 2026-12-01). Authored in STUDS, flat things in the XY
plane / tall things along +Z (= Roblox +Y). Exported to Assets/Blender/WarpFX/WarpFX.glb, coloured in Roblox
(aether teal / white / gold).
  FX_WarpRingOuter - rune circle: thick ring r 3.0 with 24 rune ticks on the outside + 8 angular glyphs inside
  FX_WarpRingInner - inner ring r 2.0 with a six-pointed star (two triangles) drawn in bands
  FX_ScanRing      - thin ring r 1.7 that sweeps up / down the body
  FX_LightSpire    - the body-turned-light: tall double needle (length 1 = scaled in game), widest at 30 %
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/warp_fx_kit.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "WarpFX", "WarpFX.glb")
scn = bpy.data.scenes.get("WarpFX") or bpy.data.scenes.new("WarpFX")
bpy.context.window.scene = scn
for ob in list(scn.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
coll = scn.collection
m = bpy.data.materials.get("WFX_Teal") or bpy.data.materials.new("WFX_Teal")
m.use_nodes = True
next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.4, 0.95, 0.9, 1)


def band(bm, pts, w, z=0.0):
    """flat strip of width w along a polyline (closed if first == last)"""
    vs = []
    pts = [(p[0], p[1], 0.0) for p in pts]
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        d = (Vector(b) - Vector(a)).normalized()
        nrm = Vector((-d.y, d.x, 0))
        vs.append((bm.verts.new(Vector(p) + nrm * w / 2 + Vector((0, 0, z))), bm.verts.new(Vector(p) - nrm * w / 2 + Vector((0, 0, z)))))
    for (a1, a2), (b1, b2) in zip(vs, vs[1:]):
        bm.faces.new((a1, a2, b2, b1))


def ring(bm, r, w, segs=64, z=0.0):
    pts = [(math.cos(i * math.tau / segs) * r, math.sin(i * math.tau / segs) * r) for i in range(segs + 1)]
    band(bm, pts, w, z)


def thicken(bm, t):
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.z -= t


def make(name, bm, x):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(m)
    ob.location = (x, 0, 0)
    return ob


# outer rune circle
bm = bmesh.new()
ring(bm, 3.0, 0.16)
ring(bm, 2.7, 0.06)
for i in range(24):  # rune ticks
    a = i * math.tau / 24
    L = 0.35 if i % 3 == 0 else 0.2
    p0 = (math.cos(a) * 3.1, math.sin(a) * 3.1)
    p1 = (math.cos(a) * (3.1 + L), math.sin(a) * (3.1 + L))
    band(bm, [p0, p1], 0.07)
GLYPHS = [[(0, 0), (0.2, 0.3), (0.4, 0)], [(0, 0.3), (0.2, 0), (0.4, 0.3)], [(0, 0), (0, 0.3), (0.3, 0.15), (0, 0.15)],
          [(0.2, 0), (0.2, 0.3), (0, 0.18), (0.4, 0.18)], [(0, 0.3), (0.4, 0.3), (0.2, 0), (0, 0.3)],
          [(0, 0), (0.15, 0.3), (0.3, 0), (0.45, 0.3)], [(0.2, 0.3), (0, 0.15), (0.2, 0), (0.4, 0.15), (0.2, 0.3)],
          [(0, 0), (0.4, 0.3), (0.4, 0), (0, 0.3)]]
for i, g in enumerate(GLYPHS):  # glyphs between the two circles, facing the centre
    a = i * math.tau / 8 + math.pi / 8
    c = Vector((math.cos(a), math.sin(a), 0)) * 2.35
    t = Vector((-math.sin(a), math.cos(a), 0))
    r = Vector((math.cos(a), math.sin(a), 0))
    pts = [c + t * (x - 0.2) + r * (y - 0.15) for x, y in g]
    band(bm, [(p.x, p.y) for p in pts], 0.06)
thicken(bm, 0.03)
make("FX_WarpRingOuter", bm, 0)

# inner ring + hexagram
bm = bmesh.new()
ring(bm, 2.0, 0.1)
for k in range(2):
    tri = [(math.cos(k * math.pi / 3 + i * math.tau / 3 + math.pi / 2) * 1.95,
            math.sin(k * math.pi / 3 + i * math.tau / 3 + math.pi / 2) * 1.95) for i in range(4)]
    band(bm, tri, 0.07)
ring(bm, 0.6, 0.06, segs=32)
thicken(bm, 0.03)
make("FX_WarpRingInner", bm, 8)

# scan ring
bm = bmesh.new()
ring(bm, 1.7, 0.12, segs=48)
thicken(bm, 0.04)
make("FX_ScanRing", bm, 14)

# light spire: double needle along +Z, length 1, widest (r 0.5) at 30 %
bm = bmesh.new()
S = 10
mid = [bm.verts.new((math.cos(i * math.tau / S) * 0.5, math.sin(i * math.tau / S) * 0.5, -0.2)) for i in range(S)]
top = bm.verts.new((0, 0, 0.5))
bot = bm.verts.new((0, 0, -0.5))
for i in range(S):
    j = (i + 1) % S
    bm.faces.new((mid[i], mid[j], top))
    bm.faces.new((mid[j], mid[i], bot))
make("FX_LightSpire", bm, 18)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
saved = {}
for o in coll.objects:
    saved[o.name] = o.location.copy()
    o.location = (0, 0, 0)
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in coll.objects:
    o.location = saved[o.name]
print("[WARP FX] exported", [o.name for o in coll.objects])
