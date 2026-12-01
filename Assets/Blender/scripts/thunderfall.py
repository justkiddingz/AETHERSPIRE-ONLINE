"""Thunderfall (Stormcaller Bow, single-target skill 2 - mirrors the greatsword's Searing Uppercut).

Snap the bow straight up at the sky, quick-draw to the chin -> loose an arrow into the clouds (0.12 s) ->
the string hand swings down and POINTS at the target as the lightning bolt slams onto it (0.22 s = Uppercut's
strike time) -> hold the pose a beat -> back to stance (0.85 s, same length as the Uppercut).

Signs: root / waist X + = lean back, Neck X + = look up. Draw hand placed on the arrow line from the chin.

Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/thunderfall.py", encoding="utf-8").read())
Outputs: scene "Thunderfall", Assets/Blender/BowSkills/thunderfall_move.lua
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_anim_common.py"), encoding="utf-8").read())

DRAW = 0.09
RELEASE = 0.13  # arrow into the sky
STRIKE = 0.22  # lightning hits the target
END = 0.85

STAND = dict(BOW_STANCE_KEY, Neck=I4.copy())
SKY = Vector((0, 1, -0.18)).normalized()
SKY_UP = Vector((0, 0.18, 1)).normalized()
FEET = {"rf": (0.5, 0.3, -25, 0), "lf": (-0.45, -0.4, 5, 0)}


def sky_key(t, ease, root, waist, neck, pull, hand_back=0.0):
    body = dict(FEET, root=root, waist=waist, left={"Neck": A(neck, 30, 0)})
    chin = chin_of(body)
    grip = chin + SKY * pull
    draw = chin - SKY * hand_back + Vector((0.1, 0, 0))
    return dict(body, t=t, ease=ease, bow=(tuple(grip), tuple(SKY), tuple(SKY_UP)), draw=tuple(draw),
                rpole=(1, -0.3, 0.5))


UP_ROOT, UP_WAIST = ((0, -0.15, 0.05), (8, -22, 0)), (6, -15, 0)
# after the release: bow arm stays up at the sky, string hand thrusts forward-down at the target
POINT_BODY = dict(FEET, root=((0, -0.35, -0.1), (-6, -22, 0)), waist=(-4, -15, 0), left={"Neck": A(-5, 30, 0)})
keys = [
    {"t": 0.0, "fk": STAND},
    sky_key(DRAW, "out", UP_ROOT, UP_WAIST, 26, 1.22),
    sky_key(RELEASE, "linear", UP_ROOT, UP_WAIST, 28, 1.25),
    # strike: lean into it, point the string hand at the target (bow held high, aimed at the sky)
    dict(POINT_BODY, t=STRIKE, ease="out", bow=((-0.55, 1.75, -0.45), tuple(SKY), tuple(SKY_UP)),
         draw=(0.55, -0.05, -1.35), rpole=(1, 0, 0)),
    dict(POINT_BODY, t=STRIKE + 0.25, ease="linear", bow=((-0.55, 1.7, -0.45), tuple(SKY), tuple(SKY_UP)),
         draw=(0.55, -0.1, -1.3), rpole=(1, 0, 0)),
    {"t": END, "ease": "inout", "fk": STAND},
]

spec = MoveSpec(
    name="Thunderfall", scene="Thunderfall", keys=keys, end=END, strikes=(STRIKE,),
    title="thunderfall.py - Thunderfall: arrow into the sky, point -> lightning on the target",
    camera=((11.0, 5.0, 5.5), (0.0, -3.0, 2.8), 35), preview_end=END + 0.3, target_dist=8,
    markers=(("RELEASE", RELEASE),),
)


def sky_shot(body, W):
    bw = body @ W["Bow"]
    return [(bw.translation, -(bw.to_3x3().col[2]).normalized())]


def bolt(body, W):  # the lightning column on the target (8 studs ahead)
    return [(Vector((0, 9.5, -8)), Vector((0, -1, 0)))]


move = run_bow_move(spec, shots=[(RELEASE, sky_shot), (STRIKE, bolt)])
