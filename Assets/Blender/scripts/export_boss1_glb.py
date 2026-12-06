"""
Export the Floor 1 boss arena (scene Boss1Arena, collection Boss1_<KEY>, default B) for Roblox as Assets/Blender/Boss1Arena/Boss1Arena_<KEY>.glb
(+ _parts.json + _palette.json).  Same format as export_boss2_glb.py / export_boss3_glb.py: every mesh object -> one MeshPart, vertices baked to STUDS (x 2.85) relative to the
arena centre, each mesh re-centred on its bbox (centre/size in studs, Blender axes, go to the parts json).
PERFORMANCE (user 2026-12-07): faces nobody can see are removed on the COPIES before export (the .blend is untouched):
  1. faces under the ground (everything below z = -0.01 m),
  2. down-facing faces that sit on the ground (z < 0.15 m: bottoms of boxes, floor decals),
  3. contact pairs: two faces with the same centre, opposite normals and the same area (two boxes that touch) - both are inside the solid,
  4. buried faces: ALL sample points of the face (centre + every corner pulled 6 % inward), each offset 2 cm along the normal, shoot a ray along the
     normal whose FIRST hit is a back face -> the whole face is inside a closed solid (columns in plinths, discs in walls ...). v2 2026-12-07: v1 judged by
     the centre only and deleted big faces (roof slabs, floors) that merely had a column through the middle.
Run inside Blender:  KEY = "B"; exec(open(r"<repo>/Assets/Blender/scripts/export_boss3_glb.py", encoding="utf-8").read())
"""
import bpy, bmesh, json, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
K = 2.85
KEY = globals().get("KEY", "B")
OFFX = {"A": -100.0, "B": 0.0, "C": 100.0}[KEY]
OUT = os.path.join(REPO, "Assets", "Blender", "Boss1Arena")
sc = bpy.data.scenes["Boss1Arena"]
bpy.context.window.scene = sc
bpy.context.view_layer.update()
org = Vector((OFFX, 0, 0))


def to_srgb(c):
    return [round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * (x ** (1 / 2.4)) - 0.055)) for x in c[:3]]


objs = [o for o in bpy.data.collections["Boss1_" + KEY].objects if o.type == "MESH"]
# ---- world-space bmeshes
bms = {}
for ob in objs:
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.transform(bm, matrix=ob.matrix_world, verts=bm.verts)
    bmesh.ops.translate(bm, vec=-org, verts=bm.verts)
    bm.faces.ensure_lookup_table()
    bms[ob.name] = bm
before = sum(sum(len(f.verts) - 2 for f in bm.faces) for bm in bms.values())

# ---- contact pairs: hash of face centres
Q = 0.02
def key_of(c, n_sign):
    return (round(c.x / Q), round(c.y / Q), round(c.z / Q))
index = {}
for name, bm in bms.items():
    for f in bm.faces:
        c = f.calc_center_median()
        index.setdefault(key_of(c, 0), []).append((name, f.index, f.normal.copy(), f.calc_area()))
kill = {name: set() for name in bms}
n_ground = n_under = n_pair = 0
for name, bm in bms.items():
    for f in bm.faces:
        zs = [v.co.z for v in f.verts]
        if max(zs) < -0.01:
            kill[name].add(f.index)
            n_under += 1
            continue
        if f.normal.z < -0.7 and max(zs) < 0.15:
            kill[name].add(f.index)
            n_ground += 1
            continue
        c = f.calc_center_median()
        k0 = key_of(c, 0)
        hit = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for (n2, i2, nr2, a2) in index.get((k0[0] + dx, k0[1] + dy, k0[2] + dz), ()):
                        if n2 == name and i2 == f.index:
                            continue
                        if nr2.dot(f.normal) < -0.98 and abs(a2 - f.calc_area()) < 0.02 * max(a2, 0.01):
                            c2 = bms[n2].faces[i2].calc_center_median()
                            if (c2 - c).length < 0.004:  # true contact only (v2: 0.03 deleted BOTH faces of thin 3 cm slabs/discs)
                                hit = True
        if hit:
            kill[name].add(f.index)
            n_pair += 1
# ---- buried faces (inside another closed solid): ray along the normal, first hit a back face
allbm = bmesh.new()
tmpme = bpy.data.meshes.new("_all")
for bm in bms.values():
    m_ = bpy.data.meshes.new("_t")
    bm.to_mesh(m_)
    allbm.from_mesh(m_)
    bpy.data.meshes.remove(m_)
bpy.data.meshes.remove(tmpme)
tree = BVHTree.FromBMesh(allbm)
n_buried = 0
EPS_OUT = 0.02
for name, bm in bms.items():
    for f in bm.faces:
        if f.index in kill[name] or f.normal.length < 0.5:
            continue
        # a face is hidden only if EVERY sample point (grid over the whole face, spacing <= 0.5 m, pulled 6 % inward) sits inside a closed solid
        # (v3 2026-12-07: v2 used 5 points only and deleted whole 51 m hall floors when the points happened to fall under fat column bases)
        vs_ = [v.co for v in f.verts]
        buried = True
        for ti in range(1, len(vs_) - 1):
            A_, B_, C_ = vs_[0], vs_[ti], vs_[ti + 1]
            cen = (A_ + B_ + C_) / 3
            nn = max(1, min(50, int(math.ceil(max((B_ - A_).length, (C_ - A_).length, (C_ - B_).length) / 0.5))))
            for i_ in range(nn + 1):
                for j_ in range(nn + 1 - i_):
                    pt = A_ + (B_ - A_) * (i_ / nn) + (C_ - A_) * (j_ / nn)
                    pt = cen + (pt - cen) * 0.94
                    hit = tree.ray_cast(pt + f.normal * EPS_OUT, f.normal)
                    if hit[0] is None or hit[1].dot(f.normal) <= 0:
                        buried = False
                        break
                if not buried:
                    break
            if not buried:
                break
        if buried:
            kill[name].add(f.index)
            n_buried += 1
allbm.free()
for name, bm in bms.items():
    dead = [bm.faces[i] for i in kill[name]]
    if dead:
        bmesh.ops.delete(bm, geom=dead, context="FACES")
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
after = sum(sum(len(f.verts) - 2 for f in bm.faces) for bm in bms.values())

if globals().get("CHECK_ONLY"):
    chk = bpy.data.collections.get("_opt_check") or bpy.data.collections.new("_opt_check")
    if chk.name not in sc.collection.children:
        sc.collection.children.link(chk)
    for o_ in list(chk.objects):
        bpy.data.objects.remove(o_, do_unlink=True)
    for ob in objs:
        bm = bms[ob.name]
        me = bpy.data.meshes.new("opt_" + ob.name)
        bm.to_mesh(me)
        for m_ in ob.data.materials:
            me.materials.append(m_)
        o2 = bpy.data.objects.new("opt_" + ob.name, me)
        o2.location = org
        chk.objects.link(o2)
    print(f"[CHECK] built optimized copies; tris {before} -> {after} (underground {n_under}, ground {n_ground}, pairs {n_pair}, buried {n_buried})")
    raise RuntimeError('CHECK_DONE')
# ---- bake to studs, centre each mesh on its bbox
tmp = bpy.data.collections.new("_export_tmp")
sc.collection.children.link(tmp)
parts, pal, copies = {}, {}, []
for ob in objs:
    bm = bms[ob.name]
    if not len(bm.faces):
        bm.free()
        continue
    for v in bm.verts:
        v.co = v.co * K
    vs = [v.co for v in bm.verts]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c = (lo + hi) / 2
    for v in bm.verts:
        v.co -= c
    me = bpy.data.meshes.new(ob.name)
    bm.to_mesh(me)
    bm.free()
    for m in ob.data.materials:
        me.materials.append(m)
    cp = bpy.data.objects.new(ob.name + "_E", me)
    cp.location = c
    tmp.objects.link(cp)
    copies.append(cp)
    parts[ob.name] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)], "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
    m = ob.data.materials[0] if ob.data.materials else None
    glow, col = 0, [200, 200, 200]
    if m:
        col = to_srgb(m.diffuse_color)
        if m.use_nodes:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b is not None and "Emission Strength" in b.inputs and b.inputs["Emission Strength"].default_value > 0.01:
                glow = 1
    pal[ob.name] = col + [glow]
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for cp in copies:
    cp.select_set(True)
os.makedirs(OUT, exist_ok=True)
glb = os.path.join(OUT, f"Boss1Arena_{KEY}.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
base = os.path.splitext(glb)[0]
json.dump(parts, open(base + "_parts.json", "w"), indent=1)
json.dump(pal, open(base + "_palette.json", "w"), indent=1)
for cp in copies:
    me = cp.data
    bpy.data.objects.remove(cp, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)
print(f"[EXPORT] {glb} {len(parts)} parts {round(os.path.getsize(glb) / 1e6, 2)} MB")
print(f"[TRIS] before {before} -> after {after}  (removed {before - after}: underground {n_under}, ground-bottoms {n_ground}, contact pairs {n_pair}, buried inside solids {n_buried})")
