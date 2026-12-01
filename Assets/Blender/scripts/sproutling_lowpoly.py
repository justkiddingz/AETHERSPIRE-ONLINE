"""
Aetherspire Online - SPROUTLING (Floor 1 zone 2 Mosswood, Lv5-8). Bear standard via monster_lib.py.
Design brief: a walking seed that just sprouted - round tan seed body with a cute face, a short stem with two big
leaves on top (the colour variant), twig arms with a leaflet each, stubby root feet. Small, bouncy, curious.
ONE basic attack (melee): winds up twisting back, then SPINS and whips its head leaves round (hit at frame 118).
Variants: Spring (green) / Autumn (orange) / Blossom (pink). Units metres, front = -Y, feet at Z=0.
Parts: Body (+face, Stem, LeafL/LeafR, ArmL/ArmR parented), LegL/LegR (carried, origin at the hip).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sproutling_lowpoly.py", encoding="utf-8").read())
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
LIB = dict(scene="Sproutling",
           variants={"Spring": {"leaf": (0.47, 0.76, 0.27), "leafDark": (0.3, 0.55, 0.18)},
                     "Autumn": {"leaf": (0.93, 0.56, 0.2), "leafDark": (0.74, 0.34, 0.12)},
                     "Blossom": {"leaf": (0.96, 0.62, 0.72), "leafDark": (0.8, 0.42, 0.56)}},
           shared={"bark": (0.74, 0.55, 0.36), "barkDark": (0.5, 0.34, 0.2), "dark": (0.12, 0.09, 0.09),
                   "white": (0.98, 0.97, 0.93), "pink": (0.95, 0.6, 0.6)})
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "monster_lib.py"), encoding="utf-8").read())

# ---------- seed body (slightly pear shaped, pointed crown)
body = blob("Body", [((0, 0, 0.3), (0.24, 0.22, 0.24)), ((0, 0.01, 0.46), (0.15, 0.14, 0.13)), ((0, 0.0, 0.56), (0.05, 0.05, 0.06))],
            faces=260, col="bark")
# ---------- face
for side, s in (("L", -1), ("R", 1)):
    xp, xn = hit(body, s * 0.085, 0.34)
    bars("EyeX" + side, "dark", xp, xn, 0.04, 0.01, (45, -45))
    decal("Eye" + side, "dark", body, s * 0.085, 0.34, (0.034, 0, 0.044))
    ep, en = hit(body, s * 0.077, 0.355)
    gem("Shine" + side, "white", ep + en * 0.01, (0.011, 0.006, 0.011), segs=6, rings=4)
    decal("Cheek" + side, "pink", body, s * 0.15, 0.28, (0.035, 0, 0.022), segs=8, rings=4)
decal("Mouth", "barkDark", body, 0, 0.27, (0.028, 0, 0.012), segs=8, rings=3)
# ---------- sprout: stem + two big leaves (origin at the stem top so they can sway / whip)
TOP = Vector((0, 0.0, 0.6))
spike("Stem", "leafDark", (0, 0, 0.56), (0, 0, 1), 0.09, 0.028, sides=6)
for side, s in (("L", -1), ("R", 1)):
    lf = leaf_card("Leaf" + side, "leaf", TOP + Vector((0, 0, 0.04)), (s * 0.85, 0.0, 0.55), 0.3, 0.13, normal=(0, -0.2, 1), thick=0.016)
    set_origin(lf, TOP + Vector((0, 0, 0.04)))
# ---------- twig arms with a leaflet
for side, s in (("L", -1), ("R", 1)):
    sh = Vector((s * 0.21, -0.02, 0.32))
    arm = spike("Arm" + side, "barkDark", sh, (s * 1, -0.15, -0.45), 0.15, 0.028, sides=5)
    set_origin(arm, sh)
    tip = sh + Vector((s * 1, -0.15, -0.45)).normalized() * 0.15
    leaf_card("ArmLeaf" + side, "leafDark", tip - Vector((s * 0.02, 0, 0)), (s * 0.4, -0.3, 0.8), 0.08, 0.04, normal=(0, -1, 0.2))
# ---------- root feet (carried, origin at the hip)
for side, s in (("L", -1), ("R", 1)):
    hip = (s * 0.1, 0.0, 0.13)
    blob("Leg" + side, [((s * 0.1, 0.0, 0.1), (0.06, 0.06, 0.07)), ((s * 0.105, -0.04, 0.035), (0.075, 0.1, 0.04))],
         voxel=0.012, origin=hip, faces=70, col="barkDark", floor=-0.13)
    spike("Toe" + side, "barkDark", (s * 0.12, -0.12, 0.02), (s * 0.4, -1, -0.15), 0.05, 0.018, sides=4)

finalize(body, (0, 0, 0.3), ["EyeL", "EyeR", "EyeXL", "EyeXR", "ShineL", "ShineR", "CheekL", "CheekR", "Mouth", "Stem",
                             "LeafL", "LeafR", "ArmL", "ArmR"])
parent_to("ArmLeafL", "ArmL")
parent_to("ArmLeafR", "ArmR")
parent_to("ToeL", "LegL")
parent_to("ToeR", "LegR")
make_variants(1.2)


def animate(V):
    A = Animator(V, "Body", ["LeafL", "LeafR", "ArmL", "ArmR"], carried=["LegL", "LegR"],
                 alive=["EyeL", "EyeR", "ShineL", "ShineR"], dead=["EyeXL", "EyeXR"])
    P = A.pose
    leaves = lambda l, r: {"LeafL": ((0, 0, 0), l), "LeafR": ((0, 0, 0), r)}
    # ---- Idle 1-48: soft bob, leaves sway, arms swing a little
    for f, dz, sway in ((1, 0, 0), (12, 0.012, 8), (24, 0, 0), (36, 0.012, -8), (48, 0, 0)):
        P(f, ((0, 0, dz), (0, sway * 0.3, 0)), {**leaves((0, sway, 4 * (dz > 0)), (0, sway, -4 * (dz > 0))),
                                                  "ArmL": ((0, 0, 0), (-sway, 0, 0)), "ArmR": ((0, 0, 0), (sway, 0, 0))})
    # ---- Walk 60-84: waddle, root feet step, leaves bounce
    for i, f in enumerate((60, 66, 72, 78, 84)):
        s = 1 if i % 2 == 0 else -1
        up = 0.0 if i % 2 == 0 else 0.03
        P(f, ((0, 0, up), (0, s * 9, 0)), {"LegL": ((0, 0, 0), (s * 28, 0, 0)), "LegR": ((0, 0, 0), (-s * 28, 0, 0)),
                                             **leaves((-10 * (i % 2), s * 6, 0), (-10 * (i % 2), s * 6, 0)),
                                             "ArmL": ((0, 0, 0), (s * 25, 0, 0)), "ArmR": ((0, 0, 0), (-s * 25, 0, 0))})
    # ---- Attack 100-136 (hit 118): crouch + twist back, then spin and whip the leaves round
    P(100)
    P(108, ((0, 0.03, -0.04), (-12, 0, 45)), {**leaves((-25, -20, 0), (-25, 20, 0)),
                                              "ArmL": ((0, 0, 0), (40, 0, 0)), "ArmR": ((0, 0, 0), (40, 0, 0)),
                                              "LegL": ((0, 0, 0), (10, 0, 0)), "LegR": ((0, 0, 0), (-10, 0, 0))})
    P(112, ((0, 0.03, -0.05), (-14, 0, 55)), {**leaves((-30, -25, 0), (-30, 25, 0))})
    P(115, ((0, -0.05, 0.03), (8, 0, -90)), {**leaves((10, 35, 0), (10, -35, 0)), "ArmL": ((0, 0, 0), (-50, 0, 0)), "ArmR": ((0, 0, 0), (-50, 0, 0))})
    P(118, ((0, -0.1, 0.04), (12, 0, -200)), {**leaves((15, 45, 0), (15, -45, 0)), "ArmL": ((0, 0, 0), (-60, 0, 0)), "ArmR": ((0, 0, 0), (-60, 0, 0))})
    P(122, ((0, -0.08, 0.02), (6, 0, -300)), {**leaves((5, 30, 0), (5, -30, 0))})
    P(128, ((0, -0.03, 0.0), (0, 0, -355)), {**leaves((-5, 5, 0), (-5, -5, 0))})
    P(136, ((0, 0, 0), (0, 0, -360)))
    # ---- Death 150-200: X eyes, leaves wilt, topples onto its back, small bounce, hold
    P(150)
    P(155, ((0, 0.04, 0.03), (-12, 0, 0)), {**leaves((40, -10, 0), (40, 10, 0)), "ArmL": ((0, 0, 0), (-40, 0, 20)), "ArmR": ((0, 0, 0), (-40, 0, -20))}, dead=True)
    back = ((0, 0.16, -0.06), (-85, 0, 0))
    wilt = {**leaves((80, -30, 0), (80, 30, 0)), "ArmL": ((0, 0, 0), (-70, 0, 35)), "ArmR": ((0, 0, 0), (-70, 0, -35)),
            "LegL": ((0, 0, 0), (-40, 0, 0)), "LegR": ((0, 0, 0), (-50, 0, 0))}
    P(166, back, wilt, dead=True)
    P(171, ((0, 0.16, -0.03), (-80, 0, 0)), wilt, dead=True)
    P(176, back, wilt, dead=True)
    P(200, back, wilt, dead=True)


for V in VARIANTS:
    animate(V)
markers((("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100), ("Attack_hit", 118),
         ("Attack_end", 136), ("Death", 150), ("Death_end", 200)), 200)
preview_camera((0, 0, 0.35), 4.6, 45)
print("[SPROUTLING] keyed: Idle 1-48, Walk 60-84, Attack 100-136 (hit 118), Death 150-200")
