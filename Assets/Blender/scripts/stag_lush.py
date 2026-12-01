"""
Aetherspire Online - fountain guardian STAG, LUSH STYLIZED version (user 2026-12-02, ref/no_2.png "Lush Stylized Tree
applied to props & statues"): carved pale stone with gold inlay, a CONTINUOUS flowing body (one skin mesh, not balls
stuck together), a ceremonial drape with natural folds and a gold hem, refined ornaments (gold 8-point star medallion
with an aether gem, gold-edged glowing collar), crystal antlers that glow, and living ivy with leaves + small white
flowers climbing the legs and the plinth (the "lush" part). Crisp edges stay where they belong: star, hem, hooves,
antler tips; everything organic is smooth.
Scene "StagLush" (stag on a preview plinth). Faces -Y, metres, origin = plinth top.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/stag_lush.py", encoding="utf-8").read())
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
# LUSH_LIB_ONLY = True before exec() (with `scn` set): load the lush helpers only (angel_lush.py)
if not globals().get("LUSH_LIB_ONLY"):
    scn = bpy.data.scenes.get("StagLush") or bpy.data.scenes.new("StagLush")
    bpy.context.window.scene = scn
    for _ob in list(scn.objects):
        bpy.data.objects.remove(_ob, do_unlink=True)
STATUE_LIB_ONLY = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "statue_v3.py"), encoding="utf-8").read())
COLL = scn.collection
V = Vector
rnd = random.Random(5)

PALE = mat("LushStone", (0.8, 0.78, 0.8), rough=0.5, noise_col=(0.7, 0.68, 0.72), noise_scale=8)
LEAF = mat("LushLeaf", (0.12, 0.36, 0.06), rough=0.6)
LEAF2 = mat("LushLeaf2", (0.25, 0.5, 0.1), rough=0.6)
VINE = mat("LushVine", (0.16, 0.22, 0.07), rough=0.8)
PETAL = mat("LushPetal", (0.92, 0.9, 0.84), rough=0.5)
POLLEN = mat("LushPollen", (0.95, 0.7, 0.15), rough=0.5)


def orient(ob, pos, along, normal):
    """object built in XY (leaf axis = +Y, face = +Z) -> placed at pos, axis along `along`, facing `normal`"""
    y = V(along).normalized()
    z = V(normal) - y * V(normal).dot(y)
    z = z.normalized() if z.length > 1e-4 else y.orthogonal().normalized()
    x = y.cross(z)
    ob.matrix_world = Matrix.Translation(pos) @ Matrix((x, y, z)).transposed().to_4x4()
    return ob


def flat_shape(name, pts2, material, thick=0.006, bevel=0.003):
    return curve_obj(name, [(x, y, 0) for x, y in pts2], material, bevel=bevel, closed=True, extrude=thick, fill=True, res=6)


def leaf(name, pos, along, normal, size, material):
    s = size
    pts = [(0, 0), (0.32 * s, 0.25 * s), (0.42 * s, 0.6 * s), (0.2 * s, 0.9 * s), (0, 1.1 * s), (-0.2 * s, 0.9 * s), (-0.42 * s, 0.6 * s),
           (-0.32 * s, 0.25 * s)]
    ob = flat_shape(name, pts, material, thick=0.004, bevel=0.002)
    for v in ob.data.vertices:  # cup the leaf along its midrib
        v.co.z += (v.co.x / (0.42 * s)) ** 2 * 0.12 * s
    return orient(ob, pos, along, normal)


def flower(name, pos, normal, size=0.035):
    n = V(normal).normalized()
    for i in range(5):
        a = i * math.tau / 5
        d = V((math.cos(a), math.sin(a), 0))
        ob = blob(f"{name}_P{i}", (0, 0, 0), (size * 0.32, size * 0.55, size * 0.12), PETAL, segs=10, rings=6)
        orient(ob, V((0, 0, 0)), V((0, 1, 0)), V((0, 0, 1)))
        M = Matrix.Rotation(a - math.pi / 2, 4, "Z") @ Matrix.Translation((0, size * 0.5, 0))
        z = n
        x = z.orthogonal().normalized()
        y = z.cross(x)
        B = Matrix((x, y, z)).transposed().to_4x4()
        ob.matrix_world = Matrix.Translation(pos) @ B @ M
    blob(f"{name}_C", pos + n * size * 0.08, (size * 0.22, size * 0.22, size * 0.15), POLLEN, segs=8, rings=6)


def vine(name, pts, leaf_every=0.06, flowers=(), size=0.07):
    curve_obj(name, pts, VINE, bevel=0.008, res=10)
    # walk the polyline, drop alternating leaves facing outward from the local centre
    acc, side = 0.0, 1
    for i in range(len(pts) - 1):
        a, b = V(pts[i]), V(pts[i + 1])
        seg = (b - a).length
        t = 0.0
        while acc + (seg - t) >= leaf_every:
            t += leaf_every - acc
            acc = 0.0
            p = a.lerp(b, t / seg)
            d = (b - a).normalized()
            out = d.cross(V((0, 0, 1)))
            out = out.normalized() if out.length > 1e-3 else V((1, 0, 0))
            dirn = (d * 0.4 + out * side + V((0, 0, 0.35))).normalized()
            k = len([o for o in scn.objects if o.name.startswith(name + "_L")])
            leaf(f"{name}_L{k}", p, dirn, (out * side + V((0, 0, 0.6))).normalized(), size * rnd.uniform(0.75, 1.15),
                 LEAF if k % 3 else LEAF2)
            side = -side
        acc += seg - t
    for j, (f, nrm) in enumerate(flowers):
        idx = f * (len(pts) - 1)
        i0 = min(int(idx), len(pts) - 2)
        flower(f"{name}_F{j}", V(pts[i0]).lerp(V(pts[i0 + 1]), idx - i0), nrm)


def helix(c0, c1, r, turns, n=28, phase=0.0):
    c0, c1 = V(c0), V(c1)
    pts = []
    for i in range(n):
        t = i / (n - 1)
        c = c0.lerp(c1, t)
        a = phase + turns * math.tau * t
        pts.append(c + V((math.cos(a) * r, math.sin(a) * r, 0)))
    return pts


def star(name, c, normal, r_out, r_in, material, thick=0.012, points=8):
    pts = []
    for i in range(points * 2):
        a = i * math.pi / points + math.pi / 2
        r = r_out if i % 2 == 0 else r_in
        pts.append((math.cos(a) * r, math.sin(a) * r))
    ob = curve_obj(name, [(x, y, 0) for x, y in pts], material, bevel=0.0015, closed=True, extrude=thick, fill=True, res=1)
    for v in ob.data.vertices:  # raised centre ridge: pyramid-faceted star like the ref
        d = math.hypot(v.co.x, v.co.y)
        v.co.z += max(0, (1 - d / r_out)) * r_out * 0.35 * (1 if v.co.z > 0 else 0)
    return orient(ob, V(c), V((0, 0, 1)) if abs(V(normal).z) < 0.9 else V((0, 1, 0)), normal)


def cut_gem(name, c, r, h, material, normal=V((0, -1, 0))):
    bm = bmesh.new()
    top, bot = bm.verts.new((0, 0, h)), bm.verts.new((0, 0, -h * 0.6))
    ring = [bm.verts.new((math.cos(i * math.tau / 8) * r, math.sin(i * math.tau / 8) * r, 0)) for i in range(8)]
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((ring[i], ring[j], top))
        bm.faces.new((ring[j], ring[i], bot))
    ob = finish(mesh_obj(name, bm), material, 0, smooth=False)
    z = V(normal).normalized()
    x = z.orthogonal().normalized()
    ob.matrix_world = Matrix.Translation(c) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()
    return ob


def drape(name, y0, y1, zc_of, R, drop, material, cols=26, rows=14):
    """ceremonial cloth over the back: arch over the spine, then hangs down both flanks with soft vertical folds,
    pointed (pennant) hem longest in the middle; returns the hem polylines for the gold trim"""
    bm = bmesh.new()
    th0 = math.radians(62)
    grid, hems = [], {-1: [], 1: []}
    for j in range(rows + 1):
        v = j / rows
        y = y0 + (y1 - y0) * v
        yn = 2 * v - 1
        L = drop * (0.62 + 0.38 * (1 - abs(yn)) ** 1.4)
        zc = zc_of(y)
        row = []
        for i in range(cols + 1):
            s = 2 * i / cols - 1
            th = s * (th0 + 1.0)
            sg = 1 if s >= 0 else -1
            if abs(th) <= th0:
                p = V((math.sin(th) * R, y, zc + math.cos(th) * R))
            else:
                d = (abs(th) - th0) / 1.0 * L
                fold = 0.018 * math.sin(y * 48 + sg) * (d / L)
                p = V((sg * (math.sin(th0) * R + 0.05 * (d / L) ** 1.5 + fold), y + 0.01 * math.sin(d * 30), zc + math.cos(th0) * R - d))
            row.append(bm.verts.new(p))
            if i in (0, cols):
                hems[1 if i == cols else -1].append(p)
        grid.append(row)
    for j in range(rows):
        for i in range(cols):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    ob = mesh_obj(name, bm)
    sol = ob.modifiers.new("Sol", "SOLIDIFY")
    sol.thickness = 0.014
    sol.offset = 1.0
    finish(ob, material, 1)
    return hems



def meta_body(name, joints, edges, material, res=0.012):
    """ONE continuous carved form: metaballs packed along every bone (radius interpolated), fused like clay,
    converted to a mesh. No skin-modifier fins at branch joints."""
    mb = bpy.data.metaballs.new(name + "_MB")
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    K = 1.28  # metaball radius -> visible radius (threshold 0.6, measured so the form matches the skeleton radii)
    for a, b in edges:
        (pa, ra), (pb, rb) = joints[a], joints[b]
        L = (pb - pa).length
        n = max(2, int(L / (min(ra, rb) * 0.45)) + 1)
        for i in range(n + 1):
            t = i / n
            el = mb.elements.new()
            el.co = pa.lerp(pb, t)
            el.radius = (ra + (rb - ra) * t) * K
    ob = bpy.data.objects.new(name + "_MBob", mb)
    COLL.objects.link(ob)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.object.convert(target="MESH")
    me_ob = bpy.context.view_layer.objects.active
    me_ob.name = name
    for o in [o for o in bpy.data.objects if o.type == "META" and o.name.startswith(name)]:
        bpy.data.objects.remove(o, do_unlink=True)
    return finish(me_ob, material, 0, smooth=True)

def build():
    plinth("SL_", 0.0)
    O = V((0, 0, 0))
    P = lambda x, y, z: O + V((x, y, z))
    # --- continuous body: one skin skeleton (torso, neck, head, legs) -> smooth carved stone
    J = {"tail": ((0, 0.66, 0.97), 0.04), "rump": ((0, 0.5, 0.9), 0.17), "back": ((0, 0.2, 0.88), 0.162),
         "withers": ((0, -0.14, 0.93), 0.175), "chest": ((0, -0.3, 0.86), 0.18), "sternum": ((0, -0.37, 0.72), 0.11),
         "neck1": ((0, -0.4, 1.07), 0.115), "neck2": ((0, -0.47, 1.24), 0.09), "head": ((0, -0.53, 1.37), 0.085),
         "muzzle": ((0, -0.67, 1.33), 0.055), "nose": ((0, -0.75, 1.3), 0.038),
         "shL": ((-0.1, -0.3, 0.8), 0.09), "elL": ((-0.12, -0.33, 0.6), 0.06), "knL": ((-0.12, -0.31, 0.36), 0.042),
         "ftL": ((-0.12, -0.31, 0.13), 0.036), "hfL": ((-0.12, -0.33, 0.05), 0.034),
         "shR": ((0.1, -0.3, 0.8), 0.09), "elR": ((0.12, -0.38, 0.6), 0.06), "knR": ((0.13, -0.49, 0.52), 0.042),
         "ftR": ((0.13, -0.55, 0.36), 0.036), "hfR": ((0.13, -0.57, 0.3), 0.034),
         "hpL": ((-0.09, 0.46, 0.86), 0.13), "thL": ((-0.12, 0.42, 0.72), 0.12), "stL": ((-0.13, 0.36, 0.56), 0.085),
         "hkL": ((-0.13, 0.55, 0.32), 0.045), "fbL": ((-0.13, 0.5, 0.12), 0.036), "hbL": ((-0.13, 0.5, 0.05), 0.034),
         "hpR": ((0.09, 0.46, 0.86), 0.13), "thR": ((0.12, 0.42, 0.72), 0.12), "stR": ((0.13, 0.36, 0.56), 0.085),
         "hkR": ((0.13, 0.55, 0.32), 0.045), "fbR": ((0.13, 0.5, 0.12), 0.036), "hbR": ((0.13, 0.5, 0.05), 0.034)}
    E = [("tail", "rump"), ("rump", "back"), ("back", "withers"), ("withers", "chest"), ("chest", "sternum"), ("withers", "neck1"),
         ("neck1", "neck2"), ("neck2", "head"), ("head", "muzzle"), ("muzzle", "nose"),
         ("chest", "shL"), ("shL", "elL"), ("elL", "knL"), ("knL", "ftL"), ("ftL", "hfL"),
         ("chest", "shR"), ("shR", "elR"), ("elR", "knR"), ("knR", "ftR"), ("ftR", "hfR"),
         ("rump", "hpL"), ("hpL", "thL"), ("thL", "stL"), ("stL", "hkL"), ("hkL", "fbL"), ("fbL", "hbL"),
         ("rump", "hpR"), ("hpR", "thR"), ("thR", "stR"), ("stR", "hkR"), ("hkR", "fbR"), ("fbR", "hbR")]
    names = list(J)
    idx = {n: i for i, n in enumerate(names)}
    meta_body("SL_Body", {n: (P(*J[n][0]), J[n][1]) for n in names}, E, PALE)
    # hooves: crisp gold
    for n in ("hfL", "hfR", "hbL", "hbR"):
        c = P(*J[n][0])
        blob(f"SL_Hoof{n}", c + V((0, -0.012, -0.01)), (0.042, 0.05, 0.034), GOLD, segs=8, rings=4)
    # ears: smooth leaf-shaped, crisp outline; eyes closed (carved lids like the ref face) -> thin gold line
    head = P(*J["head"][0])
    for s in (-1, 1):
        e = flat_shape(f"SL_Ear{s}", [(0, 0), (0.035, 0.05), (0.03, 0.11), (0, 0.15), (-0.03, 0.11), (-0.035, 0.05)], PALE, 0.012, 0.004)
        orient(e, head + V((s * 0.07, 0.03, 0.05)), V((s * 0.8, 0.25, 0.45)), V((0, -1, 0.2)))
        curve_obj(f"SL_Lid{s}", [head + V((s * 0.05, -0.07, 0.02)), head + V((s * 0.068, -0.055, 0.015)), head + V((s * 0.078, -0.035, 0.022))],
                  GOLD, bevel=0.004)
    # crystal antlers: flowing curved beams + tines (glowing aether), gold coronet at the base
    for s in (-1, 1):
        b0 = head + V((s * 0.04, 0.02, 0.035))  # rooted inside the skull (the smoothed head is smaller than its skin radius)
        beam = [b0 - V((0, 0, 0.03)), b0, b0 + V((s * 0.08, 0.04, 0.14)), b0 + V((s * 0.17, 0.08, 0.3)), b0 + V((s * 0.21, 0.16, 0.48)), b0 + V((s * 0.18, 0.24, 0.62))]
        curve_obj(f"SL_Antler{s}", beam, AETHER, bevel=0.024, taper=lambda t: 1.0 - 0.75 * t, res=8)
        for j, (f, d) in enumerate(((0.12, V((s * 0.02, -0.13, 0.09))), (0.42, V((s * 0.11, -0.07, 0.12))), (0.64, V((s * 0.02, -0.1, 0.13))),
                                    (0.86, V((s * 0.1, 0.02, 0.11))))):
            seg = f * (len(beam) - 1)
            i0 = min(int(seg), len(beam) - 2)
            p = beam[i0].lerp(beam[i0 + 1], seg - i0)
            curve_obj(f"SL_Tine{s}{j}", [p, p + d * 0.5 + V((0, 0, 0.02)), p + d], AETHER, bevel=0.016, taper=lambda t: 1 - 0.9 * t, res=6)
        curve_obj(f"SL_Coronet{s}", [b0 + V((math.cos(a) * 0.03, math.sin(a) * 0.03, -0.008)) for a in [i * math.tau / 8 for i in range(8)]],
                  GOLD, bevel=0.008, closed=True)
    # collar (glowing aether band, gold edges) + 8-point gold star medallion with a cut aether gem (ref emblem)
    n0, n1 = P(*J["neck1"][0]), P(*J["neck2"][0])
    ax = (n1 - n0).normalized()
    xa = ax.orthogonal().normalized()
    ya = ax.cross(xa)
    cc = n0 + ax * 0.02
    for off, r, mt, bv in ((0.0, 0.128, AETHER, 0.016), (-0.022, 0.13, GOLD, 0.007), (0.022, 0.126, GOLD, 0.007)):
        curve_obj(f"SL_Collar{off}", [cc + ax * off + (xa * math.cos(a) + ya * math.sin(a)) * r for a in [i * math.tau / 12 for i in range(12)]],
                  mt, bevel=bv, closed=True)
    sc = P(0, -0.53, 0.92)
    star("SL_Star", sc, V((0, -1, 0.15)), 0.075, 0.03, GOLD)
    cut_gem("SL_StarGem", sc + V((0, -0.022, 0.004)), 0.022, 0.03, AETHER)
    curve_obj("SL_StarChain", [cc + V((-0.07, -0.08, -0.02)), sc + V((-0.03, 0.0, 0.07)), sc + V((0, 0, 0.075)), sc + V((0.03, 0, 0.07)),
                               cc + V((0.07, -0.08, -0.02))], GOLD, bevel=0.005)
    # ceremonial drape over the back: natural folds + gold hem + gold star clasp
    zc = lambda y: 0.885 + 0.03 * max(0, -y) / 0.05
    hems = drape("SL_Drape", -0.05, 0.33, zc, 0.205, 0.3, PALE)  # ends before the rump bulge
    for s, pts in hems.items():
        curve_obj(f"SL_Hem{s}", [p + V((s * 0.006, 0, -0.004)) for p in pts], GOLD, bevel=0.009)
        star(f"SL_DrapeStar{s}", V((s * 0.2, 0.11, 0.78)), V((s, 0, 0)), 0.045, 0.018, GOLD, thick=0.008)
    # lush: ivy climbing the left foreleg + right hind leg, a trailing vine over the drape, flowers
    vine("SL_IvyFL", helix(P(-0.12, -0.32, 0.03), P(-0.12, -0.31, 0.62), 0.05, 1.6, phase=0.4),
         flowers=((0.35, V((-1, -0.6, 0.3))), (0.8, V((-0.6, -1, 0.4)))))
    vine("SL_IvyBR", helix(P(0.13, 0.5, 0.03), P(0.13, 0.4, 0.62), 0.055, 1.4, phase=2.0), flowers=((0.55, V((1, 0.3, 0.4))),))
    vine("SL_IvyBack", [P(0.19, -0.1, 0.74), P(0.21, 0.0, 0.86), P(0.16, 0.12, 1.02), P(0.05, 0.22, 1.08), P(-0.12, 0.3, 1.02),
                        P(-0.2, 0.36, 0.86)], leaf_every=0.07, flowers=((0.4, V((0.2, 0, 1))), (0.75, V((-0.4, 0.2, 1)))), size=0.06)
    vine("SL_IvyPlinth", [P(math.cos(a) * 0.64, math.sin(a) * 0.64, -0.02 - 0.18 * math.sin(a * 1.7) ** 2) for a in
                          [math.radians(200 + i * 9) for i in range(16)]], leaf_every=0.08, size=0.08,
         flowers=((0.3, V((-0.6, -1, 0.3))), (0.62, V((0.3, -1, 0.3)))))


def scene_setup():
    sun = bpy.data.objects.new("SLS_Sun", bpy.data.lights.new("SLS_Sun", "SUN"))
    sun.data.energy = 3.4
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    COLL.objects.link(sun)
    fill = bpy.data.objects.new("SLS_Fill", bpy.data.lights.new("SLS_Fill", "AREA"))
    fill.data.energy = 150
    fill.data.size = 4
    fill.location = (2, -4, 2.5)
    fill.rotation_euler = (math.radians(60), 0, math.radians(25))
    COLL.objects.link(fill)
    scn.world = bpy.data.worlds.get("PV2_World") or scn.world
    cam = bpy.data.objects.new("SLS_Cam", bpy.data.cameras.new("SLS_Cam"))
    COLL.objects.link(cam)
    cam.location = (2.2, -3.2, 1.7)
    cam.rotation_euler = (V((0, -0.05, 0.8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1400, 1300


if not globals().get("LUSH_LIB_ONLY"):
    build()
    scene_setup()
    tris = 0
    for ob in scn.objects:
        if ob.type == "MESH" and "Plinth" not in ob.name:
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    print("[STAG LUSH] objects", len([o for o in scn.objects if o.type == "MESH"]), "tris", tris)
