"""
Aetherspire Online - Floor 1 boss ANCIENT MOSSBACK BEETLE: SKILL EFFECTS + RANGE ZONES (Blender preview, same method as the weapon skills:
mesh shapes first (no flat paper cards), light = glowing lines that follow the shapes, every skill = wind-up -> beats -> big finisher -> leftovers).
Built on the animated rig of boss1_beetle_anims.py (scene "Boss1BeetleFinal", clips in beetle_clips.json); effects are keyed on the SAME timeline,
so playing a clip plays beetle + effect together.

Game numbers (Config.Bosses.Grovewarden.Skills, studs; 1 stud = 1/2.85 m in this scene, the 5-stud player reference stands on the dais):
  Antler Swipe  = RootSwipe   Length 15, Angle 100 (basic, no warning)         frame 111
  Spore Gust    = SporeBreath Length 48, Angle 90, Warning 2.0                 beats 161 / 171 / 181
  Antler Slam   = BloomBurst  Radius 20, Warning 2.0                           impact 236
  Charge Lines  = ThornLines  5 lines, Length 66, Width 7, Warning 2.4         lanes 296-308  (from < 60 % HP)
  Bloom Storm   = Overgrowth  arena wipe, SafeRadius 9 (arena radius 69), Warning 3.8   rain 392-438, pulse 448 (from < 30 % HP)
Range zones are measured from the MOUTH (0, MOUTH_Y); the model is bigger than the old 18-stud boss (~39 studs long) - see the chat note.

Run:  exec(open(r"<repo>/Assets/Blender/scripts/boss1_beetle_fx.py", encoding="utf-8").read(), {"ONLY": ["swipe", ...]})   (ONLY optional)
"""
import bpy, bmesh, math, random, os
from mathutils import Vector

scn = bpy.data.scenes["Boss1BeetleFinal"]
bpy.context.window.scene = scn
TAU, rad = math.tau, math.radians
STUD = 1.0 / 2.85
MOUTH_Y = -6.2
MOUTH = Vector((0, MOUTH_Y, 0))
Z0 = 0.05
R_SWIPE, A_SWIPE = 15 * STUD, 100
R_GUST, A_GUST = 48 * STUD, 90
R_SLAM = 20 * STUD
SLAM_C = Vector((0, MOUTH_Y - 3.4, 0))
LINE_L, LINE_W = 66 * STUD, 7 * STUD
LINE_ANG = [-44, -22, 0, 22, 44]
R_ARENA, R_SAFE = 69 * STUD, 9 * STUD
SAFE_AT = [Vector((-9.5, -8.5, 0)), Vector((10.5, -3.0, 0)), Vector((-4.5, 10.5, 0)), Vector((8.5, 13.0, 0))]
ONLY_ = globals().get("ONLY") or ["swipe", "gust", "slam", "charge", "storm", "ranges"]


# ------------------------------------------------------------------ helpers
def sm(x, a, b):
    t = max(0.0, min(1.0, (x - a) / float(b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lin(c):
    return ((c / 255.0) ** 2.2)


def hx(s, a=1.0):
    s = s.lstrip("#")
    return (lin(int(s[0:2], 16)), lin(int(s[2:4], 16)), lin(int(s[4:6], 16)), a)


def mat(name, col, emit=0.0, alpha=1.0, rough=0.75):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = hx(col)
    b.inputs["Roughness"].default_value = rough
    if emit > 0:
        b.inputs["Emission Color"].default_value = hx(col)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    m.diffuse_color = hx(col, alpha)
    return m


M = dict(bark=mat("FXb_bark", "#6a4528", rough=0.9), bark2=mat("FXb_bark2", "#3f2a18", rough=0.9),
         moss=mat("FXb_moss", "#5fc83c", 1.1), glow=mat("FXb_glow", "#7df04a", 1.5), pollen=mat("FXb_pollen", "#ffd45a", 1.6),
         pink=mat("FXb_pink", "#ff7ab8", 0.8), cream=mat("FXb_cream", "#ffe9c0", 0.7), lilac=mat("FXb_lilac", "#b98cff", 0.8),
         white=mat("FXb_white", "#ffffff", 2.4), gold=mat("FXb_gold", "#ffc83a", 1.8),
         red=mat("FXb_red", "#ff3b30", 0.8, 0.18), redline=mat("FXb_redline", "#ff4a3a", 2.0),
         dust=mat("FXb_dust", "#8f8057", 0.0, 0.55), floor=mat("FXb_floor", "#28371f", rough=1.0),
         orange=mat("FXb_orange", "#ffa23a", 2.0), green=mat("FXb_green", "#6cf06a", 2.0), mag=mat("FXb_mag", "#ff5ad8", 2.0),
         yellow=mat("FXb_yellow", "#ffe94a", 2.0), cyan=mat("FXb_cyan", "#5af0ff", 2.0), safe=mat("FXb_safe", "#ffffff", 0.7, 0.22))


def coll(name):
    c = bpy.data.collections.get(name)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        c = bpy.data.collections.new(name)
        scn.collection.children.link(c)
    return c


def finish(bm, name, mats, shade_flat=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    old = bpy.data.meshes.get(name)
    if old:
        old.name = name + "_old"
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if old:
        old.user_remap(me)
        bpy.data.meshes.remove(old)
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = not shade_flat
    return me


def obj(c, name, me, loc=(0, 0, 0), rot=(0, 0, 0), scl=(1, 1, 1)):
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, rot, scl
    return o


def kf(o, f, loc=None, rot=None, scl=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = rot
        o.keyframe_insert("rotation_euler", frame=f)
    if scl is not None:
        o.scale = scl
        o.keyframe_insert("scale", frame=f)


def life(o, f0, f1, fn, step=2):
    """hidden (scale 0) outside f0..f1; fn(f) -> (loc, rot, scl) inside"""
    loc, rot, _ = fn(f0)
    kf(o, f0 - 1, loc, rot, (0, 0, 0))
    f = f0
    while f < f1:
        l, r, s = fn(f)
        kf(o, f, l, r, s)
        f += step
    l, r, s = fn(f1)
    kf(o, f1, l, r, s)
    kf(o, f1 + 1, l, r, (0, 0, 0))


# ------------------------------------------------------------------ base meshes
def m_ico(name, mat_, sub=1):
    bm = bmesh.new()
    try:
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    except TypeError:
        bmesh.ops.create_icosphere(bm, subdivisions=sub, diameter=1.0)
    return finish(bm, name, [mat_])


def tube(bm, pts, r0, r1, sides, tip_from=0.7):
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        t = i / (n - 1)
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
        u = d.cross(a).normalized()
        v = d.cross(u).normalized()
        r = lerp(r0, r1, t ** 0.85)
        rings.append([bm.verts.new(p + (u * math.cos(TAU * k / sides) + v * math.sin(TAU * k / sides)) * r) for k in range(sides)])
    for i in range(n - 1):
        for k in range(sides):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]))
            f.material_index = 1 if (i + 0.5) / (n - 1) >= tip_from else 0
    return rings


def m_tine(name, big=False):
    """gnarled antler tine, 1 high, bends to +X, one side branch; the top third glows (material 1)"""
    bm = bmesh.new()
    main = [Vector((0.30 * t * t, 0, t)) for t in [i / 8 for i in range(9)]]
    r0 = 0.2
    tube(bm, main, r0, 0.005, 6)
    for (t0, dx, dz, ln) in ((0.38, 0.45, 0.5, 0.42), (0.62, -0.4, 0.45, 0.3)):
        i0 = int(t0 * 8)
        o = main[i0]
        br = [o + Vector((dx * s * s, 0.0, dz * s)) * ln * 2.0 for s in [j / 4 for j in range(5)]]
        tube(bm, br, 0.075, 0.004, 5, tip_from=0.55)
    for ring_i in range(1):
        pass
    me = finish(bm, name, [M["bark"], M["glow"]])
    return me


def m_arc_torus(name, half_deg, minor, mat_, seg=40, full=False):
    bm = bmesh.new()
    a0, a1 = (-math.pi, math.pi) if full else (-rad(half_deg), rad(half_deg))
    n = seg if not full else seg
    ring = []
    sides = 5
    cnt = n + (0 if full else 1)
    for i in range(cnt):
        a = a0 + (a1 - a0) * (i / n)
        c = Vector((math.sin(a), -math.cos(a), 0))
        ring.append([bm.verts.new(c + (c * math.cos(TAU * k / sides) + Vector((0, 0, math.sin(TAU * k / sides)))) * minor) for k in range(sides)])
    for i in range(cnt if full else cnt - 1):
        j = (i + 1) % cnt
        for k in range(sides):
            bm.faces.new((ring[i][k], ring[i][(k + 1) % sides], ring[j][(k + 1) % sides], ring[j][k]))
    return finish(bm, name, [mat_])


def m_crescent(name, mat_, wid, thick, span_deg=75, seg=22):
    """comet-shaped crescent, unit radius, lead end at local angle -span/2 (-X side), thick at the lead, tail at +X"""
    bm = bmesh.new()
    secs = []
    for i in range(seg + 1):
        u = i / seg
        a = rad(-span_deg / 2 + span_deg * u)
        c = Vector((math.sin(a), -math.cos(a), 0))
        w = wid * (1 - u) ** 0.8 * (0.35 + 0.65 * math.sin(math.pi * min(1, u * 6 + 0.1) * 0.5)) + 0.004
        h = thick * (1 - u) ** 0.6 + 0.003
        secs.append([bm.verts.new(c * (1 + w * 0.6)), bm.verts.new(c + Vector((0, 0, h))), bm.verts.new(c * (1 - w * 0.4)), bm.verts.new(c - Vector((0, 0, h)))])
    for i in range(seg):
        for k in range(4):
            bm.faces.new((secs[i][k], secs[i][(k + 1) % 4], secs[i + 1][(k + 1) % 4], secs[i + 1][k]))
    bm.faces.new(secs[0])
    return finish(bm, name, [mat_])


def m_streak(name, mat_):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.y *= 6.0
        v.co.x *= 0.05
        v.co.z *= 0.05
        if v.co.y < 0:
            v.co.x *= 0.2
            v.co.z *= 0.2
    return finish(bm, name, [mat_])


def band(name, pts, w, mat_, closed=False, z=Z0):
    bm = bmesh.new()
    n = len(pts)
    L, R = [], []
    for i in range(n):
        p = pts[i]
        a = pts[(i - 1) % n] if (closed or i > 0) else p
        b = pts[(i + 1) % n] if (closed or i < n - 1) else p
        d = (b - a)
        d.z = 0
        d = d.normalized()
        nx = Vector((-d.y, d.x, 0))
        L.append(bm.verts.new(Vector((p.x, p.y, z)) + nx * w / 2))
        R.append(bm.verts.new(Vector((p.x, p.y, z)) - nx * w / 2))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        bm.faces.new((L[i], L[j], R[j], R[i]))
    return finish(bm, name, [mat_])


def poly(name, pts, mat_, z=Z0):
    bm = bmesh.new()
    vs = [bm.verts.new(Vector((p.x, p.y, z))) for p in pts]
    bm.faces.new(vs)
    return finish(bm, name, [mat_])


def sector_pts(origin, R, half, seg=28, rot=0.0):
    pts = [Vector((origin.x, origin.y, 0))]
    for i in range(seg + 1):
        a = rad(-half) + rad(2 * half) * i / seg + rot
        pts.append(Vector((origin.x + R * math.sin(a), origin.y - R * math.cos(a), 0)))
    return pts


def circle_pts(c, R, seg=64):
    return [Vector((c.x + R * math.cos(TAU * i / seg), c.y + R * math.sin(TAU * i / seg), 0)) for i in range(seg)]


def rect_pts(origin, ang_deg, L, W):
    a = rad(ang_deg)
    d = Vector((math.sin(a), -math.cos(a), 0))
    n = Vector((-d.y, d.x, 0))
    return [origin + n * W / 2, origin + n * W / 2 + d * L, origin - n * W / 2 + d * L, origin - n * W / 2]


def text(c, name, s, loc, size, mat_, rotz=math.pi):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x = s, size, "CENTER"
    cu.materials.append(mat_)
    o = bpy.data.objects.new(name, cu)
    c.objects.link(o)
    o.location, o.rotation_euler = loc, (0, 0, rotz)
    return o


def petal_mesh(col):
    return m_ico("FXm_petal_" + col, M[col])


ME = {}


def base():
    ME["tine"] = m_tine("FXm_tine")
    ME["spore"] = m_ico("FXm_spore", M["glow"])
    ME["pollen"] = m_ico("FXm_pollen", M["pollen"])
    ME["dust"] = m_ico("FXm_dust", M["dust"])
    for c_ in ("pink", "cream", "lilac"):
        ME["petal_" + c_] = petal_mesh(c_)
    ME["gold"] = m_ico("FXm_goldb", M["gold"])
    ME["white"] = m_ico("FXm_whiteb", M["white"])
    ME["arc90"] = m_arc_torus("FXm_arc90", 45, 0.022, M["glow"])
    ME["arc90b"] = m_arc_torus("FXm_arc90b", 45, 0.016, M["pollen"])
    ME["ring"] = m_arc_torus("FXm_ring", 180, 0.022, M["glow"], full=True, seg=64)
    ME["ringw"] = m_arc_torus("FXm_ringw", 180, 0.022, M["white"], full=True, seg=64)
    ME["ringg"] = m_arc_torus("FXm_ringg", 180, 0.016, M["gold"], full=True, seg=64)
    ME["streak"] = m_streak("FXm_streak", M["glow"])
    ME["streakp"] = m_streak("FXm_streakp", M["pollen"])
    ME["blade"] = m_crescent("FXm_blade", M["glow"], 0.07, 0.035)
    ME["spine"] = m_crescent("FXm_spine", M["bark"], 0.10, 0.06)
    ME["floor"] = None


PETALS = ("petal_pink", "petal_cream", "petal_lilac")
PETAL_SCL = (0.34, 0.17, 0.05)


def jit(rng, a):
    return rng.uniform(-a, a)


# ------------------------------------------------------------------ 1. ANTLER SWIPE (basic) frames 100-126, hit 111
def fx_swipe():
    c = coll("FX_Swipe")
    rng = random.Random(11)
    piv = Vector((0, -2.6, 1.5))
    R = 4.9
    spine = obj(c, "SW_spine", ME["spine"])
    blade = obj(c, "SW_blade", ME["blade"])

    def phi(f):
        return lerp(rad(48), rad(-52), 1 - (1 - sm(f, 107, 114)) ** 2)

    def fn(f):
        g = sm(f, 106, 109) * (1 - sm(f, 117, 125))
        return (piv, (0, 0, phi(f)), (R * g, R * g, R * g))
    life(spine, 106, 125, fn, 1)
    life(blade, 106, 125, lambda f: (piv + Vector((0, 0, 0.12)), fn(f)[1], tuple(v * 1.02 for v in fn(f)[2])), 1)
    for i in range(12):                                   # leaf / petal chips thrown off the lead edge
        f0 = 108 + i * 0.5
        a0 = phi(f0) - rad(35)
        start = piv + Vector((math.sin(a0) * R, -math.cos(a0) * R, 0)) * 0.96
        out = Vector((math.sin(a0), -math.cos(a0), 0))
        side = Vector((-out.y, out.x, 0)) * rng.uniform(-1.6, 1.6)
        vel = out * rng.uniform(1.5, 3.2) + side
        spin = (rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(-6, 6))
        kind = ME[PETALS[i % 3]]
        o = obj(c, f"SW_chip{i}", kind)

        def pf(f, f0=f0, start=start, vel=vel, spin=spin):
            t = (f - f0) / 14.0
            s = (sm(t, 0, 0.15) * (1 - sm(t, 0.65, 1.0)))
            p = start + vel * t + Vector((0, 0, 1.6 * t - 2.4 * t * t))
            return (p, (spin[0] * t, spin[1] * t, spin[2] * t), tuple(v * s for v in PETAL_SCL))
        life(o, int(f0), int(f0) + 14, pf, 1)
    for i in range(6):                                    # pollen sparks along the lead edge
        f0 = 107 + i
        a0 = phi(f0) - rad(35)
        start = piv + Vector((math.sin(a0) * R, -math.cos(a0) * R, 0.1))
        o = obj(c, f"SW_sp{i}", ME["pollen"])

        def sf(f, f0=f0, start=start, i=i):
            t = (f - f0) / 12.0
            return (start + Vector((rng.uniform(-0.1, 0.1), -0.9 * t, 0.9 * t)), (0, 0, 0), (0.11 * (1 - sm(t, 0.2, 1.0)),) * 3)
        life(o, f0, f0 + 12, sf, 2)


# ------------------------------------------------------------------ 2. SPORE GUST (cone 90, L 48) frames 140-200, beats 161/171/181
def fx_gust():
    c = coll("FX_SporeGust")
    rng = random.Random(23)
    origin = Vector((0, 1.6, 4.7))
    beats = (161, 171, 181)
    for bi, fb in enumerate(beats):
        for kind, mesh in (("a", ME["arc90"]), ("b", ME["arc90b"])):
            o = obj(c, f"SG_wave{bi}{kind}", mesh)
            off = 0 if kind == "a" else 2

            def wf(f, fb=fb, off=off, kind=kind):
                t = (f - fb - off) / 17.0
                R = lerp(1.2, R_GUST, t ** 0.75)
                g = sm(t, 0, 0.08) * (1 - sm(t, 0.6, 1.0))
                return (Vector((0, MOUTH_Y, lerp(1.7, 0.45, t))), (0, 0, 0), (R, R, max(0.0001, R * 0.6 * g)) if g > 0 else (0, 0, 0))
            life(o, fb - 1 + off, fb + 18 + off, wf, 1)
        for j in range(15):                              # spore pods riding the cone
            th = rng.uniform(-rad(43), rad(43)) * (0.4 + 0.6 * rng.random() ** 0.5)
            dist = rng.uniform(5.5, R_GUST * 0.97)
            f0 = fb - 1 + rng.random() * 3
            dur = int(18 + dist * 0.5)
            ph = rng.uniform(0, TAU)
            r_ = rng.uniform(0.36, 0.65)
            o = obj(c, f"SG_pod{bi}_{j}", ME["spore"] if rng.random() < 0.7 else ME["pollen"])
            d = Vector((math.sin(th), -math.cos(th), 0))

            def pf(f, f0=f0, dur=dur, d=d, dist=dist, ph=ph, r_=r_):
                u = max(0.0, min(1.0, (f - f0) / dur))
                e = 1 - (1 - u) ** 1.6
                p = MOUTH * 0 + Vector((0, MOUTH_Y + 3.0, 0)) + d * (dist * e) + Vector((0, 0, lerp(4.6, 0.9, u ** 0.7) + 0.35 * math.sin(u * 7 + ph)))
                s = r_ * sm(u, 0, 0.12) * (1 - sm(u, 0.78, 1.0))
                return (p, (u * 3, u * 2, 0), (s, s, s))
            life(o, int(f0), int(f0) + dur, pf, 2)
        for j in range(8):                               # petals tumbling on the wind
            th = rng.uniform(-rad(40), rad(40))
            dist = rng.uniform(4, R_GUST * 0.85)
            f0 = fb + rng.random() * 4
            dur = int(24 + dist * 0.7)
            ph = rng.uniform(0, TAU)
            sp = (rng.uniform(-5, 5), rng.uniform(-5, 5), rng.uniform(-5, 5))
            o = obj(c, f"SG_pet{bi}_{j}", ME[PETALS[j % 3]])
            d = Vector((math.sin(th), -math.cos(th), 0))

            def qf(f, f0=f0, dur=dur, d=d, dist=dist, ph=ph, sp=sp):
                u = max(0.0, min(1.0, (f - f0) / dur))
                p = Vector((0, MOUTH_Y + 3.0, 0)) + d * (dist * (1 - (1 - u) ** 1.4)) + Vector((0, 0, lerp(4.4, 0.8, u) + 0.5 * math.sin(u * 9 + ph)))
                s = sm(u, 0, 0.1) * (1 - sm(u, 0.8, 1.0))
                return (p, (sp[0] * u, sp[1] * u, sp[2] * u), tuple(v * s * 1.1 for v in PETAL_SCL))
            life(o, int(f0), int(f0) + dur, qf, 2)
        for j in range(6):                               # light streaks that follow the flow lines (the cone's glow lines)
            th = lerp(-rad(36), rad(36), (j + rng.random() * 0.5) / 6.0)
            f0 = fb + rng.randint(0, 3)
            d = Vector((math.sin(th), -math.cos(th), 0))
            o = obj(c, f"SG_str{bi}_{j}", ME["streak"] if j % 2 == 0 else ME["streakp"])
            hz = rng.uniform(0.9, 1.9)
            zr = math.atan2(d.x, -d.y)

            def sf(f, f0=f0, d=d, zr=zr, hz=hz):
                u = (f - f0) / 15.0
                dd = lerp(2.0, R_GUST * 0.95, max(0, u) ** 0.8)
                s = sm(u, 0, 0.12) * (1 - sm(u, 0.6, 1.0))
                return (Vector((0, MOUTH_Y, hz)) + d * dd, (0, 0, zr + math.pi), (s * 2.2, s * 3.0, s * 2.2))
            life(o, f0, f0 + 16, sf, 1)


# ------------------------------------------------------------------ 3. ANTLER SLAM (circle r20) frames 214-270, impact 236
def flower(c, name, centre, f_open, f_close, rng, big=1.0, petals=6, pet_mat=0):
    parts = []
    ctr = obj(c, name + "_c", ME["gold"])

    def cf(f):
        g = sm(f, f_open, f_open + 6) * (1 - sm(f, f_close, f_close + 7))
        return (centre + Vector((0, 0, 0.35 * big)), (0, 0, 0), (0.18 * big * g,) * 3)
    life(ctr, f_open - 1, f_close + 8, cf, 2)
    for k in range(petals):
        a = TAU * k / petals + rng.uniform(-0.1, 0.1)
        o = obj(c, f"{name}_p{k}", ME[PETALS[(k + pet_mat) % 3]])

        def pf(f, a=a):
            g = sm(f, f_open, f_open + 9) * (1 - sm(f, f_close, f_close + 7))
            tilt = lerp(-1.25, -0.28, sm(f, f_open, f_open + 9))
            p = centre + Vector((math.cos(a), math.sin(a), 0)) * 0.30 * big + Vector((0, 0, 0.30 * big))
            return (p, (0, tilt, a), tuple(v * big * g * 1.25 for v in PETAL_SCL))
        life(o, f_open - 1, f_close + 8, pf, 2)
    return parts


def fx_slam():
    c = coll("FX_AntlerSlam")
    rng = random.Random(31)
    C = SLAM_C
    imp = 236
    for nm, mesh, delay, Rmax in (("a", ME["ring"], 0, R_SLAM), ("b", ME["ringg"], 2, R_SLAM * 0.8)):
        o = obj(c, "SL_wave" + nm, mesh)

        def wf(f, delay=delay, Rmax=Rmax):
            t = (f - imp - delay) / 11.0
            R = lerp(0.4, Rmax, 1 - (1 - max(0, min(1, t))) ** 2.2)
            g = sm(t, 0, 0.06) * (1 - sm(t, 0.55, 1.0))
            return (C + Vector((0, 0, 0.12)), (0, 0, 0), (R, R, R * 0.8 * g) if g > 0 else (0, 0, 0))
        life(o, imp - 1 + delay, imp + 12 + delay, wf, 1)
    o = obj(c, "SL_gather", ME["ringg"])                  # wind-up: a line ring closes in on the strike point

    def gf(f):
        t = (f - 224) / 12.0
        R = lerp(R_SLAM, 1.6, sm(t, 0, 1))
        g = sm(t, 0, 0.15) * (1 - sm(t, 0.9, 1.0))
        return (C + Vector((0, 0, 0.1)), (0, 0, 0), (R, R, R * 0.7 * g) if g > 0 else (0, 0, 0))
    life(o, 224, 236, gf, 1)
    for ri, (rr, cnt) in enumerate(((2.3, 7), (4.7, 11), (R_SLAM * 0.96, 16))):          # three rings of antler tines
        for k in range(cnt):
            a = TAU * (k + rng.uniform(-0.25, 0.25)) / cnt + ri * 0.3
            p = C + Vector((math.cos(a), math.sin(a), 0)) * rr
            hgt = rng.uniform(2.2, 3.5) * (1.0 + 0.1 * ri)
            thick = rng.uniform(1.4, 2.1)
            d0 = imp + ri * 2 + rng.randint(0, 2)
            hold = 250 + ri * 2 + rng.randint(0, 3)
            o = obj(c, f"SL_tine{ri}_{k}", ME["tine"])

            def tf(f, p=p, a=a, hgt=hgt, thick=thick, d0=d0, hold=hold):
                g = sm(f, d0, d0 + 4) * (1 + 0.16 * math.sin(math.pi * sm(f, d0, d0 + 6))) * (1 - sm(f, hold, hold + 8))
                return (p, (0, 0, a), (thick * g, thick * g, hgt * g))
            life(o, d0, hold + 9, tf, 2)
    for k in range(18):                                   # pollen lifts off the broken ground
        a = rng.uniform(0, TAU)
        rr = rng.uniform(1.0, R_SLAM)
        p = C + Vector((math.cos(a), math.sin(a), 0)) * rr
        f0 = imp + rng.randint(0, 5)
        o = obj(c, f"SL_sp{k}", ME["pollen"] if k % 2 else ME["spore"])

        def sf(f, p=p, f0=f0, k=k):
            t = (f - f0) / 26.0
            s = 0.2 * sm(t, 0, 0.1) * (1 - sm(t, 0.6, 1.0))
            return (p + Vector((0.5 * math.sin(t * 5 + k), 0.5 * math.cos(t * 4 + k), 0.4 + 4.0 * t)), (0, 0, 0), (s, s, s))
        life(o, f0, f0 + 26, sf, 2)
    n_fl = 12                                             # blooms open along the edge of the circle afterwards
    for k in range(n_fl):
        a = TAU * k / n_fl + 0.2
        flower(c, f"SL_fl{k}", C + Vector((math.cos(a), math.sin(a), 0)) * (R_SLAM * 0.98), 246 + (k % 3), 262 + (k % 2) * 2, rng, big=1.15)


# ------------------------------------------------------------------ 4. CHARGE LINES (5 x 66 x 7) frames 284-348
def fx_charge():
    c = coll("FX_ChargeLines")
    rng = random.Random(41)
    for li, ang in enumerate(LINE_ANG):
        a = rad(ang)
        d = Vector((math.sin(a), -math.cos(a), 0))
        nrm = Vector((-d.y, d.x, 0))
        start = 296 + abs(ang) // 22 * 2
        for side, off in (("L", LINE_W / 2), ("R", -LINE_W / 2)):          # glowing edge lines of the lane
            o = obj(c, f"CH_edge{li}{side}", ME["streak"])
            ln = 1.0

            def ef(f, d=d, nrm=nrm, off=off, start=start, a=a):
                t = (f - start) / 12.0
                g = sm(t, 0, 1) * (1 - sm(f, 322, 336))
                L = LINE_L * max(0.001, sm(t, 0, 1))
                return (MOUTH + nrm * off + d * (L / 2) + Vector((0, 0, 0.1)), (0, 0, a + math.pi), (2.4, L / 6.0, 3.0) if g > 0 else (0, 0, 0))
            life(o, start - 1, 337, ef, 2)
        nT = 12
        for k in range(nT):                                                 # briar / antler thorns erupt along the lane, outward
            s_ = (k + 0.5) / nT
            lateral = (LINE_W * 0.32) * (1 if k % 2 == 0 else -1) * rng.uniform(0.5, 1.0)
            p = MOUTH + d * (LINE_L * s_) + nrm * lateral
            hgt = rng.uniform(2.2, 3.4)
            d0 = start + int(10 * s_)
            hold = 318 + int(4 * s_)
            thick = rng.uniform(1.6, 2.2)
            o = obj(c, f"CH_th{li}_{k}", ME["tine"])

            def tf(f, p=p, a=a, hgt=hgt, d0=d0, hold=hold, thick=thick):
                g = sm(f, d0, d0 + 4) * (1 + 0.14 * math.sin(math.pi * sm(f, d0, d0 + 5))) * (1 - sm(f, hold, hold + 9))
                return (p, (0, 0, a - math.pi / 2), (thick * g, thick * g, hgt * g))
            life(o, d0, hold + 10, tf, 2)
    # dust + petals flung from the charging beetle (it runs 6 m forward during frames 296-314, skids to 7.2 by 322)
    def root_y(f):
        t = f - 284
        return -6.0 * sm(t, 12, 30) - 1.2 * sm(t, 30, 38)
    for k in range(16):
        f0 = 298 + k
        y = root_y(f0)
        o = obj(c, f"CH_dust{k}", ME["dust"])
        x0 = rng.uniform(-1.6, 1.6)

        def df(f, f0=f0, y=y, x0=x0, k=k):
            t = (f - f0) / 14.0
            r = 0.55 * (0.4 + 1.1 * sm(t, 0, 0.5)) * (1 - sm(t, 0.5, 1.0))
            return (Vector((x0, y + 0.4, 0.45 + 0.9 * t)), (0, 0, 0), (r, r, r * 0.8))
        life(o, f0, f0 + 14, df, 2)
    for k in range(14):
        f0 = 299 + k * 1.1
        y = root_y(f0)
        side = 1 if k % 2 == 0 else -1
        sp = (rng.uniform(-5, 5), rng.uniform(-5, 5), rng.uniform(-5, 5))
        o = obj(c, f"CH_pet{k}", ME[PETALS[k % 3]])

        def pf(f, f0=f0, y=y, side=side, sp=sp):
            t = (f - f0) / 16.0
            p = Vector((side * (1.2 + 3.0 * t), y, 0.6 + 2.6 * t - 3.2 * t * t))
            s = sm(t, 0, 0.1) * (1 - sm(t, 0.7, 1.0))
            return (p, (sp[0] * t, sp[1] * t, sp[2] * t), tuple(v * s for v in PETAL_SCL))
        life(o, int(f0), int(f0) + 16, pf, 2)


# ------------------------------------------------------------------ 5. BLOOM STORM (arena wipe, safe r9) frames 362-474
def fx_storm():
    c = coll("FX_BloomStorm")
    rng = random.Random(53)
    drops = 0
    tries = 0
    while drops < 90 and tries < 600:
        tries += 1
        r = R_ARENA * math.sqrt(rng.random()) * 0.97
        a = rng.uniform(0, TAU)
        p = Vector((r * math.cos(a), r * math.sin(a), 0))
        if any((p - s).length < R_SAFE + 0.9 for s in SAFE_AT):
            continue
        f0 = rng.randint(392, 436)
        fall = rng.randint(8, 11)
        rr = rng.uniform(0.55, 0.9)
        drops += 1
        o = obj(c, f"BS_drop{drops}", ME["spore"] if drops % 3 else ME["pollen"])
        st = obj(c, f"BS_trail{drops}", ME["streak"])
        burst = obj(c, f"BS_burst{drops}", ME["ringg"])

        def df(f, p=p, f0=f0, fall=fall, rr=rr):
            t = (f - f0) / float(fall)
            z = lerp(16.0, 0.3, min(1.0, max(0.0, t)) ** 1.8)
            s = rr * sm(t, 0, 0.1) * (1 - sm(t, 1.0, 1.35))
            return (p + Vector((0, 0, z)), (t * 2, t, 0), (s, s, s))
        life(o, f0, f0 + fall + 3, df, 1)

        def tf(f, p=p, f0=f0, fall=fall):
            t = (f - f0) / float(fall)
            z = lerp(16.0, 0.3, min(1.0, max(0.0, t)) ** 1.8)
            g = sm(t, 0, 0.1) * (1 - sm(t, 0.85, 1.0))
            return (p + Vector((0, 0, z + 1.1)), (math.pi / 2, 0, 0), (g * 0.8, 0.9 * g * min(3.5, 1 + z * 0.12), g * 0.8) if g > 0 else (0, 0, 0))
        life(st, f0, f0 + fall, tf, 1)

        def bf(f, p=p, f0=f0, fall=fall):
            t = (f - f0 - fall) / 7.0
            R = lerp(0.25, 2.1, t)
            g = sm(t, 0, 0.1) * (1 - sm(t, 0.4, 1.0))
            return (p + Vector((0, 0, 0.1)), (0, 0, 0), (R, R, R * g) if g > 0 else (0, 0, 0))
        life(burst, f0 + fall - 1, f0 + fall + 8, bf, 1)
    for si, sc in enumerate(SAFE_AT):                                       # the safe circles: giant flowers
        o = obj(c, f"BS_safering{si}", ME["ringw"])

        def rf(f, sc=sc):
            g = sm(f, 392, 402) * (1 - sm(f, 468, 475))
            pulse = 1 + 0.06 * math.sin(max(0, f - 402) * 0.35) + 0.18 * math.sin(math.pi * sm(f, 448, 458))
            R = R_SAFE * pulse
            return (sc + Vector((0, 0, 0.14)), (0, 0, 0), (R, R, R * 0.55 * g) if g > 0 else (0, 0, 0))
        life(o, 392, 475, rf, 2)
        fl_big = 3.6
        flower(c, f"BS_flower{si}", sc, 394 + si * 2, 466, rng, big=fl_big, petals=9, pet_mat=si)
        o = obj(c, f"BS_ripple{si}", ME["ringw"])               # impact: white wave out of the safe flower
        o2 = o

        def wf(f, sc=sc):
            t = (f - 448) / 10.0
            R = lerp(R_SAFE, R_SAFE * 1.6, t)
            g = sm(t, 0, 0.08) * (1 - sm(t, 0.35, 1.0))
            return (sc + Vector((0, 0, 0.16)), (0, 0, 0), (R, R, R * 0.5 * g) if g > 0 else (0, 0, 0))
        life(o2, 447, 459, wf, 1)
        for k in range(8):                                                  # petals fly up when it ends
            f0 = 448 + k % 3
            a = rng.uniform(0, TAU)
            sp = (rng.uniform(-4, 4), rng.uniform(-4, 4), rng.uniform(-4, 4))
            o3 = obj(c, f"BS_conf{si}_{k}", ME[PETALS[k % 3]])

            def cf(f, sc=sc, f0=f0, a=a, sp=sp):
                t = (f - f0) / 20.0
                p = sc + Vector((math.cos(a) * 3.0 * t, math.sin(a) * 3.0 * t, 1.2 + 5.5 * t - 4.5 * t * t))
                s = sm(t, 0, 0.1) * (1 - sm(t, 0.7, 1.0))
                return (p, (sp[0] * t, sp[1] * t, sp[2] * t), tuple(v * s * 1.4 for v in PETAL_SCL))
            life(o3, f0, f0 + 20, cf, 2)
    for nm, mesh, delay, off in (("a", ME["ring"], 0, 0.0), ("b", ME["ringg"], 3, 0.0)):   # arena-wide pulse from the landing point
        o = obj(c, "BS_pulse" + nm, mesh)

        def pf(f, delay=delay):
            t = (f - 448 - delay) / 13.0
            R = lerp(1.0, R_ARENA * 1.02, max(0, min(1, t)) ** 0.85)
            g = sm(t, 0, 0.05) * (1 - sm(t, 0.62, 1.0))
            return (Vector((0, MOUTH_Y + 1.0, 0.18)), (0, 0, 0), (R, R, R * 0.5 * g) if g > 0 else (0, 0, 0))
        life(o, 447 + delay, 462 + delay, pf, 1)
    for k in range(14):                                                    # landing dust
        a = TAU * k / 14
        o = obj(c, f"BS_dust{k}", ME["dust"])

        def df(f, a=a, k=k):
            t = (f - 446) / 16.0
            r = 0.9 * (0.5 + sm(t, 0, 0.4)) * (1 - sm(t, 0.45, 1.0))
            d = 1.5 + 6.5 * t
            return (Vector((math.cos(a) * d, MOUTH_Y + 1.0 + math.sin(a) * d, 0.6 + 0.8 * t)), (0, 0, 0), (r, r, r * 0.8))
        life(o, 446, 462, df, 2)


# ------------------------------------------------------------------ range zones + telegraphs + labels
def fx_ranges():
    call = coll("FX_Ranges")
    ctel = coll("FX_Telegraph")
    fl = bpy.data.objects.get("FX_Floor")
    if fl is None:
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, radius=R_ARENA + 3.0, segments=96)
        me = finish(bm, "FX_Floor_me", [M["floor"]])
        fl = obj(scn.collection, "FX_Floor", me, loc=(0, 0, -0.06))
    # static outlines (always visible when the "Ranges" toggle is on)
    zones = [("Swipe", sector_pts(MOUTH, R_SWIPE, A_SWIPE / 2), M["orange"], "Antler Swipe  15 studs  100 deg", Vector((-R_SWIPE * 0.9, MOUTH_Y - R_SWIPE * 0.55, 0))),
             ("Gust", sector_pts(MOUTH, R_GUST, A_GUST / 2), M["green"], "Spore Gust  48 studs  90 deg", Vector((R_GUST * 0.5, MOUTH_Y - R_GUST * 0.95, 0))),
             ("Slam", circle_pts(SLAM_C, R_SLAM), M["mag"], "Antler Slam  radius 20", Vector((-R_SLAM - 1.0, SLAM_C.y + 2.5, 0))),
             ("Arena", circle_pts(Vector((0, MOUTH_Y + 1.0, 0)), R_ARENA), M["cyan"], "Bloom Storm: arena radius 69 (old arena), safe circles radius 9", Vector((0, MOUTH_Y + 1.0 - R_ARENA - 1.2, 0)))]
    for nm, pts, mt, lab, lp in zones:
        obj(call, "RG_" + nm, band("RGm_" + nm, pts, 0.16, mt, closed=True))
        text(call, "RGt_" + nm, lab, Vector((lp.x, lp.y, 0.1)), 1.0, mt)
    for li, ang in enumerate(LINE_ANG):
        obj(call, f"RG_Line{li}", band(f"RGm_Line{li}", rect_pts(MOUTH, ang, LINE_L, LINE_W), 0.14, M["yellow"], closed=True))
    text(call, "RGt_Lines", "Charge Lines  5 x (66 x 7 studs)", Vector((LINE_L * 0.35, MOUTH_Y - LINE_L * 0.9, 0.1)), 1.0, M["yellow"])
    for si, sc in enumerate(SAFE_AT):
        obj(call, f"RG_Safe{si}", band(f"RGm_Safe{si}", circle_pts(sc, R_SAFE, 40), 0.14, M["white"], closed=True))
    # telegraph (red) zones, keyed with the clips; the Swipe has no warning in game: faint orange reach only
    def tele(name, fill_pts, line_pts, f0, f1, fl_f, line_mat=None, fill_mat=None):
        a = obj(ctel, "TG_" + name + "_fill", poly("TGm_" + name + "_f", fill_pts, fill_mat or M["red"], Z0 + 0.01))
        b = obj(ctel, "TG_" + name + "_line", band("TGm_" + name + "_l", line_pts, 0.2, line_mat or M["redline"], closed=True, z=Z0 + 0.02))
        for o in (a, b):
            kf(o, f0 - 1, scl=(0, 0, 0))
            kf(o, f0, scl=(1, 1, 1))
            for ff in fl_f:
                kf(o, ff, scl=(1, 1, 1))
                kf(o, ff + 1, scl=(1.03, 1.03, 1.0))
                kf(o, ff + 3, scl=(1, 1, 1))
            kf(o, f1, scl=(1, 1, 1))
            kf(o, f1 + 1, scl=(0, 0, 0))
    tele("Swipe", sector_pts(MOUTH, R_SWIPE, A_SWIPE / 2), sector_pts(MOUTH, R_SWIPE, A_SWIPE / 2), 100, 113, [111], M["orange"], M["safe"])
    tele("Gust", sector_pts(MOUTH, R_GUST, A_GUST / 2), sector_pts(MOUTH, R_GUST, A_GUST / 2), 140, 186, [161, 171, 181])
    tele("Slam", circle_pts(SLAM_C, R_SLAM), circle_pts(SLAM_C, R_SLAM), 214, 240, [236])
    for li, ang in enumerate(LINE_ANG):
        tele(f"Line{li}", rect_pts(MOUTH, ang, LINE_L, LINE_W), rect_pts(MOUTH, ang, LINE_L, LINE_W), 284, 312, [296])
    A0 = Vector((0, MOUTH_Y + 1.0, 0))
    tele("Arena", circle_pts(A0, R_ARENA), circle_pts(A0, R_ARENA), 362, 452, [448])
    for si, sc in enumerate(SAFE_AT):
        a = obj(ctel, f"TG_Safe{si}", poly(f"TGm_Safe{si}", circle_pts(sc, R_SAFE, 40), M["safe"], Z0 + 0.04))
        kf(a, 361, scl=(0, 0, 0))
        kf(a, 362, scl=(1, 1, 1))
        kf(a, 452, scl=(1, 1, 1))
        kf(a, 453, scl=(0, 0, 0))


def fx_cams():
    def cam(name, loc, tgt, lens):
        o = bpy.data.objects.get(name)
        if o is None:
            o = bpy.data.objects.new(name, bpy.data.cameras.new(name))
            scn.collection.objects.link(o)
        o.location = loc
        o.data.lens, o.data.clip_end = lens, 400
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam("FX_CamMid", (0, 26, 24), (0, -10, 0), 30)
    cam("FX_CamWide", (0, 40, 56), (0, 0, 0), 28)
    cam("FX_CamTop", (0, -8, 70), (0, -8, 0), 32)


# ------------------------------------------------------------------ run
fx_cams()
base()
for name, fn_ in (("swipe", fx_swipe), ("gust", fx_gust), ("slam", fx_slam), ("charge", fx_charge), ("storm", fx_storm), ("ranges", fx_ranges)):
    if name in ONLY_:
        fn_()
        print("built", name)
scn.frame_set(1)
