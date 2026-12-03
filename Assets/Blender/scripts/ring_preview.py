"""
Ring preview (user 2026-12-03): the worn ring of the 3 Floor 1 sets on the real hand block, bare (top row) and over
the in-game exported gloves (bottom row, ring = the "RingGloved" piece). Scene "RingPreview".
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/ring_preview.py", encoding="utf-8").read())
"""
import json
import os

import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
FLOOR = globals().get("FLOOR", 1)
NS = {"GT1_SCENE": "RingPreview", "GT1_NO_RUN": True}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "gear_t1.py"), encoding="utf-8").read(), NS)
sc = bpy.data.scenes["RingPreview"]
bpy.context.window.scene = sc
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
META = json.load(open(os.path.join(REPO, "Assets", "Blender", "Skins", "skins_meta.json"), encoding="utf-8"))["sets"]
LOOK = {"k": (1.0, 0.27), "t": (0.55, 0.38), "g": (0.15, 0.32), "m": (0, 0.55), "d": (0, 0.62), "c": (0, 0.7)}


def lin(c):
    return tuple(((x / 255) / 12.92) if x / 255 <= 0.04045 else (((x / 255) + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, col, metal=0.0, rough=0.5):
    m = bpy.data.materials.get("RP_" + name) or bpy.data.materials.new("RP_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m


def to_bl(v):
    return Vector((-v[0], v[2], v[1]))


def put(name, verts, faces, m, off):
    me = bpy.data.meshes.new(name)
    me.from_pydata([to_bl(p) + off for p in verts], [], faces)
    me.validate()
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def setmat(st, key):
    col = META[st]["colors"].get(key, META[st]["colors"]["m"])
    return mat(st + key, lin(col), *LOOK.get(key, (0, 0.5)))


skin = mat("skin", lin((236, 190, 150)), 0, 0.6)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, "Assets", "Blender", "Skins", f"skins_F{FLOOR}.glb"))
imp = [o for o in bpy.data.objects if o not in before]
gloves = {}
for o in imp:
    n = o.name.split(".")[0].split("__")
    if len(n) == 5 and n[2] == "Gloves" and n[3] in ("RightHand", "RightLowerArm"):
        gloves.setdefault(n[1], []).append((o, n[3], n[4]))
REST = NS["REST"]
codes = [f"F{FLOOR}S", f"F{FLOOR}D", f"F{FLOOR}I"]
for i, st in enumerate(codes):
    for j, gl in enumerate((False, True)):
        off = Vector((i * 2.2, 0, j * -1.6))
        for part in ("RightHand", "RightLowerArm"):
            v, f = NS["rbox"](NS["SIZES"][part], Vector(REST[part]), 0.04, 1)
            put(f"{st}_{gl}_{part}", v, f, skin, off)
        g = NS["ring_worn"](META[st]["stat"], Vector((NS["ARM_X"], NS["WRIST_Y"], 0)))
        for k, (v, f, key) in enumerate(g.parts):
            put(f"{st}_{gl}_ring{k}", v, f, setmat(st, key), off)
        if gl:
            # the exported pieces are centred on their own centroid; place them by the design glove box (y -0.78)
            pcs = gloves.get(st, [])
            for o, body, key in pcs:
                c = o.copy()
                c.data = o.data.copy()
                sc.collection.objects.link(c)
                c.location = o.location + to_bl(REST[body]) + off + Vector((0, 0, -0.28))
                c.data.materials.clear()
                c.data.materials.append(setmat(st, key))
for o in imp:
    bpy.data.objects.remove(o, do_unlink=True)
print("[RingPreview]", len(sc.objects), "objects")
