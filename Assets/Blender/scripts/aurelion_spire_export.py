"""Export the walk-in Aether Spire (aurelion_spire_walkin.py) for Roblox: 4 pieces, each one mesh per colour (colour set in Studio from the json).
  SpireBody   static white/gold/stone/roof/glass body (everything except the pieces below)
  SpireGlow   static glowing aether (window panes, door tympanums, floor ring, dome eye, crystal) -> Neon
  SpireRings  the floating crown rings (spin + bob like before)
  SpireOrb    the floating orb + its gold rings + motes (spins + bobs, carries the PointLight)
GLB units = studs (m x 2.85), origin = the Blender origin (spire centre, dais bottom). json: part -> centre / size (studs, Blender xyz), hex colour, glow.
Run in Blender:  exec(open(this, encoding="utf-8").read())
"""
import json
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
OUT = os.path.join(REPO, "Assets", "Blender", "AurelionProps", "glb")
os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "aurelion_spire_walkin.py"), encoding="utf-8").read()
exec(src[:src.index("# ---------------------------------------------------------------- scenes + render")], globals())  # defines NS (+ patched aether_spire)
S = 2.85
OUT = os.path.join(REPO, "Assets", "Blender", "AurelionProps", "glb")   # (the exec above overwrites OUT)

NS["SECTION"] = False
NS["ORBK"] = NS["Kit"]()
k = NS["Kit"]()
NS["aether_spire"](k)
orb = NS["ORBK"]
NS["ORBK"] = None


def islands(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        grp, stack = [], [f]
        seen.add(f)
        while stack:
            g = stack.pop()
            grp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        stack.append(h)
        out.append(grp)
    return out


pieces = {"SpireBody": {}, "SpireGlow": {}, "SpireCrystal": {}, "SpireRings": {}, "SpireOrb": {}}
for col, bm in k.acc.items():
    if col == "aether":    # the crown crystal (high up) stays glowing; the windows / floor lines are plain blue (user 2026-12-10: too bright)
        for grp in islands(bm):
            vs = {v for f in grp for v in f.verts}
            dst = pieces["SpireCrystal" if min(v.co.z for v in vs) > 40 else "SpireGlow"].setdefault(col, bmesh.new())
            for f in grp:
                dst.faces.new([dst.verts.new(v.co) for v in f.verts])
        continue
    for grp in islands(bm):
        vs = {v for f in grp for v in f.verts}
        ring = min(v.co.z for v in vs) > 40 and max(math.hypot(v.co.x, v.co.y) for v in vs) > 5.5
        dst = pieces["SpireRings" if ring else "SpireBody"].setdefault(col, bmesh.new())
        for f in grp:
            dst.faces.new([dst.verts.new(v.co) for v in f.verts])
pieces["SpireOrb"] = orb.acc

ex = bpy.data.scenes.get("Spire_Export") or bpy.data.scenes.new("Spire_Export")
for o in list(ex.objects):
    bpy.data.objects.remove(o, do_unlink=True)
report = {}
for pname, cols in pieces.items():
    parts, objs = {}, []
    for col, bm in cols.items():
        if not bm.faces:
            continue
        bm = bm.copy() if pname != "SpireRings" and False else bm
        bmesh.ops.transform(bm, matrix=Matrix.Scale(S, 4), verts=bm.verts)
        # (no recalc_face_normals here: it flips whole overlapping shells; every primitive was already oriented by Kit.add)
        pts = [v.co.copy() for v in bm.verts]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        for v in bm.verts:
            v.co -= c
        me = bpy.data.meshes.new(pname + "__" + col)
        bm.to_mesh(me)
        ob = bpy.data.objects.new(pname + "__" + col, me)
        ob.location = c
        ex.collection.objects.link(ob)
        objs.append(ob)
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        parts[ob.name] = {"center": [round(c.x, 4), round(c.y, 4), round(c.z, 4)], "size": [round(hi.x - lo.x, 4), round(hi.y - lo.y, 4), round(hi.z - lo.z, 4)],
                          "hex": NS["PAL"][col], "glow": col == "aether", "tris": tris}
    bpy.context.window.scene = ex
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, pname + ".glb"), export_format="GLB", use_selection=False, export_apply=True,
                              export_cameras=False, export_lights=False, use_active_scene=True)
    json.dump(parts, open(os.path.join(OUT, pname + ".json"), "w"), indent=1)
    report[pname] = {n: p["tris"] for n, p in parts.items()}
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
print("SPIRE EXPORT", json.dumps(report))
