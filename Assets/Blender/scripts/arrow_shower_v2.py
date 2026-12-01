"""Arrow Shower v2 (Stormcaller Bow, AoE skill 3 - mirrors the greatsword's Leap Slam timing).

User 2026-12-01: no jump - crouch low, tilt the head up and shoot into the sky.
Sink into a crouch + nock -> lean BACK, head tilted up, string drawn to the chin, bow arm up-forward ->
RELEASE -> follow-through watching the arrows come down (first ones land at 0.66 s = Leap Slam's impact time).

Signs (checked in Blender 2026-12-01): root / waist X rotation + = lean BACK, Neck X + = look up.
The draw hand sits at the chin and the bow grip on the arrow line from it (computed below, not guessed),
check_draw() prints how well the hand follows the string.

Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/arrow_shower_v2.py", encoding="utf-8").read())
Outputs: scene "ArrowShowerV2", Assets/Blender/BowSkills/arrowShowerLeap_move.lua (move name kept)
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_anim_common.py"), encoding="utf-8").read())

CROUCH = 0.16
RELEASE = 0.40
RAIN = 0.66  # first arrows land (= Leap Slam impact time)
END = 1.0

UP = (0, 1, 0)
SKY_AIM = Vector((0, 0.85, -0.55)).normalized()  # ~57 deg up, toward the front
SKY_UP = Vector((0, 0.55, 0.85)).normalized()  # bow limbs in the vertical plane, perpendicular to the aim
DRAW_LEN = 1.42  # chin -> bow grip at full draw
STAND = dict(BOW_STANCE_KEY, Neck=I4.copy())


def sky_key(t, ease, root, waist, neck, pull=DRAW_LEN, hand_back=0.0, aim=SKY_AIM, up=SKY_UP):
    body = {"root": root, "waist": waist, "rf": (0.55, 0.45, -20, 0), "lf": (-0.5, -0.5, 5, 0),
            "left": {"Neck": A(neck, 38, 0)}}
    chin = chin_of(body)
    grip = chin + aim * pull
    draw = chin - aim * hand_back + Vector((0.12, 0, 0))  # a hair to the right of the chin
    return dict(body, t=t, ease=ease, bow=(tuple(grip), tuple(aim), tuple(up)), draw=tuple(draw),
                rpole=(1, -0.2, 0.6))


LOW_ROOT, LOW_WAIST = ((0, -0.8, 0.0), (10, -25, 0)), (8, -18, 0)
keys = [
    {"t": 0.0, "fk": STAND},
    # sink into the crouch (slightly forward), arrow nocked low in front
    {"t": CROUCH, "ease": "out", "root": ((0, -0.8, 0.0), (-6, -20, 0)), "waist": (-4, -15, 0),
     "rf": (0.55, 0.45, -20, 0), "lf": (-0.5, -0.5, 5, 0),
     "bow": ((-0.5, -0.35, -1.45), (0, 0.15, -1), UP), "draw": (-0.5, -0.52, -0.33)},
    # lean back, head up, full draw at the sky
    sky_key(RELEASE - 0.08, "out", LOW_ROOT, LOW_WAIST, 22),
    sky_key(RELEASE, "linear", LOW_ROOT, LOW_WAIST, 22),
    # loose: the string hand flies back past the ear, bow arm follows through upward, still watching
    sky_key(RELEASE + 0.1, "out", ((0, -0.8, 0.05), (14, -25, 0)), (10, -18, 0), 28, hand_back=0.7,
            aim=Vector((0, 0.93, -0.37)).normalized(), up=Vector((0, 0.37, 0.93)).normalized()),
    # arrows land: lower the bow, eyes following them down
    {"t": RAIN, "ease": "inout", "root": ((0, -0.7, 0.0), (4, -25, 0)), "waist": (2, -18, 0),
     "rf": (0.55, 0.45, -20, 0), "lf": (-0.5, -0.5, 5, 0),
     "bow": ((-0.55, 0.45, -1.4), (0, 0.45, -0.9), UP), "draw": (0.45, -0.35, -0.2),
     "left": {"Neck": A(10, 0, 0)}},
    {"t": END, "ease": "inout", "fk": STAND},
]

spec = MoveSpec(
    name="ArrowShowerLeap", scene="ArrowShowerV2", keys=keys, end=END, strikes=(RELEASE,),
    title="arrow_shower_v2.py - Arrow Shower: crouch + volley into the sky",
    camera=((12.0, 4.0, 4.5), (0.0, -1.5, 2.6), 32), preview_end=END + 0.3,
    markers=(("CROUCH", CROUCH), ("RAIN", RAIN)),
    extra_lua=(f"Rain = {RAIN}, -- first arrows hit the ground",),
)


def sky_shots(body, W):
    bw = body @ W["Bow"]
    aim = -(bw.to_3x3().col[2])
    side = aim.cross(Vector((0, 1, 0))).normalized()
    return [(bw.translation, (aim + side * s).normalized()) for s in (-0.15, 0, 0.15)]


move = run_bow_move(spec, shots=[(RELEASE, sky_shots)])
W = bow_world_at(move, RELEASE)
print("release: bow", tuple(round(v, 2) for v in W["Bow"].translation), "aim",
      tuple(round(v, 2) for v in -(W["Bow"].to_3x3().col[2])), "head", tuple(round(v, 2) for v in W["Head"].translation),
      "head looks", tuple(round(v, 2) for v in -(W["Head"].to_3x3().col[2])))
