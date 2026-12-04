"""
Aetherspire Online - JOINT CHAINS for faceted monsters (user 2026-12-04, Floor 2: "เพิ่มข้อต่อ ให้มันขยับแล้วดูสมูดขึ้น").
Exec AFTER facet_lib.py. Adds:
  * chain(): a limb / tail / neck / spine built as SEVERAL rigid segments (one object each, origin at its joint),
    every segment parented to the previous one -> bends smoothly when each joint gets a little rotation.
    Each segment runs a short SLEEVE past its end joint (tapered) so the next segment tucks inside it: no gaps
    or cracks when the joint bends (Roblox MeshParts are rigid).
  * PARENTS {child: parent}: honoured by assemble_j() (facet_lib.assemble parents everything to the body).
  * wave(): phase-shifted rotations down a chain (tail sway, neck S-curve, body undulation).
  * idle_loop(): keys the Idle clip (frames 1..48) from a function of the loop phase, last key = first -> seamless.
export_monster.py bakes every keyed object as its own motion group (children ride with it), so deeper hierarchies
export without changes.
"""
import math
from mathutils import Vector, Matrix

PARENTS = {}


def ring_at(c, t, up, w, d, n=8, jit=0.0, flat=0.0):
    """Closed n-gon cross-section at c, perpendicular to tangent t. w = half width (side), d = half height (up).
    flat > 0 squashes the bottom (belly / sole plane)."""
    t = Vector(t).normalized()
    up = Vector(up)
    up = (up - t * up.dot(t))
    if up.length < 1e-5:
        up = t.orthogonal()
    up.normalize()
    side = t.cross(up).normalized()
    pts = []
    for k in range(n):
        a = math.tau * k / n
        ca, sa = math.cos(a), math.sin(a)
        z = ca * d
        if flat and ca < 0:
            z *= (1 - flat)
        p = Vector(c) + up * z + side * (sa * w)
        if jit:
            p += Vector((RNG.uniform(-jit, jit), RNG.uniform(-jit, jit), RNG.uniform(-jit, jit)))
        pts.append(p)
    return pts


def _lerp(a, b, k):
    return Vector(a).lerp(Vector(b), k)


def chain(names, joints, prof, col_of=None, up=(0, 0, 1), n=8, sleeve=0.35, rings_per=3, tip=None, root_cap=True,
          parent=None, flat=0.0, extra=None, jit=0.003):
    """names[i] = segment from joints[i] to joints[i+1]. prof(s) -> (w, d) half sizes at s = chain parameter 0..len(names).
    col_of(seg_i, ring_i, face_j) -> colour. up = reference 'up' (vector or f(s)). tip = apex point for the last segment
    (pointed end) or None (flat). extra(seg_i, (verts, faces)) may add detail pieces to a segment.
    Returns the segment objects (origin at their start joint). parent = name of the object the first one hangs from."""
    col_of = col_of or (lambda i, r, j: "fur")
    J = [Vector(p) for p in joints]
    obs = []
    for i, nm in enumerate(names):
        a, b = J[i], J[i + 1]
        seg = b - a
        L = seg.length
        rs = []
        ss = [i + k / rings_per for k in range(rings_per + 1)]
        last = i == len(names) - 1
        if not last:
            ss.append(i + 1 + sleeve)          # sleeve into the next segment
        for s in ss:
            k = s - i
            if k <= 1:
                c = _lerp(a, b, k)
                tng = seg
            else:                               # continue along the next segment's direction
                nb = J[i + 2]
                c = b + (nb - b).normalized() * (k - 1) * L
                tng = (nb - b)
            if 0 < k < 1 and i + 2 <= len(J) - 1:
                pass
            w, d = prof(min(s, len(names)))
            if k > 1:
                w, d = w * 0.9, d * 0.9
            u = up(s) if callable(up) else up
            rs.append(ring_at(c, tng, u, w, d, n, jit, flat))
        cap1 = (tuple(tip), col_of(i, len(rs) - 1, -1)) if (last and tip is not None) else "flat"
        v, f = loft(rs, lambda r, j: col_of(i, r, j), cap0="flat" if (i > 0 or root_cap) else None, cap1=cap1)
        g = (list(v), list(f))
        if extra:
            extra(i, g)
        ob = build(nm, g[0], g[1], None, origin=tuple(a))
        obs.append(ob)
        PARENTS[nm] = names[i - 1] if i > 0 else parent
    if parent is None:
        PARENTS.pop(names[0], None)
    return obs


def assemble_j(body):
    """facet_lib.assemble (SIZE, body hierarchy, Root, colour split) + the joint chains re-parented to each other.
    Every object keeps location = its rest WORLD position (the facet_lib convention), so pose() offsets work."""
    root = assemble(body)
    bpy.context.view_layer.update()
    for child, par in PARENTS.items():
        if par is None:
            continue
        c, p = bpy.data.objects[child], bpy.data.objects[par]
        bpy.context.view_layer.update()
        mw = c.matrix_world.copy()
        c.parent = p
        c.matrix_parent_inverse = p.matrix_world.inverted()
        c.matrix_basis = mw
    bpy.context.view_layer.update()
    return root


def wave(names, amp, phase, lag=0.18, axis=1, grow=0.0):
    """rotations for a chain: segment k gets amp*(1+grow*k)*sin(2pi*(phase - k*lag)) on `axis` (0=X nod, 1=Y roll, 2=Z yaw)."""
    out = {}
    for k, nm in enumerate(names):
        a = amp * (1 + grow * k) * math.sin(math.tau * (phase - k * lag))
        r = [0.0, 0.0, 0.0]
        r[axis] = a
        out[nm] = tuple(r)
    return out


def merge(*ds):
    """merge pose dicts; rotations on the same part are summed."""
    out = {}
    for d in ds:
        for k, v in d.items():
            if k in out:
                a, b = out[k], v
                if isinstance(a[0], tuple) or isinstance(b[0], tuple):
                    la, ra = (a if isinstance(a[0], tuple) else ((0, 0, 0), a))
                    lb, rb = (b if isinstance(b[0], tuple) else ((0, 0, 0), b))
                    out[k] = (tuple(x + y for x, y in zip(la, lb)), tuple(x + y for x, y in zip(ra, rb)))
                else:
                    out[k] = tuple(x + y for x, y in zip(a, b))
            else:
                out[k] = v
    return out


def idle_loop(fn, keys=8, start=1, end=48):
    """fn(phase 0..1) -> (body, parts dict). Keys `keys` evenly spaced poses plus the end = start pose (seamless loop)."""
    for k in range(keys + 1):
        ph = (k % keys) / keys
        f = round(start + (end - start) * k / keys)
        b, parts = fn(ph)
        pose(f, b, **parts)


def lineup_instance(scene_name, lineup, at, label=None):
    """Show one monster scene (all its variant collections) in the LINEUP scene as a collection instance at `at`."""
    allc_name = f"{scene_name}_All"
    allc = bpy.data.collections.get(allc_name) or bpy.data.collections.new(allc_name)
    for c in list(allc.children):
        allc.children.unlink(c)
    for c in bpy.data.scenes[scene_name].collection.children:
        if c.name.startswith(scene_name + "_") and c.name != allc_name:
            allc.children.link(c)
    inst = bpy.data.objects.get(f"LU_{scene_name}") or bpy.data.objects.new(f"LU_{scene_name}", None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = allc
    if inst.name not in lineup.collection.objects:
        lineup.collection.objects.link(inst)
    inst.location = Vector(at)
    if label:
        tc = bpy.data.curves.get(f"LUT_{scene_name}") or bpy.data.curves.new(f"LUT_{scene_name}", "FONT")
        tc.body = label
        tc.align_x = "CENTER"
        tc.size = 0.28
        t = bpy.data.objects.get(f"LUT_{scene_name}") or bpy.data.objects.new(f"LUT_{scene_name}", tc)
        if t.name not in lineup.collection.objects:
            lineup.collection.objects.link(t)
        t.location = Vector(at) + Vector((0, -1.3, 0.01))
        t.rotation_euler = (math.radians(55), 0, 0)
    return inst
