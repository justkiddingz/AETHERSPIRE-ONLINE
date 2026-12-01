"""
Aetherspire Online - MOSSGUARD (Floor 1 zone 4 Rootbound Ruins, Lv13-15). Bear standard via monster_lib.py.
Design brief: an old temple guardian golem - chunky stone torso, tiny head sunk between the shoulders with ONE glowing
aether eye slit, huge boulder fists on long arms, stubby legs; moss blankets the shoulders and head, an aether crystal
cluster grows from its back. Slow, heavy, protective.
ONE basic attack (RANGED, user 2026-12-02): crouches and tears a boulder out of the ground, heaves it overhead with
both fists, then HURLS it forward (release at frame 118 - the flying rock is a projectile in game).
IN GAME (user 2026-12-02): AttackRange = the bow's range (Config.Weapons.Bow.Range, 26 now - read it, don't copy it);
a RED CIRCLE telegraph marks where the rock will land for the whole wind-up + flight, damage = inside that circle.
Variants: Granite (grey) / Sandstone (tan) / Basalt (dark). Units metres, front = -Y, feet at Z=0.
Parts: Body (+head, eye, moss, crystals), ArmL/ArmR (origin at the shoulder), LegL/LegR (carried, origin at the hip).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/mossguard_lowpoly.py", encoding="utf-8").read())
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
LIB = dict(scene="Mossguard",
           variants={"Granite": {"stone": (0.6, 0.6, 0.63), "stoneDark": (0.44, 0.44, 0.48)},
                     "Sandstone": {"stone": (0.76, 0.66, 0.5), "stoneDark": (0.58, 0.48, 0.35)},
                     "Basalt": {"stone": (0.34, 0.33, 0.38), "stoneDark": (0.22, 0.21, 0.26)}},
           shared={"moss": (0.4, 0.58, 0.24), "mossDark": (0.28, 0.44, 0.17), "aether": (0.45, 0.9, 1.0),
                   "crystal": (0.55, 0.92, 1.0), "dark": (0.1, 0.1, 0.12)},
           glow=("aether", "crystal"))
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "monster_lib.py"), encoding="utf-8").read())

# ---------- torso + sunk head (one stone mass)
body = blob("Body", [
    ((0, 0.02, 0.86), (0.4, 0.3, 0.36)),         # chest block
    ((0, 0.04, 0.6), (0.32, 0.26, 0.22)),        # belly / pelvis
    ((0, -0.04, 1.2), (0.17, 0.16, 0.15)),       # head
    ((-0.3, 0.0, 1.06), (0.2, 0.2, 0.17)),       # shoulder L
    ((0.3, 0.0, 1.06), (0.2, 0.2, 0.17)),        # shoulder R
], voxel=0.02, faces=300, col="stone")
# eye slit (glows) + brow ridge
ep, en = hit(body, 0, 1.21)
gem("Eye", "aether", ep + en * 0.005, (0.075, 0.02, 0.022), segs=6, rings=4)
xp, xn = hit(body, 0, 1.21)
bars("EyeX", "dark", xp + xn * 0.01, xn, 0.05, 0.012, (45, -45))
decal("Brow", "stoneDark", body, 0, 1.27, (0.11, 0, 0.025), segs=8, rings=3)
# cracks / rune plate on the chest
decal("Plate", "stoneDark", body, 0, 0.88, (0.15, 0, 0.12), segs=6, rings=3)
gem("Rune", "aether", hit(body, 0, 0.88)[0] + Vector((0, -0.02, 0)), (0.035, 0.012, 0.035), segs=4, rings=2)
# moss: over the shoulders and the head
for i, (x, y, r) in enumerate(((-0.3, 0.0, 0.16), (0.3, 0.0, 0.16), (0, -0.02, 0.13), (0.0, 0.18, 0.2))):
    decal(f"Moss{i}", "moss" if i % 2 == 0 else "mossDark", body, x, 3.0, (r, 0, r * 0.85), y_from=y, d=(0, 0, -1), segs=9, rings=4)
# aether crystal cluster on the back
for i, (dx, dz, ln, tilt) in enumerate(((0.0, 0.0, 0.26, 0), (-0.09, -0.06, 0.18, -25), (0.1, -0.05, 0.2, 28), (0.03, -0.12, 0.13, 10))):
    p, n = hit_dir(body, (dx, 2.0, 0.95 + dz), (0, -1, 0))
    d = (n + Vector((math.sin(math.radians(tilt)), 0, 0.6))).normalized()
    spike(f"Crystal{i}", "crystal", p - n * 0.02, d, ln, 0.05 - 0.008 * i, sides=6)
# ---------- arms: long, boulder fists (origin at the shoulder)
for side, s in (("L", -1), ("R", 1)):
    sh = (s * 0.38, 0.0, 1.05)
    arm = blob("Arm" + side, [((s * 0.45, -0.02, 0.85), (0.12, 0.12, 0.2)), ((s * 0.47, -0.04, 0.6), (0.11, 0.11, 0.14)),
                              ((s * 0.48, -0.06, 0.38), (0.19, 0.18, 0.17))], voxel=0.018, origin=sh, faces=140, col="stoneDark")
    decal("Knuckle" + side, "stone", arm, s * 0.48, 0.38, (0.1, 0, 0.07), segs=6, rings=3)
    parent_to("Knuckle" + side, "Arm" + side)
    decal("ArmMoss" + side, "moss", arm, s * 0.45, 3.0, (0.09, 0, 0.07), y_from=-0.02, d=(0, 0, -1), segs=7, rings=3)
    parent_to("ArmMoss" + side, "Arm" + side)
# ---------- legs (carried): short pillars
for side, s in (("L", -1), ("R", 1)):
    hip = (s * 0.18, 0.04, 0.48)
    blob("Leg" + side, [((s * 0.19, 0.04, 0.28), (0.13, 0.13, 0.2)), ((s * 0.2, -0.02, 0.07), (0.15, 0.18, 0.08))], voxel=0.016,
         origin=hip, faces=90, col="stoneDark", floor=-0.48)

# boulder it throws (hidden except during the attack; the in-game projectile takes over at the release)
blob("Rock", [((0.0, -0.32, 0.4), (0.2, 0.18, 0.17)), ((0.06, -0.3, 0.47), (0.12, 0.12, 0.1))], voxel=0.018, origin=(0.0, -0.32, 0.4),
     faces=60, col="stoneDark")
decal("RockMoss", "moss", bpy.data.objects["Rock"], 0.0, 3.0, (0.09, 0, 0.07), y_from=-0.32, d=(0, 0, -1), segs=7, rings=3)
parent_to("RockMoss", "Rock")
finalize(body, (0, 0.02, 0.8), ["Eye", "EyeX", "Brow", "Plate", "Rune", "Moss0", "Moss1", "Moss2", "Moss3",
                                "Crystal0", "Crystal1", "Crystal2", "Crystal3", "ArmL", "ArmR"])
make_variants(2.0)


def animate(V):
    A = Animator(V, "Body", ["ArmL", "ArmR"], carried=["LegL", "LegR"], alive=["Eye"], dead=["EyeX"])
    P = A.pose
    arms = lambda l, r=None: {"ArmL": ((0, 0, 0), l), "ArmR": ((0, 0, 0), r if r is not None else (l[0], -l[1], -l[2]))}
    legs = lambda a, b: {"LegL": ((0, 0, 0), (a, 0, 0)), "LegR": ((0, 0, 0), (b, 0, 0))}
    # ---- Idle 1-48: slow heave, arms hang and sway a touch
    for f, dz, a in ((1, 0, 0), (16, 0.012, 4), (32, 0, 0), (40, 0.006, -3), (48, 0, 0)):
        P(f, ((0, 0, dz), (0, 0, 0)), {**arms((a, 0, 0))})
    # ---- Walk 60-84: heavy stomps, torso rolls, arms counter-swing
    for i, f in enumerate((60, 66, 72, 78, 84)):
        s = 1 if i % 2 == 0 else -1
        P(f, ((0, 0, 0.025 * (i % 2)), (0, s * 5, s * 4)), {**legs(25 * s, -25 * s), **arms((-20 * s, 0, 0), (20 * s, 0, 0))})
    # ---- Attack 100-136 (RANGED, release at 118): crouch + reach down, tear the boulder up (106), heave it overhead,
    #      lean back, then HURL it forward - the rock rides between the fists until the release
    rock = bpy.data.objects[f"{V}_Rock"]
    rock.animation_data_clear()
    r_loc, r_rot = rock.location.copy(), rock.rotation_euler.copy()

    def rock_key(f, dl, show):
        rock.location = r_loc + Vector(dl)
        rock.keyframe_insert("location", frame=f)
        prefs = bpy.context.preferences.edit
        old = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "CONSTANT"
        rock.scale = (1, 1, 1) if show else (0, 0, 0)
        rock.keyframe_insert("scale", frame=f)
        prefs.keyframe_new_interpolation_type = old

    P(100)
    rock_key(1, (0, 0, 0), False)
    rock_key(100, (0, 0, 0), False)
    P(105, ((0, -0.04, -0.16), (28, 0, 0)), {**arms((-45, 0, 6)), **legs(-20, -20)})
    rock_key(105, (0, 0, -0.04), True)        # grabbed off the ground in front of it
    P(108, ((0, -0.02, -0.12), (20, 0, 0)), {**arms((-60, 0, 6)), **legs(-15, -15)})
    rock_key(108, (0, 0.02, 0.25), True)
    P(112, ((0, 0.06, 0.04), (-14, 0, 0)), {**arms((-165, 0, 8)), **legs(-6, 6)})
    rock_key(112, (0, 0.38, 1.25), True)      # overhead, between the fists
    P(115, ((0, 0.08, 0.06), (-20, 0, 0)), {**arms((-185, 0, 8)), **legs(-10, 10)})
    rock_key(115, (0, 0.5, 1.32), True)
    P(118, ((0, -0.08, -0.02), (18, 0, 0)), {**arms((-70, 0, 2)), **legs(12, -14)})
    rock_key(118, (0, -0.25, 0.95), False)    # release -> projectile
    P(124, ((0, -0.05, -0.02), (12, 0, 0)), {**arms((-40, 0, 2)), **legs(8, -10)})
    P(136)
    rock_key(150, (0, 0, 0), False)
    # ---- Death 150-200: eye goes dark (X), arms drop, topples forward onto its face, settles
    P(150)
    P(156, ((0, 0.04, -0.02), (-8, 0, 0)), {**arms((15, 0, 10))}, dead=True)
    down = ((0, -0.5, -0.5), (82, 0, 0))
    limp = {**arms((-100, 0, 25)), **legs(-70, -60)}
    P(170, down, limp, dead=True)
    P(175, ((0, -0.5, -0.46), (78, 0, 0)), limp, dead=True)
    P(180, down, limp, dead=True)
    P(200, down, limp, dead=True)


for V in VARIANTS:
    animate(V)
markers((("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100), ("Attack_throw", 118),
         ("Attack_end", 136), ("Death", 150), ("Death_end", 200)), 200)
preview_camera((0, 0, 0.75), 7.5, 45)
print("[MOSSGUARD] keyed: Idle 1-48, Walk 60-84, Attack 100-136 (boulder throw, release 118), Death 150-200")
