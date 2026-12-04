"""S3 Serrated Arrow - PREVIEW ONLY FX (user 2026-12-04 "ใช้สีน้ำเงินฟ้าเหมือนเดิม ทำใน blender ให้ดู โดยลูกศรดูมี impact
แบบให้มันดูรุนแรง"). Run AFTER bow_skills.py (BowSerrated = 9th move, segment starts at 8 * 1.6 s).

Design brief
 1 Verb: RIP INTO and stay in (one heavy shot, then the wound keeps bleeding 5 s).
 2 Hero shape: one BIG arrow (~1.5x a normal arrow) with a SAW-TOOTHED head (two crossed jagged blades) + a short sky lance
   behind it. It stays STUCK in the target.
 3 Colours: bow family - navy shaft, sky blades / lance, white only for the instant flash.
 4 Hierarchy: the heaviest single hit of the bow set: bigger arrow, hard recoil, knock-back wobble on the target.
 5 Timeline: charge glow on the nocked head 0.32-0.52 -> release 0.52 -> flies 0.08 s -> IMPACT 0.60 (flash 0.1 s, two
   rings facing the archer, shards punching OUT THE BACK of the target, chips sprayed sideways, target rocks back) ->
   5 bleed ticks (1/s): the stuck arrow jerks, a small sky spark ring + sparks at the wound -> at 5.2 s the arrow snaps off.
 6 Readability: horizontal shot across the screen; rings <= 2.4 studs radius (dummy 5.4 tall); flash 2.8 studs.
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler

SEG = 8 * 1.6
REL = 0.52          # release (= Strike)
HIT = 0.60          # impact
TICKS = [HIT + k for k in (1, 2, 3, 4, 5)]
SNAP = HIT + 5.2
COLL = "SerratedPreview"
NAVY = (0.02, 0.035, 0.15, 1)
DEEP = (0.05, 0.12, 0.45, 1)
SKY = (0.43, 0.67, 1.0, 1)
WHITE = (0.92, 0.96, 1.0, 1)

scn = bpy.context.window.scene
FPS = scn.render.fps
random.seed(7)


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


M_NAVY = _mat("Ser_Navy", NAVY, 0.4)
M_DEEP = _mat("Ser_Deep", DEEP, 2.0)
M_SKY = _mat("Ser_Sky", SKY, 2.2)
M_WHITE = _mat("Ser_White", WHITE, 6.0)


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


def _plate(bm, outline, t, rot=None):
    """flat polygon in the X/Y plane, thickness t along Z, optionally rotated"""
    vs0 = [bm.verts.new((x, y, -t / 2)) for x, y in outline]
    vs1 = [bm.verts.new((x, y, t / 2)) for x, y in outline]
    bm.faces.new(list(reversed(vs0)))
    bm.faces.new(vs1)
    n = len(outline)
    for k in range(n):
        bm.faces.new((vs0[k], vs0[(k + 1) % n], vs1[(k + 1) % n], vs1[k]))
    if rot:
        bmesh.ops.rotate(bm, verts=vs0 + vs1, cent=(0, 0, 0), matrix=rot)


def _saw_outline():
    """saw-toothed broad head, tip at (0, 0), pointing +Y; 3 back-swept teeth per side"""
    right = [(0.0, 0.0), (0.30, -0.42), (0.20, -0.46), (0.44, -0.86), (0.30, -0.90), (0.56, -1.32), (0.12, -1.22), (0.10, -1.45)]
    left = [(-x, y) for x, y in reversed(right)]
    return right + left


def build_arrow(coll):
    root = bpy.data.objects.new("SerArrow", None)
    coll.objects.link(root)
    # head: two crossed saw blades (sky) + white edge core
    bm = bmesh.new()
    _plate(bm, _saw_outline(), 0.09)
    _plate(bm, _saw_outline(), 0.09, Matrix.Rotation(math.pi / 2, 3, "Y"))
    _obj(coll, "SerArrow_Head", bm, M_SKY, root)
    bm = bmesh.new()
    _plate(bm, [(0, 0.05), (0.12, -0.5), (0, -1.2), (-0.12, -0.5)], 0.14)
    _obj(coll, "SerArrow_Core", bm, M_WHITE, root)
    # shaft (navy) + 3 fletching fins (deep blue)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.09, radius2=0.09, depth=3.4,
                          matrix=Matrix.Translation((0, -1.4 - 1.7, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    _obj(coll, "SerArrow_Shaft", bm, M_NAVY, root)
    bm = bmesh.new()
    for k in range(3):
        _plate(bm, [(0.08, -3.9), (0.42, -4.5), (0.40, -4.8), (0.08, -4.55)], 0.04,
               Matrix.Rotation(k * 2 * math.pi / 3, 3, "Y"))
    _obj(coll, "SerArrow_Fins", bm, M_DEEP, root)
    # lance trail behind the arrow (only in flight)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.30, radius2=0.0, depth=7.0,
                          matrix=Matrix.Translation((0, -1.2 - 3.5, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    lance = _obj(coll, "SerArrow_Lance", bm, M_SKY, root)
    root.scale = (1.5, 1.5, 1.5)
    return root, lance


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


def _ring(coll, name, r, minor, mat):
    bm = bmesh.new()
    seg = 24
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        # flat band (annulus) in X/Z, normal = Y (faces the archer down the shot line)
        p = [Vector((math.cos(a0) * (r - minor), 0, math.sin(a0) * (r - minor))),
             Vector((math.cos(a0) * (r + minor), 0, math.sin(a0) * (r + minor))),
             Vector((math.cos(a1) * (r + minor), 0, math.sin(a1) * (r + minor))),
             Vector((math.cos(a1) * (r - minor), 0, math.sin(a1) * (r - minor)))]
        vs = [bm.verts.new(v) for v in p]
        bm.faces.new(vs)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.05)
    return _obj(coll, name, bm, mat)


def _shard(coll, name, length, rad, mat):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=rad, radius2=0.0, depth=length,
                          matrix=Matrix.Translation((0, length / 2, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    return _obj(coll, name, bm, mat)


def _pop(o, f_on, f_off):
    _key(o, f_on - 1, sc=0.0)
    _key(o, f_on, sc=1.0)
    if f_off:
        _key(o, f_off, sc=0.0)


def build():
    old = bpy.data.collections.get(COLL)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(COLL)
    scn.collection.children.link(coll)
    if scn.frame_end < F(SNAP + 0.8):
        scn.frame_end = int(F(SNAP + 0.8))

    dummy = scn.objects["BowC_Target"]
    dummy.animation_data_clear()
    dummy.rotation_mode = "XYZ"
    dummy.rotation_euler = (0, 0, 0)
    rest = Matrix.Translation(dummy.location)   # (matrix_world is stale right after bow_skills.py creates the dummy)
    d_front = dummy.location.y + 0.9          # face toward the archer (+Y side)
    hit = Vector((0.0, d_front, 3.5))         # chest height

    scn.frame_set(int(F(REL)))
    blade = next((o for o in scn.objects if o.name.startswith("BowC_L_Bow")), None)
    start = blade.matrix_world.translation.copy() if blade else Vector((0, 12.5, 2.8))
    dirn = (hit - start).normalized()
    q = dirn.to_track_quat("Y", "Z")

    # ---- 1 charge: a glow gathering on the nocked head (0.32 -> 0.52), sky, swelling
    glow = bpy.data.objects.new("SerCharge", None)
    coll.objects.link(glow)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.35)
    g = _obj(coll, "SerCharge_Ball", bm, M_SKY, glow)
    for t, s in ((0.30, 0.0), (0.34, 0.5), (0.44, 0.8), (0.48, 1.15), (0.52, 1.4), (0.55, 0.0)):
        scn.frame_set(int(F(t)))
        p = blade.matrix_world.translation.copy() + dirn * 0.8 if blade else start
        _key(glow, F(t), loc=p, sc=s)

    # ---- 2 hero: the arrow, parented to the dummy so it rides the knock-back once stuck
    arrow, lance = build_arrow(coll)
    arrow.parent = dummy
    arrow.matrix_parent_inverse = Matrix.Identity(4)
    inv = rest.inverted()
    stuck = hit - dirn * 0.0 + dirn * 1.1                      # tip 1.1 studs inside the target
    stuck_rot = (inv.to_quaternion() @ q)
    _key(arrow, F(REL) - 1, loc=inv @ start, rot=stuck_rot, sc=0.0)
    for k in range(6):
        a = k / 5
        p = start.lerp(stuck, a)
        _key(arrow, F(REL) + a * (HIT - REL) * FPS, loc=inv @ p, rot=stuck_rot, sc=1.5)
    # lance only in flight: stretched while flying, snaps off at the hit
    _key(lance, F(REL) - 1, sc=(1, 0.2, 1))
    _key(lance, F(REL) + 2, sc=(1, 1.3, 1))
    _key(lance, F(HIT), sc=(1, 1.0, 1))
    _key(lance, F(HIT) + 2, sc=(0, 0, 0))
    # bleed ticks: the stuck arrow JERKS (a quick yaw/pitch kick and back)
    for tt in TICKS:
        kick = stuck_rot @ Euler((math.radians(random.choice((-9, 9))), 0, math.radians(random.choice((-7, 7)))), "XYZ").to_quaternion()
        _key(arrow, F(tt) - 1, rot=stuck_rot)
        _key(arrow, F(tt) + 2, rot=kick)
        _key(arrow, F(tt) + 7, rot=stuck_rot)
    # snap: the arrow tips down and breaks away
    _key(arrow, F(SNAP), loc=inv @ stuck, rot=stuck_rot, sc=1.5)
    droop = stuck_rot @ Euler((math.radians(-35), 0, 0), "XYZ").to_quaternion()
    _key(arrow, F(SNAP) + 8, loc=inv @ (stuck - Vector((0, -0.4, 0.6))), rot=droop, sc=1.2)
    _key(arrow, F(SNAP) + 18, loc=inv @ (stuck - Vector((0, -0.8, 2.4))), rot=droop, sc=0.0)

    # ---- 4 impact: white flash, two rings facing the archer, shards out the BACK, chips sideways, target rocks back
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.1)
    flash = _obj(coll, "SerFlash", bm, M_WHITE)
    flash.location = hit
    _key(flash, F(HIT) - 1, sc=0.0)
    _key(flash, F(HIT), sc=1.0)
    _key(flash, F(HIT) + 3, sc=0.75)
    _key(flash, F(HIT) + 6, sc=0.0)              # 0.1 s
    for i, (r0, r1, dt, life, mat) in enumerate(((0.4, 2.4, 0, 0.26, M_SKY), (0.3, 1.6, 0.05, 0.22, M_WHITE))):
        ring = _ring(coll, f"SerRing{i}", 1.0, 0.07 if i else 0.10, mat)
        ring.location = hit + Vector((0, 0.3, 0))
        _key(ring, F(HIT + dt) - 1, sc=0.0)
        _key(ring, F(HIT + dt), sc=r0)
        _key(ring, F(HIT + dt + life * 0.7), sc=r1)
        _key(ring, F(HIT + dt + life), sc=(r1 * 1.08, r1 * 1.08, 0.0))
    # shards punching out of the target's back (= the force goes THROUGH)
    for i in range(9):
        a = 2 * math.pi * i / 9
        spread = math.radians(random.uniform(18, 38))
        d = (dirn + Vector((math.cos(a), 0, math.sin(a))) * math.tan(spread)).normalized()
        sh = _shard(coll, f"SerShard{i}", random.uniform(1.2, 2.0), 0.13, M_SKY if i % 3 else M_WHITE)
        sh.rotation_mode = "QUATERNION"
        sh.rotation_quaternion = d.to_track_quat("Y", "Z")
        back = Vector((0, dummy.location.y - 0.9, hit.z))
        _key(sh, F(HIT) - 1, loc=back, sc=0.0)
        _key(sh, F(HIT) + 1, loc=back + d * 0.6, sc=1.0)
        _key(sh, F(HIT + 0.28), loc=back + d * random.uniform(4.0, 5.5), sc=0.0)
    # chips sprayed sideways / back toward the archer, falling
    for i in range(8):
        a = 2 * math.pi * i / 8 + random.uniform(-0.3, 0.3)
        vel = Vector((math.cos(a) * 5.0, 3.0, math.sin(a) * 3.0 + 3.5))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.22)
        ch = _obj(coll, f"SerChip{i}", bm, M_DEEP if i % 2 else M_SKY)
        for k in range(7):
            t = 0.07 * k
            p = hit + vel * t + Vector((0, 0, -9.8 * t * t))
            _key(ch, F(HIT + t), loc=p, sc=(0.0 if k == 0 else (1.0 if k < 6 else 0.0)),
                 rot=Euler((k * 1.1, k * 0.7, 0)).to_quaternion())
        _key(ch, F(HIT) - 1, sc=0.0)
    # target rocks back from the hit and wobbles to rest
    for t, ang in ((HIT - 0.01, 0), (HIT + 0.06, 13), (HIT + 0.20, -5), (HIT + 0.34, 2), (HIT + 0.45, 0)):
        dummy.rotation_euler = (math.radians(ang), 0, 0)
        dummy.keyframe_insert("rotation_euler", frame=F(t))

    # ---- 5 bleed: wound glow pulsing + a small spark ring and sparks on every tick
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=10, radius=0.55,
                            matrix=Matrix.Rotation(math.pi / 2, 4, "X"))
    wound = _obj(coll, "SerWound", bm, M_SKY)
    wound.location = Vector((0, d_front + 0.03, hit.z))
    wound.parent = dummy
    wound.matrix_parent_inverse = inv
    _key(wound, F(HIT) - 1, sc=0.0)
    _key(wound, F(HIT) + 2, sc=1.2)
    _key(wound, F(HIT + 0.3), sc=0.75)
    for tt in TICKS:
        _key(wound, F(tt) - 1, sc=0.75)
        _key(wound, F(tt) + 2, sc=1.25)
        _key(wound, F(tt) + 14, sc=0.75)
        sr = _ring(coll, f"SerTickRing{TICKS.index(tt)}", 1.0, 0.06, M_SKY)
        sr.location = hit + Vector((0, 0.3, 0))
        _key(sr, F(tt) - 1, sc=0.0)
        _key(sr, F(tt), sc=0.3)
        _key(sr, F(tt + 0.2), sc=1.1)
        _key(sr, F(tt + 0.26), sc=(1.15, 1.15, 0.0))
        for j in range(5):
            a = 2 * math.pi * j / 5 + random.uniform(-0.4, 0.4)
            d = Vector((math.cos(a), 0.6, math.sin(a))).normalized()
            sp = _shard(coll, f"SerSpark{TICKS.index(tt)}_{j}", 0.55, 0.06, M_WHITE if j == 0 else M_SKY)
            sp.rotation_mode = "QUATERNION"
            sp.rotation_quaternion = d.to_track_quat("Y", "Z")
            _key(sp, F(tt) - 1, loc=hit, sc=0.0)
            _key(sp, F(tt), loc=hit + d * 0.3, sc=1.0)
            _key(sp, F(tt + 0.22), loc=hit + d * 1.8 + Vector((0, 0, -0.3)), sc=0.0)
    _key(wound, F(SNAP), sc=0.75)
    _key(wound, F(SNAP + 0.3), sc=0.0)
    return coll


coll = build()
cam = scn.camera
cam.location = (21.0, -2.0, 8.0)
cam.rotation_euler = (Vector((0.0, -3.0, 2.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 26
print("[SERRATED PREVIEW] objects", len(coll.objects), "frames", int(F(0)), "-", int(F(SNAP + 0.8)))
