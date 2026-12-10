"""
Aetherspire Online - FLOOR 6 MONSTERS v3 "one skin" (user 2026-12-09: smooth fused surface, fewer blocks, less angular - the earlier "floor5" message meant floor 6).
Builds the v2 beasts (f6_rework_concepts_v2.py) WITHOUT the angular wrappers, then per rig part fuses every non-glowing chunky piece into ONE smooth
surface (voxel remesh + smoothing, one skin colour per monster). Thin pieces (feathers, spikes, horn tips, whiskers) and glowing pieces stay separate.
Output -> Assets/Blender/Floor6Rework/v3.
Run: exec(open(r"<repo>/Assets/Blender/scripts/f6_rework_concepts_v3.py", encoding="utf-8").read())
"""
import os
import bmesh

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_v2 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f6_rework_concepts_v2.py"), encoding="utf-8").read()
_pre = _v2[:_v2.index("SCALE = {")]
_pre = _pre[:_pre.index("# ---- angular pass")] + _pre[_pre.index("def legs4("):]      # drop the angular wrappers
exec(_pre.replace('"F6ReworkV2"', '"F6ReworkV3"'))

MAX_TRIS = 3200


def srgb_lin(m):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    return b.inputs["Emission Strength"].default_value


def smooth_skin(root, voxel):
    meshes = [o for o in root.children if o.type == "MESH"]
    skin = [o for o in meshes if srgb_lin(o.data.materials[0]) <= 0.5 and min(o.dimensions) >= 0.06]   # thin blades / spikes / horn tips stay as they are
    area = {}
    for o in skin:
        m = o.data.materials[0]
        area[m] = area.get(m, 0) + sum(p.area for p in o.data.polygons)
    main = max(area, key=area.get)
    groups = {}
    for o in skin:
        groups.setdefault(o["part"], []).append(o)
    dg = bpy.context.evaluated_depsgraph_get()
    for part, objs in groups.items():
        bm = bmesh.new()
        for o in objs:
            bm.from_mesh(o.data)
        me = bpy.data.meshes.new(part + "_skin")
        bm.to_mesh(me)
        bm.free()
        tmp = bpy.data.objects.new(part + "_skin", me)
        sc.collection.objects.link(tmp)
        md = tmp.modifiers.new("rm", "REMESH")
        md.mode = "VOXEL"
        md.voxel_size = voxel
        md.use_smooth_shade = True
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        ev = tmp.evaluated_get(dg)
        new_me = bpy.data.meshes.new_from_object(ev)
        tmp.modifiers.remove(md)
        tmp.data = new_me
        bpy.data.meshes.remove(me)
        bm = bmesh.new()
        bm.from_mesh(new_me)
        for _ in range(4):
            bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(new_me)
        bm.free()
        tris = sum(len(p.vertices) - 2 for p in new_me.polygons)
        if tris > MAX_TRIS:
            dm = tmp.modifiers.new("dec", "DECIMATE")
            dm.ratio = MAX_TRIS / tris
            bpy.context.view_layer.update()
            ev = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
            m2 = bpy.data.meshes.new_from_object(ev)
            tmp.modifiers.remove(dm)
            old = tmp.data
            tmp.data = m2
            bpy.data.meshes.remove(old)
        for p in tmp.data.polygons:
            p.use_smooth = True
        tmp.data.materials.clear()
        tmp.data.materials.append(main)
        tmp.parent = root
        tmp["part"] = part
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)




SCALE = {"SquallHarpy": 1.15, "Kitsune": 1.4}
for fn, name, x, y, yaw, lab, sub in LINE:
    root = start(name, x, y, yaw)
    fn()
    zmax = max(max(v.co.z for v in o.data.vertices) for o in root.children if o.type == "MESH")
    smooth_skin(root, max(0.03, zmax * 0.016))
    if name in SCALE:
        for o in root.children:
            if o.type == "MESH":
                o.data.transform(Matrix.Scale(SCALE[name], 4))
CUR["root"] = None

_stage = _f4[_f4.index('OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v2")'):]
_stage = (_stage.replace('"Floor4Rework", "v2"', '"Floor6Rework", "v3"').replace("F4R_World", "F6R_World").replace("F4Rework built", "F6ReworkV3 built")
          .replace("(0.22, 0.27, 0.36)", "(0.20, 0.20, 0.30)").replace("(0.40, 0.46, 0.57)", "(0.30, 0.30, 0.42)")
          .replace("(0.16, 0.20, 0.30, 1)", "(0.14, 0.14, 0.22, 1)"))
exec(_stage)
