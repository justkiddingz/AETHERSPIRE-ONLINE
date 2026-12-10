"""
FLOOR 5 roster v3 (A Ashmole, B Cinderspine, C Basalt Ram, D Lavafin, E Slag Titan, F Crucible Wisp): IDLE poses (user 2026-12-10 "ทำ idle ได้เลย").
exec'd by f5_rework_anim_v3.py (needs T, sq, S, TAU, math). Restricted subset (no loops) so it can be ported to Luau later like F4.
Axes (Blender): front = -Y. Euler (rx, ry, rz): +rx nods forward, rz yaws, ry rolls.
"""


def k(t, *keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            return v0 + (v1 - v0) * u * u * (3 - 2 * u)
    return keys[-1][1]


def idle_A(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.02 * S(w * 2)), r=(2.5 * S(w * 2), 0, 3 * S(w)), s=sq(0.02 * S(w * 2))),
            "Head": T(r=(7 * S(w * 4 + 0.6), 0, 22 * S(w + 0.4))),
            "Jaw": T(r=(3 + 3 * S(w * 4 + 1), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.25, -16), (0.5, 0), (1, 0)), 0, 3 * S(w))),
            "ArmR": T(r=(k(t, (0, 0), (0.55, 0), (0.8, -16), (1, 0)), 0, -3 * S(w))),
            "LegL": T(r=(2 * S(w * 2), 0, 0)), "LegR": T(r=(-2 * S(w * 2), 0, 0)),
            "Tail": T(r=(0, 0, 18 * S(w + 1.4)))}


def idle_B(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.03 * S(w * 2)), r=(3 * S(w * 2), 0, 3 * S(w)), s=sq(0.025 * S(w * 2))),
            "Head": T(r=(6 * S(w * 3 + 0.5), 0, 24 * S(w + 0.2))),
            "ArmL": T(r=(8 * S(w * 3 + 1), 0, 6 * S(w * 2))), "ArmR": T(r=(8 * S(w * 3 + 3), 0, -6 * S(w * 2))),
            "LegL": T(r=(3 * S(w * 2), 0, 0)), "LegR": T(r=(-3 * S(w * 2), 0, 0)),
            "Tail": T(r=(6 * S(w * 2), 0, 22 * S(w + 0.8)))}


def idle_C(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.03 * S(w * 2)), r=(2 * S(w * 2), 0, 2 * S(w)), s=sq(0.03 * S(w * 2))),
            "Head": T(r=(k(t, (0, 0), (0.3, 12), (0.55, 12), (0.8, -4), (1, 0)), 0, 8 * S(w))),
            "Leg0L": T(r=(k(t, (0, 0), (0.6, 0), (0.7, -26), (0.85, 12), (1, 0)), 0, 0)), "Leg0R": T(r=(0, 0, 0)),
            "Leg1L": T(r=(0, 0, 0)), "Leg1R": T(r=(2 * S(w * 2), 0, 0)),
            "Tail": T(r=(0, 0, 20 * S(w * 2 + 1)))}


def idle_D(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.02 * S(w * 2)), r=(2 * S(w * 2), 0, 7 * S(w))),
            "Head": T(r=(5 * S(w * 2 + 0.7), 0, 16 * S(w + 0.9))),
            "Leg0L": T(r=(6 * S(w), 0, 0)), "Leg0R": T(r=(-6 * S(w), 0, 0)),
            "Leg1L": T(r=(-6 * S(w), 0, 0)), "Leg1R": T(r=(6 * S(w), 0, 0)),
            "Tail": T(r=(10 * S(w * 2), 0, 14 * S(w + 1.6)))}


def idle_E(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.03 * S(w * 2)), r=(1.5 * S(w * 2), 0, 2 * S(w)), s=sq(0.02 * S(w * 2))),
            "Head": T(r=(3 * S(w * 2 + 1), 0, 18 * S(w + 0.5))),
            "ArmR": T(r=(k(t, (0, 0), (0.35, -22), (0.55, -22), (0.75, 4), (1, 0)), 0, 2 * S(w))),
            "ArmL": T(r=(6 * S(w * 3 + 1), 0, 5 * S(w * 2)))}


def idle_F(t):
    w = t * TAU
    return {"Move": T(l=(0, 0, 0.22 * S(w))),
            "Body": T(r=(3 * S(w + 0.6), 3 * S(w + 1.5), 6 * S(w)), s=sq(0.03 * S(w * 2))),
            "Head": T(r=(4 * S(w * 2), 0, 18 * S(w + 0.3))),
            "Arm": T(r=(14 * S(w * 2), 8 * S(w * 2 + 1), 10 * S(w + 1))),
            "Tail": T(r=(14 * S(w * 2 + 3.1), 8 * S(w * 2 + 4), 10 * S(w + 4)))}


def step(x, n=6):
    return math.floor(x * n + 0.5) / n


def dcurve(t):
    return k(t, (0, 0), (0.2, -0.2), (0.62, 1), (0.76, 0.93), (0.86, 1), (1, 1))


HIT_T = {"Ashmole": 0.55, "Cinderspine": 0.50, "Basaltram": 0.52, "Lavafin": 0.50, "Slagtitan": 0.56, "Crucible": 0.50}


def mv_A(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.04 * abs(S(w * 2)))),
                "Body": T(r=(3 + S(w * 2), 0, 5 * S(w))),
                "Head": T(r=(-3, 0, 10 * S(w + 1))), "Jaw": T(r=(2, 0, 0)),
                "ArmL": T(r=(-26 * S(w), 0, 3)), "ArmR": T(r=(26 * S(w), 0, -3)),
                "LegL": T(r=(22 * S(w), 0, 0)), "LegR": T(r=(-22 * S(w), 0, 0)),
                "Tail": T(r=(0, 0, 20 * S(w + 2)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.45 * d)),
                "Body": T(r=(18 * d, 8 * d, 6 * d)), "Head": T(r=(38 * d, 0, 20 * d)), "Jaw": T(r=(22 * d, 0, 0)),
                "ArmL": T(r=(-30 * d, 0, -36 * d)), "ArmR": T(r=(-24 * d, 0, 36 * d)),
                "LegL": T(r=(30 * d, 0, 8 * d)), "LegR": T(r=(26 * d, 0, -8 * d)), "Tail": T(r=(0, 0, 36 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.25), (0.55, -0.7), (0.78, -0.3), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -12), (0.55, 16), (0.78, 4), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -20), (0.55, 28), (1, 0)), 0, 0)),
            "Jaw": T(r=(k(t, (0, 0), (0.30, 5), (0.5, 34), (0.7, 8), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 50), (0.40, 58), (0.55, -52), (0.78, -14), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 50), (0.44, 58), (0.58, -52), (0.8, -14), (1, 0)), 0, 0)),
            "LegL": T(r=(k(t, (0, 0), (0.30, -8), (0.55, 8), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.30, -8), (0.55, 8), (1, 0)), 0, 0)),
            "Tail": T(r=(0, 0, k(t, (0, 0), (0.30, 18), (0.55, -20), (1, 0))))}


def mv_B(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * abs(S(w * 2)))),
                "Body": T(r=(4 + S(w * 2), 0, 4 * S(w))), "Head": T(r=(-4, 0, 10 * S(w + 1))),
                "ArmL": T(r=(-20 * S(w), 0, 4)), "ArmR": T(r=(20 * S(w), 0, -4)),
                "LegL": T(r=(26 * S(w), 0, 0)), "LegR": T(r=(-26 * S(w), 0, 0)),
                "Tail": T(r=(0, 0, 22 * S(w + 2)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.9 * d)),
                "Body": T(r=(-70 * d, 0, 8 * d)), "Head": T(r=(-30 * d, 0, 20 * d)),
                "ArmL": T(r=(-50 * d, 0, -40 * d)), "ArmR": T(r=(-40 * d, 0, 40 * d)),
                "LegL": T(r=(40 * d, 0, 10 * d)), "LegR": T(r=(30 * d, 0, -10 * d)), "Tail": T(r=(-20 * d, 0, 30 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.3), (0.5, -0.15), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, 16), (0.45, 18), (0.50, -14), (0.78, -4), (1, 0)), 0, 0),
                      s=sq(k(t, (0, 0), (0.30, 0.08), (0.5, -0.05), (1, 0)))),
            "Head": T(r=(k(t, (0, 0), (0.30, -14), (0.5, 12), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, -30), (0.5, 14), (1, 0)), 0, 0)), "ArmR": T(r=(k(t, (0, 0), (0.30, -30), (0.5, 14), (1, 0)), 0, 0)),
            "LegL": T(r=(k(t, (0, 0), (0.30, 6), (0.5, -4), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.30, 6), (0.5, -4), (1, 0)), 0, 0)),
            "Tail": T(r=(k(t, (0, 0), (0.30, 26), (0.5, -18), (1, 0)), 0, 0))}


def mv_C(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * abs(S(w * 2)))),
                "Body": T(r=(2 * S(w * 2), 0, 3 * S(w))), "Head": T(r=(5 * S(w * 2 + 1), 0, 8 * S(w))),
                "Leg0L": T(r=(24 * S(w), 0, 0)), "Leg0R": T(r=(-24 * S(w), 0, 0)),
                "Leg1L": T(r=(-24 * S(w), 0, 0)), "Leg1R": T(r=(24 * S(w), 0, 0)),
                "Tail": T(r=(0, 0, 16 * S(w + 1)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.5 * d)),
                "Body": T(r=(6 * d, 70 * d, 6 * d)), "Head": T(r=(30 * d, 0, 20 * d)),
                "Leg0L": T(r=(0, 0, 30 * d)), "Leg0R": T(r=(0, 0, -30 * d)), "Leg1L": T(r=(0, 0, 36 * d)), "Leg1R": T(r=(0, 0, -36 * d)),
                "Tail": T(r=(0, 0, 30 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.5), (0.52, -1.1), (0.78, -0.5), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -10), (0.52, 14), (0.78, 4), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -22), (0.52, 38), (0.78, 10), (1, 0)), 0, 0)),
            "Leg0L": T(r=(k(t, (0, 0), (0.30, 14), (0.52, -16), (1, 0)), 0, 0)), "Leg0R": T(r=(k(t, (0, 0), (0.30, 14), (0.52, -16), (1, 0)), 0, 0)),
            "Leg1L": T(r=(k(t, (0, 0), (0.30, -10), (0.52, 10), (1, 0)), 0, 0)), "Leg1R": T(r=(k(t, (0, 0), (0.30, -10), (0.52, 10), (1, 0)), 0, 0)),
            "Tail": T(r=(0, 0, k(t, (0, 0), (0.30, 16), (0.52, -16), (1, 0))))}


def mv_D(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.03 * abs(S(w * 2)))),
                "Body": T(r=(2 * S(w * 2), 0, 12 * S(w))), "Head": T(r=(4 * S(w * 2), 0, 14 * S(w + 1.5))),
                "Leg0L": T(r=(24 * S(w), 0, 0)), "Leg0R": T(r=(-24 * S(w), 0, 0)),
                "Leg1L": T(r=(-24 * S(w), 0, 0)), "Leg1R": T(r=(24 * S(w), 0, 0)),
                "Tail": T(r=(8 * S(w * 2), 0, 20 * S(w + 2)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.35 * d)),
                "Body": T(r=(10 * d, 90 * d, 12 * d)), "Head": T(r=(30 * d, 0, 30 * d)),
                "Leg0L": T(r=(0, 0, 30 * d)), "Leg0R": T(r=(0, 0, -30 * d)), "Leg1L": T(r=(0, 0, 30 * d)), "Leg1R": T(r=(0, 0, -30 * d)),
                "Tail": T(r=(-40 * d, 0, 24 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.2), (0.5, -0.1), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, 14), (0.5, -10), (0.78, -2), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -26), (0.5, 22), (0.78, 6), (1, 0)), 0, 0)),
            "Tail": T(r=(k(t, (0, 0), (0.30, -30), (0.5, 20), (1, 0)), 0, 0)),
            "Leg0L": T(r=(k(t, (0, 0), (0.30, -6), (0.5, 6), (1, 0)), 0, 0)), "Leg0R": T(r=(k(t, (0, 0), (0.30, -6), (0.5, 6), (1, 0)), 0, 0))}


def mv_E(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.07 * abs(S(w * 2)))),
                "Body": T(r=(2, 0, 5 * S(w)), s=sq(0.01 * S(w * 2))), "Head": T(r=(2 * S(w * 2), 0, 6 * S(w + 1))),
                "ArmR": T(r=(10 * S(w), 0, -2)), "ArmL": T(r=(-26 * S(w), 0, 3)),
                "LegL": T(r=(20 * S(w), 0, 0)), "LegR": T(r=(-20 * S(w), 0, 0))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -1.0 * d)),
                "Body": T(r=(60 * d, 0, 10 * d)), "Head": T(r=(30 * d, 0, 22 * d)),
                "ArmR": T(r=(-50 * d, 0, 34 * d)), "ArmL": T(r=(-40 * d, 0, -30 * d)),
                "LegL": T(r=(24 * d, 0, 8 * d)), "LegR": T(r=(20 * d, 0, -8 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.3), (0.56, -0.9), (0.8, -0.4), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -16), (0.42, -20), (0.56, 22), (0.8, 6), (1, 0)), 0, k(t, (0, 0), (0.30, 10), (0.56, -8), (1, 0)))),
            "Head": T(r=(k(t, (0, 0), (0.30, -10), (0.56, 16), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, -120), (0.44, -135), (0.56, 40), (0.8, 14), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 30), (0.56, -24), (1, 0)), 0, 0)),
            "LegL": T(r=(k(t, (0, 0), (0.30, -8), (0.56, 10), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.30, 8), (0.56, -10), (1, 0)), 0, 0))}


def mv_F(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.2 * S(w * 2))),
                "Body": T(r=(6, 4 * S(w), 6 * S(w))), "Head": T(r=(4 * S(w * 2), 0, 14 * S(w + 1))),
                "Arm": T(r=(20 * S(w * 2), 8 * S(w * 2 + 1), 10 * S(w))), "Tail": T(r=(20 * S(w * 2 + 3.1), 8 * S(w * 2 + 4), 10 * S(w + 3)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -1.7 * d)),
                "Body": T(r=(24 * d, 18 * d, 12 * d), s=sq(-0.25 * d)), "Head": T(r=(30 * d, 0, 20 * d)),
                "Arm": T(r=(50 * d, 20 * d, 30 * d)), "Tail": T(r=(-50 * d, 20 * d, -30 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.3), (0.5, -0.2), (1, 0)), k(t, (0, 0), (0.30, 0.3), (0.5, 0.0), (1, 0)))),
            "Body": T(r=(k(t, (0, 0), (0.30, -18), (0.5, 16), (0.78, 4), (1, 0)), 0, 0), s=sq(k(t, (0, 0), (0.30, 0.10), (0.5, -0.06), (1, 0)))),
            "Head": T(r=(k(t, (0, 0), (0.30, -14), (0.5, 20), (1, 0)), 0, 0)),
            "Arm": T(r=(k(t, (0, 0), (0.30, -28), (0.5, 40), (0.78, 8), (1, 0)), 0, 0)), "Tail": T(r=(k(t, (0, 0), (0.30, 28), (0.5, -40), (0.78, -8), (1, 0)), 0, 0))}


MOVES = {"A_Ashmole": mv_A, "B_Cinderspine": mv_B, "C_Basaltram": mv_C, "D_Lavafin": mv_D, "E_Slagtitan": mv_E, "F_Crucible": mv_F}
IDLES = {"A_Ashmole": idle_A, "B_Cinderspine": idle_B, "C_Basaltram": idle_C, "D_Lavafin": idle_D, "E_Slagtitan": idle_E, "F_Crucible": idle_F}
