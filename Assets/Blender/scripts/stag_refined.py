"""
Aetherspire Online - fountain guardian G2 "Aether Stag" in REFINED ANGULAR STYLIZED FANTASY (user 2026-12-02).
Not blocky low-poly, not rounded cartoon: every form is DESIGNED from shaped cross-sections lofted along the anatomy
(spine ridge, chest keel, cheekbones, flat thigh planes, slim cannons), so the planes and ridges are intentional.
Edge treatment is chosen per material: carved stone gets a narrow chamfer on hard angles only (> 32 deg), crystal
antlers / gems stay razor-sharp, gold trims get a slightly wider bevel. Flat shading.
Keeps the earlier versions (scenes "GuardianStatues" smooth, "GuardianAngular" faceted). Faces -Y, metres,
origin = plinth top. Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/stag_refined.py", encoding="utf-8").read())
"""
import os, math
import bpy, bmesh
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
scn = bpy.data.scenes.get("StagRefined") or bpy.data.scenes.new("StagRefined")
bpy.context.window.scene = scn
for _ob in list(scn.objects):
    bpy.data.objects.remove(_ob, do_unlink=True)
STATUE_LIB_ONLY = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "statue_v3.py"), encoding="utf-8").read())
COLL = scn.collection
V = Vector


# ---------------------------------------------------------------- sections (side, up), unit size, ccw seen from +tangent
SEC_TORSO = [(0, 1.0), (0.5, 0.82), (0.92, 0.28), (0.95, -0.2), (0.6, -0.78), (0, -1.0), (-0.6, -0.78), (-0.95, -0.2),
             (-0.92, 0.28), (-0.5, 0.82)]                      # spine ridge on top, keel under the chest
SEC_NECK = [(0, 1.0), (0.62, 0.55), (0.9, -0.15), (0.45, -0.85), (-0.45, -0.85), (-0.9, -0.15), (-0.62, 0.55)]  # throat keel = "up"
SEC_HEAD = [(0, 0.95), (0.62, 0.9), (1.0, 0.25), (0.78, -0.45), (0.3, -1.0), (-0.3, -1.0), (-0.78, -0.45), (-1.0, 0.25),
            (-0.62, 0.9)]                                       # flat brow, cheekbone ridges, narrow jaw
SEC_LEG = [(0, 1.0), (0.85, 0.42), (0.8, -0.5), (0, -1.0), (-0.8, -0.5), (-0.85, 0.42)]  # front ridge (shin) = "up"
SEC_THIGH = [(0, 1.0), (0.7, 0.75), (1.0, 0.05), (0.7, -0.75), (0, -1.0), (-0.7, -0.75), (-1.0, 0.05), (-0.7, 0.75)]


def loft(name, path, dims, section, material, ref=V((0, 0, 1)), cap=True, bevel=0.006, angle=32, twist=0.0):
    """loft a shaped section along path; dims[i] = (half-width, half-height) at path[i]; ref = section 'up' hint"""
    bm = bmesh.new()
    rings = []
    n = len(path)
    for i, (p, (w, h)) in enumerate(zip(path, dims)):
        p = V(p)
        t = (V(path[min(i + 1, n - 1)]) - V(path[max(i - 1, 0)])).normalized()
        up = V(ref) - t * V(ref).dot(t)
        if up.length < 1e-4:
            up = V((0, -1, 0)) - t * V((0, -1, 0)).dot(t)
        up.normalize()
        side = t.cross(up).normalized()
        if twist:
            R = Matrix.Rotation(twist * i / max(1, n - 1), 3, t)
            up, side = R @ up, R @ side
        rings.append([bm.verts.new(p + side * sx * w + up * sy * h) for sx, sy in section])
    m = len(section)
    for A, B in zip(rings, rings[1:]):
        for k in range(m):
            bm.faces.new((A[k], A[(k + 1) % m], B[(k + 1) % m], B[k]))
    if cap:
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            c = sum((v.co for v in ring), V()) / m
            cv = bm.verts.new(c)
            for k in range(m):
                a, b = ring[k], ring[(k + 1) % m]
                bm.faces.new((b, a, cv) if rev else (a, b, cv))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm)
    return edge(ob, material, bevel, angle)


def edge(ob, material, width, angle=32, segs=1):
    if width > 0:
        b = ob.modifiers.new("Edge", "BEVEL")
        b.width = width
        b.segments = segs
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(angle)
        b.harden_normals = False
    return finish(ob, material, 0, smooth=False)


def blade(name, a, b, width, thick, material, flat=V((0, 1, 0)), belly=0.45, bevel=0.0):
    """leaf / ear / shard: diamond outline with a centre ridge on both faces (sharp)"""
    a, b = V(a), V(b)
    d = (b - a)
    L = d.length
    z = d.normalized()
    x = V(flat).cross(z)
    if x.length < 1e-4:
        x = V((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    bm = bmesh.new()
    pa, pb = bm.verts.new(a), bm.verts.new(b)
    w1 = bm.verts.new(a + z * L * belly + x * width)
    w2 = bm.verts.new(a + z * L * belly - x * width)
    r1 = bm.verts.new(a + z * L * belly * 0.9 + y * thick)
    r2 = bm.verts.new(a + z * L * belly * 0.9 - y * thick)
    for f in ((pa, w1, r1), (pa, r1, w2), (pa, w2, r2), (pa, r2, w1), (pb, r1, w1), (pb, w2, r1), (pb, r2, w2), (pb, w1, r2)):
        bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return edge(mesh_obj(name, bm), material, bevel)


def gem(name, c, r, h, material, sides=6, rot=0.0):
    """cut crystal: bipyramid with a crown (table) - razor sharp"""
    c = V(c)
    bm = bmesh.new()
    top = bm.verts.new(c + V((0, 0, h)))
    bot = bm.verts.new(c - V((0, 0, h * 1.2)))
    ring = [bm.verts.new(c + V((math.cos(rot + i * math.tau / sides) * r, math.sin(rot + i * math.tau / sides) * r, 0)))
            for i in range(sides)]
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((ring[i], ring[j], top))
        bm.faces.new((ring[j], ring[i], bot))
    return edge(mesh_obj(name, bm), material, 0)


def prism_chain(name, pts, radii, material, sides=5, tip=True, ref=V((0, -1, 0)), bevel=0.0):
    """crystal branch: n-gon prism following pts, radius per point, ending in a sharp point"""
    sec = [(math.cos(i * math.tau / sides), math.sin(i * math.tau / sides)) for i in range(sides)]
    path, dims = list(pts), [(r, r) for r in radii]
    if tip:
        path.append(V(pts[-1]) + (V(pts[-1]) - V(pts[-2])).normalized() * radii[-1] * 3.5)
        dims.append((0.0005, 0.0005))
    return loft(name, path, dims, sec, material, ref=ref, bevel=bevel)


def ring_band(name, center, rx, ry, height, thick, material, n=10, tilt=0.0, bevel=0.004):
    """flat polygonal band (collar / burr): rectangular section around an n-gon"""
    bm = bmesh.new()
    rings = []
    T = Matrix.Rotation(tilt, 3, "X")
    for (dr, dz) in ((0, -height), (thick, -height * 0.6), (thick, height * 0.6), (0, height)):
        rings.append([bm.verts.new(V(center) + T @ V((math.cos(i * math.tau / n) * (rx + dr), math.sin(i * math.tau / n) * (ry + dr), dz)))
                      for i in range(n)])
    rings.append(rings[0])
    for A, B in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return edge(mesh_obj(name, bm), material, bevel, 20)


# ---------------------------------------------------------------- the stag
def stag(x):
    O = V((x, 0, 0))
    P = lambda *v: O + V(v)
    # torso: rump -> barrel -> withers -> chest; spine ridge + chest keel, waist tuck
    loft("ST_Torso",
         [P(0, 0.62, 0.86), P(0, 0.5, 0.88), P(0, 0.3, 0.86), P(0, 0.06, 0.84), P(0, -0.18, 0.88), P(0, -0.36, 0.87), P(0, -0.47, 0.8)],
         [(0.05, 0.06), (0.16, 0.17), (0.155, 0.16), (0.13, 0.145), (0.165, 0.2), (0.155, 0.19), (0.07, 0.09)], SEC_TORSO, STONE)
    # neck: from the withers up and forward; throat keel faces forward (ref = -Y)
    loft("ST_Neck", [P(0, -0.3, 0.92), P(0, -0.42, 1.08), P(0, -0.5, 1.22), P(0, -0.55, 1.33)],
         [(0.115, 0.15), (0.09, 0.11), (0.075, 0.085), (0.07, 0.075)], SEC_NECK, STONE, ref=V((0, -1, 0.3)))
    # head: skull -> muzzle, flat brow + cheekbones, slightly lowered nose
    loft("ST_Head", [P(0, -0.5, 1.4), P(0, -0.58, 1.39), P(0, -0.68, 1.35), P(0, -0.78, 1.3)],
         [(0.08, 0.075), (0.078, 0.07), (0.055, 0.052), (0.035, 0.035)], SEC_HEAD, STONE)
    loft("ST_Jaw", [P(0, -0.55, 1.33), P(0, -0.66, 1.3), P(0, -0.75, 1.27)],
         [(0.05, 0.03), (0.04, 0.025), (0.025, 0.018)], SEC_HEAD, STONE)
    # ears (sharp leaves), eyes (cut aether gems), brow ridge
    for s in (-1, 1):
        blade(f"ST_Ear{s}", P(s * 0.065, -0.47, 1.45), P(s * 0.2, -0.42, 1.55), 0.035, 0.012, STONE, flat=V((0, -1, 0.3)))
        gem(f"ST_Eye{s}", P(s * 0.068, -0.585, 1.415), 0.016, 0.012, AETHER, sides=4, rot=math.pi / 4)
        blade(f"ST_Brow{s}", P(s * 0.02, -0.6, 1.44), P(s * 0.085, -0.55, 1.445), 0.012, 0.008, GOLD, flat=V((0, 0, 1)))
    # mane: angular shards down the throat (stylized ruff)
    for i in range(6):
        f = i / 5
        a = P(0, -0.44 - 0.1 * (1 - f), 1.18 - 0.28 * f)
        blade(f"ST_Ruff{i}", a, a + V((0, -0.09 - 0.03 * (i % 2), -0.14)), 0.045 - 0.004 * i, 0.012, STONE, flat=V((1, 0, 0)))
    # tail: short upturned blade
    blade("ST_Tail", P(0, 0.6, 0.88), P(0, 0.72, 0.98), 0.045, 0.02, STONE, flat=V((1, 0, 0)))
    # legs: designed joints (thigh plane -> stifle -> hock angle -> slim cannon -> fetlock -> hoof)
    LEGS = {
        "FL": ([P(-0.1, -0.3, 0.9), P(-0.13, -0.32, 0.55), P(-0.13, -0.3, 0.34), P(-0.13, -0.3, 0.13), P(-0.13, -0.31, 0.07)],
               [(0.08, 0.1), (0.05, 0.06), (0.032, 0.036), (0.038, 0.04), (0.03, 0.032)]),
        "FR": ([P(0.1, -0.3, 0.9), P(0.13, -0.38, 0.57), P(0.135, -0.5, 0.5), P(0.135, -0.57, 0.34), P(0.135, -0.58, 0.28)],
               [(0.08, 0.1), (0.05, 0.06), (0.032, 0.036), (0.038, 0.04), (0.03, 0.032)]),   # raised foreleg
        "BL": ([P(-0.09, 0.44, 0.93), P(-0.14, 0.36, 0.56), P(-0.14, 0.56, 0.3), P(-0.13, 0.5, 0.12), P(-0.13, 0.5, 0.07)],
               [(0.105, 0.16), (0.06, 0.075), (0.035, 0.045), (0.036, 0.038), (0.03, 0.032)]),
        "BR": ([P(0.09, 0.44, 0.93), P(0.14, 0.36, 0.56), P(0.14, 0.56, 0.3), P(0.13, 0.5, 0.12), P(0.13, 0.5, 0.07)],
               [(0.105, 0.16), (0.06, 0.075), (0.035, 0.045), (0.036, 0.038), (0.03, 0.032)]),
    }
    for k, (path, dims) in LEGS.items():
        loft(f"ST_Leg{k}", path, dims, SEC_THIGH if k[0] == "B" else SEC_LEG, STONE, ref=V((0, -1, 0)))
        # gold hoof: angular wedge (slanted front), split toe
        f0 = path[-1]
        d = (path[-1] - path[-2]).normalized()
        base = f0 + d * 0.03
        for s in (-1, 1):
            blade(f"ST_Hoof{k}{s}", f0 + V((0, 0.01, 0.02)), base + d * 0.03 + V((s * 0.02, -0.05, 0)), 0.026, 0.022, GOLD,
                  flat=V((1, 0, 0)), belly=0.55, bevel=0.003)
    # antlers: faceted aether crystal - main beam + brow tine + 2 mid tines + top fork, gold burr at the base
    for s in (-1, 1):
        base = P(s * 0.05, -0.5, 1.45)
        beam = [base + q * 0.8 for q in (V(), V((s * 0.09, 0.02, 0.15)), V((s * 0.17, 0.06, 0.34)), V((s * 0.2, 0.12, 0.52)),
                                         V((s * 0.17, 0.18, 0.68)))]
        beam = [base + (b - base) for b in beam]
        prism_chain(f"ST_Beam{s}", beam, [0.03, 0.026, 0.022, 0.018, 0.014], AETHER)
        ring_band(f"ST_Burr{s}", base + V((0, 0, 0.03)), 0.035, 0.035, 0.014, 0.012, GOLD, n=6)
        tines = [(0.15, V((s * 0.02, -0.13, 0.08))), (0.42, V((s * 0.1, -0.08, 0.13))), (0.62, V((s * 0.02, -0.1, 0.15))),
                 (0.85, V((s * 0.1, 0.0, 0.12))), (0.95, V((-s * 0.06, 0.05, 0.12)))]
        for j, (f, d) in enumerate(tines):
            seg = f * (len(beam) - 1)
            i0 = min(int(seg), len(beam) - 2)
            p = beam[i0].lerp(beam[i0 + 1], seg - i0)
            d = d * 0.8
            prism_chain(f"ST_Tine{s}{j}", [p, p + d * 0.55, p + d], [0.016, 0.012, 0.009], AETHER, sides=4)
    # collar: two flat gold bands + a cut aether medallion with gold setting
    ring_band("ST_Collar", P(0, -0.44, 1.07), 0.112, 0.14, 0.02, 0.016, GOLD, n=10, tilt=math.radians(-38))
    gem("ST_Medal", P(0, -0.565, 1.02), 0.04, 0.03, AETHER, sides=6)
    ring_band("ST_MedalSet", P(0, -0.565, 1.02), 0.044, 0.044, 0.006, 0.01, GOLD, n=6)
    # carved filigree on the flank: two gold chevrons (reads as a sacred mark from the game camera)
    for s in (-1, 1):
        for j, (y0, z0) in enumerate(((-0.1, 0.92), (0.18, 0.92))):
            blade(f"ST_Mark{s}{j}", P(s * 0.158, y0, z0), P(s * 0.15, y0 + 0.12, z0 - 0.1), 0.012, 0.006, GOLD,
                  flat=V((s, 0, 0)))


def plinth_angular(x):
    """preview pedestal: octagonal, chamfered tiers (the game keeps the fountain's own plinth)"""
    O = V((x, 0, 0))
    sec = [(math.cos(i * math.tau / 8 + math.pi / 8), math.sin(i * math.tau / 8 + math.pi / 8)) for i in range(8)]
    loft("ST_Plinth", [O + V((0, 0, -0.62)), O + V((0, 0, -0.5)), O + V((0, 0, -0.45)), O + V((0, 0, -0.08)), O + V((0, 0, 0))],
         [(0.72, 0.72), (0.72, 0.72), (0.6, 0.6), (0.58, 0.58), (0.66, 0.66)], sec, PLINTH, ref=V((0, 1, 0)), bevel=0.01)


def build():
    plinth_angular(0.0)
    stag(0.0)
    sun = bpy.data.objects.new("SR_Sun", bpy.data.lights.new("SR_Sun", "SUN"))
    sun.data.energy = 3.4
    sun.rotation_euler = (math.radians(52), 0, math.radians(-35))
    COLL.objects.link(sun)
    fill = bpy.data.objects.new("SR_Fill", bpy.data.lights.new("SR_Fill", "AREA"))
    fill.data.energy = 120
    fill.data.size = 4
    fill.location = (2, -4, 2.5)
    fill.rotation_euler = (math.radians(60), 0, math.radians(25))
    COLL.objects.link(fill)
    scn.world = bpy.data.worlds.get("PV2_World") or scn.world
    cam = bpy.data.objects.new("SR_Cam", bpy.data.cameras.new("SR_Cam"))
    COLL.objects.link(cam)
    cam.location = (2.6, -3.6, 1.8)
    cam.rotation_euler = (V((0, -0.05, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1400, 1200
    tris = 0
    for ob in scn.objects:
        if ob.type == "MESH" and "Plinth" not in ob.name:
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    print("[STAG REFINED] objects", len([o for o in scn.objects if o.type == "MESH"]), "tris (stag)", tris)


build()
