"""Piercing Gale (Stormcaller Bow, AoE skill 2 - mirrors the greatsword's Flame Wave).

A quick, heavy power shot: snap the bow up canted, sink into a deep front stance and haul the string back past
the ear -> RELEASE at 0.22 s (same moment as Flame Wave's HitDelay) -> the recoil throws the body back and the
bow arm kicks up while a wall of wind (16 long, 9 wide) tears forward.

Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/piercing_gale.py", encoding="utf-8").read())
Outputs: scene "PiercingGale", Assets/Blender/BowSkills/piercingGale_move.lua
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_anim_common.py"), encoding="utf-8").read())

NOCK = 0.10
STRIKE = 0.22
RECOIL = 0.32
END = 0.66

CANT = (-0.45, 1, 0)  # bow tilted ~25 deg (top toward the left): power-shot look
# side-on stance facing the target: hips/torso turned right so the bow shoulder points forward
AIM_BODY = {"root": ((0.05, -0.55, 0.1), (4, -35, 0)), "waist": (2, -25, 0),
            "rf": (0.55, 0.55, -35, 0), "lf": (-0.45, -0.65, 5, 0)}
FULL = dict(AIM_BODY, bow=((-0.45, 0.32, -2.1), (0, 0, -1), CANT), draw=(-0.38, 0.38, 0.0),
            rpole=(1, 0.3, 1))

keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    # snap the bow up in front, arrow nocked, string hand on the nock
    {"t": NOCK, "ease": "out", "root": ((0.02, -0.4, 0.05), (2, -25, 0)), "waist": (0, -18, 0),
     "rf": (0.5, 0.4, -25, 0), "lf": (-0.45, -0.5, 5, 0),
     "bow": ((-0.4, 0.3, -1.85), (0, 0.05, -1), CANT), "draw": (0.05, 0.42, -0.6)},
    # deep stance, full draw past the ear
    {"t": STRIKE - 0.03, "ease": "out", **FULL},
    {"t": STRIKE, "ease": "linear", **FULL},
    # RELEASE: recoil - body thrown back, bow arm kicks up, string hand flies back behind the head
    {"t": RECOIL, "ease": "out", "root": ((0.05, -0.45, 0.55), (10, -35, 0)), "waist": (8, -25, 0),
     "rf": (0.55, 0.75, -35, 0), "lf": (-0.45, -0.45, 5, 0),
     "bow": ((-0.4, 0.68, -1.4), (0, 0.3, -1), CANT), "draw": (0.75, 0.75, 0.85), "rpole": (1, 0.3, 1)},
    {"t": RECOIL + 0.1, "ease": "linear", "root": ((0.05, -0.45, 0.55), (9, -35, 0)), "waist": (7, -25, 0),
     "rf": (0.55, 0.75, -35, 0), "lf": (-0.45, -0.45, 5, 0),
     "bow": ((-0.4, 0.65, -1.4), (0, 0.28, -1), CANT), "draw": (0.75, 0.7, 0.85), "rpole": (1, 0.3, 1)},
    {"t": END, "ease": "inout", "fk": BOW_STANCE_KEY},
]

spec = MoveSpec(
    name="PiercingGale", scene="PiercingGale", keys=keys, end=END, strikes=(STRIKE,),
    title="piercing_gale.py - Piercing Gale: canted power shot + recoil",
    camera=((11.0, 9.0, 6.0), (0.0, -3.0, 2.0), 35), preview_end=END + 0.3,
    markers=(("NOCK", NOCK), ("RECOIL", RECOIL)),
)


def gale_shots(body, W):
    # the wind wall: 16 studs long, 9 wide (Config WaveRange / WaveWidth) - centre + both edges
    bw = body @ W["Bow"]
    o = bw.translation.copy()
    o.y = 0.3
    fwd = Vector((0, 0, -1))
    return [(o + Vector((dx, 0, 0)), fwd) for dx in (-4.5, 0, 4.5)]


move = run_bow_move(spec, shots=[(STRIKE, gale_shots)])
W = bow_world_at(move, STRIKE)
bw = W["Bow"]
print("release: bow at", tuple(round(v, 2) for v in bw.translation), "aim", tuple(round(v, 2) for v in -(bw.to_3x3().col[2])))
