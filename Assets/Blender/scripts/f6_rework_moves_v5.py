"""
FLOOR 6 roster v5 (A Cogfang, B Rain Wraith, C Belfry Crab, D Skyray, E Tempest Stag, F Orrery Eye): idle / walk / attack / death poses.
exec'd by f6_rework_anim_v5.py (needs T, sq, S, TAU, math). Restricted subset (no loops, no helper calls except k/sq/abs/dcurve) so tools/f6_to_luau.py can port it to Luau.
Axes (Blender): front = -Y. Euler (rx, ry, rz): +rx nods forward, rz yaws, ry rolls (wings: left ry negative = up).
"""


def k(t, *keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            return v0 + (v1 - v0) * u * u * (3 - 2 * u)
    return keys[-1][1]


def dcurve(t):
    return k(t, (0, 0), (0.2, -0.2), (0.62, 1), (0.76, 0.93), (0.86, 1), (1, 1))


HIT_T = {"Cogfang": 0.50, "Wraith": 0.55, "Crab": 0.56, "Skyray": 0.50, "Stag": 0.55, "Orrery": 0.55}


# ------------------------------------------------------------------ idle
def idle_A(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.012 * S(w * 2)), r=(1.2 * S(w), 0, 1.0 * S(w + 1)), s=sq(0.012 * S(w * 2))),
            "Head": T(r=(3 * S(w + 0.6), 0, 6 * S(w))),
            "Tail": T(r=(2 * S(w * 2), 0, 9 * S(w * 2 + 1))),
            "LegL": T(r=(1.5 * S(w + 1), 0, 0)), "LegR": T(r=(-1.5 * S(w + 1), 0, 0))}


def idle_B(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.07 * S(w)), r=(2 * S(w), 0, 3 * S(w + 1))),
            "Head": T(r=(3 * S(w + 1.2), 0, 6 * S(w + 2))),
            "ArmL": T(r=(5 * S(w), 0, -4 * S(w + 1))), "ArmR": T(r=(3 * S(w + 0.5), 0, 3 * S(w)))}


def idle_C(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.014 * S(w * 2)), r=(0, 0, 1.5 * S(w))),
            "ArmL": T(r=(0, 0, -9 * S(w + 1.5))), "ArmR": T(r=(0, 0, 6 * S(w))),
            "LegL": T(r=(4 * S(w * 2), 0, 2 * S(w))), "LegR": T(r=(-4 * S(w * 2 + 1), 0, -2 * S(w))),
            "Shell": T(r=(2 * S(w), 0, 2.5 * S(w + 1)))}


def idle_D(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.08 * S(w)), r=(3 * S(w + 1.2), 0, 2 * S(w))),
            "WingL": T(r=(0, -14 * S(w), 3 * S(w + 1))), "WingR": T(r=(0, 14 * S(w), -3 * S(w + 1))),
            "Tail": T(r=(5 * S(w + 1), 0, 8 * S(w)))}


def idle_E(t):
    w = t * TAU
    return {"Body": T(l=(0.01 * S(w), 0, 0.01 * S(w * 2)), r=(0.8 * S(w * 2), 0, 0), s=sq(0.01 * S(w * 2))),
            "Head": T(r=(4 * S(w + 0.4), 0, 9 * S(w - 0.5))),
            "Tail": T(r=(0, 0, 10 * S(w * 2))),
            "LegL": T(r=(1 * S(w), 0, 0)), "LegR": T(r=(-1 * S(w), 0, 0))}


def idle_F(t):
    w = t * TAU
    return {"Eye": T(l=(0, 0, 0.05 * S(w)), r=(4 * S(w), 0, 8 * S(w + 1.5))),
            "Ring": T(r=(0, 360 * t, 0)), "RingR": T(r=(10 * S(w), 0, 0)), "RingL": T(r=(0, 0, 12 * S(w + 1))),
            "Tent": T(r=(5 * S(w), 0, 5 * S(w + 1)))}


# ------------------------------------------------------------------ walk / attack / death
def mv_A(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.03 * abs(S(w * 2)))),
                "Body": T(r=(2 + S(w * 2), 0, 3 * S(w))), "Head": T(r=(-3, 0, 6 * S(w + 1))),
                "Tail": T(r=(0, 0, 18 * S(w * 2))),
                "LegL": T(r=(26 * S(w), 0, 0)), "LegR": T(r=(-26 * S(w), 0, 0))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.38 * d)),
                "Body": T(r=(8 * d, 75 * d, 0)), "Head": T(r=(24 * d, 0, 18 * d)),
                "Tail": T(r=(0, 0, 30 * d)),
                "LegL": T(r=(30 * d, 0, 14 * d)), "LegR": T(r=(-24 * d, 0, -14 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.28, 0.2), (0.5, -0.75), (0.8, -0.3), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.28, -10), (0.5, 16), (0.8, 4), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.28, -22), (0.5, 24), (0.7, 12), (1, 0)), 0, 0)),
            "Tail": T(r=(0, 0, k(t, (0, 0), (0.28, 20), (0.5, -26), (1, 0)))),
            "LegL": T(r=(k(t, (0, 0), (0.28, -12), (0.5, 20), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.28, 12), (0.5, -18), (1, 0)), 0, 0))}


def mv_B(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * S(w * 2))),
                "Body": T(r=(5, 0, 4 * S(w))), "Head": T(r=(-3, 0, 6 * S(w + 1))),
                "ArmL": T(r=(-12 * S(w), 0, -3)), "ArmR": T(r=(14 * S(w), 0, 3))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.45 * d)),
                "Body": T(r=(-70 * d, 0, 6 * d)), "Head": T(r=(-30 * d, 0, 16 * d)),
                "ArmL": T(r=(-40 * d, 0, -50 * d)), "ArmR": T(r=(-60 * d, 0, 55 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.3, 0.12), (0.5, -0.22), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.3, -10), (0.5, 14), (0.8, 3), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.3, -12), (0.5, 12), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.3, -50), (0.5, -20), (1, 0)), 0, k(t, (0, 0), (0.3, 20), (1, 0)))),
            "ArmR": T(r=(k(t, (0, 0), (0.3, -130), (0.45, -140), (0.55, 25), (0.8, 8), (1, 0)), 0, 0))}


def mv_C(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.025 * abs(S(w * 2)))),
                "Body": T(r=(0, 0, 3 * S(w))),
                "ArmL": T(r=(0, 0, -7 * S(w))), "ArmR": T(r=(0, 0, 5 * S(w))),
                "LegL": T(r=(18 * S(w * 2), 0, 6 * S(w))), "LegR": T(r=(-18 * S(w * 2), 0, -6 * S(w))),
                "Shell": T(r=(3 * S(w * 2), 0, 3 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.2 * d)),
                "Body": T(r=(10 * d, 30 * d, 0)), "ArmL": T(r=(0, 0, 40 * d)), "ArmR": T(r=(-20 * d, 0, -50 * d)),
                "LegL": T(r=(0, 0, 55 * d)), "LegR": T(r=(0, 0, -55 * d)),
                "Shell": T(r=(25 * d, 0, 40 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.3, 0.15), (0.54, -0.5), (0.8, -0.2), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.3, -8), (0.54, 14), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.3, -55), (0.42, -62), (0.54, 38), (0.8, 10), (1, 0)), 0, k(t, (0, 0), (0.3, 18), (0.54, -22), (1, 0)))),
            "ArmL": T(r=(k(t, (0, 0), (0.3, -28), (0.54, 18), (1, 0)), 0, k(t, (0, 0), (0.54, 14), (1, 0)))),
            "LegL": T(r=(k(t, (0, 0), (0.3, -8), (0.54, 10), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.3, 8), (0.54, -10), (1, 0)), 0, 0)),
            "Shell": T(r=(k(t, (0, 0), (0.3, -6), (0.54, 10), (1, 0)), 0, 0))}


def mv_D(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.08 * S(w * 2))),
                "Body": T(r=(5 * S(w * 2 + 1), 0, 3 * S(w))),
                "WingL": T(r=(0, -22 * S(w * 2), 4 * S(w * 2 + 1))), "WingR": T(r=(0, 22 * S(w * 2), -4 * S(w * 2 + 1))),
                "Tail": T(r=(6 * S(w * 2 + 1), 0, 14 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -1.0 * d)),
                "Body": T(r=(30 * d, 40 * d, 10 * d)),
                "WingL": T(r=(0, 62 * d, 0)), "WingR": T(r=(0, -62 * d, 0)),
                "Tail": T(r=(40 * d, 0, 30 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.3, 0.2), (0.5, -0.25), (1, 0)), k(t, (0, 0), (0.3, 0.12), (0.5, -0.1), (1, 0)))),
            "Body": T(r=(k(t, (0, 0), (0.3, -14), (0.5, 12), (1, 0)), 0, 0)),
            "WingL": T(r=(0, k(t, (0, 0), (0.3, -46), (0.5, 20), (0.8, -6), (1, 0)), 0)), "WingR": T(r=(0, k(t, (0, 0), (0.3, 46), (0.5, -20), (0.8, 6), (1, 0)), 0)),
            "Tail": T(r=(k(t, (0, 0), (0.3, -24), (0.5, 20), (1, 0)), 0, k(t, (0, 0), (0.3, 16), (0.5, -18), (1, 0))))}


def mv_E(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.03 * abs(S(w * 2)))),
                "Body": T(r=(1.5 * S(w * 2), 0, 2 * S(w))), "Head": T(r=(-2 + 3 * S(w * 2), 0, 5 * S(w + 1))),
                "Tail": T(r=(0, 0, 14 * S(w * 2))),
                "LegL": T(r=(24 * S(w), 0, 0)), "LegR": T(r=(-24 * S(w), 0, 0))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.55 * d)),
                "Body": T(r=(6 * d, 78 * d, 0)), "Head": T(r=(28 * d, 0, 22 * d)),
                "Tail": T(r=(0, 0, 34 * d)),
                "LegL": T(r=(30 * d, 0, 16 * d)), "LegR": T(r=(-26 * d, 0, -16 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.3, 0.12), (0.55, -0.55), (0.8, -0.2), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.3, -16), (0.55, 14), (0.8, 3), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.3, -24), (0.55, 28), (0.8, 8), (1, 0)), 0, k(t, (0, 0), (0.55, 10), (1, 0)))),
            "Tail": T(r=(0, 0, k(t, (0, 0), (0.3, 18), (0.55, -24), (1, 0)))),
            "LegL": T(r=(k(t, (0, 0), (0.3, -26), (0.55, 14), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.3, -26), (0.55, 14), (1, 0)), 0, 0))}


def mv_F(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.0)),
                "Eye": T(l=(0, 0, 0.06 * S(w * 2)), r=(3 * S(w * 2), 0, 8 * S(w))),
                "Ring": T(r=(0, 360 * t * 2, 0)), "RingR": T(r=(14 * S(w), 0, 0)), "RingL": T(r=(0, 0, 16 * S(w + 1))),
                "Tent": T(r=(9 * S(w * 2), 0, 9 * S(w * 2 + 1)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.8 * d)),
                "Eye": T(r=(30 * d, 0, 40 * d), s=1 - 0.2 * d),
                "Ring": T(r=(0, 200 * d, 0), s=1 - 0.95 * d), "RingR": T(r=(40 * d, 0, 0), s=1 - 0.95 * d), "RingL": T(r=(0, 0, 50 * d), s=1 - 0.95 * d),
                "Tent": T(r=(40 * d, 0, 0), s=1 - 0.7 * d)}
    return {"Move": T(l=(0, k(t, (0, 0), (0.3, 0.14), (0.55, -0.2), (1, 0)), 0)),
            "Eye": T(r=(k(t, (0, 0), (0.3, -12), (0.55, 8), (1, 0)), 0, 0), s=1 + 0.12 * k(t, (0, 0), (0.3, 1), (0.55, 0), (1, 0))),
            "Ring": T(r=(0, k(t, (0, 0), (0.55, 540), (1, 720)), 0)), "RingR": T(r=(k(t, (0, 0), (0.55, 50), (1, 0)), 0, 0)), "RingL": T(r=(0, 0, k(t, (0, 0), (0.55, -60), (1, 0)))),
            "Tent": T(r=(k(t, (0, 0), (0.3, -14), (0.55, 18), (1, 0)), 0, 0))}


IDLES = {"A_Cogfang": idle_A, "B_Wraith": idle_B, "C_Crab": idle_C, "D_Skyray": idle_D, "E_Stag": idle_E, "F_Orrery": idle_F}
MOVES = {"A_Cogfang": mv_A, "B_Wraith": mv_B, "C_Crab": mv_C, "D_Skyray": mv_D, "E_Stag": mv_E, "F_Orrery": mv_F}
