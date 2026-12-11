"""
Aetherspire Online - Floor 3 boss ECLIPSE SPHINX: SKILL EFFECTS preview (user 2026-12-11: "ทำใหม่ใน blender ให้ฉันดูเลย effect ต่างๆของแต่ละท่า").
The first in-game pass drew plain neon lines / discs from code and skipped the skill standard; this redoes every effect the way the
weapon skills are made (.claude/skills/anim-vfx-standard): a design brief, a MESH hero shape, all 5 stages, size caps, preview first.
Builds on the approved clip scene (boss3_sphinx_anims.py) so every effect runs on the real boss motion at the real game size.

Theme of the boss (look B2B): gold sunlight (kintsugi cracks, sun glaive), black eclipse, lapis blue. Colour family = gold + lapis + black.

DESIGN BRIEF (verb / hero shape / hierarchy / timeline / readability)
  Glaive Sweep (basic, light)  verb CLEAVE    hero = sun crescent (gold edge, lapis inner) along the slash, small; sparks gather on the
                                              blade -> crescent -> sand spray -> tiny flash -> crescent breaks into gold flakes
  Eclipse Sweep (skill)        verb SCORCH    hero = long sun blade spinning with the cone; corona flares round the head while it charges
                                              -> blade + after-images -> a burning sickle scar on the floor -> tip flare -> scar cools + cracks
  Sunfall Sequence (skill)     verb BOMBARD   hero = small faceted suns falling on each circle (heat trail) -> crater crack + rising
                                              gold shards -> cracks cool to black
  Wing Gale (skill)            verb SWEEP     hero = wave-shaped sand curtain with black feather blades riding it; the green lane stays
                                              -> curtain collapses into dust at the far wall
  Dying Sun (ult, HP<60%)      verb ERASE     hero = the sun above the arena goes into eclipse (black disc slides over, corona grows), then
                                              bursts: rays race across the floor; the safe spots are thin gold RUNE RINGS (outline, no disc)
  Mirage Court (ult, HP<30%)   verb DECEIVE   blink = sand vortex at every post; the fakes shed sand and shimmer; only the real one's slam
                                              sends a fan of light blades through its own slice; fakes just puff sand
Readability: everything stays low over the floor or thin; nothing opaque faces the camera over the player; flashes <= 1.9 m (5.4 studs).

Run (Blender MCP):
  import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
  exec(open(r"<repo>/Assets/Blender/scripts/boss3_sphinx_fx.py", encoding="utf-8").read(), {})
Side panel N > "Sphinx FX": one Play button per skill, red zones on/off, game / high cameras.
"""
import bpy, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_sphinx_anims.py"), encoding="utf-8").read(), globals())
V = Vector
rad = math.radians
FX = []                                                           # every effect object (for the reset / toggles)

C_GOLD = (1.0, 0.6, 0.12)
C_GOLDL = (1.0, 0.86, 0.5)
C_LAPIS = (0.07, 0.2, 0.95)
C_BLACK = (0.015, 0.012, 0.02)
C_SAND = (0.78, 0.6, 0.36)
C_EMBER = (1.0, 0.32, 0.04)
C_SCAR = (0.22, 0.1, 0.04)
EMIT_K = 0.3


# ---------------------------------------------------------------- mesh builders (metres, front = -Y, up = +Z)
def me_from(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    return me


def prism(name, poly, d):
    """one polygon (list of points) given thickness along d (Vector)"""
    n = len(poly)
    vs = [V(p) + d * 0.5 for p in poly] + [V(p) - d * 0.5 for p in poly]
    fs = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        fs.append([i, j, n + j, n + i])
    return me_from(name, vs, fs)


def strip(name, outer, inner, d):
    """a band between two polylines (same length) with thickness d"""
    n = len(outer)
    vs = [V(p) + d * 0.5 for p in outer] + [V(p) + d * 0.5 for p in inner] + [V(p) - d * 0.5 for p in outer] + [V(p) - d * 0.5 for p in inner]
    ot, it, ob, ib = 0, n, 2 * n, 3 * n
    fs = []
    for i in range(n - 1):
        fs += [[ot + i, ot + i + 1, it + i + 1, it + i], [ob + i, ib + i, ib + i + 1, ob + i + 1],
               [ot + i, ob + i, ob + i + 1, ot + i + 1], [it + i, it + i + 1, ib + i + 1, ib + i]]
    fs += [[ot, it, ib, ob], [ot + n - 1, ob + n - 1, ib + n - 1, it + n - 1]]
    return me_from(name, vs, fs)


def crescent(name, r0, r1, ang, thick, n=24):
    """a sun crescent in the XY plane, centred on the front (-Y), pointed ends"""
    out, inn = [], []
    for i in range(n + 1):
        u = i / n
        t = rad(-ang / 2 + ang * u)
        w = math.sin(math.pi * u) ** 0.7
        d = V((math.sin(t), -math.cos(t), 0))
        out.append(d * r1)
        inn.append(d * (r1 - (r1 - r0) * w - 0.01))
    return strip(name, out, inn, V((0, 0, thick)))


def arc_band(name, r, width, ang, thick, n=10):
    """an even band along an arc (no taper), centred on the front (-Y)"""
    out, inn = [], []
    for i in range(n + 1):
        t = rad(-ang / 2 + ang * i / n)
        d = V((math.sin(t), -math.cos(t), 0))
        out.append(d * (r + width / 2))
        inn.append(d * (r - width / 2))
    return strip(name, out, inn, V((0, 0, thick)))


def blade(name, length, width, thick, root=0.0, waist=0.28):
    """a long diamond blade lying flat, from y=-root to y=-length (points along -Y)"""
    pts = [V((0, -root, 0)), V((width / 2, -length * waist, 0)), V((0, -length, 0)), V((-width / 2, -length * waist, 0))]
    return prism(name, pts, V((0, 0, thick)))


def feather(name, length, width, thick):
    """a black feather blade: shaft root + curved vane, lying flat, pointing -Y"""
    pts = []
    n = 8
    for i in range(n + 1):
        u = i / n
        pts.append(V((width * 0.5 * math.sin(math.pi * u) ** 0.8 + width * 0.1 * u, -length * u, 0)))
    for i in range(n, -1, -1):
        u = i / n
        pts.append(V((-width * 0.35 * math.sin(math.pi * u) ** 0.9, -length * u, 0)))
    return prism(name, pts, V((0, 0, thick)))


def orb(name, r, seed=1):
    """faceted sun: an octahedron split once, verts jittered a little"""
    rnd = random.Random(seed)
    base = [V((1, 0, 0)), V((-1, 0, 0)), V((0, 1, 0)), V((0, -1, 0)), V((0, 0, 1)), V((0, 0, -1))]
    tris = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    vs, fs, cache = list(base), [], {}

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache:
            cache[k] = len(vs)
            vs.append(((vs[a] + vs[b]) / 2).normalized())
        return cache[k]
    for a, b, c in tris:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        fs += [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]]
    vs = [v * r * rnd.uniform(0.92, 1.06) for v in vs]
    return me_from(name, vs, fs)


def corona(name, r, th, spikes, slen, thick, seed=3):
    """eclipse corona in the XY plane: a ring + uneven flare spikes (rotate the object to face the camera axis it needs)"""
    rnd = random.Random(seed)
    n = 40
    out = [V((math.cos(i * math.tau / n) * (r + th / 2), math.sin(i * math.tau / n) * (r + th / 2), 0)) for i in range(n + 1)]
    inn = [V((math.cos(i * math.tau / n) * (r - th / 2), math.sin(i * math.tau / n) * (r - th / 2), 0)) for i in range(n + 1)]
    me = strip(name + "_r", out, inn, V((0, 0, thick)))
    vs = [v.co.copy() for v in me.vertices]
    fs = [list(p.vertices) for p in me.polygons]
    bpy.data.meshes.remove(me)
    for k in range(spikes):
        t = k * math.tau / spikes + rnd.uniform(-0.08, 0.08)
        L = slen * rnd.uniform(0.55, 1.0)
        w = 0.06 * math.tau * r / spikes * 2
        d, s = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0))
        base = len(vs)
        for z in (thick / 2, -thick / 2):
            vs += [d * r + s * w + V((0, 0, z)), d * (r + L) + V((0, 0, z)), d * r - s * w + V((0, 0, z))]
        fs += [[base, base + 1, base + 2], [base + 5, base + 4, base + 3], [base, base + 3, base + 4, base + 1],
               [base + 1, base + 4, base + 5, base + 2], [base + 2, base + 5, base + 3, base]]
    return me_from(name, vs, fs)


def crack(name, r, n, seed, width=0.12, z=0.04):
    """jagged ground cracks radiating from the centre, each one thinner towards its end"""
    rnd = random.Random(seed)
    vs, fs = [], []
    for k in range(n):
        t = k * math.tau / n + rnd.uniform(-0.25, 0.25)
        p = V((0, 0, z))
        segs = 4
        for s in range(segs):
            t += rnd.uniform(-0.45, 0.45)
            L = r / segs * rnd.uniform(0.7, 1.25)
            q = p + V((math.cos(t), math.sin(t), 0)) * L
            w0, w1 = width * (1 - s / segs), width * (1 - (s + 1) / segs) + 0.01
            d = (q - p).normalized()
            sd = V((-d.y, d.x, 0))
            b = len(vs)
            vs += [p + sd * w0, q + sd * w1, q - sd * w1, p - sd * w0]
            fs.append([b, b + 1, b + 2, b + 3])
            p = q
    return me_from(name, vs, fs)


def rune_ring(name, r, th, ticks, z=0.06):
    """a thin gold ring with small rune ticks round it (an OUTLINE, never a filled disc)"""
    n = 48
    out = [V((math.cos(i * math.tau / n) * (r + th / 2), math.sin(i * math.tau / n) * (r + th / 2), z)) for i in range(n + 1)]
    inn = [V((math.cos(i * math.tau / n) * (r - th / 2), math.sin(i * math.tau / n) * (r - th / 2), z)) for i in range(n + 1)]
    me = strip(name + "_r", out, inn, V((0, 0, 0.03)))
    vs = [v.co.copy() for v in me.vertices]
    fs = [list(p.vertices) for p in me.polygons]
    bpy.data.meshes.remove(me)
    for k in range(ticks):
        t = k * math.tau / ticks
        d, s = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0))
        L = 0.45 if k % 2 == 0 else 0.25
        b = len(vs)
        vs += [d * (r - th) + s * 0.06 + V((0, 0, z)), d * (r - th - L) + s * 0.06 + V((0, 0, z)),
               d * (r - th - L) - s * 0.06 + V((0, 0, z)), d * (r - th) - s * 0.06 + V((0, 0, z))]
        fs.append([b, b + 1, b + 2, b + 3])
    return me_from(name, vs, fs)


def curtain(name, width, height, waves=3, amp=0.35, nx=24, nz=6):
    """a wave-shaped sand curtain: width along X, height along Z, the wave bulges along -Y (its front)"""
    vs, fs = [], []
    for j in range(nz + 1):
        v = j / nz
        for i in range(nx + 1):
            u = i / nx
            x = -width / 2 + width * u
            lean = -0.8 * v * v                                   # the top curls forward like a breaking wave
            y = -amp * math.sin(u * math.tau * waves) * (0.4 + 0.6 * v) + lean
            vs.append(V((x, y, height * v)))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append([a, a + 1, a + nx + 2, a + nx + 1])
    return me_from(name, vs, fs)


def helix(name, r0, r1, h, turns, width, n=60):
    """a sand vortex ribbon"""
    vs, fs = [], []
    for i in range(n + 1):
        u = i / n
        t = u * turns * math.tau
        r = r0 + (r1 - r0) * u
        c = V((math.cos(t) * r, math.sin(t) * r, h * u))
        vs += [c, c + V((0, 0, width * (0.4 + u)))]
    for i in range(n):
        fs.append([2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1])
    return me_from(name, vs, fs)


def shard(name, L, r):
    """a small 3-sided gold shard / flake"""
    vs = [V((0, 0, L / 2)), V((0, 0, -L / 2))] + [V((math.cos(k * math.tau / 3) * r, math.sin(k * math.tau / 3) * r, 0)) for k in range(3)]
    fs = [[0, 2, 3], [0, 3, 4], [0, 4, 2], [1, 3, 2], [1, 4, 3], [1, 2, 4]]
    return me_from(name, vs, fs)


# ---------------------------------------------------------------- object + material + key helpers
def fx_mat(name, rgb, alpha=0.95, emit=2.0):
    emit *= EMIT_K                                                # Standard view clips bright emission to white: keep the colour
    m = flat_mat("FX_" + name, rgb, min(alpha, 0.99), emit)       # < 1 so every effect material is see-through capable
    m["emit0"] = emit
    return m


def mk(name, me, rgb, alpha=0.95, emit=2.0, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    ob = Z["new_ob"]("FX3_" + name, me, parent=parent, loc=loc)
    ob.rotation_euler = rot
    ob.data.materials.append(fx_mat(name, rgb, alpha, emit))
    FX.append(ob)
    return ob


def fade(ob, keys):
    """keys = [(frame, alpha 0..1 of the material's own alpha)]; emission follows the alpha"""
    m = ob.data.materials[0]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    a0 = m.get("a0", b.inputs["Alpha"].default_value)
    m["a0"] = a0
    e0 = m.get("emit0", 0.0)
    for f, a in keys:
        b.inputs["Alpha"].default_value = a0 * a
        b.inputs["Alpha"].keyframe_insert("default_value", frame=f)
        if e0 > 0:
            b.inputs["Emission Strength"].default_value = e0 * a
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def tint(ob, keys):
    """keys = [(frame, rgb)]: the colour (and emission colour) changes over time, e.g. a scar cooling"""
    m = ob.data.materials[0]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    ek = "Emission Color" if "Emission Color" in b.inputs else "Emission"
    for f, c in keys:
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Base Color"].keyframe_insert("default_value", frame=f)
        b.inputs[ek].default_value = (*c, 1)
        b.inputs[ek].keyframe_insert("default_value", frame=f)


def show(ob, a, b):
    vis(ob, [(a, b)])


def local_of(part, world_pt):
    return V(world_pt) - PIVOT[O[part].name]


def ballistic(ob, f0, p0, vel, frames, g=9.0, spin=(0, 0, 0)):
    """key a flying shard every 2 frames: start p0, velocity vel (m/s), gravity g"""
    for k in range(0, frames + 1, 2):
        t = k / FPS
        p = V(p0) + V(vel) * t + V((0, 0, -0.5 * g * t * t))
        p.z = max(p.z, 0.05)
        key(ob, f0 + k, loc=tuple(p), rot=(spin[0] * t, spin[1] * t, spin[2] * t))


def flash(name, at, f, size=1.6, rgb=C_GOLDL, life=3):
    """an instant star flash (<= 1.9 m, <= 0.12 s)"""
    ob = mk(name, corona(name, size * 0.25, size * 0.12, 8, size * 0.75, 0.02, seed=hash(name) % 97), rgb, 0.95, 6.0, loc=at,
            rot=(rad(90), 0, rad(random.uniform(0, 45))))
    key(ob, f - 1, sc=0.3)
    key(ob, f, sc=1.0)
    key(ob, f + life, sc=1.15)
    fade(ob, [(f, 1.0), (f + life, 0.0)])
    show(ob, f - 1, f + life + 1)
    return ob


def ring_wave(name, at, f, r0, r1, frames, rgb=C_GOLD, th=0.12):
    ob = mk(name, rune_ring(name, 1.0, th, 0, z=0.0), rgb, 0.85, 3.0, loc=at)
    key(ob, f, sc=r0)
    key(ob, f + frames, sc=r1)
    fade(ob, [(f, 1.0), (f + frames, 0.0)])
    show(ob, f, f + frames + 1)
    return ob


# ---------------------------------------------------------------- the effects, one per skill
def fx_glaive():
    b = BEATS["GlaiveSweep"]
    f0, hit = b["start"], b["hit"]
    tip_w = HAND[1] + V((0, -0.35, 3.3))                           # the sun blade on the glaive
    # 1 anticipation: light gathers on the blade while it is cocked back
    g = mk("GlvGather", orb("GlvGather", 0.22), C_GOLDL, 0.9, 5.0, parent=O["ArmR_Low"], loc=local_of("ArmR_Low", tip_w))
    key(g, f0 + 2, sc=0.2)
    key(g, hit - 3, sc=1.4)
    key(g, hit + 1, sc=0.3)
    fade(g, [(f0 + 2, 0.3), (hit - 3, 1.0), (hit + 1, 0.0)])
    show(g, f0 + 2, hit + 2)
    # 2 hero: the sun crescent follows the slash right -> left, low over the ground in front
    cr = mk("GlvCrescent", crescent("GlvCrescent", ARC_L * 0.74, ARC_L, ARC_A, 0.08), C_GOLD, 0.9, 4.0, loc=(0, 0, 1.3))
    inner = mk("GlvCrescentIn", crescent("GlvCrescentIn", ARC_L * 0.6, ARC_L * 0.76, ARC_A * 0.85, 0.06), C_LAPIS, 0.75, 4.0, parent=cr)
    key(cr, hit - 3, rot=(0, 0, rad(-40)), sc=(0.85, 0.85, 1))
    key(cr, hit + 1, rot=(0, 0, rad(6)), sc=(1.0, 1.0, 1))
    key(cr, hit + 8, rot=(0, 0, rad(16)), sc=(1.08, 1.08, 0.4))     # 5 dissipation: thins + drifts on
    fade(cr, [(hit - 3, 0.6), (hit, 1.0), (hit + 5, 0.8), (hit + 9, 0.0)])
    fade(inner, [(hit - 3, 0.6), (hit, 1.0), (hit + 4, 0.0)])
    show(cr, hit - 3, hit + 10)
    show(inner, hit - 3, hit + 6)
    # 3 secondary: sand kicked out along the arc
    rnd = random.Random(11)
    for k in range(9):
        t = rad(-ARC_A / 2 + ARC_A * k / 8)
        d = V((math.sin(t), -math.cos(t), 0))
        s = mk(f"GlvSand{k}", shard(f"GlvSand{k}", 0.22, 0.09), C_SAND, 0.9, 0.0)
        ballistic(s, hit, d * ARC_L * 0.8 + V((0, 0, 0.2)), d * rnd.uniform(3, 5) + V((0, 0, rnd.uniform(2, 3.5))), 12, spin=(9, 4, 0))
        fade(s, [(hit, 1.0), (hit + 12, 0.0)])
        show(s, hit, hit + 13)
    # 4 impact: one small flash in the middle of the arc
    flash("GlvFlash", (0, -ARC_L * 0.75, 1.3), hit, size=1.2)
    # 5 the crescent breaks into gold flakes that fall with drag
    for k in range(8):
        t = rad(-ARC_A / 2 + ARC_A * (k + 0.5) / 8)
        d = V((math.sin(t), -math.cos(t), 0))
        s = mk(f"GlvFlake{k}", shard(f"GlvFlake{k}", 0.3, 0.1), C_GOLD, 0.9, 3.0)
        ballistic(s, hit + 6, d * ARC_L * 0.9 + V((0, 0, 1.3)), d * 1.2 + V((0, 0, 0.8)), 16, g=4.0, spin=(6, 0, 5))
        fade(s, [(hit + 6, 1.0), (hit + 22, 0.0)])
        show(s, hit + 6, hit + 23)


def fx_sweep():
    b = BEATS["EclipseSweep"]
    warn, go, end, f1 = b["warn"], b["go"], b["end"], b["f1"]
    a0, a1 = -rad(SWEEP_A / 2 - SWEEP_CONE / 2), rad(SWEEP_A / 2 - SWEEP_CONE / 2)
    # 1 anticipation: the corona round the head's eclipse disc flares up; motes are pulled into the glaive
    ecl = H_C + V((0, 0.55, 0.6))
    co = mk("SwpCorona", corona("SwpCorona", 1.05, 0.1, 14, 0.9, 0.05), C_GOLD, 0.9, 4.0, parent=O["Head"], loc=local_of("Head", ecl),
            rot=(rad(90), 0, 0))
    key(co, warn, sc=0.6, rot=(rad(90), 0, 0))
    key(co, go, sc=1.25, rot=(rad(90), rad(60), 0))
    key(co, end, sc=1.25, rot=(rad(90), rad(200), 0))
    key(co, f1, sc=0.7, rot=(rad(90), rad(240), 0))
    fade(co, [(warn, 0.2), (go, 1.0), (end, 0.9), (f1, 0.0)])
    show(co, warn, f1)
    tip = HAND[1] + V((0, -0.35, 3.0))
    rnd = random.Random(21)
    for k in range(8):
        s = mk(f"SwpMote{k}", shard(f"SwpMote{k}", 0.18, 0.06), C_GOLDL, 0.9, 4.0, parent=O["ArmR_Low"])
        start = local_of("ArmR_Low", tip) + V((rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6), rnd.uniform(-1.2, 1.6)))
        fs = warn + 4 + k * 3
        key(s, fs, loc=tuple(start), sc=1.0)
        key(s, fs + 10, loc=tuple(local_of("ArmR_Low", tip)), sc=0.3)
        fade(s, [(fs, 0.0), (fs + 3, 1.0), (fs + 10, 0.0)])
        show(s, fs, fs + 11)
    # 2 hero: a long sun blade (gold core, lapis edge) spins with the cone, two after-images trail it
    prefs = bpy.context.preferences.edit
    prefs.keyframe_new_interpolation_type = "LINEAR"
    for i, (lag, al) in enumerate(((0, 1.0), (3, 0.45), (6, 0.2))):
        bl = mk(f"SwpBlade{i}", blade(f"SwpBlade{i}", SWEEP_L, 1.0 if i == 0 else 0.8, 0.12, root=1.2), C_GOLD,
                0.9 * al, 5.0 * al, loc=(0, 0, 1.1 - 0.1 * i))
        key(bl, go + lag, rot=(0, 0, a0))
        key(bl, end + lag, rot=(0, 0, a1))
        if i == 0:
            edge = mk("SwpBladeEdge", blade("SwpBladeEdge", SWEEP_L * 1.02, 1.5, 0.06, root=1.0), C_LAPIS, 0.6, 2.5, parent=bl, loc=(0, 0, -0.08))
            show(edge, go, end + 2)
        fade(bl, [(go + lag, 0.0), (go + lag + 2, 1.0), (end + lag, 1.0), (end + lag + 4, 0.0)])
        show(bl, go + lag, end + lag + 5)
    prefs.keyframe_new_interpolation_type = "BEZIER"
    # 3 secondary: a burning sickle scar is left on the floor behind the blade (12 pieces, each lit when the blade passes)
    n = 12
    span = a1 - a0
    for k in range(n):
        ta = a0 + span * (k + 0.5) / n
        fk = go + int((end - go) * (k + 0.5) / n)
        sc = mk(f"SwpScar{k}", arc_band(f"SwpScar{k}", SWEEP_L * 0.9, 0.45, math.degrees(span / n) * 1.04, 0.02), C_EMBER, 0.9, 3.0,
                loc=(0, 0, 0.05), rot=(0, 0, ta))
        sc2 = mk(f"SwpScarIn{k}", arc_band(f"SwpScarIn{k}", SWEEP_L * 0.55, 0.25, math.degrees(span / n) * 1.04, 0.02), C_EMBER, 0.85, 3.0,
                 parent=sc)
        tint(sc2, [(fk, C_GOLD), (fk + 12, C_EMBER), (f1 + 10, C_SCAR)])
        fade(sc2, [(fk, 1.0), (f1, 0.6), (f1 + 20, 0.0)])
        show(sc2, fk, f1 + 21)
        tint(sc, [(fk, C_GOLD), (fk + 12, C_EMBER), (f1 + 10, C_SCAR)])  # 5 cools from gold to ember to dark
        fade(sc, [(fk, 1.0), (f1, 0.7), (f1 + 24, 0.0)])
        show(sc, fk, f1 + 25)
        if k % 3 == 1:
            cr = mk(f"SwpCrack{k}", crack(f"SwpCrack{k}", 2.2, 4, 40 + k, 0.1), C_EMBER, 0.9, 3.0,
                    loc=tuple(V((math.sin(ta), -math.cos(ta), 0)) * SWEEP_L * 0.62))
            tint(cr, [(fk + 4, C_GOLD), (f1 + 6, C_SCAR)])
            fade(cr, [(fk + 2, 0.0), (fk + 6, 1.0), (f1 + 30, 0.0)])
            show(cr, fk + 2, f1 + 31)
        for j in range(2):
            e = mk(f"SwpEmber{k}_{j}", shard(f"SwpEmber{k}_{j}", 0.14, 0.05), C_EMBER, 0.9, 4.0)
            p = V((math.sin(ta), -math.cos(ta), 0)) * SWEEP_L * rnd.uniform(0.4, 0.95)
            ballistic(e, fk, p + V((0, 0, 0.2)), V((0, 0, rnd.uniform(1.5, 2.6))), 18, g=-0.5, spin=(4, 3, 0))
            fade(e, [(fk, 1.0), (fk + 18, 0.0)])
            show(e, fk, fk + 19)
    # 4 impact: a flare where the spin stops
    flash("SwpFlash", tuple(V((math.sin(a1), -math.cos(a1), 0)) * SWEEP_L * 0.85 + V((0, 0, 1.1))), end, size=1.8)


SUN_PTS = [V((-4.5, -9, 0)), V((-0.5, -10.5, 0)), V((3.8, -9.5, 0)), V((6.5, -6.0, 0))]


def fx_sunfall():
    b = BEATS["SunfallSequence"]
    rnd = random.Random(31)
    for k, (m, h) in enumerate(zip(b["marks"], b["hits"])):
        p = SUN_PTS[k]
        # 1 anticipation: a small faceted sun with flare spikes sinks from the sky, a heat trail above it; a gold ring tightens
        sun = mk(f"SunOrb{k}", orb(f"SunOrb{k}", 0.55, seed=k + 3), C_GOLDL, 0.95, 5.0)
        fl = mk(f"SunFlare{k}", corona(f"SunFlare{k}", 0.6, 0.06, 9, 0.55, 0.04, seed=k), C_GOLD, 0.9, 4.0, parent=sun, rot=(rad(90), 0, 0))
        trail = mk(f"SunTrail{k}", blade(f"SunTrail{k}", 4.0, 0.9, 0.9, root=0.0, waist=0.12), C_EMBER, 0.45, 2.0, parent=sun,
                   rot=(rad(-90), 0, 0))
        for f, z, sp in ((m, 12.0, 0), (h - 6, 3.5, 300), (h, 0.4, 420)):
            key(sun, f, loc=tuple(p + V((0, 0, z))), rot=(0, 0, rad(sp)))
        key(trail, m, sc=(1, 0.6, 1))
        key(trail, h, sc=(1, 1.3, 1))
        show(sun, m, h + 1)
        show(fl, m, h + 1)
        show(trail, m, h + 1)
        rr = mk(f"SunRing{k}", rune_ring(f"SunRing{k}", SUN_R, 0.1, 12), C_GOLD, 0.85, 2.5, loc=tuple(p))
        key(rr, m, sc=1.0, rot=(0, 0, 0))
        key(rr, h, sc=0.15, rot=(0, 0, rad(120)))
        show(rr, m, h + 1)
        # 4 impact: small flash + ring wave + crater crack
        flash(f"SunFlash{k}", tuple(p + V((0, 0, 0.6))), h, size=1.7)
        ring_wave(f"SunWave{k}", tuple(p + V((0, 0, 0.08))), h, 0.5, SUN_R, 8)
        cr = mk(f"SunCrack{k}", crack(f"SunCrack{k}", SUN_R * 0.95, 7, 50 + k, 0.14), C_GOLD, 0.95, 4.0, loc=tuple(p))
        tint(cr, [(h, C_GOLDL), (h + 10, C_EMBER), (h + 34, C_SCAR)])  # 5 cools to black
        fade(cr, [(h, 1.0), (h + 30, 0.8), (h + 44, 0.0)])
        show(cr, h, h + 45)
        # 3 secondary: gold shards rise out of the crater and fall back
        for j in range(6):
            t = j * math.tau / 6 + rnd.uniform(-0.3, 0.3)
            d = V((math.cos(t), math.sin(t), 0))
            s = mk(f"SunShard{k}_{j}", shard(f"SunShard{k}_{j}", 0.35, 0.1), C_GOLD, 0.95, 3.5)
            ballistic(s, h, p + d * 0.6 + V((0, 0, 0.3)), d * rnd.uniform(1.8, 3.2) + V((0, 0, rnd.uniform(4, 6))), 20, spin=(8, 5, 0))
            fade(s, [(h, 1.0), (h + 20, 0.0)])
            show(s, h, h + 21)


def fx_gale():
    b = BEATS["WingGale"]
    D = ARENA_R
    for tag, (w, g, e), axis, gap_c in (("Gale1", (b["w1"], b["g1"], b["e1"]), "Y", 5.5), ("Gale2", (b["w2"], b["g2"], b["e2"]), "X", -6.0)):
        for side in (-1, 1):
            old = bpy.data.objects.get(f"Z_{tag}Wall{side}")       # the plain red slabs of the clip preview are replaced
            if old:
                bpy.data.objects.remove(old, do_unlink=True)
            lo, hi = (-D, gap_c - GAP_W / 2) if side < 0 else (gap_c + GAP_W / 2, D)
            ln, mid = hi - lo, (lo + hi) / 2
            if axis == "Y":
                at0, at1, rot = V((mid, D, 0)), V((mid, -D, 0)), 0.0
            else:
                at0, at1, rot = V((-D, mid, 0)), V((D, mid, 0)), rad(90)
            # 1 anticipation: dust lifts at the arena edge where the wall will start
            for j in range(4):
                u = (j + 0.5) / 4
                off = V((ln * (u - 0.5), 0, 0))
                off.rotate(__import__("mathutils").Euler((0, 0, rot)))
                pf = mk(f"{tag}Dust{side}_{j}", orb(f"{tag}Dust{side}_{j}", 0.9, seed=j), C_SAND, 0.5, 0.0, loc=tuple(at0 + off + V((0, 0, 0.4))))
                key(pf, w, sc=(0.3, 0.3, 0.15))
                key(pf, g, sc=(1.6, 1.6, 0.7))
                fade(pf, [(w, 0.0), (w + 6, 1.0), (g, 0.8), (g + 6, 0.0)])
                show(pf, w, g + 7)
            # 2 hero: the wave-shaped sand curtain rides the wall line
            cu = mk(f"{tag}Curtain{side}", curtain(f"{tag}Curtain{side}", ln, 4.2, waves=max(1, int(ln / 5))), C_SAND, 0.8, 0.6,
                    rot=(0, 0, rot))
            lip = mk(f"{tag}Lip{side}", curtain(f"{tag}Lip{side}", ln, 0.45, waves=max(1, int(ln / 5)), amp=0.35), C_GOLD, 0.85, 3.0,
                     parent=cu, loc=(0, -0.75, 3.9))
            band = mk(f"{tag}Band{side}", prism(f"{tag}Band{side}", [V((-ln / 2, 0, 0)), V((ln / 2, 0, 0)), V((ln / 2, 3.6, 0)), V((-ln / 2, 3.6, 0))],
                      V((0, 0, 0.02))), C_SAND, 0.5, 0.0, parent=cu, loc=(0, 0.2, 0.06))       # dust dragged on the floor behind it
            fade(band, [(g, 0.0), (g + 6, 1.0), (e, 0.8), (e + 6, 0.0)])
            show(band, g, e + 7)
            key(cu, g, loc=tuple(at0), sc=(1, 1, 0.3))
            key(cu, g + 4, loc=tuple(at0.lerp(at1, 4 / max(1, e - g))), sc=(1, 1, 1))
            key(cu, e, loc=tuple(at1), sc=(1, 1, 1))
            key(cu, e + 6, loc=tuple(at1), sc=(1, 1, 0.05))            # 5 collapses into dust at the far wall
            fade(cu, [(g, 0.6), (g + 4, 1.0), (e, 1.0), (e + 6, 0.0)])
            fade(lip, [(g, 0.6), (e, 1.0), (e + 4, 0.0)])
            show(cu, g, e + 7)
            show(lip, g, e + 5)
            # 3 secondary: black feather blades with a lapis edge ride the front of the curtain, spinning
            rnd = random.Random(hash(tag) % 100 + side)
            nf = max(2, int(ln / 3))
            for j in range(nf):
                x = -ln / 2 + ln * (j + 0.5) / nf
                ft = mk(f"{tag}Feather{side}_{j}", feather(f"{tag}Feather{side}_{j}", 1.9, 0.6, 0.03), C_BLACK, 0.95, 0.0, parent=cu,
                        loc=(x, -1.1, rnd.uniform(0.8, 3.6)))
                edge = mk(f"{tag}FeatherE{side}_{j}", feather(f"{tag}FeatherE{side}_{j}", 1.96, 0.28, 0.035), C_LAPIS, 0.8, 2.2, parent=ft,
                          loc=(0.05, 0, 0.01))
                sp = rnd.uniform(500, 800) * (1 if j % 2 else -1)
                key(ft, g, rot=(rad(80), 0, 0))
                key(ft, e, rot=(rad(80), rad(sp), rad(sp * 0.3)))
                show(ft, g, e + 2)
                show(edge, g, e + 2)
        # 4 impact: the curtain slams into the far edge -> dust ring
        far = V((0, -D, 0)) if axis == "Y" else V((D, 0, 0))
        for j in range(5):
            u = (j - 2) / 2
            p = far * 0.97 + (V((u * D * 0.8, 0, 0)) if axis == "Y" else V((0, u * D * 0.8, 0)))
            ring_wave(f"{tag}Slam{j}", tuple(p + V((0, 0, 0.1))), e, 0.4, 2.2, 10, rgb=C_SAND, th=0.25)


DY_CS = [V((-9, -9, 0)), V((10, -4, 0)), V((-2, 11, 0))]


def fx_dying():
    b = BEATS["DyingSun"]
    a, hit, f1 = b["a"], b["hit"], b["end"]
    top = V((0, 3.0, 14.0))
    # 1 anticipation: the sun above the arena goes into eclipse - a black disc slides over it, the corona grows
    sun = mk("DySun", orb("DySun", 2.4, seed=9), C_GOLDL, 0.95, 5.0, loc=tuple(top))
    moon = mk("DyMoon", orb("DyMoon", 2.45, seed=10), C_BLACK, 0.98, 0.0, loc=tuple(top + V((5.5, -1.0, 1.5))))
    co = mk("DyCorona", corona("DyCorona", 2.7, 0.18, 22, 2.6, 0.06), C_GOLD, 0.9, 4.0, loc=tuple(top), rot=(rad(70), 0, 0))
    key(sun, a, sc=0.6)
    key(sun, hit - 6, sc=1.15)
    key(moon, a, loc=tuple(top + V((5.5, -1.0, 1.5))))
    key(moon, hit - 4, loc=tuple(top + V((0, -0.6, 0))))
    key(co, a, sc=0.4, rot=(rad(70), 0, 0))
    key(co, hit - 2, sc=1.25, rot=(rad(70), 0, rad(90)))
    key(co, hit + 2, sc=2.2, rot=(rad(70), 0, rad(110)))
    tint(sun, [(a, C_GOLDL), (hit - 8, C_EMBER)])
    fade(sun, [(a, 1.0), (hit, 0.9), (hit + 3, 0.0)])
    fade(co, [(a, 0.3), (hit - 2, 1.0), (hit + 6, 0.0)])
    fade(moon, [(a, 1.0), (hit + 2, 1.0), (hit + 14, 0.0)])
    key(moon, hit + 14, sc=0.4)
    show(sun, a, hit + 4)
    show(co, a, hit + 7)
    show(moon, a, hit + 15)
    # the safe spots: thin gold rune rings on the ground (outline only) shrinking with the green circles
    for i, c in enumerate(DY_CS):
        rr = mk(f"DyRune{i}", rune_ring(f"DyRune{i}", 1.0, 0.035, 16), C_GOLD, 0.95, 3.0, loc=tuple(c))
        key(rr, a, sc=SAFE_R0, rot=(0, 0, 0))
        key(rr, hit, sc=SAFE_R1, rot=(0, 0, rad(180)))
        fade(rr, [(a, 1.0), (hit + 6, 1.0), (hit + 16, 0.0)])
        show(rr, a, hit + 17)
    rnd = random.Random(41)
    # 3 secondary: embers fall from the dying sun while it darkens
    for k in range(14):
        e = mk(f"DyEmber{k}", shard(f"DyEmber{k}", 0.2, 0.07), C_EMBER, 0.9, 4.0)
        fs = a + 6 + k * int((hit - a - 12) / 14)
        start = top + V((rnd.uniform(-2, 2), rnd.uniform(-2, 2), -1.5))
        ballistic(e, fs, start, V((rnd.uniform(-3, 3), rnd.uniform(-3, 3), 0)), 40, g=4.0, spin=(3, 2, 0))
        fade(e, [(fs, 1.0), (fs + 40, 0.0)])
        show(e, fs, fs + 41)
    # 4 impact: the sun bursts - rays race out over the floor, a ring runs to the edge, small flash at the centre
    for k in range(18):
        t = k * math.tau / 18 + rnd.uniform(-0.05, 0.05)
        ray = mk(f"DyRay{k}", blade(f"DyRay{k}", ARENA_R, 1.4, 0.03, root=1.0, waist=0.08), C_GOLD if k % 2 else C_EMBER, 0.85, 4.0,
                 loc=(0, 0, 0.07 + 0.002 * k), rot=(0, 0, t))
        key(ray, hit, sc=(1, 0.05, 1))
        key(ray, hit + 5, sc=(1, 1.0, 1))
        key(ray, hit + 18, sc=(0.25, 1.0, 1))                          # 5 thins out, then cools
        tint(ray, [(hit + 4, C_GOLD if k % 2 else C_EMBER), (hit + 22, C_SCAR)])
        fade(ray, [(hit, 1.0), (hit + 12, 0.85), (hit + 26, 0.0)])
        show(ray, hit, hit + 27)
    ring_wave("DyWave", (0, 0, 0.1), hit, 2.0, ARENA_R, 10, th=0.18)
    ring_wave("DyWave2", (0, 0, 0.12), hit + 2, 1.0, ARENA_R * 0.7, 10, rgb=C_LAPIS, th=0.12)
    flash("DyFlash", (0, 0, 1.0), hit, size=1.9)
    for k in range(10):                                                # the black disc crumbles into dark shards (5)
        s = mk(f"DyMoonShard{k}", shard(f"DyMoonShard{k}", 0.6, 0.22), C_BLACK, 0.95, 0.0)
        t = k * math.tau / 10
        ballistic(s, hit + 2, top + V((0, -0.6, 0)), V((math.cos(t) * 3, math.sin(t) * 3, 1.5)), 26, g=6.0, spin=(5, 3, 2))
        fade(s, [(hit + 2, 1.0), (hit + 28, 0.0)])
        show(s, hit + 2, hit + 29)


def fx_mirage():
    b = BEATS["MirageCourt"]
    RAD = 13.0
    angs = [rad(90), rad(210), rad(330)]
    posts = [V((math.cos(t) * RAD, math.sin(t) * RAD, 0)) for t in angs]
    outs = [face_yaw((0, 0, 0), p) for p in posts]
    rounds = b["rounds"]
    split = b["split"]
    rnd = random.Random(51)

    def vortex(tag, at, f):
        """blink: a sand vortex spins up and collapses (1 + 5)"""
        hx = mk(f"MirVortex{tag}", helix(f"MirVortex{tag}", 2.8, 0.6, 7.0, 2.5, 0.7), C_SAND, 0.75, 0.6, loc=tuple(at))
        hx2 = mk(f"MirVortexG{tag}", helix(f"MirVortexG{tag}", 2.2, 0.4, 6.0, 2.0, 0.22), C_GOLD, 0.8, 3.0, parent=hx, rot=(0, 0, rad(180)))
        key(hx, f - 6, sc=(0.6, 0.6, 0.2), rot=(0, 0, 0))
        key(hx, f, sc=(1.0, 1.0, 1.0), rot=(0, 0, rad(400)))
        key(hx, f + 8, sc=(0.2, 0.2, 1.3), rot=(0, 0, rad(800)))
        fade(hx, [(f - 6, 0.2), (f, 1.0), (f + 8, 0.0)])
        fade(hx2, [(f - 6, 0.2), (f, 1.0), (f + 6, 0.0)])
        show(hx, f - 6, f + 9)
        show(hx2, f - 6, f + 7)

    vortex("Start", V((0, 0, 0)), split)
    for ri, r in enumerate(rounds):
        start = split if ri == 0 else rounds[ri - 1]["hit"] + 12
        for pi in range(3):
            vortex(f"{ri}_{pi}", posts[pi], start)
    # the fakes shed sand all the time and shimmer
    fakes = [o for o in bpy.data.objects if o.name.startswith("X3_Fake")]
    f_end = b["end"]
    for gi, g in enumerate(fakes):
        for f in range(split, f_end, 4):
            key(g, f, sc=(1.0 + (0.02 if (f // 4) % 2 else -0.01), 1.0, 1.0))
        for j in range(7):
            st = mk(f"MirTrickle{gi}_{j}", blade(f"MirTrickle{gi}_{j}", 0.9, 0.08, 0.08, root=0.0, waist=0.5), C_SAND, 0.7, 0.4, parent=g,
                    rot=(rad(-90), 0, 0))
            x, y = rnd.uniform(-1.8, 1.8), rnd.uniform(-2.5, 2.5)
            ph = rnd.randint(0, 11)
            for f in range(split + ph, f_end, 12):
                key(st, f, loc=(x, y, 5.0))
                key(st, f + 11, loc=(x, y, 0.4))
            show(st, split, f_end)
    for ri, r in enumerate(rounds):
        hit, real = r["hit"], r["real"]
        # 2 hero (real only): a fan of light blades runs out through the real one's slice
        for k in range(7):
            t = outs[real] + rad(-50 + 100 * k / 6)
            bl = mk(f"MirBlade{ri}_{k}", blade(f"MirBlade{ri}_{k}", ARENA_R, 1.1, 0.05, root=0.8, waist=0.2), C_LAPIS if k % 2 else C_GOLD,
                    0.9, 4.5, loc=(0, 0, 0.12), rot=(0, 0, t))
            d0 = hit - 1 + abs(k - 3)
            key(bl, d0, sc=(1, 0.05, 1))
            key(bl, d0 + 5, sc=(1, 1.0, 1))
            key(bl, d0 + 16, sc=(0.2, 1.0, 1))                         # 5 thins + fades
            fade(bl, [(d0, 1.0), (d0 + 10, 0.9), (d0 + 20, 0.0)])
            show(bl, d0, d0 + 21)
        # 4 impact at the real one's slam: crater crack + flash
        p = posts[real] * 0.72
        flash(f"MirFlash{ri}", tuple(p + V((0, 0, 0.8))), hit, size=1.9)
        cr = mk(f"MirCrack{ri}", crack(f"MirCrack{ri}", 3.0, 7, 70 + ri, 0.15), C_GOLD, 0.95, 4.0, loc=tuple(p))
        tint(cr, [(hit, C_GOLDL), (hit + 20, C_SCAR)])
        fade(cr, [(hit, 1.0), (hit + 30, 0.0)])
        show(cr, hit, hit + 31)
        # the fakes' slam does nothing: only a puff of sand
        for pi in range(3):
            if pi != real:
                q = posts[pi] * 0.72
                for j in range(3):
                    pf = mk(f"MirPuff{ri}_{pi}_{j}", orb(f"MirPuff{ri}_{pi}_{j}", 0.8, seed=j), C_SAND, 0.55, 0.0,
                            loc=tuple(q + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.3))))
                    key(pf, hit, sc=(0.4, 0.4, 0.2))
                    key(pf, hit + 14, sc=(1.8, 1.8, 0.8))
                    fade(pf, [(hit, 1.0), (hit + 14, 0.0)])
                    show(pf, hit, hit + 15)


# ---------------------------------------------------------------- cameras + panel
def fx_cameras():
    scn = bpy.data.scenes[SCENE]
    for cn, target, off, lens in (("X_CamGame", V((0, -4, 1.2)), V((7, -17, 13)), 30), ("X_CamHigh", V((0, 1, 0)), V((0, -24, 33)), 30)):
        old = bpy.data.objects.get(cn)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        cam = bpy.data.objects.new(cn, bpy.data.cameras.new(cn))
        scn.collection.objects.link(cam)
        aim(cam, target, off, lens)
    CAM_FOR.update({"GlaiveSweep": "X_CamGame", "EclipseSweep": "X_CamHigh", "SunfallSequence": "X_CamHigh", "WingGale": "X_CamHigh",
                    "DyingSun": "X_CamHigh", "MirageCourt": "X_CamHigh"})


FX_ORDER = ["GlaiveSweep", "EclipseSweep", "SunfallSequence", "WingGale", "DyingSun", "MirageCourt"]


class SPHINXFX_OT_zones(bpy.types.Operator):
    bl_idname = "sphinxfx.zones"
    bl_label = "Toggle red zones"

    def execute(self, context):
        obs = [o for o in bpy.data.scenes[SCENE].objects if o.name.startswith(("Z_", "T_"))]
        hide = not (obs and obs[0].hide_get())
        for o in obs:
            o.hide_set(hide)
        return {"FINISHED"}


class SPHINXFX_PT_panel(bpy.types.Panel):
    bl_label = "Eclipse Sphinx: SKILL EFFECTS"
    bl_idname = "SPHINXFX_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Sphinx FX"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.45
        for k in FX_ORDER:
            col.operator("sphinx.play", text=CLIPS[k][2], icon="PLAY").clip = k
        self.layout.label(text="Space = pause / play")
        self.layout.operator("sphinxfx.zones", text="Red zones on / off (see FX clearly)", icon="HIDE_OFF")
        c2 = self.layout.column(align=True)
        c2.operator("sphinx.autocam", text="Camera: auto per skill")
        c2.operator("sphinx.cam", text="Camera: game view (close)").cam = "X_CamGame"
        c2.operator("sphinx.cam", text="Camera: high (whole arena)").cam = "X_CamHigh"
        c2.operator("sphinx.labels", text="Labels on / off")


def register_fx():
    for n in ("SPHINXFX_PT_panel", "SPHINXFX_OT_zones"):
        old = getattr(bpy.types, n, None)
        if old:
            bpy.utils.unregister_class(old)
    for cls in (SPHINXFX_OT_zones, SPHINXFX_PT_panel):
        bpy.utils.register_class(cls)


def build_fx():
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "BEZIER"
    try:
        for fn in (fx_glaive, fx_sweep, fx_sunfall, fx_gale, fx_dying, fx_mirage):
            fn()
    finally:
        prefs.keyframe_new_interpolation_type = old
    fx_cameras()
    register_fx()
    scn = bpy.data.scenes[SCENE]
    if hasattr(scn.eevee, "use_bloom"):
        scn.eevee.use_bloom = True
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT3, "Boss3_sphinx_fx.blend"), copy=True)
    return len(FX)


if not globals().get("SFX_HELPERS_ONLY"):
    n = build_fx()
    print("sphinx FX ready: N > Sphinx FX;", n, "effect objects")
