"""
Skeleton for the SimpleCat (run AFTER pet_simple_cat_build.py).  Armature "SC_Rig" (collection SimpleCat), 14 bones (incl. WingL/WingR):
Root > Spine > { Head > {EarL, EarR}, WingL, WingR, LegFL, LegFR, LegHL, LegHR, Tail1 > Tail2 > Tail3 }
Every mesh keeps its own object, gets an Armature modifier + vertex groups (weight 1.0 on one bone; the 3-segment tail is blended
50/50 at its joints so it bends). Face parts (eyes, nose, mouth) follow Head. Bones are in world coordinates (rig object at origin).
Run: exec(open(r"<repo>/Assets/Blender/scripts/pet_simple_cat_rig.py", encoding="utf-8").read())   (optional global SC_CX like the build)
"""
import bpy
from mathutils import Vector

CX = globals().get("SC_CX", 21.0)
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc
col = bpy.data.collections["SimpleCat"]

# ---- clean old rig
old = bpy.data.objects.get("SC_Rig")
if old:
    for ob in list(col.objects):
        for m in [m for m in ob.modifiers if m.type == "ARMATURE"]:
            ob.modifiers.remove(m)
        if ob.parent == old:
            mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
    ad = old.data
    bpy.data.objects.remove(old, do_unlink=True)
    bpy.data.armatures.remove(ad)

# ---- free the meshes from the old object-parenting (keep transforms)
meshes = [o for o in col.objects if o.type == "MESH"]
for ob in meshes:
    mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
    ob.vertex_groups.clear()

# ---- bones (x relative to the cat centre, then + CX)
B = {
    "Root":  ((0, 0.08, 0.25), (0, 0.08, 0.33), None),
    "Spine": ((0, 0.28, 0.36), (0, -0.08, 0.36), "Root"),
    "Head":  ((0, -0.10, 0.46), (0, -0.15, 0.72), "Spine"),
    "EarL":  ((0.16, -0.15, 0.75), (0.18, -0.15, 0.93), "Head"),
    "EarR":  ((-0.16, -0.15, 0.75), (-0.18, -0.15, 0.93), "Head"),
    "LegFL": ((0.1125, -0.135, 0.23), (0.1125, -0.135, 0.02), "Spine"),
    "LegFR": ((-0.1125, -0.135, 0.23), (-0.1125, -0.135, 0.02), "Spine"),
    "LegHL": ((0.1125, 0.27, 0.23), (0.1125, 0.27, 0.02), "Spine"),
    "LegHR": ((-0.1125, 0.27, 0.23), (-0.1125, 0.27, 0.02), "Spine"),
    "WingL": ((0.10, 0.06, 0.50), (0.37, 0.17, 1.10), "Spine"),
    "WingR": ((-0.10, 0.06, 0.50), (-0.37, 0.17, 1.10), "Spine"),
    "Tail1": ((0, 0.32, 0.36), (0, 0.41, 0.46), "Spine"),
    "Tail2": ((0, 0.41, 0.46), (0, 0.46, 0.62), "Tail1"),
    "Tail3": ((0, 0.46, 0.62), (0, 0.46, 0.79), "Tail2"),
}
arm = bpy.data.armatures.new("SC_Rig")
rig = bpy.data.objects.new("SC_Rig", arm)
col.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = {}
for name, (h, t, par) in B.items():
    b = arm.edit_bones.new(name)
    b.head = Vector((CX + h[0], h[1], h[2]))
    b.tail = Vector((CX + t[0], t[1], t[2]))
    b.roll = 0
    eb[name] = b
for name, (h, t, par) in B.items():
    if par:
        eb[name].parent = eb[par]
        # joints of chains stay connected (tail), others float
        if name in ("Tail2", "Tail3"):
            eb[name].use_connect = True
bpy.ops.object.mode_set(mode="OBJECT")
rig.select_set(False)
rig.show_in_front = True
arm.display_type = "OCTAHEDRAL"

# ---- weights
MAIN = {"SC_Body": "Spine", "SC_Head": "Head", "SC_EarL": "EarL", "SC_EarR": "EarR",
        "SC_LegFL": "LegFL", "SC_LegFR": "LegFR", "SC_LegHL": "LegHL", "SC_LegHR": "LegHR"}
FACE = ("SC_EyeL", "SC_EyeR", "SC_EyeLShine", "SC_EyeRShine", "SC_Nose", "SC_Mouth")
for ob in meshes:
    n = ob.name
    if n == "SC_Tail":
        vg = {k: ob.vertex_groups.new(name=k) for k in ("Tail1", "Tail2", "Tail3")}
        for v in ob.data.vertices:
            z = (ob.matrix_world @ v.co).z
            if z < 0.41:      vg["Tail1"].add([v.index], 1.0, "REPLACE")                      # ring 0 (z .36)
            elif z < 0.55:    vg["Tail1"].add([v.index], 0.5, "REPLACE"); vg["Tail2"].add([v.index], 0.5, "REPLACE")   # ring 1 (z .46)
            elif z < 0.70:    vg["Tail2"].add([v.index], 0.5, "REPLACE"); vg["Tail3"].add([v.index], 0.5, "REPLACE")   # ring 2 (z .62)
            else:             vg["Tail3"].add([v.index], 1.0, "REPLACE")                      # ring 3 (z .79)
    elif n.startswith("SCX_Wing"):
        cx = sum((ob.matrix_world @ v.co).x for v in ob.data.vertices) / len(ob.data.vertices) - CX
        g = ob.vertex_groups.new(name="WingL" if cx > 0 else "WingR")
        g.add([v.index for v in ob.data.vertices], 1.0, "REPLACE")
    elif n.startswith("SCX_Collar") or n.startswith("SCX_Gem"):
        g = ob.vertex_groups.new(name="Spine")
        g.add([v.index for v in ob.data.vertices], 1.0, "REPLACE")
    elif n.startswith("SCX_"):
        g = ob.vertex_groups.new(name="Head")
        g.add([v.index for v in ob.data.vertices], 1.0, "REPLACE")
    else:
        bone = MAIN.get(n, "Head" if n in FACE else None)
        if not bone:
            print("no bone for", n); continue
        g = ob.vertex_groups.new(name=bone)
        g.add([v.index for v in ob.data.vertices], 1.0, "REPLACE")
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = rig
    ob.parent = rig
    ob.matrix_parent_inverse = rig.matrix_world.inverted()

print("[SimpleCatRig]", len(B), "bones,", len(meshes), "meshes skinned")
