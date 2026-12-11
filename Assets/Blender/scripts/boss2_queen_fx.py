"""
Aetherspire Online - Floor 2 boss MIST WING QUEEN: SKILL EFFECTS preview (user 2026-12-11: "ทำต่อเลยให้ฉันดูก่อนนะ").
The first in-game pass (QueenFXClient) drew plain parts / particles from code and skipped the skill standard (no Blender preview, no
mesh kit). This redoes every effect the way the weapon skills are made (.claude/skills/anim-vfx-standard): a design brief, a MESH hero
shape, all 5 stages, size caps, preview first. Builds on the approved clip scene (boss2_queen_anims.py) so every effect runs on the real
boss motion at the real game size. Copies the METHOD of the sphinx preview (boss3_sphinx_fx.py), never its look.

Theme of the boss (concept E3): pale glassy mantis queen, cyan mist, lotus-pink petals, silk-thin glowing scythes, gold eyes.
Colour family = pale cyan mist + lotus pink (+ a touch of gold only on the eyes / flashes).

DESIGN BRIEF (verb / hero shape / hierarchy / timeline / readability)
  Twin Scythe (basic, light)  verb CUT       hero = two hair-thin SILK SLASH arcs (cyan thread + pink inner thread), right then left;
                                             light gathers on each scythe tip -> silk arc -> lotus petals flicked off the arc ->
                                             a small cross spark where the two arcs cross -> the threads unravel into drifting fibres
  Gale Pursuit (skill)        verb BLOW      hero = three standing MIST FRONTS (curved wind walls, low) racing down the cone, one per wing
                                             beat; mist motes pulled into the wings -> fronts + petals blown along -> they break into mist
                                             puffs at the cone's end; the 2nd cone re-aims (same look)
  Lotus Pounce (skill)        verb CRUSH     hero = a big LOTUS that blooms flat on the landing spot while she flies, then SNAPS SHUT like
                                             jaws when she lands; takeoff gust -> bloom -> snap + double shockwave + water-glass splash ->
                                             the petals fall open and drift away
  Mirage Grid (skill)         verb SLICE     hero = a mist clone dashes each line drawing a SILK BLADE LINE behind it; a pale flash at the
                                             line's end -> the line splits into fragments + petals; wave 2 crosses wave 1 (same look)
  Moonveil Drift (ult)        verb RAIN      hero = a pale CRESCENT MOON grows above the arena while mist rises at the edge; the safe circles
                                             are bare floor + a thin WHITE edge ring (no fill, user rule); then moonlight spears rain on the
                                             arena (not in the circles) -> ripples where they land -> spears shatter into motes, petals
                                             settle in the safe circles
Readability: everything stays low or thin, nothing opaque faces the camera over the player; flashes <= 1.9 m (5.4 studs).

Run (Blender MCP):
  import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
  exec(open(r"<repo>/Assets/Blender/scripts/boss2_queen_fx.py", encoding="utf-8").read(), {})
Side panel N > "Queen FX": one Play button per skill, red zones on/off, game / high cameras.
"""
import bpy, math, os, random
from mathutils import Vector, Euler

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_queen_anims.py"), encoding="utf-8").read(), globals())
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_sphinx_fx.py"), encoding="utf-8").read()
_a = _src.index("# ---------------------------------------------------------------- mesh builders")
_b = _src.index("# ---------------------------------------------------------------- object + material")
exec(_src[_a:_b], globals())                                    # the shared mesh builders only (crescent, arc_band, blade, orb, ...)
V = Vector
rad = math.radians
FX = []

C_MIST = (0.55, 1.0, 0.95)
C_CYAN = (0.2, 0.85, 1.0)
C_PALE = (0.86, 0.98, 1.0)
C_PINK = (1.0, 0.42, 0.68)
C_PINKL = (1.0, 0.76, 0.88)
C_GOLD = (1.0, 0.82, 0.35)
C_WHITE = (1.0, 1.0, 1.0)
EMIT_K = 0.3


# ---------------------------------------------------------------- new builders for this boss
def petal(name, length, width, thick, cup=0.0):
    """a lotus petal lying flat, base at the origin, tip along -Y (a pointed oval, optionally cupped up at the sides)"""
    n = 8
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append(V((width * 0.5 * math.sin(math.pi * u) ** 0.75, -length * u, cup * math.sin(math.pi * u))))
    for i in range(n - 1, 0, -1):
        u = i / n
        pts.append(V((-width * 0.5 * math.sin(math.pi * u) ** 0.75, -length * u, cup * math.sin(math.pi * u))))
    return prism(name, pts, V((0, 0, thick)))


def arc_wall(name, ang, h, n=24, curl=0.0):
    """a standing curved wind wall of radius 1 (scale XY = radius), centred on the front (-Y); the top leans outward"""
    vs, fs = [], []
    rows = 4
    for j in range(rows + 1):
        v = j / rows
        for i in range(n + 1):
            u = i / n
            t = rad(-ang / 2 + ang * u)
            r = 1.0 + curl * v * v
            env = math.sin(math.pi * u) ** 0.5                        # lower at both ends
            vs.append(V((math.sin(t) * r, -math.cos(t) * r, h * v * (0.35 + 0.65 * env))))
    for j in range(rows):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append([a, a + 1, a + n + 2, a + n + 1])
    return me_from(name, vs, fs)


def bar(name, width, thick):
    """a thin flat bar from y=0 to y=-1 (scale Y = length)"""
    return prism(name, [V((-width / 2, 0, 0)), V((width / 2, 0, 0)), V((width / 2, -1, 0)), V((-width / 2, -1, 0))], V((0, 0, thick)))


# ---------------------------------------------------------------- object + material + key helpers (same method as the sphinx)
def fx_mat(name, rgb, alpha=0.95, emit=2.0):
    emit *= EMIT_K
    m = flat_mat("FX2_" + name, rgb, min(alpha, 0.99), emit)
    m["emit0"] = emit
    return m


def mk(name, me, rgb, alpha=0.95, emit=2.0, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    ob = new_ob("FX2_" + name, me, parent=parent, loc=loc)
    ob.rotation_euler = rot
    ob.data.materials.append(fx_mat(name, rgb, alpha, emit))
    FX.append(ob)
    return ob


def fade(ob, keys):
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


def show(ob, a, b):
    vis(ob, [(a, b)])


def local_of(part, world_pt):
    return V(world_pt) - PIVOT[O[part].name]


def ballistic(ob, f0, p0, vel, frames, g=9.0, spin=(0, 0, 0), floor=0.05):
    for k in range(0, frames + 1, 2):
        t = k / FPS
        p = V(p0) + V(vel) * t + V((0, 0, -0.5 * g * t * t))
        p.z = max(p.z, floor)
        key(ob, f0 + k, loc=tuple(p), rot=(spin[0] * t, spin[1] * t, spin[2] * t))


def flash(name, at, f, size=1.4, rgb=C_PALE, life=3):
    """an instant star flash (<= 1.9 m, <= 0.12 s)"""
    ob = mk(name, corona(name, size * 0.22, size * 0.1, 6, size * 0.78, 0.02, seed=hash(name) % 97), rgb, 0.95, 6.0, loc=at,
            rot=(rad(90), 0, rad(random.uniform(0, 45))))
    key(ob, f - 1, sc=0.3)
    key(ob, f, sc=1.0)
    key(ob, f + life, sc=1.15)
    fade(ob, [(f, 1.0), (f + life, 0.0)])
    show(ob, f - 1, f + life + 1)
    return ob


def ring_wave(name, at, f, r0, r1, frames, rgb=C_MIST, th=0.1):
    ob = mk(name, rune_ring(name, 1.0, th, 0, z=0.0), rgb, 0.85, 3.0, loc=at)
    key(ob, f, sc=r0)
    key(ob, f + frames, sc=r1)
    fade(ob, [(f, 1.0), (f + frames, 0.0)])
    show(ob, f, f + frames + 1)
    return ob


def puff(name, at, f, r0, r1, frames, rgb=C_MIST, alpha=0.45):
    """a soft low mist puff (squashed faceted orb)"""
    ob = mk(name, orb(name, 1.0, seed=hash(name) % 50), rgb, alpha, 0.6, loc=at)
    key(ob, f, sc=(r0, r0, r0 * 0.45))
    key(ob, f + frames, sc=(r1, r1, r1 * 0.45))
    fade(ob, [(f, 1.0), (f + frames, 0.0)])
    show(ob, f, f + frames + 1)
    return ob


def scythe_tip(sx):
    return WRIST[sx] + P(sx * 0.35, -0.75, -2.1)


# ---------------------------------------------------------------- the effects, one per skill
def fx_twin():
    b = BEATS["TwinScythe"]
    rnd = random.Random(7)
    for tag, sx, hit, a0, a1 in (("R", 1, b["hit1"], 38, -14), ("L", -1, b["hit2"], -38, 14)):
        part = f"Arm{tag}_Low"
        # 1 anticipation: light gathers on the scythe tip while it is raised
        g = mk(f"TwGather{tag}", orb(f"TwGather{tag}", 0.16), C_PALE, 0.9, 5.0, parent=O[part], loc=local_of(part, scythe_tip(sx)))
        key(g, hit - 9, sc=0.2)
        key(g, hit - 2, sc=1.4)
        key(g, hit + 1, sc=0.3)
        fade(g, [(hit - 9, 0.3), (hit - 2, 1.0), (hit + 1, 0.0)])
        show(g, hit - 9, hit + 2)
        # 2 hero: a hair-thin silk slash arc (cyan thread outside, pink thread inside) sweeps across the front
        arc = mk(f"TwSilk{tag}", arc_band(f"TwSilk{tag}", ARC_L * 0.86, 0.09, ARC_A, 0.03, n=24), C_CYAN, 0.95, 5.0, loc=(0, 0, 1.6 if sx > 0 else 1.35))
        inner = mk(f"TwSilkIn{tag}", arc_band(f"TwSilkIn{tag}", ARC_L * 0.72, 0.05, ARC_A * 0.8, 0.03, n=20), C_PINK, 0.9, 4.0, parent=arc)
        outer = mk(f"TwSilkGlow{tag}", arc_band(f"TwSilkGlow{tag}", ARC_L * 0.86, 0.4, ARC_A * 0.9, 0.01, n=24), C_MIST, 0.3, 1.5, parent=arc)
        key(arc, hit - 3, rot=(0, rad(-8 * sx), rad(a0)), sc=(0.9, 0.9, 1))
        key(arc, hit + 1, rot=(0, rad(-8 * sx), rad((a0 + a1) / 2 + a1 * 0.4)), sc=(1.0, 1.0, 1))
        key(arc, hit + 9, rot=(0, rad(-8 * sx), rad(a1)), sc=(1.06, 1.06, 1))
        fade(arc, [(hit - 3, 0.5), (hit, 1.0), (hit + 6, 0.7), (hit + 10, 0.0)])
        fade(inner, [(hit - 3, 0.5), (hit, 1.0), (hit + 5, 0.0)])
        fade(outer, [(hit - 2, 0.0), (hit, 1.0), (hit + 6, 0.0)])
        for o in (arc, inner, outer):
            show(o, hit - 3, hit + 11)
        # 3 secondary: lotus petals flicked off along the arc
        for k in range(5):
            t = rad(-ARC_A / 2 + ARC_A * (k + 0.5) / 5)
            d = V((math.sin(t), -math.cos(t), 0))
            pe = mk(f"TwPetal{tag}{k}", petal(f"TwPetal{tag}{k}", 0.34, 0.2, 0.02, cup=0.04), C_PINKL if k % 2 else C_PINK, 0.95, 2.0)
            ballistic(pe, hit, d * ARC_L * 0.8 + V((0, 0, 1.4)), d * rnd.uniform(1.5, 2.6) + V((-d.y * sx * 1.2, d.x * sx * 1.2, rnd.uniform(0.8, 1.6))),
                      18, g=2.5, spin=(5, 7, 3))
            fade(pe, [(hit, 1.0), (hit + 12, 0.8), (hit + 18, 0.0)])
            show(pe, hit, hit + 19)
        # 5 dissipation: the silk unravels into drifting fibres
        for k in range(7):
            t = rad(-ARC_A / 2 + ARC_A * (k + 0.5) / 7)
            d = V((math.sin(t), -math.cos(t), 0))
            fb = mk(f"TwFibre{tag}{k}", bar(f"TwFibre{tag}{k}", 0.03, 0.02), C_CYAN, 0.8, 3.0, rot=(0, 0, t + rad(90)))
            fb.scale = (1, 0.7, 1)
            ballistic(fb, hit + 6, d * ARC_L * 0.86 + V((0, 0, 1.5)), d * 0.6 + V((0, 0, 0.3)), 16, g=1.2, spin=(2, 3, 1))
            fade(fb, [(hit + 6, 1.0), (hit + 22, 0.0)])
            show(fb, hit + 6, hit + 23)
    # 4 impact: a small cross spark where the two arcs cross (on the 2nd slash)
    flash("TwCross", (0, -ARC_L * 0.72, 1.45), b["hit2"], size=1.3, rgb=C_PALE)
    flash("TwSpark1", (0.35, -ARC_L * 0.8, 1.6), b["hit1"], size=0.9, rgb=C_MIST)


def fx_gale():
    b = BEATS["GalePursuit"]
    yaw2 = face_yaw((0, 0, 0), V((9, -6, 0)))
    rnd = random.Random(13)
    for tag, a, h, yaw in (("1", b["a1"], b["h1"], 0.0), ("2", b["a2"], b["h2"], yaw2)):
        # 1 anticipation: mist motes are pulled into the four wings while she rears up
        for sx, s in ((-1, "L"), (1, "R")):
            part = f"Wing{s}_Fore"
            base = local_of(part, WING_BASE[("F", sx)])
            for k in range(5):
                m = mk(f"GlMote{tag}{s}{k}", orb(f"GlMote{tag}{s}{k}", 0.12, seed=k), C_MIST, 0.9, 3.0, parent=O[part])
                st = base + V((sx * rnd.uniform(2.0, 4.0), rnd.uniform(-1, 2), rnd.uniform(0.5, 2.5)))
                fs = a + 1 + k * 2
                key(m, fs, loc=tuple(st), sc=1.0)
                key(m, fs + 9, loc=tuple(base + V((sx * 1.2, 0.3, 0.8))), sc=0.3)
                fade(m, [(fs, 0.0), (fs + 3, 1.0), (fs + 9, 0.0)])
                show(m, fs, fs + 10)
        # 2 hero: three standing mist fronts (one per wing beat) race down the cone
        org = V(fwd(yaw)) * 1.5
        for k in range(3):
            fs = h - 2 + k * 3
            fr = mk(f"GlFront{tag}{k}", arc_wall(f"GlFront{tag}{k}", CONE_A * 0.92, 1.5 - 0.25 * k), C_MIST, 0.4 - 0.08 * k, 1.4, loc=tuple(org),
                    rot=(0, 0, yaw))
            edge = mk(f"GlFrontE{tag}{k}", arc_band(f"GlFrontE{tag}{k}", 1.0, 0.02, CONE_A * 0.9, 0.01, n=24), C_PALE, 0.9, 4.0, parent=fr,
                      loc=(0, 0, 0.03))
            key(fr, fs, sc=(1.5, 1.5, 0.5))
            key(fr, fs + 5, sc=(CONE_L * 0.55, CONE_L * 0.55, 1.0))
            key(fr, fs + 11, sc=(CONE_L * 0.98, CONE_L * 0.98, 0.6))
            fade(fr, [(fs, 0.4), (fs + 3, 1.0), (fs + 8, 0.8), (fs + 12, 0.0)])
            fade(edge, [(fs, 0.6), (fs + 3, 1.0), (fs + 11, 0.0)])
            show(fr, fs, fs + 13)
            show(edge, fs, fs + 12)
        # 3 secondary: petals blown along the cone
        for k in range(10):
            t = yaw + rad(rnd.uniform(-CONE_A / 2.4, CONE_A / 2.4))
            d = V((math.sin(t), -math.cos(t), 0))
            pe = mk(f"GlPetal{tag}{k}", petal(f"GlPetal{tag}{k}", 0.3, 0.18, 0.02, cup=0.04), C_PINKL if k % 2 else C_PINK, 0.95, 2.0)
            fs = h - 1 + rnd.randint(0, 4)
            ballistic(pe, fs, org + d * 2 + V((0, 0, rnd.uniform(0.4, 1.8))), d * rnd.uniform(9, 13) + V((0, 0, 1.0)), 16, g=2.0, spin=(6, 4, 8))
            fade(pe, [(fs, 1.0), (fs + 12, 0.8), (fs + 16, 0.0)])
            show(pe, fs, fs + 17)
        # 4 impact + 5 dissipation: the fronts break into mist puffs at the cone's end
        for k in range(5):
            t = yaw + rad(-CONE_A / 2.6 + CONE_A / 1.3 * k / 4)
            d = V((math.sin(t), -math.cos(t), 0))
            puff(f"GlPuff{tag}{k}", tuple(org + d * CONE_L * 0.95 + V((0, 0, 0.3))), h + 9, 0.6, 2.4, 12)


def fx_pounce():
    b = BEATS["LotusPounce"]
    a, crouch, apex, hit, f1 = b["a"], b["crouch"], b["apex"], b["hit"], b["end"]
    T = V((-2.5, -10, 0))
    rnd = random.Random(17)
    # 1 anticipation: a gust ring + mist where she takes off
    ring_wave("PnGust", (0, 0, 0.08), crouch, 1.0, 4.5, 10, rgb=C_MIST, th=0.12)
    for k in range(4):
        t = k * math.tau / 4 + 0.4
        puff(f"PnTakeoff{k}", (math.cos(t) * 1.8, math.sin(t) * 1.8, 0.3), crouch, 0.5, 1.8, 12)
    # 2 hero: a big lotus blooms flat on the landing spot while she flies, then SNAPS SHUT like jaws on landing
    n = 10
    for k in range(n):
        yaw = k * math.tau / n
        d = V((math.sin(yaw), -math.cos(yaw), 0))
        for layer, (L, W, col, tilt_open, rr) in enumerate(((4.2, 1.9, C_PINK, 0, 1.2), (2.9, 1.4, C_PINKL, -12, 0.7))):
            pe = mk(f"PnPetal{layer}_{k}", petal(f"PnPetal{layer}_{k}", L, W, 0.04, cup=0.12), col, 0.85, 2.5,
                    loc=tuple(T + d * rr + V((0, 0, 0.06 + 0.02 * layer))))
            y2 = yaw + (math.pi / n if layer else 0)
            key(pe, a + 6, rot=(rad(-70), 0, y2), sc=0.2)                 # a closed bud
            key(pe, hit - 3, rot=(rad(tilt_open), 0, y2), sc=1.0)         # blooms open, flat
            key(pe, hit, rot=(rad(-78), 0, y2), sc=1.05)                  # snaps shut on the landing
            key(pe, hit + 6, rot=(rad(-60), 0, y2), sc=1.0)
            key(pe, hit + 20, rot=(rad(12), 0, y2), sc=0.9)               # 5 falls open and fades
            fade(pe, [(a + 6, 0.2), (hit - 8, 0.8), (hit, 1.0), (hit + 12, 0.8), (hit + 24, 0.0)])
            show(pe, a + 6, hit + 25)
    # 4 impact: double shockwave + a pale flash at the centre
    ring_wave("PnWave1", tuple(T + V((0, 0, 0.1))), hit, 1.0, NOVA_R, 8, rgb=C_MIST, th=0.16)
    ring_wave("PnWave2", tuple(T + V((0, 0, 0.12))), hit + 3, 0.6, NOVA_R * 0.75, 9, rgb=C_PINK, th=0.1)
    flash("PnFlash", tuple(T + V((0, 0, 0.8))), hit, size=1.8, rgb=C_PALE)
    # 3 secondary: water-glass splash shards
    for k in range(12):
        t = k * math.tau / 12 + rnd.uniform(-0.2, 0.2)
        d = V((math.cos(t), math.sin(t), 0))
        s = mk(f"PnSplash{k}", shard(f"PnSplash{k}", 0.4, 0.09), C_PALE if k % 2 else C_CYAN, 0.85, 3.0)
        ballistic(s, hit, T + d * 1.5 + V((0, 0, 0.3)), d * rnd.uniform(3, 5) + V((0, 0, rnd.uniform(3.5, 5.5))), 22, spin=(8, 5, 0))
        fade(s, [(hit, 1.0), (hit + 22, 0.0)])
        show(s, hit, hit + 23)
    # 5 loose petals drift away after
    for k in range(8):
        t = rnd.uniform(0, math.tau)
        d = V((math.cos(t), math.sin(t), 0))
        pe = mk(f"PnDrift{k}", petal(f"PnDrift{k}", 0.4, 0.24, 0.02, cup=0.05), C_PINKL, 0.9, 1.5)
        ballistic(pe, hit + 8, T + d * 2.5 + V((0, 0, 1.2)), d * 1.4 + V((0, 0, 0.6)), 30, g=1.0, spin=(3, 4, 5))
        fade(pe, [(hit + 8, 1.0), (hit + 38, 0.0)])
        show(pe, hit + 8, hit + 39)


def fx_grid():
    b = BEATS["MirageGrid"]
    rnd = random.Random(19)
    cy = -6.0
    lines = [(f"V{i}", h, V((x, cy + LINE_L / 2, 0)), 0.0) for i, (x, h) in enumerate(zip((-7.0, 0.0, 7.0), (b["h1"],) * 3))]
    lines += [(f"H{i}", b["h2"], V((-LINE_L / 2, y, 0)), rad(90)) for i, y in enumerate((-8.5, -1.5))]
    for tag, h, start, yaw in lines:
        d = V((math.sin(yaw), -math.cos(yaw), 0))
        # 1 anticipation: a mist swirl where the clone appears
        puff(f"GrIn{tag}", tuple(start + V((0, 0, 0.4))), h - 9, 0.4, 1.6, 6, rgb=C_MIST, alpha=0.55)
        # 2 hero: the silk blade line drawn behind the clone as it dashes (h-6 -> h+6)
        ln = mk(f"GrLine{tag}", bar(f"GrLine{tag}", 0.22, 0.03), C_CYAN, 0.95, 5.0, loc=tuple(start + V((0, 0, 0.12))), rot=(0, 0, yaw))
        core = mk(f"GrCore{tag}", bar(f"GrCore{tag}", 0.07, 0.035), C_PALE, 0.95, 6.0, parent=ln, loc=(0, 0, 0.02))
        glow = mk(f"GrGlow{tag}", bar(f"GrGlow{tag}", 0.9, 0.01), C_MIST, 0.3, 1.2, parent=ln, loc=(0, 0, -0.01))
        key(ln, h - 6, sc=(1, 0.02, 1))
        key(ln, h + 6, sc=(1, LINE_L, 1))
        key(ln, h + 14, sc=(0.25, LINE_L, 1))                              # 5 thins out
        fade(ln, [(h - 6, 1.0), (h + 8, 1.0), (h + 16, 0.0)])
        fade(core, [(h - 6, 1.0), (h + 6, 1.0), (h + 10, 0.0)])
        fade(glow, [(h - 6, 0.0), (h, 1.0), (h + 12, 0.0)])
        for o in (ln, core, glow):
            show(o, h - 6, h + 17)
        # 4 impact: a pale flash at the far end of the line
        flash(f"GrFlash{tag}", tuple(start + d * LINE_L + V((0, 0, 0.8))), h + 6, size=1.3, rgb=C_PALE)
        # 5 dissipation: the line splits into fragments + petals
        for k in range(6):
            u = (k + 0.5) / 6
            p = start + d * LINE_L * u
            s = mk(f"GrFrag{tag}{k}", bar(f"GrFrag{tag}{k}", 0.12, 0.03), C_CYAN, 0.9, 4.0, rot=(0, 0, yaw))
            s.scale = (1, 1.6, 1)
            ballistic(s, h + 8, p + V((0, 0, 0.15)), V((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(1.0, 1.8))), 14, g=3.0, spin=(3, 2, 4))
            fade(s, [(h + 8, 1.0), (h + 22, 0.0)])
            show(s, h + 8, h + 23)
            pe = mk(f"GrPetal{tag}{k}", petal(f"GrPetal{tag}{k}", 0.3, 0.18, 0.02, cup=0.04), C_PINK, 0.9, 2.0)
            ballistic(pe, h + 2 + k, p + V((0, 0, 0.8)), V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.8)), 20, g=1.5, spin=(4, 6, 2))
            fade(pe, [(h + 2 + k, 1.0), (h + 22 + k, 0.0)])
            show(pe, h + 2 + k, h + 23 + k)


def fx_drift():
    b = BEATS["MoonveilDrift"]
    a, up, hit, f1 = b["a"], b["up"], b["hit"], b["end"]
    rnd = random.Random(23)
    # the clip's coloured safe discs / sky runes / plain blades go: safe circles = bare floor + a thin WHITE edge ring (game rule)
    for nm in [o.name for o in bpy.data.objects if o.name.startswith(("Q2_Safe", "Q2_SkyRune", "Q2_Blades"))]:
        bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    starts = [V((-8, -8, 0)), V((8, -6, 0)), V((0, 9, 0))]
    ends = [V((-3.5, -13, 0)), V((13, -1.5, 0)), V((-6, 11, 0))]
    for i, (s0, s1) in enumerate(zip(starts, ends)):
        rim = mk(f"DrRim{i}", rune_ring(f"DrRim{i}", SAFE_R, 0.06, 0, z=0.0), C_WHITE, 0.9, 2.0, loc=tuple(s0 + V((0, 0, 0.07))))
        key(rim, a, loc=tuple(s0 + V((0, 0, 0.07))))
        key(rim, hit, loc=tuple(s1 + V((0, 0, 0.07))))
        show(rim, a, hit + 10)
    # 1 anticipation: a pale crescent moon grows above the arena, mist rises at the arena edge
    moon = mk("DrMoon", crescent("DrMoon", 1.5, 2.6, 200, 0.12, n=30), C_PALE, 0.9, 4.0, loc=(0, 6.0, 13.0), rot=(rad(90), 0, rad(180)))
    halo = mk("DrMoonHalo", rune_ring("DrMoonHalo", 3.2, 0.08, 16, z=0.0), C_MIST, 0.7, 2.5, parent=moon, rot=(0, 0, 0))
    key(moon, a, sc=0.3)
    key(moon, hit - 4, sc=1.0)
    key(moon, hit + 4, sc=1.15)
    key(halo, a, rot=(0, 0, 0))
    key(halo, hit, rot=(0, 0, rad(120)))
    fade(moon, [(a, 0.2), (hit - 4, 1.0), (hit + 6, 1.0), (hit + 16, 0.0)])
    fade(halo, [(a, 0.0), (hit - 8, 1.0), (hit + 10, 0.0)])
    show(moon, a, hit + 17)
    show(halo, a, hit + 11)
    for k in range(12):
        t = k * math.tau / 12
        puff(f"DrEdge{k}", (math.cos(t) * (ARENA_R - 1), math.sin(t) * (ARENA_R - 1), 0.4), a + k * 3, 0.5, 2.2, 30, rgb=C_MIST, alpha=0.35)
    # 2 hero: moonlight spears rain on the arena (never inside the safe circles)
    n = 0
    while n < 60:
        x, y = rnd.uniform(-ARENA_R, ARENA_R), rnd.uniform(-ARENA_R, ARENA_R)
        q = V((x, y, 0))
        if q.length > ARENA_R - 0.6 or any((q - e).length < SAFE_R + 0.6 for e in ends):
            continue
        fs = hit - 6 + rnd.randint(0, 3)
        land = fs + 6
        sp = mk(f"DrSpear{n}", blade(f"DrSpear{n}", 2.6, 0.32, 0.32, root=0.0, waist=0.2), C_PALE if n % 3 else C_PINKL, 0.9, 4.0,
                rot=(rad(90), 0, rnd.uniform(0, math.tau)))
        key(sp, fs, loc=(x, y, 16.0), sc=1.0)
        key(sp, land, loc=(x, y, 2.6), sc=1.0)
        key(sp, land + 6, loc=(x, y, 2.4), sc=(0.3, 0.3, 0.6))             # 5 shatters away
        fade(sp, [(fs, 0.6), (land, 1.0), (land + 6, 0.0)])
        show(sp, fs, land + 7)
        if n % 3 == 0:                                                      # 4 impact: a ripple where it lands
            ring_wave(f"DrRipple{n}", (x, y, 0.08), land, 0.3, 1.6, 8, rgb=C_MIST, th=0.08)
        n += 1
    # 5 the moon fades, petals settle softly in the safe circles
    for i, e in enumerate(ends):
        for k in range(6):
            t = rnd.uniform(0, math.tau)
            pe = mk(f"DrPetal{i}_{k}", petal(f"DrPetal{i}_{k}", 0.34, 0.2, 0.02, cup=0.05), C_PINKL if k % 2 else C_PINK, 0.9, 1.5)
            st = e + V((math.cos(t) * rnd.uniform(0.5, SAFE_R * 0.7), math.sin(t) * rnd.uniform(0.5, SAFE_R * 0.7), 3.5))
            ballistic(pe, hit + 2, st, V((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0)), 30, g=0.9, spin=(2, 3, 4))
            fade(pe, [(hit + 2, 1.0), (hit + 26, 0.8), (hit + 34, 0.0)])
            show(pe, hit + 2, hit + 35)


# ---------------------------------------------------------------- cameras + panel
def fx_cameras():
    scn = bpy.data.scenes[SCENE]
    for cn, target, off, lens in (("Q_FxGame", V((0, -5, 1.2)), V((8, -17, 12)), 30), ("Q_FxHigh", V((0, -1, 0)), V((0, -26, 34)), 30)):
        old = bpy.data.objects.get(cn)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        cam = bpy.data.objects.new(cn, bpy.data.cameras.new(cn))
        scn.collection.objects.link(cam)
        aim(cam, target, off, lens)
    CAM_FOR.update({"TwinScythe": "Q_CamClose", "GalePursuit": "Q_FxHigh", "LotusPounce": "Q_FxGame", "MirageGrid": "Q_FxHigh",
                    "MoonveilDrift": "Q_FxHigh"})


FX_ORDER = ["TwinScythe", "GalePursuit", "LotusPounce", "MirageGrid", "MoonveilDrift"]


class QUEENFX_OT_zones(bpy.types.Operator):
    bl_idname = "queenfx.zones"
    bl_label = "Toggle red zones"

    def execute(self, context):
        obs = [o for o in bpy.data.scenes[SCENE].objects if o.name.startswith("Z_")]
        hide = not (obs and obs[0].hide_get())
        for o in obs:
            o.hide_set(hide)
        return {"FINISHED"}


class QUEENFX_PT_panel(bpy.types.Panel):
    bl_label = "Mist Wing Queen: SKILL EFFECTS"
    bl_idname = "QUEENFX_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Queen FX"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.45
        for k in FX_ORDER:
            col.operator("queen.play", text=CLIPS[k][2], icon="PLAY").clip = k
        self.layout.label(text="Space = pause / play")
        self.layout.operator("queenfx.zones", text="Red zones on / off (see FX clearly)", icon="HIDE_OFF")
        c2 = self.layout.column(align=True)
        c2.operator("queen.autocam", text="Camera: auto per skill")
        c2.operator("queen.cam", text="Camera: game view (close)").cam = "Q_FxGame"
        c2.operator("queen.cam", text="Camera: high (whole arena)").cam = "Q_FxHigh"
        c2.operator("queen.labels", text="Labels on / off")


def register_fx():
    for n in ("QUEENFX_PT_panel", "QUEENFX_OT_zones"):
        old = getattr(bpy.types, n, None)
        if old:
            bpy.utils.unregister_class(old)
    for cls in (QUEENFX_OT_zones, QUEENFX_PT_panel):
        bpy.utils.register_class(cls)


def build_fx():
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "BEZIER"
    try:
        for fn in (fx_twin, fx_gale, fx_pounce, fx_grid, fx_drift):
            fn()
    finally:
        prefs.keyframe_new_interpolation_type = old
    fx_cameras()
    register_fx()
    scn = bpy.data.scenes[SCENE]
    if hasattr(scn.eevee, "use_bloom"):
        scn.eevee.use_bloom = True
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT2, "Boss2_queen_fx.blend"), copy=True)
    return len(FX)


if not globals().get("QFX_HELPERS_ONLY"):
    n = build_fx()
    print("queen FX ready: N > Queen FX;", n, "effect objects")
