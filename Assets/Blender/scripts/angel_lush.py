"""
Aetherspire Online - fountain statue: GUARDIAN ANGEL, LUSH STYLIZED (user 2026-12-02: "turn the stag into the angel
from ref/no_2.png"). Pale carved stone + gold inlay, after the ref's main statue (own design, not a copy):
  * one continuous body (metaballs fused like clay): head, neck, shoulders, arms, torso
  * long hair: crown cap, two front locks, a long fall down the back with soft strands; serene closed eyes
  * flowing robe with deep natural folds flaring to the plinth, pointed front panel with gold border + star mark
  * bell sleeves, gold waist cord
  * both hands hold a gold 8-point star with an aether gem at the chest (glows in game)
  * great crescent wings (layered blade feathers with gold edges) rising high + one sweeping down
  * a sash ribbon spiralling round the figure, gold-edged
  * lush: ivy with leaves and small white flowers climbing the robe and the plinth
Scene "AngelLush". Faces -Y, metres, origin = plinth top.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/angel_lush.py", encoding="utf-8").read())
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
scn = bpy.data.scenes.get("AngelLush") or bpy.data.scenes.new("AngelLush")
bpy.context.window.scene = scn
for _ob in list(scn.objects):
    bpy.data.objects.remove(_ob, do_unlink=True)
LUSH_LIB_ONLY = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "stag_lush.py"), encoding="utf-8").read())
COLL = scn.collection
V = Vector
rnd = random.Random(9)
CARVE = mat("LushCarve", (0.55, 0.52, 0.56), rough=0.6)  # carved lines (closed eyes, brows)


def strip(name, pts, width, material, up_hint=V((0, 0, 1)), thick=0.012, twist=None):
    """ribbon / hair strand: flat strip along pts, width across `up_hint` (projected), solidified, smooth"""
    bm = bmesh.new()
    rows = []
    n = len(pts)
    for i, p in enumerate(pts):
        p = V(p)
        t = (V(pts[min(i + 1, n - 1)]) - V(pts[max(i - 1, 0)])).normalized()
        w = V(up_hint) - t * V(up_hint).dot(t)
        w = w.normalized() if w.length > 1e-4 else t.orthogonal().normalized()
        if twist:
            w = Matrix.Rotation(twist(i / (n - 1)), 3, t) @ w
        ww = width(i / (n - 1)) if callable(width) else width
        rows.append((bm.verts.new(p - w * ww / 2), bm.verts.new(p + w * ww / 2)))
    for (a1, a2), (b1, b2) in zip(rows, rows[1:]):
        bm.faces.new((a1, a2, b2, b1))
    edges = ([r[0].co.copy() for r in rows], [r[1].co.copy() for r in rows])  # copy before the bmesh is freed
    ob = mesh_obj(name, bm)
    s = ob.modifiers.new("Sol", "SOLIDIFY")
    s.thickness = thick
    s.offset = 0
    finish(ob, material, 1)
    return ob, edges


def smooth_curve(pts, n=40):
    """Catmull-Rom resample for flowing paths"""
    P = [V(p) for p in pts]
    out = []
    for k in range(n):
        u = k / (n - 1) * (len(P) - 1)
        i = min(int(u), len(P) - 2)
        t = u - i
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def crescent(name, root, side, H, W, Wd, tilt_back, material, rim=True, down=False):
    """great wing blade: a curved crescent feather in the wing plane (outward = side*X, up = Z), gold leading edge"""
    pts_c, pts_o, pts_i = [], [], []
    N = 18
    for k in range(N + 1):
        t = k / N
        u = W * math.sin(t * math.pi * 0.85) ** 0.9
        v = H * t
        pts_c.append((u, v))
    for k, (u, v) in enumerate(pts_c):
        t = k / N
        a = pts_c[max(k - 1, 0)]
        b = pts_c[min(k + 1, N)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = Wd * math.sin(math.pi * t) ** 0.7 * (1 - 0.35 * t)
        pts_o.append((u + nx * w, v + ny * w))
        pts_i.append((u - nx * w * 0.6, v - ny * w * 0.6))
    sgn_v = -1 if down else 1
    # filled blade as a quad strip between the outer and inner edge (robust for wide crescents), then thickened
    bm = bmesh.new()
    cup = lambda x: 0.06 * (x / max(0.01, W)) ** 2
    O_ = [bm.verts.new((x, y * sgn_v, cup(x))) for x, y in pts_o]
    I_ = [bm.verts.new((x, y * sgn_v, cup(x))) for x, y in pts_i]
    for k in range(N):
        bm.faces.new((O_[k], O_[k + 1], I_[k + 1], I_[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    ob = mesh_obj(name, bm)
    sol = ob.modifiers.new("Sol", "SOLIDIFY")
    sol.thickness = 0.035
    sol.offset = 0
    bv = ob.modifiers.new("Bev", "BEVEL")
    bv.width = 0.008
    bv.segments = 2
    bv.limit_method = "ANGLE"
    finish(ob, material, 0, smooth=True)
    R = Matrix.Rotation(math.radians(tilt_back), 4, "Z")
    B = Matrix(((side, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # (u, v, z) -> (side*X, Z, Y)
    ob.matrix_world = Matrix.Translation(root) @ (R if side > 0 else R.inverted()) @ B
    if rim:
        M = ob.matrix_world
        edge = [M @ V((x, y * sgn_v, 0.02 + 0.06 * (x / max(0.01, W)) ** 2)) for x, y in pts_o[1:-1]]
        curve_obj(name + "_Rim", edge, GOLD, bevel=0.012, res=4)
    return ob


def build():
    plinth("AL_", 0.0)
    P = lambda x, y, z: V((x, y, z))
    # --- body: one fused form
    J = {"pelvis": (P(0, 0.0, 1.0), 0.13), "waist": (P(0, 0.0, 1.14), 0.1), "chest": (P(0, 0.0, 1.3), 0.125),
         "bust": (P(0, -0.03, 1.32), 0.1), "neck": (P(0, -0.005, 1.48), 0.045), "head": (P(0, -0.005, 1.615), 0.082),
         "chin": (P(0, -0.04, 1.545), 0.05),
         "shL": (P(-0.15, 0.0, 1.42), 0.05), "elL": (P(-0.2, -0.06, 1.22), 0.04), "wrL": (P(-0.08, -0.2, 1.3), 0.032),
         "hdL": (P(-0.045, -0.235, 1.33), 0.032),
         "shR": (P(0.15, 0.0, 1.42), 0.05), "elR": (P(0.2, -0.06, 1.22), 0.04), "wrR": (P(0.08, -0.2, 1.3), 0.032),
         "hdR": (P(0.045, -0.235, 1.33), 0.032)}
    E = [("pelvis", "waist"), ("waist", "chest"), ("chest", "bust"), ("chest", "neck"), ("neck", "head"), ("head", "chin"),
         ("chest", "shL"), ("shL", "elL"), ("elL", "wrL"), ("wrL", "hdL"), ("chest", "shR"), ("shR", "elR"), ("elR", "wrR"), ("wrR", "hdR")]
    meta_body("AL_Body", J, E, PALE, res=0.008)
    head = J["head"][0]
    body = bpy.data.objects["AL_Body"]

    def on_face(x, z, lift=0.002):
        """project a point onto the face surface from the front (so features sit ON the skin, never float)"""
        hit, loc, nrm, _ = body.ray_cast(V((x, -0.5, z)), V((0, 1, 0)))
        return (loc + nrm * lift) if hit else V((x, -0.08, z))

    # serene face (ref): closed-eye arcs a little below the middle, soft brows, small nose ridge, tiny mouth
    ez = 1.598
    for s_ in (-1, 1):
        curve_obj(f"AL_Lid{s_}", [on_face(s_ * x, ez + dz) for x, dz in ((0.014, 0.002), (0.026, -0.003), (0.04, 0.001))], CARVE, bevel=0.0028)
        curve_obj(f"AL_Lash{s_}", [on_face(s_ * 0.04, ez + 0.001), on_face(s_ * 0.046, ez + 0.003)], CARVE, bevel=0.002)
        curve_obj(f"AL_Brow{s_}", [on_face(s_ * x, ez + dz, 0.0015) for x, dz in ((0.014, 0.014), (0.027, 0.018), (0.041, 0.014))], CARVE,
                  bevel=0.0016)
    nose = [on_face(0, ez - 0.006, 0.0), on_face(0, ez - 0.018, 0.003), on_face(0, ez - 0.027, 0.006)]
    curve_obj("AL_Nose", nose, PALE, bevel=0.006, taper=lambda t: 0.5 + 0.6 * t)
    curve_obj("AL_Mouth", [on_face(x, 1.552 + 0.002 * (1 - abs(x) / 0.012)) for x in (-0.012, 0.0, 0.012)], CARVE, bevel=0.0022)

    # hood (ref): soft carved cloth over the head, open at the face, peaks gently, drapes onto the shoulders
    ring_z = [(1.742, 0.012, 0.25), (1.735, 0.05, 0.3), (1.72, 0.088, 0.45), (1.695, 0.115, 0.66), (1.65, 0.132, 0.86), (1.6, 0.136, 0.9), (1.55, 0.132, 0.82),
              (1.5, 0.13, 0.62), (1.45, 0.15, 0.5), (1.4, 0.18, 0.52), (1.34, 0.215, 0.6), (1.29, 0.235, 0.66)]
    bm = bmesh.new()
    rows = []
    NA = 36
    for z, r, g in ring_z:
        row = []
        for k in range(NA + 1):
            th = g + (math.tau - 2 * g) * k / NA          # angle from the front (-Y), leaving the face opening
            fold = 0.006 * math.sin(th * 7) * max(0, (1.5 - z) / 0.2)
            rr = r + fold
            row.append(bm.verts.new((math.sin(th) * rr, 0.012 - math.cos(th) * rr * (0.95 if z > 1.5 else 1.0) + (0.02 if z > 1.7 else 0), z)))
        rows.append(row)
    for A, B in zip(rows, rows[1:]):
        for k in range(NA):
            bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    edge_l = [r[0].co.copy() for r in rows]
    edge_r = [r[-1].co.copy() for r in rows]
    hood = mesh_obj("AL_Hood", bm)
    sol = hood.modifiers.new("Sol", "SOLIDIFY")
    sol.thickness = 0.018
    sol.offset = 1.0
    finish(hood, PALE, 2)
    # gold hem framing the face opening (continuous over the top of the opening)
    curve_obj("AL_HoodRim", smooth_curve(list(reversed(edge_l)) + edge_r[1:], 40), GOLD, bevel=0.006, res=3)
    # hair: one smooth mass conforming to the skull, soft centre part and an arched hairline down to the temples,
    # carved strand lines sweeping from the part; + framing locks falling over the chest (flat, wavy strands)
    hc = head + V((0, 0.0, 0.0))
    NT, NP = 40, 14
    bmh = bmesh.new()
    grid = []
    for i in range(NT + 1):
        th = -math.pi + math.tau * i / NT                    # azimuth, 0 = front (-Y)
        front = math.cos(th)                                  # 1 at the front, -1 at the back
        phi0 = math.radians(-35 + 70 * max(0, front) ** 1.6)  # hairline: high on the forehead, low at temples / nape
        row = []
        for j in range(NP + 1):
            ph = phi0 + (math.radians(89) - phi0) * j / NP
            d = V((math.sin(th) * math.cos(ph), -math.cos(th) * math.cos(ph), math.sin(ph)))
            hit, loc, nrm, _ = body.ray_cast(hc + d * 0.3, -d)
            p = (loc if hit else hc + d * 0.08) + d * (0.007 + 0.006 * (j / NP))
            if abs(th) < 0.12:                                # centre part groove
                p -= d * 0.004 * (1 - abs(th) / 0.12)
            row.append(bmh.verts.new(p))
        grid.append(row)
    for i in range(NT):
        for j in range(NP):
            bmh.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.remove_doubles(bmh, verts=bmh.verts, dist=1e-4)
    hair = mesh_obj("AL_Hair", bmh)
    sh = hair.modifiers.new("Sol", "SOLIDIFY")
    sh.thickness = 0.006
    finish(hair, PALE, 1)
    for s_ in (-1, 1):
        for k in range(3):
            pts = []
            for j in range(9):
                t = j / 8
                th = s_ * (0.15 + t * (0.9 + 0.25 * k))
                ph = math.radians(80 - t * (55 + 8 * k))
                d = V((math.sin(th) * math.cos(ph), -math.cos(th) * math.cos(ph), math.sin(ph)))
                hit, loc, nrm, _ = hair.ray_cast(hc + d * 0.3, -d)
                if hit:
                    pts.append(loc + nrm * 0.0005)
            if len(pts) > 2:
                curve_obj(f"AL_HairLine{s_}{k}", pts, CARVE, bevel=0.0018)
    # hair: centre-parted fringe sweeping to the sides + two framing locks falling over the chest (flat, wavy strands)
    for s_ in (-1, 1):
        for k in range(3):
            x0 = 0.074 + k * 0.012
            path = smooth_curve([V((s_ * (x0 - 0.004), -0.03 + k * 0.012, 1.615)), V((s_ * (x0 + 0.012), -0.06 + k * 0.01, 1.5)),
                                 V((s_ * (x0 + 0.03), -0.1 + k * 0.01, 1.4)), V((s_ * (x0 + 0.02 + 0.012 * math.sin(k)), -0.12 + k * 0.01, 1.3)),
                                 V((s_ * (x0 + 0.035), -0.115 + k * 0.01, 1.2))], 20)
            strip(f"AL_Lock{s_}{k}", path, lambda t: (0.022 - 0.003 * k) * (0.55 + 0.45 * math.sin(math.pi * min(1, t * 1.6))) * (1 - 0.5 * t) + 0.004,
                  PALE, up_hint=V((1, -0.25, 0)), thick=0.012, twist=lambda t: 0.6 * math.sin(t * math.pi * 2.5))
    # robe: deep folds flaring to the plinth + bodice band + gold cord at the waist
    lathe("AL_Robe", [(0.42, 0.0), (0.405, 0.06), (0.34, 0.38), (0.24, 0.72), (0.16, 0.98), (0.115, 1.16)], PALE, segs=48, waves=11, amp=0.13)
    lathe("AL_Overskirt", [(0.3, 0.55), (0.25, 0.75), (0.17, 0.98), (0.125, 1.12)], PALE, segs=40, waves=8, amp=0.16)
    curve_obj("AL_Cord", [V((math.cos(a) * 0.118, math.sin(a) * 0.112, 1.125)) for a in [i * math.tau / 16 for i in range(16)]], GOLD,
              bevel=0.009, closed=True)
    for s in (-1, 1):
        curve_obj(f"AL_CordTail{s}", smooth_curve([V((s * 0.03, -0.11, 1.12)), V((s * 0.05, -0.15, 0.95)), V((s * 0.04, -0.2, 0.78))], 12), GOLD,
                  bevel=0.006)
    # pointed front panel with gold border + star mark (follows the robe front)
    rr = lambda z: 0.42 + (0.115 - 0.42) * (z / 1.16) ** 1.15
    panel = []
    for z, w in ((1.1, 0.07), (0.9, 0.09), (0.7, 0.11), (0.5, 0.12), (0.36, 0.1)):
        panel.append((z, w))
    left = [V((-w, -rr(z) * 1.05 - 0.02, z)) for z, w in panel]
    right = [V((w, -rr(z) * 1.05 - 0.02, z)) for z, w in panel]
    tip = V((0, -rr(0.2) * 1.05 - 0.02, 0.2))
    bm = bmesh.new()
    L = [bm.verts.new(p) for p in left]
    R = [bm.verts.new(p) for p in right]
    T = bm.verts.new(tip)
    for i in range(len(L) - 1):
        bm.faces.new((L[i], R[i], R[i + 1], L[i + 1]))
    bm.faces.new((L[-1], R[-1], T))
    pob = mesh_obj("AL_Panel", bm)
    sol = pob.modifiers.new("Sol", "SOLIDIFY")
    sol.thickness = 0.015
    finish(pob, PALE, 1)
    curve_obj("AL_PanelRim", left + [tip] + list(reversed(right)), GOLD, bevel=0.008, res=4)
    star("AL_PanelStar", V((0, -rr(0.42) * 1.05 - 0.04, 0.42)), V((0, -1, 0)), 0.06, 0.024, GOLD, thick=0.01)
    # bell sleeves
    for s in (-1, 1):
        sh, el, wr = J["shL" if s < 0 else "shR"][0], J["elL" if s < 0 else "elR"][0], J["wrL" if s < 0 else "wrR"][0]
        curve_obj(f"AL_Sleeve{s}", smooth_curve([sh + V((s * 0.01, 0, 0.01)), el, wr.lerp(el, 0.25)], 16), PALE, bevel=0.05,
                  taper=lambda t: 0.9 + 1.1 * t ** 2.2, res=10)
        curve_obj(f"AL_SleeveRim{s}", [wr.lerp(el, 0.25) + (V((math.cos(a), 0, math.sin(a))) * 0.1) for a in [i * math.tau / 14 for i in range(14)]],
                  GOLD, bevel=0.006, closed=True)
    # the star held at the chest (glows in game) + aether gem
    sc = V((0, -0.3, 1.38))
    star("AL_Star", sc, V((0, -1, 0.1)), 0.12, 0.045, GOLD, thick=0.02)
    cut_gem("AL_StarGem", sc + V((0, -0.035, 0.0)), 0.03, 0.04, AETHER)
    # great crescent wings (3 blades up, 1 sweeping down) + soft covert feathers at the root
    for s in (-1, 1):
        root = V((s * 0.08, 0.14, 1.38))
        # broad crescent slabs like the ref (wide blades, not ribbons), layered back to front
        crescent(f"AL_WingA{s}", root, s, 1.25, 0.55, 0.36, 16, PALE)
        crescent(f"AL_WingB{s}", root + V((0, 0.05, -0.06)), s, 0.98, 0.5, 0.3, 26, PALE)
        crescent(f"AL_WingC{s}", root + V((0, 0.1, -0.12)), s, 0.7, 0.42, 0.24, 36, PALE)
        crescent(f"AL_WingD{s}", root + V((0, 0.12, -0.16)), s, 1.0, 0.42, 0.22, 30, PALE, down=True)
        for k in range(6):  # coverts: small leaf feathers layered over the blade roots
            a = math.radians(-30 + k * 22)
            p = root + V((s * (0.08 + 0.05 * math.cos(a)), 0.05 + 0.012 * k, 0.05 * math.sin(a) + 0.02))
            f = flat_shape(f"AL_Covert{s}{k}", [(0, 0), (0.035, 0.08), (0.02, 0.17), (0, 0.2), (-0.02, 0.17), (-0.035, 0.08)], PALE, 0.012, 0.004)
            orient(f, p, V((s * math.cos(a), 0.2, math.sin(a) + 0.3)), V((0, 1, 0.1)))
    # sash ribbon spiralling round the figure, gold edged
    path = smooth_curve([V((-0.16, 0.06, 1.42)), V((-0.27, 0.0, 1.18)), V((-0.33, -0.2, 0.92)), V((-0.12, -0.38, 0.7)), V((0.22, -0.42, 0.56)),
                         V((0.48, -0.22, 0.4)), V((0.6, 0.1, 0.22)), V((0.52, 0.36, 0.06)), V((0.34, 0.5, 0.02))], 48)
    _, sash_edges = strip("AL_Sash", path, lambda t: 0.08 + 0.05 * math.sin(math.pi * t), PALE, up_hint=V((0, 0, 1)), thick=0.012,
                    twist=lambda t: 0.6 * math.sin(t * math.pi * 1.5))
    for e in (0, 1):
        curve_obj(f"AL_SashRim{e}", sash_edges[e][::2], GOLD, bevel=0.005, res=3)
    # lush ivy: up the robe on the left, over the right shoulder, round the plinth; white flowers
    vine("AL_IvyRobe", smooth_curve([V((-0.4, -0.12, 0.02)), V((-0.36, -0.2, 0.3)), V((-0.27, -0.16, 0.6)), V((-0.2, -0.13, 0.85)),
                                     V((-0.14, -0.13, 1.05))], 20), leaf_every=0.06, size=0.065,
         flowers=((0.25, V((-1, -0.7, 0.2))), (0.6, V((-0.7, -1, 0.3))), (0.9, V((-0.4, -1, 0.5)))))
    vine("AL_IvyShoulder", smooth_curve([V((0.24, 0.1, 1.0)), V((0.22, 0.04, 1.25)), V((0.16, 0.02, 1.44)), V((0.06, 0.06, 1.5))], 14),
         leaf_every=0.055, size=0.055, flowers=((0.7, V((0.5, -0.5, 0.8))),))
    vine("AL_IvyPlinth", [V((math.cos(a) * 0.64, math.sin(a) * 0.64, -0.02 - 0.2 * math.sin(a * 1.7) ** 2)) for a in
                          [math.radians(190 + i * 10) for i in range(17)]], leaf_every=0.08, size=0.08,
         flowers=((0.3, V((-0.6, -1, 0.3))), (0.65, V((0.3, -1, 0.3)))))


def scene_setup():
    sun = bpy.data.objects.new("ALS_Sun", bpy.data.lights.new("ALS_Sun", "SUN"))
    sun.data.energy = 3.4
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    COLL.objects.link(sun)
    fill = bpy.data.objects.new("ALS_Fill", bpy.data.lights.new("ALS_Fill", "AREA"))
    fill.data.energy = 160
    fill.data.size = 4
    fill.location = (2, -4, 2.5)
    fill.rotation_euler = (math.radians(60), 0, math.radians(25))
    COLL.objects.link(fill)
    scn.world = bpy.data.worlds.get("PV2_World") or scn.world
    cam = bpy.data.objects.new("ALS_Cam", bpy.data.cameras.new("ALS_Cam"))
    COLL.objects.link(cam)
    cam.location = (2.0, -4.6, 1.9)
    cam.rotation_euler = (V((0, 0, 1.15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 45
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1300, 1500


build()
scene_setup()
tris = 0
for ob in scn.objects:
    if ob.type == "MESH" and "Plinth" not in ob.name:
        ob.data.calc_loop_triangles()
        tris += len(ob.data.loop_triangles)
print("[ANGEL LUSH] objects", len([o for o in scn.objects if o.type == "MESH"]), "tris", tris)
