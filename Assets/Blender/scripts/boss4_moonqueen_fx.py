"""
Aetherspire Online - Floor 4 boss MOON QUEEN IDOL: SKILL EFFECTS preview (user 2026-12-11: "ทำ mesh ต่อเอาเท่ๆอลังการๆ ... ให้ฉันดู
คร่าวๆใน blender ก่อน"). Runs on the approved clip scene (boss4_moonqueen_anims.py) at real game size, made the skill-standard way
(.claude/skills/anim-vfx-standard): design brief, a MESH hero shape per skill, all 5 stages, size caps, preview before the game.

Colour family = moonlight: moon white + glacier cyan, deep navy for scars / shadows, a thin aurora-violet accent on the big ones.
The claws are the weapon, so every attack's hero shape is CLAW-MADE: parallel claw ribbons, claw scars, ice that grows where they cut.

DESIGN BRIEF (verb / hero / stages)
  Claw Rake (basic)   RAKE + PIERCE  4 stacked claw crescents follow the rake (thin, fast) -> ice chips spray -> 4 claw scars on the
                                     floor cool cyan->navy; the stab = 5 light needles shoot out of the claws + a frost ring at the tip
  Crescent Rend       REND           frost gathers on both claws while raised -> two huge X slashes of 3 claw ribbons each -> a row of
                                     ice spikes ERUPTS along both arms of the X -> X scar -> the spikes shatter into shards
  Glacial Talons      IMPALE (donut) moon motes stream up into the raised claws -> claws hit: a FIELD of ice spikes erupts in a wave
                                     from the safe ring out to the edge + cracks from both claw holes + ring waves -> spikes sink
                                     (safe ring = thin white outline only, the floor inside stays bare)
  Moonfall Sweep      HURL           frost wind coils round the right claws -> a half-moon of 3 claw crescents sweeps the front while
                                     frost streaks blast outward (the push) -> edge spikes glow
  Lunar Eclipse       ERASE          (v2, user 2026-12-11: "we hide behind the rock but the effect comes from the sky? why hide then"
                                     -> option A) the light comes FROM HER: moonlight streams in from the arena edge into her mask,
                                     her mask becomes the eclipsed moon (navy disc slides over a white moon, cyan + violet corona) ->
                                     a WALL of moonlight bursts out of her sideways along the floor + light rays, every ray that meets
                                     a pillar STOPS on its face (flash, the face cracks), so the strip behind each pillar stays dark
                                     -> frost lines scorch the floor only where the light passed -> pillars shatter
  Frozen Decree       BIND           her eyes flare -> a snowflake seal locks under every player + a sigil over the head, a ring
                                     counts down -> the seal shatters upward
  Halo Reaping        REAP           the three crescents fly out with after-images and a frost streak along each lane -> ice spray at
                                     the lane ends -> they come back and lock onto the head with a ring flash
Readability: low over the floor or thin; nothing opaque over the player; single flashes <= 1.9 m; light follows the shapes' own lines.

Run (Blender MCP):
  import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
  exec(open(r"<repo>/Assets/Blender/scripts/boss4_moonqueen_fx.py", encoding="utf-8").read(), {})
Side panel N > "MoonQueen FX": one Play button per skill, red zones on / off, game / high cameras.
"""
import bpy, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_moonqueen_anims.py"), encoding="utf-8").read(), globals())
# mesh builders + material / key helpers from the Floor 3 FX preview (helpers only, nothing of the sphinx is built)
S = {"XA_HELPERS_ONLY": True, "SFX_HELPERS_ONLY": True, "SF_HELPERS_ONLY": True, "AETHERSPIRE_REPO": REPO}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_sphinx_fx.py"), encoding="utf-8").read(), S)
prism, strip, s_crescent, arc_band, s_blade, orb, corona, s_crack, rune_ring, helix, shard = (S[n] for n in
    ("prism", "strip", "crescent", "arc_band", "blade", "orb", "corona", "crack", "rune_ring", "helix", "shard"))
mk, fade, tint, show, ballistic = (S[n] for n in ("mk", "fade", "tint", "show", "ballistic"))
V = Vector
rad = math.radians

C_MOON = (0.88, 0.95, 1.0)
C_CYAN = (0.3, 0.88, 1.0)
C_ICE = (0.5, 0.78, 1.0)
C_NAVY = (0.04, 0.07, 0.22)
C_VIOLET = (0.6, 0.42, 1.0)
C_SCAR = (0.1, 0.25, 0.45)


def _fcurves(act):
    if hasattr(act, "fcurves") and len(act.fcurves):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip_ in layer.strips:
            for bag in getattr(strip_, "channelbags", []):
                out += list(bag.fcurves)
    return out


def night_floor():
    """moonlit-night arena for the FX preview: the white snow floor swallowed every white / cyan effect"""
    for mn, rgb in (("Q4_SnowD", (0.035, 0.06, 0.13)), ("Q4_Snow", (0.06, 0.1, 0.2)), ("Q4_Ice", (0.12, 0.22, 0.38))):
        m = bpy.data.materials.get(mn)
        if not m or not m.use_nodes:
            continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Base Color"].default_value = (*rgb, 1)
    w = bpy.data.scenes[SCENE].world
    if w and w.use_nodes:
        bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg:
            bg.inputs["Color"].default_value = (0.02, 0.03, 0.07, 1)


def decree_target(f):
    """the dummy that gets the decree mark (the anim parks one at (3, -9))"""
    bpy.data.scenes[SCENE].frame_set(f)
    obs = [o for o in bpy.data.objects if o.name.startswith("Player") and o.type == "MESH" and not o.name.startswith("FX3_")]
    return min(obs, key=lambda o: (o.matrix_world.translation.xy - V((3.0, -9.0))).length)


def tip_local(k, reach=1.1):
    """claw-tip point in the Hand<k>_Claw object's own space (its rest frame = world axes)"""
    v = HANDS[k]
    return v[2].normalized() * reach * v[1]


def flash(name, at, f, size=1.6, rgb=C_MOON, life=3, parent=None):
    ob = mk(name, corona(name, size * 0.25, size * 0.12, 8, size * 0.75, 0.02, seed=hash(name) % 97), rgb, 0.95, 6.0, parent=parent, loc=at,
            rot=(rad(90), 0, rad(random.uniform(0, 45))))
    key(ob, f - 1, sc=0.3)
    key(ob, f, sc=1.0)
    key(ob, f + life, sc=1.15)
    fade(ob, [(f, 1.0), (f + life, 0.0)])
    show(ob, f - 1, f + life + 1)
    return ob


def ring_wave(name, at, f, r0, r1, frames, rgb=C_CYAN, th=0.22, rot=(0, 0, 0)):
    """th = band width in metres at the END size (the ring is scaled, so the mesh band is th / r1)"""
    ob = mk(name, rune_ring(name, 1.0, th / max(r1, 1.0), 0, z=0.0), rgb, 0.85, 3.0, loc=at, rot=rot)
    key(ob, f, sc=r0)
    key(ob, f + frames, sc=r1)
    fade(ob, [(f, 1.0), (f + frames, 0.0)])
    show(ob, f, f + frames + 1)
    return ob


def gather(name, k, a, b, rgb=C_CYAN, r=0.25):
    """light gathering on hand k's claws from frame a, released at b"""
    g = mk(name, orb(name, r), rgb, 0.9, 5.0, parent=O[f"Hand{k}_Claw"], loc=tip_local(k))
    key(g, a, sc=0.2)
    key(g, b - 2, sc=1.5)
    key(g, b + 1, sc=0.2)
    fade(g, [(a, 0.3), (b - 2, 1.0), (b + 1, 0.0)])
    show(g, a, b + 2)
    return g


def spike(name, at, h, r, f_up, f_hold, f_end, lean=(0, 0), rgb=C_ICE, shatter=True, rnd=None):
    """an ice spike erupting from the floor: grows f_up..+4, holds, then shatters into shards (or sinks)"""
    ob = mk(name, shard(name, 2.0, r), rgb, 0.92, 1.4, loc=tuple(V(at) + V((0, 0, 0))), rot=(lean[0], lean[1], (rnd or random).uniform(0, 3)))
    key(ob, f_up, sc=(1, 1, 0.01))
    key(ob, f_up + 4, sc=(1, 1, h))
    key(ob, f_hold, sc=(1, 1, h))
    key(ob, f_end, sc=(1.3, 1.3, 0.01) if not shatter else (0.2, 0.2, h * 0.2))
    fade(ob, [(f_up, 1.0), (f_hold, 1.0), (f_end, 0.0)])
    show(ob, f_up, f_end + 1)
    if shatter:
        rr = rnd or random
        for j in range(2):
            s = mk(f"{name}_sh{j}", shard(f"{name}_sh{j}", 0.3, 0.1), C_MOON, 0.9, 2.0)
            ballistic(s, f_hold, V(at) + V((0, 0, h * 0.8)), V((rr.uniform(-2, 2), rr.uniform(-2, 2), rr.uniform(2, 4))), 14, spin=(8, 5, 0))
            fade(s, [(f_hold, 1.0), (f_hold + 14, 0.0)])
            show(s, f_hold, f_hold + 15)
    return ob


def claw_ribbons(tag, center, yaw, L, n, gap, f_go, f_hit, f_end, width=0.32, z=1.0, rgb=C_CYAN):
    """n parallel claw slashes along direction yaw through center, each drawn from one end to the other"""
    d = fwd(yaw)
    sd = V((-d.y, d.x, 0))
    obs = []
    for i in range(n):
        off = (i - (n - 1) / 2) * gap
        o = mk(f"{tag}{i}", s_blade(f"{tag}{i}", L, width, 0.05, waist=0.5), (C_MOON if i == (n - 1) // 2 else rgb), 0.9, 4.0,
               loc=tuple(V(center) - d * L / 2 + sd * off + V((0, 0, z))), rot=(0, 0, yaw))
        key(o, f_go, sc=(0.6, 0.02, 1))
        key(o, f_hit, sc=(1, 1, 1))
        key(o, f_end, sc=(0.25, 1.05, 0.3))
        fade(o, [(f_go, 0.7), (f_hit, 1.0), (f_hit + 4, 0.85), (f_end, 0.0)])
        show(o, f_go, f_end + 1)
        obs.append(o)
    return obs


def floor_scar(tag, center, yaw, L, n, gap, f_hit, f_end, width=0.22):
    d = fwd(yaw)
    sd = V((-d.y, d.x, 0))
    for i in range(n):
        off = (i - (n - 1) / 2) * gap
        o = mk(f"{tag}{i}", s_blade(f"{tag}{i}", L, width, 0.02, waist=0.5), C_CYAN, 0.9, 3.0,
               loc=tuple(V(center) - d * L / 2 + sd * off + V((0, 0, 0.05))), rot=(0, 0, yaw))
        tint(o, [(f_hit, C_CYAN), (f_hit + 20, C_SCAR)])
        fade(o, [(f_hit, 1.0), (f_end - 10, 0.8), (f_end, 0.0)])
        show(o, f_hit, f_end + 1)


# ---------------------------------------------------------------- the effects
def fx_rake():
    b = BEATS["ClawRake"]
    f0, h1, h2, f1 = b["start"], b["hit1"], b["hit2"], b["end"]
    rnd = random.Random(21)
    gather("RkGather", "R", f0 + 4, h1, r=0.2)
    # hero: four stacked claw crescents follow the rake right -> left
    for i in range(4):
        r = RAKE_L * (0.6 + 0.11 * i)
        c = mk(f"RkCres{i}", s_crescent(f"RkCres{i}", r - 0.16, r, RAKE_A, 0.05), C_MOON if i == 1 else C_CYAN, 0.9, 4.5, loc=(0, 0, 1.25 - 0.08 * i))
        key(c, h1 - 3, rot=(0, 0, rad(-55)), sc=(0.85, 0.85, 1))
        key(c, h1 + 1, rot=(0, 0, rad(5)), sc=(1, 1, 1))
        key(c, h1 + 9, rot=(0, 0, rad(18)), sc=(1.08, 1.08, 0.3))
        fade(c, [(h1 - 3, 0.5), (h1, 1.0), (h1 + 5, 0.7), (h1 + 9, 0.0)])
        show(c, h1 - 3, h1 + 10)
        sc_ = mk(f"RkScar{i}", arc_band(f"RkScar{i}", r - 0.08, 0.14, RAKE_A * 0.8, 0.02), C_CYAN, 0.9, 3.0, loc=(0, 0, 0.05))
        tint(sc_, [(h1, C_CYAN), (h1 + 18, C_SCAR)])
        fade(sc_, [(h1, 1.0), (h1 + 36, 0.7), (h1 + 50, 0.0)])
        show(sc_, h1, h1 + 51)
    for k in range(10):                                         # ice chips spray along the arc
        t = rad(-RAKE_A / 2 + RAKE_A * k / 9)
        d = V((math.sin(t), -math.cos(t), 0))
        s = mk(f"RkChip{k}", shard(f"RkChip{k}", 0.24, 0.08), C_ICE, 0.9, 1.5)
        ballistic(s, h1, d * RAKE_L * 0.8 + V((0, 0, 0.3)), d * rnd.uniform(3, 5) + V((0, 0, rnd.uniform(2, 3.5))), 12, spin=(9, 4, 0))
        fade(s, [(h1, 1.0), (h1 + 12, 0.0)])
        show(s, h1, h1 + 13)
    flash("RkFlash", (0, -RAKE_L * 0.75, 1.2), h1, size=1.2)
    # the stab: five light needles shoot out of the left claws + a frost ring at the tip
    gather("StGather", "L", h1 + 2, h2, r=0.18)
    for i in range(5):
        x = (i - 2) * 0.22
        nd = mk(f"StNeedle{i}", s_blade(f"StNeedle{i}", STAB_L * 0.85, 0.2, 0.04, waist=0.15), C_MOON if i == 2 else C_CYAN, 0.9, 5.0,
                loc=(x - 0.4, -2.2, 1.3 - abs(i - 2) * 0.05))
        key(nd, h2 - 2, sc=(1, 0.05, 1))
        key(nd, h2 + 1, sc=(1, 1, 1))
        key(nd, h2 + 8, sc=(0.3, 1.1, 0.3))
        fade(nd, [(h2 - 2, 0.6), (h2 + 1, 1.0), (h2 + 8, 0.0)])
        show(nd, h2 - 2, h2 + 9)
    ring_wave("StRing", (-0.4, -2.2 - STAB_L * 0.8, 1.3), h2 + 1, 0.3, 1.6, 8, rot=(rad(90), 0, 0))
    flash("StFlash", (-0.4, -2.2 - STAB_L * 0.8, 1.3), h2 + 1, size=1.0)


def fx_rend():
    b = BEATS["CrescentRend"]
    warn, hit, f1 = b["warn"], b["hit"], b["end"]
    tgt = V((2.0, -8.5, 0))
    rnd = random.Random(33)
    gather("RdGatherR", "R", warn + 4, hit, r=0.3)
    gather("RdGatherL", "L", warn + 4, hit, r=0.3)
    for k in range(14):                                         # frost motes rise along the X while it is marked
        a = rad(45 if k % 2 else -45)
        p = tgt + fwd(a) * rnd.uniform(-X_L / 2, X_L / 2)
        m = mk(f"RdMote{k}", shard(f"RdMote{k}", 0.2, 0.06), C_MOON, 0.9, 3.0, loc=tuple(p + V((0, 0, 0.1))))
        key(m, warn + k, loc=tuple(p + V((0, 0, 0.1))))
        key(m, hit, loc=tuple(p + V((0, 0, 1.4))))
        fade(m, [(warn + k, 0.0), (warn + k + 6, 1.0), (hit, 0.0)])
        show(m, warn + k, hit + 1)
    for j, a in enumerate((45, -45)):
        claw_ribbons(f"RdRib{j}_", tgt, rad(a), X_L, 3, 0.5, hit - 2, hit + 1, hit + 12, width=0.38, z=0.9)
        floor_scar(f"RdScar{j}_", tgt, rad(a), X_L * 0.95, 3, 0.5, hit, hit + 60)
        d = fwd(rad(a))
        for i in range(9):                                      # ice spikes erupt along the arm, from the centre out
            u = (i - 4) / 4
            p = tgt + d * u * X_L * 0.45
            spike(f"RdSpk{j}_{i}", p, rnd.uniform(0.7, 1.1), 0.28, hit + 1 + abs(i - 4), hit + 26, hit + 34,
                  lean=(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25)), rnd=rnd)
    flash("RdFlash", tuple(tgt + V((0, 0, 1.0))), hit + 1, size=1.8)
    ring_wave("RdRing", tuple(tgt + V((0, 0, 0.08))), hit + 1, 0.5, 4.0, 10)


def fx_talons():
    b = BEATS["GlacialTalons"]
    warn, hit, f1 = b["warn"], b["hit"], b["end"]
    rnd = random.Random(44)
    gather("TlGatherR", "R", warn + 6, hit, r=0.32)
    gather("TlGatherL", "L", warn + 6, hit, r=0.32)
    for k in range(18):                                         # moon motes stream up from the floor into the raised claws
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(DONUT_IN + 1, ARENA_R - 2)
        p0 = V((math.cos(a) * r, math.sin(a) * r, 0.1))
        p1 = V((1.6 if k % 2 else -1.6, 0.4, 7.4))
        m = mk(f"TlMote{k}", shard(f"TlMote{k}", 0.22, 0.07), C_MOON, 0.9, 3.0, loc=tuple(p0))
        s0 = warn + 4 + k * 2
        key(m, s0, loc=tuple(p0))
        key(m, hit - 6, loc=tuple(p1))
        fade(m, [(s0, 0.0), (s0 + 4, 1.0), (hit - 6, 0.0)])
        show(m, s0, hit - 5)
    edge = mk("TlSafeEdge", rune_ring("TlSafeEdge", DONUT_IN, 0.1, 0, z=0.07), C_MOON, 0.95, 3.0)
    fade(edge, [(warn, 1.0), (hit + 10, 1.0), (hit + 16, 0.0)])
    show(edge, warn, hit + 17)
    # the spike field erupts in a wave from the safe ring to the edge
    n = 0
    for ring_i, r in enumerate([DONUT_IN + 1.2 + 2.6 * i for i in range(int((ARENA_R - DONUT_IN - 2) / 2.6) + 1)]):
        cnt = int(math.tau * r / 2.4)
        for k in range(cnt):
            a = k * math.tau / cnt + rnd.uniform(-0.1, 0.1) + ring_i * 0.4
            p = V((math.cos(a) * r, math.sin(a) * r, 0))
            out = V((math.cos(a), math.sin(a), 0))
            spike(f"TlSpk{n}", p, rnd.uniform(0.6, 1.2), 0.32, hit + ring_i * 2, hit + 22 + ring_i, hit + 32 + ring_i,
                  lean=(-out.y * 0.35, out.x * 0.35), rnd=rnd, shatter=(n % 4 == 0))
            n += 1
    for nm, p in (("TlCrkR", V((6.2, -4.4, 0))), ("TlCrkL", V((-6.4, -3.6, 0)))):
        c = mk(nm, s_crack(nm, 5.0, 7, hash(nm) % 50, width=0.16), C_CYAN, 0.9, 3.0, loc=tuple(p))
        tint(c, [(hit, C_MOON), (hit + 20, C_SCAR)])
        fade(c, [(hit, 1.0), (hit + 50, 0.0)])
        show(c, hit, hit + 51)
        flash(nm + "F", tuple(p + V((0, 0, 0.6))), hit, size=1.6)
    for i in range(3):
        ring_wave(f"TlWave{i}", (0, 0, 0.08), hit + i * 4, DONUT_IN, ARENA_R, 14, rgb=(C_CYAN, C_MOON, C_VIOLET)[i])


def fx_sweep():
    b = BEATS["MoonfallShove"]
    warn, hit, f1 = b["warn"], b["hit"], b["end"]
    rnd = random.Random(55)
    w = mk("SwWind", helix("SwWind", 0.35, 0.8, 1.6, 2.5, 0.12), C_CYAN, 0.8, 3.0, parent=O["HandR_Claw"], loc=tip_local("R", 0.3))
    key(w, warn, rot=(0, 0, 0))
    key(w, hit, rot=(0, 0, rad(900)))
    fade(w, [(warn, 0.0), (warn + 8, 1.0), (hit, 1.0), (hit + 4, 0.0)])
    show(w, warn, hit + 5)
    for i in range(3):                                          # the half-moon of claw crescents sweeps right -> left
        r = SHOVE_L * (0.42 + 0.17 * i)
        c = mk(f"SwCres{i}", s_crescent(f"SwCres{i}", r - 0.3, r, 120, 0.06), (C_CYAN, C_MOON, C_VIOLET)[i], 0.85, 4.0, loc=(0, 0, 1.3 - 0.15 * i))
        key(c, hit - 3, rot=(0, 0, rad(-100)))
        key(c, hit + 6, rot=(0, 0, rad(95)))
        key(c, hit + 12, rot=(0, 0, rad(110)), sc=(1.1, 1.1, 0.3))
        fade(c, [(hit - 3, 0.4), (hit, 1.0), (hit + 6, 0.8), (hit + 12, 0.0)])
        show(c, hit - 3, hit + 13)
    for k in range(16):                                         # frost streaks blast outward = the push
        t = rad(-90 + 180 * k / 15)
        d = V((math.sin(t), -math.cos(t), 0))
        s = mk(f"SwStreak{k}", s_blade(f"SwStreak{k}", 2.6, 0.18, 0.03, waist=0.3), C_MOON, 0.85, 3.0,
               loc=tuple(d * 3.0 + V((0, 0, 0.6 + 0.4 * (k % 3)))), rot=(0, 0, t))
        f_s = hit + int(abs(k - 7.5))
        key(s, f_s, loc=tuple(d * 3.0 + V((0, 0, 0.6 + 0.4 * (k % 3)))))
        key(s, f_s + 10, loc=tuple(d * (SHOVE_L + 1.0) + V((0, 0, 0.5))))
        fade(s, [(f_s, 1.0), (f_s + 10, 0.0)])
        show(s, f_s, f_s + 11)
    eg = mk("SwEdge", rune_ring("SwEdge", ARENA_R - EDGE_W * 0.5, 0.12, 60, z=0.07), C_CYAN, 0.9, 3.0)
    fade(eg, [(warn, 0.0), (warn + 10, 1.0), (f1 - 6, 1.0), (f1, 0.0)])
    show(eg, warn, f1 + 1)
    flash("SwFlash", (0, -SHOVE_L * 0.55, 1.3), hit, size=1.6)


def outline_rect(name, center, yaw, w, l, f_a, f_b):
    """thin white edge round a safe rectangle (the floor inside stays bare)"""
    d, sd = fwd(yaw), V((-fwd(yaw).y, fwd(yaw).x, 0))
    c = V(center)
    corners = [c + sd * w / 2 + d * l / 2, c - sd * w / 2 + d * l / 2, c - sd * w / 2 - d * l / 2, c + sd * w / 2 - d * l / 2]
    for i in range(4):
        a, b2 = corners[i], corners[(i + 1) % 4]
        L = (b2 - a).length
        yy = math.atan2((b2 - a).x, -(b2 - a).y)
        o = mk(f"{name}{i}", s_blade(f"{name}{i}", L, 0.12, 0.02, waist=0.5), C_MOON, 0.95, 3.0, loc=tuple(a + V((0, 0, 0.09))), rot=(0, 0, yy))
        o.scale.x = 1.0
        fade(o, [(f_a, 1.0), (f_b, 1.0)])
        show(o, f_a, f_b)


ECL_BLAST = 10          # frames for the wall of moonlight to run from her to the arena wall


def eclipse_pillars(angs, rise, warn, hit):
    """the in-game pillar = the Blender model boss4_moonqueen_pillar.py (studs) put on the anim's Q4_Pillar objects (which keep their
    rise / sink keys); the old crystal stand-ins are emptied. Each pillar's carved moon faces her."""
    if "MQP_Ice" not in bpy.data.objects:
        exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_moonqueen_pillar.py"), encoding="utf-8").read(), {})
        bpy.context.window.scene = bpy.data.scenes[SCENE]
    face = 0.15 + math.pi / 6                        # the model's carved-moon face direction (radians from +X)
    sc = bpy.data.scenes[SCENE]
    for i, a in enumerate(angs):
        pob = bpy.data.objects.get(f"Q4_Pillar{i}")
        if not pob:
            continue
        pob.data = bpy.data.meshes.new(f"Q4_Pillar{i}_empty")
        to_c = -fwd(a)
        yaw = math.atan2(to_c.y, to_c.x) - face
        for part in ("Stone", "Snow", "Ice", "IceDeep", "Core", "Moon"):
            src = bpy.data.objects.get("MQP_" + part)
            if not src:
                continue
            ob = bpy.data.objects.new(f"FX3_EcPil{i}_{part}", src.data)
            sc.collection.objects.link(ob)
            ob.parent = pob
            ob.scale = (ST, ST, ST)
            ob.rotation_euler = (0, 0, yaw)


def fx_eclipse():
    b = BEATS["LunarEclipse"]
    rise, warn, hit, f1 = b["rise"], b["warn"], b["hit"], b["end"]
    rnd = random.Random(66)
    sc = bpy.data.scenes[SCENE]
    angs = [rad(30), rad(120), rad(210), rad(300)]
    eclipse_pillars(angs, rise, warn, hit)
    HW = 3.5 * ST                                    # half the shadow lane (7 studs)
    BLOCK = math.atan2(HW, PILLAR_D)                 # rays within this angle of a pillar stop on it

    def blocked(t):
        for a in angs:
            if abs((t - a + math.pi) % math.tau - math.pi) < BLOCK:
                return True
        return False

    # her mask = the eclipsed moon (in front of the mask face at the strike pose)
    sc.frame_set(hit - 2)
    mw = O["Mask"].matrix_world
    fwd_m = (mw.to_3x3() @ V((0, -1, 0))).normalized()
    M0 = mw.translation + fwd_m * 1.1
    sc.frame_set(warn)
    M_warn = O["Mask"].matrix_world.translation + (O["Mask"].matrix_world.to_3x3() @ V((0, -1, 0))).normalized() * 1.1
    base = V((M0.x, M0.y, 0))
    moon = mk("EcMoon", orb("EcMoon", 0.95), C_MOON, 0.95, 5.0, loc=tuple(M_warn))
    moon.scale = (1, 0.3, 1)
    key(moon, rise, loc=tuple(M_warn), sc=(0.2, 0.06, 0.2))
    key(moon, warn, loc=tuple(M_warn), sc=(1, 0.3, 1))
    key(moon, hit - 2, loc=tuple(M0), sc=(1.1, 0.33, 1.1))
    key(moon, hit + 2, loc=tuple(M0), sc=(0.5, 0.15, 0.5))
    fade(moon, [(rise, 0.0), (warn, 1.0), (hit, 1.0), (hit + 4, 0.0)])
    show(moon, rise, hit + 5)
    disc = mk("EcDisc", orb("EcDisc", 0.93), C_NAVY, 0.98, 0.0, loc=tuple(M_warn + V((-2.2, -0.3, 0))))
    disc.scale = (1, 0.3, 1)
    key(disc, warn, loc=tuple(M_warn + V((-2.2, -0.3, 0))))
    key(disc, hit - 6, loc=tuple(M0 + V((0, -0.3, 0))))
    fade(disc, [(warn, 0.0), (warn + 6, 1.0), (hit, 1.0), (hit + 3, 0.0)])
    show(disc, warn, hit + 4)
    for i, (rr, col) in enumerate(((1.15, C_CYAN), (1.45, C_VIOLET))):
        co = mk(f"EcCorona{i}", corona(f"EcCorona{i}", rr, 0.08, 16 + 6 * i, 0.55 + 0.25 * i, 0.03, seed=7 + i), col, 0.85, 4.0,
                loc=tuple(M_warn + V((0, 0.15 + 0.05 * i, 0))), rot=(rad(90), 0, 0))
        key(co, warn, sc=0.5, loc=tuple(M_warn + V((0, 0.15 + 0.05 * i, 0))), rot=(rad(90), 0, 0))
        key(co, hit - 2, sc=1.3, loc=tuple(M0 + V((0, 0.15 + 0.05 * i, 0))), rot=(rad(90), rad(50 * (1 - 2 * i)), 0))
        fade(co, [(warn, 0.0), (hit - 8, 1.0), (hit, 1.0), (hit + 5, 0.0)])
        show(co, warn, hit + 6)
    # 1 anticipation: moonlight streams IN from the whole arena edge into her mask (the light is hers)
    for k in range(28):
        t = rnd.uniform(0, math.tau)
        p0 = fwd(t) * (ARENA_R - 0.5) + V((0, 0, rnd.uniform(0.3, 2.5)))
        f_s = warn + int((hit - 10 - warn) * k / 28)
        life = 12
        st = mk(f"EcIn{k}", s_blade(f"EcIn{k}", 1.6, 0.1, 0.04, waist=0.3), C_MOON if k % 3 else C_CYAN, 0.9, 4.0, loc=tuple(p0), rot=(0, 0, t + math.pi))
        key(st, f_s, loc=tuple(p0))
        key(st, f_s + life, loc=tuple(M0))
        fade(st, [(f_s, 0.0), (f_s + 3, 1.0), (f_s + life - 1, 0.8), (f_s + life, 0.0)])
        show(st, f_s, f_s + life + 1)
    flash("EcFlash", tuple(M0), hit - 1, size=1.8, rgb=C_MOON, life=3)
    # 2 hero: a WALL of moonlight bursts out of her along the floor (72 arc pieces); pieces that meet a pillar stop on its face
    N = 72
    for k in range(N):
        t = k * math.tau / N
        stop = blocked(t)
        r1 = (PILLAR_D - 0.9) if stop else (ARENA_R - 0.3)
        fr = hit + int(round(ECL_BLAST * (r1 - 1.5) / (ARENA_R - 1.8)))
        w = mk(f"EcWall{k}", arc_band(f"EcWall{k}", 1.0, 0.018, 360.0 / N + 0.6, 2.2, n=2), C_MOON if k % 2 else C_ICE, 0.6, 3.5,
               loc=tuple(base + V((0, 0, 0.02))), rot=(0, 0, t))
        key(w, hit, sc=(1.5, 1.5, 0.4))
        key(w, fr, sc=(r1, r1, 1.0))
        key(w, fr + 3, sc=(r1 + (0.0 if stop else 0.4), r1 + (0.0 if stop else 0.4), 0.1))
        fade(w, [(hit, 1.0), (fr, 0.9), (fr + 3, 0.0)])
        show(w, hit, fr + 4)
    # 3 secondary: light rays along the floor (36); the ones that meet a pillar end on it with a flash, the face cracks
    NR = 64
    for k in range(NR):
        t = k * math.tau / NR + rad(1.0)
        stop = blocked(t)
        r1 = (PILLAR_D - 0.9) if stop else (ARENA_R - 0.3)
        fr = hit + int(round(ECL_BLAST * (r1 - 1.5) / (ARENA_R - 1.8)))
        ray = mk(f"EcRay{k}", s_blade(f"EcRay{k}", 1.0, 0.09, 0.04, root=0.0, waist=0.85), C_MOON if k % 3 else C_CYAN, 0.75, 4.0,
                 loc=tuple(base + V((0, 0, 0.5 + 0.45 * (k % 4)))), rot=(0, 0, t))
        key(ray, hit, sc=(1, 1.5, 1))
        key(ray, fr, sc=(1, r1, 1))
        key(ray, fr + 4, sc=(0.3, r1, 1))
        fade(ray, [(hit, 1.0), (fr, 1.0), (fr + 4, 0.0)])
        show(ray, hit, fr + 5)
        # 5 dissipation on the floor: a frost line only where the light passed (the shadow lanes stay clean)
        sc_ = mk(f"EcScorch{k}", s_blade(f"EcScorch{k}", r1, 0.14, 0.02, root=1.6, waist=0.5), C_ICE, 0.8, 1.5, loc=tuple(base + V((0, 0, 0.07))), rot=(0, 0, t))
        key(sc_, hit, sc=(1, 0.08, 1))
        key(sc_, fr, sc=(1, 1, 1))
        tint(sc_, [(fr, C_MOON), (fr + 24, C_SCAR)])
        fade(sc_, [(hit, 0.0), (fr, 1.0), (fr + 40, 0.0)])
        show(sc_, hit, fr + 41)
    # 4 impact on the pillars: a flash on the face toward her, a crack, then they shatter
    fr_p = hit + int(round(ECL_BLAST * (PILLAR_D - 0.9 - 1.5) / (ARENA_R - 1.8)))
    for i, a in enumerate(angs):
        d = fwd(a)
        c = d * PILLAR_D
        flash(f"EcPilHit{i}", tuple(c - d * 0.9 + V((0, 0, 1.2))), fr_p, size=1.5, rgb=C_MOON, life=3)
        ck = mk(f"EcPilCrack{i}", s_crack(f"EcPilCrack{i}", 1.1, 7, 3, width=0.06), C_CYAN, 0.95, 4.0,
                loc=tuple(c - d * 0.85 + V((0, 0, 2.2))), rot=(rad(90), 0, a))
        tint(ck, [(fr_p, C_MOON), (fr_p + 8, C_CYAN)])
        fade(ck, [(fr_p, 1.0), (hit + 14, 1.0), (hit + 16, 0.0)])
        show(ck, fr_p, hit + 17)
        rg = mk(f"EcPilRing{i}", rune_ring(f"EcPilRing{i}", 1.3, 0.1, 12, z=0.08), C_CYAN, 0.9, 3.0, loc=tuple(c))
        fade(rg, [(rise, 0.0), (warn, 1.0), (hit + 10, 1.0), (hit + 16, 0.0)])
        show(rg, rise, hit + 17)
        Ls = ARENA_R - PILLAR_D - 1.0
        outline_rect(f"EcShEdge{i}_", c + d * (Ls / 2 + 0.9), a, 2.4, Ls, warn, hit + 6)
        for j in range(6):                                      # the pillar shatters after the blast
            s = mk(f"EcPilSh{i}_{j}", shard(f"EcPilSh{i}_{j}", 0.7, 0.22), C_ICE, 0.9, 1.5)
            ballistic(s, hit + 12, c + V((0, 0, 1.0 + j * 0.8)), d * rnd.uniform(1, 3) + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(2, 4))),
                      18, spin=(6, 3, 2))
            fade(s, [(hit + 12, 1.0), (hit + 30, 0.0)])
            show(s, hit + 12, hit + 31)


def snowflake(name, r, th):
    vs, fs = [], []
    for k in range(6):
        t = k * math.tau / 6
        d, s = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0))
        b = len(vs)
        vs += [s * th, d * r + s * th * 0.4, d * r - s * th * 0.4, -s * th]
        fs.append([b, b + 1, b + 2, b + 3])
        for u, L in ((0.55, 0.35), (0.8, 0.22)):
            for sg in (1, -1):
                c0 = d * r * u
                c1 = c0 + (d * 0.5 + s * sg * 0.85).normalized() * r * L
                b = len(vs)
                vs += [c0 + s * th * 0.4, c1 + s * th * 0.2, c1 - s * th * 0.2, c0 - s * th * 0.4]
                fs.append([b, b + 1, b + 2, b + 3])
    return prism_from(name, vs, fs)


def prism_from(name, vs, fs):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    me.update()
    return me


def fx_decree():
    b = BEATS["FrozenDecree"]
    mark, end, f1 = b["mark"], b["end"], b["f1"]
    rnd = random.Random(77)
    for sx in (-1, 1):                                          # her eyes flare
        flash(f"DcEye{sx}", tuple(V((sx * 0.48, -0.75, 0.3))), mark - 3, size=0.9, parent=O["Mask"], life=5)
    pl_ob = decree_target(mark + 10)
    seal = mk("DcSeal", snowflake("DcSeal", 1.7, 0.12), C_CYAN, 0.9, 4.0, parent=pl_ob, loc=(0, 0, 0.08))
    key(seal, mark, rot=(0, 0, 0), sc=0.3)
    key(seal, mark + 4, sc=1.0)
    key(seal, end, rot=(0, 0, rad(60)), sc=1.0)
    fade(seal, [(mark, 0.5), (mark + 4, 1.0), (end, 1.0), (end + 2, 0.0)])
    show(seal, mark, end + 3)
    rg = mk("DcSealRing", rune_ring("DcSealRing", 1.9, 0.1, 18, z=0.0), C_MOON, 0.95, 3.0, parent=pl_ob, loc=(0, 0, 0.09))
    fade(rg, [(mark, 0.0), (mark + 4, 1.0), (end, 1.0), (end + 2, 0.0)])
    show(rg, mark, end + 3)
    cd = mk("DcCount", rune_ring("DcCount", 1.0, 0.14, 0, z=0.0), C_VIOLET, 0.95, 4.0, parent=pl_ob, loc=(0, 0, 0.1))
    key(cd, mark + 4, sc=2.2)
    key(cd, end, sc=0.2)
    show(cd, mark + 4, end + 1)
    sig = mk("DcSigil", snowflake("DcSigil", 0.55, 0.06), C_MOON, 0.95, 5.0, parent=pl_ob, loc=(0, 0, 3.0), rot=(rad(70), 0, 0))
    key(sig, mark, sc=0.2, rot=(rad(70), 0, 0))
    key(sig, mark + 5, sc=1.0)
    key(sig, end, rot=(rad(70), 0, rad(120)), sc=1.0)
    fade(sig, [(mark, 0.0), (mark + 5, 1.0), (end, 1.0), (end + 2, 0.0)])
    show(sig, mark, end + 3)
    p = V((pl_ob.matrix_world.translation.x, pl_ob.matrix_world.translation.y, 0))
    for k in range(10):                                         # the seal shatters upward
        a = k * math.tau / 10
        s = mk(f"DcShard{k}", shard(f"DcShard{k}", 0.35, 0.1), C_CYAN if k % 2 else C_MOON, 0.9, 3.0)
        ballistic(s, end, p + V((math.cos(a) * 1.4, math.sin(a) * 1.4, 0.15)), V((math.cos(a) * 1.5, math.sin(a) * 1.5, rnd.uniform(4, 6))), 16, spin=(7, 4, 0))
        fade(s, [(end, 1.0), (end + 16, 0.0)])
        show(s, end, end + 17)


def fx_halo():
    b = BEATS["HaloReaping"]
    warn, go, out, back, f1 = b["warn"], b["go"], b["out"], b["back"], b["end"]
    rnd = random.Random(88)
    Lr = ARENA_R - 1.5
    yaws = [rad(0), rad(120), rad(240)]
    halo_c = HALO_P
    co = mk("HrCharge", corona("HrCharge", 3.3, 0.12, 24, 1.0, 0.04, seed=12), C_CYAN, 0.85, 4.0, parent=O["Halo"], loc=(0, -0.2, 0.6),
            rot=(rad(90), 0, 0))
    key(co, warn, sc=0.7)
    key(co, go, sc=1.15)
    fade(co, [(warn, 0.0), (go - 4, 1.0), (go, 0.0)])
    show(co, warn, go + 1)
    for i, y in enumerate(yaws):
        d = fwd(y)
        fly = bpy.data.objects[f"Q4_Fly{i}"]
        for lag in (2, 4, 6):                                   # after-images trailing each crescent
            me = fly.data.copy()
            me.materials.clear()
            g = mk(f"HrGhost{i}_{lag}", me, C_CYAN, 0.75 - lag * 0.08, 4.0)
            g.matrix_parent_inverse.identity()
            g.parent = fly.parent
            g.matrix_basis = fly.matrix_basis.copy()
            if fly.animation_data and fly.animation_data.action:
                g.animation_data_create()
                act = fly.animation_data.action.copy()
                g.animation_data.action = act
                if hasattr(fly.animation_data, "action_slot") and fly.animation_data.action_slot:
                    try:
                        g.animation_data.action_slot = act.slots[0]
                    except Exception:
                        pass
                for fc in _fcurves(act):
                    for kp in fc.keyframe_points:
                        kp.co.x += lag
                        kp.handle_left.x += lag
                        kp.handle_right.x += lag
            show(g, go + lag, back + lag)
        st = mk(f"HrStreak{i}", s_blade(f"HrStreak{i}", Lr, 0.5, 0.02, waist=0.5), C_CYAN, 0.85, 3.0, loc=(0, 0, 0.07), rot=(0, 0, y))
        key(st, go, sc=(1, 0.02, 1))
        key(st, out, sc=(1, 1, 1))
        tint(st, [(out, C_MOON), (back + 10, C_SCAR)])
        fade(st, [(go, 1.0), (back, 1.0), (back + 24, 0.0)])
        show(st, go, back + 25)
        endp = d * Lr
        for k in range(6):
            s = mk(f"HrSpray{i}_{k}", shard(f"HrSpray{i}_{k}", 0.3, 0.1), C_ICE, 0.9, 2.0)
            ballistic(s, out, endp + V((0, 0, 1.0)), d * rnd.uniform(-1, 2) + V((rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(2, 4))), 14, spin=(8, 3, 0))
            fade(s, [(out, 1.0), (out + 14, 0.0)])
            show(s, out, out + 15)
        flash(f"HrEnd{i}", tuple(endp + V((0, 0, 1.0))), out, size=1.4)
    ring_wave("HrLock", tuple(halo_c), back + 1, 1.5, 4.5, 10, rgb=C_MOON, rot=(rad(90), 0, 0))


def fx_cameras():
    scn = bpy.data.scenes[SCENE]
    for cn, target, off, lens in (("Q_CamGame", V((0, -4, 1.4)), V((7, -18, 13)), 30), ("Q_CamHigh", V((0, 1, 0)), V((0, -26, 34)), 30)):
        old = bpy.data.objects.get(cn)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        cam = bpy.data.objects.new(cn, bpy.data.cameras.new(cn))
        scn.collection.objects.link(cam)
        aim(cam, target, off, lens)
    CAM_FOR.update({"ClawRake": "Q_CamGame", "CrescentRend": "Q_CamGame", "GlacialTalons": "Q_CamHigh", "MoonfallShove": "Q_CamHigh",
                    "LunarEclipse": "Q_CamHigh", "FrozenDecree": "Q_CamGame", "HaloReaping": "Q_CamHigh"})


FX_ORDER = ["ClawRake", "CrescentRend", "GlacialTalons", "MoonfallShove", "LunarEclipse", "FrozenDecree", "HaloReaping"]


class MOONQFX_OT_zones(bpy.types.Operator):
    bl_idname = "moonqfx.zones"
    bl_label = "Toggle red zones"

    def execute(self, context):
        obs = [o for o in bpy.data.scenes[SCENE].objects if o.name.startswith(("Z_", "T_"))]
        hide = not (obs and obs[0].hide_get())
        for o in obs:
            o.hide_set(hide)
        return {"FINISHED"}


class MOONQFX_PT_panel(bpy.types.Panel):
    bl_label = "Moon Queen Idol: SKILL EFFECTS"
    bl_idname = "MOONQFX_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "MoonQueen FX"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.45
        for k in FX_ORDER:
            col.operator("moonq.play", text=CLIPS[k][2], icon="PLAY").clip = k
        self.layout.label(text="Space = pause / play")
        self.layout.operator("moonqfx.zones", text="Red zones on / off (see FX clearly)", icon="HIDE_OFF")
        c2 = self.layout.column(align=True)
        c2.operator("moonq.autocam", text="Camera: auto per skill")
        c2.operator("moonq.cam", text="Camera: game view (close)").cam = "Q_CamGame"
        c2.operator("moonq.cam", text="Camera: high (whole arena)").cam = "Q_CamHigh"
        c2.operator("moonq.labels", text="Labels on / off")


def register_fx():
    for n in ("MOONQFX_PT_panel", "MOONQFX_OT_zones"):
        old = getattr(bpy.types, n, None)
        if old:
            bpy.utils.unregister_class(old)
    for cls in (MOONQFX_OT_zones, MOONQFX_PT_panel):
        bpy.utils.register_class(cls)


def build_fx():
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "BEZIER"
    S["FX"].clear()
    S["EMIT_K"] = 0.55
    night_floor()
    try:
        for fn in (fx_rake, fx_rend, fx_talons, fx_sweep, fx_eclipse, fx_decree, fx_halo):
            fn()
    finally:
        prefs.keyframe_new_interpolation_type = old
    fx_cameras()
    register_fx()
    scn = bpy.data.scenes[SCENE]
    if hasattr(scn.eevee, "use_bloom"):
        scn.eevee.use_bloom = True
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT4, "Boss4_moonqueen_fx.blend"), copy=True)
    return len(S["FX"])


if not globals().get("MQFX_HELPERS_ONLY"):
    n_fx = build_fx()
    print("moon queen FX ready: N > MoonQueen FX;", n_fx, "effect objects")
