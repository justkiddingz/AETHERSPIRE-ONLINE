"""
Aetherspire Online - GALEWIND SPEAR BUFF EMBLEMS (buff standard: symbol over the head, frame = outer ring + two turning half rings).
Wind-green family. Reuses the helpers of sws_buff_emblems.py.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/spear_buff_emblems.py", encoding="utf-8").read())
Exports Assets/Blender/SpearSkillFX/SpearBuffEmblems.glb.   <Key>_Core / _Detail / _Aura + Frame_*.

  Keen_Core   : long spear head (leaf blade) pointing up, a pierce notch + two outward arrows         (verb: PIERCE ARMOUR + REACH)
  Tail_Core   : three wind streaks with a double fast-forward chevron                                  (verb: SPEED + DAMAGE, party)
  Storm_Core  : four-blade wind pinwheel (cyclone) on a disc, two rising arrows                        (verb: STORM POWER)
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_t = open(os.path.join(REPO, "Assets", "Blender", "scripts", "sws_buff_emblems.py"), encoding="utf-8").read()
_pre = _t[:_t.index("def make_core(kind):")]
_pre = _pre.replace('"SwsSkillFX", "SwsBuffEmblems.glb"', '"SpearSkillFX", "SpearBuffEmblems.glb"').replace('COLL = "SwsBuffEmblems"', 'COLL = "SpearBuffEmblems"')
exec(_pre)


def spearhead(cx, cz, w, h):
    """leaf-shaped blade, point up, with a short socket"""
    return [(cx, cz + h * 0.5), (cx + w * 0.5, cz + h * 0.05), (cx + w * 0.16, cz - h * 0.22), (cx + w * 0.1, cz - h * 0.5),
            (cx - w * 0.1, cz - h * 0.5), (cx - w * 0.16, cz - h * 0.22), (cx - w * 0.5, cz + h * 0.05)]


def streak(cx, cz, length, th):
    """tapered wind streak pointing right"""
    return [(cx - length / 2, cz + th / 2), (cx + length * 0.2, cz + th / 2), (cx + length / 2, cz), (cx + length * 0.2, cz - th / 2), (cx - length / 2, cz - th / 2)]


def double_chevron_right(cx, cz, s):
    out = []
    for dx in (-s * 0.55, s * 0.35):
        out.append([(cx + dx - s * 0.5, cz + s), (cx + dx + s * 0.1, cz), (cx + dx - s * 0.5, cz - s), (cx + dx - s * 0.2, cz - s),
                    (cx + dx + s * 0.4, cz), (cx + dx - s * 0.2, cz + s)])
    return out


def pinwheel_blade(a, r0, r1, w):
    ca, sa = math.cos(a), math.sin(a)
    pa = a + math.pi / 2
    cp, sp = math.cos(pa), math.sin(pa)
    return [(ca * r0 + cp * w * 0.5, sa * r0 + sp * w * 0.5), (ca * r1 + cp * w * 0.9, sa * r1 + sp * w * 0.9),
            (ca * (r1 + 0.18) + cp * w * 0.2, sa * (r1 + 0.18) + sp * w * 0.2), (ca * r0 - cp * w * 0.5, sa * r0 - sp * w * 0.5)]


def make_core(kind):
    base, det, det2 = bmesh.new(), bmesh.new(), bmesh.new()
    if kind == "Keen":
        solid(base, spearhead(0, 0.05, 1.1, 2.3), 0.0, 0.05)
        solid(det, rect(0, 0.2, 0.1, 1.1), 0.0, 0.05)              # blade mid-rib
        solid(det, arrow_up(-1.25, 0.15, 0.42, 0.6, 0.14), 0.0, 0.05)
        solid(det, arrow_up(1.25, 0.15, 0.42, 0.6, 0.14), 0.0, 0.05)
        solid(det, rect(0, -0.62, 0.8, 0.09), 0.0, 0.05)           # pierced plate line
    elif kind == "Tail":
        solid(base, streak(-0.2, 0.55, 1.9, 0.34), 0.0, 0.05)
        solid(base, streak(-0.35, 0.0, 2.3, 0.34), 0.0, 0.05)
        solid(base, streak(-0.2, -0.55, 1.9, 0.34), 0.0, 0.05)
        for ch in double_chevron_right(1.0, 0.0, 0.5):
            solid(det, ch, 0.0, 0.05)
    else:
        solid(base, disc(0, 0, 0.5, 32), 0.0, 0.05)
        for k in range(4):
            solid(base, pinwheel_blade(k * math.pi / 2 + 0.3, 0.35, 1.05, 0.55), 0.0, 0.05)
        solid(det, disc(0, 0, 0.2, 20), 0.0, 0.05)
        solid(det, arrow_up(-1.3, 0.1, 0.42, 0.6, 0.14), 0.0, 0.05)
        solid(det, arrow_up(1.3, 0.1, 0.42, 0.6, 0.14), 0.0, 0.05)
    return base, det, det2


for k in ("Keen", "Tail", "Storm"):
    base, det, det2 = make_core(k)
    add(k + "_Core", base)
    add(k + "_Detail", det)
    det2.free()
    b2, d2, d3 = make_core(k)
    d2.free()
    d3.free()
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

print("[SPEAR EMBLEMS]", [(o.name, len(o.data.polygons)) for o in coll.objects])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for o in list(bpy.context.view_layer.objects):
    try:
        o.select_set(False)
    except Exception:
        pass
bpy.context.view_layer.update()
for o in coll.objects:
    try:
        o.select_set(True)
    except Exception as e:
        print("select failed", o.name, e)
saved = {o.name: o.location.copy() for o in coll.objects}
for o in coll.objects:
    o.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in coll.objects:
    o.location = saved[o.name]
print("[SPEAR EMBLEMS] exported", OUT)
