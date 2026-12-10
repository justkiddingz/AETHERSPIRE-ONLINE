"""
Colour variants of the rigged cat (user 2026-12-10: "ทำเพิ่มอีก 2 สี เปลี่ยนแค่สีโทนหลัก(เทา) ขาว และชมพู").
Duplicates the whole cat (TG_LP2 body + TG_Rig + every TGP_* part, wings/eyes/collar/halo unchanged) twice, repaints ONLY the body's grey tone
(black ears/legs/tail stay), and stands the copies beside the grey original:  TG_LP2_White at x=+3.6,  TG_LP2_Orange at x=+0.6  (grey stays at x=6.6).
Re-running removes the old variants first. Names: body TG_LP2_White / TG_LP2_Orange, rigs TG_Rig_White / TG_Rig_Orange, parts get the suffix _White / _Orange.
"""
import bpy

sc = bpy.context.scene
SRC_BODY = "TG_LP2"; SRC_RIG = "TG_Rig"
VARS = (("White", 3.6, "WHITE"), ("Orange", 0.6, "ORANGE"))
src_body = bpy.data.objects[SRC_BODY]; src_rig = bpy.data.objects[SRC_RIG]
parts = [o for o in bpy.data.objects if o.name.startswith("TGP_") and not o.name.endswith(("_White", "_Orange", "_Pink"))]   # includes children of children (halo crystals)
col_parts = bpy.data.collections.get("COL_TG_Parts")

# remove old variants (incl. the replaced Pink one)
for suf in [v[0] for v in VARS] + ["Pink"]:
    for o in [o for o in bpy.data.objects if o.name.endswith("_" + suf) and (o.name.startswith("TGP_") or o.name.startswith("TG_"))]:
        bpy.data.objects.remove(o, do_unlink=True)

src_act = src_rig.animation_data.action if src_rig.animation_data else None
dx0 = src_body.location.x
made = {}
for suf, x, pal in VARS:
    bpy.ops.object.select_all(action="DESELECT")
    sel = [src_body, src_rig] + parts
    for o in sel:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = src_body
    bpy.ops.object.duplicate(linked=False)
    new = list(bpy.context.selected_objects)
    nb = next(o for o in new if o.type == "MESH" and o.name.startswith(SRC_BODY + "."))
    nr = next(o for o in new if o.type == "ARMATURE")
    nb.name = "TG_LP2_" + suf; nr.name = "TG_Rig_" + suf
    nb.data.name = "TG_LP2_" + suf + "_mesh"; nr.data.name = "TG_Rig_" + suf + "_arm"
    for o in new:
        if o is not nb and o is not nr and o.name.startswith("TGP_"):
            base = o.name.rsplit(".", 1)[0]
            o.name = base + "_" + suf
    # keep the original shared action so the variants animate identically
    if nr.animation_data:
        nr.animation_data.action = src_act
    # armature modifier -> own rig, parent stays the new rig
    for md in nb.modifiers:
        if md.type == "ARMATURE":
            md.object = nr
    # offset: move the rig (children follow); body is parented to rig? keep both consistent
    dx = x - dx0
    top = [o for o in (nb, nr) if o.parent is None]
    for o in top:
        o.location.x += dx
    # repaint ONLY the grey body tone
    g = {"HOSTNAME": nb.name, "PALETTE": pal, "MATNAME": "LP_Fur_" + suf, "BRIGHT": None}
    g.pop("BRIGHT")
    exec(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\pet_tg_lp2_paint.py", encoding="utf-8").read(), g)
    m = bpy.data.materials["LP_Fur_" + suf]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 1.0
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    if suf == "Orange":                          # brows white on the orange cat too (user 2026-12-10)
        bm = bpy.data.materials.get("TGP_Brow_Orange") or bpy.data.materials.new("TGP_Brow_Orange")
        bm.use_nodes = True
        bb = next(n for n in bm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bb.inputs["Base Color"].default_value = (0.97, 0.97, 0.98, 1); bb.inputs["Roughness"].default_value = 0.6
        for o in new:
            if o.name.startswith("TGP_Brow_") and o.type == "MESH":
                o.data.materials.clear(); o.data.materials.append(bm)
    made[suf] = (nb.name, nr.name, len(new))
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
print("variants:", made)
