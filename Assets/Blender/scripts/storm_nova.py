"""Storm Nova (Stormcaller Bow, AoE skill 1 - mirrors the greatsword's Power Slash).

Crouch + nock -> whirl around 3 times with the bow drawn out to the LEFT side, loosing a ring of storm arrows on
every turn (3rd turn is a jump) -> land and finish with one aimed shot to the front.
Same timing as Power Slash (strikes 0.50 / 0.77 / 1.06, end 1.56) so the two skills feel equally weighted.

Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/storm_nova.py", encoding="utf-8").read())
Outputs: scene "StormNova", Assets/Blender/BowSkills/stormNova_move.lua
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_anim_common.py"), encoding="utf-8").read())

WIND = 0.18
SPIN_START = 0.24
SPIN_ENDS = (0.56, 0.82, 1.10)
STRIKES = (0.50, 0.77, 1.06)
HOP_PEAK = 0.95
FINISH = 1.24
END = 1.62

# body yaw: negative = turning right, so the bow arm (left side) leads the whirl
SPIN = [(0.0, 0), (SPIN_START, 0), (SPIN_ENDS[0], -360), (SPIN_ENDS[1], -720), (SPIN_ENDS[2], -1080), (END, -1080)]

UP = (0, 1, 0)
# full draw aimed straight out to the left: bow arm extended at shoulder height, string hand at the chin
SIDE_GRIP, SIDE_AIM = (-2.3, 0.42, -0.05), (-1, 0, 0)
SIDE_DRAW = (0.05, 0.55, -0.05)
SIDE_LOOSE = (0.55, 0.65, 0.15)  # string hand flicks back after each release
SIDE = {"root": ((0, -0.35, 0), (-4, 0, 0)), "waist": (0, 0, 0),
        "rf": (0.6, 0.05, 0, 0), "lf": (-0.6, 0.0, 0, 0),
        "bow": (SIDE_GRIP, SIDE_AIM, UP), "draw": SIDE_DRAW}
LOOSE = dict(SIDE, draw=SIDE_LOOSE)
HOP = dict(SIDE, root=((0, 1.5, 0), (-4, 0, 0)), rf=(0.45, 0.25, 0, 1.75), lf=(-0.45, 0.2, 0, 1.85),
           bow=((-2.25, 2.3, -0.05), (-1, 0.12, 0), UP), draw=(0.05, 2.4, -0.05))
HOP_LOOSE = dict(HOP, draw=(0.55, 2.5, 0.15))
LAND = dict(SIDE, root=((0, -0.2, 0), (-4, 0, 0)), rf=(0.55, 0.1, 0, 0.15), lf=(-0.55, 0.05, 0, 0.2))

keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    # wind-up: sink low, bow brought up across the body, nocking at the string
    {"t": WIND, "ease": "out", "root": ((0, -0.55, 0.1), (6, 20, 0)), "waist": (4, 15, 0),
     "rf": (0.55, 0.25, -15, 0), "lf": (-0.55, -0.2, 15, 0),
     "bow": ((-0.75, 0.1, -1.0), (-0.5, 0, -1), UP), "draw": (-0.55, 0.1, -0.5)},
    # whip out to the side and draw as the spin starts
    {"t": SPIN_START + 0.08, "ease": "out", **SIDE},
]
# three releases (one per turn): hold the draw, loose, re-draw
for i, st in enumerate(STRIKES):
    hold, loose = (HOP, HOP_LOOSE) if i == 2 else (SIDE, LOOSE)
    keys.append({"t": st - 0.03, "ease": "linear" if i < 2 else "out", **hold})
    keys.append({"t": st + 0.04, "ease": "out", **loose})
    if i < 2:
        keys.append({"t": st + 0.16, "ease": "inout", **(HOP if i == 1 else SIDE)})
keys += [
    {"t": SPIN_ENDS[2] + 0.02, "ease": "in", **LAND},
    # finisher: crouched, torso turned side-on, full draw at the front -> loose
    {"t": FINISH - 0.08, "ease": "out", "root": ((0, -0.45, 0.05), (2, -30, 0)), "waist": (0, -25, 0),
     "rf": (0.5, 0.35, -30, 0), "lf": (-0.45, -0.45, 10, 0),
     "bow": ((-0.4, 0.38, -2.15), (0, 0, -1), UP), "draw": (-0.25, 0.48, -0.05)},
    {"t": FINISH, "ease": "linear", "root": ((0, -0.45, 0.05), (2, -30, 0)), "waist": (0, -25, 0),
     "rf": (0.5, 0.35, -30, 0), "lf": (-0.45, -0.45, 10, 0),
     "bow": ((-0.4, 0.38, -2.15), (0, 0, -1), UP), "draw": (-0.25, 0.48, -0.05)},
    {"t": FINISH + 0.08, "ease": "out", "root": ((0, -0.42, 0.05), (2, -30, 0)), "waist": (0, -25, 0),
     "rf": (0.5, 0.35, -30, 0), "lf": (-0.45, -0.45, 10, 0),
     "bow": ((-0.4, 0.41, -2.15), (0, 0.05, -1), UP), "draw": (0.45, 0.6, 0.25)},
    {"t": END, "ease": "inout", "fk": BOW_STANCE_KEY},
]

spec = MoveSpec(
    name="StormNova", scene="StormNova", keys=keys, end=END, strikes=STRIKES + (FINISH,),
    title="storm_nova.py - Storm Nova: 3 whirling volleys + front shot", yaw=SPIN,
    camera=((11.0, 13.0, 6.0), (0.0, 0.0, 2.0), 40),
    markers=(("WINDUP", WIND), ("FINISH", FINISH)),
)


def ring_shots(body, W):
    o = (body @ T(0, 0.75, 0)).translation
    return [(o, Vector((math.cos(a), 0, math.sin(a)))) for a in (k * math.pi / 4 for k in range(8))]


def front_shot(body, W):
    bw = body @ W["Bow"]
    return [(bw.translation, -(bw.to_3x3().col[2]).normalized())]


move = run_bow_move(spec, shots=[(STRIKES[0], ring_shots), (FINISH, front_shot)])
for st in STRIKES + (FINISH,):
    W = bow_world_at(move, st)
    bw = body_at(spec, st) @ W["Bow"]
    aim = -(bw.to_3x3().col[2])
    print(f"t={st}: bow at {tuple(round(v, 2) for v in bw.translation)} aim {tuple(round(v, 2) for v in aim)}")
