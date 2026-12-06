"""
Aetherspire Online - STAFF (Mage) BUFF EMBLEMS (user 2026-12-05: every buff gets the overhead emblem standard, themed + meaningful).
Reuses the helpers of sws_buff_emblems.py (exec of its text up to make_core). Arcane / frost cyan family, frame = the shared bow-style frame
(outer full ring + two half rings turning opposite ways), only the centre symbol differs.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/staff_buff_emblems.py", encoding="utf-8").read())
Exports Assets/Blender/StaffSkillFX/StaffBuffEmblems.glb. Same layout as the sws set: <Key>_Core / _Detail / (_Detail2) / _Aura + Frame_*.

  Intellect_Core  : faceted staff crystal (a tall diamond) with a 4-point sparkle star inside + two rising chevrons   (verb: MAGIC POWER UP)
  Flow_Core       : clock face with two hands, a double fast-forward chevron on the right                              (verb: TIME / COOLDOWN FASTER)
  Surge_Core      : a mana drop with a sparkle and two small rising arrows                                              (verb: MANA RUSHES IN)
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_t = open(os.path.join(REPO, "Assets", "Blender", "scripts", "sws_buff_emblems.py"), encoding="utf-8").read()
_pre = _t[:_t.index("def make_core(kind):")]
_pre = _pre.replace('"SwsSkillFX", "SwsBuffEmblems.glb"', '"StaffSkillFX", "StaffBuffEmblems.glb"').replace('COLL = "SwsBuffEmblems"', 'COLL = "StaffBuffEmblems"')
exec(_pre)


def diamond(cx, cz, w, h):
    """tall faceted crystal outline"""
    return [(cx, cz + h * 0.5), (cx + w * 0.5, cz + h * 0.12), (cx + w * 0.34, cz - h * 0.28), (cx, cz - h * 0.5),
            (cx - w * 0.34, cz - h * 0.28), (cx - w * 0.5, cz + h * 0.12)]


def sparkle4(cx, cz, ro, ri):
    pts = []
    for k in range(8):
        r = ro if k % 2 == 0 else ri
        a = math.pi / 2 + k * math.pi / 4
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def drop(cx, cz, h):
    """mana drop: round belly, pointed top"""
    r = h * 0.34
    pts = [(cx, cz + h * 0.5)]
    for k in range(0, 25):
        a = math.radians(-35 + k * (250 / 24))   # around the belly, from the right shoulder, over the bottom, to the left shoulder
        a = math.radians(35 - k * (250 / 24))
        pts.append((cx + r * math.cos(a), cz - h * 0.12 + r * math.sin(a)))
    return pts


def double_chevron_right(cx, cz, s):
    out = []
    for dx in (-s * 0.55, s * 0.35):
        out.append([(cx + dx - s * 0.5, cz + s), (cx + dx + s * 0.1, cz), (cx + dx - s * 0.5, cz - s), (cx + dx - s * 0.2, cz - s),
                    (cx + dx + s * 0.4, cz), (cx + dx - s * 0.2, cz + s)])
    return out


def make_core(kind):
    base, det, det2 = bmesh.new(), bmesh.new(), bmesh.new()
    if kind == "Intellect":
        solid(base, diamond(0, 0, 1.55, 2.3), 0.0, 0.05)
        solid(det, sparkle4(0, 0.05, 0.62, 0.14), 0.0, 0.05)
        solid(det, chevron(-1.15, -0.1, 0.34, 0.12), 0.0, 0.05)
        solid(det, chevron(1.15, -0.1, 0.34, 0.12), 0.0, 0.05)
        solid(det, chevron(-1.15, 0.3, 0.34, 0.12), 0.0, 0.05)
        solid(det, chevron(1.15, 0.3, 0.34, 0.12), 0.0, 0.05)
    elif kind == "Flow":
        # TIME / COOLDOWN FASTER: a clock face with its hands, ringed by a fast-turning arrow
        solid(base, disc(0, 0, 0.78, 48), 0.0, 0.05)
        solid(det, rect(0, 0.27, 0.13, 0.54), 0.0, 0.05)                         # minute hand (12 o'clock)
        solid(det, bar(0.17, -0.10, 0.40, 0.13, math.radians(-30)), 0.0, 0.05)    # hour hand (about 4 o'clock)
        solid(det, disc(0, 0, 0.1, 16), 0.0, 0.05)
        a0, a1 = math.radians(-200), math.radians(70)   # clockwise = time running FAST (head at a0)
        band(det, 0.98, 1.10, a0, a1, 0.0, 0.05, 40)
        ca, sa = math.cos(a0), math.sin(a0)
        tip = a0 - 0.42
        solid(det, [(ca * 0.86, sa * 0.86), (ca * 1.22, sa * 1.22), (1.04 * math.cos(tip), 1.04 * math.sin(tip))], 0.0, 0.05)
    else:
        solid(base, drop(0, 0, 2.2), 0.0, 0.05)
        solid(det, sparkle4(-0.1, -0.1, 0.42, 0.1), 0.0, 0.05)
        solid(det, arrow_up(-1.3, 0.1, 0.46, 0.7, 0.14), 0.0, 0.05)
        solid(det, arrow_up(1.3, 0.1, 0.46, 0.7, 0.14), 0.0, 0.05)
    return base, det, det2


for k in ("Intellect", "Flow", "Surge"):
    base, det, det2 = make_core(k)
    add(k + "_Core", base)
    add(k + "_Detail", det)
    det2.free()
    b2, d2, d3 = make_core(k)
    d2.free()
    d3.free()
    add(k + "_Aura", b2)

# ---------------------------------------------------------------- frame (same as the bow buff frame: outer ring + two turning half rings)
bm = bmesh.new()
band(bm, 1.66, 1.75, 0, 2 * math.pi, 0.0, 0.05, 72)
add("Frame_Outer", bm)
bm = bmesh.new()
band(bm, 1.485, 1.555, math.radians(25), math.radians(205), 0.0, 0.05, 40)
add("Frame_HalfA", bm)
bm = bmesh.new()
band(bm, 1.28, 1.36, math.radians(-55), math.radians(125), 0.0, 0.05, 40)
add("Frame_HalfB", bm)

print("[STAFF EMBLEMS]", [(o.name, len(o.data.polygons)) for o in coll.objects])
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
print("[STAFF EMBLEMS] exported", OUT)
