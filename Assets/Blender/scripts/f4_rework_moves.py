"""
Aetherspire Online - FLOOR 4 MONSTERS: WALK + ATTACK + DEATH moves (user 2026-12-09: "ทำให้เสร็จใส่เสียงแล้วเอาเข้าเกมและทดสอบได้เลย").
exec'd by f4_rework_anim.py (needs T, sq, S, TAU, math). One function per monster: MOVES[name](clip, t) -> pose dict, clip = walk / attack / death.
Written in a RESTRICTED subset (no loops, only T / k / sq / S / arc / abs / max / min) so tools/f4_to_luau.py can port it 1:1 to Shared.F4Monsters.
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


HIT_T = {"Yetling": 0.52, "Frostquill": 0.50, "RimeElk": 0.55, "RimeWraith": 0.50, "Shardback": 0.55, "GlacierBrute": 0.52}


# ------------------------------------------------------------------ Yetling: bell-ringer, slams the ice ball on its chain
def mv_yetling(clip, t):
    w = t * TAU
    if clip == "walk":
        p = {"Move": T(l=(0, 0, 0.03 * abs(S(w * 2)))),
             "Body": T(r=(4 + 2 * S(w * 2), 0, 4 * S(w))),
             "Head": T(r=(-3, 0, 8 * S(w + 1))),
             "ArmL": T(r=(-22 * S(w), 0, 4)), "ArmR": T(r=(22 * S(w), 0, -4)),
             "Chain": T(r=(8 * S(w * 2), 5 * S(w), 0)),
             "Legs": T(r=(0, 0, 5 * S(w)))}
        return p
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.25 * d)), "Body": T(r=(70 * d, 0, 10 * d)), "Head": T(r=(30 * d, 0, 20 * d)),
                "ArmL": T(r=(-40 * d, 0, -30 * d)), "ArmR": T(r=(-60 * d, 0, 30 * d)), "Chain": T(r=(30 * d, 0, 0)),
                "Legs": T(r=(0, 0, 8 * d))}
    up = k(t, (0, 0), (0.30, 1), (0.42, 1), (0.52, 0), (0.70, 0.1), (1, 0))
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.15), (0.52, -0.5), (0.70, -0.4), (1, 0)), 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -14), (0.42, -16), (0.54, 26), (0.74, 8), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -10), (0.54, 18), (1, 0)), 0, 0)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 150), (0.42, 160), (0.54, -70), (0.74, -30), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 40), (0.54, -50), (1, 0)), 0, 0)),
            "Chain": T(r=(k(t, (0, 0), (0.30, 90), (0.44, 100), (0.54, -62), (0.62, -40), (0.8, 0), (1, 0)), 0, 0)),
            "Legs": T(r=(0, 0, 0))}


# ------------------------------------------------------------------ Frostquill: marionette, strings jerk and the needles fly (ranged)
def mv_frostquill(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.06 * abs(S(w * 2)))),
                "Bar": T(r=(0, 0, 6 * S(w))),
                "Body": T(r=(5, 0, 5 * S(w * 2))),
                "Head": T(r=(0, 0, 14 * S(w * 2 + 1))),
                "ArmL": T(r=(-30 * S(w), 0, -10)), "ArmR": T(r=(30 * S(w), 0, 10)),
                "LegL": T(r=(-32 * S(w), 0, 0)), "LegR": T(r=(32 * S(w), 0, 0)),
                "Needles": T(r=(0, 0, 360 * t))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.7 * d)), "Bar": T(r=(30 * d, 0, 40 * d), l=(0, 0, 0.3 * d)), "Body": T(r=(60 * d, 0, 20 * d)),
                "Head": T(r=(40 * d, 0, 40 * d)), "ArmL": T(r=(-50 * d, 0, -60 * d)), "ArmR": T(r=(-30 * d, 0, 60 * d)),
                "LegL": T(r=(20 * d, 0, -10 * d)), "LegR": T(r=(-30 * d, 0, 20 * d)), "Needles": T(r=(0, 0, 200 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.12), (0.50, -0.2), (1, 0)), k(t, (0, 0), (0.3, 0.2), (0.5, 0), (1, 0)))),
            "Bar": T(r=(k(t, (0, 0), (0.30, 18), (0.50, -22), (0.75, 4), (1, 0)), 0, 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, 20), (0.50, -22), (0.76, 0), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, 16), (0.50, -18), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 40), (0.50, -120), (0.75, -60), (1, 0)), 0, -12)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 40), (0.50, -120), (0.75, -60), (1, 0)), 0, 12)),
            "LegL": T(r=(k(t, (0, 0), (0.3, 20), (0.5, -10), (1, 0)), 0, 0)),
            "LegR": T(r=(k(t, (0, 0), (0.3, 20), (0.5, -10), (1, 0)), 0, 0)),
            "Needles": T(r=(0, 0, 360 * t * 3), s=1 + 0.3 * arc(t, 0.3, 0.6))}


# ------------------------------------------------------------------ Rime Elk: banner ram, backs up and rams (melee)
def mv_ram(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Cart": T(r=(1.5 * S(w * 4), 1.5 * S(w * 2), 0), l=(0, 0, 0.03 * abs(S(w * 4)))),
                "Ram": T(r=(3 * S(w * 2), 0, 2 * S(w))),
                "Rider": T(r=(3 * S(w * 4 + 1), 0, 5 * S(w))),
                "Banner": T(r=(8 * S(w * 2 + 1), 6 * S(w * 3), 10 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.3 * d)), "Cart": T(r=(-10 * d, 55 * d, 0)), "Ram": T(r=(25 * d, 0, 20 * d)),
                "Rider": T(r=(60 * d, 0, 40 * d), l=(0, 0, 0.2 * d)), "Banner": T(r=(70 * d, 0, 30 * d))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.6), (0.50, 0.7), (0.58, -1.2), (0.78, -1.0), (1, 0)), 0)),
            "Cart": T(r=(k(t, (0, 0), (0.30, 6), (0.50, 8), (0.58, -6), (0.8, 0), (1, 0)), 0, 0)),
            "Ram": T(r=(k(t, (0, 0), (0.30, 10), (0.50, 12), (0.58, -14), (0.8, 0), (1, 0)), 0, 0)),
            "Rider": T(r=(k(t, (0, 0), (0.30, 12), (0.50, 14), (0.58, -22), (0.8, 0), (1, 0)), 0, 0)),
            "Banner": T(r=(k(t, (0, 0), (0.50, 10), (0.62, -40), (1, 0)), 0, 10 * S(w * 3)))}


# ------------------------------------------------------------------ Rime Wraith: looking-glass, drags a snowball back and throws it (ranged, slows)
def mv_mirror(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * S(w * 2))),
                "Frame": T(r=(4, 3 * S(w), 4 * S(w))),
                "Glass": T(s=(1, 1 + 0.01 * S(w * 3), 1)),
                "Legs": T(r=(0, 0, 8 * S(w * 2))),
                "Hands": T(r=(10 * S(w * 2), 0, 3 * S(w))),
                "Snowball": T(l=(0, 0, 0.04 * S(w * 4)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.3 * d)), "Frame": T(r=(70 * d, 0, 15 * d)), "Glass": T(s=(1, 1, 1 - 0.7 * d)),
                "Legs": T(r=(0, 0, 20 * d)), "Hands": T(r=(-50 * d, 0, 30 * d)), "Snowball": T(s=1 - 0.9 * d)}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.2), (0.50, -0.25), (1, 0)), 0)),
            "Frame": T(r=(k(t, (0, 0), (0.30, -10), (0.50, 14), (0.76, 0), (1, 0)), 0, 0)),
            "Glass": T(s=(1, 1, 1)),
            "Hands": T(l=(0, k(t, (0, 0), (0.30, 0.35), (0.50, -0.5), (0.76, -0.1), (1, 0)), k(t, (0, 0), (0.3, 0.3), (0.5, 0.15), (1, 0))),
                       r=(k(t, (0, 0), (0.30, 30), (0.50, -50), (1, 0)), 0, 0)),
            "Snowball": T(l=(0, k(t, (0, 0), (0.30, 0.45), (0.50, -0.7), (0.52, -0.7), (1, 0)), 0),
                          s=k(t, (0, 1), (0.30, 1.15), (0.50, 1.2), (0.52, 0.05), (0.80, 0.05), (1, 1)))}


# ------------------------------------------------------------------ Shardback: wheel of shards, whirls forward (melee)
def mv_wheel(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.04 * abs(S(w * 2)))),
                "Wheel": T(r=(3 * S(w * 2), 6 * S(w), 8 * S(w))),
                "Body": T(r=(6, 0, 6 * S(w * 2))),
                "Chains": T(r=(10 * S(w * 2), 0, 8 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.25 * d)), "Wheel": T(r=(70 * d, 15 * d, 0)), "Body": T(r=(30 * d, 0, 20 * d)),
                "Chains": T(r=(-40 * d, 0, 30 * d))}
    spin = k(t, (0, 0), (0.30, -40), (0.55, 540), (0.80, 720), (1, 720))
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.3), (0.55, -1.1), (0.80, -0.8), (1, 0)), 0)),
            "Wheel": T(r=(k(t, (0, 0), (0.30, -10), (0.55, 12), (1, 0)), 0, spin)),
            "Body": T(r=(k(t, (0, 0), (0.30, 16), (0.55, -10), (1, 0)), 0, 0)),
            "Chains": T(r=(k(t, (0, 0), (0.30, 20), (0.55, -30), (1, 0)), 0, 0))}


# ------------------------------------------------------------------ Glacier Brute: ice-fisher, swings the net sling and hurls the ice (ranged)
def mv_fisher(clip, t):
    w = t * TAU
    if clip == "walk":
        return {"Move": T(l=(0, 0, 0.05 * abs(S(w * 2)))),
                "Legs": T(r=(0, 0, 4 * S(w))),
                "Body": T(r=(4, 0, 4 * S(w))),
                "Creel": T(r=(3 * S(w * 2), 0, 3 * S(w))),
                "Head": T(r=(-3, 0, 6 * S(w + 1))),
                "ArmL": T(r=(-18 * S(w), 0, 4)), "ArmR": T(r=(12 * S(w), 0, -4)),
                "Sling": T(r=(8 * S(w * 2), 0, 10 * S(w)))}
    if clip == "death":
        d = dcurve(t)
        return {"Move": T(l=(0, 0, -0.5 * d)), "Legs": T(r=(0, 0, 8 * d)), "Body": T(r=(75 * d, 0, 10 * d)),
                "Creel": T(r=(20 * d, 0, 30 * d)), "Head": T(r=(30 * d, 0, 20 * d)), "ArmL": T(r=(-50 * d, 0, -40 * d)),
                "ArmR": T(r=(-30 * d, 0, 40 * d)), "Sling": T(r=(40 * d, 0, 0))}
    return {"Move": T(l=(0, k(t, (0, 0), (0.30, 0.2), (0.52, -0.35), (0.76, -0.2), (1, 0)), 0)),
            "Legs": T(r=(0, 0, 0)),
            "Body": T(r=(k(t, (0, 0), (0.30, -16), (0.42, -18), (0.54, 22), (0.78, 6), (1, 0)), 0, k(t, (0, 0), (0.3, 14), (0.54, -12), (1, 0)))),
            "Creel": T(r=(k(t, (0, 0), (0.30, -8), (0.54, 10), (1, 0)), 0, 0)),
            "Head": T(r=(k(t, (0, 0), (0.30, -8), (0.54, 14), (1, 0)), 0, 0)),
            "ArmL": T(r=(k(t, (0, 0), (0.30, 30), (0.54, -60), (1, 0)), 0, 8)),
            "ArmR": T(r=(k(t, (0, 0), (0.30, 140), (0.42, 160), (0.54, -40), (0.76, -20), (1, 0)), 0, 0)),
            "Sling": T(r=(k(t, (0, 0), (0.30, 70), (0.42, 90), (0.54, -80), (0.7, -30), (1, 0)), 0, 0),
                       s=k(t, (0, 1), (0.54, 1), (0.56, 0.2), (0.85, 0.2), (1, 1)))}


MOVES = {"Yetling": mv_yetling, "Frostquill": mv_frostquill, "RimeElk": mv_ram, "RimeWraith": mv_mirror, "Shardback": mv_wheel,
         "GlacierBrute": mv_fisher}
