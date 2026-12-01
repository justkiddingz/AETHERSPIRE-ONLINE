"""Warp preview: warp_anim.py (moves) + warp_fx_kit.py (meshes) keyed together in scene "WarpAnim" so the whole
sequence can be scrubbed in Blender. Run warp_fx_kit.py once first, then:
    exec(open(r"<repo>/Assets/Blender/scripts/warp_preview.py", encoding="utf-8").read())
"""
import os, math
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\\Users\\taego\\Desktop\\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "warp_anim.py"), encoding="utf-8").read())
import bpy
from mathutils import Vector

scn = bpy.data.scenes["WarpAnim"]
bpy.context.window.scene = scn
fxs = bpy.data.scenes["WarpFX"]


def emis(name, rgb, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
            break
    b.inputs["Emission Strength"].default_value = strength
    return m


TEAL, GOLD, WHITE = emis("WP_Teal", (0.35, 1.0, 0.9), 4), emis("WP_Gold", (1.0, 0.8, 0.35), 3), emis("WP_White", (1, 1, 1), 8)


def inst(src, name, mat):
    me = fxs.objects[src].data.copy()
    me.materials.clear()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    scn.collection.objects.link(ob)
    return ob


FPSV = 60
outer, inner = inst("FX_WarpRingOuter", "WP_RingOuter", TEAL), inst("FX_WarpRingInner", "WP_RingInner", GOLD)
scan, spire = inst("FX_ScanRing", "WP_Scan", TEAL), inst("FX_LightSpire", "WP_Spire", WHITE)
body = [o for o in scn.objects if o.name.startswith("SPC_") and o.type == "MESH" and "Ground" not in o.name]
OUT_END, IN_START = 2.15, 2.15 + 0.4


def key(ob, f, loc=None, rotz=None, sc=None):
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=f)
    if rotz is not None:
        ob.rotation_euler = (0, 0, rotz)
        ob.keyframe_insert("rotation_euler", frame=f)
    if sc is not None:
        ob.scale = sc
        ob.keyframe_insert("scale", frame=f)


Z = 0.05
for f in range(0, int(OUT_END * FPSV) + 30):
    t = f / FPSV
    k = 1 - (1 - min(1, t / 0.3)) ** 3
    gone = t > 2.4
    key(outer, f, (0, 0, Z), t * 0.8, (k, k, 1) if not gone else (0, 0, 0))
    key(inner, f, (0, 0, Z + 0.02), -t * 1.3, (k * (0.9 + 0.1 * math.sin(t * 8)),) * 2 + (1,) if not gone else (0, 0, 0))
    if 0.3 < t < 1.9:
        u = ((t - 0.3) / 0.8) % 1.0
        key(scan, f, (0, 0, 0.2 + u * 5.2), 0, (1 - 0.3 * u,) * 2 + (1,))
    else:
        key(scan, f, (0, 0, -5), 0, (0, 0, 0))
    if 2.0 <= t <= 2.4:
        u = (t - 2.0) / 0.4
        key(spire, f, (0, 0, 2.6 + u * u * 40), 0, (1.4 * (1 - u * 0.6), 1.4 * (1 - u * 0.6), 5.5 + 14 * u))
    else:
        key(spire, f, (0, 0, -50), 0, (0, 0, 0))
base = int(IN_START * FPSV)
for i in range(0, int(1.1 * FPSV)):
    f = base - 12 + i
    t = i / FPSV - 0.2
    if t < 0:
        u = (t + 0.2) / 0.2
        key(spire, f, (0, 0, 2.6 + (1 - u) ** 2 * 40), 0, (0.8, 0.8, 18 - 12 * u))
    elif t < 0.25:
        u = t / 0.25
        key(spire, f, (0, 0, 2.6), 0, (1.4 * (1 - u), 1.4 * (1 - u), 5.5 * (1 - u)))
    else:
        key(spire, f, (0, 0, -50), 0, (0, 0, 0))
    if t >= 0:
        k = max(0, 1 - t / 0.9)
        key(outer, f, (0, 0, Z), -t * 0.8, (1.2 - 0.2 * k, 1.2 - 0.2 * k, 1) if k > 0 else (0, 0, 0))
        key(inner, f, (0, 0, Z + 0.02), t * 1.3, (k, k, 1))
for ob in body:
    for f, v in ((int(2.0 * FPSV) - 1, False), (int(2.0 * FPSV), True), (base + 6, True), (base + 7, False)):
        ob.hide_render = v
        ob.hide_viewport = v
        ob.keyframe_insert("hide_render", frame=f)
        ob.keyframe_insert("hide_viewport", frame=f)
scn.frame_end = base + FPSV
cam = scn.camera
cam.location = (7.0, -13.0, 6.5)
cam.rotation_euler = (Vector((0, 0, 3.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 30
scn.render.resolution_x, scn.render.resolution_y = 900, 900
print("[WARP PREVIEW] frames 0 -", scn.frame_end, "arrival at", base)
