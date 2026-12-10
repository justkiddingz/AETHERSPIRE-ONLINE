"""
Aetherspire Online - FLOOR 5 MONSTERS: WALK + ATTACK + DEATH moves (user 2026-12-09: "ทำท่าเดินกับท่าโจมตีต่อเลย").
exec'd by f5_rework_anim.py (needs T, sq, S, TAU, math). One function per monster: MOVES[name](clip, t) -> pose dict, clip = walk / attack / death.
Written in a RESTRICTED subset (no loops, only T / k / sq / S / arc / abs / max / min) so tools/f5_to_luau.py can port it 1:1 to Shared.F5Monsters.
Axes as in the idle file: front = -Y, +rx = lean / nod forward, a hanging arm swings FORWARD with -rx, a Move offset of -y is a lunge forward.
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


HIT_T = {"Kilnback": 0.55, "Sparkwright": 0.50, "LadleKnight": 0.55, "FurnaceLantern": 0.52, "Tongwalker": 0.56, "SmelterSaint": 0.50}


# ------------------------------------------------------------------ Kilnback: walking kiln, heaves the coal shovel down; the chimney puffs (melee)
def mv_kiln(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.04 * abs(S(w * 2)))),
                "Body": T(r=(3 + 1.5 * S(w * 2), 0, 3 * S(w)), s=sq(0.012 * S(w * 2))),
                "Chimney": T(r=(4 * S(w * 2 + 1), 2 * S(w), 0)),
                "ArmL": T(r=(-14 * S(w), 0, 3)), "ArmR": T(r=(14 * S(w), 0, -3)),
                "Legs": T(r=(0, 0, 4 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.2 * d)), "Body": T(r=(60 * d, 0, 12 * d), s=sq(-0.1 * d)), "Chimney": T(r=(40 * d, 20 * d, 0)),
                "ArmL": T(r=(-50 * d, 0, -30 * d)), "ArmR": T(r=(-30 * d, 0, 40 * d)), "Legs": T(r=(0, 0, 6 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.2), (0.55, -0.55), (0.78, -0.4), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -12), (0.42, -14), (0.56, 20), (0.78, 6), (1, 0)), 0, 0),
                      s=sq(k(t, (0, 0), (0.30, 0.06), (0.56, -0.05), (1, 0)))),
            "Chimney": T(r=(k(t, (0, 0), (0.30, -10), (0.56, 14), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 150), (0.42, 165), (0.56, -50), (0.78, -20), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 30), (0.56, -40), (1, 0)), 0, 0)),
            "Legs": T(r=(0, 0, 0))}


# ------------------------------------------------------------------ Sparkwright: pumps the bellows and fires a spark with a recoil (ranged)
def mv_tinker(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * abs(S(w * 2)))),
                "Body": T(r=(4, 0, 4 * S(w))),
                "Head": T(r=(-2, 0, 10 * S(w + 1))),
                "Pack": T(s=sq(0.06 * S(w * 2)), r=(2 * S(w * 2), 0, 0)),
                "ArmL": T(r=(-16 * S(w), 0, 3)), "ArmR": T(r=(10 * S(w), 0, -3)),
                "Gun": T(r=(3 * S(w * 2), 0, 3 * S(w))),
                "Legs": T(r=(0, 0, 5 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.25 * d)), "Body": T(r=(75 * d, 0, 15 * d)), "Head": T(r=(30 * d, 0, 20 * d)),
                "Pack": T(s=sq(-0.3 * d), r=(20 * d, 0, 0)), "ArmL": T(r=(-50 * d, 0, -40 * d)), "ArmR": T(r=(-30 * d, 0, 40 * d)),
                "Gun": T(r=(30 * d, 0, 20 * d)), "Legs": T(r=(0, 0, 8 * d))}
    pump = S(w * 5)
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.12), (0.50, 0.2), (0.60, 0.05), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -8), (0.50, -4), (0.60, 10), (0.80, 3), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -6), (0.52, 6), (1, 0)), 0, 0)),
            "Pack": T(s=sq(0.12 * pump * arc(t, 0.1, 0.5)), r=(k(t, (0, 0), (0.5, 4), (0.6, -6), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, -70), (0.52, -75), (0.80, -30), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, -70), (0.52, -75), (0.80, -30), (1, 0)), 0, 0)),
            "Gun": T(r=(k(t, (0, 0), (0.30, -10), (0.50, -4), (0.54, 18), (0.80, 4), (1, 0)), 0, 0),
                     l=(0, k(t, (0, 0), (0.50, 0), (0.54, 0.22), (0.8, 0.03), (1, 0)), 0)),
            "Legs": T(r=(0, 0, 0))}


# ------------------------------------------------------------------ Ladle Knight: shield up, then a two-beat ladle smash (melee)
def mv_knight(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.04 * abs(S(w * 2)))),
                "Body": T(r=(4, 0, 4 * S(w))),
                "Head": T(r=(-2, 0, 6 * S(w + 1))),
                "ArmL": T(r=(-8 * S(w), 0, 2)), "ArmR": T(r=(12 * S(w), 0, -2)),
                "Legs": T(r=(0, 0, 5 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.35 * d)), "Body": T(r=(70 * d, 0, 15 * d)), "Head": T(r=(30 * d, 0, 25 * d)),
                "ArmL": T(r=(-60 * d, 0, -40 * d)), "ArmR": T(r=(-40 * d, 0, 40 * d)), "Legs": T(r=(0, 0, 8 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.2), (0.55, -0.5), (0.78, -0.35), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -14), (0.42, -16), (0.56, 22), (0.78, 6), (1, 0)), 0, k(t, (0, 0), (0.3, 10), (0.56, -12), (1, 0)))),
            "Head": T(r=(k(t, (0, 0), (0.30, -8), (0.56, 14), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, -40), (0.56, -70), (0.8, -30), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 150), (0.42, 165), (0.56, -55), (0.78, -25), (1, 0)), 0, 0)),
            "Legs": T(r=(0, 0, 0))}


# ------------------------------------------------------------------ Furnace Lantern: swings back on its hook, heart swells, then lurches and flings a spark (ranged)
def mv_lantern(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.1 * S(w * 2))),
                "Frame": T(r=(6, 4 * S(w), 5 * S(w + 1))),
                "Ring": T(r=(0, 6 * S(w), 0)),
                "Core": T(s=1 + 0.06 * S(w * 4)),
                "ArmL": T(r=(14 * S(w * 2), 0, 6 * S(w * 2 + 1))), "ArmR": T(r=(14 * S(w * 2 + 1.5), 0, -6 * S(w * 2)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -1.4 * d)), "Frame": T(r=(50 * d, 0, 70 * d)), "Ring": T(r=(0, 30 * d, 0)),
                "Core": T(s=1 - 0.8 * d), "ArmL": T(r=(-40 * d, 0, -30 * d)), "ArmR": T(r=(-30 * d, 0, 30 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.35), (0.52, -0.5), (0.78, -0.2), (1, 0)), k(t, (0, 0), (0.3, 0.1), (0.52, 0), (1, 0)))),
            "Frame": T(r=(k(t, (0, 0), (0.30, -22), (0.42, -25), (0.54, 28), (0.80, 6), (1, 0)), 0, 0)),
            "Ring": T(r=(k(t, (0, 0), (0.30, 12), (0.54, -14), (1, 0)), 0, 0)),
            "Core": T(s=k(t, (0, 1), (0.30, 1.3), (0.50, 1.45), (0.54, 0.7), (0.80, 1), (1, 1))),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 40), (0.54, -60), (1, 0)), 0, 10)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 40), (0.54, -60), (1, 0)), 0, -10))}


# ------------------------------------------------------------------ Tongwalker: strides in, hammer overhead, then a heavy slam (melee)
def mv_tongs(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * abs(S(w * 2)))),
                "Body": T(r=(3, 0, 4 * S(w))),
                "Head": T(r=(-2, 0, 8 * S(w + 1))),
                "ArmL": T(r=(-14 * S(w), 0, 3)), "ArmR": T(r=(10 * S(w), 0, -3)),
                "Legs": T(r=(0, 0, 8 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.4 * d)), "Body": T(r=(70 * d, 0, 15 * d)), "Head": T(r=(30 * d, 0, 25 * d)),
                "ArmL": T(r=(-50 * d, 0, -40 * d)), "ArmR": T(r=(-30 * d, 0, 40 * d)), "Legs": T(r=(0, 0, 10 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.25), (0.56, -0.6), (0.78, -0.4), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -14), (0.44, -16), (0.58, 24), (0.80, 6), (1, 0)), 0, k(t, (0, 0), (0.3, 8), (0.58, -10), (1, 0)))),
            "Head": T(r=(k(t, (0, 0), (0.30, -8), (0.58, 14), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 150), (0.44, 168), (0.58, -55), (0.80, -20), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 30), (0.58, -40), (1, 0)), 0, 0)),
            "Legs": T(r=(0, 0, k(t, (0, 0), (0.3, 4), (0.58, -5), (1, 0))))}


# ------------------------------------------------------------------ Smelter Saint: raises the chalice, the nails whirl, then flicks the slag forward (ranged)
def mv_saint(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.08 * S(w * 2))),
                "Robe": T(r=(5, 3 * S(w), 3 * S(w + 1))),
                "Head": T(r=(-2, 0, 6 * S(w + 0.5))),
                "ArmL": T(r=(-10 * S(w), 0, 3)), "ArmR": T(r=(10 * S(w), 0, -3)),
                "Halo": T(r=(0, 360 * t, 0))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.5 * d)), "Robe": T(r=(60 * d, 0, 20 * d)), "Head": T(r=(30 * d, 0, 30 * d)),
                "ArmL": T(r=(-50 * d, 0, -40 * d)), "ArmR": T(r=(-40 * d, 0, 40 * d)), "Halo": T(r=(0, 200 * d, 0), s=1 - 0.8 * d)}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.15), (0.50, -0.25), (1, 0)), k(t, (0, 0), (0.3, 0.15), (0.5, 0.05), (1, 0)))),
            "Robe": T(r=(k(t, (0, 0), (0.30, -10), (0.50, 14), (0.76, 0), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -10), (0.50, 10), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 40), (0.50, -30), (1, 0)), 0, -10)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 150), (0.42, 160), (0.52, -60), (0.78, -20), (1, 0)), 0, 0)),
            "Halo": T(r=(0, 360 * t * 3, 0), s=1 + 0.15 * arc(t, 0.25, 0.6))}


MOVES = {"Kilnback": mv_kiln, "Sparkwright": mv_tinker, "LadleKnight": mv_knight, "FurnaceLantern": mv_lantern, "Tongwalker": mv_tongs,
         "SmelterSaint": mv_saint}
