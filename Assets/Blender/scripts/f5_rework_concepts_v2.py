"""
Aetherspire Online - FLOOR 5 MONSTERS v2 "one skin" (user 2026-12-09: "floor5 ลองทำให้มันเป็นผิวเดียวกัน ลดบล็อค ลดเหลี่ยมลงหน่อย ไม่เท่").
Same six designs as f5_rework_concepts.py, but per rig part ALL non-glowing pieces are fused into ONE smooth surface (voxel remesh + smoothing,
one skin colour per monster); glowing pieces (eyes, slag, embers) stay separate so night readability is kept. Rig parts stay separate (P groups).
Output -> Assets/Blender/Floor5Rework/v2.  Run: exec(open(r"<repo>/Assets/Blender/scripts/f5_rework_concepts_v2.py", encoding="utf-8").read())
"""
import os
import bmesh

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f5_rework_concepts.py"), encoding="utf-8").read()
exec(_src[:_src.index("SCALE = {")].replace('"F5Rework"', '"F5ReworkV2"') if False else _src[:_src.index("SCALE = {")])

VOXEL = {"Kilnback": 0.05, "Sparkwright": 0.035, "LadleKnight": 0.04, "FurnaceLantern": 0.04, "Tongwalker": 0.045, "SmelterSaint": 0.04}
MAX_TRIS = 2600


def srgb_lin(m):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    return b.inputs["Emission Strength"].default_value


def smooth_skin(root, voxel):
    meshes = [o for o in root.children if o.type == "MESH"]
    skin = [o for o in meshes if srgb_lin(o.data.materials[0]) <= 0.5]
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


SCALE = {"Sparkwright": 1.35}
for fn, name, x, y, yaw, lab, sub in LINE:
    root = start(name, x, y, yaw)
    fn()
    smooth_skin(root, VOXEL[name])
    if name in SCALE:
        for o in root.children:
            if o.type == "MESH":
                o.data.transform(Matrix.Scale(SCALE[name], 4))
CUR["root"] = None

_stage = _f4[_f4.index('OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v2")'):]
_stage = (_stage.replace('"Floor4Rework", "v2"', '"Floor5Rework", "v2"').replace("F4R_World", "F5R_World").replace("F4Rework built", "F5Rework v2 built")
          .replace("(0.22, 0.27, 0.36)", "(0.30, 0.26, 0.26)").replace("(0.40, 0.46, 0.57)", "(0.52, 0.46, 0.44)")
          .replace("(0.85, 0.95, 1.0)", "(1.0, 0.93, 0.80)").replace("(0.75, 0.85, 0.95)", "(0.95, 0.85, 0.75)")
          .replace("(0.16, 0.20, 0.30, 1)", "(0.26, 0.22, 0.24, 1)")
          .replace("(0.95, 0.97, 1.0)", "(1.0, 0.94, 0.86)").replace("(0.75, 0.85, 1.0)", "(1.0, 0.82, 0.66)").replace("(0.7, 0.8, 1.0)", "(1.0, 0.78, 0.6)"))
exec(_stage)
