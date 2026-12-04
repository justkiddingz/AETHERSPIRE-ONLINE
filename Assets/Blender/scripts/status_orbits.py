"""SHARED status marks that orbit the head (user 2026-12-04): one look per STATUS, used by every weapon / skill that applies it.
Authored in STUDS, Z up (Roblox: (x, y, z) -> (-x, z, y)). Scene "StatusOrbits" = lineup on the real character's head mesh.

Design rules
 - one hero shape per status, readable at ~0.4-0.5 studs from the isometric camera, faceted low-poly like the rest of the game
 - colour = the status (stun yellow, poison purple, bleed red, burn orange, freeze cyan, shock electric blue, root steel,
   sleep lavender, curse black + red eyes, weaken dull steel + red crack)
 - SEVERAL statuses never orbit on top of each other: each one gets its own LAYER, stacked upward (LAYER_GAP),
   ordered by priority (hard CC lowest = closest to the head), alternate layers spin the other way
"""
import bpy
import bmesh
import math
from mathutils import Vector, Matrix


def Diag(v):
    return Matrix.Diagonal(v)

SCENE = "StatusOrbits"
FPS = 60
LOOP = 120                 # 2 s per orbit
ORBIT_R = 1.25             # studs from the head axis
ICON = 1.5                 # icon scale (readable from the isometric camera ~30 studs away)
FIRST_Z = 0.75             # first layer above the head top
LAYER_GAP = 0.9
# (user 2026-12-04 "เล็กใหญ่วิ่งวนคู่กัน") every mark = a PAIR: the big one + a small twin trailing just behind it, a bit higher
NO_TWIN = {"Weaken"}      # user: the shield has no small twin
PAIR = (("", 0.0, 0.0, 1.0), ("_s", -0.2, 0.42, 0.55))   # twin sits diagonally ABOVE: never covers the big one from any side

# key: (label, colour, glow, builder, count, priority)   priority: lower = closer to the head
C = {
    "yellow": (1.0, 0.70, 0.03, 1), "yellow_hi": (1.0, 0.97, 0.75, 1),
    "purple": (0.45, 0.10, 0.75, 1), "purple_hi": (0.92, 0.75, 1.0, 1),
    "red": (0.62, 0.02, 0.05, 1), "red_hi": (1.0, 0.55, 0.55, 1),
    "orange": (1.0, 0.33, 0.04, 1), "orange_in": (1.0, 0.82, 0.25, 1),
    "cyan": (0.45, 0.88, 1.0, 1), "cyan_hi": (0.92, 0.99, 1.0, 1),
    "volt": (0.30, 0.62, 1.0, 1), "volt_hi": (0.85, 0.95, 1.0, 1),
    "steel": (0.55, 0.62, 0.72, 1), "steel_dk": (0.28, 0.32, 0.40, 1),
    "lav": (0.70, 0.66, 1.0, 1),
    "bone": (0.20, 0.13, 0.26, 1), "bone_hi": (0.55, 0.38, 0.70, 1), "eye": (1.0, 0.10, 0.08, 1),
    "wisp": (0.55, 0.12, 0.85, 1), "socket": (0.02, 0.0, 0.03, 1),
    "crack": (1.0, 0.12, 0.0, 1), "rim": (0.80, 0.84, 0.90, 1), "down": (0.95, 0.12, 0.10, 1),
    "volt_dk": (0.02, 0.10, 0.45, 1), "spark": (1.0, 0.95, 0.55, 1),
}

scn = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
for o in list(scn.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(scn.collection.children):
    bpy.data.collections.remove(c)
scn.render.fps = FPS
scn.frame_start, scn.frame_end = 0, LOOP - 1
src_scene = bpy.data.scenes.get("Scene")
if src_scene:
    scn.world = src_scene.world
    try:
        scn.render.engine = src_scene.render.engine
    except TypeError:
        pass
coll = scn.collection


def mat(name, rgba, emit):
    m = bpy.data.materials.get("St_" + name) or bpy.data.materials.new("St_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = rgba
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = rgba
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = emit * 0.35
    m.diffuse_color = rgba
    return m


def obj(name, bm, m, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def poly(bm, pts, depth, axis_y=True):
    """flat outline (x, z) extruded `depth` along Y (faces -Y = the camera)"""
    f = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]
    b = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    bm.faces.new(f[::-1])
    bm.faces.new(b)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((f[i], f[j], b[j], b[i]))


# ------------------------------------------------------------------ shapes (each returns a list of objects around (0,0,0))
def star(name):
    bm = bmesh.new()
    ro, ri, d = 0.27, 0.11, 0.09
    ring = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = ro if i % 2 == 0 else ri
        ring.append(bm.verts.new((math.cos(a) * r, 0, math.sin(a) * r)))
    front, back = bm.verts.new((0, -d, 0)), bm.verts.new((0, d, 0))
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((front, ring[j], ring[i]))
        bm.faces.new((back, ring[i], ring[j]))
    o = obj(name, bm, mat("yellow", C["yellow"], 3.0))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.05)
    obj(name + "_hi", bm, mat("yellow_hi", C["yellow_hi"], 6.0), o, (0, -0.08, 0.03))
    return o


def teardrop(bm, r, tall, segs=8):
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=6, radius=r)
    for v in bm.verts:
        if v.co.z > 0:
            k = min(1.0, v.co.z / r)
            v.co.x *= (1 - k) ** 1.3
            v.co.y *= (1 - k) ** 1.3
            v.co.z *= tall


def bubble(name, r):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    o = obj(name, bm, mat("purple", C["purple"], 2.2))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * 0.28)
    obj(name + "_hi", bm, mat("purple_hi", C["purple_hi"], 5.0), o, (-r * 0.4, -r * 0.6, r * 0.45))
    return o


def drop(name):
    bm = bmesh.new()
    teardrop(bm, 0.14, 2.3)
    o = obj(name, bm, mat("red", C["red"], 1.6))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.035)
    obj(name + "_hi", bm, mat("red_hi", C["red_hi"], 4.0), o, (-0.05, -0.11, 0.02))
    return o


FLAME = [(0.0, -0.22), (0.13, -0.18), (0.19, -0.06), (0.17, 0.06), (0.10, 0.14), (0.13, 0.25), (0.04, 0.17), (0.03, 0.29),
         (-0.02, 0.42), (-0.06, 0.25), (-0.12, 0.17), (-0.16, 0.27), (-0.20, 0.08), (-0.19, -0.06), (-0.13, -0.18)]


def puffy(bm, pts, d, cz, cx=0.0):
    """outline in XZ, a faceted 'pillow': ring at y=0, centre pushed out on BOTH faces (reads from every side)"""
    ring = [bm.verts.new((x, 0, z)) for x, z in pts]
    f, b = bm.verts.new((cx, -d, cz)), bm.verts.new((cx, d, cz))
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((f, ring[j], ring[i]))
        bm.faces.new((b, ring[i], ring[j]))


def flame(name):
    """cartoon fire: wavy tongue with a tall main tip + 2 side flicks; red-orange outside, orange, yellow core
    (each inner layer bulges further, so the colours show on both faces)"""
    bm = bmesh.new()
    puffy(bm, FLAME, 0.09, 0.0)
    o = obj(name, bm, mat("fire_out", (0.95, 0.10, 0.0, 1), 3.0))
    for nm, k, d, col, em in (("mid", 0.72, 0.13, (1.0, 0.50, 0.02, 1), 4.0), ("core", 0.45, 0.17, (1.0, 0.88, 0.25, 1), 6.0)):
        pts = [(x * k, (z + 0.17) * k - 0.17) for x, z in FLAME]     # shrink toward a point just above the base
        bm = bmesh.new()
        puffy(bm, pts, d, -0.17 + 0.12 * k)
        obj(f"{name}_{nm}", bm, mat("fire_" + nm, col, em), o)
    return o


def snowflake(name):
    bm = bmesh.new()
    for k in range(6):
        R = Matrix.Rotation(k * math.pi / 3, 4, "Y")
        bmesh.ops.create_cube(bm, size=1, matrix=R @ Matrix.Translation((0, 0, 0.13)) @ Diag((0.045, 0.04, 0.26, 1)))
        for s in (-1, 1):
            bmesh.ops.create_cube(bm, size=1, matrix=R @ Matrix.Translation((0, 0, 0.17)) @ Matrix.Rotation(s * 0.8, 4, "Y")
                                  @ Matrix.Translation((0, 0, 0.05)) @ Diag((0.035, 0.035, 0.10, 1)))
    o = obj(name, bm, mat("cyan", C["cyan"], 2.5))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.06)
    obj(name + "_hi", bm, mat("cyan_hi", C["cyan_hi"], 5.0), o)
    return o


def bolt(name):
    """thick zigzag bolt only: electric-blue body, white core through both faces"""
    PIECES = [[(-0.02, 0.38), (0.14, 0.38), (0.04, 0.08), (-0.15, -0.04)],      # upper slab (convex)
              [(-0.05, 0.08), (0.16, 0.08), (-0.08, -0.38)]]                     # lower fang (convex)

    def scaled(pts, k):
        cx = sum(p[0] for p in pts) / len(pts)
        cz = sum(p[1] for p in pts) / len(pts)
        return [((x - cx) * k + cx, (z - cz) * k + cz) for x, z in pts]

    def layer(nm, k, depth, m, parent):
        bm = bmesh.new()
        for pc in PIECES:
            poly(bm, scaled(pc, k), depth)
        return obj(nm, bm, m, parent)
    # (user: no background plate - it must read from every side) body thick, core pokes out of BOTH faces
    o = layer(name, 1.0, 0.16, mat("volt", C["volt"], 4.0), None)
    layer(name + "_core", 0.45, 0.20, mat("volt_hi", C["volt_hi"], 7.0), o)
    # (user 2026-12-04: no sparks, the bolt alone)
    return o


def link(name):
    bm = bmesh.new()
    a, b, t, seg, side = 0.17, 0.10, 0.035, 14, 6
    rings = []
    for i in range(seg):
        u = i / seg * 2 * math.pi
        c = Vector((math.cos(u) * a, 0, math.sin(u) * b))
        tan = Vector((-math.sin(u) * a, 0, math.cos(u) * b)).normalized()
        n = Vector((0, 1, 0)).cross(tan).normalized()
        ring = []
        for j in range(side):
            w = j / side * 2 * math.pi
            ring.append(bm.verts.new(c + n * math.cos(w) * t + Vector((0, 1, 0)) * math.sin(w) * t))
        rings.append(ring)
    for i in range(seg):
        r0, r1 = rings[i], rings[(i + 1) % seg]
        for j in range(side):
            k = (j + 1) % side
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    return obj(name, bm, mat("steel", C["steel"], 0.8))


def chain(name):
    """3 interlocked links = one 'bound' piece"""
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    for i in range(3):
        l = link(f"{name}_L{i}")
        l.parent = root
        l.location = (0, 0, (i - 1) * 0.2)
        l.rotation_euler = (0, math.pi / 2, (math.pi / 2) * (i % 2))
    return root


def zletter(name, s):
    """one bold Z from 3 thick bars (top, diagonal, bottom), lavender-blue body + white core through both faces"""
    w = 0.30 * s
    path = [(-w / 2, w / 2), (w / 2, w / 2), (-w / 2, -w / 2), (w / 2, -w / 2)]
    bm = bmesh.new()
    strip(bm, path, 0.085 * s, 0.13 * s)
    o = obj(name, bm, mat("sleep", (0.45, 0.50, 1.0, 1), 2.5))
    bm = bmesh.new()
    strip(bm, path, 0.035 * s, 0.16 * s)
    obj(name + "_core", bm, mat("sleep_hi", (0.95, 0.96, 1.0, 1), 5.0), o)
    return o


def zzz(name):
    """(user: "sleep ยังมองไม่ออก") the classic 'Zzz': big Z, then two smaller ones stepping up and right"""
    root = zletter(name, 1.15)
    for k, (dx, dz, sc) in enumerate(((0.30, 0.26, 0.72), (0.52, 0.48, 0.5))):
        z = zletter(f"{name}_z{k}", sc)
        z.parent = root
        z.location = (dx, 0, dz)
    return root


def skull(name):
    """cursed skull: faceted purple-black cranium with a lighter brow, glowing red eyes in deep sockets, nose hole,
    a row of teeth, and a purple curse wisp curling up off the top"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.21, matrix=Diag((1.0, 0.95, 0.92, 1)))
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, -0.05, -0.17)) @ Diag((0.22, 0.17, 0.10, 1)))
    o = obj(name, bm, mat("bone", C["bone"], 0.4))
    bm = bmesh.new()                                    # brow ridge
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, -0.17, 0.035)) @ Diag((0.30, 0.06, 0.05, 1)))
    obj(name + "_brow", bm, mat("bone_hi", C["bone_hi"], 0.8), o)
    for s_ in (-1, 1):
        bm = bmesh.new()                                # dark socket + glowing eye
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.065)
        obj(f"{name}_sock{s_}", bm, mat("socket", C["socket"], 0.0), o, (s_ * 0.075, -0.155, -0.035))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.038)
        obj(f"{name}_eye{s_}", bm, mat("eye", C["eye"], 9.0), o, (s_ * 0.075, -0.19, -0.035))
    bm = bmesh.new()                                    # nose
    poly(bm, [(0, -0.07), (0.025, -0.12), (-0.025, -0.12)], 0.03)
    obj(name + "_nose", bm, mat("socket", C["socket"], 0.0), o, (0, -0.205, 0.0))
    bm = bmesh.new()                                    # teeth
    for t in range(4):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(((t - 1.5) * 0.045, -0.14, -0.21)) @ Diag((0.035, 0.03, 0.05, 1)))
    obj(name + "_teeth", bm, mat("bone_hi", C["bone_hi"], 0.8), o)
    for w, (dx, dz, r, tall, tilt) in enumerate(((0.03, 0.22, 0.07, 2.6, -0.35), (-0.06, 0.18, 0.05, 2.2, 0.5))):
        bm = bmesh.new()                                # curse wisps
        teardrop(bm, r, tall, 6)
        wo = obj(f"{name}_wisp{w}", bm, mat("wisp", C["wisp"], 4.0), o, (dx, 0.02, dz))
        wo.rotation_euler = (0, tilt, 0)
    return o


def strip(bm, path, width, depth):
    """boxes along a 2D path (x, z), `depth` thick through Y = reads the same from the front and the back"""
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        L = math.hypot(x1 - x0, z1 - z0) + width * 0.9
        ang = math.atan2(z1 - z0, x1 - x0)
        M = Matrix.Translation(((x0 + x1) / 2, 0, (z0 + z1) / 2)) @ Matrix.Rotation(-ang, 4, "Y") @ Diag((L, depth, width, 1))
        bmesh.ops.create_cube(bm, size=1, matrix=M)


def broken_shield(name):
    """(user: readable from every angle, clearly a CRACKED SHIELD) one thick heater shield: two puffy steel halves pulled
    slightly apart, a silver rim round the outside on BOTH faces, a glowing jagged crack through the whole thickness,
    two shards falling out of the bottom of the break"""
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    CR = [(0.02, 0.27), (-0.03, 0.13), (0.05, 0.02), (-0.02, -0.10), (0.03, -0.21), (0.0, -0.33)]
    LH = [(-0.23, 0.27)] + CR + [(-0.13, -0.21), (-0.22, 0.0)]
    RH = [(0.23, 0.27), (0.22, 0.0), (0.13, -0.21)] + CR[::-1]
    LRIM = [(0.0, 0.27), (-0.23, 0.27), (-0.22, 0.0), (-0.13, -0.21), (-0.01, -0.32)]
    RRIM = [(0.0, 0.27), (0.23, 0.27), (0.22, 0.0), (0.13, -0.21), (0.01, -0.32)]
    for side, half, rim, off, rot in (("L", LH, LRIM, -0.035, 0.07), ("R", RH, RRIM, 0.035, -0.07)):
        cx = sum(p[0] for p in half) / len(half)
        cz = sum(p[1] for p in half) / len(half)
        bm = bmesh.new()
        puffy(bm, half if side == "R" else half[::-1], 0.08, cz, cx)
        h = obj(f"{name}_{side}", bm, mat("plate", (0.30, 0.38, 0.52, 1), 0.3), root, (off, 0, 0))
        h.rotation_euler = (0, rot, 0)
        bm = bmesh.new()
        strip(bm, rim, 0.045, 0.19)
        obj(f"{name}_{side}_rim", bm, mat("rim", C["rim"], 0.6), h)
        bm = bmesh.new()                                  # a rivet on each half, both faces
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.035, matrix=Matrix.Translation((cx * 1.2, 0, cz + 0.06)) @ Diag((1, 2.9, 1, 1)))
        obj(f"{name}_{side}_rivet", bm, mat("rim", C["rim"], 0.6), h)
    bm = bmesh.new()                                      # glowing crack, through the whole shield
    strip(bm, CR, 0.04, 0.21)
    obj(f"{name}_crack", bm, mat("crack", C["crack"], 2.0), root)
    for i, (x, z, r) in enumerate(((-0.06, -0.42, 0.045), (0.07, -0.49, 0.035))):
        bm = bmesh.new()                                  # shards falling out of the break
        bmesh.ops.create_cone(bm, cap_ends=True, segments=3, radius1=r, radius2=0, depth=r * 2.2)
        sh = obj(f"{name}_shard{i}", bm, mat("plate", (0.30, 0.38, 0.52, 1), 0.3), root, (x, 0, z))
        sh.rotation_euler = (0.6 * i, 0.8, 0.3)
    return root


# ------------------------------------------------------------------ status table (order = priority, hard CC lowest)
STATUSES = [
    ("Stun",    "มึน (สตั๊น)",          lambda n, i: star(n), 3),
    ("Freeze",  "แช่แข็ง / ช้า",         lambda n, i: snowflake(n), 3),
    ("Root",    "ตรึง (Bound)",          lambda n, i: chain(n), 3),
    ("Sleep",   "หลับ",                 lambda n, i: zletter(n, 0.95), 3),   # (user: ONE Z per piece - a Zzz cluster overlapped its small twin)
    ("Shock",   "ช็อต",                 lambda n, i: bolt(n), 3),
    ("Curse",   "คำสาป / กลัว",          lambda n, i: skull(n), 2),
    ("Weaken",  "เกราะแตก / อ่อนแอ",     lambda n, i: broken_shield(n), 2),
    ("Burn",    "ไหม้",                 lambda n, i: flame(n), 3),
    ("Poison",  "พิษ",                  lambda n, i: bubble(n, (0.15, 0.13, 0.14)[i]), 3),
    ("Bleed",   "เลือดไหล",              lambda n, i: drop(n), 3),
]
STYLE = {  # per-item motion on top of the orbit
    "Stun": "spin", "Poison": "bob", "Bleed": "drip", "Burn": "flicker", "Freeze": "spin", "Shock": "jitter",
    "Root": "sway", "Sleep": "rise", "Curse": "bob", "Weaken": "sway",
}


def orbit(name, kind, builder, count, center, layer):
    piv = bpy.data.objects.new(f"{name}_Orbit", None)
    coll.objects.link(piv)
    piv.location = center + Vector((0, 0, FIRST_Z + LAYER_GAP * layer))
    sgn = 1 if layer % 2 == 0 else -1
    for f, a in ((0, 0.0), (LOOP, sgn * 2 * math.pi)):
        piv.rotation_euler = (0, 0, a)
        piv.keyframe_insert("rotation_euler", index=2, frame=f)
    for i in range(count):
      for suf, da, dz, ks in PAIR:
          if suf and kind in NO_TWIN:
              continue
          it = builder(f"{name}_{i}{suf}", i)
          it.parent = piv
          a = i * 2 * math.pi / count + da
          rr = ORBIT_R * (1.0 if ks == 1.0 else 0.9)
          base = Vector((math.cos(a) * rr, math.sin(a) * rr, dz))
          it.rotation_mode = "XYZ"
          face = -a                                  # cancels the orbit turn: faces -Y (in game: face the camera)
          st = STYLE[kind]
          for k in range(0, LOOP + 1, 10):
              ph = k / LOOP * 2 * math.pi
              loc, rot, sc = base.copy(), Vector((0, 0, face - (k / LOOP) * 2 * math.pi * (1 if layer % 2 == 0 else -1))), 1.0
              if st == "spin":
                  rot.y = ph * 2 + i
              elif st == "bob":
                  loc.z += 0.09 * math.sin(ph * 2 + i * 2.1)
              elif st == "drip":
                  loc.z += 0.08 * math.sin(ph * 3 + i * 2)
              elif st == "flicker":
                  sc = 1.0 + 0.12 * math.sin(ph * 6 + i * 1.7)
              elif st == "jitter":
                  rot.y = 0.25 * math.sin(ph * 8 + i * 3)
              elif st == "sway":
                  rot.y = 0.3 * math.sin(ph * 2 + i)
              elif st == "rise":
                  loc.z += 0.08 * math.sin(ph * 2 + i)
              sc *= ICON * ks
              it.location, it.rotation_euler, it.scale = loc, rot, (sc, sc, sc)
              it.keyframe_insert("location", frame=k)
              it.keyframe_insert("rotation_euler", frame=k)
              it.keyframe_insert("scale", frame=k)
    return piv


# ------------------------------------------------------------------ lineup on the real character head + torso
head_src = bpy.data.objects.get("BowC_Head")
torso_src = bpy.data.objects.get("BowC_UpperTorso")


def dummy(x, label, y=0.0):
    head_top = Vector((x, y, 4.9))
    if head_src and torso_src:
        for src, z in ((torso_src, 3.2), (head_src, 4.3)):
            o = bpy.data.objects.new(f"Dummy_{label}_{src.name}", src.data)
            coll.objects.link(o)
            cs = sum((v.co for v in src.data.vertices), Vector()) / len(src.data.vertices)
            o.location = Vector((x, y, z)) - cs
            o.rotation_euler = (0, 0, 0)
    t = bpy.data.curves.new(f"Lbl_{label}", "FONT")
    t.body = label
    t.size = 0.42
    t.align_x = "CENTER"
    lo = bpy.data.objects.new(f"Lbl_{label}", t)
    coll.objects.link(lo)
    lo.location = (x, y - 1.0, 1.9)
    lo.rotation_euler = (math.pi / 2, 0, 0)
    lo.data.materials.append(mat("lbl", (0.9, 0.9, 0.9, 1), 1.5))
    return head_top


SPACING = 3.6
ROW = 8.0
for idx, (key, label, build, count) in enumerate(STATUSES):
    top = dummy(idx % 5 * SPACING, key, (idx // 5) * ROW)
    orbit(key, key, build, count, top, 0)
# MANY statuses on one head: ONE shared orbit, each status gets its own SECTION in priority order
# (star star star | bubble bubble bubble | drop drop drop), the ring widens a little when it gets crowded.
# (stacked layers were tried: from the isometric camera they overlap each other)
MAX_EACH = 2                # pairs per status on a shared ring


def shared_orbit(name, keys, center):
    order = [k for k, *_ in STATUSES]
    keys = sorted(keys, key=order.index)
    items = []
    for key in keys:
        _, _, build, count = STATUSES[order.index(key)]
        for i in range(min(count, MAX_EACH)):
            items.append((key, build, i))
    n = len(items)
    r = ORBIT_R + 0.09 * max(0, n - 4)
    piv = bpy.data.objects.new(f"{name}_Orbit", None)
    coll.objects.link(piv)
    piv.location = center + Vector((0, 0, FIRST_Z))
    for f, a in ((0, 0.0), (LOOP * 1.5, 2 * math.pi)):      # a bit slower when crowded
        piv.rotation_euler = (0, 0, a)
        piv.keyframe_insert("rotation_euler", index=2, frame=f)
    for j, (key, build, i) in enumerate(items):
      for suf, da, dz, ks in PAIR:
        if suf and key in NO_TWIN:
            continue
        it = build(f"{name}_{key}_{i}{suf}", i)
        it.parent = piv
        a = j * 2 * math.pi / n + da * 0.8
        rr = r * (1.0 if ks == 1.0 else 0.9)
        base = Vector((math.cos(a) * rr, math.sin(a) * rr, dz))
        for k in range(0, int(LOOP * 1.5) + 1, 10):
            ph = k / LOOP * 2 * math.pi
            loc = base.copy()
            if STYLE[key] in ("bob", "drip"):
                loc.z += 0.08 * math.sin(ph * 2 + j * 2)
            it.location = loc
            it.rotation_euler = (0, 0, -a - (k / (LOOP * 1.5)) * 2 * math.pi)
            it.scale = (ICON * ks, ICON * ks, ICON * ks)
            it.keyframe_insert("location", frame=k)
            it.keyframe_insert("rotation_euler", frame=k)
            it.keyframe_insert("scale", frame=k)


demo_x = 5 * SPACING + 1.5
shared_orbit("Demo3", ["Bleed", "Poison", "Stun"], dummy(demo_x, "Stun+Poison+Bleed", 0.0))
shared_orbit("Demo2", ["Burn", "Root"], dummy(demo_x, "Root+Burn", ROW))

# ------------------------------------------------------------------ BLINK (user 2026-12-04 "กระพริบช้าๆ ตามระยะเวลาสถานะ")
# every head mark fades softly in and out (period BLINK s) for as long as the status lasts. Preview: emission pulse
# on the status materials; in game: Transparency 0 -> 0.55 -> 0 sine, all pieces of one status in step.
BLINK = 1.2
for m in bpy.data.materials:
    if not m.name.startswith("St_") or not m.use_nodes:
        continue
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b or "Emission Strength" not in b.inputs:
        continue
    inp = b.inputs["Emission Strength"]
    base_e = m.get("base_emit", inp.default_value)
    m["base_emit"] = base_e
    if m.node_tree.animation_data:
        m.node_tree.animation_data_clear()
    for f in range(0, LOOP * 3 + 1, 6):
        k = 0.5 + 0.5 * math.cos(f / (BLINK * FPS) * 2 * math.pi)
        inp.default_value = base_e * (0.25 + 0.75 * k)
        inp.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ REGEN statuses (potions): marks float OUT of the body
# (user 2026-12-04) HP regen = red crosses, MP regen = blue bubbles. They keep rising out of the body (from the chest
# down to the legs), drift, pop in, shrink + fade at the top. Over the status time they come out less often and get
# smaller / fainter, so the player can read "how much is left". No white background behind the cross (protected emblem).
REGEN_T = 6.0                     # preview status time (in game = the potion's duration)


def cross(name, s):
    """chunky 3D plus: red puffy arms, light-red core through both faces"""
    a, w = 0.20 * s, 0.075 * s
    PL = [(-w, a), (w, a), (w, w), (a, w), (a, -w), (w, -w), (w, -a), (-w, -a), (-w, -w), (-a, -w), (-a, w), (-w, w)]
    bm = bmesh.new()
    puffy(bm, PL, 0.09 * s, 0.0)
    o = obj(name, bm, mat("Heal_red", (0.85, 0.02, 0.04, 1), 1.6))
    bm = bmesh.new()
    strip(bm, [(0, a * 0.7), (0, -a * 0.7)], w * 0.7, 0.2 * s)
    strip(bm, [(-a * 0.7, 0), (a * 0.7, 0)], w * 0.7, 0.2 * s)
    obj(name + "_core", bm, mat("Heal_core", (1.0, 0.35, 0.35, 1), 3.5), o)
    return o


def mana_bubble(name, s):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.13 * s)
    o = obj(name, bm, mat("Mana_blue", (0.10, 0.45, 1.0, 1), 2.5))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.04 * s)
    obj(name + "_hi", bm, mat("Mana_hi", (0.85, 0.95, 1.0, 1), 6.0), o, (-0.05 * s, -0.08 * s, 0.05 * s))
    return o


def regen(prefix, x, y, label, builder, rng):
    dummy(x, label, y)
    t, i = 0.0, 0
    while t < REGEN_T:
        left = 1 - t / REGEN_T                       # 1 -> 0 over the status
        size = (0.9 + 0.8 * left) * rng.uniform(0.8, 1.2)
        it = builder(f"{prefix}{i}", 1.0)
        ang = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(1.15, 1.55)               # outside the body
        start = Vector((x + math.cos(ang) * r0, y + math.sin(ang) * r0, rng.uniform(1.6, 3.6)))
        drift = Vector((math.cos(ang) * 0.35, math.sin(ang) * 0.35, 0))
        life = 1.5
        spin = rng.uniform(-1.5, 1.5)
        f0 = int(t * FPS)
        it.scale = (0, 0, 0)
        it.keyframe_insert("scale", frame=max(0, f0 - 1))
        for k in range(0, 7):
            u = k / 6
            p = start + drift * u + Vector((0.08 * math.sin(u * 7 + i), 0, 2.4 * u))
            it.location = p
            it.rotation_euler = (0, 0, spin * u)
            pop = min(1.0, u / 0.15)                 # pop in, then shrink away near the top
            sc = size * pop * (1 - max(0, (u - 0.55) / 0.45))
            it.scale = (sc, sc, sc)
            f = f0 + int(u * life * FPS)
            it.keyframe_insert("location", frame=f)
            it.keyframe_insert("rotation_euler", frame=f)
            it.keyframe_insert("scale", frame=f)
        t += 0.11 + 0.32 * (1 - left)               # dense at first, sparser toward the end
        i += 1
    return i


import random as _r
REGEN_X = demo_x + 5.0
n_hp = regen("HealHP_", REGEN_X, 0.0, "Regen HP", cross, _r.Random(3))
n_mp = regen("HealMP_", REGEN_X, ROW, "Regen MP", mana_bubble, _r.Random(5))
print("[REGEN] hp", n_hp, "mp", n_mp)

for o in scn.objects:
    ad = o.animation_data
    if o.name.startswith("Heal"):
        continue                    # regen marks play once over REGEN_T (no cycling)
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            if not fc.modifiers:
                fc.modifiers.new("CYCLES")

sun = bpy.data.objects.new("StSun", bpy.data.lights.new("StSun", "SUN"))
coll.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
sun.data.energy = 3.0
cam = bpy.data.objects.new("StCam", bpy.data.cameras.new("StCam"))
coll.objects.link(cam)
mid = Vector(((demo_x + 5.0) / 2 + 0.3, ROW / 2, 4.2))
cam.location = mid + Vector((0, -24, 16))
cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 33
scn.camera = cam
print("[STATUS ORBITS] statuses", len(STATUSES), "objects", len(scn.objects))
