"""
Rig for TG_LowPoly (the cleaned-up, painted TripoSG cat). 20 bones, automatic weights from distance to each bone segment (Gaussian falloff, top-3 per vertex, normalised)
-> Armature modifier. Landmarks measured on the mesh (paw clusters, ear tips, tail centre per height). Local frame: Z up, cat faces -Y, yawed ~22 deg toward -X as modelled.
Names: R = the cat's right (viewer's left, smaller x), L = the cat's left. Root on the floor.
Bones: Root, Hips, Chest, Neck, Head, Ear_R/L, Tail1-4, Leg_F_R/L_Up + _Low, Leg_B_R/L_Up + _Low.
"""
import bpy, math
import numpy as np
from mathutils import Vector

sc = bpy.context.scene
mesh_ob = bpy.data.objects["TG_LowPoly"]
for nm in ("TG_Rig",):
    if nm in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
for m in list(mesh_ob.modifiers):
    if m.type == "ARMATURE":
        mesh_ob.modifiers.remove(m)
mesh_ob.parent = None
mesh_ob.vertex_groups.clear()

me = mesh_ob.data
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
zmin = co[:, 2].min()
V = lambda x, y, Z: Vector((x, y, Z + zmin))          # Z = height above the floor

# ---- landmarks (local metres, from the measurements printed for this mesh)
HX = -0.12                                           # head / body centre line x
B = {}                                               # name -> (head, tail, parent, sigma)
B["Root"] = (V(HX + 0.05, 0.05, 0.0), V(HX + 0.05, 0.05, 0.12), None, 0.0)
B["Hips"] = (V(0.06, 0.30, 0.42), V(-0.02, 0.10, 0.43), "Root", 0.17)
B["Chest"] = (V(-0.02, 0.10, 0.43), V(-0.11, -0.13, 0.44), "Hips", 0.17)
B["Neck"] = (V(-0.11, -0.12, 0.46), V(HX, -0.20, 0.62), "Chest", 0.11)
B["Head"] = (V(HX, -0.20, 0.62), V(HX, -0.22, 0.96), "Neck", 0.24)
B["Ear_R"] = (V(HX - 0.17, -0.22, 0.88), V(-0.341, -0.222, 1.00), "Head", 0.075)
B["Ear_L"] = (V(HX + 0.17, -0.22, 0.88), V(0.127, -0.223, 1.00), "Head", 0.075)
tail_pts = [V(0.10, 0.30, 0.42), V(0.17, 0.33, 0.55), V(0.21, 0.33, 0.70), V(0.24, 0.34, 0.84), V(0.27, 0.36, 1.00)]
for i in range(4):
    B["Tail%d" % (i + 1)] = (tail_pts[i], tail_pts[i + 1], "Hips" if i == 0 else "Tail%d" % i, 0.075)
paws = {"F_R": (-0.212, -0.096), "F_L": (-0.028, -0.166), "B_R": (-0.046, 0.324), "B_L": (0.164, 0.260)}
for k, (x, y) in paws.items():
    top = 0.40 if k.startswith("F") else 0.40
    B["Leg_%s_Up" % k] = (V(x, y, top), V(x, y, 0.20), "Chest" if k.startswith("F") else "Hips", 0.075)
    B["Leg_%s_Low" % k] = (V(x, y, 0.20), V(x, y, 0.03), "Leg_%s_Up" % k, 0.07)

# ---- armature
ad = bpy.data.armatures.new("TG_Rig")
arm = bpy.data.objects.new("TG_Rig", ad); sc.collection.objects.link(arm)
arm.location = mesh_ob.location.copy()
bpy.context.view_layer.objects.active = arm
for o in bpy.context.selected_objects:
    o.select_set(False)
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for nm, (h, t, par, sg) in B.items():
    eb = ad.edit_bones.new(nm); eb.head, eb.tail = h, t
for nm, (h, t, par, sg) in B.items():
    if par:
        ad.edit_bones[nm].parent = ad.edit_bones[par]
bpy.ops.object.mode_set(mode="OBJECT")
ad.display_type = "OCTAHEDRAL"; arm.show_in_front = True


def seg_dist(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(1e-9, ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


names = [k for k in B if k != "Root"]
W = np.zeros((n, len(names)))
for j, nm in enumerate(names):
    h, t, par, sg = B[nm]
    d = seg_dist(co, np.array(h[:]), np.array(t[:]))
    W[:, j] = np.exp(-(d / sg) ** 2)
# keep the 3 strongest per vertex, normalise
idx = np.argsort(-W, axis=1)[:, :3]
for j, nm in enumerate(names):
    mesh_ob.vertex_groups.new(name=nm)
for i in range(n):
    ws = W[i, idx[i]]
    s = ws.sum()
    if s < 1e-6:
        mesh_ob.vertex_groups["Hips"].add([i], 1.0, "REPLACE"); continue
    for w, j in zip(ws / s, idx[i]):
        if w > 0.02:
            mesh_ob.vertex_groups[names[j]].add([i], float(w), "REPLACE")
mesh_ob.parent = arm
mesh_ob.matrix_parent_inverse = arm.matrix_world.inverted()
md = mesh_ob.modifiers.new("Armature", "ARMATURE"); md.object = arm
print("rig built:", len(B), "bones,", n, "vertices weighted")
