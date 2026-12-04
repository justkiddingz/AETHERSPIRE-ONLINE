"""D2 Mirage Step - PREVIEW ONLY (user 2026-12-04 "เอาแบบก้าวเฉียงข้าง ทำใน blender ให้ดูก่อน").
Freezes a copy of the archer's body at the push-off frame (Strike 0.16) as a see-through navy/sky "mirage" left standing
where the archer was, so the sidestep can be judged together with the decoy idea. The in-game mirage is built later in
BowSkillClient (after the pose is approved).
Run AFTER bow_skills.py:  exec(open(r"<repo>/Assets/Blender/scripts/mirage_preview.py", encoding="utf-8").read())
"""
import bpy

SEG = 7 * 1.6          # BowMirage = 8th move of the preview strip
STRIKE = 0.16
COLL = "MiragePreview"

scn = bpy.context.window.scene
fps = scn.render.fps
old = bpy.data.collections.get(COLL)
if old:
    for o in list(old.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
scn.collection.children.link(coll)

mat = bpy.data.materials.get("Mirage_Ghost") or bpy.data.materials.new("Mirage_Ghost")
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.12, 0.25, 0.75, 1)
for key in ("Emission Color", "Emission"):
    if key in bsdf.inputs:
        bsdf.inputs[key].default_value = (0.43, 0.67, 1.0, 1)
if "Emission Strength" in bsdf.inputs:
    bsdf.inputs["Emission Strength"].default_value = 1.5
bsdf.inputs["Alpha"].default_value = 0.45
try:
    mat.surface_render_method = "BLENDED"
except Exception:
    pass
mat.diffuse_color = (0.35, 0.6, 1.0, 0.45)

f_strike = int((SEG + STRIKE) * fps)
scn.frame_set(f_strike - 6)   # the body just before the push-off (still on the idle spot)
dg = bpy.context.evaluated_depsgraph_get()
for o in [o for o in scn.objects if o.name.startswith("BowC_") and o.type == "MESH"
          and o.name not in ("BowC_Ground", "BowC_Target")]:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.materials.clear()
    me.materials.append(mat)
    g = bpy.data.objects.new("Mirage_" + o.name[5:], me)
    g.matrix_world = o.matrix_world.copy()
    coll.objects.link(g)
    # hidden until the push-off, then stays (the in-game mirage lasts a few seconds)
    for f, hide in ((0, True), (f_strike - 1, True), (f_strike, False), (int((SEG + 1.6) * fps), True)):
        g.hide_viewport = g.hide_render = hide
        g.keyframe_insert("hide_viewport", frame=f)
        g.keyframe_insert("hide_render", frame=f)
print("[MIRAGE PREVIEW] ghost parts", len(coll.objects), "appear at frame", f_strike)
