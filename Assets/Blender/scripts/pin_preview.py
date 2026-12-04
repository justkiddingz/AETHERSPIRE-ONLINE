"""S2 Pinning Shot - PREVIEW ONLY arrows (user 2026-12-04: "กระสุนที่พุ่งออกไปเยอะๆ 4-5 ลูก"). Run after bow_skills.py.
v2: FIVE rapid shots (0.30 .. 0.62 s of the BowPin segment); each arrow stakes a different spot of a ring round the
target's feet (= pinned after the last). Simple stand-in arrows (navy shaft, sky head); the in-game arrows are
the S1 layered arrows in BowSkillClient.
"""
import bpy
import math
from mathutils import Vector

COLL = "PinPreview"
NAVY = (0.02, 0.035, 0.15, 1)
SKY = (0.43, 0.67, 1.0, 1)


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
    return m


def _arrow(coll, i):
    """arrow along local +Y, tip at y = 0 (so it can be planted by placing the origin on the ground)"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.06, depth=2.6, location=(0, -1.3, 0), rotation=(math.pi / 2, 0, 0))
    shaft = bpy.context.active_object
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.2, depth=0.55, location=(0, 0.0, 0), rotation=(-math.pi / 2, 0, 0))
    head = bpy.context.active_object
    for o in (shaft, head):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    shaft.data.materials.append(_mat("Pin_Navy", NAVY, 0.5))
    head.data.materials.append(_mat("Pin_Sky", SKY, 5.0))
    root = bpy.data.objects.new(f"PinArrow{i}", None)
    coll.objects.link(root)
    for o in (shaft, head):
        o.parent = root
    return root


def build(seg_start_s, shots=(0.30, 0.38, 0.46, 0.54, 0.62)):
    old = bpy.data.collections.get(COLL)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(COLL)
    scn = bpy.context.window.scene
    scn.collection.children.link(coll)
    fps = scn.render.fps
    target = Vector((0, -19.5, 0))
    for i in range(5):
        f0 = seg_start_s * fps + shots[i] * fps
        scn.frame_set(int(f0))
        grip = next((o for o in scn.objects if o.name.startswith("BowC_L_Bow_Blade")), None)
        start = grip.matrix_world.translation.copy() if grip else Vector((0, 13, 2.5))
        a = _arrow(coll, i)
        side = (i - 2) / 4                                   # small curve only (each arrow is its own shot)
        ang = 2 * math.pi * i / 5 + math.pi / 2               # ring of stakes round the feet
        land = target + Vector((math.cos(ang) * 1.9, math.sin(ang) * 1.9, 0))
        dirn = (land - start)
        perp = Vector((-dirn.y, dirn.x, 0)).normalized()
        dur = 0.12
        steps = 8
        a.hide_viewport = a.hide_render = False
        prev = start
        for s in range(steps + 1):
            k = s / steps
            # fan out first, then curve in onto the stake point
            p = start.lerp(land, k) + perp * (side * 4.0 * math.sin(math.pi * k)) + Vector((0, 0, 1.2 * math.sin(math.pi * k)))
            if s == 0:
                nxt = start.lerp(land, 0.05) + perp * (side * 4.0 * math.sin(math.pi * 0.05))
                d = (nxt - p)
            else:
                d = (p - prev)
            if s == steps:
                d = (land - prev) + Vector((0, 0, -0.6))      # planted steeply
            q = d.normalized().to_track_quat("Y", "Z")
            a.rotation_mode = "QUATERNION"
            a.rotation_quaternion = q
            a.location = p if s < steps else land + d.normalized() * 0.5
            a.scale = (1, 1, 1)
            fr = f0 + k * dur * fps
            a.keyframe_insert("location", frame=fr)
            a.keyframe_insert("rotation_quaternion", frame=fr)
            a.keyframe_insert("scale", frame=fr)
            prev = p
        # hidden before the release: scale 0 just before
        a.scale = (0, 0, 0)
        a.keyframe_insert("scale", frame=f0 - 1)
        a.scale = (1, 1, 1)
        a.keyframe_insert("scale", frame=f0)
        # stay planted, then vanish
        end = seg_start_s * fps + 1.05 * fps
        a.keyframe_insert("scale", frame=end - 3)
        a.scale = (0, 0, 0)
        a.keyframe_insert("scale", frame=end)
    return coll


print("[PIN PREVIEW]", len(build(6.4).all_objects))
