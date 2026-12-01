"""Chain Lightning (Stormcaller Bow, single-target skill 3 - mirrors the greatsword's Inferno Slam).

A charged shot on Inferno Slam's beat: nock -> raise the bow and haul a slow, trembling full draw while the
lightning gathers on the arrow (0.15 - 0.55 s) -> RELEASE at 0.58 s (= Inferno Slam's slam): a big recoil
throws the archer half a step back while the bolt hits and jumps on to 3 more targets -> recover (1.15 s).

Signs: root / waist X + = lean back. The draw hand is placed ON the arrow line (computed from the bow).

Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/chain_lightning.py", encoding="utf-8").read())
Outputs: scene "ChainLightning", Assets/Blender/BowSkills/chainLightning_move.lua
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_anim_common.py"), encoding="utf-8").read())

NOCK = 0.15
STRIKE = 0.58
END = 1.15

FWD = Vector((0, 0, -1))
CANT = Vector((-0.3, 1, 0)).normalized()
SET = {"root": ((0.05, -0.3, 0.05), (-2, -35, 0)), "waist": (-2, -25, 0),
       "rf": (0.5, 0.45, -35, 0), "lf": (-0.45, -0.55, 5, 0)}
CHARGE = {"root": ((0.05, -0.6, 0.05), (-4, -40, 0)), "waist": (-3, -30, 0),
          "rf": (0.6, 0.6, -40, 0), "lf": (-0.55, -0.7, 5, 0)}
RECOIL = {"root": ((0.05, -0.5, 0.75), (11, -40, 0)), "waist": (9, -30, 0),
          "rf": (0.6, 0.95, -40, 0), "lf": (-0.55, -0.25, 5, 0)}
GRIP = Vector((-0.45, 0.35, -2.05))


def shot(t, ease, body, grip, pull, aim=FWD, up=CANT, hand_off=(0.0, 0.0, 0.0)):
    draw = grip - aim * (STRING_Z + pull) + Vector(hand_off)
    return dict(body, t=t, ease=ease, bow=(tuple(grip), tuple(aim), tuple(up)), draw=tuple(draw),
                rpole=(1, 0.3, 1))


keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    # nock: bow up in front, string hand on the nock
    shot(NOCK, "out", SET, Vector((-0.45, 0.3, -1.9)), 0.8),
    # slow charged draw, sinking lower; the drawing arm trembles (small alternating offsets)
    shot(0.30, "inout", CHARGE, GRIP, 1.1),
    shot(0.38, "linear", CHARGE, GRIP + Vector((0, 0.02, 0)), 1.2, hand_off=(0.0, 0.03, 0.0)),
    shot(0.44, "linear", CHARGE, GRIP + Vector((0, -0.02, 0)), 1.25, hand_off=(0.0, -0.03, 0.0)),
    shot(0.50, "linear", CHARGE, GRIP + Vector((0, 0.02, 0)), 1.3, hand_off=(0.0, 0.03, 0.0)),
    shot(STRIKE - 0.02, "linear", CHARGE, GRIP, 1.35),
    shot(STRIKE, "linear", CHARGE, GRIP, 1.35),
    # RELEASE: big recoil - half a step back, body rocks back, bow arm kicks up, string hand flies past the ear
    shot(STRIKE + 0.12, "out", RECOIL, Vector((-0.4, 0.6, -1.2)), 1.2, aim=Vector((0, 0.4, -1)).normalized(),
         hand_off=(0.7, 0.3, 0.45)),
    shot(STRIKE + 0.3, "linear", RECOIL, Vector((-0.4, 0.56, -1.2)), 1.2, aim=Vector((0, 0.36, -1)).normalized(),
         hand_off=(0.7, 0.25, 0.45)),
    {"t": END, "ease": "inout", "fk": BOW_STANCE_KEY},
]

spec = MoveSpec(
    name="ChainLightning", scene="ChainLightning", keys=keys, end=END, strikes=(STRIKE,),
    title="chain_lightning.py - Chain Lightning: charged shot + recoil",
    camera=((11.0, 6.0, 5.0), (0.0, -3.0, 2.2), 35), preview_end=END + 0.3, target_dist=10,
    markers=(("NOCK", NOCK), ("CHARGE", 0.30)),
)


def chain(body, W):
    # the bolt to the target (10 ahead) and the jumps on to 3 more targets within 6 studs
    bw = body @ W["Bow"]
    t0 = Vector((0, 0.3, -10))
    hops = [Vector((4.5, 0.3, -13)), Vector((-4, 0.3, -14.5)), Vector((1, 0.3, -18.5))]
    out = [(bw.translation, (t0 - bw.translation).normalized())]
    prev = t0
    for h in hops:
        out.append((prev - (h - prev).normalized() * 4 + (h - prev) * 0.0, (h - prev).normalized()))
        prev = h
    return out


move = run_bow_move(spec, shots=[(STRIKE, chain)])
