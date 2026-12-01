"""Triple Bolt v2 (Stormcaller Bow, single-target skill 1 - mirrors the greatsword's Cinder Cleave).

User 2026-12-01: a FAN of 3 arrows loosed together. Nock three arrows -> one heavy draw (sinking low) -> RELEASE at
0.4 s (all three at once, 12 deg apart) -> recoil rocks the body back -> stance at 0.9 s.

Signs: root / waist X + = lean back. The draw hand is placed ON the arrow line (computed from the bow).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/triple_bolt.py", encoding="utf-8").read())
Outputs: scene "TripleBolt", Assets/Blender/BowSkills/tripleBolt_move.lua
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_anim_common.py"), encoding="utf-8").read())

NOCK = 0.12
STRIKE = 0.40
END = 0.9

UP = Vector((-0.25, 1, 0)).normalized()  # bow canted a little: the fan opens sideways
FWD = Vector((0, 0, -1))
SET = {"root": ((0.05, -0.3, 0.05), (0, -35, 0)), "waist": (0, -25, 0),
       "rf": (0.5, 0.45, -35, 0), "lf": (-0.45, -0.55, 5, 0)}
DEEP = {"root": ((0.05, -0.6, 0.1), (-3, -38, 0)), "waist": (-2, -28, 0),
        "rf": (0.6, 0.6, -38, 0), "lf": (-0.55, -0.65, 5, 0)}
RECOIL = {"root": ((0.05, -0.5, 0.45), (9, -38, 0)), "waist": (7, -28, 0),
          "rf": (0.6, 0.75, -38, 0), "lf": (-0.55, -0.45, 5, 0)}
GRIP = Vector((-0.45, 0.3, -2.05))


def shot(t, ease, body, grip, pull, aim=FWD, up=UP, hand_off=(0.0, 0.0, 0.0)):
    draw = grip - aim * (STRING_Z + pull) + Vector(hand_off)
    return dict(body, t=t, ease=ease, bow=(tuple(grip), tuple(aim), tuple(up)), draw=tuple(draw), rpole=(1, 0.3, 1))


keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    shot(NOCK, "out", SET, Vector((-0.45, 0.3, -1.9)), 0.8),  # three arrows nocked together
    shot(STRIKE - 0.06, "out", DEEP, GRIP, 1.3),  # one heavy draw
    shot(STRIKE, "linear", DEEP, GRIP, 1.32),
    shot(STRIKE + 0.1, "out", RECOIL, Vector((-0.4, 0.55, -1.3)), 1.2, aim=Vector((0, 0.3, -1)).normalized(),
         hand_off=(0.6, 0.25, 0.4)),
    shot(STRIKE + 0.24, "linear", RECOIL, Vector((-0.4, 0.52, -1.3)), 1.2, aim=Vector((0, 0.27, -1)).normalized(),
         hand_off=(0.6, 0.2, 0.4)),
    {"t": END, "ease": "inout", "fk": BOW_STANCE_KEY},
]

spec = MoveSpec(
    name="TripleBolt", scene="TripleBolt", keys=keys, end=END, strikes=(STRIKE,),
    title="triple_bolt.py - Triple Bolt v2: one heavy draw, a fan of 3 arrows",
    camera=((11.0, 6.0, 5.0), (0.0, -3.0, 2.2), 35), preview_end=END + 0.3, target_dist=12,
    markers=(("NOCK", NOCK),),
)


def fan(body, W):
    bw = body @ W["Bow"]
    aim = -(bw.to_3x3().col[2]).normalized()
    out = []
    for deg in (-12, 0, 12):
        r = math.radians(deg)
        out.append((bw.translation, Vector((aim.x * math.cos(r) - aim.z * math.sin(r), aim.y,
                                            aim.x * math.sin(r) + aim.z * math.cos(r)))))
    return out


move = run_bow_move(spec, shots=[(STRIKE, fan)])
