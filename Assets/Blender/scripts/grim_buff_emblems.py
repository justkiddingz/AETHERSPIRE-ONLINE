"""Soul Grimoire BUFF EMBLEMS (project standard: symbol over the head + 3 turning frame layers). Helpers = sws_buff_emblems.py.
  Pact_Core    : a slit-pupil eye (the pact) with rising chevrons          (verb: MAGIC POWER UP)
  Twin_Core    : two overlapping masked heads, the back one offset         (verb: A SECOND SHADOW STRIKES WITH YOU)
  Harvest_Core : a scythe crescent over a soul orb with two rising arrows  (verb: SOULS FLOW BACK - party)
Exports Assets/Blender/GrimShadows/GrimBuffEmblems.glb.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_t = open(os.path.join(REPO, "Assets", "Blender", "scripts", "sws_buff_emblems.py"), encoding="utf-8").read()
_pre = _t[:_t.index("def make_core(kind):")]
_pre = _pre.replace('"SwsSkillFX", "SwsBuffEmblems.glb"', '"GrimShadows", "GrimBuffEmblems.glb"').replace('COLL = "SwsBuffEmblems"', 'COLL = "GrimBuffEmblems"')
exec(_pre)


def eye(w, h):
    pts = [(-w / 2 + w * i / 16, h / 2 * math.sin(math.pi * i / 16)) for i in range(17)]
    pts += [(w / 2 - w * i / 16, -h / 2 * math.sin(math.pi * i / 16)) for i in range(1, 16)]
    return pts


def mask(cx, cz, s):
    """horned mask silhouette"""
    return [(cx - s * 0.5, cz + s * 0.95), (cx - s * 0.3, cz + s * 0.45), (cx + s * 0.3, cz + s * 0.45), (cx + s * 0.5, cz + s * 0.95),
            (cx + s * 0.56, cz + s * 0.1), (cx + s * 0.34, cz - s * 0.45), (cx, cz - s * 0.85), (cx - s * 0.34, cz - s * 0.45), (cx - s * 0.56, cz + s * 0.1)]


def arrow(cx, cz, w, h):
    return [(cx, cz + h / 2), (cx + w / 2, cz), (cx + w / 6, cz), (cx + w / 6, cz - h / 2), (cx - w / 6, cz - h / 2), (cx - w / 6, cz), (cx - w / 2, cz)]


def make_core(kind):
    base, det = bmesh.new(), bmesh.new()
    if kind == "Pact":
        solid(base, eye(2.2, 1.3), 0.0, 0.05)
        solid(det, [(0, 0.58), (0.17, 0), (0, -0.58), (-0.17, 0)], 0.0, 0.05)
        for z in (0.82, 1.12):
            solid(det, [(-0.42, z - 0.16), (0, z + 0.1), (0.42, z - 0.16), (0.42, z - 0.01), (0, z + 0.27), (-0.42, z - 0.01)], 0.0, 0.05)
    elif kind == "Twin":
        solid(base, mask(-0.45, 0.1, 0.95), 0.0, 0.05)
        solid(det, mask(0.55, -0.15, 0.8), 0.0, 0.05)
        for x in (-0.68, -0.22):
            solid(det, [(x - 0.17, 0.24), (x + 0.17, 0.2), (x, 0.08)], 0.0, 0.05)
    else:
        blade = [(math.cos(a) * 1.15, math.sin(a) * 1.15) for a in (math.radians(20 + i * 10) for i in range(15))]
        blade += [(math.cos(a) * 0.8, math.sin(a) * 0.8 - 0.1) for a in (math.radians(150 - i * 10) for i in range(13))]
        solid(base, blade, 0.0, 0.05)
        solid(det, disc(0, -0.25, 0.42, 24), 0.0, 0.05)
        solid(det, arrow(-0.9, -0.45, 0.46, 0.7), 0.0, 0.05)
        solid(det, arrow(0.9, -0.45, 0.46, 0.7), 0.0, 0.05)
    return base, det


for k in ("Pact", "Twin", "Harvest"):
    base, det = make_core(k)
    add(k + "_Core", base)
    add(k + "_Detail", det)
    b2, d2 = make_core(k)
    d2.free()
    add(k + "_Aura", b2)

bm = bmesh.new()
band(bm, 1.66, 1.75, 0, 2 * math.pi, 0.0, 0.05, 72)
add("Frame_Outer", bm)
bm = bmesh.new()
band(bm, 1.485, 1.555, math.radians(25), math.radians(205), 0.0, 0.05, 40)
add("Frame_HalfA", bm)
bm = bmesh.new()
band(bm, 1.28, 1.36, math.radians(-55), math.radians(125), 0.0, 0.05, 40)
add("Frame_HalfB", bm)

for o in list(bpy.context.view_layer.objects):
    o.select_set(False)
bpy.context.view_layer.update()
for o in coll.objects:
    o.select_set(True)
saved = {o.name: o.location.copy() for o in coll.objects}
for o in coll.objects:
    o.location = (0, 0, 0)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in coll.objects:
    o.location = saved[o.name]
print("[GRIM EMBLEMS]", [(o.name, len(o.data.polygons)) for o in coll.objects], OUT)
