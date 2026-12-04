"""A3 Shockwave Arrow - PREVIEW ONLY FX (user 2026-12-04 "ได้ไหนลองดู"). Run AFTER bow_skills.py (BowShock = 10th move,
segment starts at 9 * 1.6 s). Bow family colours: navy shaft, sky light, white only for instants.

Design brief
 1 Verb: SLAM a point - one lobbed arrow spears the ground in the middle of the pack and a shockwave knocks everyone senseless.
 2 Hero shape: the S1 arrow on a high ARC, then a flat SHOCKWAVE RING racing out along the ground (radius ~9.5 studs).
 3 Colours: navy / blue / sky, white flash only at the landing.
 4 Hierarchy: the AoE finisher of the bow set: bigger ground ring than any other bow skill, heavy shake.
 5 Timeline: draw + hold (0.14-0.44) -> release 0.50 -> arc 0.45 s -> LAND 0.95 (flash, light pillar 0.15 s, 2 ground rings,
   rock chips thrown up) -> stun 5 s: three small light arrows circle over each stunned head -> the planted arrow shatters.
 6 Readability: the ring is flat on the ground (reads from the isometric camera), no disc facing the camera.
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix

SEG = 9 * 1.6
REL = 0.50
LAND = 0.95
STUN = 5.0
RADIUS = 9.5
COLL = "ShockPreview"
NAVY = (0.02, 0.035, 0.15, 1)
DEEP = (0.05, 0.12, 0.45, 1)
SKY = (0.43, 0.67, 1.0, 1)
WHITE = (0.92, 0.96, 1.0, 1)
ROCK = (0.25, 0.24, 0.27, 1)

scn = bpy.context.window.scene
FPS = scn.render.fps
random.seed(11)


def F(t):
    return (SEG + t) * FPS


def _mat(name, rgb, emit):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = rgb
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = rgb
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = rgb
    return m


M_NAVY = _mat("Sh_Navy", NAVY, 0.4)
M_DEEP = _mat("Sh_Deep", DEEP, 2.0)
M_SKY = _mat("Sh_Sky", SKY, 2.2)
M_WHITE = _mat("Sh_White", WHITE, 6.0)
M_ROCK = _mat("Sh_Rock", ROCK, 0.0)


def _obj(coll, name, bm, mat, parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    if parent:
        o.parent = parent
    return o


def _key(o, f, loc=None, rot=None, sc=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = rot
        o.keyframe_insert("rotation_quaternion", frame=f)
    if sc is not None:
        o.scale = sc if isinstance(sc, tuple) else (sc, sc, sc)
        o.keyframe_insert("scale", frame=f)


def _cone(bm, r1, r2, depth, y0, segs=6):
    """cone/cylinder along +Y from y0 to y0 + depth"""
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=depth,
                          matrix=Matrix.Translation((0, y0 + depth / 2, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))


def build_arrow(coll, name, scale):
    """S1-style arrow along +Y, tip at the origin"""
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    bm = bmesh.new()
    _cone(bm, 0.09, 0.09, 3.0, -3.4)
    _obj(coll, name + "_Shaft", bm, M_NAVY, root)
    bm = bmesh.new()
    _cone(bm, 0.24, 0.0, 0.7, -0.7, 4)
    _obj(coll, name + "_Head", bm, M_SKY, root)
    bm = bmesh.new()
    _cone(bm, 0.05, 0.05, 2.6, -3.2)
    _obj(coll, name + "_Core", bm, M_WHITE, root)
    bm = bmesh.new()
    for k in range(3):
        a = k * 2 * math.pi / 3
        v = [Vector((0.06, -3.3, 0)), Vector((0.34, -3.8, 0)), Vector((0.32, -4.05, 0)), Vector((0.06, -3.75, 0))]
        R = Matrix.Rotation(a, 3, "Y")
        vs = [bm.verts.new(R @ p) for p in v]
        bm.faces.new(vs)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.04)
    _obj(coll, name + "_Fins", bm, M_DEEP, root)
    root.scale = (scale, scale, scale)
    return root


def _ground_ring(coll, name, r, w, mat):
    bm = bmesh.new()
    seg = 48
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        p = [Vector((math.cos(a0) * (r - w), math.sin(a0) * (r - w), 0)), Vector((math.cos(a0) * r, math.sin(a0) * r, 0)),
             Vector((math.cos(a1) * r, math.sin(a1) * r, 0)), Vector((math.cos(a1) * (r - w), math.sin(a1) * (r - w), 0))]
        bm.faces.new([bm.verts.new(v) for v in p])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.12)
    return _obj(coll, name, bm, mat)


def build():
    old = bpy.data.collections.get(COLL)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(COLL)
    scn.collection.children.link(coll)
    end = F(LAND + STUN + 0.8)
    if scn.frame_end < end:
        scn.frame_end = int(end)

    target = scn.objects["BowC_Target"]
    # two more dummies so the AoE reads (preview only)
    dummies = [target]
    for k, off in enumerate(((-5.0, 2.5), (4.5, -3.0))):
        d = bpy.data.objects.new(f"ShockDummy{k}", target.data)
        d.location = (target.location.x + off[0], target.location.y + off[1], target.location.z)
        coll.objects.link(d)
        dummies.append(d)
    land = Vector((target.location.x - 0.3, target.location.y + 1.6, 0.0))   # in the middle of the pack, just in front

    scn.frame_set(int(F(REL)))
    blade = next((o for o in scn.objects if o.name.startswith("BowC_L_Bow")), None)
    start = blade.matrix_world.translation.copy() if blade else Vector((0, 0, 3.0))
    start += Vector((0, -0.82, 0.57)).normalized() * 3.6   # the arrow (tip origin) leaves with its whole length in front of the bow

    # ---- 1 charge: a light swelling on the nocked head (0.28 -> 0.50)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.35)
    orb = _obj(coll, "ShockCharge", bm, M_SKY)
    up_d = Vector((0, -0.82, 0.57)).normalized()
    for t, s in ((0.26, 0.0), (0.30, 0.5), (0.44, 1.1), (0.50, 1.4), (0.53, 0.0)):
        scn.frame_set(int(F(t)))
        p = blade.matrix_world.translation.copy() + up_d * 0.9 if blade else start
        _key(orb, F(t), loc=p, sc=s)

    # ---- 2 hero: the lobbed arrow (parabola, nose follows the velocity), then planted 1/3 deep
    arrow = build_arrow(coll, "ShockArrow", 1.3)
    peak = 8.0
    steps = 14
    prev = None
    _key(arrow, F(REL) - 1, loc=start, sc=0.0)
    for i in range(steps + 1):
        k = i / steps
        p = start.lerp(land, k) + Vector((0, 0, peak * 4 * k * (1 - k)))
        nxt_k = min(1.0, k + 0.02)
        nxt = start.lerp(land, nxt_k) + Vector((0, 0, peak * 4 * nxt_k * (1 - nxt_k)))
        d = (nxt - p) if i < steps else (p - prev)
        q = d.normalized().to_track_quat("Y", "Z")
        _key(arrow, F(REL + (LAND - REL) * k), loc=(p if i < steps else land + d.normalized() * 1.0), rot=q, sc=1.3)
        prev = p
    planted_q = q
    _key(arrow, F(LAND + STUN), sc=1.3)
    _key(arrow, F(LAND + STUN + 0.15), sc=0.0)

    # ---- 4 landing: white flash, a short light pillar, two GROUND rings racing out, rock chips thrown up
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.2)
    flash = _obj(coll, "ShockFlash", bm, M_WHITE)
    flash.location = land + Vector((0, 0, 0.6))
    _key(flash, F(LAND) - 1, sc=0.0)
    _key(flash, F(LAND), sc=1.0)
    _key(flash, F(LAND) + 6, sc=0.0)
    bm = bmesh.new()
    _cone(bm, 0.7, 0.15, 5.0, 0.0, 10)
    pillar = _obj(coll, "ShockPillar", bm, M_SKY)
    pillar.rotation_euler = (math.pi / 2, 0, 0)      # +Y -> +Z (up)
    pillar.location = land
    _key(pillar, F(LAND) - 1, sc=(0, 0, 0))
    _key(pillar, F(LAND) + 1, sc=(1.0, 1.0, 1.0))
    _key(pillar, F(LAND + 0.15), sc=(0.2, 1.3, 0.2))
    _key(pillar, F(LAND + 0.18), sc=(0, 0, 0))
    for i, (r1, w, dt, life, mat) in enumerate(((RADIUS, 0.04, 0.0, 0.9, M_WHITE), (RADIUS * 0.85, 0.09, 0.08, 1.1, M_SKY),
                                                (RADIUS * 0.45, 0.14, 0.0, 0.7, M_DEEP))):   # width = fraction of the radius):
        ring = _ground_ring(coll, f"ShockRing{i}", 1.0, w, mat)
        ring.location = land + Vector((0, 0, 0.08 + 0.02 * i))
        _key(ring, F(LAND + dt) - 1, sc=0.0)
        _key(ring, F(LAND + dt), sc=(0.3, 0.3, 1))
        _key(ring, F(LAND + dt + life * 0.35), sc=(r1 * 0.85, r1 * 0.85, 1))   # (user: "คลื่นจบไวเกิน" -> ~1 s, slows near the edge)
        _key(ring, F(LAND + dt + life * 0.8), sc=(r1, r1, 1))
        _key(ring, F(LAND + dt + life) - 1, sc=(r1 * 1.05, r1 * 1.05, 0.3))
        _key(ring, F(LAND + dt + life), sc=0.0)
    for i in range(14):
        a = 2 * math.pi * i / 14 + random.uniform(-0.2, 0.2)
        sp = random.uniform(5, 9)
        vel = Vector((math.cos(a) * sp, math.sin(a) * sp, random.uniform(5, 8)))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=random.uniform(0.25, 0.45))
        ch = _obj(coll, f"ShockChip{i}", bm, M_ROCK if i % 3 else M_SKY)
        _key(ch, F(LAND) - 1, loc=land, sc=0.0)
        for k in range(8):
            t = 0.08 * k
            p = land + vel * t + Vector((0, 0, -16 * t * t))
            p.z = max(p.z, 0.15)
            _key(ch, F(LAND + t), loc=p, sc=(1.0 if k < 7 else 0.0),
                 rot=Matrix.Rotation(k * 0.9, 3, "X").to_quaternion())

    # ---- 5 stun 5 s: three small light arrows circle over every stunned head (archery "stars")
    for di, d in enumerate(dummies):
        top = Vector((d.location.x, d.location.y, d.location.z + 2.7 + 0.9))
        for j in range(3):
            sa = build_arrow(coll, f"StunArrow{di}_{j}", 0.3)
            _key(sa, F(LAND + 0.1) - 1, loc=top, sc=0.0)
            n = int(STUN * 4)
            for k in range(n + 1):
                t = LAND + 0.1 + STUN * k / n
                ang = j * 2 * math.pi / 3 + (t - LAND) * 3.2
                p = top + Vector((math.cos(ang) * 0.9, math.sin(ang) * 0.9, 0.12 * math.sin(ang * 2)))
                tang = Vector((-math.sin(ang), math.cos(ang), 0))
                _key(sa, F(t), loc=p, rot=tang.to_track_quat("Y", "Z"), sc=(0.3 if k < n else 0.0))
    return coll


coll = build()
cam = scn.camera
cam.location = (20.0, 6.0, 13.0)
cam.rotation_euler = (Vector((0.0, -11.0, 2.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 22
s0, s1 = int(F(0)), int(F(LAND + STUN + 0.8))
scn.use_preview_range = True
scn.frame_preview_start, scn.frame_preview_end = s0, s1
scn.frame_set(s0)
print("[SHOCK PREVIEW] objects", len(coll.objects), "frames", s0, "-", s1)
