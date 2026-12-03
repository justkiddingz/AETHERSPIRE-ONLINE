"""
Aetherspire - export the 7 floors of weapon SKINS (user 2026-12-03: "add weapons to the skins system").
Needs scene "WeaponFloors" built by weapon_floors.py (objects F<n><S/D/I>_<Weapon>_<colour>).
Writes Assets/Blender/WeaponSkins/weapons_F<n>.glb (one per floor) + weapon_skins_meta.json.
In Roblox every weapon template (ReplicatedStorage.Assets.WeaponSkins.<Set>.<Template>) is rebuilt from the meta:
  per MeshPart: name, colour, metal flag, centre relative to the weapon's GRIP origin (metres, already scaled to the in-game
  size) and dims. Studio (ServerStorage.WeaponSkinBuilder / execute_luau) places  Grip.CFrame * CFrame.new(-x, z, y) * 2.85.
Templates / origins / in-game scale (measured against the existing Assets.Weapons models, 2026-12-03):
  Greatsword (x 0)  DawnSword (x 1.3, x1.2)  DawnShield (x 2.2)  NightfangR (3.2) NightfangL (3.6)  Bow (4.8, x0.969)
  Spear (x 9.0, x1.0 - measured: Wood 4.56 studs = 1.6 m)  AetherStaff (6.0)  SoulGrimoire = back + OPEN front (x 7.2895)   SoulGrimoireClosed = back + front turned shut
No glow anywhere: materials are Metal / SmoothPlastic only.
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/weapon_skin_export.py", encoding="utf-8").read())
"""
import os, json, math, bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "WeaponSkins")
os.makedirs(OUT, exist_ok=True)
SC = bpy.data.scenes["WeaponFloors"]
bpy.context.window.scene = SC
ROW = 3.2

# template -> (object prefixes, origin x, in-game scale)
def templates(f):
    S, D, I = f"F{f}S_", f"F{f}D_", f"F{f}I_"
    return {
        f"F{f}S": [("Greatsword", [(S + "Greatsword_", "")], 0.0, 1.0),
                   ("DawnSword", [(S + "Sword_", "")], 1.3, 1.2),
                   ("DawnShield", [(S + "Shield_", "")], 2.2, 1.0)],
        f"F{f}D": [("NightfangR", [(D + "DaggerR_", "")], 3.2, 1.0),
                   ("NightfangL", [(D + "DaggerL_", "")], 3.6, 1.0),
                   ("Bow", [(D + "Bow_", "")], 4.8, 0.969),
                   ("Spear", [(D + "Spear_", "")], 9.0, 1.0)],
        f"F{f}I": [("AetherStaff", [(I + "Staff_", "")], 6.0, 1.0),
                   ("SoulGrimoire", [(I + "GrimoireBack_", "Back_"), (I + "GrimoireFront_", "Front_")], 7.2895, 1.0),
                   ("SoulGrimoireClosed", [(I + "GrimoireBack_", "Back_"), (I + "ClosedFront_", "Front_")], 7.2895, 1.0)],
    }


def srgb(c):
    c = max(0.0, min(1.0, c))
    return 255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)


def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (lo + hi) / 2, hi - lo


def mat_info(o):
    m = o.data.materials[0]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = b.inputs["Base Color"].default_value
    return [round(srgb(col[0])), round(srgb(col[1])), round(srgb(col[2]))], b.inputs["Metallic"].default_value > 0.5


meta = {"parts": [], "scale": 2.85}
for f in range(1, 8):
    oy = -(f - 1) * ROW
    made = []  # temp closed-front copies
    for o in [o for o in bpy.data.objects if o.name.startswith(f"F{f}I_GrimoireFront_")]:
        c = o.copy()
        c.data = o.data
        c.name = o.name.replace("GrimoireFront_", "ClosedFront_")
        c.rotation_euler = (0, 0, 0)  # book shut
        SC.collection.objects.link(c)
        made.append(c)
    bpy.context.view_layer.update()
    used = {}
    for sc_code, groups in templates(f).items():
        for tpl, pres, ox, s in groups:
            for pre, tag in pres:
                for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(pre)), key=lambda x: x.name):
                    col = o.name[len(pre):]
                    cen, dim = bbox(o)
                    rel = Vector((cen.x - ox, cen.y - oy, cen.z)) * s
                    rgb, metal = mat_info(o)
                    meta["parts"].append({"set": sc_code, "tpl": tpl, "part": tag + col, "obj": o.name, "c": [round(v, 5) for v in rel],
                                          "d": [round(v * s, 5) for v in dim], "rgb": rgb, "metal": metal})
                    used[o.name] = o
    for o in bpy.data.objects:
        o.select_set(False)
    for o in used.values():
        o.hide_set(False)
        o.select_set(True)
    path = os.path.join(OUT, f"weapons_F{f}.glb")
    kw = dict(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_animations=False,
              export_cameras=False, export_lights=False, export_materials="EXPORT")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="NONE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_colors=False, **kw)
    print("[WSX] floor", f, len(used), "objects", round(os.path.getsize(path) / 1024), "KB")
    for c in made:
        bpy.data.objects.remove(c, do_unlink=True)
json.dump(meta, open(os.path.join(OUT, "weapon_skins_meta.json"), "w"), indent=0)
print("[WSX] parts:", len(meta["parts"]))
