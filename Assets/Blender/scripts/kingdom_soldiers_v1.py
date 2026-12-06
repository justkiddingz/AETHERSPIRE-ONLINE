"""
Aetherspire Online - KINGDOM SOLDIER NPC props (user 2026-12-05: "ปั้นทหาร NPC ไว้ใช้เป็น prop, เกราะสีเงินเหมือนทหารของอาณาจักร,
แบบมีผ้าคลุม / ไม่มีผ้าคลุม, ปั้นมาอย่างละ 3 แบบให้เลือก").

  Soldier 1  GATE GUARD   - stands straight at attention, spear in the right hand (grounded), shield on the left arm, NO cape.
  Soldier 2  OFFICER      - hands on the hips (akimbo), sword sheathed on the LEFT hip, WITH a cape.
  Every soldier wears the same silver kingdom armour; 3 armour designs to choose from (the same design on both soldiers):
     A  Royal Guard      silver + royal blue + gold, closed great helm with a tall white plume, lion-crest shield
     B  Silver Vanguard  bright silver + white + teal, open-face winged helm (face visible), sleek layered pauldrons
     C  Crimson Sentinel dark steel + silver + crimson, T-visor helm with a fin crest, heavy ribbed cuirass, spiked pauldrons
Built on the REAL in-game character (town_npcs.py kit: gear_t1 primitives, R15 meshes, round head, class_idle_common rig + IK for the
posed arms). Modern Anime MMORPG look, NO glow (everything plain materials). Scene "Soldiers".

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/kingdom_soldiers_v1.py", encoding="utf-8").read())
"""
import os, math, re
import bpy

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
os.environ["AETHERSPIRE_REPO"] = REPO
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# fresh scene
_old = bpy.data.scenes.get("Soldiers")
if _old:
    for _o in list(_old.objects):
        bpy.data.objects.remove(_o, do_unlink=True)
    for _m in list(bpy.data.meshes):
        if _m.users == 0:
            bpy.data.meshes.remove(_m)

# animation rig (class_idle_common): IK for the posed arms
AN = {}
exec(open(os.path.join(SCR, "class_idle_common.py"), encoding="utf-8").read(), AN)
G_ = {"AN": AN, "NPC_MOVES": {}}
_src = open(os.path.join(SCR, "town_npcs.py"), encoding="utf-8").read()
_src = _src.split("# ================================================================ NPC 1: blacksmith")[0]
_src = _src.replace('r"C:\\Users\\admin\\Desktop\\AETHERSPIRE-ONLINE"', 'r"C:\\Users\\taego\\Desktop\\AETHERSPIRE ONLINE"')
_src = _src.replace('"GT1_SCENE": "TownNPC"', '"GT1_SCENE": "Soldiers"')
G_["__name__"] = "soldiers_ns"
exec(compile(_src, "town_npcs_prefix", "exec"), G_)
globals().update({k: v for k, v in G_.items() if not k.startswith("__")})
NPC_MOVES = G_["NPC_MOVES"]
from mathutils import Vector
warnings = AN["warnings"]


# ---------------------------------------------------------------- helpers
def LR(g, part, vf, key):
    """right-side piece (authored for +X) on Right<part>, mirrored copy on Left<part>"""
    g.at("Right" + part).add(vf, key)
    g.at("Left" + part).add(mirror_x(vf), key)


def TB(g, vf, key):
    """right piece + mirrored copy, both on the torso (pauldrons stay on the shoulders when the arms move)"""
    g.at("UpperTorso").add(vf, key)
    g.at("UpperTorso").add(mirror_x(vf), key)


def leaf(base, tip, wd, nrm, t=0.04):
    """pointed leaf plate from base to tip (closed prism), width wd, flat in the plane normal to nrm"""
    base, tip, nrm = Vector(base), Vector(tip), Vector(nrm).normalized()
    d = tip - base
    side = d.cross(nrm).normalized() * wd
    pts = [base, base + d * 0.3 + side, base + d * 0.72 + side * 0.55, tip, base + d * 0.72 - side * 0.55, base + d * 0.3 - side]
    return prism(pts, nrm, t)


def tree_emblem(g, c, k):
    """World Tree badge on a flat front face at c (z facing -Z)"""
    z = c.z
    g.add(rbox((0.1 * k, 0.5 * k, 0.06), V(c.x, c.y - 0.12 * k, z), 0.02), "t")
    for dx in (-1, 1):
        g.add(tube([V(c.x, c.y - 0.34 * k, z), V(c.x + dx * 0.16 * k, c.y - 0.42 * k, z), V(c.x + dx * 0.3 * k, c.y - 0.4 * k, z)], 0.025 * k, 4), "t")
    for (dx, dy, r) in ((0, 0.28, 0.2), (-0.2, 0.17, 0.15), (0.2, 0.17, 0.15), (-0.08, 0.4, 0.12), (0.1, 0.38, 0.12)):
        g.add(gem(V(c.x + dx * k, c.y + dy * k, z - 0.01), r * k, 0.05, (0, 0, -1), 6), "g")
    g.add(gem(V(c.x, c.y + 0.2 * k, z - 0.04), 0.06 * k, 0.04, (0, 0, -1), 6), "e")


def plate_pts(*pts):
    return [Vector(p) for p in pts]


PAL = {
    "A": dict(name="Royal Guard", m=(0.80, 0.82, 0.87), d=(0.42, 0.45, 0.53), t=(0.90, 0.72, 0.30), k=(0.62, 0.65, 0.72),
              c=(0.10, 0.22, 0.62), g=(0.97, 0.97, 1.0), e=(0.86, 0.68, 0.26)),
    "B": dict(name="Silver Vanguard", m=(0.90, 0.92, 0.95), d=(0.55, 0.60, 0.68), t=(0.30, 0.74, 0.76), k=(0.72, 0.76, 0.82),
              c=(0.93, 0.95, 0.97), g=(0.22, 0.62, 0.66), e=(0.30, 0.74, 0.76)),
    "F": dict(name="Verdant Glade Warden", m=(0.74, 0.78, 0.75), d=(0.22, 0.30, 0.27), t=(0.82, 0.68, 0.30), k=(0.50, 0.58, 0.53),
              c=(0.17, 0.40, 0.19), g=(0.38, 0.72, 0.30), e=(0.58, 0.42, 0.84)),
    "C": dict(name="Crimson Sentinel", m=(0.66, 0.68, 0.73), d=(0.26, 0.28, 0.34), t=(0.78, 0.60, 0.24), k=(0.46, 0.48, 0.55),
              c=(0.62, 0.10, 0.14), g=(0.62, 0.10, 0.14), e=(0.80, 0.62, 0.26)),
}


def mats(tag, var):
    p = PAL[var]
    return {
        "m": mat(tag + "_m", p["m"], metal=0.85, rough=0.30),
        "d": mat(tag + "_d", p["d"], metal=0.8, rough=0.38),
        "t": mat(tag + "_t", p["t"], metal=0.8, rough=0.28),
        "k": mat(tag + "_k", p["k"], metal=0.85, rough=0.34),
        "c": mat(tag + "_c", p["c"], rough=0.75),
        "g": mat(tag + "_g", p["g"], rough=0.7),
        "e": mat(tag + "_e", p["e"], metal=0.7, rough=0.3),
        "w": mat(tag + "_w", (0.36, 0.24, 0.15), rough=0.8),        # wood (spear shaft, grip)
        "l": mat(tag + "_l", (0.20, 0.13, 0.09), rough=0.8),        # leather (belt, straps, scabbard)
    }


# ---------------------------------------------------------------- helmets
def helmet(g, var):
    g.at("Head")
    hy = REST["Head"][1]
    if var == "A":      # closed great helm, visor slits, tall plume
        g.add(rbox((1.36, 1.34, 1.36), V(0, hy + 0.07, 0), 0.17, 3), "m")
        g.add(prism([(-0.6, hy - 0.45, -0.7), (0.6, hy - 0.45, -0.7), (0.58, hy + 0.5, -0.72), (0, hy + 0.62, -0.76), (-0.58, hy + 0.5, -0.72)],
                    (0, 0, -1), 0.06), "d")
        g.add(rbox((1.0, 0.07, 0.05), V(0, hy + 0.08, -0.8), 0.015), "k")                      # eye slit (dark metal groove)
        g.add(rbox((0.07, 0.5, 0.05), V(0, hy - 0.2, -0.78), 0.015), "k")
        for sx in (-1, 1):
            for i in range(3):
                g.add(rbox((0.2, 0.04, 0.05), V(sx * 0.36, hy - 0.2 - i * 0.1, -0.78), 0.01), "k")  # breathing vents
        g.add(rbox((1.42, 0.12, 1.42), V(0, hy + 0.5, 0), 0.04), "t")                          # gold brow band
        g.add(rbox((1.42, 0.1, 1.42), V(0, hy - 0.4, 0), 0.04), "t")
        g.add(rbox((0.2, 0.2, 0.5), V(0, hy + 0.78, -0.05), 0.06), "t")                        # plume holder
        g.add(tube([V(0, hy + 0.84, -0.2), V(0, hy + 1.28, 0.1), V(0, hy + 1.3, 0.6), V(0, hy + 0.9, 1.05), V(0, hy + 0.2, 1.3)],
                   [0.12, 0.2, 0.2, 0.15, 0.02], 8), "g")                                      # white plume swept back
    elif var == "B":    # open-face helm with side wings (the face stays visible)
        g.add(rbox((1.34, 0.46, 1.34), V(0, hy + 0.52, 0), 0.14, 3), "m")                       # skull cap
        g.add(rbox((1.34, 0.76, 0.2), V(0, hy + 0.1, 0.62), 0.07, 2), "m")                      # back plate
        for sx in (-1, 1):
            g.add(rbox((0.2, 0.8, 1.34), V(sx * 0.64, hy + 0.1, 0.0), 0.07, 2), "m")            # side plates
            g.add(prism([(0.7 * sx, hy - 0.2, -0.55), (0.7 * sx, hy - 0.62, -0.5), (0.5 * sx, hy - 0.66, -0.66), (0.5 * sx, hy - 0.2, -0.7)],
                        (1, 0, 0), 0.07), "k")                                                   # cheek guards
        g.add(rbox((1.42, 0.1, 1.42), V(0, hy + 0.3, 0), 0.04), "t")                             # teal brow band
        g.add(prism([(-0.07, hy + 0.34, -0.74), (0.07, hy + 0.34, -0.74), (0.06, hy - 0.2, -0.76), (-0.06, hy - 0.2, -0.76)], (0, 0, -1), 0.05), "k")  # nasal bar
        for sx in (1, -1):                                                                       # swept-back silver wings = signature
            wing = prism([(0.7, hy + 0.2, -0.2), (0.86, hy + 0.7, 0.05), (1.05, hy + 1.2, 0.55), (0.8, hy + 0.95, 0.7), (0.7, hy + 0.55, 0.55)],
                         (1, 0, 0), 0.06)
            g.at("Head").add(wing if sx == 1 else mirror_x(wing), "m")
            tb = tube([V(0.74, hy + 0.3, -0.12), V(0.88, hy + 0.72, 0.1), V(1.0, hy + 1.1, 0.5)], 0.03, 4)
            g.at("Head").add(tb if sx == 1 else mirror_x(tb), "t")
        g.add(prism([(0, hy + 0.68, -0.5), (0.07, hy + 0.74, -0.1), (0, hy + 0.72, 0.5), (-0.07, hy + 0.74, -0.1)], (1, 0, 0), 0.05), "t")  # low crest
    else:               # C: great helm with T visor + tall fin crest
        g.add(rbox((1.38, 1.36, 1.38), V(0, hy + 0.06, 0), 0.17, 3), "m")
        g.add(rbox((1.0, 0.1, 0.06), V(0, hy + 0.1, -0.76), 0.02), "d")                          # horizontal slit
        g.add(rbox((0.1, 0.78, 0.06), V(0, hy - 0.26, -0.76), 0.02), "d")                        # vertical slit (T)
        g.add(prism([(-0.62, hy - 0.62, -0.72), (0.62, hy - 0.62, -0.72), (0.5, hy - 0.2, -0.78), (0, hy - 0.12, -0.8), (-0.5, hy - 0.2, -0.78)],
                    (0, 0, -1), 0.06), "k")                                                      # lower face plate
        for sx in (-1, 1):
            g.add(rbox((0.1, 0.7, 0.4), V(sx * 0.72, hy - 0.2, -0.3), 0.04), "d")                # flanges
        g.add(rbox((1.44, 0.1, 1.44), V(0, hy + 0.62, 0), 0.04), "d")
        if var == "C":
            g.add(prism([(0, hy + 0.66, -0.72), (0.08, hy + 1.1, -0.35), (0.08, hy + 1.5, 0.2), (0.07, hy + 1.2, 0.9), (0, hy + 0.7, 0.72),
                         (-0.07, hy + 1.2, 0.9), (-0.08, hy + 1.5, 0.2), (-0.08, hy + 1.1, -0.35)], (1, 0, 0), 0.05), "g")   # crimson fin crest
        else:           # F: fan of leaves growing out of the crown (Verdant Glade)
            for (b, tp, key) in (((-0.55, 0.0), (-0.3, 0.95), "g"), ((-0.25, 0.0), (0.05, 1.2), "t"), ((0.1, 0.0), (0.45, 1.1), "g"), ((0.4, 0.0), (0.85, 0.8), "g")):
                g.add(leaf(V(0, hy + 0.66, b[0]), V(0, hy + 0.66 + tp[1], tp[0]), 0.26, (1, 0, 0)), key)
            for sx in (-1, 1):                                                                       # little leaves at the temples
                lf = leaf(V(0.72, hy + 0.35, -0.2), V(0.95, hy + 0.85, 0.15), 0.18, (0, 0, 1))
                g.add(lf if sx == 1 else mirror_x(lf), "g")
        g.add(rbox((0.14, 0.14, 1.5), V(0, hy + 0.66, 0.0), 0.04), "t")


# ---------------------------------------------------------------- the armour set (shared by both soldiers)
def armour(g, var, cape):
    UT = REST["UpperTorso"]
    # ---- torso
    g.at("UpperTorso")
    g.add(rbox((1.62, 1.04, 1.06), V(0, 0.42, 0), 0.14, 3), "m")                                 # cuirass
    g.add(rbox((1.5, 0.52, 1.0), V(0, -0.26, 0), 0.08, 2), "d")                                   # abdomen under-plate
    for y in (-0.1, -0.34):
        g.add(rbox((1.56, 0.1, 1.04), V(0, y, 0), 0.04, 1), "m")                                  # lames
    g.add(rbox((1.78, 0.16, 1.1), V(0, 0.92, 0), 0.06, 2), "k")                                    # gorget / collar across the shoulders
    g.add(rbox((0.62, 0.34, 0.1), V(0, 0.2, -0.56), 0.05, 2), "d")                                # sternum plate seam
    if var in ("C", "F"):
        for i, y in enumerate((0.72, 0.52, 0.32)):                                                # heavy ribs
            g.add(rbox((1.46, 0.07, 0.07), V(0, y, -0.55), 0.02), "k")
    # emblem on the chest (per design)
    if var == "A":      # crest shield, gold
        g.add(prism([(-0.3, 0.78, -0.6), (0.3, 0.78, -0.6), (0.3, 0.38, -0.6), (0, 0.12, -0.62), (-0.3, 0.38, -0.6)], (0, 0, -1), 0.05), "t")
        g.add(prism([(-0.18, 0.66, -0.64), (0.18, 0.66, -0.64), (0.18, 0.42, -0.64), (0, 0.28, -0.65), (-0.18, 0.42, -0.64)], (0, 0, -1), 0.05), "c")
    elif var == "B":    # teal star
        pts = [(math.cos(math.radians(90 + k * 36)) * (0.24 if k % 2 == 0 else 0.11),
                0.5 + math.sin(math.radians(90 + k * 36)) * (0.24 if k % 2 == 0 else 0.11), -0.6) for k in range(10)]
        g.add(prism(pts, (0, 0, -1), 0.05), "t")
    elif var == "C":    # crimson sword-and-cross
        g.add(rbox((0.1, 0.62, 0.06), V(0, 0.48, -0.6), 0.02), "g")
        g.add(rbox((0.42, 0.1, 0.06), V(0, 0.62, -0.6), 0.02), "g")
        g.add(gem(V(0, 0.2, -0.61), 0.09, 0.05, (0, 0, -1), 6), "t")
    else:               # F: the World Tree (gold trunk + roots, leafy canopy, aether-purple heart)
        tree_emblem(g, V(0, 0.45, -0.6), 1.0)
    # ---- belt + tabard
    g.at("LowerTorso")
    g.add(rbox((1.56, 0.2, 1.04), V(0, -0.62, 0), 0.05, 2), "l")
    g.add(rbox((0.3, 0.22, 0.07), V(0, -0.62, -0.54), 0.03), "t")
    g.add(rbox((0.14, 0.12, 0.08), V(0, -0.62, -0.57), 0.02), "k")
    if var == "B":      # short tabard (front + back), teal trim
        g.add(panel(V(-0.5, -0.5, -0.56), V(0.5, -0.5, -0.56), V(-0.58, -1.55, -0.6), V(0.58, -1.55, -0.6), 0.05, 5, 3, (0, 0, -0.03)), "c")
        g.add(tube([V(-0.58, -1.55, -0.63), V(0.58, -1.55, -0.63)], 0.03, 6), "g")
        g.add(panel(V(-0.5, -0.5, 0.56), V(0.5, -0.5, 0.56), V(-0.58, -1.55, 0.6), V(0.58, -1.55, 0.6), 0.05, 5, 3, (0, 0, 0.03)), "c")
    else:               # long front tabard to the shins, gold hem
        g.add(panel(V(-0.5, -0.5, -0.56), V(0.5, -0.5, -0.56), V(-0.62, -2.0, -0.62), V(0.62, -2.0, -0.62), 0.05, 6, 3, (0, 0, -0.03)), "c")
        g.add(tube([V(-0.62, -2.0, -0.65), V(0.62, -2.0, -0.65)], 0.035, 6), "t")
        g.add(tube([V(-0.5, -0.5, -0.59), V(-0.62, -2.0, -0.65)], 0.03, 5), "t")
        g.add(tube([V(0.5, -0.5, -0.59), V(0.62, -2.0, -0.65)], 0.03, 5), "t")
        g.add(panel(V(-0.5, -0.5, 0.56), V(0.5, -0.5, 0.56), V(-0.6, -1.7, 0.6), V(0.6, -1.7, 0.6), 0.05, 5, 3, (0, 0, 0.03)), "c")
    if var == "F":      # leaves along the tabard hem
        for x in (-0.46, -0.15, 0.15, 0.46):
            g.add(leaf(V(x, -1.98, -0.65), V(x, -2.4, -0.66), 0.13, (0, 0, 1)), "g")
    # ---- faulds / tassets over the thighs + thigh guards
    LR(g, "UpperLeg", rbox((0.84, 0.46, 1.0), V(0.35, -1.02, 0), 0.07, 2), "m")
    LR(g, "UpperLeg", rbox((0.8, 0.32, 0.96), V(0.35, -1.32, 0), 0.06, 2), "d")
    LR(g, "UpperLeg", rbox((0.76, 0.5, 0.92), V(0.35, -1.62, 0), 0.06, 2), "m")
    # ---- knee cops + greaves + sabatons
    LR(g, "LowerLeg", rbox((0.86, 0.32, 1.02), V(0.35, -1.78, -0.04), 0.08, 2), "k")
    LR(g, "LowerLeg", prism([(0.1, -1.72, -0.58), (0.6, -1.72, -0.58), (0.35, -1.92, -0.72)], (0, 0, -1), 0.06), "t")
    LR(g, "LowerLeg", rbox((0.84, 0.86, 0.98), V(0.35, -2.1, 0), 0.08, 2), "m")
    LR(g, "LowerLeg", rbox((0.88, 0.08, 1.02), V(0.35, -2.5, 0), 0.03), "t")
    LR(g, "Foot", rbox((0.86, 0.3, 1.14), V(0.35, -2.55, -0.08), 0.08, 2), "k")
    # ---- arms: pauldrons (3 layered plates) on the upper arm, rerebrace, elbow cop, vambrace, gauntlet
    pl = ((0.5, 115, -25, 0.0, "m"), (0.6, 100, -35, -0.14, "t" if var != "C" else "k"), (0.7, 88, -45, -0.28, "m"))
    for i, (r, a0, a1, dy, key) in enumerate(pl):
        if var == "B" and i == 2:
            continue                                                                              # B: sleeker (2 plates)
        TB(g, arc_plate(V(1.0, 0.78 + dy, 0), r, a0, a1, 1.12 - i * 0.08, 0.07, seg=8, depth_end=0.45), key)
    if var == "C":                                                                                # spiked tips
        TB(g, tube([V(1.35, 1.0, 0), V(1.52, 1.35, 0.0), V(1.6, 1.6, 0.0)], [0.12, 0.06, 0.01], 5), "k")
    if var == "F":                                                                                # leaf blades rising from the pauldrons
        TB(g, leaf(V(1.15, 1.0, 0.0), V(1.65, 1.75, 0.05), 0.3, (0, 0, 1)), "g")
        TB(g, leaf(V(1.25, 0.95, -0.15), V(1.85, 1.35, -0.1), 0.2, (0, 0, 1)), "t")
        TB(g, leaf(V(1.2, 0.95, 0.2), V(1.7, 1.4, 0.35), 0.2, (0, 0, 1)), "g")
    if var == "B":                                                                                # blade fin on the shoulder
        TB(g, prism([(1.1, 1.0, -0.3), (1.3, 1.5, 0.0), (1.2, 1.15, 0.5), (1.1, 0.95, 0.3)], (1, 0, 0), 0.05), "t")
    LR(g, "UpperArm", rbox((0.82, 0.52, 0.96), V(1.05, 0.28, 0), 0.08, 2), "d")                 # rerebrace
    LR(g, "UpperArm", rbox((0.86, 0.24, 1.0), V(1.05, -0.05, 0), 0.07, 2), "k")                 # elbow cop
    LR(g, "LowerArm", prism([(1.3, 0.0, -0.5), (1.3, -0.14, -0.5), (1.05, -0.07, -0.66)], (0, 0, -1), 0.05), "t")
    LR(g, "LowerArm", rbox((0.82, 0.74, 0.96), V(1.05, -0.38, 0), 0.08, 2), "m")                # vambrace
    LR(g, "LowerArm", rbox((0.86, 0.08, 1.0), V(1.05, -0.0, 0), 0.03), "t")
    LR(g, "Hand", rbox((0.8, 0.42, 0.96), V(1.05, -0.78, 0), 0.09, 2), "d")                      # gauntlet
    LR(g, "Hand", rbox((0.84, 0.07, 1.0), V(1.05, -0.62, 0), 0.03), "t")
    # ---- cape (officer): clasp chain over the chest + long panel down the back
    if cape:
        g.at("UpperTorso")
        g.add(tube([V(-1.0, 0.92, -0.38), V(-0.5, 0.78, -0.6), V(0.5, 0.78, -0.6), V(1.0, 0.92, -0.38)], 0.04, 6), "t")
        for sx in (-1, 1):
            g.add(gem(V(sx * 0.98, 0.92, -0.4), 0.1, 0.07, (0, 0, -1), 6), "e")
        g.add(rbox((1.9, 0.12, 0.36), V(0, 0.98, 0.5), 0.05, 2), "c")                              # cape collar across the shoulders
        g.add(panel(V(-0.95, 0.95, 0.5), V(0.95, 0.95, 0.5), V(-1.15, -2.3, 1.0), V(1.15, -2.3, 1.0), 0.06, 8, 5,
                    (0, 0, 0.18), wave=0.06), "c")
        g.add(tube([V(-1.15, -2.3, 1.03), V(1.15, -2.3, 1.03)], 0.04, 6), "t")                      # gold hem
        if var == "F":
            for x in (-1.0, -0.5, 0.0, 0.5, 1.0):
                g.add(leaf(V(x, -2.28, 1.03), V(x, -2.75, 1.06), 0.16, (0, 0, 1)), "g")
        g.add(tube([V(-0.95, 0.95, 0.53), V(-1.15, -2.3, 1.03)], 0.03, 5), "t")
        g.add(tube([V(0.95, 0.95, 0.53), V(1.15, -2.3, 1.03)], 0.03, 5), "t")


# ---------------------------------------------------------------- soldier 1: gate guard (spear + shield)
def guard_props(g, var):
    # spear: shaft through the right hand (x 1.2, z -0.86), grounded; leaf blade + collar + pennant
    sx, sz = 1.2, -0.86
    GY_ = -2.7
    g.at("UpperTorso")
    g.add(tube([V(sx, GY_, sz), V(sx, 2.85, sz)], 0.075, 8), "w")
    g.add(rbox((0.26, 0.16, 0.26), V(sx, GY_ + 0.1, sz), 0.04), "k")                               # butt cap
    g.add(rbox((0.2, 0.26, 0.2), V(sx, 2.9, sz), 0.04), "t")                                       # collar
    if var == "F":      # leaf-shaped blade + a vine winding up the shaft
        g.add(leaf(V(sx, 2.95, sz), V(sx, 4.2, sz), 0.3, (0, 0, 1), 0.07), "m")
        g.add(tube([V(sx, 3.05, sz), V(sx, 4.05, sz)], 0.03, 4), "k")
        vine = [V(sx + 0.11 * math.cos(t * 0.9), -0.4 + t * 0.55, sz + 0.11 * math.sin(t * 0.9)) for t in range(0, 7)]
        g.add(tube(vine, 0.028, 4), "g")
        for t, dxs in ((1, 1), (3, -1), (5, 1)):
            g.add(leaf(vine[t], vine[t] + V(dxs * 0.3, 0.18, 0.0), 0.09, (0, 0, 1)), "g")
    else:
        g.add(prism([(sx, 4.0, sz), (sx + 0.2, 3.3, sz), (sx + 0.12, 3.0, sz), (sx - 0.12, 3.0, sz), (sx - 0.2, 3.3, sz)], (0, 0, 1), 0.07), "m")  # blade
        g.add(tube([V(sx, 3.05, sz), V(sx, 3.95, sz)], 0.03, 4), "k")                              # blade ridge
    g.add(tube([V(sx, 2.78, sz), V(sx + 0.1, 2.5, sz), V(sx + 0.08, 2.0, sz), V(sx, 1.55, sz)], 0.0, 4) if False else
          panel(V(sx, 2.72, sz), V(sx + 0.7, 2.7, sz), V(sx, 1.9, sz), V(sx + 0.5, 1.95, sz), 0.03, 4, 2, (0.06, 0, 0), wave=0.04), "c")  # pennant
    g.add(rbox((0.2, 0.05, 0.2), V(sx, 1.0, sz), 0.02), "t")
    # fist wrap on the shaft (leather) so the hand clearly grips it
    g.at("RightHand")
    g.add(tube([V(sx, -0.1, sz), V(sx, 0.2, sz)], 0.15, 8), "l")
    # shield on the left forearm / held in front-left: flat heater shield facing forward
    zc, xc = -1.34, -1.15
    outline = [V(xc - 0.82, 1.4, zc), V(xc + 0.82, 1.4, zc), V(xc + 0.82, 0.55, zc), V(xc + 0.55, -0.35, zc), V(xc, -1.15, zc),
               V(xc - 0.55, -0.35, zc), V(xc - 0.82, 0.55, zc)]
    g.at("UpperTorso")
    g.add(prism(outline, (0, 0, -1), 0.14), "m")                                                    # silver plate
    inner = [V(xc + (p.x - xc) * 0.82, 0.12 + (p.y - 0.12) * 0.84, zc - 0.08) for p in outline]
    g.add(prism(inner, (0, 0, -1), 0.08), "c")                                                      # cloth-coloured face
    g.add(tube([p for p in outline] + [outline[0]], 0.05, 5) if False else
          tube([V(p.x, p.y, zc - 0.09) for p in outline] + [V(outline[0].x, outline[0].y, zc - 0.09)], 0.045, 5), "t")
    g.add(gem(V(xc, 0.5, zc - 0.14), 0.22, 0.14, (0, 0, -1), 8), "k")                              # boss
    g.add(gem(V(xc, 0.5, zc - 0.2), 0.1, 0.08, (0, 0, -1), 6), "t")
    if var == "A":      # gold lion-ish crest: crown over chevrons
        g.add(prism([(xc - 0.38, 1.0, zc - 0.1), (xc - 0.2, 1.2, zc - 0.1), (xc, 1.0, zc - 0.1), (xc + 0.2, 1.2, zc - 0.1), (xc + 0.38, 1.0, zc - 0.1),
                     (xc + 0.38, 0.86, zc - 0.1), (xc - 0.38, 0.86, zc - 0.1)], (0, 0, -1), 0.05), "t")
        g.add(rbox((0.7, 0.07, 0.05), V(xc, -0.1, zc - 0.12), 0.02), "t")
    elif var == "B":
        g.add(rbox((0.08, 1.0, 0.05), V(xc, 0.2, zc - 0.12), 0.02), "g")
        g.add(rbox((0.7, 0.08, 0.05), V(xc, 0.4, zc - 0.12), 0.02), "g")
    elif var == "C":
        g.add(prism([(xc, 1.1, zc - 0.1), (xc + 0.45, 0.9, zc - 0.1), (xc, -0.7, zc - 0.1), (xc - 0.45, 0.9, zc - 0.1)], (0, 0, -1), 0.05), "g")
    else:               # F: World Tree on the shield, big
        tree_emblem(g, V(xc, 0.1, zc - 0.1), 1.6)
    # inside: grip bar through the left hand + arm strap
    g.at("LeftHand")
    g.add(tube([V(xc - 0.35, -0.3, zc + 0.24), V(xc + 0.35, -0.3, zc + 0.24)], 0.06, 6), "l")


# ---------------------------------------------------------------- soldier 2: officer (sword on the left hip)
def officer_props(g, var):
    g.at("LowerTorso")
    # scabbard hangs from the belt on the character's LEFT (-X): tip swings back
    top, tip = V(-0.86, -0.7, -0.22), V(-0.98, -2.15, 0.72)
    g.add(tube([top, top.lerp(tip, 0.5), tip], [0.13, 0.12, 0.09], 8), "l")
    g.add(tube([top.lerp(tip, 0.1), top.lerp(tip, 0.14)], 0.15, 8), "t")
    g.add(tube([top.lerp(tip, 0.55), top.lerp(tip, 0.59)], 0.14, 8), "t")
    g.add(tube([tip - V(0, -0.05, -0.02), tip + V(0.02, -0.28, 0.07)], [0.1, 0.02], 6), "t")      # chape
    g.add(rbox((0.2, 0.16, 0.16), V(-0.82, -0.62, -0.3), 0.04), "k")                                # belt frog
    # hilt above the belt, pointing forward-up: grip + crossguard + pommel
    h0, h1 = V(-0.86, -0.66, -0.22), V(-0.82, -0.2, -0.62)
    g.add(tube([h0, h1], 0.07, 6), "l")
    g.add(tube([h0.lerp(h1, 0.2), h0.lerp(h1, 0.26)], 0.085, 6), "t")
    g.add(tube([h0.lerp(h1, 0.5), h0.lerp(h1, 0.56)], 0.085, 6), "t")
    g.add(tube([V(-1.2, -0.38, -0.8) * 1.0, V(-0.44, -0.3, -0.74)], 0.05, 5) if False else
          tube([V(-1.14, -0.7, -0.4), V(-0.58, -0.62, -0.34)], 0.055, 5), "t")                       # crossguard
    g.add(gem(h1 + V(0.0, 0.1, -0.08), 0.1, 0.1, (0, 1, -0.4), 6), "e")                              # pommel gem (plain colour)


# ---------------------------------------------------------------- idles (6 s loops; last key = first)
IDLE_LEN = 6.0
_S, _TAU = math.sin, 2 * math.pi


def _sm(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    x = (t - a) / (b - a)
    return x * x * (3 - 2 * x)


def _win(t, a, b, c, d):
    return _sm(t, a, b) * (1 - _sm(t, c, d))


def pose_guard(ph):
    """gate guard at attention: slow breathing, spear + shield stay planted, head scans left / right once, tiny weight settle"""
    t = ph * IDLE_LEN
    b = _S(ph * _TAU * 2)
    look = _win(t, 1.0, 1.7, 2.3, 3.0) - _win(t, 3.6, 4.3, 4.8, 5.5)      # glance left (+) then right (-)
    settle = _win(t, 2.6, 3.2, 3.6, 4.2)
    return {
        "root": ((0.012 * settle, -0.02 + 0.012 * b - 0.012 * settle, 0.0), (0.6 * b, 1.5 * look, 0.0)),
        "waist": (-0.8 * b, 3 * look, 0), "neck": (-1 + 0.5 * b, 26 * look, 0.8 * look),
        "rf": (0.42, 0.0, -5, 0), "lf": (-0.42, 0.0, 5, 0),
        "Rpalm": ((1.2, -0.02 + 0.006 * b, -0.74), (0, 0, -1), (-1, 0, 0)),
        "Lfree": ((-1.18, -0.2 + 0.008 * b, -1.06), (0.2, 0, -1), (0, 1, 0)),
        "rpole": (1, -0.7, 0.1), "lpole": (-1, -0.6, 0.0),
    }


def pose_officer(ph):
    """officer, hands on hips: breathing, shifts weight, surveys the area (head scan), chin lifts once"""
    t = ph * IDLE_LEN
    b = _S(ph * _TAU * 2)
    sway = _S(ph * _TAU)
    look = _win(t, 0.8, 1.6, 2.0, 2.8) - 1.2 * _win(t, 3.2, 4.1, 4.5, 5.3)
    chin = _win(t, 2.8, 3.3, 3.9, 4.5)
    return {
        "root": ((0.04 * sway, -0.03 + 0.012 * b, 0.0), (0.8 * b - 1.0 * chin, 3 * sway + 2 * look, -1.2 * sway)),
        "waist": (-1.0 * b, 4 * look - 2 * sway, 0), "neck": (-2 * chin + 0.6 * b, 30 * look, 2 * look),
        "rf": (0.46, 0.05, -10, 0), "lf": (-0.42, -0.08, 8, 0),
        "Rfree": ((1.25, -0.4 + 0.006 * b, 0.02), (-0.35, -0.5, -0.8), (1, 0.5, 0)),
        "Lfree": ((-1.25, -0.4 + 0.006 * b, 0.02), (0.35, -0.5, -0.8), (-1, 0.5, 0)),
        "rpole": (1, -0.9, 0.5), "lpole": (-1, -0.9, 0.5),
    }


# ---------------------------------------------------------------- build
SKINS = {"F": (0.88, 0.70, 0.56), "A": (0.93, 0.76, 0.62), "B": (0.78, 0.58, 0.44), "C": (0.96, 0.82, 0.70)}
LAYOUT = {}
SPECS_OUT = {}


def make(tag, var, soldier, off):
    M = mats(tag, var)
    body(tag, off, SKINS[var], True, (0.09, 0.09, 0.11), (0.06, 0.06, 0.08), (0.09, 0.09, 0.11), (0.06, 0.06, 0.08), face="Calm")
    g = NG()
    helmet(g, var)
    armour(g, var, cape=(soldier == 2))
    if soldier == 1:
        guard_props(g, var)
    else:
        officer_props(g, var)
    put_npc(tag, g, M)
    spec = AN["IdleSpec"]("Sol" + tag, "kingdom soldier idle", IDLE_LEN, 30, pose_guard if soldier == 1 else pose_officer)
    mv = AN["build_idle"](spec)
    if not globals().get('SOLDIER_REST'):
        NPC_MOVES[tag] = (mv, spec.length)
    SPECS_OUT[tag] = (spec, mv)


SP = 6.0
layout = [("S1F", "F", 1, 0), ("S2F", "F", 2, 1)]
OFFS = {}
for tag, var, sol, i in layout:
    off = (i * SP, 0.0, 0.0)
    OFFS[tag] = off
    make(tag, var, sol, off)
print("[soldiers] pose warnings:", list(warnings)[:10] or "none")
flush()
for tag in OFFS:
    npc_flush(tag, OFFS[tag])
sc.render.fps = AN["FPS"]
sc.frame_start = 0
sc.frame_end = int(IDLE_LEN * AN['FPS'])
sc.frame_set(0)
for tag, var, sol, i in layout:
    nm = ("GATE GUARD" if sol == 1 else "OFFICER") + " " + var + " - " + PAL[var]["name"]
    label(nm, (OFFS[tag][0], 0, 6.2 if sol == 1 else 5.4), 0.34, mat("lbl_" + tag, (1.0, 0.95, 0.8), glow=1.0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=2.4, depth=0.1, location=(OFFS[tag][0], 0.0, -0.05))
    pad = bpy.context.active_object
    pad.name = "pad_" + tag
    pad.data.materials.append(mat("pad_" + tag, (0.46, 0.46, 0.5), rough=0.95))
    for c in list(pad.users_collection):
        c.objects.unlink(pad)
    COLL.objects.link(pad)
K["setup_world"]()
print("[Soldiers]", len([o for o in sc.objects if o.type == "MESH"]), "meshes")

# ---- export the idle loops as Lua keys (same format as the town NPC idles)
_OUT = os.path.join(REPO, "Assets", "Blender", "SoldierIdles")
os.makedirs(_OUT, exist_ok=True)
for _tag, (_spec, _mv) in SPECS_OUT.items():
    with open(os.path.join(_OUT, "idle_%s.lua" % _tag.lower()), "w", encoding="utf-8") as _fh:
        _fh.write(AN["export_idle"](_spec, _mv))
print("[Soldiers] idle warnings:", list(warnings)[:6] or "none", "-> exported", _OUT)
