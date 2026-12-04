"""S2 Pinning Shot - the LEG LOCK (user 2026-12-04: "ทำเอฟเฟคที่ล็อคขาตัวละครใหม่ ปั้นใน blender ... เถาวัลสีธีมของธนู"):
light VINES burst out of the ground round the target's feet and coil up its legs (bow palette: navy stems, blue mid, sky lit
edge, white-sky thorn tips), angular fletching-cut leaves along them.

Authored in studs round the origin (the target's feet), +Z up. Built in HEIGHT BANDS so the game can grow it band by band
(no shape keys in Roblox): object names VineBand<i>_<colour>, i = 1..BANDS from the ground up, plus VineRoots_<colour>
(the ground cracks/roots) and VineLeaves_<colour>. In the preview the bands appear one after another (the growth), hold, then
the whole thing shrinks into the ground.
Run inside Blender after bow_skills.py: exec(open(r"<repo>/Assets/Blender/scripts/pin_vines.py", encoding="utf-8").read())
"""
import bpy
import math
from mathutils import Vector

COLL = "PinVines"
NAVY = (0.02, 0.035, 0.15)
BLUE = (0.11, 0.24, 0.69)
SKY = (0.43, 0.67, 1.0)
VINES = 6          # vines round the legs (neighbours coil opposite ways)
BANDS = 5          # growth stages
H = 3.2            # how high the vines climb (studs) - about the knee/thigh of a 5-stud dummy
R0, R1 = 1.45, 0.9   # coil radius at the ground / at the top (it tightens as it climbs)
TURNS = 1.15
SIDES = 5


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


def vine_point(v, s):
    """point on vine v at s (0 = ground, 1 = top)"""
    a0 = 2 * math.pi * v / VINES
    a = a0 + s * TURNS * 2 * math.pi * (1 if v % 2 == 0 else -1)   # neighbours coil opposite ways -> criss-cross lattice
    r = R0 + (R1 - R0) * s
    wob = 0.08 * math.sin(s * 17 + v)
    return Vector((math.cos(a) * (r + wob), math.sin(a) * (r + wob), H * s))


def _tube(verts, faces, pts, radii):
    """angular tube along pts (SIDES-gon rings), capped"""
    base = len(verts)
    n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(Vector((0, 0, 1)))
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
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


def _blade(verts, faces, root, d, side, length, width, thick=0.035):
    """angular fletching-cut leaf / thorn: a kite, given thickness"""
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


def _obj(coll, name, vs, fs, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build(center=Vector((0, 0, 0))):
    old = bpy.data.collections.get(COLL)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(COLL)
    bpy.context.window.scene.collection.children.link(coll)
    mats = {"navy": _mat("Vine_Navy", NAVY, 0.6), "blue": _mat("Vine_Blue", BLUE, 2.0), "sky": _mat("Vine_Sky", SKY, 4.0)}
    objs = {}
    steps = 10
    for b in range(BANDS):
        s0, s1 = b / BANDS, (b + 1) / BANDS
        stem = ([], [])
        glow = ([], [])
        leaf = ([], [])
        for v in range(VINES):
            ss = [s0 + (s1 - s0) * i / steps for i in range(steps + 1)]
            pts = [vine_point(v, s) for s in ss]
            thick = [0.27 - 0.15 * s for s in ss]
            _tube(*stem, pts, thick)
            # lit edge: a thinner sky tube riding on the outside of the stem
            outp = [p + Vector((p.x, p.y, 0)).normalized() * t * 0.75 for p, t in zip(pts, thick)]
            _tube(*glow, outp, [t * 0.42 for t in thick])
            # one angular leaf + one thorn per band per vine
            sm = (s0 + s1) / 2
            p = vine_point(v, sm)
            t = (vine_point(v, sm + 0.01) - p).normalized()
            outward = Vector((p.x, p.y, 0)).normalized()
            _blade(*leaf, p, (outward * 0.8 + t * 0.6 + Vector((0, 0, 0.3))), t, 0.95, 0.4)
            pt = vine_point(v, s0 + (s1 - s0) * 0.2)
            _blade(*glow, pt, outward + Vector((0, 0, 0.5)), Vector((0, 0, 1)).cross(outward), 0.4, 0.12)
        zb = H * s0
        for key, (vs, fs), col in (("navy", stem, "navy"), ("sky", glow, "sky"), ("blue", leaf, "blue")):
            vs[:] = [(x, y, z - zb) for (x, y, z) in vs]     # origin = the band's base (grows up from there)
            o = _obj(coll, f"VineBand{b + 1}_{key}", vs, fs, mats[col])
            o["zb"] = zb
            objs[o.name] = o
    # ground roots: short angular roots radiating out on the ground from each vine's base (the ground "cracks" open)
    rv, rf = [], []
    for v in range(VINES * 2):
        a = 2 * math.pi * v / (VINES * 2) + 0.2
        start = Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, 0.04))
        pts = [start + Vector((math.cos(a + 0.25 * math.sin(i)), math.sin(a + 0.25 * math.sin(i)), 0)) * (0.35 * i) for i in range(5)]
        _tube(rv, rf, pts, [0.13 - 0.025 * i for i in range(5)])
    objs["VineRoots_navy"] = _obj(coll, "VineRoots_navy", rv, rf, mats["navy"])
    rv, rf = [], []
    for v in range(VINES * 2):
        a = 2 * math.pi * v / (VINES * 2) + 0.2
        start = Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, 0.1))
        pts = [start + Vector((math.cos(a + 0.25 * math.sin(i)), math.sin(a + 0.25 * math.sin(i)), 0)) * (0.35 * i) + Vector((0, 0, 0.06)) for i in range(5)]
        _tube(rv, rf, pts, [0.05 - 0.008 * i for i in range(5)])
    objs["VineRoots_sky"] = _obj(coll, "VineRoots_sky", rv, rf, mats["sky"])
    for o in objs.values():
        o.location = center + Vector((0, 0, o.get("zb", 0.0)))
    return objs


def animate(objs, f_lock, fps):
    """roots at f_lock, bands grow one after another over 0.25 s, hold ~1.3 s, everything sinks back in 0.2 s"""
    def key(o, f, s):
        o.scale = (1, 1, s) if s > 0 else (0, 0, 0)          # bands stretch UP out of the band below
        o.keyframe_insert("scale", frame=f)
    for name, o in objs.items():
        o.animation_data_clear()
        if name.startswith("VineRoots"):
            t0 = f_lock - 0.02 * fps
        else:
            b = int(name[len("VineBand")]) - 1
            t0 = f_lock + b * 0.045 * fps
        key(o, t0 - 1, 0.0)
        key(o, t0 + 0.05 * fps, 1.0)
        key(o, f_lock + 1.5 * fps, 1.0)
        key(o, f_lock + 1.7 * fps, 0.0)


_objs = build(Vector((0, -19.5, 0)))
_scn = bpy.context.window.scene
if _scn.objects.get("BowC_UpperTorso"):
    animate(_objs, int(6.4 * _scn.render.fps + 0.66 * _scn.render.fps), _scn.render.fps)
print("[PIN VINES]", len(_objs))
