"""Soul Grimoire preview, clips 3-6 (user 2026-12-07: "ทำ animation แต่ละท่าใน blender ให้ดู").
3 Gnawing Shade (A3, DoT)   : leaps on the target's back, three quick cuts, rips away; the wounds keep burning.
4 Shadow Bind   (A3, stun)  : two shadow hands burst from the ground, tendrils wind up the body, the dancer closes its arms round it.
5 Devouring Mire(B2, area DoT): the pool spreads, three waves of claws, then a great maw rises and snaps shut.
6 Night Clap    (B2, area stun): the giant opens its arms, sweeps everyone to the middle, claps; stars over the heads.
Exec after nothing: it runs grim_skill_preview.py itself, then replaces pose(). Frames 240.. (render_range(240, 700))."""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "grim_skill_preview.py"), encoding="utf-8").read())
BASE_POSE = pose
EXTRA = []
# same shadow look but solid down to the ground (the body materials dissolve near the floor)
SOLID = fx_mat("fxSolid", "05010D", "A94DFF", 0.97, 1.0, 1.0, 3.2, 0.1)
SOLID2 = fx_mat("fxSolid2", "020006", "7A2FDC", 0.98, 1.0, 1.0, 2.4)


def keep(o, value=1.0):
    tag(o, value)
    o.visible_shadow = False
    EXTRA.append(o)
    return o


def shadow_hand(height=1.6, thick=0.2, name="hand"):
    """a forearm and clawed hand reaching out of the ground; scale the root to raise it"""
    root = empty(name)
    keep(limb(root, [(0, 0, -0.1), (0.1, 0, height * 0.45), (-0.04, -0.05, height * 0.75), (0, -0.12, height)],
              [thick * 1.3, thick * 0.8, thick * 0.65, thick], SOLID, 6))
    keep(blob(root, (0, -0.14, height + thick * 0.6), (thick * 1.2, thick, thick * 1.1), SOLID2, 1, 0.15, 3))
    r = random.Random(int(height * 100))
    for i in range(4):
        x = (i - 1.5) * thick * 0.75
        base = V((x, -0.16, height + thick))
        mid = base + V((x * 0.9, -0.1, thick * 2.0 + r.uniform(0, 0.1)))
        keep(limb(root, [base, mid, mid + V((x * 0.2, -thick * 1.8, thick * 0.7))], [thick * 0.28, thick * 0.2, 0], NEON, 4))
    return root


HANDS_BIND = [shadow_hand(0.85, 0.15, "bindhand%d" % i) for i in range(2)]
HANDS_MIRE = [shadow_hand(random.Random(i).uniform(1.2, 2.2), random.Random(i + 7).uniform(0.16, 0.26), "mire%d" % i) for i in range(15)]

TENDRILS = []
for k in range(3):
    pts, radii = [], []
    for i in range(22):
        t = i / 21
        a = k * math.tau / 3 + t * math.tau * 1.45
        rad = 0.62 - 0.14 * t
        pts.append((math.cos(a) * rad, math.sin(a) * rad, t * 1.75))
        radii.append(0.1 * (1 - t) + 0.025 if i < 21 else 0)
    root = empty("tendril%d" % k, None, (0.5, 0, 0))
    keep(limb(root, pts, radii, SOLID2, 5))
    keep(limb(root, [(x * 1.12, y * 1.12, z + 0.03) for x, y, z in pts], [r * 0.22 for r in radii], NEON, 3))
    TENDRILS.append(root)

WOUNDS = empty("wounds")
for i, (dx, tilt) in enumerate(((-0.16, 0.34), (0.02, 0.3), (0.2, 0.26))):
    keep(limb(WOUNDS, [(dx - tilt, -0.5, 1.52), (dx, -0.55, 1.2), (dx + tilt, -0.5, 0.88)], [0, 0.05, 0], NEON, 4))


def stars(n):
    out = []
    for i in range(n):
        o = blob(None, (0, 0, 0), (0.09, 0.09, 0.14), NEON if i % 2 else WHITE, 1, 0.35, i)
        keep(o)
        out.append(o)
    return out


STARS = [stars(5) for _ in range(3)]

MAW = empty("maw", None, (1.4, 0, 0))
JAWS = []
for s in (-1, 1):
    jaw = empty("jaw%d" % (s + 1), MAW, (s * 2.2, 0, 0))
    pts = []
    for i in range(11):
        a = -1.25 + 2.5 * i / 10
        pts.append(V((-s * (1 - math.cos(a)) * 1.9, math.sin(a) * 2.1, 0.15)))
    keep(limb(jaw, [p + V((s * 0.15, 0, 0)) for p in pts], [0.12] + [0.34] * 9 + [0.12], SOLID2, 6))
    for i, p in enumerate(pts[1:-1]):
        long = 1.5 if i % 2 else 1.0
        keep(limb(jaw, [p + V((0, 0, 0.2)), p + V((-s * 0.18, 0, long * 0.7 + 0.2)), p + V((-s * 0.55, 0, long + 0.35))],
                  [0.17, 0.09, 0], NEON if i % 3 == 0 else SOLID, 4))
    JAWS.append((jaw, s))

CLAP_V = keep(ring(1.0, 0.12, WHITE), 0)
CLAP_V.rotation_euler = (math.radians(90), 0, math.radians(35))
CLAP_V2 = keep(ring(1.0, 0.3, SLASH), 0)
CLAP_V2.rotation_euler = (math.radians(90), 0, math.radians(35))
PULL = [keep(crescent("pull%d" % i, 3.2, 0.35, 110, SLASH), 0) for i in range(3)]
for o in PULL:
    o.rotation_euler = (math.radians(90), 0, 0)
M_SMOKE = [shards(10, SMOKE, 40 + i) for i in range(3)]


def hide_extra():
    for o in EXTRA:
        o.hide_render = True
    for g in M_SMOKE:
        for o in g:
            o.hide_render = True


def show(root, value):
    for o in tree(root):
        if o.type == "MESH":
            o.hide_render = value <= 0.01
            o["fx"] = float(value)


def common(f, end, big):
    hide_all()
    hide_extra()
    set_fx(caster_circle, keys(f, [(0, 0.0), (6, 1.0), (end * 0.55, 0.5), (end - 8, 0.0)]))
    caster_circle.rotation_euler = (0, 0, -f * 0.04)
    rot(spell_book, (35, math.sin(f * 0.18) * 5, -20))
    spell_book.location = (CX + 0.75, -0.55, 1.55 + 0.08 * math.sin(f * 0.2) + keys(f, [(0, 0.0), (8, 0.35), (end * 0.6, 0.25), (end - 6, 0.0)]))
    for d in (d1, d2, d3):
        for o in tree(d):
            if o.type == "MESH":
                o.hide_render = (d is not d1) and not big
    if big:
        h_glow.hide_render = True
        set_fx(hunter, 0)
        for o in H_FLAMES:
            o.hide_render = True
    else:
        set_fx(giant, 0)
        for o in G_FLAMES:
            o.hide_render = True


def dancer(f, value, pos, scale, yaw, lean, armR, armL):
    set_fx(hunter, value)
    hunter.location = pos
    hunter.scale = (scale, scale, scale)
    rot(hunter, (0, 0, yaw))
    rot(child(hunter, "body"), (lean * 0.45, 0, 0))
    rot(child(hunter, "head"), (lean * 0.35, 0, 0))
    for n, a in (("armR", armR), ("armL", armL)):
        child(hunter, n).scale = (1.3, 1.3, 1.3)
        rot(child(hunter, n), a)
    flames(H_FLAMES, f, value * 0.9)
    h_glow.location = (pos[0], pos[1], 0.0)
    h_glow.scale = (1.4, 1.4, 1)
    h_glow["fx"], h_glow.hide_render = float(value), value <= 0.01
    sum_light.location = (pos[0], pos[1] - 0.8, 2.0)
    sum_light.data.energy = 130 * value


def ring_pulse(o, f, start, centre, size, life):
    a = f - start
    if 0 <= a < life:
        k = ease(a / life)
        o.hide_render = False
        o.location = centre
        o.scale = (0.3 + size * k, 0.3 + size * k, 1 if abs(o.rotation_euler.x) < 0.1 else 0.3 + size * k)
        o["fx"] = 1 - k


def small_flash(f, start, where, size):
    a = f - start
    if 0 <= a < 3:
        flash.hide_render = False
        flash.location = where
        flash.scale = (size * (1 + 0.4 * a),) * 3
        flash["fx"] = 1 - a / 3


def jolt(f, table, life=6):
    return sum(max(0, 1 - (f - h) / life) * p for h, p in table if f >= h)


def star_ring(group, f, centre, value):
    for i, o in enumerate(group):
        a = f * 0.22 + i / len(group) * math.tau
        o.location = V(centre) + V((math.cos(a) * 0.55, math.sin(a) * 0.55, math.sin(a * 2) * 0.08))
        o.rotation_euler = (0, 0, a * 2)
        o.hide_render = value <= 0.01
        o["fx"] = float(value)


# ---------------------------------------------------------------- 3 Gnawing Shade
def clip3(f):
    common(f, 110, False)
    set_fx(target_circle, keys(f, [(2, 0.0), (10, 0.9), (50, 0.5), (66, 0.0)]))
    target_circle.rotation_euler = (0, 0, f * 0.06)
    vis = keys(f, [(5, 0.0), (13, 1.0), (62, 1.0), (74, 0.0)])
    pos = keys(f, [(5, (3.4, 0.2, 0.2)), (13, (3.0, 0.1, 0.4)), (19, (1.15, -0.35, 1.05)), (50, (1.1, -0.35, 1.0)),
                   (56, (2.6, -0.3, 1.5)), (74, (3.3, 0, 1.9))])
    shiver = math.sin(f * 2.3) * 0.07 if 22 <= f <= 48 else 0
    dancer(f, vis, (pos[0] + shiver, pos[1], pos[2]), 1.0, keys(f, [(5, -75), (19, -55), (56, -70)]),
           keys(f, [(12, -15), (20, 35), (48, 40), (53, -30), (70, -10)]),
           keys(f, [(14, (-40, -90, 0)), (22, (-60, -100, 10)), (25, (-85, 20, -45)), (30, (-70, -80, 0)), (40, (-60, -100, 10)),
                    (43, (-85, 20, -45)), (50, (-80, 10, -40)), (57, (20, -100, 20))]),
           keys(f, [(14, (-40, 90, 0)), (25, (-60, 100, -10)), (31, (-60, 105, -10)), (34, (-85, -20, 45)), (40, (-70, 80, 0)),
                    (46, (-80, -10, 40)), (50, (-80, -10, 40)), (57, (20, 100, -20))]))
    chest = (0.5, -0.6, 1.2)
    swipe(S1, f, 24, chest, -40, 115, 7, 0.85)
    swipe(S2, f, 33, chest, 220, -115, 7, 0.85)
    swipe(X1, f, 42, chest, 60, 100, 7, 0.6)
    burst(SP1, chest, f - 25, 9, 1.2)
    burst(SP2, chest, f - 34, 9, 1.2)
    burst(SP3, chest, f - 54, 18, 2.4, 2.0, 1.2)
    swipe(X2, f, 53, chest, 20, 130, 10, 0.9)
    small_flash(f, 54, chest, 0.22)
    # wounds stay and tick: the damage over time
    w = keys(f, [(24, 0.0), (28, 1.0), (96, 0.9), (108, 0.0)])
    recoil(d1, (0.5, 0, 0), f, [(25, 0.6), (34, 0.6), (43, 0.7), (54, 1.6), (72, 0.35), (84, 0.35), (96, 0.35)])
    WOUNDS.location = d1.location
    WOUNDS.rotation_euler = d1.rotation_euler
    show(WOUNDS, w * (0.55 + 0.45 * abs(math.sin(f * 0.26))) if w > 0 else 0)
    for g, start in zip(M_SMOKE, (66, 78, 90)):
        burst(g, (0.5, -0.5, 1.3), f - start, 14, 0.8, -1.2, 2.2)
    ring_pulse(shock1, f, 72, (0.5, 0, 0.02), 1.3, 12)
    ring_pulse(shock2, f, 84, (0.5, 0, 0.02), 1.3, 12)
    hit_light.location = (0.4, -1.0, 1.5)
    hit_light.data.energy = jolt(f, ((25, 130), (34, 130), (43, 130), (54, 350), (72, 90), (84, 90), (96, 90)))
    look((-1.2, -12.2, 4.8), (-0.6, 0, 1.55), jolt(f, ((25, 0.04), (34, 0.04), (43, 0.05), (54, 0.13))), f)


# ---------------------------------------------------------------- 4 Shadow Bind
def clip4(f):
    common(f, 115, False)
    set_fx(target_circle, keys(f, [(2, 0.0), (10, 1.0), (96, 0.8), (112, 0.0)]))
    target_circle.rotation_euler = (0, 0, -f * 0.05)
    for i, (h, s) in enumerate(zip(HANDS_BIND, (-1, 1))):
        g = keys(f - i * 4, [(12, 0.0), (18, 1.15), (24, 0.95), (96, 0.95), (108, 0.0)])
        h.location = (0.5 + s * 0.72, -0.2, 0)
        h.rotation_euler = (math.radians(-8), math.radians(-s * keys(f - i * 4, [(18, 8), (26, 34)])), 0)
        h.scale = (g, g, g)
        show(h, 1.0 if g > 0.02 else 0)
    wind = keys(f, [(26, 0.0), (46, 1.0), (58, 1.0), (96, 1.0), (108, 0.0)])
    squeeze = keys(f, [(46, 1.12), (58, 0.86), (66, 0.92)])
    for k, t in enumerate(TENDRILS):
        t.scale = (squeeze, squeeze, max(0.02, wind))
        t.rotation_euler = (0, 0, f * 0.012)
        show(t, 1.0 if wind > 0.03 else 0)
    vis = keys(f, [(34, 0.0), (46, 1.0), (80, 1.0), (96, 0.0)])
    dancer(f, vis, keys(f, [(34, (1.5, 0.5, -1.6)), (50, (1.15, 0.35, 0.35)), (58, (0.95, 0.15, 0.3)), (96, (1.2, 0.3, 0.9))]),
           1.15, -55, keys(f, [(40, -20), (50, -30), (58, 28), (80, 20)]),
           keys(f, [(40, (-20, -100, 0)), (50, (-35, -115, 0)), (58, (-85, 25, -60)), (84, (-85, 25, -60)), (96, (-30, -40, 0))]),
           keys(f, [(40, (-20, 100, 0)), (50, (-35, 115, 0)), (58, (-85, -25, 60)), (84, (-85, -25, 60)), (96, (-30, 40, 0))]))
    small_flash(f, 58, (0.5, -0.6, 1.2), 0.25)
    burst(SP1, (0.5, 0, 0.3), f - 16, 12, 1.4)
    burst(SP3, (0.5, -0.5, 1.2), f - 58, 16, 2.0, 1.0, 1.1)
    ring_pulse(shock1, f, 16, (0.5, 0, 0.02), 1.6, 12)
    ring_pulse(shock2, f, 58, (0.5, 0, 0.02), 2.2, 14)
    stun = keys(f, [(58, 0.0), (62, 1.0), (102, 1.0), (112, 0.0)])
    star_ring(STARS[0], f, (0.5, 0, 2.45), stun)
    recoil(d1, (0.5, 0, 0), f, [(18, 0.5), (58, 1.0)])
    hit_light.location = (0.4, -1.0, 1.5)
    hit_light.data.energy = jolt(f, ((16, 150), (58, 380)), 8)
    look((-1.2, -12.2, 4.8), (-0.6, 0, 1.5), jolt(f, ((16, 0.06), (58, 0.13))), f)


# ---------------------------------------------------------------- 5 Devouring Mire
def clip5(f):
    common(f, 135, True)
    set_fx(big_circle, keys(f, [(0, 0.0), (10, 1.0), (116, 0.7), (130, 0.0)]))
    big_circle.rotation_euler = (0, 0, f * 0.025)
    pool_o.hide_render = False
    ps = keys(f, [(4, 0.1), (24, 1.45), (116, 1.5), (132, 0.1)])
    pool_o.location = (1.4, 0, 0.0)
    pool_o.scale = (ps, ps, 1)
    pool_o["fx"] = keys(f, [(4, 0.0), (12, 1.0), (122, 1.0), (133, 0.0)])
    # the horned giant watches from the back edge of the pool
    g = keys(f, [(8, 0.0), (24, 1.0), (108, 1.0), (126, 0.0)])
    set_fx(giant, g)
    giant.location = (3.4, 3.6, keys(f, [(8, -4.0), (30, -1.5), (104, -1.5), (128, -4.6)]))
    giant.scale = (1.2, 1.2, 1.2)
    rot(giant, (0, 0, -30))
    rot(child(giant, "armL"), keys(f, [(20, (0, 20, 0)), (34, (-70, 40, 0)), (84, (-70, 40, 0)), (92, (-20, -15, 30))]))
    rot(child(giant, "armR"), keys(f, [(20, (0, -20, 0)), (34, (-70, -40, 0)), (84, (-70, -40, 0)), (92, (-20, 15, -30))]))
    rot(child(giant, "body"), (keys(f, [(80, -8), (92, 18)]), 0, 0))
    flames(G_FLAMES, f, g * 0.8)
    spots = random.Random(5)
    for i, h in enumerate(HANDS_MIRE):
        wave = i % 3
        start = 24 + wave * 18 + spots.randint(0, 5)
        a, r = i / 15 * math.tau + wave, spots.uniform(1.2, 3.7)
        up = keys(f, [(start, 0.0), (start + 5, 1.1), (start + 10, 0.9), (start + 16, 0.0)])
        h.location = (1.4 + math.cos(a) * r, math.sin(a) * r, 0)
        h.rotation_euler = (math.radians(spots.uniform(-20, 20) + 25 * math.sin((f - start) * 0.5)), math.radians(spots.uniform(-25, 25)),
                            spots.uniform(-0.8, 0.8))
        h.scale = (up, up, up)
        show(h, 1.0 if up > 0.02 else 0)
    jaw_up = keys(f, [(76, 0.0), (86, 1.0), (104, 1.0), (114, 0.0)])
    close = keys(f, [(84, 0.0), (90, -0.12), (95, 1.0), (104, 1.0)])
    MAW.location = (1.4, 0, keys(f, [(76, -2.4), (86, 0.55), (104, 0.55), (114, -2.6)]))
    for jaw, s in JAWS:
        jaw.location = (s * (3.1 - 2.4 * close), 0, 0)
        jaw.rotation_euler = (0, math.radians(-s * (28 - 28 * close)), 0)
        jaw.scale = (1, 1, 1.45)
    show(MAW, 1.0 if jaw_up > 0.02 else 0)
    small_flash(f, 95, (1.4, -0.4, 1.4), 0.4)
    burst(SP3, (1.4, -0.3, 1.5), f - 95, 22, 3.6, 2.5, 1.8)
    ring_pulse(shock3, f, 95, (1.4, 0, 0.03), 5.0, 20)
    for g_, start in zip(M_SMOKE, (34, 56, 100)):
        burst(g_, (1.4, 0, 0.4), f - start, 24, 3.0, -1.6, 4.0)
    ticks = [(30, 0.7), (48, 0.7), (66, 0.7), (95, 2.2), (116, 0.4)]
    recoil(d1, (0.5, 0, 0), f, ticks)
    recoil(d2, (2.3, -1.5, 0), f, ticks)
    recoil(d3, (1.3, 2.0, 0), f, ticks)
    hit_light.location = (1.2, -0.8, 1.4)
    hit_light.data.energy = jolt(f, ((30, 150), (48, 150), (66, 150), (95, 800)), 8)
    sum_light.location = (3.2, 2.0, 2.0)
    sum_light.data.energy = 300 * g
    look((-1.6, -20.0, 10.2), (0.4, 0.4, 1.9), jolt(f, ((30, 0.06), (48, 0.06), (66, 0.06), (95, 0.28)), 8), f)


# ---------------------------------------------------------------- 6 Night Clap
def clip6(f):
    common(f, 125, True)
    set_fx(big_circle, keys(f, [(0, 0.0), (10, 1.0), (96, 0.7), (118, 0.0)]))
    big_circle.rotation_euler = (0, 0, -f * 0.025)
    pool_o.hide_render = False
    ps = keys(f, [(2, 0.1), (16, 1.0), (100, 1.05), (120, 0.1)])
    pool_o.location = (2.6, 1.9, 0.0)
    pool_o.scale = (ps, ps, 1)
    pool_o["fx"] = keys(f, [(2, 0.0), (10, 1.0), (110, 1.0), (122, 0.0)])
    g = keys(f, [(8, 0.0), (22, 1.0), (96, 1.0), (118, 0.0)])
    set_fx(giant, g)
    z = keys(f, [(8, -4.4), (30, 0.0), (94, 0.0), (120, -4.6)])
    giant.location = (2.6, 1.9, z)
    giant.scale = (1.25, 1.25, 1.25)
    rot(giant, (0, 0, -34))
    lean = keys(f, [(28, -6), (44, -18), (62, 8), (66, 30), (84, 26), (100, 0)])
    rot(child(giant, "body"), (lean * 0.4, 0, 0))
    rot(child(giant, "head"), (lean * 0.5, 0, 0))
    rot(child(giant, "armL"), keys(f, [(26, (0, 20, 0)), (42, (-55, 85, -35)), (50, (-60, 92, -40)), (62, (-70, 30, 10)),
                                         (66, (-72, -25, 62)), (86, (-72, -22, 58)), (102, (0, 20, 0))]))
    rot(child(giant, "armR"), keys(f, [(26, (0, -20, 0)), (42, (-55, -85, 35)), (50, (-60, -92, 40)), (62, (-70, -30, -10)),
                                         (66, (-72, 25, -62)), (86, (-72, 22, -58)), (102, (0, -20, 0))]))
    flames(G_FLAMES, f, g * 0.85)
    # everyone is swept to the middle, then the clap
    centre = (1.3, -0.2)
    k = keys(f, [(46, 0.0), (65, 1.0)])
    hold = keys(f, [(46, 0.0), (65, 1.0)])
    for d, base, off in ((d1, (0.5, 0.0), (-0.7, -0.1)), (d2, (2.3, -1.5), (0.35, -0.65)), (d3, (1.3, 2.0), (0.45, 0.5))):
        x = base[0] + (centre[0] + off[0] - base[0]) * hold
        y = base[1] + (centre[1] + off[1] - base[1]) * hold
        recoil(d, (x, y, 0), f, [(66, 2.0)])
        if 48 < f < 64:
            d.rotation_euler = (0, math.radians(14 * math.sin(f * 0.9)), 0)
    for i, o in enumerate(PULL):
        a = f - (46 + i * 5)
        if 0 <= a < 12:
            t = a / 12
            o.hide_render = False
            o.location = (centre[0], centre[1], 0.1)
            o.rotation_euler = (0, 0, math.radians(i * 120 + 200 * t))
            o.scale = (1.35 - t, 1.35 - t, 1)
            o["fx"] = float(math.sin(math.pi * t))
    CLAP_V.location = CLAP_V2.location = (centre[0], centre[1], 1.5)
    ring_pulse(CLAP_V, f, 66, (centre[0], centre[1], 1.5), 3.6, 14)
    ring_pulse(CLAP_V2, f, 67, (centre[0], centre[1], 1.5), 2.8, 16)
    ring_pulse(shock3, f, 66, (centre[0], centre[1], 0.03), 5.6, 22)
    ring_pulse(shock1, f, 68, (centre[0], centre[1], 0.05), 4.2, 16)
    small_flash(f, 66, (centre[0], centre[1] - 0.3, 1.5), 0.45)
    burst(SP3, (centre[0], centre[1], 1.5), f - 66, 20, 4.2, 1.0, 1.9)
    burst(SMK, (centre[0], centre[1], 0.4), f - 66, 28, 3.6, -0.8, 5.0)
    stun = keys(f, [(68, 0.0), (74, 1.0), (108, 1.0), (122, 0.0)])
    for group, d in zip(STARS, (d1, d2, d3)):
        star_ring(group, f, (d.location.x, d.location.y, 2.45), stun)
    hit_light.location = (centre[0], centre[1] - 0.8, 1.5)
    hit_light.data.energy = jolt(f, ((66, 850),), 9)
    sum_light.location = (2.4, 0.2, 2.5 + z)
    sum_light.data.energy = 300 * g
    look((-1.6, -20.0, 10.2), (0.4, 0.4, 2.5), jolt(f, ((66, 0.3),), 9), f)


CLIPS = [(105, None), (135, None), (110, clip3), (115, clip4), (135, clip5), (125, clip6)]


def pose(frame):
    start = 0
    for length, fn in CLIPS:
        if frame < start + length:
            if fn:
                fn(frame - start)
            else:
                hide_extra()
                BASE_POSE(frame)
            return
        start += length
