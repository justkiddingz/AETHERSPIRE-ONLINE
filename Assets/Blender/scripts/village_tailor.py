"""
Aetherspire Online - the TAILOR of the first town (Dawnhollow), user 2026-12-07: "make the clothes-shop NPC of the first
town and let me see it in Blender". The Tailor building (red roof, blue awning) had no shopkeeper yet.

    Tailor  Pippa Needlewood - village seamstress: cream blouse, cornflower pinafore, patchwork apron, round glasses,
                               auburn bob with a red ribbon, pin cushion on the wrist.
    hands   : giant sewing needle with red thread + a stack of folded cloth with a spool on top
    idle 6s : stitches three times into the cloth -> holds the cloth out and tilts the head with a little bounce

Same standard as town_npcs.py / capital_people.py (real R15 character, player's round head). Not in the game yet.
Scene "DawnTailor". Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/village_tailor.py", encoding="utf-8").read())
Writes Assets/Blender/NPCIdles/idle_npc_tailor.lua and Assets/Blender/VillageV2/Tailor/*.png
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# ---------------------------------------------------------------- shared helpers (head part of capital_people.py)
_cp = open(os.path.join(SCR, "capital_people.py"), encoding="utf-8").read()
_cp = _cp[:_cp.index("# ================================================================ 1. royal forge master")]
exec(_cp.replace("CapitalPeople", "DawnTailor"))
TOUT = os.path.join(REPO, "Assets", "Blender", "VillageV2", "Tailor")
os.makedirs(TOUT, exist_ok=True)
_pr = open(os.path.join(SCR, "capital_people_props.py"), encoding="utf-8").read()
exec(_pr[:_pr.index("def props_smith():")])
HOLD["Tailor"] = {"R": ((1.66, -0.06, -0.62),) + FIST, "L": ((-1.5, -0.44, -0.7), (0, 0, -1), (1, 0, 0))}

# ---------------------------------------------------------------- idle (same method as capital_people_idles.py)
A_ = {}
exec(open(os.path.join(SCR, "class_idle_common.py"), encoding="utf-8").read(), A_)
_t = open(os.path.join(SCR, "town_npc_idles.py"), encoding="utf-8").read()
exec(_t[:_t.index("# ------------------------------------------------------------------ Smith")], A_)
IdleSpec, build_idle, export_idle, sm, win, frame, blend, L = (
    A_[n] for n in ("IdleSpec", "build_idle", "export_idle", "sm", "win", "frame", "blend", "L"))
S, TAU = math.sin, 2 * math.pi


def Rx(a):
    return Matrix.Rotation(math.radians(a), 3, "X")


def Ry(a):
    return Matrix.Rotation(math.radians(a), 3, "Y")


def Rz(a):
    return Matrix.Rotation(math.radians(a), 3, "Z")


def hand(sd, at=None, d=(0, 0, 0), rot=None):
    wrist, finger, up = HOLD["Tailor"][sd]
    y = -Vector(finger).normalized()
    z = Vector(up)
    z = (z - y * z.dot(y)).normalized()
    R = Matrix((y.cross(z), y, z)).transposed()
    if rot is not None:
        R = rot @ R
    w = Vector(at if at is not None else wrist) + Vector(d)
    return w - R.col[1] * 0.113, R


def mix(a, b, w):
    return blend(a[0], a[1], b[0], b[1], w)


def bump(t, a, b):
    return S((t - a) / (b - a) * math.pi) if a <= t <= b else 0.0


def idle(ph):
    t, b, sway = ph * L, S(ph * TAU * 2), S(ph * TAU)
    sew = win(t, 0.7, 1.3, 3.0, 3.5)
    show = win(t, 3.7, 4.3, 5.2, 5.8)
    stitch = sum(bump(t, a, a + 0.42) for a in (1.4, 1.95, 2.5))
    hop = bump(t, 4.4, 4.8) + bump(t, 4.85, 5.2)
    # needle comes in towards the cloth: raised outside, dips inwards on each stitch
    near = hand("R", at=(1.12 - 0.26 * stitch, -0.34 - 0.14 * stitch, -1.0), rot=Rz(52 + 14 * stitch) @ Rx(-24))
    rh = mix(hand("R", d=(0, 0.02 * b, 0), rot=Rz(2.5 * sway)), near, sew)
    work = hand("L", at=(-1.02, -0.62, -0.84), rot=Ry(-10))
    offer = hand("L", at=(-1.42, -0.36, -0.88), d=(0, 0.06 * hop, 0), rot=Ry(-12))
    lh = mix(mix(hand("L", d=(0, 0.02 * b, 0)), work, sew), offer, show)
    return {"root": ((0.03 * sway, -0.08 + 0.014 * b + 0.05 * hop, 0.0), (b - 2 * sew, 3 * sway * (1 - sew - show), 0)),
            "waist": (-b - 7 * sew, 5 * sway * (1 - sew - show) - 6 * sew + 8 * show, -3 * show),
            "neck": (2 - 17 * sew - 3 * stitch, 12 * S(ph * TAU * 1.5) * (1 - sew - show) + 8 * sew + 12 * show, 4 * sew - 11 * show),
            "rf": (0.34, 0.0, -6, 0), "lf": (-0.38, -0.08, 10, 0),
            "Rfree": frame(*rh), "Lfree": frame(*lh), "rpole": (1, -0.7, 0.4), "lpole": (-1, -0.7, 0.4)}


SPEC = IdleSpec("NpcTailor", "first town tailor idle", L, 60, idle)
MOVE = build_idle(SPEC)
print("[TAILOR IDLE] warnings:", A_["warnings"][:4] or "none", len(A_["warnings"]))
with open(os.path.join(REPO, "Assets", "Blender", "NPCIdles", "idle_npc_tailor.lua"), "w", encoding="utf-8") as fh:
    fh.write(export_idle(SPEC, MOVE).replace("class_idles.py", "village_tailor.py"))
N["AN"] = A_
if not globals().get("REST_POSE"):                          # REST_POSE = export for the game
    N["NPC_MOVES"]["Tailor"] = (MOVE, SPEC.length)


# ---------------------------------------------------------------- the seamstress
def tailor():
    C = {"m": mat("DTm", (0.2, 0.34, 0.72), rough=0.65),             # cornflower pinafore (the shop's awning blue)
         "c": mat("DTc", (0.96, 0.91, 0.79), rough=0.85),            # cream blouse trim / apron
         "r": mat("DTr", (0.83, 0.2, 0.18), rough=0.6),              # red (the shop's roof)
         "y": mat("DTy", (0.93, 0.66, 0.14), rough=0.7),             # mustard patch
         "g": mat("DTg", (0.12, 0.55, 0.5), rough=0.7),              # teal patch
         "d": mat("DTd", (0.34, 0.2, 0.11), rough=0.75),             # leather
         "t": mat("DTt", (0.9, 0.68, 0.28), metal=0.75, rough=0.3),  # brass
         "s": mat("DTs", (0.8, 0.84, 0.92), metal=0.8, rough=0.25),  # steel pins
         "k": mat("DTk", (0.12, 0.08, 0.07), rough=0.4)}             # glasses frame
    body("Tailor", (0, 0, 0), (0.95, 0.78, 0.64), True, (0.96, 0.92, 0.83), (0.77, 0.71, 0.6), (0.2, 0.34, 0.72),
         (0.13, 0.22, 0.48), face="Bright")
    g = NG().at("UpperTorso")
    g.add(rbox((1.06, 0.82, 0.09), V(0, -0.1, -0.53), 0.03), "m")                                    # pinafore bib
    g.add(rbox((1.62, 0.7, 0.09), V(0, -0.16, 0.53), 0.03), "m")
    g.add(tube([V(-0.53, 0.31, -0.59), V(0.53, 0.31, -0.59)], 0.035, 6), "c")
    for sx in (-1, 1):
        g.add(rbox((0.09, 0.7, 1.02), V(sx * 0.8, -0.16, 0), 0.03), "m")
        g.add(tube([V(sx * 0.46, 0.3, -0.57), V(sx * 0.6, 0.93, -0.3), V(sx * 0.6, 0.93, 0.3), V(sx * 0.4, 0.18, 0.56)], 0.07, 6), "m")
        g.add(gem(V(sx * 0.43, 0.22, -0.61), 0.085, 0.05, (0, 0, -1), 8), "t")                        # big buttons
        g.at("RightUpperArm" if sx > 0 else "LeftUpperArm")                                          # puffed sleeves follow the arm
        g.add(rbox((0.92, 0.38, 1.06), V(sx * 1.08, 0.62, 0), 0.18, 3), "c")
        g.add(rbox((0.9, 0.09, 1.04), V(sx * 1.06, 0.41, 0), 0.03), "r")
        g.at("UpperTorso")
        g.add(prism([V(sx * 0.04, 0.94, -0.56), V(sx * 0.42, 0.94, -0.56), V(sx * 0.24, 0.7, -0.6)], (0, 0, -1), 0.05), "c")  # collar
    g.add(gem(V(0, 0.8, -0.62), 0.09, 0.06, (0, 0, -1), 8), "r")                                      # neck ribbon
    for sx in (-1, 1):
        g.add(tube([V(0, 0.78, -0.62), V(sx * 0.16, 0.52, -0.64)], [0.055, 0.025], 6), "r")
    g.at("LowerTorso")
    skirt(g, "m", "c", -1.9, 0.26)
    g.add(panel(V(-0.6, -0.62, -0.68), V(0.6, -0.62, -0.68), V(-0.76, -1.66, -0.9), V(0.76, -1.66, -0.9), 0.05, 4, 4, wave=0.02), "c")
    for x, y, key in ((-0.4, -0.98, "r"), (0.34, -1.04, "y"), (-0.08, -1.38, "g")):                  # patches + stitches
        z = -0.73 - (-0.62 - y) * 0.21
        g.add(rbox((0.38, 0.34, 0.05), V(x, y, z - 0.03), 0.02), key)
        for k in range(-1, 2):
            for dx, dy, w, h in ((k * 0.12, 0.205, 0.07, 0.018), (k * 0.12, -0.205, 0.07, 0.018),
                                 (0.225, k * 0.11, 0.018, 0.06), (-0.225, k * 0.11, 0.018, 0.06)):
                g.add(rbox((w, h, 0.02), V(x + dx, y + dy, z - 0.04), 0.004), "k")
    g.add(rbox((1.68, 0.17, 1.24), V(0, -0.56, 0), 0.04), "d")
    g.add(rbox((0.24, 0.22, 0.07), V(0, -0.56, -0.66), 0.04), "t")
    for k, r in enumerate((0.23, 0.17, 0.11)):                                                      # coiled tape on the hip
        g.add(ring_band(V(1.0 + 0.012 * k, -0.9, -0.2), r, 0.032, 16, "x"), "y")
    g.add(tube([V(1.0, -0.56, -0.2), V(1.0, -0.68, -0.2)], 0.03, 5), "d")
    g.add(tube([V(1.02, -1.1, -0.2), V(1.04, -1.46, -0.3)], 0.035, 4), "y")
    for sx in (-1, 1):                                                                              # apron bow at the back
        g.add(tube([V(0, -0.56, 0.68), V(sx * 0.42, -0.38, 0.8), V(sx * 0.48, -0.7, 0.78), V(0, -0.58, 0.7)], 0.06, 6), "r")
        g.add(tube([V(0, -0.58, 0.7), V(sx * 0.28, -1.3, 0.92)], [0.08, 0.045], 6), "r")
    g.at(None)
    for sx in (-1, 1):
        g.add(rbox((0.86, 0.14, 1.0), V(sx * 1.05, -0.5, 0), 0.04), "r")
    g.at("LeftLowerArm")                                                                             # pin cushion wristband
    g.add(rbox((0.9, 0.1, 1.04), V(-1.05, -0.34, 0), 0.03), "d")
    g.add(rbox((0.22, 0.34, 0.36), V(-1.55, -0.32, -0.1), 0.15, 3), "r")
    for dz, dy, key in ((-0.12, 0.1, "y"), (0.04, 0.14, "g"), (0.12, -0.04, "c"), (-0.06, -0.1, "y")):
        tip = V(-1.82, -0.32 + dy * 1.6, -0.1 + dz * 1.5)
        g.add(tube([V(-1.62, -0.32 + dy, -0.1 + dz), tip], 0.014, 4), "s")
        g.add(gem(tip, 0.05, 0.05, (-1, 0, 0), 6), key)
    g.at(None)
    boots(g, "d", "t", 0.5)
    g.at("Head")
    gy = HY + 0.02
    for sx in (-1, 1):                                                                               # round glasses
        g.add(ring_band(V(sx * 0.27, gy, -0.72), 0.2, 0.028, 16, "z"), "k")
        g.add(tube([V(sx * 0.47, gy + 0.02, -0.72), V(sx * 0.66, gy + 0.04, -0.4)], 0.018, 4), "k")
    g.add(tube([V(-0.07, gy + 0.05, -0.73), V(0, gy + 0.09, -0.74), V(0.07, gy + 0.05, -0.73)], 0.018, 4), "k")
    knot = V(0.64, HY + 0.7, -0.72)                                                                  # ribbon bow on the hair
    for sx in (-1, 1):
        g.add(prism([knot, knot + V(sx * 0.42, 0.24 - sx * 0.1, 0), knot + V(sx * 0.4, -0.18 - sx * 0.1, 0)], (0, 0, -1), 0.14), "r")
        g.add(tube([knot, knot + V(sx * 0.14 + 0.14, -0.36, -0.04)], [0.06, 0.03], 5), "r")
    g.add(gem(knot + V(0, 0, -0.08), 0.11, 0.08, (0, 0, -1), 8), "y")
    put_npc("Tailor", g, C)
    hair("Tailor", HSET["bob"](), (158, 70, 36))


def tailor_props():
    M = prop_mats()
    M["mustard"] = mat("DTy", (0.93, 0.66, 0.14), rough=0.7)
    n = Prop("Tailor", "R")                                          # giant needle, red thread looping from the eye
    n.add(tube([V(0, -0.5, 0), V(0, -0.2, 0), V(0, 1.1, 0), V(0, 1.75, 0)], [0.07, 0.1, 0.08, 0.008], 8), "steel")
    n.ring((0, -0.66, 0), 0.15, 0.055, "steel")
    n.tube([(0, -0.66, -0.02), (0.34, -0.98, -0.04), (0.58, -0.62, -0.06), (0.4, -0.1, -0.1), (0.1, 0.12, -0.14),
            (-0.14, 0.3, 0), (0.08, 0.5, 0.12), (0.13, 0.64, 0)], 0.035, "red", 6)
    c = Prop("Tailor", "L")                                          # folded cloth stack + spool on top
    for i, (u, key, w, dx) in enumerate(((0.46, "blue", 1.18, 0.0), (0.68, "rose", 1.08, 0.05), (0.9, "cream", 0.98, -0.04))):
        c.box((w, 0.21, 0.82 - 0.04 * i), (dx, u, 0), key, 0.08)
        c.box((0.09, 0.23, 0.84 - 0.04 * i), (dx + w * 0.28, u, 0), "gold" if i == 1 else "teal", 0.02)
    c.add(tube([V(-0.08, 1.02, 0), V(-0.08, 1.09, 0)], 0.29, 14), "wood")
    c.add(tube([V(-0.08, 1.09, 0), V(-0.08, 1.47, 0)], 0.21, 14), "red")
    c.add(tube([V(-0.08, 1.47, 0), V(-0.08, 1.54, 0)], 0.29, 14), "wood")
    for u in (1.16, 1.28, 1.4):
        c.ring((-0.08, u, 0), 0.215, 0.012, "rose", "y")
    for p in (n, c):
        put_npc("Tailor", p.g, M)


# ---------------------------------------------------------------- shop props around the tailor (like the other village NPCs)
def tailor_scene_props(off=(0.0, 0.0, 0.0)):
    G, put, cyl, disc, GY = (N[n] for n in ("G", "put", "cyl", "disc", "GY"))
    P = {"m": mat("TPwood", (0.6, 0.41, 0.25), rough=0.8), "d": mat("TPwoodDark", (0.36, 0.23, 0.13), rough=0.85),
         "k": mat("TPiron", (0.07, 0.07, 0.09), metal=0.7, rough=0.3), "t": mat("TPgold", (0.92, 0.72, 0.3), metal=0.8, rough=0.3),
         "s": mat("TPsteel", (0.8, 0.83, 0.9), metal=0.85, rough=0.25), "c": mat("TPcream", (0.95, 0.9, 0.78), rough=0.85),
         "r": mat("TPred", (0.83, 0.2, 0.18), rough=0.65), "b": mat("TPblue", (0.2, 0.34, 0.72), rough=0.65),
         "y": mat("TPmustard", (0.93, 0.66, 0.14), rough=0.7), "g": mat("TPteal", (0.12, 0.55, 0.5), rough=0.7),
         "p": mat("TProse", (0.9, 0.42, 0.56), rough=0.65), "v": mat("TPviolet", (0.45, 0.26, 0.62), rough=0.65),
         "w": mat("TPwicker", (0.74, 0.52, 0.24), rough=0.9), "M": mat("TPmirror", (0.62, 0.8, 0.9), metal=0.9, rough=0.08)}
    g = G()
    # --- 1. sewing table with an old sewing machine (character's left)
    cx, cz = -3.35, -0.35
    top = GY + 1.5
    g.add(rbox((3.0, 0.18, 1.5), V(cx, top - 0.09, cz), 0.05), "m")
    g.add(rbox((2.7, 0.22, 1.25), V(cx, top - 0.29, cz), 0.03), "d")
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.add(tube([V(cx + sx * 1.28, GY, cz + sz * 0.56), V(cx + sx * 1.24, GY + 0.55, cz + sz * 0.54),
                        V(cx + sx * 1.24, top - 0.2, cz + sz * 0.54)], [0.07, 0.13, 0.1], 8), "d")
        g.add(rbox((0.1, 0.1, 1.1), V(cx + sx * 1.24, GY + 0.45, cz), 0.02), "d")
    g.add(rbox((2.4, 0.1, 0.1), V(cx, GY + 0.45, cz), 0.02), "d")
    g.add(ring_band(V(cx + 0.2, GY + 0.78, cz + 0.05), 0.38, 0.045, 18, "z"), "k")                 # treadle wheel + pedal
    for k in range(4):
        a = k * math.pi / 4
        g.add(tube([V(cx + 0.2 - math.cos(a) * 0.36, GY + 0.78 - math.sin(a) * 0.36, cz + 0.05),
                    V(cx + 0.2 + math.cos(a) * 0.36, GY + 0.78 + math.sin(a) * 0.36, cz + 0.05)], 0.02, 5), "k")
    g.add(rbox((0.8, 0.06, 0.55), V(cx - 0.5, GY + 0.16, cz), 0.02), "k")
    mx = cx - 0.15                                                                                  # machine
    g.add(rbox((1.5, 0.14, 0.6), V(mx, top + 0.07, cz + 0.12), 0.05), "k")
    g.add(rbox((0.32, 0.68, 0.36), V(mx - 0.52, top + 0.46, cz + 0.12), 0.12, 3), "k")
    g.add(rbox((1.36, 0.28, 0.34), V(mx, top + 0.86, cz + 0.12), 0.12, 3), "k")
    g.add(rbox((0.3, 0.42, 0.34), V(mx + 0.55, top + 0.66, cz + 0.12), 0.1, 3), "k")
    g.add(tube([V(mx + 0.55, top + 0.46, cz + 0.12), V(mx + 0.55, top + 0.16, cz + 0.12)], 0.025, 6), "s")   # needle bar
    g.add(ring_band(V(mx - 0.76, top + 0.74, cz + 0.12), 0.24, 0.05, 16, "x"), "t")                  # hand wheel
    g.add(tube([V(mx - 0.8, top + 0.74, cz + 0.12), V(mx - 0.66, top + 0.74, cz + 0.12)], 0.06, 8), "t")
    for x in (-0.3, 0.0, 0.3):
        g.add(gem(V(mx + x, top + 0.86, cz - 0.07), 0.07, 0.03, (0, 0, -1), 4), "t")
    g.add(tube([V(mx - 0.1, top + 1.0, cz + 0.12), V(mx - 0.1, top + 1.3, cz + 0.12)], 0.1, 10), "r")        # spool on top
    for y in (1.0, 1.3):
        g.add(disc(V(mx - 0.1, top + y, cz + 0.12), 0.14, 0.04, 10), "m")
    g.add(tube([V(mx - 0.1, top + 1.18, cz + 0.12), V(mx + 0.55, top + 1.02, cz + 0.0), V(mx + 0.55, top + 0.45, cz - 0.06)], 0.012, 4), "r")
    g.add(rbox((0.9, 0.05, 1.2), V(mx + 0.75, top + 0.03, cz - 0.15), 0.02), "p")                    # cloth under the needle
    g.add(panel(V(mx + 0.3, top + 0.05, cz - 0.77), V(mx + 1.2, top + 0.05, cz - 0.77), V(mx + 0.22, GY + 0.62, cz - 0.9),
                V(mx + 1.3, GY + 0.75, cz - 0.9), 0.05, 5, 5, wave=0.07), "p")
    for sx in (-1, 1):                                                                              # scissors
        base = V(cx - 1.0, top + 0.04, cz - 0.3)
        g.add(ring_band(base + V(sx * 0.14, 0, -0.18), 0.11, 0.03, 12, "y"), "k")
        g.add(tube([base + V(sx * 0.1, 0, -0.09), base, base + V(-sx * 0.16, 0, 0.42)], [0.035, 0.035, 0.006], 6), "s")
    g.add(rbox((0.34, 0.26, 0.34), V(cx - 1.18, top + 0.12, cz + 0.42), 0.12, 3), "r")               # tomato pin cushion
    for dx, dz in ((-0.08, -0.05), (0.07, 0.04), (0.0, 0.09)):
        tip = V(cx - 1.18 + dx * 2, top + 0.46, cz + 0.42 + dz * 2)
        g.add(tube([V(cx - 1.18 + dx, top + 0.22, cz + 0.42 + dz), tip], 0.012, 4), "s")
        g.add(gem(tip, 0.045, 0.045, (0, 1, 0), 6), "y")
    # --- 2. dress form with a half-finished gown (character's right, in front)
    dx_, dz_ = 3.05, -0.35
    for a in (90, 210, 330):
        r = math.radians(a)
        g.add(tube([V(dx_, GY + 0.45, dz_), V(dx_ + math.cos(r) * 0.62, GY + 0.05, dz_ + math.sin(r) * 0.62)], [0.09, 0.06], 6), "d")
    g.add(tube([V(dx_, GY + 0.4, dz_), V(dx_, GY + 2.2, dz_)], 0.08, 8), "d")
    g.add(loft(V(dx_, GY + 2.1, dz_), 0.5, 0.36, ((0.78, 0.0), (0.66, 0.3), (0.9, 0.78), (1.04, 1.1), (0.86, 1.34), (0.34, 1.46))), "c")   # torso
    g.add(disc(V(dx_, GY + 3.62, dz_), 0.14, 0.12, 10), "d")
    g.add(gem(V(dx_, GY + 3.82, dz_), 0.13, 0.14, (0, 0, -1), 8), "t")
    g.add(loft(V(dx_, GY + 2.12, dz_), 0.52, 0.38, ((0.8, 0.0), (0.7, 0.3), (0.94, 0.78), (1.02, 0.96))), "v")           # bodice
    g.add(loft(V(dx_, GY + 0.72, dz_), 1.0, 0.82, ((1.0, 0.0), (0.82, 0.5), (0.62, 0.98), (0.44, 1.42)), power=2.4), "v")  # skirt
    g.add(loft(V(dx_, GY + 0.72, dz_), 1.03, 0.85, ((1.0, -0.02), (0.99, 0.1)), power=2.4), "t")
    g.add(loft(V(dx_, GY + 2.08, dz_), 0.46, 0.35, ((1.0, 0.0), (1.0, 0.16))), "t")
    for y, z in ((2.95, -0.37), (2.7, -0.34), (2.45, -0.3)):
        g.add(gem(V(dx_, GY + y, dz_ + z - 0.03), 0.06, 0.04, (0, 0, -1), 6), "t")
    for x, y, z in ((-0.42, 3.05, -0.2), (0.4, 2.85, -0.24), (-0.55, 1.55, -0.5), (0.5, 1.3, -0.56), (0.12, 1.75, -0.52)):   # pins
        tip = V(dx_ + x * 1.12, GY + y, dz_ + z - 0.2)
        g.add(tube([V(dx_ + x, GY + y, dz_ + z), tip], 0.012, 4), "s")
        g.add(gem(tip, 0.05, 0.05, (0, 0, -1), 6), "y")
    for sx in (-1, 1):                                                                              # tape round its neck
        g.add(tube([V(dx_, GY + 3.58, dz_ + 0.2), V(dx_ + sx * 0.3, GY + 3.45, dz_ - 0.1), V(dx_ + sx * 0.28, GY + 3.0, dz_ - 0.45),
                    V(dx_ + sx * 0.34, GY + 2.4 - 0.2 * sx, dz_ - 0.44)], 0.035, 4), "y")
    # --- 3. shelf of fabric bolts (character's right, behind)
    rx, rz = 2.55, 1.85
    for sx in (-1, 1):
        g.add(rbox((0.16, 3.0, 0.7), V(rx + sx * 1.25, GY + 1.5, rz), 0.03), "d")
    for y in (0.35, 1.35, 2.35):
        g.add(rbox((2.5, 0.1, 0.72), V(rx, GY + y, rz), 0.02), "m")
    g.add(rbox((2.76, 0.16, 0.84), V(rx, GY + 3.06, rz), 0.05), "m")
    for y, keys in ((0.4, "rbgy"), (1.4, "pcvb"), (2.4, "ygrp")):
        for i, key in enumerate(keys):
            x = rx - 0.84 + i * 0.56
            rad = 0.24 if i % 2 == 0 else 0.21
            g.add(tube([V(x, GY + y + rad, rz - 0.45), V(x, GY + y + rad, rz + 0.3)], rad, 12), key)
            g.add(tube([V(x, GY + y + rad, rz - 0.49), V(x, GY + y + rad, rz - 0.44)], rad * 0.42, 10), "d")
    for i, key in enumerate("vgc"):                                                                  # folded cloth on top
        g.add(rbox((0.95 - 0.08 * i, 0.16, 0.6), V(rx - 0.5, GY + 3.22 + 0.16 * i, rz), 0.06), key)
    # --- 4. yarn basket (in front, character's right)
    bx, bz = 1.75, -1.35
    g.add(tube([V(bx, GY, bz), V(bx, GY + 0.62, bz)], [0.42, 0.55], 12), "w")
    for y, r in ((0.12, 0.45), (0.36, 0.5), (0.62, 0.56)):
        g.add(ring_band(V(bx, GY + y, bz), r, 0.04, 18, "y"), "d")
    for x, y, z, key in ((-0.22, 0.72, 0.04, "r"), (0.22, 0.7, -0.12, "g"), (0.06, 0.74, 0.24, "y"), (0.0, 0.98, 0.02, "b")):
        c = V(bx + x, GY + y, bz + z)
        g.add(rbox((0.42, 0.42, 0.42), c, 0.2, 3), key)
        g.add(ring_band(c, 0.2, 0.018, 12, "x"), "c")
    for sx in (-1, 1):
        g.add(tube([V(bx + 0.05, GY + 0.8, bz), V(bx + sx * 0.5, GY + 1.5, bz - 0.05)], 0.025, 5), "m")
        g.add(gem(V(bx + sx * 0.5, GY + 1.5, bz - 0.05), 0.06, 0.06, (0, 1, 0), 6), "t")
    # --- 5. standing mirror (character's left, behind)
    ox, oz = -2.25, 1.9
    for sx in (-1, 1):
        g.add(tube([V(ox + sx * 0.82, GY, oz), V(ox + sx * 0.8, GY + 2.2, oz)], 0.08, 8), "d")
        g.add(rbox((0.18, 0.14, 0.9), V(ox + sx * 0.82, GY + 0.07, oz), 0.04), "d")
        g.add(gem(V(ox + sx * 0.8, GY + 2.3, oz), 0.13, 0.12, (0, 0, -1), 8), "t")
    g.add(loft(V(ox, GY + 0.65, oz), 0.68, 0.1, ((0.34, 0.0), (0.84, 0.35), (1.0, 1.2), (0.84, 2.05), (0.34, 2.4))), "t")
    g.add(loft(V(ox, GY + 0.75, oz - 0.05), 0.57, 0.08, ((0.34, 0.0), (0.84, 0.32), (1.0, 1.1), (0.84, 1.88), (0.34, 2.2))), "M")
    put("TailorProps", g, P, off)


# ---------------------------------------------------------------- build + preview
N["NPCB"].clear()
tailor()
tailor_props()
tailor_scene_props()
N["flush"]()
N["npc_flush"]("Tailor", (0.0, 0.0, 0.0))
for o in N["COLL"].objects:
    if o.type == "MESH" and "_Hair" in o.name:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(22))
        bm.to_mesh(o.data)
        bm.free()
bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=5.2, depth=0.1, location=(0, 0.2, -0.05))
_pad = bpy.context.active_object
_pad.name = "pad_Tailor"
_pad.data.materials.append(mat("pad_Tailor", (0.55, 0.42, 0.34), rough=0.95))
for _c in list(_pad.users_collection):
    _c.objects.unlink(_pad)
N["COLL"].objects.link(_pad)
N["label"]("Pippa - Tailor", (0, -5.3, -0.75), 0.42, mat("dt_lbl", (1.0, 0.86, 0.45), glow=1.0))
N["K"]["setup_world"]()
SC = N["sc"]
bpy.context.window.scene = SC
if SC.camera is None:
    _cam = bpy.data.objects.new("DT_cam", bpy.data.cameras.new("DT_cam"))
    SC.collection.objects.link(_cam)
    SC.camera = _cam
if not any(o.type == "LIGHT" for o in SC.collection.all_objects):
    for _nm, _rot, _e in (("key", (50, 0, -35), 3.2), ("fill", (70, 0, 55), 1.2), ("rim", (60, 0, 165), 2.0)):
        _l = bpy.data.objects.new("DT_" + _nm, bpy.data.lights.new("DT_" + _nm, "SUN"))
        _l.data.energy = _e
        _l.rotation_euler = tuple(math.radians(v) for v in _rot)
        SC.collection.objects.link(_l)
SC.render.fps = A_["FPS"]
SC.frame_start, SC.frame_end = 0, int(round(L * A_["FPS"]))
SC.frame_set(0)


def render(name="front", yaw=0, at=0):
    bpy.context.window.scene = SC
    SC.frame_set(int(at * A_["FPS"]))
    cam = SC.camera
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 12.4
    a = math.radians(yaw)
    cam.location = (-30 * math.sin(a), -30 * math.cos(a), 10.0)
    cam.rotation_euler = (math.radians(76), 0, -a)
    SC.render.resolution_x, SC.render.resolution_y = 1400, 900
    SC.render.filepath = os.path.join(TOUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    return SC.render.filepath


print("[DawnTailor]", len([o for o in SC.objects if o.type == "MESH"]), "meshes")
