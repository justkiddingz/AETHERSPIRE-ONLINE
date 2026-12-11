"""
Aetherspire Online - Floor 4 boss, THREE "glacier titan" concepts from the user's detailed brief (2026-12-11):
  1 silhouette: humanoid giant but NOT a human / armoured knight; 2.5-3x the player; very wide shoulders, thick heavy torso, arms a bit
    long with big 4-finger hands and ice claws, legs a bit short but very thick, back hunched forward like a beast about to charge.
  2 head: much smaller than the shoulders, a jutting rock brow, no human nose, blue-white eyes deep in the sockets, a horizontal mouth
    slit with cold light, 2-3 big crystals GROWING from the back of the skull; it should look like something asleep for a thousand years.
  3 torso + core (the main feature): thick wide chest with layered ice plates following the body; a HEXAGONAL energy crystal embedded in
    the middle of the chest (inside the body, not floating, not a round hole with a crystal in it); cracks run out from it over the body
    with blue light inside; belly and waist = thick natural layers of ice-rock.
  4 arms: slightly uneven - the RIGHT arm is extra big (main weapon), the LEFT has crystals out of the elbow and forearm; 4 thick fingers
    with clear knuckles; claws = ice crystals grown from the flesh; muscle masses that flow together, never stacked cylinders.
  5 legs: short very thick thighs, armoured knee bulge, big shins with an ice ridge, wide flat feet with 3 thick toes; tons of weight.
  6 colours: Deep Glacier Blue body, Translucent Ice plates / crystals, Frost White plate edges + frozen parts, Glowing Cyan eyes / core /
    cracks. Not bright blue everywhere: keep dark vs light contrast.
The body is a METABALL sculpture (muscles blend), decimated to the game's faceted low-poly look; plates, crystals, claws, core and cracks
are added on top. Front = -Y, metres (x 2.85 = studs); the player figure beside each is ~1.9 m.
  A  GLACIER TITAN   - the brief as written: hunched charger, huge right fist, 2 back-swept skull crystals, hex core
  B  RIME HULK       - deeper hunch, gorilla-long arms on the knuckles, 3-crystal crown, ridge plates down the back, bigger crack web
  C  FROST SENTINEL  - more upright and monolithic, strata bands on belly + waist, right arm grown into an ice maul-fist, mane of crystals
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss4_brute_concepts.py", encoding="utf-8").read(), {})
Scene "Boss4Brutes"; renders Boss4Rework/Brute_<A|B|C>.png (front 3/4) + Brute_<tag>_side.png
"""
import bpy, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B4C_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau
SCN = "Boss4Brutes"

PAL.update({"g_body": hexc("21416A"), "g_bodyD": hexc("13283F"), "g_bodyL": hexc("335C88"), "g_ice": hexc("8FCDE8"), "g_iceL": hexc("C6ECF8"),
            "g_frost": hexc("EEF6FA"), "g_cyan": hexc("55F0FF"), "g_cyanW": hexc("D6FFFF"), "g_socket": hexc("0C1A2B")})
GLOW.update({"g_cyan", "g_cyanW"})
K = 1.754            # metaball radius that gives a visible radius of 1 (threshold 0.6)


# ---------------------------------------------------------------- metaball sculpting
def ell(c, a, b, cz, rot=None, k=2.0):
    """ellipsoid with visible semi-axes a, b, cz (metres)"""
    e = {"t": "ELLIPSOID", "co": V(c), "r": K, "s": (a, b, cz), "k": k}
    if rot is not None:
        e["q"] = rot
    return e


def cap(a, b, rad, k=2.0):
    """capsule from a to b with visible radius rad"""
    a, b = V(a), V(b)
    d = b - a
    return {"t": "CAPSULE", "co": (a + b) / 2, "r": rad * K, "s": (d.length / 2, 1, 1), "k": k,
            "q": V((1, 0, 0)).rotation_difference(d.normalized())}


def muscle(a, b, r0, r1, bulge=1.25, k=2.0):
    """a limb as flowing masses: a capsule core + a bulge ellipsoid near the root (bicep / thigh) + a taper toward the end"""
    a, b = V(a), V(b)
    d = (b - a)
    q = V((0, 0, 1)).rotation_difference(d.normalized())
    out = [cap(a, b, (r0 + r1) * 0.42, k)]
    out.append(ell(a.lerp(b, 0.35), r0 * bulge * 0.85, r0 * bulge * 0.8, d.length * 0.32, rot=q, k=k))
    out.append(ell(a.lerp(b, 0.75), r1 * 0.95, r1 * 0.9, d.length * 0.26, rot=q, k=k))
    return out


def meta_mesh(scn, name, elems, col, res=0.06, ratio=0.16, x=0.0):
    mb = bpy.data.metaballs.new(name + "MB")
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    for e in elems:
        el = mb.elements.new(type=e["t"])
        el.co = e["co"]
        el.radius = e["r"]
        el.size_x, el.size_y, el.size_z = e["s"]
        if "q" in e:
            el.rotation = e["q"]
        el.stiffness = e.get("k", 2.0)
    mo = bpy.data.objects.new(name + "MBO", mb)
    scn.collection.objects.link(mo)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(mo)
    bpy.data.metaballs.remove(mb)
    ob = bpy.data.objects.new(name, me)
    scn.collection.objects.link(ob)
    dec = ob.modifiers.new("dec", "DECIMATE")
    dec.ratio = ratio
    bpy.context.view_layer.update()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    ob.data = me2
    bpy.data.meshes.remove(me)
    for p in me2.polygons:
        p.use_smooth = False
    me2.materials.append(material(col))
    ob.location.x = x
    return ob


# ---------------------------------------------------------------- add-on pieces (Acc)
def hexcore(acc, c, r, depth, n_vec=V((0, -1, 0)), tilt=0.0):
    """a HEXAGONAL energy crystal set INTO the chest: a dark socket of flesh ridges grips its rim, only the faceted front shows"""
    c, n_vec = V(c), V(n_vec).normalized()
    up = V((0, 0, 1))
    sx = up.cross(n_vec).normalized()
    sz = n_vec.cross(sx).normalized()
    ring_pts = lambda rr, off: [c + n_vec * off + (sx * math.cos(i * TAU / 6 + tilt) + sz * math.sin(i * TAU / 6 + tilt)) * rr for i in range(6)]
    plate(acc, "g_socket", ring_pts(r * 1.3, -depth * 0.3), depth * 0.5)                    # dark socket behind
    back, front = ring_pts(r, -depth), ring_pts(r * 0.92, depth * 0.35)
    tip = c + n_vec * depth * 0.75
    vs0 = len(acc.acc.setdefault("g_cyan", ([], []))[0])
    verts, faces = acc.acc["g_cyan"]
    verts += back + front + [tip]
    for i in range(6):
        j = (i + 1) % 6
        faces.append([vs0 + i, vs0 + j, vs0 + 6 + j, vs0 + 6 + i])
        faces.append([vs0 + 6 + i, vs0 + 6 + j, vs0 + 12])
    faces.append([vs0 + 5 - i for i in range(6)])
    rock(acc, "g_cyanW", c + n_vec * depth * 0.45, r * 0.42, sub=1, jit=0.0, seed=2)
    for i in range(6):                                                                     # flesh ridges grip the rim
        a = i * TAU / 6 + tilt + TAU / 12
        d = sx * math.cos(a) + sz * math.sin(a)
        limb(acc, "g_bodyD", [c + d * r * 0.95 - n_vec * 0.05, c + d * r * 1.35 + n_vec * 0.05], [0.09, 0.14], 5)


def surf(center, semi, d):
    """point on an ellipsoid surface (centre, semi-axes) in direction d"""
    d = V(d).normalized()
    t = 1.0 / math.sqrt((d.x / semi[0]) ** 2 + (d.y / semi[1]) ** 2 + (d.z / semi[2]) ** 2)
    return V(center) + d * t


def crack_web(acc, center, semi, c0, n, rng, reach=1.2, w=0.055):
    """glowing cracks running out from the core over the chest surface (each point projected onto the chest ellipsoid)"""
    c0 = V(c0)
    for k in range(n):
        a = k * TAU / n + rng.uniform(-0.25, 0.25)
        pts = []
        p = c0
        ang = a
        for s in range(5):
            ang += rng.uniform(-0.45, 0.45)
            p = p + V((math.cos(ang), 0, math.sin(ang))) * reach / 5 * rng.uniform(0.8, 1.2)
            q = surf(center, semi, p - V(center))
            pts.append(q + (q - V(center)).normalized() * 0.02)
        crack(acc, [c0] + pts, w, "g_cyan")


def iplate(acc, root, d, L, w, side, sweep=V((0, 0, -1)), depth=0.1, col="g_ice", edge=True):
    """an ice plate grown from the body: wide root, pointed tip, frost-white rim behind it"""
    root, d, side, sweep = V(root), V(d).normalized(), V(side).normalized(), V(sweep).normalized()
    tip = root + d * L + sweep * L * 0.3
    mid = root + d * L * 0.55 + sweep * L * 0.1
    pts = [root - side * w * 0.5, mid - side * w * 0.42, tip, mid + side * w * 0.42, root + side * w * 0.5]
    if edge:
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        big = [root - side * w * 0.53, mid - side * w * 0.45, tip + d * 0.04, mid + side * w * 0.45, root + side * w * 0.53]
        plate(acc, "g_frost", [p - n * depth * 0.6 for p in big], depth * 0.5)
    plate(acc, col, pts, depth)


def claw(acc, base, d, L, r):
    base, d = V(base), V(d).normalized()
    spike(acc, "g_iceL", base, base + d * L, r, 5)


def hand(acc, wrist, fwd, down, s, rng):
    """big hand: a palm block + 4 thick fingers with clear knuckles (3 segments) + crystal claws"""
    wrist, fwd, down = V(wrist), V(fwd).normalized(), V(down).normalized()
    side = fwd.cross(down).normalized()
    palm = wrist + down * 0.32 * s + fwd * 0.08 * s
    rock(acc, "g_body", palm, 0.36 * s, (1.15, 0.85, 1.0), sub=1, jit=0.05, seed=3)
    for i in range(4):
        u = (i - 1.5) / 1.5
        if i == 0:                                                                         # thumb from the inner side
            b = palm + side * 0.33 * s - down * 0.05 * s + fwd * 0.15 * s
            dirs = [(side * 0.4 + fwd * 0.6 + down * 0.3), (fwd * 0.5 + down * 0.6)]
        else:
            b = palm + down * 0.3 * s + side * u * 0.26 * s + fwd * 0.08 * s
            dirs = [(down * 0.8 + fwd * 0.4), (down * 0.7 + fwd * 0.6), (down * 0.3 + fwd * 0.9)]
        p = b
        r = 0.12 * s
        for j, dd in enumerate(dirs):
            q = p + dd.normalized() * (0.24 - j * 0.03) * s
            limb(acc, "g_body", [p, q], [r, r * 0.9], 6)
            rock(acc, "g_bodyL", q, r * 1.05, sub=1, jit=0.03, seed=j)                     # knuckle
            p = q
            r *= 0.88
        claw(acc, p, dirs[-1], 0.32 * s, r * 0.9)


def foot(acc, ankle, s):
    ankle = V(ankle)
    rock(acc, "g_bodyD", ankle + P(0, -0.15, -0.12) * s, 0.42 * s, (1.25, 1.4, 0.55), sub=1, jit=0.05, seed=4)
    for i in range(3):
        a = (i - 1) * 0.42
        b = ankle + P(math.sin(a) * 0.3, -0.45, -0.2) * s
        t = b + P(math.sin(a) * 0.22, -0.32, -0.08) * s
        limb(acc, "g_body", [b, t], [0.16 * s, 0.13 * s], 6)
        claw(acc, t, P(math.sin(a) * 0.3, -1, -0.5), 0.22 * s, 0.1 * s)


# ---------------------------------------------------------------- one brute, parameterised
def brute(scn, tag, x, p, rng):
    """p: hunch (deg), arm (length factor), rbig (right arm scale), horns (list of (side, up, back, L)), core r, cracks, extras"""
    hunch = math.radians(p["hunch"])
    piv = V((0, 0.15, 1.75))
    Mh = Matrix.Rotation(hunch, 3, "X")

    def U(v):                                                   # upper body point bent forward round the waist
        return piv + Mh @ (V(v) - piv)

    E = []
    # legs: short, very thick, knees out
    for sx in (-1, 1):
        hip, knee, ank = V((sx * 0.62, 0.15, 1.6)), V((sx * 0.86, -0.18, 0.85)), V((sx * 0.92, 0.0, 0.32))
        E += muscle(hip, knee, 0.62, 0.48, 1.25)
        E += muscle(knee, ank, 0.46, 0.36, 1.15)
    # pelvis / belly (natural ice-rock layers sit on top of this)
    E.append(ell((0, 0.12, 1.75), 1.05, 0.78, 0.55))
    E.append(ell(U((0, -0.05, 2.35)), 1.0, 0.82, 0.62))
    # chest: thick and wide, a big back-hump behind the shoulders
    CH = U((0, -0.25, 3.15))
    CHS = (1.3, 0.92, 0.82)
    E.append(ell(CH, *CHS))
    E.append(ell(U((0, 0.35, 3.55)), 1.45, 0.85, 0.75))
    E.append(ell(U((0, 0.15, 3.95)), 1.25, 0.7, 0.45))
    # shoulders: very wide, the right one bigger
    SH = {}
    for sx in (-1, 1):
        big = p["rbig"] if sx > 0 else 1.0
        SH[sx] = U((sx * 1.55, 0.0, 3.7))
        E.append(ell(SH[sx], 0.7 * big, 0.68 * big, 0.62 * big))
    # neck + small head pushed forward and low
    HD = U((0, -0.95, 4.2)) + V((0, -0.1 * p["hunch"] / 15, -0.1))
    E.append(cap(U((0, -0.2, 3.95)), HD + V((0, 0.2, -0.05)), 0.42))
    E.append(ell(HD, 0.36, 0.38, 0.4))
    # arms: long, hanging forward of the body, right arm extra thick
    WR = {}
    for sx in (-1, 1):
        big = p["rbig"] if sx > 0 else 1.0
        sh = SH[sx] + V((sx * 0.15, 0, -0.15))
        el = sh + V((sx * 0.35, -0.35 - 0.2 * p["hunch"] / 15, -1.05 * p["arm"]))
        wr = el + V((sx * 0.05, -0.45, -0.95 * p["arm"]))
        if p.get("knuckle"):
            wr = V((wr.x, wr.y - 0.2, 0.85))
        WR[sx] = (el, wr)
        E += muscle(sh, el, 0.5 * big, 0.38 * big, 1.3)
        E += muscle(el, wr, 0.42 * big, 0.36 * big, 1.25)
    body = meta_mesh(scn, f"B4G{tag}_Body", E, "g_body", x=x)

    acc = Acc("b4g" + tag)
    # ---- head details: jutting rock brow, deep eyes, glowing mouth slit, crystals from the back of the skull
    rock(acc, "g_bodyD", HD + V((0, -0.22, 0.17)), 0.4, (1.15, 0.6, 0.35), sub=1, jit=0.05, seed=5)
    for sx in (-1, 1):
        rock(acc, "g_socket", HD + V((sx * 0.15, -0.3, 0.03)), 0.09, (1.2, 0.6, 0.8), seed=1, jit=0.0)
        rock(acc, "g_cyanW", HD + V((sx * 0.15, -0.34, 0.03)), 0.045, (1.4, 0.5, 0.7), seed=1, jit=0.0)
    box(acc, "g_socket", tuple(HD + V((0, -0.33, -0.17))), (0.34, 0.05, 0.07))
    box(acc, "g_cyan", tuple(HD + V((0, -0.355, -0.17))), (0.28, 0.03, 0.025))
    rock(acc, "g_bodyD", HD + V((0, -0.2, -0.28)), 0.25, (1.2, 0.8, 0.5), sub=1, jit=0.05, seed=6)   # heavy jaw
    for (sx, up, back, L) in p["horns"]:
        base = HD + V((sx * 0.2, 0.25, 0.18))
        d = V((sx * 0.45, back, up)).normalized()
        spike(acc, "g_ice", base, base + d * L, 0.16 + L * 0.03, 5)
        spike(acc, "g_iceL", base + d * 0.05, base + d * L * 0.7 + V((0, 0, 0.05)), 0.08, 4)
        rock(acc, "g_frost", base, 0.15, seed=2)
    # ---- chest: layered plates following the torso (pecs + side plates), the HEX core set into the sternum
    CHU = (CHS[0] * 1.02, CHS[1] * 1.02, CHS[2] * 1.02)
    for sx in (-1, 1):
        for row in range(2):
            for k in range(3):
                a = math.radians(32 + 20 * k)
                q = surf(CH, CHU, V((sx * math.sin(a), -math.cos(a), 0.55 - 0.32 * row)))
                nrm = (q - CH).normalized()
                iplate(acc, q, (V((sx * 0.9, 0, -0.35)) - nrm * 0.0), 0.55 - 0.08 * k, 0.5, nrm.cross(V((sx, 0, 0))).normalized() if False else V((0, 0, 1)),
                       sweep=nrm, col=("g_ice", "g_iceL")[(k + row) % 2], edge=False)
    core_c = surf(CH, CHS, V((0, -1, -0.1)))
    n_core = Mh @ V((0, -1, -0.1))
    hexcore(acc, core_c, p["core"], 0.28, n_vec=n_core)
    crack_web(acc, CH, (CHS[0] * 1.01, CHS[1] * 1.01, CHS[2] * 1.01), core_c, p["cracks"], rng, reach=p.get("reach", 1.25))
    # belly + waist: natural ice-rock layers (frost-white rims)
    for k in range(p.get("strata", 2)):
        z = 2.15 - k * 0.25
        c = U((0, -0.05, z)) if z > 1.9 else V((0, 0.1, z))
        ring(acc, ("g_iceL", "g_bodyL")[k % 2], c, 1.02 - 0.03 * k, 0.045, 22, math.pi / 2 - hunch * 0.6)
    for k in range(5):
        a = math.radians(-70 + 35 * k)
        q = surf(V((0, 0.12, 1.75)), (1.07, 0.8, 0.57), V((math.sin(a), -math.cos(a), -0.2)))
        rock(acc, ("g_ice", "g_bodyL")[k % 2], q, 0.28, (1.2, 0.6, 0.8), sub=1, jit=0.08, seed=10 + k)
    # back: ridge plates growing from the spine (B has a long row)
    for k in range(p.get("ridge", 3)):
        t = k / max(1, p.get("ridge", 3) - 1)
        q = U((0, 0.6 + 0.2 * t, 4.1 - 1.1 * t))
        iplate(acc, q, Mh @ V((0, 0.6, 1)), 1.0 - 0.3 * t, 0.7, V((0, 1, 0.3)), sweep=Mh @ V((0, 1, 0)))
    # shoulders: pauldron plates GROWING out (layered)
    for sx in (-1, 1):
        big = p["rbig"] if sx > 0 else 1.0
        for k in range(3):
            q = SH[sx] + V((sx * (0.15 + 0.12 * k), -0.2 + 0.28 * k, 0.5 * big))
            iplate(acc, q, V((sx * (0.45 + 0.15 * k), 0.15 + 0.25 * k, 1.0)), (1.0 - 0.15 * k) * big, 0.55 * big, V((0, 1, 0)),
                   sweep=V((sx * 0.4, 0.5, 0)), col=("g_ice", "g_iceL")[k % 2])
    # arms: right = weapon (frost knuckle guard / maul growth), left = crystals from the elbow + forearm
    for sx in (-1, 1):
        big = p["rbig"] if sx > 0 else 1.0
        el, wr = WR[sx]
        fwd = V((0, -1, 0))
        hand(acc, wr, fwd, V((0, -0.15, -1)), 1.0 * big, rng)
        if sx < 0:
            for k in range(4):
                q = el.lerp(wr, 0.15 + 0.22 * k) + V((-0.3, 0.12, 0.05))
                spike(acc, ("g_ice", "g_iceL")[k % 2], q, q + V((-0.55, 0.35 - 0.1 * k, 0.25)), 0.11, 5)
            spike(acc, "g_iceL", el + V((-0.15, 0.3, 0)), el + V((-0.4, 0.95, 0.15)), 0.17, 5)
        else:
            for k in range(3):
                q = el.lerp(wr, 0.3 + 0.25 * k) + V((0.35 * big, 0.0, 0.1))
                iplate(acc, q, V((1, 0.1, 0.2)), 0.45 * big, 0.55 * big, V((0, 0, 1)), sweep=V((0, 0.4, 0)), edge=False)
            if p.get("maul"):
                M = wr + V((0, -0.35, -0.45))
                rock(acc, "g_ice", M, 0.75, (1.05, 1.0, 1.15), sub=1, jit=0.1, seed=9)
                rock(acc, "g_frost", M + V((0, 0.1, 0.55)), 0.55, (1.1, 1.0, 0.4), seed=8)
                for k in range(5):
                    a = k * TAU / 5
                    spike(acc, "g_iceL", M + V((math.cos(a) * 0.55, -0.2, math.sin(a) * 0.55)), M + V((math.cos(a) * 1.05, -0.5, math.sin(a) * 1.05)), 0.13, 4)
        for k in range(2):                                                                # cracks running down each arm
            crack(acc, [el + V((sx * 0.2, -0.38, 0.1 - 0.3 * k)), el.lerp(wr, 0.4) + V((sx * 0.25, -0.4, -0.2 * k)), el.lerp(wr, 0.8) + V((sx * 0.2, -0.38, 0))],
                  0.03, "g_cyan")
    # legs: armoured knee bulge, shin ice ridge, wide 3-toe feet
    for sx in (-1, 1):
        knee, ank = V((sx * 0.86, -0.18, 0.85)), V((sx * 0.92, 0.0, 0.32))
        rock(acc, "g_bodyL", knee + V((0, -0.42, 0.05)), 0.36, (1.0, 0.6, 0.9), sub=1, jit=0.05, seed=7)
        iplate(acc, knee + V((0, -0.5, 0.15)), V((0, -0.4, 1)), 0.5, 0.5, V((1, 0, 0)), sweep=V((0, -0.3, 0)))
        for k in range(3):
            q = knee.lerp(ank, 0.25 + 0.25 * k) + V((0, -0.42, 0))
            spike(acc, "g_iceL", q, q + V((0, -0.32, 0.12)), 0.1, 4)
        foot(acc, ank, 1.15)
    # extra crystals for C's mane / B's crown done via horns; small icicles under the jaw + arms
    for k in range(5):
        icicle(acc, HD + V((-0.16 + k * 0.08, -0.25, -0.42)), 0.12 + 0.05 * (k % 2), 0.03)
    sc = p.get("sc", 1.0)
    body.scale = (sc, sc, sc)
    ga = Acc("b4gg" + tag)
    hero(ga, -3.6, -3.4)
    spun_at(ga, "f_stoneD", 0, 0, [(5.9, -0.4), (5.7, 0.0), (0.0, 0.0)], segs=20)
    spun_at(ga, "f_snow", 0, 0, [(5.6, 0.0), (5.6, 0.02), (0.0, 0.02)], segs=28)
    for col, (verts, faces) in ga.acc.items():
        me = bpy.data.meshes.new(f"B4G{tag}_g_{col}")
        me.from_pydata([tuple(v) for v in verts], [], faces)
        me.materials.append(material(col))
        ob = bpy.data.objects.new(f"B4G{tag}_g_{col}", me)
        ob.location.x = x
        scn.collection.objects.link(ob)
    for col, (verts, faces) in acc.acc.items():
        me = bpy.data.meshes.new(f"B4G{tag}_{col}")
        me.from_pydata([tuple(v) for v in verts], [], faces)
        me.materials.append(material(col))
        ob = bpy.data.objects.new(f"B4G{tag}_{col}", me)
        ob.location.x = x
        ob.scale = (sc, sc, sc)
        scn.collection.objects.link(ob)
    return body


VARIANTS = {
    "A": dict(sc=1.2, hunch=16, arm=1.0, rbig=1.3, core=0.42, cracks=8, reach=1.5, horns=[(-1, 0.75, 0.9, 1.25), (1, 0.75, 0.9, 1.25)], ridge=3, strata=2),
    "B": dict(sc=1.3, hunch=30, arm=1.2, rbig=1.2, core=0.48, cracks=11, reach=1.8, knuckle=True,
              horns=[(-1, 0.9, 0.6, 1.0), (0, 1.0, 0.7, 1.35), (1, 0.9, 0.6, 1.0)], ridge=6, strata=2),
    "C": dict(sc=1.12, hunch=8, arm=0.95, rbig=1.25, core=0.42, cracks=7, reach=1.4, maul=True, strata=4,
              horns=[(-1, 0.5, 1.0, 1.4), (0, 0.6, 1.0, 1.7), (1, 0.5, 1.0, 1.4)], ridge=4),
}
STEPG = 45.0


def build():
    scn = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, p) in enumerate(VARIANTS.items()):
        brute(scn, tag, i * STEPG, p, random.Random(61))
    w = bpy.data.worlds.get("B4G_World") or bpy.data.worlds.new("B4G_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.5, 0.56, 0.64, 1.0)
    bg.inputs[1].default_value = 0.85
    scn.world = w
    for name, energy, colour, rot in (("key", 4.0, (0.97, 0.98, 1.0), (52, 0, -38)), ("rim", 4.2, (0.6, 0.88, 1.0), (68, 0, 150)),
                                      ("fill", 1.6, (0.8, 0.78, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B4G_" + name, bpy.data.lights.new("B4G_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B4G_Cam", bpy.data.cameras.new("B4G_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run():
    scn, cam = build()
    scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
    for i, tag in enumerate(VARIANTS):
        for view, off in (("", V((-7.5, -13.5, 3.6))), ("_side", V((13.5, -4.5, 3.0)))):
            aim(cam, V((i * STEPG, -0.4, 2.9)), off, 42)
            scn.render.filepath = os.path.join(OUT4, f"Brute_{tag}{view}.png")
            bpy.ops.render.render(write_still=True)
    print("rendered boss4 brutes")


if not globals().get("B4G_HELPERS_ONLY"):
    run()
