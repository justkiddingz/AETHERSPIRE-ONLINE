"""S2 Pinning Shot - VINE-WRAPPED ARROW (user 2026-12-04: "ปรับขนาดลูกธนูของสกิล pinning เล็กลง แล้วก็มีเถาวัลย์วนรูปกระสุน").
The arrow itself stays the S1 arrow (built in BowSkillClient.flyArrow, only smaller here); this is the DECORATION that
rides on it: two light vines spiral round the arrow from the head back to the tail (same palette/shape language as the
pin_vines leg lock: navy stems, sky lit edge, blue fletching-cut leaves, sky thorn tips) + a little curl at the front.

Authored in studs, arrow axis = +Z (head at +Z), length VINE_LEN behind the head. Objects: ArrowVine_navy / _sky / _blue.
A stand-in S1 arrow (preview only, collection ArrowVinePreview) shows it at the in-game size, next to a full-size one.
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/arrow_vine.py", encoding="utf-8").read())
"""
import bpy
import math
from mathutils import Vector

COLL = "ArrowVine"
PREV = "ArrowVinePreview"
NAVY = (0.02, 0.035, 0.15)
BLUE = (0.11, 0.24, 0.69)
SKY = (0.43, 0.67, 1.0)
WHITE = (0.92, 0.96, 1.0)
VINE_LEN = 3.4     # head (z = 0) back to z = -VINE_LEN (covers lance + tail at P = 1)
RAD = 0.8         # spiral radius (just outside the S1 lance shell at P = 1)
TURNS = 2.25
STRANDS = 2
SIDES = 5
OFFSET = Vector((40, 0, 3))   # where the preview stands in the scene (away from the combo strip)


def _mat(name, rgb, emit):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = emit
    return m


def _tube(verts, faces, pts, radii):
    base = len(verts)
    n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        side = t.cross(ref).normalized()
        up = side.cross(t).normalized()
        for k in range(SIDES):
            a = 2 * math.pi * k / SIDES
            verts.append(tuple(p + (side * math.cos(a) + up * math.sin(a)) * radii[i]))
    for i in range(n - 1):
        for k in range(SIDES):
            a, b = base + i * SIDES + k, base + i * SIDES + (k + 1) % SIDES
            faces.append((a, b, b + SIDES, a + SIDES))
    faces.append(tuple(base + k for k in reversed(range(SIDES))))
    faces.append(tuple(base + (n - 1) * SIDES + k for k in range(SIDES)))


def _blade(verts, faces, root, d, side, length, width, thick=0.03):
    d = d.normalized()
    side = side.normalized()
    n = d.cross(side).normalized()
    out = [root, root + d * length * 0.3 + side * width * 0.5, root + d * length, root + d * length * 0.6 - side * width * 0.3]
    i0 = len(verts)
    for p in out:
        verts.append(tuple(p - n * thick / 2))
    for p in out:
        verts.append(tuple(p + n * thick / 2))
    faces.append((i0, i0 + 1, i0 + 2, i0 + 3))
    faces.append((i0 + 7, i0 + 6, i0 + 5, i0 + 4))
    for k in range(4):
        a, b = i0 + k, i0 + (k + 1) % 4
        faces.append((a, b, b + 4, a + 4))


def spiral(st, s):
    """strand st at s (0 = head, 1 = tail end); radius swells a little mid-way, pinches at the head"""
    a = 2 * math.pi * st / STRANDS + s * TURNS * 2 * math.pi
    r = RAD * (0.55 + 0.45 * math.sin(min(1, s * 1.6) * math.pi / 2)) * (1 - 0.25 * s)
    return Vector((math.cos(a) * r, math.sin(a) * r, -VINE_LEN * s))


def _obj(coll, name, vs, fs, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def _fresh(name):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new(name)
    bpy.context.window.scene.collection.children.link(c)
    return c


def build():
    coll = _fresh(COLL)
    mats = {"navy": _mat("Vine_Navy", NAVY, 0.6), "blue": _mat("Vine_Blue", BLUE, 2.0), "sky": _mat("Vine_Sky", SKY, 4.0)}
    stem, glow, leaf = ([], []), ([], []), ([], [])
    steps = 48
    for st in range(STRANDS):
        ss = [i / steps for i in range(steps + 1)]
        pts = [spiral(st, s) for s in ss]
        thick = [0.05 + 0.1 * math.sin(math.pi * min(1, s * 1.15)) ** 0.6 for s in ss]   # thin at both ends
        _tube(*stem, pts, thick)
        outp = [p + Vector((p.x, p.y, 0)).normalized() * t * 0.7 for p, t in zip(pts, thick)]
        _tube(*glow, outp, [t * 0.4 for t in thick])
        # leaves swept BACK (they trail in the flight), alternating sides
        for j, s in enumerate((0.22, 0.42, 0.62, 0.82)):
            p = spiral(st, s)
            out = Vector((p.x, p.y, 0)).normalized()
            _blade(*leaf, p, out * 0.55 + Vector((0, 0, -1.0)), out.cross(Vector((0, 0, 1))), 0.7 - 0.08 * j, 0.3)
        # sky thorn tips pointing forward-out near the head
        for s in (0.1, 0.32, 0.52):
            p = spiral(st, s)
            out = Vector((p.x, p.y, 0)).normalized()
            _blade(*glow, p, out + Vector((0, 0, 0.6)), out.cross(Vector((0, 0, 1))), 0.3, 0.09)
        # the curl at the front: the strand's tip hooks forward round the head
        a0 = 2 * math.pi * st / STRANDS
        curl = [Vector((math.cos(a0 - k * 0.5) * 0.3 * (1 - k * 0.15), math.sin(a0 - k * 0.5) * 0.3 * (1 - k * 0.15), 0.12 * k)) for k in range(5)]
        _tube(*stem, [spiral(st, 0)] + curl[1:], [0.04, 0.035, 0.03, 0.025, 0.018])
    objs = [_obj(coll, "ArrowVine_navy", *stem, mats["navy"]), _obj(coll, "ArrowVine_sky", *glow, mats["sky"]),
            _obj(coll, "ArrowVine_blue", *leaf, mats["blue"])]
    # POINTED energy head (user 2026-12-04: "แสงกลมๆ เปลี่ยนทรงให้เป็นแหลมๆ กรวยๆ ให้ดูเป็นลูกศรที่แหลม"): a faceted
    # 6-sided spearhead instead of the round ball - outer sky glow + white core, tip at z = +TIP_FWD
    objs.append(_obj(coll, "ArrowTip_sky", *_spearhead(0.62, 2.1, 0.55), mats["sky"]))
    objs.append(_obj(coll, "ArrowTip_white", *_spearhead(0.3, 1.5, 0.62), _mat("Vine_White", WHITE, 6.0)))
    return objs


def _spearhead(r, length, fwd, n=6):
    """faceted cone + short back taper (a kite in profile): widest ring at z = fwd - length*0.72, tip at z = fwd"""
    vs = [(0, 0, fwd)]
    zr = fwd - length * 0.72
    for k in range(n):
        a = 2 * math.pi * k / n
        vs.append((math.cos(a) * r, math.sin(a) * r, zr))
    vs.append((0, 0, fwd - length))
    fs = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(n + 1, 1 + (k + 1) % n, 1 + k) for k in range(n)]
    return vs, fs


def _standin_arrow(coll, P, at):
    """rough look-alike of the in-game S1 arrow (preview only): energy head ball + 3-layer lance + tail"""
    out = []
    def cyl(r, depth, z, rgb, emit, name, verts=6):
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r * 0.25, depth=depth, location=(0, 0, z))
        o = bpy.context.active_object
        o.name = name
        o.data.materials.append(_mat("AV_" + name.split(".")[0], rgb, emit))
        out.append(o)
    cyl(0.28 * P, 1.75 * P, -0.88 * P, NAVY, 0.5, "AV_Shell")
    cyl(0.17 * P, 1.7 * P, -0.86 * P, BLUE, 2.5, "AV_Body")
    cyl(0.07 * P, 1.65 * P, -0.84 * P, WHITE, 6, "AV_Core")
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.05, radius2=0.22 * P, depth=1.3, location=(0, 0, -1.75 * P - 0.65))
    t = bpy.context.active_object
    t.name = "AV_Tail"
    t.data.materials.append(_mat("AV_Tail", BLUE, 2.0))
    out.append(t)
    root = bpy.data.objects.new("AV_Arrow", None)
    coll.objects.link(root)
    for o in out:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        o.parent = root
    root.location = at
    root.rotation_euler = (math.radians(-90), 0, 0)      # +Z axis -> flying along -Y (toward the target side)
    return root


def preview(vines, P_small=0.6):
    pc = _fresh(PREV)
    big = _standin_arrow(pc, 1.0, OFFSET + Vector((0, 0, 3.0)))
    small = _standin_arrow(pc, P_small, OFFSET)
    # the vine + tip ride on the SMALL one (scaled with it); the big one gets copies of the tip only
    for v in vines:
        v.parent = small
        v.scale = (P_small, P_small, P_small)
        if v.name.startswith("ArrowTip"):
            c = bpy.data.objects.new("AV_BigTip_" + v.name, v.data)
            pc.objects.link(c)
            c.parent = big
    return big, small


_v = build()
preview(_v)
print("[ARROW VINE] ok")
