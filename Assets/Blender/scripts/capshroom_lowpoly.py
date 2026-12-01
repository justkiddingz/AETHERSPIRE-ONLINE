"""
Aetherspire Online - CAPSHROOM (Floor 1 zone 3 Sporecap Hollow, Lv9-12) - the floor's only RANGED monster.
Bear standard via monster_lib.py. Design brief: a squat walking mushroom - pale stem body with a grumpy little face,
a big domed cap with spots and dark gills underneath, nub arms, two nub feet.
ONE basic attack (ranged): squashes down, then the cap PUFFS up and forward to shoot a spore ball (hit/launch 118).
IN GAME (user 2026-12-02): AttackRange = the bow's range (Config.Weapons.Bow.Range, 26 now - read it, don't copy it);
red-circle telegraph where the spore lands, like every monster attack.
Variants: Crimson (red cap) / Azure (blue) / Violet. Units metres, front = -Y, feet at Z=0.
Parts: Body (+face, ArmL/ArmR, Cap{+spots, gills}), FootL/FootR (carried).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/capshroom_lowpoly.py", encoding="utf-8").read())
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
LIB = dict(scene="Capshroom",
           variants={"Crimson": {"cap": (0.86, 0.26, 0.22), "capDark": (0.62, 0.16, 0.16), "spot": (0.98, 0.95, 0.88)},
                     "Azure": {"cap": (0.3, 0.55, 0.92), "capDark": (0.2, 0.36, 0.7), "spot": (0.75, 0.95, 1.0)},
                     "Violet": {"cap": (0.6, 0.36, 0.86), "capDark": (0.42, 0.24, 0.62), "spot": (0.96, 0.86, 1.0)}},
           shared={"stem": (0.93, 0.88, 0.78), "stemDark": (0.76, 0.68, 0.58), "gill": (0.55, 0.42, 0.38),
                   "dark": (0.12, 0.09, 0.09), "white": (0.98, 0.97, 0.93), "pink": (0.95, 0.62, 0.62)})
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "monster_lib.py"), encoding="utf-8").read())

CAP_Z = 0.47
# ---------- stem body (slightly bulging, wider foot)
body = blob("Body", [((0, 0, 0.26), (0.19, 0.18, 0.24)), ((0, 0, 0.1), (0.21, 0.2, 0.11)), ((0, 0, 0.42), (0.14, 0.13, 0.08))],
            faces=220, col="stem")
# ---------- face (grumpy: brows always on)
for side, s in (("L", -1), ("R", 1)):
    xp, xn = hit(body, s * 0.07, 0.3)
    bars("EyeX" + side, "dark", xp, xn, 0.035, 0.009, (45, -45))
    decal("Eye" + side, "dark", body, s * 0.07, 0.3, (0.03, 0, 0.038))
    ep, en = hit(body, s * 0.063, 0.313)
    gem("Shine" + side, "white", ep + en * 0.01, (0.009, 0.005, 0.009), segs=6, rings=4)
    decal("Brow" + side, "stemDark", body, s * 0.075, 0.352, (0.045, 0, 0.012), roll=s * 20, segs=8, rings=3)
    decal("Cheek" + side, "pink", body, s * 0.13, 0.25, (0.03, 0, 0.018), segs=8, rings=4)
decal("Mouth", "dark", body, 0, 0.235, (0.03, 0, 0.012), segs=8, rings=3)
# ---------- cap: domed, flat underside, with gills + spots (origin at the stem top, it puffs / tilts)
cap = blob("Cap", [((0, 0, CAP_Z + 0.04), (0.38, 0.36, 0.22)), ((0, 0.0, CAP_Z + 0.16), (0.24, 0.23, 0.12))],
           faces=200, col="cap", floor=CAP_Z)
set_origin(cap, (0, 0, CAP_Z))
gem("Gills", "gill", (0, 0, CAP_Z - 0.005), (0.33, 0.31, 0.018), segs=12, rings=4)
gem("Rim", "capDark", (0, 0, CAP_Z + 0.01), (0.385, 0.365, 0.03), segs=14, rings=4)
for i, (x, y, r) in enumerate(((0.0, -0.05, 0.07), (-0.2, -0.12, 0.05), (0.21, -0.1, 0.055), (-0.12, 0.17, 0.05),
                               (0.16, 0.16, 0.045), (0.0, 0.12, 0.04), (-0.27, 0.05, 0.035), (0.28, 0.06, 0.035))):
    decal(f"Spot{i}", "spot", cap, x, 2.0, (r, 0, r * 0.9), y_from=y, d=(0, 0, -1), segs=8, rings=4)
# ---------- nub arms, nub feet
for side, s in (("L", -1), ("R", 1)):
    sh = (s * 0.17, -0.01, 0.3)
    blob("Arm" + side, [((s * 0.23, -0.02, 0.24), (0.05, 0.05, 0.08), (0, s * 25, 0))], voxel=0.01, origin=sh, faces=40, col="stemDark")
    blob("Foot" + side, [((s * 0.1, -0.03, 0.035), (0.08, 0.1, 0.05))], voxel=0.01, origin=(s * 0.1, 0.0, 0.07), faces=40,
         col="stemDark", floor=0.0)

finalize(body, (0, 0, 0.25), ["EyeL", "EyeR", "EyeXL", "EyeXR", "ShineL", "ShineR", "BrowL", "BrowR", "CheekL", "CheekR",
                              "Mouth", "Cap", "ArmL", "ArmR"])
for n in ["Gills", "Rim"] + [f"Spot{i}" for i in range(8)]:
    parent_to(n, "Cap")
make_variants(1.3)


def animate(V):
    A = Animator(V, "Body", ["Cap", "ArmL", "ArmR"], carried=["FootL", "FootR"],
                 alive=["EyeL", "EyeR", "ShineL", "ShineR"], dead=["EyeXL", "EyeXR"])
    P = A.pose
    arms = lambda l, r: {"ArmL": ((0, 0, 0), l), "ArmR": ((0, 0, 0), r)}
    # ---- Idle 1-48: slow breathing, the cap wobbles a little
    for f, dz, w in ((1, 0, 0), (12, -0.01, 3), (24, 0, 0), (36, -0.01, -3), (48, 0, 0)):
        P(f, ((0, 0, dz), (0, 0, 0)), {"Cap": ((0, 0, -dz * 0.5), (w, w * 0.6, 0)), **arms((0, 0, -w * 2), (0, 0, w * 2))})
    # ---- Walk 60-84: waddle on its nub feet, cap bounces
    for i, f in enumerate((60, 66, 72, 78, 84)):
        s = 1 if i % 2 == 0 else -1
        P(f, ((0, 0, 0.02 * (i % 2)), (0, s * 7, 0)), {"FootL": ((0, 0, 0), (s * 30, 0, 0)), "FootR": ((0, 0, 0), (-s * 30, 0, 0)),
                                                         "Cap": ((0, 0, -0.01 * (i % 2)), (-4 * (i % 2), -s * 4, 0)), **arms((-s * 20, 0, 0), (s * 20, 0, 0))})
    # ---- Attack 100-136 (spore shot launched at 118): squash + cap rears back, then PUFF up/forward
    P(100)
    P(108, ((0, 0.02, -0.05), (-6, 0, 0)), {"Cap": ((0, 0.02, -0.03), (-18, 0, 0)), **arms((-40, 0, 0), (-40, 0, 0))})
    P(113, ((0, 0.03, -0.07), (-8, 0, 0)), {"Cap": ((0, 0.03, -0.04), (-24, 0, 0)), **arms((-60, 0, 0), (-60, 0, 0))})
    P(118, ((0, -0.03, 0.05), (10, 0, 0)), {"Cap": ((0, -0.04, 0.08), (28, 0, 0)), **arms((30, 0, -20), (30, 0, 20))})
    P(123, ((0, -0.01, 0.01), (4, 0, 0)), {"Cap": ((0, -0.01, 0.02), (8, 0, 0))})
    P(136)
    # ---- Death 150-200: X eyes, cap droops, slumps sideways onto the cap edge, hold
    P(150)
    P(155, ((0, 0.03, -0.04), (-8, 0, 0)), {"Cap": ((0, 0, -0.02), (-14, 10, 0)), **arms((-50, 0, -30), (-50, 0, 30))}, dead=True)
    side = ((0.12, 0.0, -0.04), (0, 75, 0))
    limp = {"Cap": ((0, 0, -0.03), (8, 14, 0)), **arms((20, 0, -40), (20, 0, 40)), "FootL": ((0, 0, 0), (-30, 0, 0)), "FootR": ((0, 0, 0), (-40, 0, 0))}
    P(167, side, limp, dead=True)
    P(172, ((0.12, 0.0, -0.01), (0, 70, 0)), limp, dead=True)
    P(177, side, limp, dead=True)
    P(200, side, limp, dead=True)


for V in VARIANTS:
    animate(V)
markers((("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100), ("Attack_shoot", 118),
         ("Attack_end", 136), ("Death", 150), ("Death_end", 200)), 200)
preview_camera((0, 0, 0.4), 5.0, 45)
print("[CAPSHROOM] keyed: Idle 1-48, Walk 60-84, Attack 100-136 (spore shot 118), Death 150-200")
