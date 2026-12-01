"""
Aetherspire Online - fountain statue: 3 STYLIZED KNIGHT STATUES (user 2026-12-01: "armour with depth, but not blocky").
Uses the smooth helpers of statue_v3.py. The armour is built like real plate harness - curved SHELLS with thickness,
overlapping lames and rolled edges - instead of boxes or plain blobs:
  breastplate with centre keel + pectoral swell, gorget rings, 3 faulds flaring over the hips, tassets (2 lames) over
  the thighs, pauldrons of 3 overlapping lames, couters / poleyns (cop + side fan), vambraces + rerebraces with flared
  cuffs, cuisses, greaves with calf swell + front ridge, sabatons of lames, armet helm with visor ridge + slits.
  K1 Sword Raised - the original concept: sword to the sky + kite shield (marble + gold)
  K2 Vigil        - sword planted point-down, both hands on the pommel, shield on the back, cape (weathered stone + gold)
  K3 Salute       - sword held upright before the face, cape in the wind (aged bronze + gold)
Faces -Y, origin = plinth top. Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/knight_statues.py", encoding="utf-8").read())
"""
import os, math
import bpy, bmesh
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
scn = bpy.data.scenes.get("KnightStatues") or bpy.data.scenes.new("KnightStatues")
bpy.context.window.scene = scn
for _ob in list(scn.objects):
    bpy.data.objects.remove(_ob, do_unlink=True)
STATUE_LIB_ONLY = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "statue_v3.py"), encoding="utf-8").read())
COLL = scn.collection
FRONT = Vector((0, -1, 0))


def seg_frame(a, b, front=FRONT):
    z = (Vector(b) - Vector(a)).normalized()
    y = Vector(front) - z * Vector(front).dot(z)
    if y.length < 1e-4:
        y = Vector((0, 0, 1)) - z * z.z
    y.normalize()
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(a)
    return m


def ring_loft(name, rings, material, subd=1, cap_ends=True):
    """rings = list of lists of Vectors (same count) -> smooth tube"""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for A, B in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    if cap_ends:
        bm.faces.new(list(reversed(vs[0])))
        bm.faces.new(vs[-1])
    return finish(mesh_obj(name, bm), material, subd)


def plate_tube(name, a, b, profile, material, ridge=0.0, calf=0.0, segs=20, front=FRONT):
    """limb plate along a->b; profile [(t, rx, ry)] ; ridge = keel on the front, calf = swell at the back"""
    M = seg_frame(a, b, front)
    L = (Vector(b) - Vector(a)).length
    rings = []
    profile = list(profile)
    (t0, rx0, ry0), (t1, rx1, ry1) = profile[0], profile[-1]
    profile = [profile[0], (t0 + 0.035, rx0 * 1.0, ry0 * 1.0)] + profile[1:-1] + [(t1 - 0.035, rx1, ry1), profile[-1]]
    for t, rx, ry in profile:
        ring = []
        for i in range(segs):
            ang = i * math.tau / segs
            c, s_ = math.cos(ang), math.sin(ang)
            yy = ry * s_
            if s_ > 0:  # front half (+local Y = front)
                yy += ridge * max(0, s_) ** 8
            else:
                yy -= calf * math.sin(math.pi * t) * (-s_) ** 2
            ring.append(M @ Vector((rx * c, yy, t * L)))
        rings.append(ring)
    return ring_loft(name, rings, material)


def rim(name, a, b, t, rx, ry, material, bevel=0.014, front=FRONT):
    M = seg_frame(a, b, front)
    L = (Vector(b) - Vector(a)).length
    pts = [M @ Vector((rx * math.cos(i * math.tau / 12), ry * math.sin(i * math.tau / 12), t * L)) for i in range(12)]
    return curve_obj(name, pts, material, bevel=bevel, closed=True)


def shell_cap(name, center, normal, rx, ry, depth, material, thick=0.018, up=Vector((0, 0, 1)), cut=0.15):
    """spherical-cap plate (dome) facing `normal`, with real thickness"""
    bm = bmesh.new()
    nu, nv = 18, 7
    rows = []
    for j in range(nv + 1):
        v = j / nv * (math.pi / 2 + cut)
        row = []
        for i in range(nu):
            u = i * math.tau / nu
            row.append(bm.verts.new((math.sin(v) * math.cos(u) * rx, math.sin(v) * math.sin(u) * ry, math.cos(v) * depth)))
        rows.append(row)
    for A, B in zip(rows, rows[1:]):
        for i in range(nu):
            bm.faces.new((A[i], A[(i + 1) % nu], B[(i + 1) % nu], B[i]))
    top = bm.verts.new((0, 0, depth))
    for i in range(nu):
        bm.faces.new((rows[0][(i + 1) % nu], rows[0][i], top)) if False else None
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.contextual_create(bm, geom=[v for v in bm.verts if (v.co - Vector((0, 0, depth))).length < 1e-4] or [])
    ob = mesh_obj(name, bm)
    sol = ob.modifiers.new("Sol", "SOLIDIFY")
    sol.thickness = thick
    z = Vector(normal).normalized()
    x = Vector(up).cross(z)
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    ob.matrix_world = Matrix.Translation(center) @ Matrix((x, y, z)).transposed().to_4x4()
    return finish(ob, material, 1)


def dome(name, center, normal, rx, ry, depth, material, up=Vector((0, 0, 1)), segs=22):
    """closed half-ellipsoid (cop / pauldron lame) - looks like a thick plate after subdivision"""
    ob = blob(name, (0, 0, 0), (rx, ry, depth), material, segs=segs, rings=12, squash=lambda z: 1.0 if z > -0.15 else 0.0001)
    z = Vector(normal).normalized()
    x = Vector(up).cross(z)
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    ob.matrix_world = Matrix.Translation(center) @ Matrix((x, y, z)).transposed().to_4x4()
    return ob


# ---------------------------------------------------------------- the knight
def knight(pre, x, P, mat_a, mat_t, helm="plume", cape=None, tabard=True):
    O = Vector((x, 0, 0))
    P = {k: O + Vector(v) for k, v in P.items()}
    # underbody (thin, mostly hidden): same skin approach as statue_v3
    J = [("pelvis", 0.15), ("waist", 0.14), ("chest", 0.2), ("neck", 0.07), ("headbase", 0.07),
         ("shR", 0.085), ("elR", 0.06), ("wrR", 0.048), ("shL", 0.085), ("elL", 0.06), ("wrL", 0.048),
         ("hipR", 0.1), ("knR", 0.07), ("anR", 0.05), ("toeR", 0.045), ("hipL", 0.1), ("knL", 0.07), ("anL", 0.05), ("toeL", 0.045)]
    idx = {n: i for i, (n, _) in enumerate(J)}
    bones = [("pelvis", "waist"), ("waist", "chest"), ("chest", "neck"), ("neck", "headbase"), ("chest", "shR"), ("shR", "elR"),
             ("elR", "wrR"), ("chest", "shL"), ("shL", "elL"), ("elL", "wrL"), ("pelvis", "hipR"), ("hipR", "knR"), ("knR", "anR"),
             ("anR", "toeR"), ("pelvis", "hipL"), ("hipL", "knL"), ("knL", "anL"), ("anL", "toeL")]
    skin_body(pre + "Under", [(P[n], r) for n, r in J], [(idx[a], idx[b]) for a, b in bones], mat_a, subd=1)
    ch, wa, pe = P["chest"], P["waist"], P["pelvis"]
    # ---- breastplate: oval shell, pectoral swell + centre keel, tapers to the waist
    rings = []
    zs = [(-0.32, 0.2, 0.15, 0.0), (-0.2, 0.235, 0.17, 0.02), (-0.05, 0.27, 0.19, 0.045), (0.08, 0.285, 0.2, 0.05),
          (0.18, 0.27, 0.185, 0.03), (0.25, 0.2, 0.15, 0.0)]
    for dz, rx, ry, pec in zs:
        ring = []
        for i in range(28):
            a = i * math.tau / 28
            c, s_ = math.cos(a), math.sin(a)
            y = ry * s_
            if s_ < 0:  # front (-Y): pectorals + keel
                y += -pec * (abs(c) ** 0.5) * (-s_) - 0.04 * (-s_) ** 14
            ring.append(ch + Vector((rx * c, y, dz)))
        rings.append(ring)
    ring_loft(pre + "Breastplate", rings, mat_a, cap_ends=False)
    rim(pre + "BreastRim", ch + Vector((0, 0, -0.33)), ch + Vector((0, 0, 0.3)), 0.0, 0.205, 0.152, mat_t)
    curve_obj(pre + "Plackart", [ch + Vector((-0.2, -0.13, -0.08)), ch + Vector((-0.1, -0.19, -0.16)), ch + Vector((0, -0.215, -0.24)),
                                 ch + Vector((0.1, -0.19, -0.16)), ch + Vector((0.2, -0.13, -0.08))], mat_t, bevel=0.013)
    # gorget rings
    for i, (z, r) in enumerate(((0.26, 0.17), (0.31, 0.13), (0.35, 0.1))):
        lathe(pre + f"Gorget{i}", [(r * 0.98, z - 0.03), (r, z), (r * 0.98, z + 0.03)], mat_a, segs=24, c=tuple(ch))
    # faulds: 3 lames flaring over the hips + belt
    for i in range(3):
        z0 = wa.z - pe.z - 0.06 - i * 0.065
        r0, r1 = 0.19 + i * 0.018, 0.21 + i * 0.02
        lathe(pre + f"Fauld{i}", [(r0, z0 + 0.04), (r1, z0), (r1 + 0.008, z0 - 0.045), (r0 + 0.005, z0 - 0.05)], mat_a, segs=28,
              c=(pe.x, pe.y, pe.z))
    curve_obj(pre + "Belt", [Vector((pe.x + math.cos(a) * 0.2, pe.y + math.sin(a) * 0.155, wa.z + 0.01)) for a in
                             [i * math.tau / 14 for i in range(14)]], mat_t, bevel=0.022, closed=True)
    blob(pre + "Buckle", Vector((pe.x, pe.y - 0.17, wa.z + 0.01)), (0.045, 0.02, 0.035), mat_t)
    # tabard / mail skirt under the tassets
    if tabard:
        lathe(pre + "Skirt", [(0.225, -0.03), (0.25, -0.1), (0.285, -0.2), (0.3, -0.25)], mat_a, waves=9, amp=0.1,
              c=(pe.x, pe.y, pe.z))
    # tassets: 2 curved plates x 2 lames hanging over each thigh
    for s, hip in ((1, "hipR"), (-1, "hipL")):
        for k in range(2):
            pts = []
            for j in range(4):
                v = j / 3
                row = []
                for i in range(6):
                    u = (i / 5 - 0.5)
                    ang = math.radians(-90 + s * 38 + u * 55)
                    r = 0.245 + 0.04 * v + k * 0.012
                    row.append(Vector((pe.x + math.cos(ang) * r, pe.y + math.sin(ang) * r * 0.85, pe.z - 0.04 - k * 0.08 - v * 0.1)))
                pts.append(row)
            bm = bmesh.new()
            vs = [[bm.verts.new(p) for p in row] for row in pts]
            for A, B in zip(vs, vs[1:]):
                for i in range(5):
                    bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
            ob = mesh_obj(f"{pre}Tasset{s}_{k}", bm)
            sol = ob.modifiers.new("Sol", "SOLIDIFY")
            sol.thickness = 0.022
            finish(ob, mat_a, 2)
            curve_obj(f"{pre}TassetRim{s}_{k}", [pts[-1][i] for i in range(6)], mat_t, bevel=0.012)
    # pauldrons: 3 overlapping lames + rolled rim
    for s, sh, el in ((1, "shR", "elR"), (-1, "shL", "elL")):
        p = P[sh]
        out = (Vector((s, 0, 0.9))).normalized()
        dome(f"{pre}Pauldron{s}", p + Vector((s * 0.03, 0, 0.05)), out, 0.195, 0.175, 0.055, mat_a, up=Vector((0, -1, 0)))
        dome(f"{pre}PauldronTrim{s}", p + Vector((s * 0.045, 0, 0.012)), out, 0.2, 0.18, 0.03, mat_t, up=Vector((0, -1, 0)))
        for k in range(3):
            c = p + Vector((s * (0.08 + k * 0.025), 0, -0.04 - k * 0.065))
            dome(f"{pre}PLame{s}_{k}", c, Vector((s, 0, 0.55 - k * 0.15)).normalized(), 0.165 - k * 0.012, 0.15 - k * 0.012, 0.035,
                 mat_a, up=Vector((0, -1, 0)))
    # arms: rerebrace, couter (cop + fan), vambrace with flared cuff, gauntlet
    for s, sh, el, wr in ((1, "shR", "elR", "wrR"), (-1, "shL", "elL", "wrL")):
        a, b, c = P[sh], P[el], P[wr]
        plate_tube(f"{pre}Rerebrace{s}", a.lerp(b, 0.35), b.lerp(a, 0.08), [(0, 0.085, 0.08), (0.5, 0.09, 0.085), (1, 0.08, 0.078)], mat_a)
        back = (b - a).normalized().cross((c - b).normalized())
        bend_out = ((b - a).normalized() - (c - b).normalized())
        bend_out = bend_out.normalized() if bend_out.length > 0.05 else Vector((0, 0.3, 0.0)) + Vector((s, 0, 0)) * 0.3
        dome(f"{pre}Couter{s}", b + bend_out * 0.05, bend_out, 0.075, 0.075, 0.06, mat_a)
        dome(f"{pre}CouterFan{s}", b + bend_out * 0.03 + Vector((s * 0.06, 0, 0)), Vector((s, 0, 0)), 0.07, 0.09, 0.025, mat_t)
        plate_tube(f"{pre}Vambrace{s}", b.lerp(c, 0.12), c, [(0, 0.07, 0.068), (0.6, 0.068, 0.066), (0.9, 0.074, 0.07), (1, 0.085, 0.08)],
                   mat_a, ridge=0.01)
        rim(f"{pre}CuffRim{s}", b.lerp(c, 0.12), c, 1.0, 0.085, 0.08, mat_t, bevel=0.012)
        hd = c + (c - b).normalized() * 0.07
        blob(f"{pre}Hand{s}", hd, (0.058, 0.045, 0.07), mat_a, squash=lambda z: 1.0 if z < 0.5 else 0.85)
        dirv = (c - b).normalized()
        side_v = dirv.cross(Vector((0, 0, 1)))
        side_v = side_v.normalized() if side_v.length > 0.1 else Vector((1, 0, 0))
        for j in range(3):  # finger lames wrapped over the knuckles
            q = hd + dirv * (0.015 + j * 0.025)
            curve_obj(f"{pre}Knuckle{s}_{j}", [q - side_v * 0.05 + Vector((0, -0.02, 0)), q + Vector((0, -0.05, 0)), q + side_v * 0.05 + Vector((0, -0.02, 0))],
                      mat_a, bevel=0.012)
    # legs: cuisse, poleyn (cop + side fan), greave (calf + ridge), sabatons
    for s, hip, kn, an, toe in ((1, "hipR", "knR", "anR", "toeR"), (-1, "hipL", "knL", "anL", "toeL")):
        h, k_, a, t = P[hip], P[kn], P[an], P[toe]
        plate_tube(f"{pre}Cuisse{s}", h.lerp(k_, 0.3), k_, [(0, 0.12, 0.115), (0.5, 0.115, 0.11), (1, 0.09, 0.09)], mat_a, ridge=0.012)
        fwd = (t - a)
        fwd = Vector((fwd.x, fwd.y, 0)).normalized()
        dome(f"{pre}Poleyn{s}", k_ + fwd * 0.06, fwd + Vector((0, 0, 0.1)), 0.085, 0.09, 0.06, mat_a)
        dome(f"{pre}PoleynFan{s}", k_ + Vector((s * 0.08, 0, 0)), Vector((s, 0, 0)), 0.06, 0.08, 0.025, mat_t)
        plate_tube(f"{pre}Greave{s}", k_, a, [(0, 0.09, 0.09), (0.35, 0.095, 0.1), (0.8, 0.072, 0.075), (1, 0.08, 0.08)], mat_a,
                   ridge=0.015, calf=0.03, front=fwd)
        for j in range(3):
            c = a.lerp(t, 0.15 + j * 0.3) + Vector((0, 0, 0.035 - j * 0.008))
            dome(f"{pre}Sabaton{s}_{j}", c, (fwd + Vector((0, 0, 1.6))).normalized(), 0.075, 0.07, 0.045, mat_a)
        dome(f"{pre}Toe{s}", t + fwd * 0.04 + Vector((0, 0, 0.025)), (fwd + Vector((0, 0, 0.5))).normalized(), 0.06, 0.06, 0.05, mat_a)
    # helm: armet - rounded skull, visor with a centre ridge and slits, rolled neck rim, crest
    head = P["headbase"] + Vector((0, 0, 0.15))
    blob(pre + "Helm", head, (0.132, 0.158, 0.195), mat_a, squash=lambda z: 1.0 if z > -0.4 else 0.92)
    curve_obj(pre + "HelmBrow", [head + Vector((-0.13, -0.07, 0.1)), head + Vector((0, -0.165, 0.11)), head + Vector((0.13, -0.07, 0.1))],
              mat_t, bevel=0.014)
    visor = [head + Vector((-0.13, -0.08, 0.06)), head + Vector((-0.07, -0.16, 0.05)), head + Vector((0, -0.19, 0.03)),
             head + Vector((0.07, -0.16, 0.05)), head + Vector((0.13, -0.08, 0.06))]
    curve_obj(pre + "VisorEdge", visor, mat_t, bevel=0.016)
    curve_obj(pre + "VisorSlit", [v + Vector((0, 0.006, -0.035)) for v in visor[1:4]], DARK, bevel=0.01)
    curve_obj(pre + "VisorRidge", [head + Vector((0, -0.19, 0.02)), head + Vector((0, -0.182, -0.08)), head + Vector((0, -0.14, -0.15))],
              mat_a, bevel=0.02)
    for i in range(4):  # breaths
        curve_obj(f"{pre}Breath{i}", [head + Vector((-0.06 + i * 0.04, -0.17, -0.06)), head + Vector((-0.06 + i * 0.04, -0.15, -0.11))],
                  DARK, bevel=0.006)
    rim(pre + "HelmRim", head + Vector((0, 0, -0.2)), head + Vector((0, 0, 0.2)), 0.12, 0.13, 0.14, mat_t, bevel=0.014)
    if helm == "plume":
        curve_obj(pre + "Crest", [head + Vector((0, -0.1, 0.17)), head + Vector((0, 0.04, 0.24)), head + Vector((0, 0.22, 0.18)),
                                  head + Vector((0, 0.34, 0.0)), head + Vector((0, 0.36, -0.2))], mat_t, bevel=0.05, taper=lambda t: 1 - 0.55 * t)
    elif helm == "comb":
        curve_obj(pre + "Comb", [head + Vector((0, -0.14, 0.12)), head + Vector((0, -0.02, 0.2)), head + Vector((0, 0.12, 0.17)),
                                 head + Vector((0, 0.18, 0.05))], mat_t, bevel=0.022)
    else:  # wings
        for s in (-1, 1):
            curve_obj(f"{pre}HelmWing{s}", [head + Vector((s * 0.14, 0.02, 0.06)), head + Vector((s * 0.24, 0.08, 0.18)),
                                            head + Vector((s * 0.26, 0.16, 0.32))], mat_t, bevel=0.03, taper=lambda t: 1 - 0.8 * t)
    if cape:
        cloth(pre + "Cape", ch + Vector((-0.24, 0.17, 0.2)), ch + Vector((0.24, 0.17, 0.2)), cape[0], mat_a, billow=0.08,
              wind=cape[1], flare=1.55)
    return head


def stand(dx=0.0):
    return {"pelvis": (0, 0, 1.0), "waist": (0, 0, 1.2), "chest": (0, 0.0, 1.45), "neck": (0, 0.0, 1.72), "headbase": (0, 0, 1.78),
            "hipR": (0.12, 0, 0.95), "knR": (0.13, 0.0, 0.52), "anR": (0.13, 0.02, 0.1), "toeR": (0.15, -0.16, 0.04),
            "hipL": (-0.12, 0, 0.95), "knL": (-0.14 - dx, -0.12, 0.53), "anL": (-0.15 - dx, -0.16, 0.1), "toeL": (-0.16 - dx, -0.34, 0.04)}


def build():
    # K1 Sword Raised (marble + gold)
    x1 = 0.0
    plinth("K1_", x1)
    P1 = stand(0.02)
    P1.update({"shR": (0.29, 0.0, 1.62), "elR": (0.38, 0.0, 1.92), "wrR": (0.33, -0.02, 2.2),
               "shL": (-0.29, 0.0, 1.62), "elL": (-0.4, -0.16, 1.38), "wrL": (-0.31, -0.38, 1.36)})
    knight("K1_", x1, P1, MARBLE, GOLD, helm="plume", cape=(1.5, (0.0, 0.0)))
    tip = sword("K1_", (x1 + 0.33, -0.04, 2.27), (0, -0.05, 1), 0.85, AETHER, GOLD)
    crystal("K1_", tip + Vector((0, 0, 0.35)))
    shield_kite("K1_", Vector((x1 - 0.34, -0.52, 1.32)), -10, 1.0, MARBLE, GOLD)
    # K2 Vigil (weathered stone + gold): sword point-down in front, hands on the pommel, shield on the back
    x2 = 3.0
    plinth("K2_", x2)
    P2 = stand(0.0)
    P2.update({"shR": (0.29, 0.0, 1.62), "elR": (0.3, -0.18, 1.33), "wrR": (0.07, -0.32, 1.28),
               "shL": (-0.29, 0.0, 1.62), "elL": (-0.3, -0.18, 1.33), "wrL": (-0.07, -0.32, 1.28)})
    knight("K2_", x2, P2, STONE, GOLD, helm="comb", cape=(1.6, (0.0, 0.0)))
    sword("K2_", (x2, -0.36, 1.25), (0, 0, -1), 1.05, STONE, GOLD)
    shield_kite("K2_", Vector((x2, 0.38, 1.3)), 180, 0.95, STONE, GOLD, curved=0.05)
    crystal("K2_", Vector((x2, -0.1, 2.45)))  # crystal hovers above the knight's head
    # K3 Salute (aged bronze + gold): sword held upright before the face, cape in the wind
    x3 = 6.0
    plinth("K3_", x3)
    P3 = stand(0.04)
    P3.update({"shR": (0.29, 0.0, 1.62), "elR": (0.36, -0.28, 1.4), "wrR": (0.12, -0.46, 1.56),
               "shL": (-0.29, 0.0, 1.62), "elL": (-0.36, -0.06, 1.33), "wrL": (-0.3, -0.18, 1.12)})
    knight("K3_", x3, P3, BRONZE, GOLD, helm="wings", cape=(1.45, (-0.5, 0.6)))
    tip = sword("K3_", (x3 + 0.1, -0.5, 1.6), (-0.05, -0.12, 1), 0.85, AETHER, GOLD)
    crystal("K3_", tip + Vector((0, 0, 0.32)))
    shield_round("K3_", Vector((x3 - 0.4, -0.12, 1.05)), -75, 0.33, BRONZE, GOLD)

    sun = bpy.data.objects.new("KS_Sun", bpy.data.lights.new("KS_Sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    COLL.objects.link(sun)
    fill = bpy.data.objects.new("KS_Fill", bpy.data.lights.new("KS_Fill", "AREA"))
    fill.data.energy = 300
    fill.data.size = 5
    fill.location = (3, -6, 3)
    fill.rotation_euler = (math.radians(70), 0, 0)
    COLL.objects.link(fill)
    scn.world = bpy.data.worlds.get("PV2_World") or scn.world
    cam = bpy.data.objects.new("KS_Cam", bpy.data.cameras.new("KS_Cam"))
    COLL.objects.link(cam)
    cam.location = (4.2, -4.6, 2.0)
    cam.rotation_euler = (Vector((3.0, 0, 1.25)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 40
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1800, 1000
    tris = 0
    for ob in scn.objects:
        if ob.type == "MESH":
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    print("[KNIGHTS] objects", len([o for o in scn.objects if o.type == "MESH"]), "tris", tris)


build()
