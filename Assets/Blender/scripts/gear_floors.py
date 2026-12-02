"""
Aetherspire Online - EQUIPMENT FOR ALL 7 FLOORS (user 2026-12-02): 3 sets per floor (STR / DEX / INT) = 21 sets,
not counting boss / craft sets. Power and "coolness" climb with the floor (skill gear-design-standard):

  Floor (Lv)               tier      pauldrons            cape / tails          glow          extras
  1 Verdant Glade  1-15    Novice    none / 1 small       none                  1 thin line   -
  2 Mistfen Marsh 16-30    Adept     1 layer              short                 2 lines       -
  3 Sunscar Dunes 31-45    Veteran   2 layers             long sashes           several       emblem
  4 Frostveil     46-60    Elite     3 layers             knee                  strong        ice crystals
  5 Cinder Depths 61-75    Champion  3 + spikes           long / tattered       glow cracks   horns
  6 Stormreach    76-90    Hero      wing-shaped          to the ground         lightning     wing blades
  7 Aether Sanctum 91-100  Legend    grand                grand cape            full aether   halo + orbiting crystals

8 earlier designs are reused (their geometry from gear_t1.py, palettes re-themed per floor): F2 DEX = D1,
F4 = S2 / D3 / I1, F5 STR = S3, F5 INT = I3, F6 STR = S1 shape, F6 DEX = D2 shape, F6 INT = I2. 13 sets are new
(builders below, driven by a power level L = 1..7). Crimson Vanguard (S1 palette) is kept for a future boss / craft set.

Everything is fitted on the REAL game character (gear_t1.py kit: outfit_gen SIZES/REST + real R15 meshes).
Scenes: Gear_F1 ... Gear_F7 (one floor each) and GearFloors (all 21: one row per floor, Floor 1 on top).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/gear_floors.py", encoding="utf-8").read())
"""
import os, math, bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
KIT = os.path.join(REPO, "Assets", "Blender", "scripts", "gear_t1.py")

# ---------------------------------------------------------------- the 21 sets
# code: (floor, stat, name, geometry source, palette, level, extra flags)
#   geometry source "new" = built here; "S2" etc = gear_t1 design reused
FLOOR_NAMES = {1: "Verdant Glade  Lv 1-15", 2: "Mistfen Marsh  Lv 16-30", 3: "Sunscar Dunes  Lv 31-45",
               4: "Frostveil Peaks  Lv 46-60", 5: "Cinder Depths  Lv 61-75", 6: "Stormreach Ruins  Lv 76-90",
               7: "Aether Sanctum  Lv 91-100"}
PAL = lambda m, d, t, g, k, c: dict(m=m, d=d, t=t, g=g, k=k, cape=c)
SETS21 = {
    "F1S": (1, "STR", "Sprout Guard", "new", PAL((0.36, 0.48, 0.3), (0.16, 0.2, 0.14), (0.62, 0.52, 0.36), (0.6, 1.0, 0.5),
                                              (0.55, 0.56, 0.58), (0.36, 0.48, 0.3))),
    "F1D": (1, "DEX", "Glade Runner", "new", PAL((0.3, 0.52, 0.36), (0.14, 0.18, 0.15), (0.88, 0.86, 0.78), (0.6, 1.0, 0.5),
                                              (0.6, 0.48, 0.32), (0.4, 0.62, 0.36))),
    "F1I": (1, "INT", "Leafbound Apprentice", "new", PAL((0.86, 0.84, 0.74), (0.16, 0.2, 0.15), (0.42, 0.62, 0.36),
                                                      (0.6, 1.0, 0.55), (0.72, 0.62, 0.38), (0.42, 0.6, 0.36))),
    "F2S": (2, "STR", "Bogplate Warden", "new", PAL((0.3, 0.42, 0.42), (0.1, 0.13, 0.14), (0.6, 0.46, 0.3), (0.35, 1.0, 0.85),
                                                 (0.5, 0.56, 0.56), (0.24, 0.36, 0.36))),
    "F2D": (2, "DEX", "Shadow Strider", "D1", None),
    "F2I": (2, "INT", "Mistweaver", "new", PAL((0.36, 0.3, 0.5), (0.1, 0.09, 0.14), (0.55, 0.78, 0.76), (0.7, 0.6, 1.0),
                                            (0.6, 0.62, 0.7), (0.26, 0.42, 0.44))),
    "F3S": (3, "STR", "Sunforged Sentinel", "new", PAL((0.8, 0.62, 0.36), (0.36, 0.2, 0.12), (0.95, 0.78, 0.34),
                                                    (1.0, 0.75, 0.3), (0.86, 0.7, 0.4), (0.7, 0.3, 0.18))),
    "F3D": (3, "DEX", "Dune Stalker", "new", PAL((0.78, 0.66, 0.48), (0.3, 0.2, 0.14), (0.64, 0.3, 0.2), (1.0, 0.7, 0.3),
                                              (0.86, 0.72, 0.42), (0.7, 0.36, 0.22))),
    "F3I": (3, "INT", "Mirage Seer", "new", PAL((0.9, 0.82, 0.64), (0.2, 0.32, 0.36), (0.95, 0.76, 0.32), (0.4, 0.95, 0.9),
                                             (0.3, 0.62, 0.66), (0.24, 0.55, 0.6))),
    "F4S": (4, "STR", "Frost Bastion", "S2", None),
    "F4D": (4, "DEX", "Rime Duelist", "D3", PAL((0.62, 0.76, 0.9), (0.08, 0.12, 0.2), (0.86, 0.9, 0.96), (0.5, 0.9, 1.0),
                                              (0.9, 0.93, 0.97), (0.48, 0.66, 0.86))),
    "F4I": (4, "INT", "Glacier Scholar", "I1", None),
    "F5S": (5, "STR", "Obsidian Berserker", "S3", None),
    "F5D": (5, "DEX", "Ashrunner", "new", PAL((0.12, 0.1, 0.1), (0.05, 0.04, 0.04), (0.36, 0.2, 0.14), (1.0, 0.45, 0.1),
                                          (0.45, 0.4, 0.38), (0.14, 0.1, 0.1))),
    "F5I": (5, "INT", "Ember Sage", "I3", None),
    "F6S": (6, "STR", "Tempest Vanguard", "S1", PAL((0.3, 0.32, 0.38), (0.08, 0.08, 0.12), (0.5, 0.35, 0.85), (0.45, 0.85, 1.0),
                                                   (0.75, 0.8, 0.88), (0.22, 0.2, 0.42))),
    "F6D": (6, "DEX", "Gale Ranger", "D2", PAL((0.82, 0.85, 0.9), (0.1, 0.1, 0.14), (0.4, 0.7, 0.95), (0.5, 0.9, 1.0),
                                             (0.75, 0.6, 0.95), (0.5, 0.62, 0.86))),
    "F6I": (6, "INT", "Starlight Oracle", "I2", None),
    "F7S": (7, "STR", "Aether Paladin", "new", PAL((0.95, 0.95, 0.98), (0.12, 0.12, 0.16), (0.95, 0.78, 0.35),
                                                (0.4, 0.92, 1.0), (0.9, 0.78, 0.45), (0.96, 0.96, 0.99))),
    "F7D": (7, "DEX", "Spirewalker", "new", PAL((0.94, 0.95, 0.98), (0.06, 0.06, 0.09), (0.9, 0.76, 0.36), (0.4, 0.92, 1.0),
                                             (0.86, 0.88, 0.94), (0.4, 0.92, 1.0))),
    "F7I": (7, "INT", "Sovereign Archon", "new", PAL((0.96, 0.96, 0.99), (0.1, 0.1, 0.16), (0.95, 0.78, 0.35),
                                                  (0.4, 0.92, 1.0), (0.3, 0.5, 0.95), (0.25, 0.42, 0.9))),
}


def build_scene(scene_name, codes, rows):
    """codes laid out in `rows` (list of lists of codes); one exec of the kit per scene"""
    NS = {"GT1_SCENE": scene_name, "GT1_NO_RUN": True}
    exec(open(KIT, encoding="utf-8").read(), NS)
    G, both, prism, tube, gem, panel, arc_plate, ring_band, rbox = (NS[k] for k in (
        "G", "both", "prism", "tube", "gem", "panel", "arc_plate", "ring_band", "rbox"))
    ARM_X, LEG_X, HAND_Y, HEAD = NS["ARM_X"], NS["LEG_X"], NS["HAND_Y"], NS["HEAD"]
    hy = HEAD[1]
    # register palettes for every set of this scene (reused designs without a palette keep the gear_t1 one)
    for code in codes:
        fl, stat, name, src, pal = SETS21[code]
        base = dict(NS["SETS"][src]) if src != "new" else {}
        base.update(dict(stat=stat, name=name))
        if pal:
            base.update(pal)
        NS["SETS"][code] = base

    # ============================================================ new builders (power level L)
    def halo(g, y=2.55, r=0.62, key="g"):
        g.add(ring_band((0, y, 0.28), r, 0.035, 18, axis="y"), key)

    def orbit_crystals(g, n=3, y=0.9, r=1.25, key="g"):
        for k in range(n):
            a = math.radians(30 + k * 360 / n)
            g.add(gem((math.cos(a) * r, y + 0.25 * math.sin(a * 2), math.sin(a) * r + 0.2), 0.13, 0.3, nrm=(0, 1, 0)), key)

    def STR_new(code, L, piece):
        g = G()
        if piece == "Helmet":
            if L == 1:     # headband with a small leaf gem + knot tails
                NS["sq_band"](hy + 0.25, 0.65, 0.65, 0.14, 0.06, "t", g)
                g.add(gem((0, hy + 0.26, -0.7), 0.06, 0.05), "g")
                both(g, panel((0.08, hy + 0.25, 0.66), (0.18, hy + 0.25, 0.64), (0.2, hy - 0.35, 0.82), (0.32, hy - 0.4, 0.78),
                              0.03, 3, 1, wave=0.03), "t")
            elif L == 2:   # open half helm with cheek plates
                g.add(rbox((1.34, 0.55, 1.34), (0, hy + 0.42, 0), 0.14, 2), "m")
                both(g, prism([(0.66, hy + 0.2, -0.55), (0.7, hy - 0.35, -0.5), (0.68, hy - 0.4, 0.2), (0.66, hy + 0.2, 0.3)],
                              (1, 0, 0), 0.06), "k")
                g.add(tube([(-0.6, hy + 0.2, -0.7), (0.6, hy + 0.2, -0.7)], 0.025, 4), "g")
            elif L == 3:   # open helm with a sun-disc crest
                g.add(rbox((1.36, 0.6, 1.36), (0, hy + 0.42, 0), 0.16, 3), "m")
                pts = [(math.cos(math.radians(a)) * (0.42 if (a // 30) % 2 == 0 else 0.3), hy + 0.95 + math.sin(math.radians(a)) *
                        (0.42 if (a // 30) % 2 == 0 else 0.3), -0.5) for a in range(0, 360, 30)]
                g.add(prism(pts, (0, 0, -1), 0.06), "t")
                g.add(gem((0, hy + 0.95, -0.55), 0.13, 0.1), "g")
                both(g, prism([(0.66, hy + 0.2, -0.55), (0.7, hy - 0.4, -0.45), (0.68, hy - 0.45, 0.25), (0.66, hy + 0.2, 0.3)],
                              (1, 0, 0), 0.06), "t")
            else:          # L7 grand winged helm + halo
                g.add(rbox((1.38, 1.34, 1.38), (0, hy + 0.06, 0), 0.18, 3), "m")
                g.add(prism([(-0.6, hy - 0.3, -0.73), (0.6, hy - 0.3, -0.73), (0.5, hy + 0.15, -0.76), (0, hy + 0.26, -0.8),
                             (-0.5, hy + 0.15, -0.76)], (0, 0, -1), 0.06), "d")
                g.add(tube([(-0.42, hy, -0.82), (0, hy - 0.04, -0.84), (0.42, hy, -0.82)], 0.03, 4), "g")
                for i, (dy, ln) in enumerate(((0.1, 1.0), (-0.15, 0.75), (-0.38, 0.5))):
                    both(g, prism([(0.68, hy + dy, -0.3), (0.68 + ln * 0.35, hy + dy + ln * 0.8, 0.1 + i * 0.1),
                                   (0.68 + ln * 0.6, hy + dy + ln * 1.05, 0.55 + i * 0.1), (0.7, hy + dy + 0.15, 0.3)],
                                  (1, 0, 0), 0.05), "t" if i == 0 else "m")
                halo(g)
        elif piece == "Armor":
            if L == 1:     # quilted padded jacket, one small shoulder plate
                g.add(rbox((1.54, 1.46, 0.98), (0, 0.18, 0), 0.12, 2), "m")
                for y in (0.55, 0.2, -0.15):
                    g.add(rbox((1.56, 0.04, 1.0), (0, y, 0), 0.015, 1), "d")
                both(g, rbox((0.8, 1.08, 0.93), (ARM_X, 0.33, 0), 0.07, 2), "m")
                g.add(rbox((1.56, 0.16, 1.0), (0, -0.56, 0), 0.05, 2), "t")
                g.add(NS["arc_plate"]((ARM_X - 0.05, 0.78, 0), 0.48, 100, 0, 0.9, 0.06, seg=6, depth_end=0.8), "k")
                g.add(tube([(0.5, 0.86, -0.52), (0.5, -0.45, -0.53)], 0.016, 4), "g")
            else:
                g.add(rbox((1.6, 1.02, 1.04), (0, 0.42, 0), 0.14, 3), "m")
                g.add(rbox((1.48, 0.5, 0.98), (0, -0.25, 0), 0.08, 2), "d")
                g.add(rbox((1.54, 0.18, 1.02), (0, -0.6, 0), 0.05, 2), "t")
                both(g, rbox((0.82, 0.62, 0.95), (ARM_X, 0.2, 0), 0.08, 2), "d")
                layers = {2: 1, 3: 2, 7: 3}[L]
                for i in range(layers):
                    r = 0.5 + i * 0.1 + (0.08 if L == 7 else 0)
                    both(g, arc_plate((ARM_X - 0.05, 0.78 - i * 0.14, 0), r, 115 - i * 12, -25 - i * 10, 1.12 - i * 0.06, 0.07,
                                      seg=8, depth_end=0.45 if L == 7 else 0.7), "m" if i % 2 == 0 else "t")
                if L >= 3:     # chest emblem + core
                    g.add(prism([(-0.4, 0.86, -0.56), (0.4, 0.86, -0.56), (0.26, 0.3, -0.58), (0, 0.1, -0.6), (-0.26, 0.3, -0.58)],
                                (0, 0, -1), 0.05), "t")
                    g.add(gem((0, 0.45, -0.62), 0.12, 0.11), "g")
                if L == 2:     # short tabard front
                    g.add(panel((-0.38, -0.66, -0.56), (0.38, -0.66, -0.56), (-0.42, -1.5, -0.66), (0.42, -1.5, -0.66), 0.04, 4, 3,
                                wave=0.03), "c")
                    g.add(tube([(-0.4, -1.46, -0.7), (0.4, -1.46, -0.7)], 0.02, 4), "g")
                elif L == 3:   # faulds + short cape + sun sash
                    for x0, x1 in ((-0.72, -0.05), (0.05, 0.72)):
                        g.add(panel((x0, -0.66, -0.53), (x1, -0.66, -0.53), (x0 * 1.1, -1.25, -0.64), (x1 * 1.1, -1.25, -0.64), 0.05,
                                    2, 2), "m")
                    g.add(panel((-0.78, 0.9, 0.55), (0.78, 0.9, 0.55), (-1.05, -1.5, 0.9), (1.05, -1.5, 0.9), 0.04, 6, 5,
                                bulge=(0, 0, 0.1), wave=0.08), "c")
                else:          # L7 grand cape + gold hem + floating shield crystals
                    for x0, x1 in ((-0.72, -0.05), (0.05, 0.72)):
                        g.add(panel((x0, -0.66, -0.53), (x1, -0.66, -0.53), (x0 * 1.15, -1.45, -0.66), (x1 * 1.15, -1.45, -0.66),
                                    0.05, 2, 2), "m")
                    g.add(panel((-0.82, 0.92, 0.56), (0.82, 0.92, 0.56), (-1.55, -2.68, 1.25), (1.55, -2.68, 1.25), 0.04, 9, 7,
                                bulge=(0, 0, 0.15), wave=0.12), "c")
                    g.add(tube([(-1.55, -2.62, 1.28), (0, -2.66, 1.4), (1.55, -2.62, 1.28)], 0.035, 4), "t")
                    for x in (-1.9, 1.9):
                        g.add(prism([(x, 1.4, 0.2), (x + 0.2, 1.1, 0.2), (x, 0.4, 0.2), (x - 0.2, 1.1, 0.2)], (0, 0, -1), 0.06), "g")
                    # (ring round the neck removed - user 2026-12-02: "not pretty")
        elif piece == "Gloves":
            if L == 1:
                both(g, rbox((0.78, 0.55, 0.9), (ARM_X, -0.5, 0), 0.06, 2), "d")
                both(g, rbox((0.8, 0.06, 0.92), (ARM_X, -0.25, 0), 0.02, 1), "t")
            else:
                both(g, rbox((0.86, 1.08, 0.98), (ARM_X, -0.3, 0), 0.1, 2, taper=(0.92, 0.92)), "m")
                both(g, rbox((0.84, 0.36, 0.96), (ARM_X, -0.78, 0), 0.08, 2), "d")
                if L >= 3:
                    both(g, arc_plate((ARM_X, 0.12, 0), 0.5, 120, -30, 1.0, 0.06, seg=6, depth_end=0.5), "t")
                both(g, tube([(ARM_X, -0.05, -0.52), (ARM_X, -0.55, -0.52)], 0.02, 4), "g")
        elif piece == "Boots":
            top = {1: -2.0, 2: -1.55, 3: -1.4, 7: -1.3}[L]
            hgt = top + 2.45
            both(g, rbox((0.8, hgt, 0.94), (LEG_X, top - hgt / 2, 0), 0.08, 2), "d" if L > 1 else "t")
            both(g, rbox((0.82, 0.32, 1.1), (LEG_X, -2.54, -0.08), 0.08, 2), "d")
            if L >= 2:
                both(g, prism([(LEG_X - 0.3, -1.95, -0.52), (LEG_X + 0.3, -1.95, -0.52), (LEG_X + 0.32, -1.6, -0.54),
                               (LEG_X, -1.4 if L > 2 else -1.5, -0.6), (LEG_X - 0.32, -1.6, -0.54)], (0, 0, -1), 0.06), "m")
            if L == 7:
                both(g, prism([(LEG_X + 0.41, -2.45, 0.1), (LEG_X + 0.43, -2.0, 0.3), (LEG_X + 0.42, -1.75, 0.65)], (1, 0, 0), 0.04),
                     "t")
                both(g, tube([(LEG_X, -2.35, -0.55), (LEG_X, -1.7, -0.57)], 0.02, 4), "g")
        return g

    def DEX_new(code, L, piece):
        g = G()
        if piece == "Helmet":
            if L == 7:    # sleek visor half-helm + halo
                g.add(rbox((1.34, 0.6, 1.34), (0, hy + 0.42, 0), 0.16, 3), "m")
                g.add(prism([(-0.66, hy - 0.05, -0.6), (0.66, hy - 0.05, -0.6), (0.6, hy + 0.2, -0.72), (-0.6, hy + 0.2, -0.72)],
                            (0, 0, -1), 0.05), "g")
                both(g, prism([(0.67, hy + 0.3, 0.0), (0.68, hy + 0.85, 0.45), (0.68, hy + 0.35, 0.55)], (1, 0, 0), 0.04), "t")
                halo(g)
            else:         # hood (with a face wrap from L3)
                g.add(rbox((1.44, 0.14, 1.42), (0, hy + 0.67, 0.02), 0.06, 2), "m")
                g.add(rbox((1.44, 1.3, 0.14), (0, hy + 0.04, 0.68), 0.06, 2), "m")
                both(g, rbox((0.14, 1.3, 1.42), (0.71, hy + 0.04, 0.02), 0.06, 2), "m")
                g.add(rbox((1.44, 0.18, 0.16), (0, hy + 0.58, -0.66), 0.05, 2), "t")
                both(g, rbox((0.18, 1.2, 0.16), (0.63, hy - 0.04, -0.66), 0.05, 2), "t")
                if L >= 3:
                    g.add(prism([(-0.62, hy - 0.62, -0.7), (0.62, hy - 0.62, -0.7), (0.6, hy - 0.1, -0.74), (0, hy, -0.78),
                                 (-0.6, hy - 0.1, -0.74)], (0, 0, -1), 0.07), "c" if L == 3 else "d")
                if L >= 5:
                    g.add(tube([(-0.55, hy - 0.12, -0.79), (0, hy - 0.02, -0.82), (0.55, hy - 0.12, -0.79)], 0.02, 4), "g")
                    both(g, NS["tube"]([(0.55, hy + 0.75, 0.0), (0.75, hy + 1.05, 0.25), (0.8, hy + 1.2, 0.5)], [0.08, 0.05, 0.01], 5),
                         "k")
        elif piece == "Armor":
            g.add(rbox((1.52, 1.5 if L > 1 else 1.4, 0.96), (0, 0.17 if L > 1 else 0.22, 0), 0.1, 2), "m")
            both(g, rbox((0.8, 1.08, 0.93), (ARM_X, 0.33, 0), 0.07, 2), "m")
            g.add(rbox((1.56, 0.16, 1.0), (0, -0.55, 0), 0.05, 2), "d")
            if L == 1:    # short jacket: scarf + belt pouch
                NS["sq_band"](0.96, 0.66, 0.5, 0.2, 0.14, "c", g)
                g.add(rbox((0.3, 0.26, 0.2), (0.45, -0.66, -0.55), 0.05, 2), "t")
                g.add(tube([(-0.72, 0.6, -0.5), (-0.72, -0.4, -0.5)], 0.014, 4), "g")
            else:
                both(g, prism([(0.06, 0.88, -0.5), (0.5, 0.86, -0.5), (0.3, 0.2, -0.52), (0.06, -0.3, -0.52)], (0, 0, -1), 0.04), "t")
                # (crossing chest straps removed from every set - user 2026-12-02)
                g.add(arc_plate((ARM_X - 0.05, 0.76, 0), 0.47, 105, 0, 0.9, 0.05, seg=6, depth_end=0.6), "k")
                both(g, tube([(0.74, 0.8, -0.48), (0.74, 0.0, -0.5), (0.7, -0.5, -0.5)], 0.018, 4), "g")
                if L == 3:    # long sash tails from the hip
                    for x, ln in ((0.55, -2.1), (0.72, -1.8)):
                        g.add(panel((x - 0.12, -0.6, -0.4), (x + 0.12, -0.6, -0.3), (x - 0.05, ln, -0.2), (x + 0.2, ln + 0.05, 0.0),
                                    0.03, 6, 1, wave=0.08), "c")
                elif L == 5:  # tattered coat tails with ember edge
                    both(g, panel((0.06, -0.6, 0.5), (0.76, -0.6, 0.5), (0.2, -2.3, 0.75), (1.05, -2.1, 0.7), 0.04, 6, 4,
                                  wave=0.06, jag=0.3), "c")
                    both(g, tube([(0.2, -2.25, 0.77), (1.05, -2.05, 0.72)], 0.02, 4), "g")
                    both(g, tube([(1.2, 1.05, 0.0), (1.42, 1.35, 0.05), (1.5, 1.5, 0.1)], [0.08, 0.05, 0.01], 5), "k")
                else:         # L7 light-wing coat tails + halo
                    both(g, panel((0.06, -0.6, 0.5), (0.76, -0.6, 0.5), (0.25, -2.5, 0.85), (1.25, -2.2, 0.8), 0.04, 7, 4,
                                  wave=0.05, flare=0.15), "m")
                    for i in range(3):
                        both(g, prism([(0.3 + i * 0.25, 0.7, 0.55), (0.9 + i * 0.35, 1.6 - i * 0.3, 0.75 + i * 0.1),
                                       (0.75 + i * 0.35, 0.6 - i * 0.2, 0.65)], (0, 0, 1), 0.03), "c")
                    # (chest ring removed - user 2026-12-02: "not pretty")
        elif piece == "Gloves":
            both(g, rbox((0.78 if L == 1 else 0.8, 0.8 if L > 1 else 0.55, 0.92), (ARM_X, -0.35 if L > 1 else -0.5, 0), 0.08, 2), "m")
            both(g, rbox((0.78, 0.32, 0.9), (ARM_X, -0.78, 0), 0.06, 2), "d")
            if L >= 3:
                for y in (-0.15, -0.5):
                    both(g, rbox((0.84, 0.06, 0.96), (ARM_X, y, 0), 0.02, 1), "t")
            if L >= 5:
                both(g, tube([(ARM_X + 0.25, -0.05, -0.48), (ARM_X + 0.25, -0.65, -0.48)], 0.018, 4), "g")
            if L == 7:
                both(g, prism([(ARM_X + 0.42, -0.1, 0.0), (ARM_X + 0.44, 0.3, 0.35), (ARM_X + 0.43, -0.6, 0.2)], (1, 0, 0), 0.04),
                     "t")
        elif piece == "Boots":
            top = {1: -2.0, 3: -1.45, 5: -1.42, 7: -1.38}[L]
            hgt = top + 2.45
            both(g, rbox((0.8, hgt, 0.94), (LEG_X, top - hgt / 2, 0), 0.08, 2), "m")
            both(g, rbox((0.82, 0.32, 1.1), (LEG_X, -2.54, -0.08), 0.08, 2), "d")
            if L >= 3:
                for y in (-1.8, -2.15):
                    both(g, rbox((0.84, 0.06, 0.98), (LEG_X, y, 0), 0.02, 1), "t")
            if L >= 5:
                both(g, tube([(LEG_X + 0.4, -1.5, 0.0), (LEG_X + 0.41, -2.4, -0.05)], 0.016, 4), "g")
            if L == 7:
                both(g, prism([(LEG_X + 0.41, -2.4, 0.1), (LEG_X + 0.43, -1.95, 0.35), (LEG_X + 0.42, -1.7, 0.7)], (1, 0, 0), 0.04),
                     "t")
        return g

    def INT_new(code, L, piece):
        g = G()
        if piece == "Helmet":
            if L == 1:     # circlet with a small crystal
                NS["sq_band"](hy + 0.3, 0.65, 0.65, 0.07, 0.04, "t", g)
                g.add(gem((0, hy + 0.32, -0.7), 0.07, 0.08), "g")
            elif L == 7:   # crown + halo
                NS["sq_band"](hy + 0.42, 0.66, 0.66, 0.16, 0.06, "t", g)
                for k in range(5):     # crown points along the FRONT face, tallest in the middle
                    x = (k - 2) * 0.28
                    g.add(prism([(x - 0.11, hy + 0.48, -0.7), (x + 0.11, hy + 0.48, -0.7), (x, hy + 0.9 - abs(k - 2) * 0.13, -0.7)],
                                (0, 0, -1), 0.05), "t")
                for sx in (-1, 1):     # side points
                    g.add(prism([(sx * 0.7, hy + 0.48, -0.3), (sx * 0.7, hy + 0.48, 0.1), (sx * 0.7, hy + 0.72, -0.1)], (sx, 0, 0), 0.05), "t")
                g.add(gem((0, hy + 0.5, -0.72), 0.12, 0.12), "g")
                halo(g, y=hy + 1.15, r=0.75)
            else:          # hood (L2 with a veil, L3 with a floating sun crystal)
                g.add(rbox((1.44, 0.14, 1.42), (0, hy + 0.67, 0.02), 0.06, 2), "m")
                g.add(rbox((1.44, 1.3, 0.14), (0, hy + 0.04, 0.68), 0.06, 2), "m")
                both(g, rbox((0.14, 1.3, 1.42), (0.71, hy + 0.04, 0.02), 0.06, 2), "m")
                g.add(rbox((1.44, 0.18, 0.16), (0, hy + 0.58, -0.66), 0.05, 2), "t")
                both(g, rbox((0.18, 1.2, 0.16), (0.63, hy - 0.04, -0.66), 0.05, 2), "t")
                g.add(tube([(0, hy + 0.7, 0.5), (0, hy + 0.5, 0.95), (0, hy, 1.2), (0, hy - 0.5, 1.25)], [0.3, 0.24, 0.13, 0.02], 8),
                      "m")
                if L == 2:
                    g.add(panel((-0.55, hy - 0.25, -0.76), (0.55, hy - 0.25, -0.76), (-0.62, hy - 0.95, -0.85),
                                (0.62, hy - 0.95, -0.85), 0.02, 3, 3, wave=0.03), "c")
                else:
                    g.add(gem((0, hy + 1.1, -0.2), 0.14, 0.24, nrm=(0, 1, 0)), "g")
        elif piece == "Armor":
            length = {1: -1.7, 2: -2.3, 3: -2.45, 7: -2.68}[L]
            g.add(rbox((1.52, 1.5, 0.96), (0, 0.17, 0), 0.1, 2), "m")
            both(g, rbox((0.8, 1.08, 0.93), (ARM_X, 0.33, 0), 0.07, 2), "m")
            if L >= 2:
                both(g, rbox((0.84, 0.62, 0.98), (ARM_X, -0.12, 0), 0.06, 2, taper=(1.1 + L * 0.03, 1.1)), "m")
                both(g, rbox((0.96 + L * 0.02, 0.08, 1.1), (ARM_X, -0.43, 0), 0.03, 1), "t")
            g.add(prism([(-0.36, 0.86, -0.5), (0.36, 0.86, -0.5), (0.2, -0.6, -0.52), (-0.2, -0.6, -0.52)], (0, 0, -1), 0.03), "d")
            g.add(rbox((1.56, 0.16, 1.0), (0, -0.56, 0), 0.05, 2), "t")
            both(g, panel((0.18, -0.64, -0.52), (0.76, -0.64, -0.5), (0.3, length, -0.7 - L * 0.02), (1.0 + L * 0.03, length, -0.6),
                          0.04, 6, 3, wave=0.04, flare=0.05 * L), "m")
            g.add(panel((-0.76, -0.64, 0.52), (0.76, -0.64, 0.52), (-1.0 - L * 0.04, length - 0.05, 0.8), (1.0 + L * 0.04, length - 0.05, 0.8),
                        0.04, 6, 5, wave=0.05), "m")
            # side panels start BELOW the hanging hands (hand bottom y -0.90): higher they cut through the hands
            both(g, panel((0.74, -0.98, -0.4), (0.74, -0.98, 0.4), (1.0 + L * 0.03, length, -0.5), (1.0 + L * 0.03, length, 0.75), 0.04, 6, 3,
                          wave=0.04), "c")
            both(g, tube([(0.18, -0.64, -0.55), (0.3, length, -0.74 - L * 0.02), (1.0 + L * 0.03, length, -0.63)], 0.025, 4), "t")
            g.add(gem((0, -0.56, -0.56), 0.08 + L * 0.008, 0.08), "g")
            if L == 1:
                g.add(rbox((0.9, 0.22, 0.7), (0, 0.98, 0), 0.08, 2), "c")
            else:
                for i in range(1 if L < 7 else 2):
                    both(g, arc_plate((ARM_X - 0.15, 0.8, 0), 0.55 + i * 0.12, 110 - i * 12, -40 - i * 12, 1.15, 0.06, seg=8,
                                      depth_end=0.7), "c" if i == 0 else "m")
                collar_h = {2: 1.25, 3: 1.45, 7: 1.75}[L]
                both(g, prism([(0.3, 0.9, -0.42), (0.62, 0.92, -0.3), (0.7 + (L == 7) * 0.15, collar_h, 0.05),
                               (0.5, collar_h - 0.1, 0.4), (0.3, 1.0, 0.45)], (1, 0, 0.3), 0.05), "c")
                g.add(gem((0, 0.55, -0.56), 0.1 + L * 0.01, 0.12), "g")
            if L == 7:
                g.add(panel((-0.8, 0.92, 0.6), (0.8, 0.92, 0.6), (-1.6, -2.68, 1.35), (1.6, -2.68, 1.35), 0.04, 9, 7,
                            bulge=(0, 0, 0.15), wave=0.12), "c")
                g.add(tube([(-1.6, -2.62, 1.38), (0, -2.66, 1.5), (1.6, -2.62, 1.38)], 0.035, 4), "t")
                orbit_crystals(g, 3, 0.9, 1.35)
        elif piece == "Gloves":
            both(g, rbox((0.8, 1.0 if L > 1 else 0.6, 0.92), (ARM_X, -0.4 if L > 1 else -0.55, 0), 0.08, 2), "m" if L > 1 else "d")
            both(g, rbox((0.78, 0.32, 0.9), (ARM_X, -0.78, 0), 0.06, 2), "d")
            both(g, rbox((0.86, 0.1, 0.98), (ARM_X, 0.08 if L > 1 else -0.25, 0), 0.03, 2), "t")
            if L >= 2:
                both(g, gem((ARM_X, -0.35, -0.49), 0.05 + L * 0.006, 0.07), "g")
        elif piece == "Boots":
            top = {1: -1.95, 2: -1.6, 3: -1.5, 7: -1.45}[L]
            hgt = top + 2.45
            both(g, rbox((0.8, hgt, 0.94), (LEG_X, top - hgt / 2, 0), 0.08, 2), "m" if L > 1 else "d")
            both(g, rbox((0.82, 0.32, 1.1), (LEG_X, -2.54, -0.08), 0.08, 2), "d")
            both(g, rbox((0.86, 0.1, 1.0), (LEG_X, top, 0), 0.04, 2), "t")
            if L >= 3:
                both(g, gem((LEG_X, top - 0.18, -0.49), 0.06, 0.06), "g")
        return g

    def accessory(code, stat, L, piece):
        g = G()
        if piece == "Necklace":
            chain = [(math.cos(math.radians(a)) * 0.42, 0.95 + math.sin(math.radians(a)) * 0.5, -0.6) for a in range(200, 341, 20)]
            g.add(tube(chain, 0.012 + L * 0.002, 4), "k" if stat != "INT" else "t")
            g.add(gem((0, 0.4, -0.64), 0.035 + L * 0.008, 0.04 + L * 0.008, n=6, stretch=1.4), "g")
            if L >= 3:
                g.add(ring_band((0, 0.4, -0.63), 0.06 + L * 0.008, 0.012, 10, axis="z"), "t")
        return g

    NEW = {"STR": STR_new, "DEX": DEX_new, "INT": INT_new}
    LEVEL = {1: 1, 2: 2, 3: 3, 5: 5, 7: 7}

    def geo_any(code, piece):
        """the geometry (G: parts of (verts, faces, material key)) of one piece of one set, in HRP space"""
        fl, stat, name, src, pal = SETS21[code]
        P = NS["SETS"][code]
        if src != "new":
            if piece == "Ring":
                g = NS["ring"](src, NS["SETS"][src], False, Vector((ARM_X, HAND_Y - 0.05, 0.0)))
            else:
                g = NS["PIECE_FN"][piece](src, NS["SETS"][src])
        else:
            L = LEVEL[fl]
            if piece == "Necklace":
                g = accessory(code, stat, L, piece)
            elif piece == "Ring":
                g = NS["ring"](code, P, False, Vector((ARM_X, HAND_Y - 0.05, 0.0)))
            else:
                g = NEW[stat](code, L, piece)
        return g

    def wear_any(tag, code, piece, off):
        mats = NS["set_mats"](code)
        g = geo_any(code, piece)
        for j, (v, f, key) in enumerate(g.parts):
            NS["place_vf"](f"{tag}_{piece}_{j}", (v, f), mats[key], off)

    NS["geo_any"] = geo_any

    for r, row in enumerate(rows):
        for c, code in enumerate(row):
            fl, stat, name, src, pal = SETS21[code]
            off = (c * 4.8, 0, -r * 9.5)
            tag = code
            NS["mannequin"](tag, off)
            for piece in ("Helmet", "Armor", "Gloves", "Boots", "Necklace", "Ring"):
                wear_any(tag, code, piece, off)
            NS["flush"]()
            tx = bpy.data.curves.new(f"lbl_{code}", "FONT")
            tx.body = f"{stat}  {name}"
            tx.size = 0.3
            tx.align_x = "CENTER"
            to = bpy.data.objects.new(f"lbl_{code}", tx)
            NS["COLL"].objects.link(to)
            to.location = (off[0], 0, off[2] + 7.0)
            to.rotation_euler = (math.radians(90), 0, 0)
            to.data.materials.append(NS["mat"]("lbl_" + stat, {"STR": (1, 0.55, 0.45), "DEX": (0.55, 1, 0.65), "INT": (0.75, 0.7, 1)}[stat], glow=0.8))
        fl = SETS21[row[0]][0]
        hd = bpy.data.curves.new(f"hd_{fl}", "FONT")
        hd.body = f"FLOOR {fl}  {FLOOR_NAMES[fl]}"
        hd.size = 0.45
        hd.align_x = "RIGHT"
        ho = bpy.data.objects.new(f"hd_{fl}", hd)
        NS["COLL"].objects.link(ho)
        ho.location = (-3.2, 0, -r * 9.5 + 4.0)
        ho.rotation_euler = (math.radians(90), 0, 0)
        ho.data.materials.append(NS["mat"]("floorhd", (0.95, 0.85, 0.6), glow=0.8))
    return NS


ALL = [[f"F{f}S", f"F{f}D", f"F{f}I"] for f in range(1, 8)]
if globals().get("GF_NO_RUN"):
    pass
elif not globals().get("GF_ONLY_ALL"):
    for f in range(1, 8):
        build_scene(f"Gear_F{f}", ALL[f - 1], [ALL[f - 1]])
if not globals().get("GF_NO_RUN"):
    build_scene("GearFloors", [c for row in ALL for c in row], ALL)
    bpy.context.window.scene = bpy.data.scenes["GearFloors"]
    print("[GearFloors] 21 sets built")
