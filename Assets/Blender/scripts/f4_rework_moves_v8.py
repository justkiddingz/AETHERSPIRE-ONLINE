"""
Aetherspire Online - FLOOR 4 roster v8 (A Hoarstalker, B Rimeback, C Tuskmaw, D Rimecrane, E Drift Wyrm, F Gloomwing): IDLE + WALK + ATTACK + DEATH poses.
exec'd by f4_rework_anim_v8.py (needs T, sq, S, TAU, math). One idle_* and one mv_* function per monster, written in the RESTRICTED subset
(no loops, only T / k / sq / S / arc / abs / max / min / step) so tools/f4v8_to_luau.py can port it 1:1 to Shared.F4Monsters.
Axes (Blender): front = -Y. Euler (rx, ry, rz): rx pitches (+ = nose DOWN / forward), ry rolls about the front axis, rz yaws.
A hanging arm swings FORWARD with -rx; a Move offset of -y is a lunge forward.
"""


def k(t, *keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            return v0 + (v1 - v0) * u * u * (3 - 2 * u)
    return keys[-1][1]


def arc(t, a, b):
    return S(math.pi * (t - a) / (b - a)) if a < t < b else 0.0


def dcurve(t):
    return k(t, (0, 0), (0.2, -0.2), (0.62, 1), (0.76, 0.93), (0.86, 1), (1, 1))


def step(x, n=6):
    return math.floor(x * n + 0.5) / n


HIT_T = {"Hoarstalker": 0.50, "Rimeback": 0.52, "Tuskmaw": 0.55, "Rimecrane": 0.50, "Driftwyrm": 0.52, "Gloomwing": 0.50}


# ================================================================ IDLE
def idle_A(t):
    w = t * TAU
    return {"Body": T(r=(1.5 * S(w * 2), 0, 2 * S(w)), s=sq(0.012 * S(w * 2))),
            "Head": T(r=(4 * S(w * 2 + 0.8), 0, 16 * S(w))),
            "Jaw": T(r=(3 + 3 * S(w * 2 + 1), 0, 0)),
            "Tail": T(r=(0, 0, 12 * S(w + 1.2))),
            "ArmL": T(r=(5 * S(w * 2), 0, 2 * S(w))), "ArmR": T(r=(-5 * S(w * 2), 0, -2 * S(w))),
            "LegL": T(r=(1.5 * S(w), 0, 0)), "LegR": T(r=(-1.5 * S(w), 0, 0))}


def idle_B(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.02 * S(w * 2)), r=(S(w * 2), 1.2 * S(w), 1.5 * S(w))),
            "ClawL": T(l=(0, -0.03 * S(w * 2), 0), r=(3 * S(w * 2 + 1), 0, 4 * S(w))),
            "ClawR": T(r=(5 * S(w * 4 + 0.5), 0, 8 * S(w * 2))),
            "Leg0L": T(r=(0, 4 * S(w * 3 + 0), 3 * S(w * 3))), "Leg0R": T(r=(0, 4 * S(w * 3 + 2.4), 3 * S(w * 3 + 2.4))),
            "Leg1L": T(r=(0, 4 * S(w * 3 + 1.7), 3 * S(w * 3 + 1.7))), "Leg1R": T(r=(0, 4 * S(w * 3 + 4.1), 3 * S(w * 3 + 4.1))),
            "Leg2L": T(r=(0, 4 * S(w * 3 + 3.4), 3 * S(w * 3 + 3.4))), "Leg2R": T(r=(0, 4 * S(w * 3 + 5.8), 3 * S(w * 3 + 5.8)))}


def idle_C(t):
    w = t * TAU
    return {"Body": T(r=(1.5 * S(w * 2), 0, 1.5 * S(w)), s=sq(0.02 * S(w * 2))),
            "Head": T(r=(3 * S(w * 2 + 1), 0, 8 * S(w))),
            "Jaw": T(r=(2 + 2 * S(w * 2), 0, 0)),
            "ArmL": T(r=(2 * S(w * 2), 0, S(w))), "ArmR": T(r=(-3 * S(w * 2 + 1), 0, -2 * S(w))),
            "LegL": T(r=(S(w), 0, 0)), "LegR": T(r=(-S(w), 0, 0))}


def idle_D(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.02 * S(w * 2)), r=(2 * S(w * 2), 0, 2 * S(w))),
            "Head": T(r=(6 * S(w * 2 + 0.6), 0, 22 * S(w + 0.3))),
            "WingL": T(r=(0, 0, 3 * S(w * 2) + 2)), "WingR": T(r=(0, 0, -3 * S(w * 2 + 0.3) - 2)),
            "Tail": T(r=(4 * S(w * 2), 0, 5 * S(w))),
            "LegL": T(r=(2 * S(w), 0, 0)), "LegR": T(r=(-2 * S(w), 0, 0))}


def idle_E(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.04 * S(w)), r=(2.5 * S(w), 0, 2 * S(w * 2))),
            "Head": T(r=(7 * S(w + 0.5), 0, 10 * S(w * 2))),
            "Tail": T(r=(3 * S(w * 2), 0, 8 * S(w + 1))),
            "ArmL": T(r=(4 * S(w * 2), 0, 3 * S(w))), "ArmR": T(r=(-4 * S(w * 2 + 1), 0, -3 * S(w)))}


def idle_F(t):
    w = t * TAU
    return {"Body": T(l=(0, 0, 0.12 * S(w * 3 + 0.5)), r=(3 * S(w * 3), 0, 3 * S(w))),
            "Head": T(r=(4 * S(w * 3 + 1), 0, 8 * S(w))),
            "WingL": T(r=(0, 22 * S(w * 3), 3 * S(w * 3))), "WingR": T(r=(0, -22 * S(w * 3), -3 * S(w * 3))),
            "LegL": T(r=(6 * S(w * 3 + 1), 4 * S(w), 0)), "LegR": T(r=(6 * S(w * 3 + 1.4), -4 * S(w), 0))}


# ================================================================ WALK / ATTACK / DEATH
def mv_A(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * abs(S(w * 2)))),
                "Body": T(r=(2 + S(w * 2), 0, 4 * S(w))),
                "Head": T(r=(-3, 0, 8 * S(w + 1))),
                "Jaw": T(r=(2, 0, 0)),
                "Tail": T(r=(0, 0, 18 * S(w + 2))),
                "ArmL": T(r=(-22 * S(w), 0, 2)), "ArmR": T(r=(22 * S(w), 0, -2)),
                "LegL": T(r=(24 * S(w), 0, 0)), "LegR": T(r=(-24 * S(w), 0, 0))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.75 * d)),
                "Body": T(r=(20 * d, 6 * d, 8 * d)),
                "Head": T(r=(40 * d, 0, 25 * d)), "Jaw": T(r=(20 * d, 0, 0)), "Tail": T(r=(0, 0, 30 * d)),
                "ArmL": T(r=(-40 * d, 0, -30 * d)), "ArmR": T(r=(-30 * d, 0, 30 * d)),
                "LegL": T(r=(45 * d, 0, 10 * d)), "LegR": T(r=(40 * d, 0, -10 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.25), (0.5, -0.45), (0.76, -0.2), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -14), (0.50, 12), (0.76, 4), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -26), (0.50, 34), (0.76, 8), (1, 0)), 0, 0)),
            "Jaw": T(r=(k(t, (0, 0), (0.30, 4), (0.46, 34), (0.62, 10), (1, 0)), 0, 0)),
            "Tail": T(r=(0, 0, k(t, (0, 0), (0.30, 16), (0.5, -18), (1, 0)))),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 18), (0.50, -30), (1, 0)), 0, 0)), "ArmR": T(r=(k(t, (0, 0), (0.30, 18), (0.50, -30), (1, 0)), 0, 0)),
            "LegL": T(r=(k(t, (0, 0), (0.30, -8), (0.50, 8), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.30, -8), (0.50, 8), (1, 0)), 0, 0))}


def mv_B(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.03 * abs(S(w * 3)))),
                "Body": T(r=(S(w * 3), 2 * S(w * 3), 2 * S(w))),
                "ClawL": T(r=(-4 * S(w * 3), 0, 4 * S(w))), "ClawR": T(r=(4 * S(w * 3 + 1), 0, -4 * S(w))),
                "Leg0L": T(r=(0, 16 * S(w * 3), 10 * S(w * 3))), "Leg0R": T(r=(0, 16 * S(w * 3 + 3.14), 10 * S(w * 3 + 3.14))),
                "Leg1L": T(r=(0, 16 * S(w * 3 + 3.14), 10 * S(w * 3 + 3.14))), "Leg1R": T(r=(0, 16 * S(w * 3), 10 * S(w * 3))),
                "Leg2L": T(r=(0, 16 * S(w * 3), 10 * S(w * 3))), "Leg2R": T(r=(0, 16 * S(w * 3 + 3.14), 10 * S(w * 3 + 3.14)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, 0.5 * d)),
                "Body": T(r=(6 * d, 170 * d, 10 * d)),
                "ClawL": T(r=(-30 * d, 0, 25 * d)), "ClawR": T(r=(-20 * d, 0, -25 * d)),
                "Leg0L": T(r=(0, 40 * d, 30 * d)), "Leg0R": T(r=(0, -40 * d, -30 * d)),
                "Leg1L": T(r=(0, 44 * d, 30 * d)), "Leg1R": T(r=(0, -44 * d, -30 * d)),
                "Leg2L": T(r=(0, 40 * d, 30 * d)), "Leg2R": T(r=(0, -40 * d, -30 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.25), (0.52, -0.7), (0.78, -0.4), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -8), (0.52, 10), (1, 0)), 0, 0)),
            "ClawL": T(r=(k(t, (0, 0), (0.30, -45), (0.42, -52), (0.52, 38), (0.78, 12), (1, 0)), 0, k(t, (0, 0), (0.30, 10), (0.52, -10), (1, 0)))),
            "ClawR": T(r=(k(t, (0, 0), (0.30, -10), (0.52, 14), (1, 0)), 0, k(t, (0, 0), (0.30, 25), (0.52, -22), (0.78, 0), (1, 0)))),
            "Leg0L": T(r=(0, k(t, (0, 0), (0.30, 8), (0.52, -6), (1, 0)), 0)), "Leg0R": T(r=(0, k(t, (0, 0), (0.30, -8), (0.52, 6), (1, 0)), 0))}


def mv_C(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.07 * abs(S(w * 2)))),
                "Body": T(r=(2 + 1.5 * S(w * 2), 0, 4 * S(w)), s=sq(0.01 * S(w * 2))),
                "Head": T(r=(2 * S(w * 2 + 1), 0, 6 * S(w + 1))),
                "Jaw": T(r=(2, 0, 0)),
                "ArmL": T(r=(-20 * S(w), 0, 2)), "ArmR": T(r=(8 * S(w), 0, -2)),
                "LegL": T(r=(18 * S(w), 0, 0)), "LegR": T(r=(-18 * S(w), 0, 0))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.6 * d)),
                "Body": T(r=(70 * d, 0, 10 * d)),
                "Head": T(r=(25 * d, 0, 20 * d)), "Jaw": T(r=(25 * d, 0, 0)),
                "ArmL": T(r=(-50 * d, 0, -25 * d)), "ArmR": T(r=(-60 * d, 0, 35 * d)),
                "LegL": T(r=(30 * d, 0, 6 * d)), "LegR": T(r=(24 * d, 0, -6 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.32, 0.25), (0.55, -0.5), (0.78, -0.3), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.32, -14), (0.42, -16), (0.55, 20), (0.78, 6), (1, 0)), 0, k(t, (0, 0), (0.32, 8), (0.55, -8), (1, 0)))),
            "Head": T(r=(k(t, (0, 0), (0.32, -12), (0.55, 18), (1, 0)), 0, 0)),
            "Jaw": T(r=(k(t, (0, 0), (0.32, 8), (0.55, 30), (0.8, 6), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.32, -60), (0.42, -72), (0.55, 70), (0.78, 28), (1, 0)), 0, k(t, (0, 0), (0.32, 6), (0.55, -10), (1, 0)))),
            "ArmL": T(r=(k(t, (0, 0), (0.32, 20), (0.55, -30), (1, 0)), 0, 0)),
            "LegL": T(r=(k(t, (0, 0), (0.32, -8), (0.55, 10), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.32, 6), (0.55, -8), (1, 0)), 0, 0))}


def mv_D(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * abs(S(w * 2)))),
                "Body": T(r=(3 + S(w * 2), 0, 3 * S(w))),
                "Head": T(r=(10 * S(w * 2 + 1.2), 0, 8 * S(w + 1))),
                "WingL": T(r=(0, 0, 4 * S(w * 2) + 3)), "WingR": T(r=(0, 0, -4 * S(w * 2 + 0.4) - 3)),
                "Tail": T(r=(6 * S(w * 2), 0, 6 * S(w))),
                "LegL": T(r=(26 * S(w), 0, 0)), "LegR": T(r=(-26 * S(w), 0, 0))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.85 * d)),
                "Body": T(r=(60 * d, 0, 10 * d)),
                "Head": T(r=(40 * d, 0, 30 * d)),
                "WingL": T(r=(0, 25 * d, 70 * d)), "WingR": T(r=(0, -25 * d, -70 * d)),
                "Tail": T(r=(-20 * d, 0, 15 * d)),
                "LegL": T(r=(50 * d, 0, 8 * d)), "LegR": T(r=(44 * d, 0, -8 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.2), (0.50, -0.3), (0.76, -0.15), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -12), (0.50, 10), (0.76, 3), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -28), (0.50, 38), (0.76, 10), (1, 0)), 0, 0)),
            "WingL": T(r=(0, k(t, (0, 0), (0.30, 18), (0.50, 6), (1, 0)), k(t, (0, 0), (0.30, 55), (0.50, 40), (0.8, 8), (1, 0)))),
            "WingR": T(r=(0, k(t, (0, 0), (0.30, -18), (0.50, -6), (1, 0)), k(t, (0, 0), (0.30, -55), (0.50, -40), (0.8, -8), (1, 0)))),
            "Tail": T(r=(k(t, (0, 0), (0.30, -18), (0.50, 12), (1, 0)), 0, 0)),
            "LegL": T(r=(k(t, (0, 0), (0.30, -8), (0.50, 6), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.30, -8), (0.50, 6), (1, 0)), 0, 0))}


def mv_E(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.04 * abs(S(w * 2)))),
                "Body": T(r=(4 * S(w * 2), 0, 8 * S(w))),
                "Head": T(r=(6 * S(w * 2 + 1), 0, 10 * S(w + 1.5))),
                "Tail": T(r=(0, 0, 18 * S(w + 2))),
                "ArmL": T(r=(-26 * S(w), 0, 2)), "ArmR": T(r=(26 * S(w), 0, -2))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.1 * d)),
                "Body": T(r=(14 * d, 22 * d, 6 * d)),
                "Head": T(r=(50 * d, 0, 20 * d)),
                "Tail": T(r=(0, 0, 50 * d)),
                "ArmL": T(r=(-30 * d, 0, -30 * d)), "ArmR": T(r=(-30 * d, 0, 30 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.3), (0.52, -0.8), (0.78, -0.45), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -22), (0.42, -26), (0.52, 14), (0.78, 4), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -16), (0.42, -20), (0.52, 34), (0.78, 8), (1, 0)), 0, 0)),
            "Tail": T(r=(k(t, (0, 0), (0.30, 14), (0.52, -10), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 28), (0.52, -38), (1, 0)), 0, 0)), "ArmR": T(r=(k(t, (0, 0), (0.30, 28), (0.52, -38), (1, 0)), 0, 0))}


def mv_F(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Body": T(l=(0, 0, 0.14 * S(w * 3)), r=(5, 0, 3 * S(w))),
                "Head": T(r=(4 * S(w * 3 + 1), 0, 8 * S(w))),
                "WingL": T(r=(0, 28 * S(w * 3), 3 * S(w * 3))), "WingR": T(r=(0, -28 * S(w * 3), -3 * S(w * 3))),
                "LegL": T(r=(14 * S(w * 3 + 1), 4 * S(w), 0)), "LegR": T(r=(14 * S(w * 3 + 1.4), -4 * S(w), 0))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -1.0 * d)),
                "Body": T(r=(30 * d, 50 * d, 10 * d)),
                "Head": T(r=(40 * d, 0, 20 * d)),
                "WingL": T(r=(0, 75 * d, 15 * d)), "WingR": T(r=(0, -45 * d, -25 * d)),
                "LegL": T(r=(30 * d, 10 * d, 0)), "LegR": T(r=(24 * d, -10 * d, 0))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.25), (0.50, -0.35), (0.76, -0.15), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -14), (0.50, 16), (0.76, 4), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -18), (0.50, 22), (1, 0)), 0, 0)),
            "WingL": T(r=(0, k(t, (0, 0), (0.18, -34), (0.30, -40), (0.46, 52), (0.60, 20), (0.80, 36), (1, 0)), 0)),
            "WingR": T(r=(0, k(t, (0, 0), (0.18, 34), (0.30, 40), (0.46, -52), (0.60, -20), (0.80, -36), (1, 0)), 0)),
            "LegL": T(r=(k(t, (0, 0), (0.30, -14), (0.50, 12), (1, 0)), 0, 0)), "LegR": T(r=(k(t, (0, 0), (0.30, -14), (0.50, 12), (1, 0)), 0, 0))}


MOVES = {"A_Hoarstalker": mv_A, "B_Rimeback": mv_B, "C_Tuskmaw": mv_C, "D_Rimecrane": mv_D, "E_Driftwyrm": mv_E, "F_Gloomwing": mv_F}
IDLES = {"A_Hoarstalker": idle_A, "B_Rimeback": idle_B, "C_Tuskmaw": idle_C, "D_Rimecrane": idle_D, "E_Driftwyrm": idle_E, "F_Gloomwing": idle_F}
