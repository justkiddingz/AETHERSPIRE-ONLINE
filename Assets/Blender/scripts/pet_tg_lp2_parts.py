"""
Separate sculpted parts for the symmetric low-poly cat TG_LP2 (user 2026-12-10): collar + gem, halo ring, eyeballs (sclera / iris / pupil / highlight), mouth + nose, feathered wings.
Everything is flat-shaded low poly, parented to TG_LP2 (identity parent inverse, so the numbers below are TG_LP2 local metres; Zr(h) = height above the floor).
Landmarks measured on TG_LP2: head x +-0.26, face front y -0.43 (muzzle, Zr 0.58), head back y -0.02, neck x +-0.16 y -0.37..0.11 at Zr 0.45-0.5, ear tips (+-0.246, -0.227, Zr 1.0), back top Zr ~0.56.
Re-running deletes and rebuilds every TGP_* object. Wings are built for the right side (+x) and mirrored by sign s.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

HOST = bpy.data.objects[globals().get("HOSTNAME", "TG_LP2")]
ZF = -0.505                                   # local z of the floor
Zr = lambda h: h + ZF
sc = bpy.context.scene

for o in [o for o in bpy.data.objects if o.name.startswith("TGP_")]:
    bpy.data.objects.remove(o, do_unlink=True)
col = bpy.data.collections.get("COL_TG_Parts") or bpy.data.collections.new("COL_TG_Parts")
if col.name not in sc.collection.children:
    sc.collection.children.link(col)


# ---------------------------------------------------------------- materials
def mat(name, rgb, rough=0.55, metal=0.0, emit=None, emit_k=0.0, vcol=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "BSDF_PRINCIPLED" and n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_k
    if vcol:
        vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
        nt.links.new(vc.outputs["Color"], b.inputs["Base Color"])
    return m


M = dict(
    gold=mat("TGP_Gold", (0.95, 0.66, 0.16), 0.3, 0.85),
    halo=mat("TGP_Halo", (1.0, 0.8, 0.3), 0.3, 0.6, (1.0, 0.75, 0.2), 1.2),
    gem=mat("TGP_Gem", (0.35, 0.92, 0.97), 0.12, 0.0, (0.35, 0.95, 1.0), 1.4),
    sclera=mat("TGP_Sclera", (0.05, 0.19, 0.58), 0.22),          # eye base = deep blue (anime eye: iris fills the eye)
    lid=mat("TGP_Lid", (0.04, 0.05, 0.12), 0.4),
    iris=mat("TGP_Iris", (0.28, 0.68, 1.0), 0.2, 0.0, (0.2, 0.55, 1.0), 0.35),
    pupil=mat("TGP_Pupil", (0.015, 0.02, 0.05), 0.15),
    shine=mat("TGP_Shine", (1, 1, 1), 0.1, 0.0, (1, 1, 1), 2.0),
    mouth=mat("TGP_Mouth", (0.42, 0.14, 0.16), 0.5),
    nose=mat("TGP_Nose", (0.93, 0.5, 0.55), 0.45),
    wing=mat("TGP_Wing", (1, 1, 1), 0.55, vcol=True),
)


def finish(name, bm, m, flat=True):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = not flat
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.parent = HOST
    ob.matrix_parent_inverse = Matrix.Identity(4)
    return ob


def ellipsoid(name, c, r, m, sub=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
    return finish(name, bm, m)


def octa(name, c, r, m):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)   # 42-vert ball, close to a gem
    for v in bm.verts:
        v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
    return finish(name, bm, m)


def loft(bm, rings, close_ends=True):
    """rings: list of lists of Vector (same length each); faces between consecutive rings (closed loops)."""
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vs[0])
    for i in range(len(vs) - 1):
        for k in range(n):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % n], vs[i + 1][(k + 1) % n], vs[i + 1][k]))
    if close_ends:
        bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    return vs


# ---------------------------------------------------------------- 1. collar (tilted band round the neck) + gem pendant
def collar():
    segs = 32
    xc, yc, zc = 0.0, -0.125, Zr(0.485)
    rx, ry = 0.19, 0.26
    prof = [(-0.026, 0.0), (-0.026, 0.012), (-0.012, 0.027), (0.012, 0.027), (0.026, 0.012), (0.026, 0.0)]   # (dz, radial) half profile mirrored below
    prof = [(0.027, -0.010), (0.027, 0.010), (0.0, 0.016), (-0.027, 0.010), (-0.027, -0.010), (0.0, -0.016)]    # (dz, radial thickness), 6-gon
    bm = bmesh.new(); rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        cx, sy = math.cos(a), math.sin(a)
        centre = Vector((xc + rx * cx, yc + ry * sy, zc + 0.045 * (sy)))        # front (-y) lower than the back
        nrm = Vector((cx / rx, sy / ry, 0)).normalized()                      # outward radial
        ring = [centre + nrm * rad + Vector((0, 0, dz)) for dz, rad in prof]
        rings.append(ring)
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(prof)
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(n):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % n], vs[j][(k + 1) % n], vs[j][k]))
    finish("TGP_Collar", bm, M["gold"])
    # pendant: gold bezel + blue gem hanging at the front of the collar
    fy = yc - ry - 0.005
    fz = zc - 0.045
    octa("TGP_GemBezel", (0, fy - 0.012, fz - 0.075), (0.046, 0.012, 0.070), M["gold"])
    octa("TGP_Gem", (0, fy - 0.020, fz - 0.075), (0.032, 0.010, 0.056), M["gem"])


# ---------------------------------------------------------------- 2. halo ring above the head
def halo():
    R, r, ms, ns = 0.215, 0.017, 28, 6
    bm = bmesh.new(); rings = []
    for i in range(ms):
        a = 2 * math.pi * i / ms
        c = Vector((R * math.cos(a), R * math.sin(a), 0))
        out = Vector((math.cos(a), math.sin(a), 0))
        ring = [c + out * (r * math.cos(2 * math.pi * k / ns)) + Vector((0, 0, r * math.sin(2 * math.pi * k / ns))) for k in range(ns)]
        rings.append(ring)
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    for i in range(ms):
        j = (i + 1) % ms
        for k in range(ns):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % ns], vs[j][(k + 1) % ns], vs[j][k]))
    ob = finish("TGP_Halo", bm, M["halo"])
    ob.location = Vector((0.0, -0.17, Zr(1.14)))
    ob.rotation_euler = (math.radians(-8), 0, 0)                               # leans back a little
    # five cyan crystal spikes round the ring (Slime A halo language)
    for i, ang in enumerate((90, 18, 162, 306, 234)):
        a_ = math.radians(ang)
        cp = Vector((R * math.cos(a_), R * math.sin(a_), 0.0))
        h = 0.085 if i == 0 else 0.055
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts:
            v.co = Vector((cp.x + v.co.x * 0.016, cp.y + v.co.y * 0.016, cp.z + v.co.z * h + h * 0.7))
        cr = finish(f"TGP_HaloCrystal{i}", bm, M["gem"])
        cr.parent = ob; cr.matrix_parent_inverse = Matrix.Identity(4)


# ---------------------------------------------------------------- 3. eyes (anime eye: big deep-blue base, lighter lower iris, tall pupil, two highlights, dark upper lid line) - reference new_3.jpeg
def face_y(x, z):
    hit = HOST.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)), distance=2.0)
    return hit[1].y if hit[0] else -0.42


def oriented_ellipsoid(name, centre, R, off, radii, m, sub=2):
    """ellipsoid centred at centre + R @ off with radii in the eye's own frame (x right, y forward(-y), z up)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    c = centre + R @ Vector(off)
    for v in bm.verts:
        v.co = c + R @ Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
    return finish(name, bm, m)


def tube(name, pts, r, m, sides=5):
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        b1 = Vector((0, -1, 0)).cross(t)
        if b1.length < 1e-4:
            b1 = Vector((0, 0, 1))
        b1.normalize(); b2 = t.cross(b1).normalized()
        rr = r * (0.55 + 0.45 * math.sin(math.pi * i / max(1, len(pts) - 1)))      # tapers at both ends
        rings.append([p + b1 * (rr * math.cos(2 * math.pi * k / sides)) + b2 * (rr * math.sin(2 * math.pi * k / sides)) for k in range(sides)])
    loft(bm, rings)
    return finish(name, bm, m)


def eyes():
    for s, nm in ((-1, "L"), (1, "R")):
        ex, ez = s * 0.112, Zr(0.685)
        fy = face_y(ex, ez)
        centre = Vector((ex, fy + 0.002, ez))
        R = Matrix.Rotation(s * math.radians(14), 3, "Z")                       # face front turns outward on that side
        fwd = lambda d: (0.0, -d, 0.0)
        oriented_ellipsoid(f"TGP_Sclera_{nm}", centre, R, (0, 0, 0), (0.062, 0.030, 0.074), M["sclera"], 2)
        oriented_ellipsoid(f"TGP_Iris_{nm}", centre, R, (0, -0.016, -0.013), (0.052, 0.020, 0.054), M["iris"], 2)
        oriented_ellipsoid(f"TGP_Pupil_{nm}", centre, R, (0, -0.026, 0.002), (0.027, 0.012, 0.043), M["pupil"], 1)
        oriented_ellipsoid(f"TGP_Shine_{nm}", centre, R, (-0.017, -0.033, 0.030), (0.015, 0.006, 0.016), M["shine"], 1)
        oriented_ellipsoid(f"TGP_Shine2_{nm}", centre, R, (0.016, -0.031, -0.026), (0.008, 0.005, 0.008), M["shine"], 1)
        arc = []
        for k in range(9):                                                      # upper lid line, a little wider than the eye, tilting down at the outer corner
            a_ = math.radians(165 - 150 * k / 8)
            lx, lz = 0.067 * math.cos(a_), 0.078 * math.sin(a_) + 0.002
            arc.append(centre + R @ Vector((lx * 1.0, -0.027, lz - 0.006 * s * lx / 0.067 * 0)))
        tube(f"TGP_Lid_{nm}", arc, 0.0075, M["lid"], 5)


# ---------------------------------------------------------------- 4. mouth (small smiling "w" under the nose) + nose
def mouth():
    pts = []
    for sx in (-1, 1):
        arc = []
        for k in range(7):
            u = k / 6.0
            x = sx * 0.078 * u
            z = Zr(0.571 + 0.014 * u - 0.024 * math.sin(math.pi * u))
            arc.append(Vector((x, face_y(x, z) - 0.004, z)))
        tube(f"TGP_Mouth_{'L' if sx < 0 else 'R'}", arc, 0.0065, M["mouth"], 5)
    z0, z1 = Zr(0.596), Zr(0.572)
    tube("TGP_MouthLine", [Vector((0, face_y(0, z0) - 0.004, z0)), Vector((0, face_y(0, (z0 + z1) / 2) - 0.004, (z0 + z1) / 2)), Vector((0, face_y(0, z1) - 0.004, z1))], 0.0055, M["mouth"], 5)
    nz = Zr(0.613); ny = face_y(0, nz) - 0.005
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.034 * (1.0 + 0.45 * v.co.z), ny + v.co.y * 0.016, nz + v.co.z * 0.021))
    finish("TGP_Nose", bm, M["nose"])


# ---------------------------------------------------------------- 5. wings - Floor-1 "Slime A / Aether Wing" language: gold bent strut + pointed ice-feather blades fanning off it, each piece its own flat colour
FEATHER_TONES = [(0.50, 0.92, 0.98), (0.62, 0.95, 1.00), (0.40, 0.84, 0.95), (0.74, 0.97, 1.00)]


def wing(s, nm):
    root = Vector((s * 0.095, 0.115, Zr(0.555)))
    E1 = Vector((s * 0.84, 0.54, 0.0)).normalized()                  # outward + back
    E2 = Vector((s * 0.0, 0.34, 0.94)); E2 = (E2 - E1 * E2.dot(E1)).normalized()   # up, leaning back
    N = E1.cross(E2).normalized()
    P3 = lambda u, v, w=0.0: root + E1 * u + E2 * v + N * w
    strut = [(0.0, 0.0), (0.10, 0.19), (0.30, 0.33)]                 # shoulder -> elbow -> wrist
    tip = (0.38, 0.40)

    def on_strut(t):
        if t < 0.5:
            f = t / 0.5; a, b = strut[0], strut[1]
        else:
            f = (t - 0.5) / 0.5; a, b = strut[1], strut[2]
        return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f

    def blade(label, bu, bv, gamma_deg, L, W, depth, rgb, thick=0.004):
        g = math.radians(gamma_deg)
        d = Vector((math.cos(g), math.sin(g))); pp = Vector((-d.y, d.x))
        prof = [(0.0, 0.34), (0.25, 0.50), (0.58, 0.40), (0.84, 0.20), (1.0, 0.0)]    # pointed lanceolate blade
        outline = [(f, +h) for f, h in prof] + [(f, -h) for f, h in reversed(prof[:-1])]
        bm = bmesh.new(); top = []; bot = []
        for f, h in outline:
            u = bu + d.x * L * f + pp.x * W * h; v = bv + d.y * L * f + pp.y * W * h
            top.append(bm.verts.new(P3(u, v, depth + thick))); bot.append(bm.verts.new(P3(u, v, depth - thick)))
        n = len(top)
        bm.faces.new(top); bm.faces.new(bot[::-1])
        for k in range(n):
            bm.faces.new((top[k], bot[k], bot[(k + 1) % n], top[(k + 1) % n]))
        lay = bm.loops.layers.float_color.new("Col")
        c = tuple(x ** 2.2 for x in rgb)
        for fc in bm.faces:
            for lp in fc.loops:
                lp[lay] = (*c, 1.0)
        return finish(f"TGP_Wing{nm}_{label}", bm, M["wing"])

    # back row (shorter, lower tone) first, then the long front row
    for i in range(5):
        t = 0.12 + 0.76 * i / 4
        bu, bv = on_strut(t)
        blade(f"B{i}", bu, bv, -40 + 95 * t, 0.15 + 0.14 * t, 0.060, -0.010, FEATHER_TONES[(i + 2) % 4])
    for i in range(7):
        t = 0.06 + 0.94 * i / 6
        bu, bv = on_strut(t)
        blade(f"F{i}", bu, bv, -32 + 100 * t, 0.20 + 0.24 * t, 0.075, 0.006, FEATHER_TONES[i % 4])
    # gold strut (two bars + pointed tip), cyan crystal at the elbow and the root
    bm = bmesh.new(); rings = []
    pts = [strut[0], strut[1], strut[2], tip]
    radii = [0.017, 0.015, 0.013, 0.0]
    path = []
    for i in range(len(pts) - 1):
        for q in range(6):
            f = q / 6.0
            path.append(((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f), radii[i] + (radii[i + 1] - radii[i]) * f))
    path.append((pts[-1], 0.0))
    for (u, v), r in path:
        c = P3(u, v, 0.022)
        # tangent from neighbours
        rings.append((c, r))
    vs = []
    for i, (c, r) in enumerate(rings):
        c2 = rings[min(i + 1, len(rings) - 1)][0]; c0 = rings[max(i - 1, 0)][0]
        tg = (c2 - c0).normalized(); b1 = N.copy(); b2 = tg.cross(b1).normalized()
        vs.append([bm.verts.new(c + b1 * (r * math.cos(2 * math.pi * q / 5)) + b2 * (r * math.sin(2 * math.pi * q / 5))) for q in range(5)])
    for i in range(len(vs) - 1):
        for q in range(5):
            bm.faces.new((vs[i][q], vs[i][(q + 1) % 5], vs[i + 1][(q + 1) % 5], vs[i + 1][q]))
    bm.faces.new(vs[0][::-1])
    finish(f"TGP_WingStrut_{nm}", bm, M["gold"])
    eu, ev = strut[1]
    octa(f"TGP_WingCrystalElbow_{nm}", tuple(P3(eu, ev, 0.04)), (0.020, 0.014, 0.030), M["gem"])
    octa(f"TGP_WingCrystalRoot_{nm}", tuple(P3(0.0, 0.0, 0.03)), (0.026, 0.020, 0.026), M["gem"])


collar(); halo(); eyes(); mouth()
wing(1, "R"); wing(-1, "L")
print("parts:", sorted(o.name for o in bpy.data.objects if o.name.startswith("TGP_"))[:12], "...", sum(1 for o in bpy.data.objects if o.name.startswith("TGP_")), "objects")
