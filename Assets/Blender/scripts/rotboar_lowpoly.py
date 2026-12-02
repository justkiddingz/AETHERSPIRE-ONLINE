"""
Aetherspire Online - ROTBOAR (Floor 1 zone 3 Sporecap Hollow, Lv9-12). Bear standard via monster_lib.py.
Design brief: a stocky boar the hollow's spores have taken over - big shoulder hump, short legs, flat snout, curling
tusks, angry brows, little mushrooms and moss growing on its back. Heavy, stubborn.
ONE basic attack (melee): scrapes the ground with a front hoof, lowers its head, CHARGES a short step and flicks the
tusks up (gore, hit at frame 118).
Variants: Umber (brown) / Ashen (grey) / Dusk (dark purple-brown). Units metres, front = -Y, feet at Z=0.
Parts: Body (+face, snout, tusks, ears, back mushrooms/moss, tail), LegFL/FR/BL/BR (carried, origin at shoulder/hip).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/rotboar_lowpoly.py", encoding="utf-8").read())
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
LIB = dict(scene="Rotboar",
           variants={"Umber": {"fur": (0.5, 0.36, 0.25), "furDark": (0.36, 0.25, 0.17)},
                     "Ashen": {"fur": (0.55, 0.54, 0.52), "furDark": (0.4, 0.39, 0.38)},
                     "Dusk": {"fur": (0.36, 0.28, 0.34), "furDark": (0.24, 0.18, 0.23)}},
           shared={"snout": (0.8, 0.58, 0.52), "nostril": (0.35, 0.2, 0.2), "tusk": (0.96, 0.92, 0.8), "hoof": (0.2, 0.16, 0.14),
                   "moss": (0.42, 0.58, 0.26), "shroom": (0.9, 0.62, 0.36), "shroomTop": (0.78, 0.36, 0.26),
                   "dark": (0.12, 0.09, 0.09), "white": (0.98, 0.97, 0.93)})
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "monster_lib.py"), encoding="utf-8").read())

# ---------- body: hump-shouldered barrel + wedge head. ANGULAR (user 2026-12-02: "too round - make it edgy and
# pointed, cool"): low-segment hulls -> hard facets, a ridge along the spine, a bristle mane of spikes.
body = blob("Body", [
    ((0, 0.12, 0.5), (0.27, 0.42, 0.26), None, (6, 4)),        # barrel
    ((0, -0.2, 0.62), (0.3, 0.3, 0.32), None, (6, 4)),         # shoulder hump
    ((0, -0.5, 0.5), (0.2, 0.22, 0.19), None, (6, 4)),         # head
    ((0, -0.66, 0.45), (0.13, 0.13, 0.11), None, (6, 4)),      # snout base
    ((0, 0.42, 0.52), (0.19, 0.16, 0.2), None, (6, 4)),        # rump
    ((0, -0.12, 0.8), (0.1, 0.42, 0.15), None, (4, 2)),        # dorsal ridge (hump -> back)
    ((0, -0.48, 0.62), (0.15, 0.12, 0.08), None, (4, 2)),      # heavy brow ridge
], voxel=0.01, faces=260, planar=14, col="fur")
# snout disc + nostrils
sp, sn = hit(body, 0, 0.45)
snout = gem("Snout", "snout", sp + Vector((0, -0.02, 0)), (0.11, 0.04, 0.085), segs=8, rings=4, rot=(90, 0, 0))
for s in (-1, 1):
    gem(f"Nostril{s}", "nostril", sp + Vector((s * 0.04, -0.06, 0.005)), (0.022, 0.01, 0.028), segs=6, rings=4)
# eyes + angry brows
for side, s in (("L", -1), ("R", 1)):
    xp, xn = hit(body, s * 0.11, 0.6)
    bars("EyeX" + side, "dark", xp, xn, 0.035, 0.009, (45, -45))
    decal("Eye" + side, "dark", body, s * 0.11, 0.6, (0.028, 0, 0.032))
    ep, en = hit(body, s * 0.104, 0.61)
    gem("Shine" + side, "white", ep + en * 0.01, (0.008, 0.005, 0.008), segs=6, rings=4)
    decal("Brow" + side, "furDark", body, s * 0.11, 0.645, (0.06, 0, 0.016), roll=-s * 26, segs=8, rings=3)
    # tusks curling up and out from the mouth corners
    spike("Tusk" + side, "tusk", sp + Vector((s * 0.09, 0.02, -0.06)), (s * 0.4, -0.45, 1), 0.24, 0.036, sides=4,
          curl=-60 * s, curl_axis=(0, 1, 0))
    # cheek bristles: sharp tufts sweeping back
    p, n = hit_dir(body, (s * 2.0, -0.5, 0.45), (-s, 0, 0))
    spike(f"Cheek{side}", "furDark", p - n * 0.02, (s * 0.7, 1, -0.2), 0.14, 0.045, sides=3)
    # ears: pointed blades, out to the side
    ear = spike("Ear" + side, "furDark", (s * 0.15, -0.42, 0.66), (s * 0.8, 0.35, 0.7), 0.17, 0.055, sides=3)
    set_origin(ear, (s * 0.15, -0.42, 0.66))  # pivot at the ear base (ears flick)
# fungus + moss on the back (the "rot")
bp = []
for i, (x, y) in enumerate(((-0.12, -0.18), (0.1, -0.08), (-0.05, 0.12), (0.14, 0.24), (-0.16, 0.3))):
    p, n = hit_dir(body, (x, y, 2.0), (0, 0, -1))
    decal(f"Moss{i}", "moss", body, x, 2.0, (0.1 + 0.02 * (i % 2), 0, 0.08), y_from=y, d=(0, 0, -1), segs=8, rings=4)
    if i in (0, 2, 3):
        st = spike(f"ShroomStem{i}", "shroom", p, n, 0.07 + 0.02 * (i % 2), 0.018, sides=5)
        gem(f"ShroomCap{i}", "shroomTop", p + n * (0.075 + 0.02 * (i % 2)), (0.05, 0.05, 0.025), segs=7, rings=4)
# bristle mane: a row of sharp spikes down the ridge, tallest over the hump
MANE = 8
for i in range(MANE):
    t = i / (MANE - 1)
    y = -0.4 + 0.62 * t
    p, n = hit_dir(body, (0, y, 2.0), (0, 0, -1))
    ln = 0.2 * (1 - 0.55 * abs(t - 0.3))
    spike(f"Mane{i}", "furDark", p - n * 0.03, (0, 0.7, 1), ln, 0.04, sides=3, curl=20, curl_axis=(1, 0, 0))
# tail: little curl
spike("Tail", "furDark", (0, 0.56, 0.58), (0, 1, 0.4), 0.1, 0.02, sides=4, curl=120, curl_axis=(1, 0, 0))
# ---------- legs (carried): stubby, hooves
LEGS = {"FL": (-0.15, -0.26), "FR": (0.15, -0.26), "BL": (-0.15, 0.34), "BR": (0.15, 0.34)}
for k, (x, y) in LEGS.items():
    top = (x, y, 0.38)
    blob("Leg" + k, [((x, y, 0.24), (0.08, 0.085, 0.16)), ((x, y - 0.01, 0.08), (0.07, 0.075, 0.08))], voxel=0.01, origin=top,
         faces=60, col="furDark", floor=-0.38, segs=(5, 4), planar=14)
    gem("Hoof" + k, "hoof", (x, y - 0.02, 0.03), (0.07, 0.075, 0.035), segs=7, rings=4)
    parent_to("Hoof" + k, "Leg" + k)

par = ["Snout", "Nostril-1", "Nostril1", "EyeL", "EyeR", "EyeXL", "EyeXR", "ShineL", "ShineR", "BrowL", "BrowR", "TuskL", "TuskR",
       "EarL", "EarR", "Tail", "CheekL", "CheekR"] + [f"Mane{i}" for i in range(MANE)] + [f"Moss{i}" for i in range(5)] + [f"ShroomStem{i}" for i in (0, 2, 3)] + [f"ShroomCap{i}" for i in (0, 2, 3)]
finalize(body, (0, 0.0, 0.5), par)
make_variants(1.6)


def animate(V):
    A = Animator(V, "Body", ["EarL", "EarR"], carried=["LegFL", "LegFR", "LegBL", "LegBR"],
                 alive=["EyeL", "EyeR", "ShineL", "ShineR"], dead=["EyeXL", "EyeXR"])
    P = A.pose
    L = lambda fl=0, fr=0, bl=0, br=0: {"LegFL": ((0, 0, 0), (fl, 0, 0)), "LegFR": ((0, 0, 0), (fr, 0, 0)),
                                        "LegBL": ((0, 0, 0), (bl, 0, 0)), "LegBR": ((0, 0, 0), (br, 0, 0))}
    ears = lambda a: {"EarL": ((0, 0, 0), (a, 0, 0)), "EarR": ((0, 0, 0), (a, 0, 0))}
    # ---- Idle 1-48: heavy breathing, snorts (head dips), ear flicks
    for f, dz, rx, e in ((1, 0, 0, 0), (10, 0.008, -2, 0), (18, 0, 3, 15), (22, 0.004, -1, -10), (32, 0.008, -2, 0), (40, 0, 2, 12), (48, 0, 0, 0)):
        P(f, ((0, 0, dz), (rx, 0, 0)), {**ears(e)})
    # ---- Walk 60-84: trot, diagonal pairs
    for i, f in enumerate((60, 66, 72, 78, 84)):
        s = 1 if i % 2 == 0 else -1
        P(f, ((0, 0, 0.02 * (i % 2)), (0, 0, s * 3)), {**L(25 * s, -25 * s, -25 * s, 25 * s), **ears(-8 * (i % 2))})
    # ---- Attack 100-136 (gore at 118): paw scrape, head down, charge a step, tusks flick up
    P(100)
    P(104, ((0, 0.03, 0), (-4, 0, 0)), {**L(-35, 0, 0, 0), **ears(-20)})
    P(107, ((0, 0.04, 0), (-2, 0, 0)), {**L(30, 0, 0, 0), **ears(-20)})
    P(110, ((0, 0.05, -0.02), (12, 0, 0)), {**L(-30, 0, 10, 10), **ears(-35)})
    P(113, ((0, 0.06, -0.04), (16, 0, 0)), {**L(20, 15, -10, -10), **ears(-40)})
    P(116, ((0, -0.3, -0.02), (18, 0, 0)), {**L(-40, -35, 35, 35), **ears(-45)})
    P(118, ((0, -0.42, 0.04), (-14, 0, 0)), {**L(-25, -20, 30, 30), **ears(-30)})
    P(124, ((0, -0.32, 0.0), (2, 0, 0)), {**L(5, 5, 0, 0), **ears(0)})
    P(136)
    # ---- Death 150-200: stagger, X eyes, collapse onto its side, legs stiff, hold
    P(150)
    P(155, ((0, 0.05, 0.03), (-10, 0, 0)), {**L(-15, -15, 10, 10), **ears(30)}, dead=True)
    side = ((0.1, 0.0, -0.22), (0, 85, 0))
    stiff = {**L(-20, -30, 25, 35), **ears(40)}
    P(168, side, stiff, dead=True)
    P(173, ((0.1, 0.0, -0.19), (0, 80, 0)), stiff, dead=True)
    P(178, side, stiff, dead=True)
    P(200, side, stiff, dead=True)


for V in VARIANTS:
    animate(V)
markers((("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100), ("Attack_hit", 118),
         ("Attack_end", 136), ("Death", 150), ("Death_end", 200)), 200)
preview_camera((0, 0, 0.45), 6.0, 45)
print("[ROTBOAR] keyed: Idle 1-48, Walk 60-84, Attack 100-136 (gore 118), Death 150-200")
