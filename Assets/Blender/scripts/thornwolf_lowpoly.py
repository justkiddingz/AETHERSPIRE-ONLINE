"""
Aetherspire Online - THORNWOLF (Floor 1 zone 4 Rootbound Ruins, Lv13-15). Bear standard via monster_lib.py.
Design brief: a lean wolf the Grovewarden's briars have grown into - a ridge of green thorns curving back along the
spine, a thorny vine tail, glowing amber eyes, a cream muzzle, tall ears, slim legs. Fast and fierce.
ONE basic attack (melee BITE): snarls, steps in, thrusts its head with the jaw wide, SNAPS shut (hit at frame 118)
and tears with a head-shake (user 2026-12-02: a clear bite, not a long lunge).
Variants: Grey / Brown / Shadow. Units metres, front = -Y, feet at Z=0.
Parts: Body (+face, ears, thorns, Jaw, Tail), LegFL/FR/BL/BR (carried, origin at shoulder/hip).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/thornwolf_lowpoly.py", encoding="utf-8").read())
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
LIB = dict(scene="Thornwolf",
           variants={"Grey": {"fur": (0.58, 0.59, 0.63), "furDark": (0.42, 0.43, 0.48)},
                     "Brown": {"fur": (0.55, 0.41, 0.29), "furDark": (0.4, 0.28, 0.19)},
                     "Shadow": {"fur": (0.28, 0.27, 0.33), "furDark": (0.18, 0.17, 0.22)}},
           shared={"cream": (0.93, 0.88, 0.78), "thorn": (0.33, 0.52, 0.21), "thornTip": (0.7, 0.5, 0.25),
                   "eye": (1.0, 0.75, 0.25), "nose": (0.12, 0.1, 0.1), "fang": (0.98, 0.97, 0.93), "dark": (0.12, 0.09, 0.09),
                   "mouth": (0.55, 0.2, 0.22)},
           glow=("eye",))
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "monster_lib.py"), encoding="utf-8").read())

# ---------- body: deep chest, lean waist, head held forward. ANGULAR (user 2026-12-02: "too round - make it
# edgy and pointed, cool"): low-segment hulls -> hard facets, a keel under the chest, a ridge on the shoulders,
# a wedge snout. (6, 4) = hexagonal gem, (4, 4) / (4, 2) = diamond.
body = blob("Body", [
    ((0, -0.2, 0.63), (0.21, 0.3, 0.27), None, (6, 4)),          # chest (deep, keel below)
    ((0, 0.14, 0.65), (0.14, 0.3, 0.16), None, (6, 4)),          # lean waist (tucked)
    ((0, 0.36, 0.66), (0.16, 0.15, 0.18), None, (6, 4)),         # haunch
    ((0, -0.42, 0.8), (0.14, 0.16, 0.16), (25, 0, 0), (6, 4)),   # neck
    ((0, -0.57, 0.87), (0.15, 0.15, 0.12), None, (6, 4)),        # skull
    ((0, -0.76, 0.82), (0.06, 0.16, 0.06), None, (4, 4)),        # wedge snout (pointed tip)
    ((0, -0.26, 0.86), (0.09, 0.26, 0.11), None, (4, 2)),        # hackle ridge over the shoulders
    ((0, -0.2, 0.38), (0.06, 0.2, 0.1), None, (4, 2)),           # chest keel
], voxel=0.01, faces=240, planar=14, col="fur")
# ruff of darker fur at the chest
decal("Ruff", "cream", body, 0, 0.6, (0.13, 0, 0.16), segs=10, rings=5)
decal("Muzzle", "cream", body, 0, 0.81, (0.07, 0, 0.05), segs=8, rings=4)
np_, nn = hit(body, 0, 0.83)
gem("Nose", "nose", np_ + nn * 0.01, (0.035, 0.025, 0.025), segs=6, rings=4)
# eyes (glowing amber) + scowl
for side, s in (("L", -1), ("R", 1)):
    xp, xn = hit(body, s * 0.085, 0.905)
    bars("EyeX" + side, "dark", xp, xn, 0.03, 0.008, (45, -45))
    gem("Eye" + side, "eye", xp + xn * 0.005, (0.03, 0.012, 0.02), segs=6, rings=4, rot=(0, s * 20, 0))
    decal("Brow" + side, "furDark", body, s * 0.085, 0.935, (0.045, 0, 0.012), roll=-s * 25, segs=8, rings=3)
    ear = spike("Ear" + side, "furDark", (s * 0.08, -0.52, 0.95), (s * 0.3, 0.35, 1), 0.22, 0.055, sides=3)
    set_origin(ear, (s * 0.08, -0.52, 0.95))
    # cheek fur: two sharp tufts sweeping back from the jaw line
    for j, (dz, ln) in enumerate(((0.06, 0.13), (0.0, 0.1))):
        p, n = hit_dir(body, (s * 2.0, -0.56, 0.8 + dz), (-s, 0, 0))
        spike(f"Cheek{side}{j}", "furDark", p - n * 0.02, (s * 0.6, 1, 0.15 - j * 0.3), ln, 0.035, sides=3)
# lower jaw (hinged, opens for the bite) + fangs
jaw_hinge = Vector((0, -0.6, 0.79))
jaw = blob("Jaw", [((0, -0.72, 0.76), (0.06, 0.11, 0.035))], voxel=0.01, origin=jaw_hinge, faces=50, col="cream")
gem("MouthIn", "mouth", (0, -0.72, 0.785), (0.05, 0.09, 0.012), segs=6, rings=3)
for s in (-1, 1):
    spike(f"Fang{s}", "fang", (s * 0.035, -0.8, 0.79), (0, -0.1, -1), 0.04, 0.012, sides=4)
    spike(f"JawFang{s}", "fang", (s * 0.03, -0.78, 0.775), (0, -0.1, 1), 0.03, 0.01, sides=4)
# thorn ridge along the spine + a few on the shoulders
for i in range(7):
    t = i / 6
    y = -0.42 + 0.78 * t
    p, n = hit_dir(body, (0, y, 2.0), (0, 0, -1))
    ln = 0.17 * (1 - 0.6 * abs(t - 0.35))
    spike(f"Thorn{i}", "thorn", p - n * 0.02, (0, 0.55, 1), ln, 0.035, sides=4, curl=40, curl_axis=(1, 0, 0))
for s in (-1, 1):
    p, n = hit_dir(body, (s * 2.0, -0.15, 0.72), (-s, 0, 0))
    spike(f"SideThorn{s}", "thornTip", p - n * 0.02, (s * 0.8, 0.4, 0.6), 0.09, 0.025, sides=4, curl=30, curl_axis=(0, 0, -s))
# vine tail with thorns (origin at the base)
tail_base = Vector((0, 0.46, 0.68))
tail = spike("Tail", "thorn", tail_base, (0, 1, 0.5), 0.42, 0.06, sides=6, curl=-60, curl_axis=(1, 0, 0))
set_origin(tail, tail_base)
for i, (f, s) in enumerate(((0.3, 1), (0.55, -1), (0.75, 1))):
    p = tail_base + Vector((0, 1, 0.5)).normalized() * 0.42 * f + Vector((0, 0, -0.06 * f))
    spike(f"TailThorn{i}", "thornTip", p, (s * 0.7, 0.2, 0.7), 0.06, 0.018, sides=4)
# ---------- legs (carried): slim, cream paws
LEGS = {"FL": (-0.12, -0.24, 0.55), "FR": (0.12, -0.24, 0.55), "BL": (-0.12, 0.34, 0.55), "BR": (0.12, 0.34, 0.55)}
for k, (x, y, top) in LEGS.items():
    back = k[0] == "B"
    shapes = [((x, y, 0.4), (0.06, 0.07, 0.16)), ((x, y + (0.04 if back else 0), 0.17), (0.04, 0.045, 0.13)),
              ((x, y - 0.03, 0.035), (0.055, 0.075, 0.035))]
    if back:
        shapes.insert(0, ((x, y - 0.02, 0.5), (0.09, 0.12, 0.13)))
    blob("Leg" + k, shapes, voxel=0.01, origin=(x, y, top), faces=70, col="furDark", floor=-top, segs=(5, 4), planar=14)
    if not back:  # sharp fur spur behind the elbow
        spike("Spur" + k, "furDark", (x, y + 0.05, 0.4), (0, 1, -0.5), 0.1, 0.03, sides=3)
        parent_to("Spur" + k, "Leg" + k)
    decal("Paw" + k, "cream", bpy.data.objects["Leg" + k], x, 0.04, (0.05, 0, 0.03), segs=6, rings=3)
    parent_to("Paw" + k, "Leg" + k)

par = (["Ruff", "Muzzle", "Nose", "EyeL", "EyeR", "EyeXL", "EyeXR", "BrowL", "BrowR", "EarL", "EarR", "Jaw", "Tail",
        "SideThorn-1", "SideThorn1"] + [f"Thorn{i}" for i in range(7)] + ["Fang-1", "Fang1"]
       + [f"Cheek{sd}{j}" for sd in "LR" for j in range(2)])
finalize(body, (0, 0.0, 0.62), par)
for n in ("MouthIn", "JawFang-1", "JawFang1"):
    parent_to(n, "Jaw")
for i in range(3):
    parent_to(f"TailThorn{i}", "Tail")
make_variants(1.8)


def animate(V):
    A = Animator(V, "Body", ["Jaw", "Tail", "EarL", "EarR"], carried=["LegFL", "LegFR", "LegBL", "LegBR"],
                 alive=["EyeL", "EyeR"], dead=["EyeXL", "EyeXR"])
    P = A.pose
    L = lambda fl=0, fr=0, bl=0, br=0: {"LegFL": ((0, 0, 0), (fl, 0, 0)), "LegFR": ((0, 0, 0), (fr, 0, 0)),
                                        "LegBL": ((0, 0, 0), (bl, 0, 0)), "LegBR": ((0, 0, 0), (br, 0, 0))}
    jaw = lambda a: {"Jaw": ((0, 0, 0), (a, 0, 0))}
    tail = lambda rz, rx=0: {"Tail": ((0, 0, 0), (rx, 0, rz))}
    ears = lambda a: {"EarL": ((0, 0, 0), (a, 0, 0)), "EarR": ((0, 0, 0), (a, 0, 0))}
    # ---- Idle 1-48: panting (jaw), tail sway, head turns
    for f, dz, rz, t, j in ((1, 0, 0, 0, 0), (8, 0.006, 0, 15, 8), (16, 0, 8, -10, 0), (24, 0.006, 8, 15, 8), (32, 0, -8, -10, 0),
                            (40, 0.006, -4, 12, 8), (48, 0, 0, 0, 0)):
        P(f, ((0, 0, dz), (0, 0, rz)), {**jaw(j), **tail(t)})
    # ---- Walk 60-84: lope, diagonal pairs
    for i, f in enumerate((60, 66, 72, 78, 84)):
        s = 1 if i % 2 == 0 else -1
        P(f, ((0, 0, 0.02 * (i % 2)), (s * 3, 0, 0)), {**L(30 * s, -30 * s, -30 * s, 30 * s), **tail(s * 12, -5), **ears(-6 * (i % 2))})
    # ---- Attack 100-136 (bite at 118): snarl, short step in, head thrusts forward with the jaw WIDE, SNAP shut,
    #      then a tearing head-shake before letting go (user 2026-12-02: the attack is a bite, not a long lunge)
    P(100)
    P(106, ((0, 0.03, -0.03), (-6, 0, 0)), {**L(8, 8, -5, -5), **jaw(20), **tail(0, 15), **ears(-35)})
    P(110, ((0, 0.04, -0.04), (-10, 0, 0)), {**L(10, 10, -6, -6), **jaw(28), **tail(0, 20), **ears(-40)})
    P(114, ((0, -0.12, -0.02), (10, 0, 0)), {**L(-25, -10, 12, 12), **jaw(48), **tail(0, 5), **ears(-45)})
    P(118, ((0, -0.2, -0.05), (16, 0, 0)), {**L(-30, -15, 15, 15), **jaw(0), **tail(0, -5), **ears(-45)})
    P(121, ((0, -0.2, -0.05), (16, 0, 14)), {**L(-30, -15, 15, 15), **jaw(0), **tail(10, -5), **ears(-40)})
    P(124, ((0, -0.2, -0.05), (16, 0, -14)), {**L(-30, -15, 15, 15), **jaw(0), **tail(-10, -5), **ears(-40)})
    P(127, ((0, -0.18, -0.04), (12, 0, 8)), {**L(-25, -12, 12, 12), **jaw(10), **ears(-30)})
    P(136)
    # ---- Death 150-200: yelp (jaw open), X eyes, falls onto its side, tail limp, hold
    P(150)
    P(155, ((0, 0.05, 0.04), (-12, 0, 0)), {**jaw(30), **ears(30), **tail(0, 20)}, dead=True)
    side = ((0.12, 0.0, -0.36), (0, 86, 0))
    limp = {**L(-25, -35, 30, 40), **jaw(18), **ears(45), **tail(25, 30)}
    P(168, side, limp, dead=True)
    P(173, ((0.12, 0.0, -0.33), (0, 81, 0)), limp, dead=True)
    P(178, side, limp, dead=True)
    P(200, side, limp, dead=True)


for V in VARIANTS:
    animate(V)
markers((("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100), ("Attack_hit", 118),
         ("Attack_end", 136), ("Death", 150), ("Death_end", 200)), 200)
preview_camera((0, 0, 0.55), 6.6, 45)
print("[THORNWOLF] keyed: Idle 1-48, Walk 60-84, Attack 100-136 (bite 118), Death 150-200")
