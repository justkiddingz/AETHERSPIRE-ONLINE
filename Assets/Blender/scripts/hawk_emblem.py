"""B1 Hawk Eye FX mesh: the HAWK EMBLEM over the archer's raised bow (user 2026-12-04: "ชูธนูขึ้นเหนือหัว แล้วก็มี วงกลมขึ้นที่หัว
ในวงกลมเป็นรูปเงานกกางปีกแล้วมีแสง"). A circle with a spread-wing hawk silhouette inside and light rays fanning out behind.
v3: ONLY the hawk (white) + a thin sky aura rim - no ring, no rays, no backing; reads from the front AND the back.

Authored in studs, flat in the X/Z plane (normal = Y, faces -Y = the front). One object per colour.
Run AFTER bow_skills.py inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/hawk_emblem.py", encoding="utf-8").read())
If the preview rig exists it is placed above the head and animated over the BowHawk segment (lights at Strike 0.50).
"""
import bpy
import math
from mathutils import Vector

NAVY = (0.02, 0.035, 0.15)
BLUE = (0.11, 0.24, 0.69)
SKY = (0.43, 0.67, 1.0)
WHITE = (0.92, 0.96, 1.0)
COLL = "HawkEmblem"
R = 1.05          # ring radius (studs) (user 2026-12-04: 1.6 was too big)
T = 0.06          # plate thickness

# right half of a hawk seen from the front (unit radius); mirrored for the left half.
# v2 (user 2026-12-04: "นกให้ผอมกว่านี้ ปีกใหญ่ดูมีราศี"): slim body + narrow head, BIG wings swept UP in a majestic V,
# the primaries reach past the ring (wing tips break out of the circle).
HALF = [(0.0, 0.66), (0.045, 0.62), (0.05, 0.54), (0.035, 0.47), (0.06, 0.40),          # head + neck
        (0.22, 0.50), (0.45, 0.68), (0.72, 0.86), (1.02, 1.00), (1.28, 1.08),          # leading edge sweeping up to the tip
        (1.12, 0.94), (1.30, 0.90), (1.10, 0.78), (1.24, 0.70), (1.02, 0.62),          # primaries (fletching-cut)
        (1.12, 0.50), (0.90, 0.47), (0.96, 0.34), (0.74, 0.34), (0.76, 0.21),
        (0.56, 0.24), (0.52, 0.10), (0.34, 0.17), (0.22, 0.04), (0.08, 0.18),          # secondaries back to the root
        (0.055, 0.0), (0.05, -0.24),                                                    # slim body
        (0.15, -0.50), (0.08, -0.46), (0.05, -0.60), (0.0, -0.55)]                      # tail fan


def _mat(name, rgb, emit, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    for key in ("Emission Color", "Emission"):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = (*rgb, 1)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    m.diffuse_color = (*rgb, alpha)
    return m


def _plate(verts, faces, outline, y):
    """extrude a closed 2-D outline (x, z) into a thin plate centred at depth y"""
    i0 = len(verts)
    n = len(outline)
    for x, z in outline:
        verts.append((x, y - T / 2, z))
    for x, z in outline:
        verts.append((x, y + T / 2, z))
    faces.append(tuple(range(i0, i0 + n)))
    faces.append(tuple(reversed(range(i0 + n, i0 + 2 * n))))
    for k in range(n):
        a, b = i0 + k, i0 + (k + 1) % n
        faces.append((a, b, b + n, a + n))


def _ring(verts, faces, r_in, r_out, segs, y):
    for k in range(segs):
        a0, a1 = 2 * math.pi * k / segs, 2 * math.pi * (k + 1) / segs
        quad = [(r_in * math.cos(a0), r_in * math.sin(a0)), (r_out * math.cos(a0), r_out * math.sin(a0)),
                (r_out * math.cos(a1), r_out * math.sin(a1)), (r_in * math.cos(a1), r_in * math.sin(a1))]
        _plate(verts, faces, quad, y)


def _obj(coll, name, vs, fs, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build_emblem():
    old = bpy.data.collections.get(COLL)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(COLL)
    bpy.context.window.scene.collection.children.link(coll)
    root = bpy.data.objects.new("HawkEmblemRoot", None)
    root.empty_display_size = 0.4
    coll.objects.link(root)
    parts = []
    # (no ring, no rays - user 2026-12-04: "เอาวงๆกับหนามออก เหลือแค่นก")
    vs, fs = [], []
    # hawk silhouette (white) - left half mirrored and joined into one closed outline
    k = R * 0.9
    full = [(x * k, (z - 0.2) * k) for x, z in HALF] + [(-x * k, (z - 0.2) * k) for x, z in reversed(HALF[1:-1])]
    _plate(vs, fs, full, -0.05)
    parts.append(_obj(coll, "HawkEmblem_Hawk", vs, fs, _mat("Emb_White", WHITE, 5.0)))
    # aura: a sky glow copy of the silhouette, 10 % bigger, thinner, centred on the hawk -> a lit rim seen from front AND back
    vs, fs = [], []
    glow = [(x * 1.1, z * 1.1) for x, z in full]
    _plate(vs, fs, glow, -0.05)
    for i in range(len(vs)):
        x, y, z = vs[i]
        vs[i] = (x, -0.05 + (y + 0.05) * 0.4, z)
    parts.append(_obj(coll, "HawkEmblem_Aura", vs, fs, _mat("Emb_Sky", SKY, 4.0)))
    # (no backing disc - user 2026-12-04: the hawk silhouette must read from BOTH the front and the back of the archer)
    for p in parts:
        p.parent = root
    return root, parts


def animate_on_preview(root, parts, seg_start_s):
    scn = bpy.context.window.scene
    if not scn.objects.get("BowC_UpperTorso"):
        return False
    fps = scn.render.fps
    scn.frame_set(int(seg_start_s * fps + 0.5 * fps))
    lt = scn.objects["BowC_LowerTorso"].matrix_world.translation
    tip = max((o.matrix_world @ v.co).z for o in scn.objects if o.name.startswith("BowC_L_Bow_Blade") for v in o.data.vertices)
    root.location = (lt.x, lt.y, tip + R * 1.05)  # just over the tip of the raised bow
    root.animation_data_clear()
    # (t, scale) - pops in at the strike, a small overshoot, holds, shrinks away
    for t, sc in [(0.0, 0.0), (0.44, 0.0), (0.50, 0.6), (0.56, 1.12), (0.62, 1.0), (0.90, 1.0), (1.05, 0.0)]:
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=seg_start_s * fps + t * fps)
    return True


_root, _parts = build_emblem()
print("[HAWK EMBLEM] parts", len(_parts), "preview", animate_on_preview(_root, _parts, 4.8))
