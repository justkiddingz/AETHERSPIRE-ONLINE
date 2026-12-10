"""
Aetherspire Online - FLOOR 3 MONSTERS: WALK + ATTACK moves (user 2026-12-09: "ทำท่าโจมตีและเสียง และเอาเข้าเกมได้เลย").
exec'd by f3_rework_anim.py (needs T, sq, S, TAU, math). One function per monster: MOVES[name](clip, t) -> pose dict, clip = walk / attack / attack2.
Axes as in the idle file: front = -Y, +rx = lean / nod forward (a tail / backward arm goes UP), a hanging arm or leg swings FORWARD with -rx,
+rz turns the front toward +X (right).  A Move offset of -y is a lunge forward.
Every pose here is ported 1:1 to Luau (Shared.F3Monsters); the strike moment of each attack is HIT_T there (fraction of the clip).
"""


def k(t, *keys):
    """Piecewise smooth curve: keys = (time 0..1, value)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            return v0 + (v1 - v0) * u * u * (3 - 2 * u)
    return keys[-1][1]


def arc(t, a, b):
    return S(math.pi * (t - a) / (b - a)) if a < t < b else 0.0


HIT_T = {"DuneScuttler": 0.52, "SandJerboa": 0.50, "Pricklet": 0.50, "SunscaleLizard": 0.50, "DustJackal": 0.50,
         "ScorchScorpion": 0.50, "SandstoneSentinel": 0.56, "MirageDjinn": 0.50}
HEAVY = {"SunscaleLizard": ("attack2", 0.55), "ScorchScorpion": ("attack2", 0.52), "SandstoneSentinel": ("attack", 0.56)}


# ------------------------------------------------------------------ Dune Scuttler: hermit crab, one pinch
def mv_scuttler(clip, t):
    w = t * TAU
    if clip == "walk":
        p = {"Move": T(l=(0, 0, 0.03 * abs(S(w * 2)))), "Body": T(r=(2 * S(w * 2), 0, 3 * S(w))),
             "Head": T(r=(3 * S(w * 4), 0, 10 * S(w * 2 + 1))),
             "ClawL": T(r=(6 * S(w * 2), 0, 8 * S(w * 2 + 1))), "ClawR": T(r=(6 * S(w * 2 + 1), 0, -8 * S(w * 2)))}
        for n, ph in (("L", 0), ("R", 1.6)):
            p["Legs" + n] = T(r=(0, 0, 11 * S(w * 4 + ph)), l=(0, 0, 0.025 * max(0, S(w * 4 + ph))))
        return p
    a = k(t, (0, 0), (0.34, -36), (0.46, -38), (0.52, 18), (0.68, 10), (1, 0))      # claw angle: open wide, then SNAP shut
    scr = arc(t, 0.30, 0.70) * S(t * TAU * 8)
    p = {"Move": T(l=(0, k(t, (0, 0), (0.34, 0.12), (0.50, -0.40), (0.66, -0.30), (1, 0)), 0)),
         "Body": T(r=(k(t, (0, 0), (0.34, -7), (0.50, 10), (0.70, 3), (1, 0)), 0, 0), s=sq(k(t, (0, 0), (0.34, -0.06), (0.5, 0.05), (1, 0)))),
         "Head": T(r=(k(t, (0, 0), (0.34, -9), (0.50, 12), (1, 0)), 0, 0)),
         "ClawL": T(r=(k(t, (0, 0), (0.34, -14), (0.52, 8), (1, 0)), 0, a)),
         "ClawR": T(r=(k(t, (0, 0), (0.34, -14), (0.52, 8), (1, 0)), 0, -a))}
    for n, ph in (("L", 0), ("R", 2.0)):
        p["Legs" + n] = T(r=(0, 0, 9 * scr * (1 if n == "L" else -1)))
    return p


# ------------------------------------------------------------------ Sand Jerboa: masked imp, jump kick
def mv_jerboa(clip, t):
    w = t * TAU
    if clip == "walk":
        bob = abs(S(w * 2))
        p = {"Move": T(l=(0, 0, 0.10 * bob)), "Body": T(r=(9 + 3 * S(w * 2), 0, 4 * S(w)), s=sq(-0.04 * bob)),
             "Head": T(r=(-6, 0, 5 * S(w))), "ArmL": T(r=(-26 * S(w), 0, 4)), "ArmR": T(r=(26 * S(w), 0, -4)),
             "Shards": T(r=(0, 0, 360 * t))}
        p["LegL"] = T(r=(-38 * S(w), 0, 0))
        p["LegR"] = T(r=(38 * S(w), 0, 0))
        return p
    lift = k(t, (0, 0), (0.30, 0), (0.42, 0.55), (0.50, 0.5), (0.70, 0), (0.78, 0), (1, 0))
    p = {"Move": T(l=(0, k(t, (0, 0), (0.3, 0.1), (0.5, -0.9), (0.72, -0.9), (1, 0)), lift)),
         "Body": T(r=(k(t, (0, 0), (0.30, 14), (0.44, -18), (0.58, -10), (0.8, 0), (1, 0)), 0, 0),
                   s=sq(k(t, (0, 0), (0.30, -0.22), (0.44, 0.10), (0.6, 0), (0.78, -0.12), (1, 0)))),
         "Head": T(r=(k(t, (0, 0), (0.3, 10), (0.46, -12), (1, 0)), 0, 0)),
         "ArmL": T(r=(k(t, (0, 0), (0.30, 30), (0.5, -50), (1, 0)), 0, 8)),
         "ArmR": T(r=(k(t, (0, 0), (0.30, 55), (0.44, -135), (0.56, -40), (1, 0)), 0, k(t, (0, 0), (0.3, 10), (0.46, -20), (0.58, 25), (1, 0)))),
         "Shards": T(r=(0, 0, 360 * t * 2)),
         "LegR": T(r=(k(t, (0, 0), (0.30, 30), (0.46, -92), (0.60, -80), (0.8, 10), (1, 0)), 0, 0)),
         "LegL": T(r=(k(t, (0, 0), (0.30, 26), (0.48, 36), (0.62, 20), (1, 0)), 0, 0))}
    return p


# ------------------------------------------------------------------ Pricklet: cactus shaman, rears the staff and fires the needle ring (ranged, release at HIT_T)
def mv_pricklet(clip, t):
    w = t * TAU
    if clip == "walk":
        bob = abs(S(w * 2))
        p = {"Move": T(l=(0, 0, 0.05 * bob)), "Body": T(r=(5, 0, 4 * S(w)), s=sq(-0.02 * bob)),
             "Poncho": T(r=(6 * S(w * 2 + 1), 3 * S(w), 0)), "Head": T(r=(-3, 0, 6 * S(w))),
             "ArmL": T(r=(-20 * S(w), 0, 3)), "ArmR": T(r=(14 * S(w), 0, -3)), "Staff": T(r=(6 * S(w), 0, 0), l=(0, 0, 0.03 * bob)),
             "Needles": T(r=(0, 0, 360 * t))}
        p["LegsL"] = T(r=(-30 * S(w), 0, 0))
        p["LegsR"] = T(r=(30 * S(w), 0, 0))
        return p
    ch = k(t, (0, 0), (0.42, 1), (0.50, 0.8), (1, 0))      # charge: arms up, ring swells
    rel = k(t, (0.46, 0), (0.54, 1), (0.8, 0.6), (1, 0))   # release
    return {"Move": T(l=(0, -0.18 * rel, 0)),
            "Body": T(r=(k(t, (0, 0), (0.42, -9), (0.54, 12), (0.8, 4), (1, 0)), 0, 0), s=sq(0.05 * ch)),
            "Poncho": T(r=(k(t, (0, 0), (0.42, -10), (0.56, 14), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.42, -14), (0.54, 10), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.42, -118), (0.54, -62), (0.8, -50), (1, 0)), 0, -22 * ch)),
            "ArmR": T(r=(k(t, (0, 0), (0.42, -118), (0.54, -62), (0.8, -50), (1, 0)), 0, 22 * ch)),
            "Staff": T(r=(k(t, (0, 0), (0.42, -12), (0.54, 22), (1, 0)), 0, 0), l=(0, 0, 0.18 * ch)),
            "Needles": T(r=(0, 0, 360 * t * (2 + 4 * ch)), l=(0, 0, 0.25 * ch), s=k(t, (0, 1), (0.42, 1.5), (0.54, 0.55), (0.8, 0.9), (1, 1)))}


# ------------------------------------------------------------------ Sunscale Lizard: sun priest. attack = claw rake, attack2 = fire breath (red warning)
def mv_lizard(clip, t):
    w = t * TAU
    if clip == "walk":
        bob = abs(S(w * 2))
        p = {"Move": T(l=(0, 0, 0.05 * bob)), "Body": T(r=(7 + 2 * S(w * 2), 0, 5 * S(w))), "Tail": T(r=(0, 0, 22 * S(w + 0.6))),
             "Head": T(r=(-5, 0, 6 * S(w + 1))), "ArmL": T(r=(-22 * S(w), 0, 3)), "ArmR": T(r=(22 * S(w), 0, -3)),
             "Staff": T(r=(5 * S(w), 0, 0)), "Orb": T(l=(0, 0, 0.05 * S(w * 4)), s=1 + 0.1 * S(w * 4))}
        p["LegL"] = T(r=(-34 * S(w), 0, 0))
        p["LegR"] = T(r=(34 * S(w), 0, 0))
        return p
    if clip == "attack2":
        ch = k(t, (0, 0), (0.36, 1), (0.50, 1), (0.60, 0), (1, 0))                       # inhale, head thrown back
        br = k(t, (0.48, 0), (0.58, 1), (0.82, 1), (1, 0))                               # breathing out, head forward
        return {"Move": T(l=(0, -0.12 * br, 0)),
                "Body": T(r=(k(t, (0, 0), (0.40, -14), (0.56, 16), (0.84, 12), (1, 0)), 0, 0), s=sq(0.07 * ch)),
                "Head": T(r=(k(t, (0, 0), (0.40, -34), (0.56, 22), (0.84, 16), (1, 0)), 0, 3 * S(t * TAU * 10) * br)),
                "Tail": T(r=(k(t, (0, 0), (0.4, 14), (0.6, -8), (1, 0)), 0, 14 * S(w))),
                "ArmL": T(r=(k(t, (0, 0), (0.40, -26), (0.58, -12), (1, 0)), 0, -k(t, (0, 0), (0.4, 12), (0.6, 30), (1, 0)))),
                "ArmR": T(r=(k(t, (0, 0), (0.40, -26), (0.58, -12), (1, 0)), 0, k(t, (0, 0), (0.4, 12), (0.6, 30), (1, 0)))),
                "Staff": T(r=(k(t, (0, 0), (0.4, 6), (0.6, -8), (1, 0)), 0, 0)),
                "Orb": T(l=(0, 0, 0.12 * ch), s=1 + 0.35 * ch + 0.15 * br * S(t * TAU * 12)),
                "LegL": T(r=(8 * ch, 0, 0)), "LegR": T(r=(-8 * ch, 0, 0))}
    rake = k(t, (0, 0), (0.34, 1), (0.50, 0), (1, 0))
    return {"Move": T(l=(0, k(t, (0, 0), (0.34, 0.1), (0.5, -0.35), (0.7, -0.2), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.34, -10), (0.50, 14), (0.74, 4), (1, 0)), 0, k(t, (0, 0), (0.34, 14), (0.5, -16), (1, 0)))),
            "Head": T(r=(k(t, (0, 0), (0.34, -6), (0.5, 14), (1, 0)), 0, k(t, (0, 0), (0.34, 8), (0.5, -10), (1, 0)))),
            "Tail": T(r=(0, 0, k(t, (0, 0), (0.34, -12), (0.5, 16), (1, 0)))),
            "ArmR": T(r=(k(t, (0, 0), (0.34, -150), (0.50, -34), (0.7, -22), (1, 0)), 0, k(t, (0, 0), (0.34, 22), (0.5, -28), (1, 0)))),
            "ArmL": T(r=(k(t, (0, 0), (0.34, -20), (0.5, -48), (1, 0)), 0, -8)),
            "Staff": T(r=(k(t, (0, 0), (0.34, 8), (0.5, -6), (1, 0)), 0, 0)), "Orb": T(s=1 + 0.1 * rake),
            "LegL": T(r=(k(t, (0, 0), (0.34, 10), (0.5, -14), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.34, -10), (0.5, 14), (1, 0)), 0, 0))}


# ------------------------------------------------------------------ Dust Jackal: scimitar + round shield, one slash
def mv_jackal(clip, t):
    w = t * TAU
    if clip == "walk":
        bob = abs(S(w * 2))
        p = {"Move": T(l=(0, 0, 0.06 * bob)), "Body": T(r=(10 + 2 * S(w * 2), 0, 5 * S(w))), "Head": T(r=(-7, 0, 5 * S(w + 1))),
             "ArmR": T(r=(24 * S(w), 0, -4)), "ArmL": T(r=(-14 * S(w), 0, 4)), "Tail": T(r=(0, 0, 20 * S(w * 2)))}
        p["LegL"] = T(r=(-40 * S(w), 0, 0))
        p["LegR"] = T(r=(40 * S(w), 0, 0))
        return p
    return {"Move": T(l=(0, k(t, (0, 0), (0.34, 0.12), (0.50, -0.55), (0.70, -0.3), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.34, -8), (0.50, 18), (0.74, 6), (1, 0)), 0, k(t, (0, 0), (0.34, 26), (0.5, -26), (0.72, -8), (1, 0)))),
            "Head": T(r=(k(t, (0, 0), (0.34, -6), (0.5, 14), (1, 0)), 0, k(t, (0, 0), (0.34, 10), (0.5, -12), (1, 0)))),
            "ArmR": T(r=(k(t, (0, 0), (0.34, -160), (0.50, -22), (0.72, -12), (1, 0)), 0, k(t, (0, 0), (0.34, 26), (0.5, -32), (1, 0)))),
            "ArmL": T(r=(k(t, (0, 0), (0.34, -30), (0.5, -62), (0.8, -30), (1, 0)), 0, 10)),
            "Tail": T(r=(0, 0, k(t, (0, 0), (0.34, -14), (0.5, 20), (1, 0)))),
            "LegL": T(r=(k(t, (0, 0), (0.34, 14), (0.5, -26), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.34, -10), (0.5, 28), (1, 0)), 0, 0))}


# ------------------------------------------------------------------ Scorch Scorpion: attack = pinch, attack2 = fire-tail stab (red warning)
def mv_scorpion(clip, t):
    w = t * TAU
    if clip == "walk":
        p = {"Move": T(l=(0, 0, 0.02 * abs(S(w * 2)))), "Body": T(r=(1, 0, 4 * S(w))), "Brazier": T(r=(0, 0, 3 * S(w)), s=1 + 0.03 * S(w * 4)),
             "Head": T(r=(0, 0, 5 * S(w * 2))), "Tail": T(r=(6 * S(w * 2), 0, 8 * S(w))),
             "ClawL": T(r=(4 * S(w * 2), 0, 8 * S(w * 2 + 1))), "ClawR": T(r=(4 * S(w * 2 + 1), 0, -8 * S(w * 2)))}
        for n, ph in (("L", 0), ("R", 3.1)):
            p["Legs" + n] = T(r=(0, 0, 12 * S(w * 2 + ph)), l=(0, 0, 0.02 * max(0, S(w * 2 + ph))))
        return p
    if clip == "attack2":
        draw = k(t, (0, 0), (0.30, 1), (0.40, 1), (0.52, 0), (1, 0))                    # tail drawn back / up
        st = k(t, (0.40, 0), (0.52, 1), (0.74, 0.8), (1, 0))                            # stab forward
        return {"Move": T(l=(0, 0.1 * draw - 0.45 * st, 0)),
                "Body": T(r=(k(t, (0, 0), (0.30, -9), (0.52, 8), (0.8, 3), (1, 0)), 0, 0), s=sq(0.03 * st)),
                "Brazier": T(r=(0, 0, 0), s=1 + 0.15 * draw),
                "Head": T(r=(k(t, (0, 0), (0.3, -6), (0.52, 10), (1, 0)), 0, 0)),
                "Tail": T(r=(k(t, (0, 0), (0.30, -34), (0.40, -38), (0.52, 38), (0.78, 30), (1, 0)), 0, 3 * S(t * TAU * 12) * draw)),
                "ClawL": T(r=(0, 0, -10 * draw + 6 * st)), "ClawR": T(r=(0, 0, 10 * draw - 6 * st)),
                "LegsL": T(r=(0, 0, 4 * st)), "LegsR": T(r=(0, 0, -4 * st))}
    a = k(t, (0, 0), (0.34, -40), (0.44, -42), (0.50, 20), (0.68, 12), (1, 0))
    return {"Move": T(l=(0, k(t, (0, 0), (0.34, 0.1), (0.5, -0.36), (0.66, -0.26), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.34, -6), (0.5, 8), (0.7, 2), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.34, -7), (0.5, 9), (1, 0)), 0, 0)),
            "Tail": T(r=(k(t, (0, 0), (0.34, 10), (0.5, -6), (1, 0)), 0, 0)),
            "ClawL": T(r=(k(t, (0, 0), (0.34, -14), (0.5, 8), (1, 0)), 0, a)), "ClawR": T(r=(k(t, (0, 0), (0.34, -14), (0.5, 8), (1, 0)), 0, -a)),
            "LegsL": T(r=(0, 0, 8 * arc(t, 0.3, 0.7) * S(t * TAU * 8))), "LegsR": T(r=(0, 0, -8 * arc(t, 0.3, 0.7) * S(t * TAU * 8)))}


# ------------------------------------------------------------------ Sandstone Sentinel: both fists overhead, then the ground slam (red warning circle)
def mv_sentinel(clip, t):
    w = t * TAU
    if clip == "walk":
        bob = abs(S(w))
        return {"Move": T(l=(0, 0, 0.04 * bob)), "Body": T(r=(2, 0, 3 * S(w))), "Torso": T(r=(1.5 * S(w * 2), 0, 5 * S(w))),
                "Head": T(r=(-2, 0, 6 * S(w + 1))), "ArmL": T(r=(-14 * S(w), 0, 2), l=(0, 0, 0.03 * S(w * 2))),
                "ArmR": T(r=(14 * S(w), 0, -2), l=(0, 0, 0.03 * S(w * 2 + 1.5))), "LegL": T(r=(-26 * S(w), 0, 0)), "LegR": T(r=(26 * S(w), 0, 0)),
                "Float": T(r=(0, 0, 360 * t), l=(0, 0, 0.05 * S(w * 2))), "Halo": T(r=(0, 6 * S(w), 5 * S(w * 2)))}
    up = k(t, (0, 0), (0.44, 1), (0.52, 1), (0.60, 0), (1, 0))
    dn = k(t, (0.46, 0), (0.58, 1), (0.74, 0.8), (1, 0))
    return {"Move": T(l=(0, -0.25 * dn, -0.12 * dn)),
            "Body": T(r=(0, 0, 0), s=sq(-0.04 * dn)),
            "Torso": T(r=(k(t, (0, 0), (0.44, -16), (0.58, 24), (0.8, 14), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.44, -10), (0.58, 16), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.44, -160), (0.58, -22), (0.8, -12), (1, 0)), 0, -10 * up)),
            "ArmR": T(r=(k(t, (0, 0), (0.44, -160), (0.58, -22), (0.8, -12), (1, 0)), 0, 10 * up)),
            "LegL": T(r=(k(t, (0, 0), (0.44, 8), (0.6, -14), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.44, -6), (0.6, 12), (1, 0)), 0, 0)),
            "Float": T(r=(0, 0, 360 * t * (1.5 + 2 * up)), l=(0, 0, 0.3 * up - 0.1 * dn), s=1 + 0.2 * up),
            "Halo": T(r=(0, 10 * S(t * TAU * 8) * dn, 6 * S(t * TAU * 3)), s=1 + 0.08 * up)}


# ------------------------------------------------------------------ Mirage Djinn: twirls both hands, flings a whirlwind (ranged, release at HIT_T)
def mv_djinn(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.08 * S(w * 2))), "Body": T(r=(6, 0, 0)), "Smoke": T(r=(0, 0, 360 * t * 2)),
                "Torso": T(r=(4 + 2 * S(w * 2), 0, 6 * S(w))), "Head": T(r=(-3, 0, 6 * S(w + 1))),
                "ArmL": T(r=(-18 * S(w * 2), 0, 8), l=(0, 0, 0.05 * S(w * 2))), "ArmR": T(r=(-18 * S(w * 2 + 1.5), 0, -8), l=(0, 0, 0.05 * S(w * 2 + 1.5))),
                "Ground": T(r=(0, 0, -360 * t))}
    sp = k(t, (0, 0), (0.44, 1), (0.52, 0.7), (1, 0))
    rel = k(t, (0.46, 0), (0.54, 1), (0.8, 0.5), (1, 0))
    return {"Move": T(l=(0, -0.2 * rel, 0.15 * sp)),
            "Body": T(r=(0, 0, 0)), "Smoke": T(r=(0, 0, 360 * t * (2 + 5 * sp)), s=1 + 0.12 * sp),
            "Torso": T(r=(k(t, (0, 0), (0.44, -8), (0.54, 16), (0.8, 6), (1, 0)), 0, 40 * S(t * TAU * 2) * sp)),
            "Head": T(r=(k(t, (0, 0), (0.44, -10), (0.54, 10), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.44, -110), (0.54, -78), (0.8, -50), (1, 0)), 0, -24 - 40 * S(t * TAU * 3) * sp)),
            "ArmR": T(r=(k(t, (0, 0), (0.44, -110), (0.54, -78), (0.8, -50), (1, 0)), 0, 24 + 40 * S(t * TAU * 3 + 3.1) * sp)),
            "Ground": T(r=(0, 0, -360 * t * (1 + 3 * sp)))}


MOVES = {"DuneScuttler": mv_scuttler, "SandJerboa": mv_jerboa, "Pricklet": mv_pricklet, "SunscaleLizard": mv_lizard,
         "DustJackal": mv_jackal, "ScorchScorpion": mv_scorpion, "SandstoneSentinel": mv_sentinel, "MirageDjinn": mv_djinn}
