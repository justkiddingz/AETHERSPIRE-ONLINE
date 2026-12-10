"""
Skeleton for the baby dragon (run AFTER pet_dragon_build.py, once per colour variant with the same DR_VARIANT / DR_CX globals as the build).
Armature "DR_Rig<SUF>" inside the dragon's collection, 17 bones:
Root > Spine > { Head > {EarL, EarR}, WingL, WingR, LegFL, LegFR, LegHL, LegHR, Tail1 > Tail2 > Tail3 }
Every mesh keeps its own object + an Armature modifier + vertex groups (weight 1.0 on one bone; the tail and its spikes are blended along y so it bends).
Bones are in world coordinates (rig object at the origin). The dragon ALWAYS flies (user 2026-12-10): there is no ground contact, the legs are tucked by the animations.
Run: DR_VARIANT = "red"; DR_CX = 34.5; exec(open(r"<repo>/Assets/Blender/scripts/pet_dragon_rig.py", encoding="utf-8").read())
"""
import bpy
from mathutils import Vector

CX = globals().get("DR_CX", 31.0)
VARIANT = globals().get("DR_VARIANT", "teal")
SUF = {"teal": "", "red": "_Red", "green": "_Green"}[VARIANT]
COLNAME = "SimpleDragon" + SUF
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc
col = bpy.data.collections[COLNAME]
RIGNAME = "DR_Rig" + SUF

# ---- clean an old rig of this variant
old = bpy.data.objects.get(RIGNAME)
if old:
    for ob in list(col.objects):
        for m in [m for m in ob.modifiers if m.type == "ARMATURE"]:
            ob.modifiers.remove(m)
        if ob.parent == old:
            mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
    ad = old.data
    bpy.data.objects.remove(old, do_unlink=True)
    bpy.data.armatures.remove(ad)

# ---- free the meshes from the build's object parenting (keep their transforms)
meshes = [o for o in col.objects if o.type == "MESH"]
for ob in meshes:
    mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
    ob.vertex_groups.clear()

# ---- bones: name -> (head, tail, parent), x relative to the dragon centre (+ CX), L = +x
B = {
    "Root":  ((0, 0.00, 0.30), (0, 0.00, 0.40), None),
    "Spine": ((0, 0.00, 0.30), (0, -0.20, 0.30), "Root"),
    "Head":  ((0, -0.12, 0.45), (0, -0.12, 0.76), "Spine"),
    "EarL":  ((0.19, -0.12, 0.62), (0.32, -0.07, 0.73), "Head"),
    "EarR":  ((-0.19, -0.12, 0.62), (-0.32, -0.07, 0.73), "Head"),
    "WingL": ((0.12, 0.08, 0.45), (0.47, 0.234, 0.758), "Spine"),
    "WingR": ((-0.12, 0.08, 0.45), (-0.47, 0.234, 0.758), "Spine"),
    "LegFL": ((0.12, -0.175, 0.31), (0.12, -0.175, 0.03), "Spine"),
    "LegFR": ((-0.12, -0.175, 0.31), (-0.12, -0.175, 0.03), "Spine"),
    "LegHL": ((0.16, 0.17, 0.34), (0.16, 0.17, 0.03), "Spine"),
    "LegHR": ((-0.16, 0.17, 0.34), (-0.16, 0.17, 0.03), "Spine"),
    "Tail1": ((0, 0.22, 0.27), (0, 0.34, 0.20), "Spine"),
    "Tail2": ((0, 0.34, 0.20), (0, 0.47, 0.19), "Tail1"),
    "Tail3": ((0, 0.47, 0.19), (0, 0.65, 0.325), "Tail2"),
}
arm = bpy.data.armatures.new(RIGNAME)
rig = bpy.data.objects.new(RIGNAME, arm)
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
        if name in ("Tail2", "Tail3"):
            eb[name].use_connect = True
bpy.ops.object.mode_set(mode="OBJECT")
rig.select_set(False)
rig.show_in_front = True
arm.display_type = "OCTAHEDRAL"

# ---- weights, by part name (names carry the variant suffix)
def base(n):
    n = n[3:] if n.startswith("DR_") else n                 # DR_Head_Red -> Head_Red
    return n[:len(n) - len(SUF)] if SUF and n.endswith(SUF) else n
SPINE = ("Body", "Belly", "BackSpikes", "Collar", "Crystal", "Bezel")
HEAD = ("Head", "HornL", "HornR", "EyeRing", "EyeWhite", "EyeIris", "EyeIris2", "EyePupil", "EyeShine", "EyeBrow", "Nose", "Mouth", "HeadSpikes")
SIMPLE = {"EarL": "EarL", "EarR": "EarR", "EarInL": "EarL", "EarInR": "EarR",
          "WingL": "WingL", "MembraneL": "WingL", "WingGlowL": "WingL", "WingR": "WingR", "MembraneR": "WingR", "WingGlowR": "WingR",
          "TailFlame": "Tail3", "TailFlameCore": "Tail3", "TailTip": "Tail3"}
for s_ in ("FL", "FR", "HL", "HR"):
    SIMPLE["Leg" + s_] = "Leg" + s_
    SIMPLE["Claws" + s_] = "Leg" + s_
for n_ in SPINE: SIMPLE[n_] = "Spine"
for n_ in HEAD: SIMPLE[n_] = "Head"

def smooth(a, b, v):
    t = max(0.0, min(1.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)

for ob in meshes:
    n = base(ob.name)
    if n in ("Tail", "TailSpikes"):
        vg = {k: ob.vertex_groups.new(name=k) for k in ("Tail1", "Tail2", "Tail3")}
        for v in ob.data.vertices:
            y = (ob.matrix_world @ v.co).y
            w2 = smooth(0.26, 0.42, y) * (1 - smooth(0.42, 0.54, y))       # Tail2 peaks in the middle
            w3 = smooth(0.42, 0.54, y)
            w1 = max(0.0, 1.0 - w2 - w3)
            for g, w in (("Tail1", w1), ("Tail2", w2), ("Tail3", w3)):
                if w > 0.001: vg[g].add([v.index], w, "REPLACE")
    elif n in SIMPLE:
        g = ob.vertex_groups.new(name=SIMPLE[n])
        g.add([v.index for v in ob.data.vertices], 1.0, "REPLACE")
    else:
        print("no bone for", ob.name); continue
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = rig
    ob.parent = rig
    ob.matrix_parent_inverse = rig.matrix_world.inverted()
print("[" + RIGNAME + "]", len(B), "bones,", len([o for o in meshes if o.modifiers]), "meshes skinned")
