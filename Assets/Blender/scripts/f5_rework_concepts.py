"""
Aetherspire Online - FLOOR 5 MONSTERS (Cinder Depths) concept lineup, fantasy-CHARACTER style of Floors 1-4 (user 2026-12-09: "ok floor5 ต่อ").
Scene "F5Rework"; concept stage only: no rig, no export, not in game. Roles / levels = board monster table (6 monsters, 3 zones, Lv61-75):
Ashen Tunnels (melee + ranged), Lava Rivers (melee + ranged), Obsidian Forge (melee + ranged).
New archetypes only (F1-F4 had animals, imp / shaman / djinn, golems, bell-ringer, marionette, banner ram, mirror, wheel, ice-fisher):
a living FORGE - walking kiln, tinker with a bellows gun, ladle knight, floating furnace lantern, tong-walker, smelter saint.
Rules: no plain animals, no skulls, glow = EYES + the molten bit that is held / inside only (small), light palette (brick, copper, ash, cream cloth), distinct silhouettes.
Units metres, front = -Y, feet at Z = 0. Render -> Assets/Blender/Floor5Rework/.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f5_rework_concepts.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_f1 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
exec(_f1[:_f1.index("# ------------------------------------------------------------------ slimes")]
     .replace('SCENE = "F1Rework"', 'SCENE = "F5Rework"').replace('"F1R_"', '"F5R_"'))
_f4 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_concepts_v2.py"), encoding="utf-8").read()
# shared helpers (block, spoke, mitten) from the F4 file
exec(_f4[_f4.index("def block("):_f4.index("# ================================================================== v2")])

# ------------------------------------------------------------------ forge palette
IRON = M("ironF5", (0.40, 0.38, 0.44), 0.4, 0.7)
IRON_L = M("ironLightF5", (0.62, 0.60, 0.66), 0.4, 0.7)
IRON_D = M("ironDarkF5", (0.24, 0.22, 0.28), 0.45, 0.6)
BRICK = M("brick", (0.66, 0.30, 0.22), 0.9)
BRICK_L = M("brickLight", (0.82, 0.46, 0.32), 0.9)
BRICK_D = M("brickDark", (0.42, 0.19, 0.16), 0.9)
ASH = M("ash", (0.78, 0.74, 0.70), 0.95)
ASH_D = M("ashDark", (0.50, 0.47, 0.46), 0.95)
COPPER = M("copperF5", (0.86, 0.50, 0.30), 0.32, 0.85)
BRASS = M("brassF5", (0.92, 0.74, 0.34), 0.32, 0.85)
CREAM = M("creamCloth", (0.93, 0.85, 0.68), 0.85)
ORANGE_C = M("orangeCloth", (0.88, 0.48, 0.20), 0.85)
RED_C = M("redCloth", (0.70, 0.20, 0.18), 0.85)
LEATHER_B = M("leatherB", (0.46, 0.30, 0.20), 0.8)
WOOD_B = M("woodB", (0.50, 0.34, 0.22), 0.85)
OBS = M("obsidian", (0.26, 0.24, 0.34), 0.2, 0.2)
OBS_L = M("obsidianLight", (0.44, 0.40, 0.58), 0.25, 0.2)
SLAG = M("slag", (1.0, 0.52, 0.14), 0.4, 0, 1.0)
EYE_FIRE = M("eyeFire", (1.0, 0.72, 0.22), 0.25, 0, 2.4)
STEAM = M("steamPuff", (0.92, 0.9, 0.88), 0.9)


def line(p0, p1, r, mat, n=4):
    return tube([p0, p1], [r, r], mat, n=n)


# ------------------------------------------------------------------ 1 Ember Beetle -> KILNBACK : a walking brick kiln with a chimney, an arched fire-door mouth and a coal shovel
def kilnback():
    P("Legs")
    for s in (-1, 1):
        tube([(s * 0.3, 0.0, 0.85), (s * 0.34, 0.05, 0.45), (s * 0.34, -0.04, 0.08)], [0.17, 0.15, 0.14], BRICK_D, n=6)
        block((s * 0.34, -0.12, 0.07), (0.34, 0.5, 0.14), IRON, taper=0.9, name="boot")
        torus((s * 0.34, 0.03, 0.5), 0.16, 0.03, IRON_L, normal=(0, 0, 1), n=10)
    P("Body")
    block((0, 0.0, 1.45), (1.1, 0.95, 1.2), BRICK, taper=0.88, name="kiln")
    for i in range(4):                                                                                              # brick courses
        z = 0.95 + i * 0.28
        block((0, 0.0, z), (1.16 - i * 0.03, 1.0 - i * 0.03, 0.03), BRICK_D, name="course")
    for z in (1.05, 1.7):                                                                                           # iron bands
        block((0, 0.0, z), (1.16, 1.0, 0.07), IRON, name="band")
    lathe([(0.34, 0.0), (0.34, 0.3), (0.28, 0.5), (0.0, 0.58)], IRON_D, c=(0, -0.47, 1.1), n=14, sq=(1, 0.3))       # arched fire door frame (front)
    ball((0, -0.5, 1.28), (0.27, 0.07, 0.3), INK, 2)                                                                 # dark mouth
    ball((0, -0.52, 1.1), (0.22, 0.06, 0.12), SLAG, 2)                                                               # coals glowing inside, small
    for k in range(6):
        block((-0.25 + k * 0.1, -0.52, 1.5 - 0.05 * abs(k - 2.5)), (0.05, 0.04, 0.12), IRON_L, name="tooth")        # iron teeth along the door
    for s in (-1, 1):
        eye((s * 0.26, -0.485, 1.8), 0.075, EYE_FIRE, (s * 0.2, -1, 0), glow=True, slant=0.3)                       # slit eyes above the door
    block((0.0, 0.1, 2.25), (0.5, 0.5, 0.28), BRICK_L, taper=0.7, name="shoulder")
    P("Chimney")
    tube([(0.1, 0.15, 2.3), (0.1, 0.15, 2.75), (0.1, 0.15, 3.0)], [0.2, 0.17, 0.2], BRICK_D, n=8)                 # chimney
    torus((0.1, 0.15, 3.0), 0.21, 0.04, IRON, normal=(0, 0, 1), n=12)
    for k in range(4):
        ball((0.1 + 0.05 * k, 0.15 + 0.03 * k, 3.2 + 0.25 * k), 0.14 + 0.05 * k, STEAM, 2, jit=0.03)               # ash smoke
    P("ArmL")
    a = [(-0.55, 0.0, 1.8), (-0.75, -0.2, 1.3), (-0.7, -0.4, 0.95)]
    tube(a, [0.13, 0.11, 0.1], IRON_D, n=6)
    ball(a[-1], 0.14, IRON, 2)
    tube([(-0.7, -0.4, 0.2), (-0.7, -0.4, 1.0), (-0.7, -0.4, 1.9)], [0.04, 0.04, 0.04], WOOD_B, n=5)               # coal shovel held upright
    block((-0.7, -0.42, 0.18), (0.38, 0.05, 0.42), IRON_L, taper=0.8, name="shovel")
    P("ArmR")
    a = [(0.55, 0.0, 1.8), (0.8, -0.1, 1.3), (0.78, -0.3, 0.85)]
    tube(a, [0.13, 0.11, 0.1], IRON_D, n=6)
    for k in range(3):
        crystal((0.78 + 0.05 * (k - 1), -0.3, 0.85), (0.1 * (k - 1), -0.3, -1), 0.25, 0.04, IRON_L, sides=4)         # clawed iron glove


# ------------------------------------------------------------------ 2 Cinder Imp -> SPARKWRIGHT : small goggled tinker with a brass BELLOWS GUN, leather apron (ranged)
def sparkwright():
    P("Legs")
    for s in (-1, 1):
        tube([(s * 0.12, 0.0, 0.7), (s * 0.14, 0.04, 0.38), (s * 0.14, -0.02, 0.06)], [0.07, 0.06, 0.06], LEATHER_B, n=5)
        ball((s * 0.14, -0.1, 0.07), (0.1, 0.17, 0.07), IRON_D, 2)
    P("Body")
    tube([(0, 0.0, 0.65), (0, 0.0, 0.95), (0, -0.02, 1.15)], [(0.2, 0.15), (0.22, 0.16), (0.17, 0.13)], CREAM, n=8)
    block((0, -0.17, 0.85), (0.34, 0.04, 0.5), LEATHER_B, taper=0.85, name="apron")                                   # apron
    for k in range(4):
        block((-0.1 + k * 0.07, -0.2, 0.95 - 0.02 * (k % 2)), (0.04, 0.03, 0.14), BRASS, name="tool")               # tools in the apron
    tube([(-0.12, -0.15, 1.1), (0.0, -0.17, 0.98), (0.14, -0.15, 1.1)], [0.012, 0.012, 0.012], LEATHER_B, n=4)
    P("Pack")                                                                                                         # copper bellows backpack
    lathe([(0.0, 0.0), (0.28, 0.02), (0.3, 0.2), (0.22, 0.32)], COPPER, c=(0, 0.27, 0.78), n=10, sq=(1, 1))
    for k in range(4):
        torus((0, 0.27, 0.85 + 0.07 * k), 0.29 - 0.01 * k, 0.014, IRON_L, normal=(0, 0, 1), n=12)
    tube([(0.0, 0.3, 1.15), (0.05, 0.1, 1.3), (0.1, -0.1, 1.2)], [0.025, 0.025, 0.025], BRASS, n=5)                  # hose to the gun
    P("Head")
    ball((0, -0.02, 1.32), (0.19, 0.18, 0.19), CREAM, 3)
    ball((0, -0.17, 1.28), (0.11, 0.06, 0.08), BRICK_L, 2)                                                           # big nose
    for s in (-1, 1):
        torus((s * 0.09, -0.15, 1.38), 0.085, 0.022, BRASS, normal=(0, 1, 0), n=12)                                    # goggle rims
        eye((s * 0.09, -0.165, 1.38), 0.062, EYE_FIRE, (0, -1, 0), glow=True)                                          # glowing lens = the eye
        line((s * 0.16, -0.1, 1.38), (s * 0.19, 0.04, 1.4), 0.012, LEATHER_B)
    lathe([(0.24, 0.0), (0.2, 0.06), (0.13, 0.2), (0.0, 0.36)], ORANGE_C, c=(0, -0.01, 1.4), n=10)                  # pointed cap
    for s in (-1, 1):
        blade((s * 0.19, 0.0, 1.38), (s * 0.5, 0, -1), (0, 1, 0), 0.22, 0.1, ORANGE_C, th=0.012)                      # ear flaps
    P("ArmL")
    a = [(-0.2, 0.0, 1.1), (-0.3, -0.14, 0.95), (-0.18, -0.34, 1.0)]
    tube(a, [0.05, 0.045, 0.04], CREAM, n=5)
    ball(a[-1], 0.06, IRON_D, 2)
    P("ArmR")
    a = [(0.2, 0.0, 1.1), (0.3, -0.12, 0.95), (0.2, -0.3, 1.0)]
    tube(a, [0.05, 0.045, 0.04], CREAM, n=5)
    ball(a[-1], 0.06, IRON_D, 2)
    P("Gun")                                                                                                          # the bellows gun, nozzle toward the front
    lathe([(0.0, 0.0), (0.2, 0.05), (0.22, 0.2), (0.16, 0.32)], COPPER, c=(0, -0.35, 1.0), n=10, sq=(1, 1))
    for k in range(4):
        torus((0, -0.35, 1.07 + 0.06 * k), 0.21 - 0.01 * k, 0.012, IRON_L, normal=(0, 0, 1), n=12)
    tube([(0, -0.35, 1.0), (0, -0.7, 1.0), (0, -1.0, 1.02)], [0.07, 0.06, 0.08], BRASS, n=8)
    torus((0, -1.0, 1.02), 0.09, 0.02, IRON, normal=(0, 1, 0), n=10)
    ball((0, -1.04, 1.02), (0.05, 0.03, 0.05), SLAG, 2)                                                                # tiny spark at the nozzle
    for k in range(5):
        crystal((0.0, -1.06, 1.02), (0.4 * math.cos(k * 1.3), -1, 0.4 * math.sin(k * 1.3)), 0.14, 0.012, BRASS, sides=3)


# ------------------------------------------------------------------ 3 Salamander -> LADLE KNIGHT : armoured knight, bucket helm, a giant iron LADLE and a cauldron-lid shield
def ladle_knight():
    P("Legs")
    for s in (-1, 1):
        pts = [(s * 0.24, 0.0, 1.15), (s * 0.28, 0.06, 0.62), (s * 0.27, -0.03, 0.1)]
        tube(pts, [0.15, 0.13, 0.13], IRON, n=7)
        ball((s * 0.27, -0.15, 0.1), (0.2, 0.32, 0.1), IRON_D, 2)
        block((s * 0.28, 0.02, 0.62), (0.3, 0.28, 0.16), BRASS, taper=0.8, name="knee")
    P("Body")
    tube([(0, 0.0, 1.1), (0, 0.0, 1.6), (0, -0.04, 2.0)], [(0.3, 0.22), (0.4, 0.28), (0.3, 0.22)], IRON, n=10)
    block((0, -0.22, 1.55), (0.5, 0.06, 0.55), BRASS, taper=0.85, name="breastplate")
    for i in range(10):                                                                                              # chain-mail apron
        t = TAU * i / 10
        blade((math.cos(t) * 0.3, math.sin(t) * 0.22, 1.2), (math.cos(t) * 0.1, math.sin(t) * 0.1, -1), (-math.sin(t), math.cos(t), 0),
              0.45, 0.14, IRON_L if i % 2 else IRON_D, th=0.012)
    torus((0, 0.0, 1.15), 0.34, 0.05, LEATHER_B, normal=(0, 0, 1), n=14)
    for s in (-1, 1):
        ball((s * 0.5, 0.0, 2.0), (0.22, 0.22, 0.18), BRASS, 2)                                                       # pauldrons
        for k in range(3):
            crystal((s * 0.52, 0.0, 2.12), (s * (0.5 + 0.2 * k), 0, 0.8), 0.18, 0.04, IRON_L, sides=4)
    block((0, 0.28, 1.6), (0.6, 0.12, 0.9), RED_C, taper=0.8, name="cape")
    P("Head")
    lathe([(0.0, 0.0), (0.26, 0.0), (0.28, 0.08), (0.26, 0.36), (0.22, 0.4), (0.0, 0.42)], IRON_L, c=(0, -0.02, 2.05), n=14)   # BUCKET helm
    torus((0, -0.02, 2.06), 0.27, 0.025, BRASS, normal=(0, 0, 1), n=14)
    torus((0, -0.02, 2.46), 0.22, 0.02, BRASS, normal=(0, 0, 1), n=14)
    block((0, -0.27, 2.3), (0.34, 0.03, 0.05), INK, name="visor")                                                     # visor slit
    for s in (-1, 1):
        eye((s * 0.09, -0.285, 2.3), 0.04, EYE_FIRE, (s * 0.2, -1, 0), glow=True)
    tube([(0.0, -0.02, 2.47), (0.0, -0.02, 2.6), (0.0, -0.02, 2.75)], [0.03, 0.025, 0.02], RED_C, n=4)             # red plume stalk
    blade((0.0, -0.02, 2.62), (0, 0.9, 0.3), (1, 0, 0), 0.45, 0.1, RED_C, th=0.02, curl=(0, 0.1, -0.1))
    P("ArmL")                                                                                                         # cauldron-lid shield
    a = [(-0.5, 0.0, 2.0), (-0.72, -0.1, 1.65), (-0.7, -0.3, 1.4)]
    tube(a, [0.1, 0.09, 0.08], IRON, n=6)
    lathe([(0.0, 0.0), (0.48, 0.0), (0.5, 0.05), (0.3, 0.14), (0.0, 0.18)], IRON_L, c=(-0.78, -0.4, 1.4), n=16, sq=(1, 1))
    torus((-0.78, -0.4, 1.45), 0.5, 0.04, BRASS, normal=(0, 0, 1), n=18)
    ball((-0.78, -0.4, 1.62), 0.07, BRASS, 2)
    P("ArmR")                                                                                                         # arm + giant ladle
    a = [(0.5, 0.0, 2.0), (0.8, -0.1, 1.7), (0.85, -0.38, 1.45)]
    tube(a, [0.1, 0.09, 0.08], IRON, n=6)
    tube([(0.85, -0.38, 0.4), (0.85, -0.38, 1.45), (0.85, -0.55, 2.4)], [0.04, 0.045, 0.04], WOOD_B, n=5)             # long ladle handle
    lathe([(0.0, 0.0), (0.3, 0.02), (0.32, 0.14), (0.26, 0.24), (0.0, 0.26)], COPPER, c=(0.85, -0.68, 2.55), n=14, sq=(1, 1))
    ball((0.85, -0.68, 2.72), (0.24, 0.24, 0.05), SLAG, 2)                                                            # molten slag in the bowl (small)
    for k in range(3):
        crystal((0.85 + 0.1 * (k - 1), -0.68, 2.74), (0.0, 0.0, 1), 0.12, 0.03, SLAG, sides=3)


# ------------------------------------------------------------------ 4 Forge Hound -> FURNACE LANTERN : floating iron lantern cage with a molten heart, chains for arms (ranged)
def furnace_lantern():
    P("Ring")
    torus((0, 0, 3.05), 0.24, 0.04, IRON_L, normal=(0, 1, 0), n=16)
    tube([(0, 0, 2.8), (0, 0, 2.95), (0, 0, 3.0)], [0.05, 0.04, 0.04], IRON, n=6)
    P("Frame")                                                                                                        # lantern cage
    lathe([(0.0, 0.0), (0.38, 0.0), (0.42, 0.06), (0.3, 0.2), (0.0, 0.26)], IRON, c=(0, 0, 0.82), n=12)             # base bowl
    lathe([(0.45, 0.0), (0.48, 0.1), (0.4, 0.4), (0.3, 0.7)], IRON, c=(0, 0, 2.15), n=12, sq=(1, 1))                  # roof dome (flipped via profile)
    for k in range(8):
        t = TAU * k / 8
        tube([(math.cos(t) * 0.4, math.sin(t) * 0.4, 1.0), (math.cos(t) * 0.5, math.sin(t) * 0.5, 1.6), (math.cos(t) * 0.42, math.sin(t) * 0.42, 2.25)],
             [0.035, 0.04, 0.035], IRON_L, n=4)                                                                       # bars
    for z in (1.15, 1.6, 2.1):
        torus((0, 0, z), 0.48 if z == 1.6 else 0.42, 0.03, BRASS, normal=(0, 0, 1), n=16)
    for s in (-1, 1):
        blade((s * 0.45, 0, 1.6), (s, 0, 0.1), (0, 1, 0), 0.5, 0.35, COPPER, th=0.02, curl=(0, 0, 0.1))               # vent fins
    P("Core")
    ball((0, 0, 1.6), (0.3, 0.3, 0.32), SLAG, 3, jit=0.03)                                                           # molten heart in the cage (the only glow)
    for s in (-1, 1):
        eye((s * 0.12, -0.28, 1.68), 0.07, EYE_FIRE, (s * 0.3, -1, 0), glow=True, slant=0.3)
    ball((0, -0.3, 1.5), (0.1, 0.04, 0.05), INK, 2)
    P("ArmL")                                                                                                         # hanging chains with hooks
    tube([(-0.35, 0, 0.9), (-0.55, -0.1, 0.55), (-0.6, -0.25, 0.25)], [0.025, 0.025, 0.025], IRON_L, n=4)
    for k in range(4):
        torus(Vector((-0.35, 0, 0.9)).lerp(Vector((-0.6, -0.25, 0.25)), k / 3), 0.05, 0.012, IRON, normal=(1, 0, 0.5 * (k % 2)), n=8)
    tube([(-0.6, -0.25, 0.25), (-0.6, -0.4, 0.15), (-0.6, -0.5, 0.35)], [0.03, 0.03, 0.02], BRASS, n=4)
    P("ArmR")
    tube([(0.35, 0, 0.9), (0.55, -0.1, 0.6), (0.65, -0.3, 0.4)], [0.025, 0.025, 0.025], IRON_L, n=4)
    for k in range(4):
        torus(Vector((0.35, 0, 0.9)).lerp(Vector((0.65, -0.3, 0.4)), k / 3), 0.05, 0.012, IRON, normal=(1, 0, 0.5 * (k % 2)), n=8)
    tube([(0.65, -0.3, 0.4), (0.7, -0.45, 0.3), (0.7, -0.55, 0.5)], [0.03, 0.03, 0.02], BRASS, n=4)


# ------------------------------------------------------------------ 5 Obsidian Golem -> TONGWALKER : two huge forge TONGS as legs, a clamped glowing ingot chest, anvil head (melee)
def tongwalker():
    P("Legs")
    for s in (-1, 1):                                                                                                 # two flat tong BARS crossing at the rivet like open tongs: jaws = feet, handles = hips
        pts = [(s * 0.85, -0.25, 0.22), (s * 0.62, -0.05, 0.9), (0.0, 0.05, 2.0), (-s * 0.34, 0.1, 2.7)]
        tube(pts, [0.1, 0.11, 0.11, 0.1], IRON, n=4, twist=0.0)
        block((s * 0.9, -0.3, 0.12), (0.36, 0.7, 0.1), IRON_D, taper=0.8, name="jaw pad")                            # gripping pad on the ground
        for k in range(5):
            block((s * 0.9, -0.5 + 0.1 * k, 0.19), (0.3, 0.025, 0.04), IRON_L, name="grip teeth")
        ball((-s * 0.34, 0.1, 2.7), 0.12, BRASS, 2)                                                                  # handle knob at the hip
        block((-s * 0.3, 0.1, 2.55), (0.24, 0.16, 0.08), BRASS, name="handle grip")
    ball((0, 0.05, 2.0), 0.2, BRASS, 2)                                                                               # the big rivet
    torus((0, 0.05, 2.0), 0.24, 0.03, IRON_D, normal=(0, 1, 0), n=12)
    P("Body")
    block((0, 0.0, 2.6), (0.9, 0.6, 0.75), OBS, taper=0.85, name="ingot")                                             # clamped ingot torso
    for z in (2.35, 2.85):
        block((0, 0.0, z), (0.98, 0.66, 0.08), IRON, name="clamp")
    block((0, -0.33, 2.6), (0.5, 0.04, 0.4), SLAG, taper=0.8, name="hot face")                                       # one hot face (small)
    for k in range(5):
        crystal((-0.4 + 0.2 * k, 0.0, 3.0), (0, 0, 1), 0.2 + 0.08 * (k % 2), 0.06, OBS_L, sides=4)
    P("Head")
    block((0, -0.02, 3.5), (0.75, 0.4, 0.22), IRON_L, taper=0.75, name="anvil face")                                  # anvil head
    block((0, -0.02, 3.3), (0.38, 0.3, 0.2), IRON, taper=1.2, name="anvil waist")
    block((0, -0.02, 3.68), (0.35, 0.26, 0.14), IRON_L, name="anvil top")
    tube([(0.35, -0.02, 3.52), (0.62, -0.02, 3.5), (0.85, -0.02, 3.42)], [0.07, 0.055, 0.03], IRON_L, n=6)            # the horn
    for s in (-1, 1):
        eye((s * 0.1, -0.22, 3.5), 0.055, EYE_FIRE, (s * 0.2, -1, 0), glow=True, slant=0.3)
    P("ArmL")                                                                                                         # sledge-hammer arm
    a = [(-0.5, 0.0, 2.9), (-0.9, -0.1, 2.5), (-0.95, -0.35, 2.0)]
    tube(a, [0.1, 0.09, 0.08], IRON, n=6)
    tube([(-0.95, -0.35, 1.2), (-0.95, -0.35, 2.0), (-0.95, -0.35, 2.4)], [0.05, 0.05, 0.05], WOOD_B, n=5)
    block((-0.95, -0.35, 1.0), (0.4, 0.5, 0.55), IRON_D, taper=0.9, name="hammer")
    block((-0.95, -0.35, 1.28), (0.44, 0.54, 0.06), BRASS, name="hammer band")
    P("ArmR")                                                                                                         # tong-claw arm
    a = [(0.5, 0.0, 2.9), (0.9, -0.1, 2.5), (0.95, -0.4, 2.1)]
    tube(a, [0.1, 0.09, 0.08], IRON, n=6)
    for s in (-1, 1):
        tube([(0.95, -0.4, 2.1), (0.95 + s * 0.12, -0.55, 1.8), (0.95 + s * 0.04, -0.7, 1.55)], [0.05, 0.045, 0.03], IRON_L, n=5)
    ball((0.95, -0.4, 2.1), 0.1, BRASS, 2)


# ------------------------------------------------------------------ 6 Flame Wraith -> SMELTER SAINT : floating robed figure, crucible for a head dripping slag, a chalice and a ring of floating nails (ranged)
def smelter_saint():
    P("Robe")
    tube([(0, 0.0, 0.7), (0, 0.0, 1.5), (0, 0.0, 2.25)], [(0.5, 0.42), (0.38, 0.32), (0.26, 0.22)], CREAM, n=12)
    for i in range(12):
        t = TAU * i / 12
        blade((math.cos(t) * 0.5, math.sin(t) * 0.42, 0.75), (math.cos(t) * 0.1, math.sin(t) * 0.1, -1), (-math.sin(t), math.cos(t), 0),
              0.55 - 0.12 * (i % 3), 0.2, ORANGE_C if i % 2 else CREAM, th=0.012)                                     # ragged hem
    torus((0, 0.0, 1.55), 0.37, 0.05, BRASS, normal=(0, 0, 1), n=16)
    block((0, -0.3, 1.9), (0.2, 0.03, 0.9), RED_C, taper=0.8, name="stole")
    for s in (-1, 1):
        ball((s * 0.38, 0.0, 2.2), (0.2, 0.2, 0.16), BRASS, 2)
    P("Head")
    lathe([(0.0, 0.0), (0.26, 0.0), (0.33, 0.12), (0.34, 0.3), (0.3, 0.38)], IRON_L, c=(0, -0.02, 2.3), n=14)         # CRUCIBLE head
    torus((0, -0.02, 2.68), 0.31, 0.035, IRON_D, normal=(0, 0, 1), n=16)
    ball((0, -0.02, 2.66), (0.28, 0.28, 0.06), SLAG, 2)                                                               # slag in the pot (small)
    block((0, -0.3, 2.5), (0.3, 0.03, 0.05), INK, name="visor")
    for s in (-1, 1):
        eye((s * 0.08, -0.315, 2.5), 0.042, EYE_FIRE, (s * 0.2, -1, 0), glow=True)
    for k in range(3):
        crystal((0.1 * k - 0.1, -0.33, 2.66), (0, -0.3, -1), 0.3 + 0.08 * k, 0.03, COPPER, sides=4)                  # drips running down the pot
    P("ArmL")
    a = [(-0.4, 0.0, 2.1), (-0.65, -0.15, 1.75), (-0.55, -0.4, 1.55)]
    tube(a, [0.07, 0.06, 0.055], CREAM, n=5)
    ball(a[-1], 0.07, BRASS, 2)
    P("ArmR")                                                                                                         # holds a chalice of slag out in front
    a = [(0.4, 0.0, 2.1), (0.7, -0.15, 1.8), (0.62, -0.5, 1.7)]
    tube(a, [0.07, 0.06, 0.055], CREAM, n=5)
    lathe([(0.0, 0.0), (0.12, 0.03), (0.2, 0.2), (0.22, 0.28)], BRASS, c=(0.62, -0.5, 1.74), n=12)
    tube([(0.62, -0.5, 1.6), (0.62, -0.5, 1.74)], [0.03, 0.03], BRASS, n=5)
    ball((0.62, -0.5, 2.03), (0.19, 0.19, 0.04), SLAG, 2)
    P("Halo")                                                                                                         # ring of floating nails behind the head
    for k in range(9):
        t = TAU * k / 9
        crystal((math.cos(t) * 0.7, 0.35, 2.5 + math.sin(t) * 0.7), (math.cos(t), 0, math.sin(t)), 0.34, 0.035, IRON_L, sides=4)
    torus((0, 0.35, 2.5), 0.62, 0.02, BRASS, normal=(0, 1, 0), n=24)


LINE = [
    (kilnback, "Kilnback", -4.3, 0.0, -10, "KILNBACK  /  WALKING KILN", "Lv61-65  Ashen Tunnels"),
    (sparkwright, "Sparkwright", 0.1, 0.0, 0, "SPARKWRIGHT  /  BELLOWS TINKER", "Lv61-65  Ashen Tunnels"),
    (ladle_knight, "LadleKnight", 4.6, 0.0, 28, "LADLE KNIGHT  /  SLAG LADLE", "Lv66-70  Lava Rivers"),
    (furnace_lantern, "FurnaceLantern", -4.3, 7.4, -12, "FURNACE LANTERN  /  CAGED HEART", "Lv66-70  Lava Rivers"),
    (tongwalker, "Tongwalker", 0.1, 7.4, 0, "TONGWALKER  /  FORGE TONGS", "Lv71-75  Obsidian Forge"),
    (smelter_saint, "SmelterSaint", 4.8, 7.6, -22, "SMELTER SAINT  /  CRUCIBLE", "Lv71-75  Obsidian Forge"),
]

SCALE = {"Sparkwright": 1.35}
for fn, name, x, y, yaw, lab, sub in LINE:
    root = start(name, x, y, yaw)
    fn()
    if name in SCALE:
        for o in root.children:
            if o.type == "MESH":
                o.data.transform(Matrix.Scale(SCALE[name], 4))
CUR["root"] = None

# ------------------------------------------------------------------ stage, labels, lights, camera (same as F4)
_stage = _f4[_f4.index('OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v2")'):]
_stage = (_stage.replace('"Floor4Rework", "v2"', '"Floor5Rework", "v1"').replace("F4R_World", "F5R_World").replace("F4Rework built", "F5Rework built")
          .replace("(0.22, 0.27, 0.36)", "(0.30, 0.26, 0.26)").replace("(0.40, 0.46, 0.57)", "(0.52, 0.46, 0.44)")
          .replace("(0.85, 0.95, 1.0)", "(1.0, 0.93, 0.80)").replace("(0.75, 0.85, 0.95)", "(0.95, 0.85, 0.75)")
          .replace("(0.16, 0.20, 0.30, 1)", "(0.26, 0.22, 0.24, 1)")
          .replace("(0.95, 0.97, 1.0)", "(1.0, 0.94, 0.86)").replace("(0.75, 0.85, 1.0)", "(1.0, 0.82, 0.66)").replace("(0.7, 0.8, 1.0)", "(1.0, 0.78, 0.6)"))
exec(_stage)
