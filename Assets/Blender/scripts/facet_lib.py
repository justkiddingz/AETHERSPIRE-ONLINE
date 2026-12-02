"""
Aetherspire Online - FACETED LOW-POLY MONSTER KIT (Classic + Stylized Fantasy low-poly, user 2026-12-02).
The method first used for Thornwolf v3 (thornwolf_v3.py), shared by every monster built this way:
  * NO ellipsoids / voxel remesh / decimate / subdivision. Every part is a hand-placed EDGE-LOOP mesh:
    anatomical cross-section rings (spine, shoulder edge, side, belly line ...) bridged into triangles with
    alternating diagonals -> deliberate facets, flat shading, colour blocking + a subtle per-face tint.
  * Details are explicit-vertex pieces: shard (fur blade), horn (curved thorn / tusk), tooth, placed on the real
    surface with ray casts (surf).
  * One colour per object after split_colours() (Roblox MeshPart = one colour); moving parts keep their origin at
    the joint; Root empty at the feet; 3 colour variants (make_variants) -> export_monster.py works unchanged.
  * Clips at 24 fps: Idle 1-48 | Walk 60-84 | Attack 100-136 (hit 118) | Death 150-200; pose() keeps every frame
    above the ground.
A monster script defines, then execs this file:
    SCENE = "Name"; SIZE = 1.0; VARIANTS = {"A": {...}, "B": {...}, "C": {...}}; SHARED = {...}; GLOW = {"eye": 4.0}
    VERT_HOOK = None  # optional f(object_name, verts) -> verts (e.g. lower the head)
Units metres, front = -Y, feet at Z=0.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

for _v in VARIANTS.values():
    for _k, _c in SHARED.items():
        _v.setdefault(_k, _c)
FIRST = next(iter(VARIANTS))
RNG = random.Random(7)
VERT_HOOK = globals().get("VERT_HOOK")


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


# ---------------------------------------------------------------- own scene (never touches other scenes)
sc = bpy.data.scenes.get(SCENE)
if sc:
    for ob in list(sc.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(sc.collection.children):
        bpy.data.collections.remove(c)
else:
    sc = bpy.data.scenes.new(SCENE)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
bpy.context.window.scene = sc


def material(name, variant=None):
    """<SCENE>_<Variant>_<colour>; Base Color default = the flat colour (export_monster reads it), the node
    multiplies it by the per-face 'tint' attribute for the faceted preview."""
    variant = variant or FIRST
    c = VARIANTS[variant][name]
    mname = f"{SCENE}_{variant}_{name}"
    m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.8
    for n in list(nt.nodes):
        if n.type in ("ATTRIBUTE", "MIX", "MIX_RGB"):
            nt.nodes.remove(n)
    bsdf.inputs["Base Color"].default_value = (*lin(c), 1)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "tint"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs[6].default_value = (*lin(c), 1)
    nt.links.new(at.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    strength = GLOW.get(name, 0.0)
    for k in ("Emission Color", "Emission"):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = (*lin(c), 1) if strength else (0, 0, 0, 1)
            break
    bsdf.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*lin(c), 1)
    return m


def build(name, verts, faces, mats=None, jitter=0.0, tint=0.07, origin=None):
    """verts: list of Vector; faces: list of (vertex idx tuple, colour name). Per-face tint for the faceted look."""
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    bm = bmesh.new()
    if VERT_HOOK:
        verts = VERT_HOOK(name, verts)
    bv = [bm.verts.new(v) for v in verts]
    names = []
    for idx, col in faces:
        if len(set(idx)) < 3:
            continue
        try:
            bm.faces.new([bv[i] for i in idx])
            names.append(col)
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    order = []
    for c in names:
        if c not in order:
            order.append(c)
    for c in order:
        me.materials.append(material(c))
    for p, c in zip(me.polygons, names):
        p.material_index = order.index(c)
        p.use_smooth = False
    a = me.color_attributes.new("tint", "FLOAT_COLOR", "CORNER")
    for p in me.polygons:
        # never above 1.0: the GLB carries this as vertex colour (COLOR_0) and Roblox wraps values > 1 to ~0
        # -> random BLACK faces in game (bug seen 2026-12-02). Darken-only variation instead.
        k = 1.0 - RNG.uniform(0.0, 2 * tint)
        for li in p.loop_indices:
            a.data[li].color = (k, k, k, 1)
    if origin is not None:
        o = Vector(origin)
        me.transform(Matrix.Translation(-o))
        ob.location = o
    return ob


def mirror_ring(half, jit=0.0, seed=None):
    """half = [(x, y, z), ...] from TOP centre down the +X side to BOTTOM centre (first/last x = 0).
    Returns the full closed ring (top -> +X side -> bottom -> -X side), symmetric jitter."""
    r = RNG if seed is None else random.Random(seed)
    h = []
    for i, p in enumerate(half):
        v = Vector(p)
        if jit and 0 < i < len(half) - 1:
            v += Vector((r.uniform(-jit, jit), r.uniform(-jit, jit), r.uniform(-jit, jit)))
        elif jit:
            v += Vector((0, r.uniform(-jit, jit), r.uniform(-jit, jit)))
        h.append(v)
    ring = list(h)
    for v in reversed(h[1:-1]):
        ring.append(Vector((-v.x, v.y, v.z)))
    return ring


def loft(rings, col_of=None, cap0=None, cap1=None, closed=True):
    """Bridge equal-size rings with triangles (alternating diagonals). col_of(ring_i, seg_i) -> colour name.
    cap0/cap1: an apex point (or (point, colour)) for a pointed end, 'flat', or None."""
    verts, faces = [], []
    n = len(rings[0])
    for r in rings:
        verts += list(r)
    col_of = col_of or (lambda i, j: "fur")
    for i in range(len(rings) - 1):
        for j in range(n if closed else n - 1):
            a, b = i * n + j, i * n + (j + 1) % n
            c, d = (i + 1) * n + (j + 1) % n, (i + 1) * n + j
            col = col_of(i, j)
            if (i + j) % 2 == 0:
                faces += [((a, b, c), col), ((a, c, d), col)]
            else:
                faces += [((a, b, d), col), ((b, c, d), col)]
    for cap, ri, flip in ((cap0, 0, True), (cap1, len(rings) - 1, False)):
        if cap is None:
            continue
        base = ri * n
        if cap == "flat":
            idx = [base + j for j in range(n)]
            faces.append((tuple(reversed(idx)) if flip else tuple(idx), col_of(ri, -1)))
        else:
            apex = len(verts)
            two = isinstance(cap, tuple) and len(cap) == 2
            verts.append(Vector(cap[0]) if two else Vector(cap))
            colc = cap[1] if two else col_of(ri, -1)
            for j in range(n):
                a, b = base + j, base + (j + 1) % n
                faces.append(((b, a, apex) if flip else (a, b, apex), colc))
    return verts, faces


# ---------------------------------------------------------------- detail pieces (explicit vertices)
def add(dst, piece):
    """dst/piece = (verts, faces); append piece with index offset."""
    v0 = len(dst[0])
    dst[0].extend(piece[0])
    dst[1].extend([(tuple(i + v0 for i in ix), c) for ix, c in piece[1]])
    return dst


def _frame(n, d):
    n, d = Vector(n).normalized(), Vector(d).normalized()
    sd = d.cross(n)
    if sd.length < 1e-4:
        sd = Vector((1, 0, 0))
    return n, d, sd.normalized()


def shard(p, n, d, L, w, col, sink=0.02, crease=0.6):
    """A fur blade / bristle: base on the surface, creased ridge on top, sharp tip along d."""
    n, d, sd = _frame(n, d)
    p = Vector(p)
    b1, b2 = p + sd * w - n * sink, p - sd * w - n * sink
    r0 = p + n * w * crease
    rm = p + d * L * 0.5 + n * w * crease * 1.1
    tip = p + d * L
    u = p + d * L * 0.45 - n * w * 0.35
    vs = [b1, b2, r0, rm, tip, u]
    fs = [(0, 2, 3), (2, 1, 3), (0, 3, 4), (3, 1, 4), (0, 4, 5), (4, 1, 5), (1, 0, 5), (0, 1, 2)]
    return vs, [(ix, col) for ix in fs]


def horn(p, n, back, L, r, col, tipcol, bend=0.35, segs=3, sink=0.02, flat=0.7):
    """Curved thorn / tusk / horn: diamond rings along a bending centre line, sharp tip."""
    n, back = Vector(n).normalized(), Vector(back).normalized()
    sd = n.cross(back)
    if sd.length < 1e-4:
        sd = Vector((1, 0, 0))
    sd.normalize()
    fw = sd.cross(n).normalized()
    rings_ = []
    for k in range(segs):
        t = k / segs
        c = Vector(p) - n * sink + n * L * t + back * L * bend * t * t
        rr = r * (1 - t) ** 0.9
        rings_.append([c + fw * rr, c + sd * rr * flat, c - fw * rr, c - sd * rr * flat])
    tip = Vector(p) + n * L + back * L * bend
    return loft(rings_, lambda i, j: tipcol if i >= segs - 1 else col, cap0="flat", cap1=(tuple(tip), tipcol))


def tooth(base, down, L, w, col="fang"):
    base, down = Vector(base), Vector(down).normalized()
    sd = down.cross(Vector((0, 1, 0)))
    if sd.length < 1e-4:
        sd = Vector((1, 0, 0))
    sd.normalize()
    fw = sd.cross(down).normalized()
    vs = [base + sd * w, base - sd * w * 0.6 + fw * w * 0.8, base - sd * w * 0.6 - fw * w * 0.8, base + down * L]
    return vs, [((0, 1, 2), col), ((0, 3, 1), col), ((1, 3, 2), col), ((2, 3, 0), col)]


def leg_ring(c, w, d, back=0.0, front=0.0, out=0.0):
    """6 verts: front, front-out, back-out, back, back-in, front-in. back/front push the joint point
    (elbow, hock, knee) to make it read; out pushes the outer plane (muscle bulge)."""
    x, y, z = c
    so = 1 if x >= 0 else -1
    pts = [(0, -d - front), (w + out, -d * 0.45), (w + out * 0.6, d * 0.5), (0, d + back), (-w * 0.9, d * 0.5),
           (-w * 0.9, -d * 0.45)]
    return [Vector((x + so * px, y + py, z)) for px, py in pts]


def jitter_rings(rs, amt=0.003):
    for r in rs:
        for p in r:
            p += Vector((RNG.uniform(-amt, amt), RNG.uniform(-amt, amt), RNG.uniform(-amt, amt)))
    return rs


def x_eye(dst, c, n, u2, v2, col="dark", size=0.026):
    """Dead 'X' eye: two crossed diamond bars lying on the surface."""
    for a_ in (u2 + v2 * 0.9, u2 - v2 * 0.9):
        a_ = a_.normalized()
        b_ = n.cross(a_).normalized()
        xv = [c + a_ * size, c + b_ * size * 0.23, c - a_ * size, c - b_ * size * 0.23, c + n * 0.008]
        add(dst, (xv, [((0, 1, 4), col), ((1, 2, 4), col), ((2, 3, 4), col), ((3, 0, 4), col), ((0, 3, 2, 1), col)]))


def eye_frame(p, n, slant_deg=22):
    """Tangent frame on the surface for an eye: u2 = along the eye (toward the back, slanted up), v2 = up."""
    back = Vector((0, 1, 0))
    u = (back - n * back.dot(n)).normalized()
    v_ = n.cross(u).normalized()
    if v_.z < 0:
        v_ = -v_
    sl = math.radians(slant_deg)
    u2 = (u * math.cos(sl) + v_ * math.sin(sl)).normalized()
    v2 = n.cross(u2).normalized()
    if v2.z < 0:
        v2 = -v2
    return u2, v2


def eye_gem(dst, c, n, u2, v2, L=0.05, H=0.016, col="eye"):
    """Almond faceted eye (6 rim verts + raised centre)."""
    c = c + n * 0.004
    ev = [c - u2 * L * 0.5, c - u2 * L * 0.1 + v2 * H, c + u2 * L * 0.25 + v2 * H * 0.7, c + u2 * L * 0.5,
          c + u2 * L * 0.15 - v2 * H * 0.8, c - u2 * L * 0.25 - v2 * H * 0.5, c + n * 0.009]
    add(dst, (ev, [((k, (k + 1) % 6, 6), col) for k in range(6)]))
    return c


# ---------------------------------------------------------------- surface ray casts on the body
SURF_BODY = None


def surf(origin, direction):
    """First hit on SURF_BODY (world coords; set SURF_BODY = body after building it)."""
    bpy.context.view_layer.update()
    BL = SURF_BODY.location
    ok, loc, nor, _ = SURF_BODY.ray_cast(Vector(origin) - BL, Vector(direction).normalized())
    return (loc + BL, nor.normalized()) if ok else (None, None)


# ---------------------------------------------------------------- assemble: size, hierarchy, root, colours
def assemble(body):
    """Bake SIZE into the meshes (export ignores object scale), parent everything to the body (pivot = its origin),
    body to a Root empty at the feet, then split every multi-colour part into one object per colour."""
    for ob in list(sc.objects):
        if ob.type == "MESH":
            ob.data.transform(Matrix.Scale(SIZE, 4))
            ob.location = ob.location * SIZE
    for ob in list(sc.objects):
        if ob.name != body.name:
            ob.parent = body
            ob.matrix_parent_inverse = Matrix.Translation(body.location).inverted()
    root = bpy.data.objects.new("Root", None)
    root.empty_display_size = 0.3
    sc.collection.objects.link(root)
    body.parent = root
    for ob in list(sc.objects):
        if ob.type == "MESH":
            split_colours(ob)
    bpy.context.view_layer.update()
    return root


def split_colours(ob):
    """Keep the dominant colour on `ob`, move every other colour to a child '<name>_<colour>' (same origin)."""
    me = ob.data
    mats = list(me.materials)
    keyof = lambda m: m.name[len(f"{SCENE}_{FIRST}_"):]
    if len(mats) <= 1:
        ob["col"] = keyof(mats[0]) if mats else "fur"
        return
    count = [0] * len(mats)
    for p in me.polygons:
        count[p.material_index] += 1
    dom = max(range(len(mats)), key=lambda k: count[k])
    for k, m in enumerate(mats):
        if k == dom or count[k] == 0:
            continue
        nm = me.copy()
        bm = bmesh.new()
        bm.from_mesh(nm)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        for f in bm.faces:
            f.material_index = 0
        bm.to_mesh(nm)
        bm.free()
        nm.materials.clear()
        nm.materials.append(m)
        nm.name = f"{ob.name}_{keyof(m)}"
        child = bpy.data.objects.new(f"{ob.name}_{keyof(m)}", nm)
        sc.collection.objects.link(child)
        child.parent = ob
        child.matrix_parent_inverse = Matrix.Identity(4)
        child["col"] = keyof(m)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != dom], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for f in bm.faces:
        f.material_index = 0
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(mats[dom])
    ob["col"] = keyof(mats[dom])


def preview_light(bg_col=(0.25, 0.32, 0.4)):
    w = sc.world or bpy.data.worlds.new(f"{SCENE}_World")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*bg_col, 1)
    bg.inputs[1].default_value = 0.6
    for nm, rot, en in ((f"{SCENE}_Key", (50, 0, -40), 4.0), (f"{SCENE}_Rim", (60, 0, 150), 2.5)):
        ld = bpy.data.lights.get(nm) or bpy.data.lights.new(nm, "SUN")
        ld.energy = en
        lo = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(lo)
        lo.rotation_euler = [math.radians(a) for a in rot]


# ---------------------------------------------------------------- animation
OB, REST, ALIVE, DEAD = {}, {}, [], []


def anim_setup(movers, alive=("Eyes",), dead=("EyesDead",)):
    """movers[0] must be the body. alive/dead = objects keyed visible (scale 1) / hidden (scale 0)."""
    global ALIVE, DEAD
    OB.clear()
    REST.clear()
    for n in movers:
        OB[n] = bpy.data.objects[n]
        REST[n] = (OB[n].location.copy(), OB[n].rotation_euler.copy())
    ALIVE = [bpy.data.objects[n] for n in alive]
    DEAD = [bpy.data.objects[n] for n in dead]
    for o in list(OB.values()) + ALIVE + DEAD:
        o.animation_data_clear()


def pose(f, body=((0, 0, 0), (0, 0, 0)), dead=False, **parts):
    """body = ((dx, dy, dz) metres before SIZE, (rx, ry, rz) deg). parts: name=(rx, ry, rz) or ((loc), (rot)).
    Rotation X: + = nose down / leg swings back (+Y) / jaw opens / tail lifts."""
    names = list(OB)
    for n, o in OB.items():
        if n == names[0]:
            dl, dr = body
        else:
            v_ = parts.get(n, (0, 0, 0))
            dl, dr = (v_ if isinstance(v_[0], tuple) else ((0, 0, 0), v_))
        l0, r0 = REST[n]
        o.location = l0 + Vector(dl) * SIZE
        o.rotation_euler = (r0.x + math.radians(dr[0]), r0.y + math.radians(dr[1]), r0.z + math.radians(dr[2]))
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    # ground contact: nothing may sink below Z=0 -> lift the body by the deepest point
    bpy.context.view_layer.update()
    skip = set(o.name for o in ALIVE + DEAD)
    low = min((o.matrix_world @ v.co).z for o in sc.objects
              if o.type == "MESH" and o.name not in skip for v in o.data.vertices)
    if low < 0:
        b = OB[names[0]]
        b.location.z -= low
        b.keyframe_insert("location", frame=f)
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "CONSTANT"     # stepped visibility (Blender 5: layered actions)
    for o in ALIVE + DEAD:
        on = (o in DEAD) == dead
        o.scale = (1, 1, 1) if on else (0, 0, 0)
        o.keyframe_insert("scale", frame=f)
    prefs.keyframe_new_interpolation_type = old


def legs(fl=0, fr=0, bl=0, br=0, spread=0):
    return {"LegFL": (fl, 0, -spread), "LegFR": (fr, 0, spread), "LegBL": (bl, 0, -spread), "LegBR": (br, 0, spread)}


def markers(extra=(), end=200):
    """Standard clip markers (+ extra (name, frame) for monsters with a 2nd attack; keep their keys on frames
    1 + 3k so export_monster's 3-frame sampling hits them exactly)."""
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, end
    sc.timeline_markers.clear()
    for nm, fr in (("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100),
                   ("Attack_hit", 118), ("Attack_end", 136), ("Death", 150), ("Death_end", 200)) + tuple(extra):
        sc.timeline_markers.new(nm, frame=fr)
    sc.frame_set(1)


# ---------------------------------------------------------------- 3 colour variants (export_monster layout)
def make_variants(spacing=0.8):
    """Collections <SCENE>_<V> with objects <V>_<Part> (Root -> <V>_Root), variant materials, side by side.
    The animation actions are shared (same motion for every variant)."""
    base = [o for o in sc.objects if o.type != "LIGHT"]
    for i, V in enumerate(VARIANTS):
        vc = bpy.data.collections.new(f"{SCENE}_{V}")
        sc.collection.children.link(vc)
        mp_ = {}
        for o in base:
            c = o.copy()
            if o.type == "MESH":
                c.data = o.data.copy()
                c.data.name = f"{V}_{o.name}"
                c.data.materials.clear()
                c.data.materials.append(material(o["col"], V))
            c.name = f"{V}_{o.name}"
            vc.objects.link(c)
            mp_[o] = c
        for o, c in mp_.items():
            if o.parent is not None:
                c.parent = mp_[o.parent]
                c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        mp_[bpy.data.objects["Root"]].location.x = (i - (len(VARIANTS) - 1) / 2) * spacing
    for o in base:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    tot = sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH" and o.name.startswith(FIRST + "_"))
    parts = sum(1 for o in sc.objects if o.type == "MESH" and o.name.startswith(FIRST + "_"))
    print(f"[{SCENE}] faces per monster {tot} | parts {parts} | variants {list(VARIANTS)}")
