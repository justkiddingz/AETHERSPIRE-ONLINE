"""
Aetherspire Online - the five SHOPKEEPERS of the capital Aurelion (user 2026-12-07: "sculpt an NPC for each shop, just the
people, no props" - shown in Blender first). Same standard as town_npcs.py (real R15 character, player's round head,
face_gen face) + the new lock hair (hair_set.py). No held items, no furniture: clothes and worn accessories only.

    Smith     Garrick Emberhart  - royal forge master: charcoal tunic, ember apron, one gold-rimmed pauldron, beard
    Shop      Maribel Thornby    - general store: green bodice, cream blouse and apron, kerchief, ponytail
    Vault     Cedric Vaultmere   - royal vault: white and navy tailcoat, gold epaulettes, top hat, monocle, moustache
    Boutique  Vivienne Rosette   - clothier: plum gown, rose half cape, tilted beret with a rose, measuring tape
    Market    Rashid Goldwind    - world market broker: teal long robe, saffron sash, wrapped turban, half cape

Scene "CapitalPeople". Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/capital_people.py", encoding="utf-8").read())
    render("front"); render("three_quarter", yaw=35)      -> Assets/Blender/Capital/NPC/
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "Capital", "NPC")
os.makedirs(OUT, exist_ok=True)

HSET = {"HSET_NO_RUN": True, "__name__": "hair_set"}
exec(open(os.path.join(SCR, "hair_set.py"), encoding="utf-8").read(), HSET)
_old = bpy.data.scenes.get("CapitalPeople")
if _old:
    for _o in list(_old.collection.all_objects):
        bpy.data.objects.remove(_o, do_unlink=True)
AN = globals().get("AN")
if AN is None:
    AN = {}
    exec(open(os.path.join(SCR, "class_idle_common.py"), encoding="utf-8").read(), AN)
N = {"NPC_MOVES": {}, "AN": AN}
_src = open(os.path.join(SCR, "town_npcs.py"), encoding="utf-8").read().replace('"GT1_SCENE": "TownNPC"', '"GT1_SCENE": "CapitalPeople"')
exec(_src[:_src.index("# ================================================================ build")], N)
bpy.context.window.scene = N["sc"]

V, rbox, tube, gem, panel, prism, ring_band, mirror_x = (N[n] for n in (
    "V", "rbox", "tube", "gem", "panel", "prism", "ring_band", "mirror_x"))
NG, mat, body, put_npc, HEAD, disc = (N[n] for n in ("NG", "mat", "body", "put_npc", "HEAD", "disc"))
HY = HEAD.y


def smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def hair(tag, m, tint, hat=None):
    """a hair_set mesh onto the NPC's head (two tones, crisp ridges).
    hat = {"y": rim height, "tilt": deg about Z, "r": max radius or (x, z) half sizes at the rim, "keep_z": hair behind
    this stays}: the hair is pressed in just under the rim and everything above the rim is removed (the hat covers it)."""
    if hat:
        o = Vector((0, hat["y"], 0))
        n = Matrix.Rotation(math.radians(hat.get("tilt", 0)), 3, "Z") @ Vector((0, 1, 0))
        keep_z, r = hat.get("keep_z", 9.0), hat["r"]
        for p in m.v:
            h = (Vector(p) - o).dot(n)
            if h > -0.2 and p.z < keep_z:
                w = smooth01((h + 0.2) / 0.2)
                if isinstance(r, tuple):
                    p.x += (max(-r[0], min(r[0], p.x)) - p.x) * w
                    p.z += (max(-r[1], min(r[1], p.z)) - p.z) * w
                else:
                    d = math.hypot(p.x, p.z)
                    if d > r:
                        k = 1 + (r / d - 1) * w
                        p.x, p.z = p.x * k, p.z * k
    me = bpy.data.meshes.new("cp_tmp")
    me.from_pydata([Vector(p) for p in m.v], [], m.f)
    for poly, k in zip(me.polygons, m.m):
        poly.material_index = k
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if hat:
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=o, plane_no=n)
        gone = [f for f in bm.faces if (f.calc_center_median() - o).dot(n) > 0.002 and f.calc_center_median().z < keep_z]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.verts.index_update()
    for k in (0, 1):
        used, pts, faces = {}, [], []
        for f in bm.faces:
            if f.material_index != k:
                continue
            idx = []
            for v in f.verts:
                if v.index not in used:
                    used[v.index] = len(pts)
                    pts.append(v.co.copy() + HEAD)
                idx.append(used[v.index])
            faces.append(idx)
        if faces:
            mm = mat("%s_Hair%d" % (tag, k), tuple(c / 255 * (1.0 if k == 0 else 0.8) for c in tint), rough=0.42)
            N["NPCB"].setdefault((tag, "Head", mm.name), [mm, [], False])[1].append((pts, faces, None))
    bm.free()
    bpy.data.meshes.remove(me)


def loft(c, a, b, profile, tilt=0.0, n=28, power=3.2):
    """soft hat shape: rounded-square rings (half sizes a x b, times profile (scale, height)) stacked and capped"""
    R = Matrix.Rotation(math.radians(tilt), 3, "Z")
    c = Vector(c)
    v, f = [], []
    for s_, y in profile:
        for i in range(n):
            t = math.tau * i / n
            cs, sn = math.cos(t), math.sin(t)
            x = a * s_ * math.copysign(abs(cs) ** (2 / power), cs)
            z = b * s_ * math.copysign(abs(sn) ** (2 / power), sn)
            v.append(c + R @ Vector((x, y, z)))
    for r in range(len(profile) - 1):
        for i in range(n):
            j = (i + 1) % n
            f.append([r * n + i, (r + 1) * n + i, (r + 1) * n + j, r * n + j])
    f.append(list(range(n)))
    f.append([(len(profile) - 1) * n + i for i in range(n)][::-1])
    return v, f


def both(g, vf, key):
    g.add(vf, key)
    g.add(mirror_x(vf), key)


def boots(g, key, trim, high=0.5):
    for sx in (-1, 1):
        g.add(rbox((0.84, high, 1.0), V(sx * 0.35, -2.7 + high / 2 + 0.05, 0), 0.06), key)
        g.add(rbox((0.89, 0.08, 1.05), V(sx * 0.35, -2.7 + high + 0.06, 0), 0.03), trim)


def gloves(g, key, cuff, trim):
    for sx in (-1, 1):
        g.add(rbox((0.82, 0.3, 0.96), V(sx * 1.05, -0.78, 0), 0.07), key)
        g.add(rbox((0.9, 0.18, 1.02), V(sx * 1.05, -0.52, 0), 0.04), cuff)
        g.add(rbox((0.93, 0.05, 1.05), V(sx * 1.05, -0.42, 0), 0.02), trim)


def skirt(g, key, trim, bottom, flare, top=-0.58, front_open=0.0):
    """four panels from the belt down; front_open > 0 splits the front"""
    zf, zb = -0.57, 0.57
    if front_open > 0:
        f = panel(V(-0.8, top, zf), V(-front_open, top, zf), V(-0.8 - flare, bottom, zf - flare), V(-front_open - 0.1, bottom, zf - flare), 0.05, 5, 3)
        both(g, f, key)
        both(g, tube([V(-front_open, top, zf - 0.05), V(-front_open - 0.1, bottom, zf - flare - 0.05),
                      V(-0.8 - flare, bottom, zf - flare - 0.05)], 0.032, 6), trim)
    else:
        g.add(panel(V(-0.82, top, zf), V(0.82, top, zf), V(-0.82 - flare, bottom, zf - flare), V(0.82 + flare, bottom, zf - flare),
                    0.05, 5, 6, wave=0.04), key)
        g.add(tube([V(-0.82 - flare, bottom, zf - flare - 0.05), V(0.82 + flare, bottom, zf - flare - 0.05)], 0.035, 6), trim)
    both(g, panel(V(0.82, top, -0.52), V(0.82, top, 0.52), V(0.82 + flare, bottom, -0.52 - flare), V(0.82 + flare, bottom, 0.52 + flare),
                  0.05, 5, 4, wave=0.03), key)
    g.add(panel(V(0.82, top, zb), V(-0.82, top, zb), V(0.82 + flare, bottom, zb + flare), V(-0.82 - flare, bottom, zb + flare),
                0.05, 5, 6, wave=0.04), key)
    g.add(tube([V(0.82 + flare, bottom, zb + flare + 0.05), V(-0.82 - flare, bottom, zb + flare + 0.05)], 0.035, 6), trim)
    both(g, tube([V(0.87 + flare, bottom, -0.55 - flare), V(0.87 + flare, bottom, 0.55 + flare)], 0.035, 6), trim)


# ================================================================ 1. royal forge master
def smith():
    C = {"m": mat("CSm", (0.45, 0.13, 0.08), rough=0.7),             # ember leather apron
         "k": mat("CSk", (0.09, 0.09, 0.12), rough=0.8),             # black leather
         "t": mat("CSt", (0.92, 0.7, 0.28), metal=0.8, rough=0.3),   # gold
         "i": mat("CSi", (0.5, 0.52, 0.58), metal=0.85, rough=0.3),  # steel
         "h": mat("CSh", (0.16, 0.1, 0.08), rough=0.55),             # beard (same as hair)
         "o": mat("CSo", (1.0, 0.45, 0.1), glow=1.2)}                # ember stone
    body("Smith", (0, 0, 0), (0.72, 0.5, 0.36), False, (0.17, 0.18, 0.22), (0.1, 0.11, 0.14), (0.2, 0.17, 0.15),
         (0.11, 0.09, 0.08), face="Cool")
    g = NG().at("LowerTorso")
    TL, TR, BL, BR = V(-0.5, 0.62, -0.55), V(0.5, 0.62, -0.55), V(-0.76, -1.9, -0.62), V(0.76, -1.9, -0.62)
    g.add(panel(TL, TR, BL, BR, 0.06, rows=6, cols=4, bulge=(0, 0, -0.03)), "m")
    g.add(tube([TL + V(0, 0, -0.04), BL + V(0, 0, -0.04), BR + V(0, 0, -0.04), TR + V(0, 0, -0.04), TL + V(0, 0, -0.04)], 0.035, 6), "t")
    g.add(rbox((1.66, 0.26, 1.24), V(0, -0.6, 0), 0.06), "k")                                    # wide belt
    g.add(rbox((0.46, 0.34, 0.09), V(0, -0.6, -0.66), 0.05), "t")
    g.add(gem(V(0, -0.6, -0.73), 0.11, 0.05, (0, 0, -1), 6), "o")
    for sx in (-1, 1):
        g.add(rbox((0.2, 0.46, 0.4), V(sx * 0.9, -0.9, -0.1), 0.06), "k")
    g.at("UpperTorso")
    for sx in (-1, 1):                                                                            # apron straps
        g.add(tube([V(sx * 0.44, 0.62, -0.58), V(sx * 0.62, 0.9, -0.42), V(sx * 0.64, 0.93, 0.35), V(-sx * 0.2, -0.45, 0.56)], 0.045, 6), "k")
        g.add(gem(V(sx * 0.44, 0.6, -0.62), 0.06, 0.04, (0, 0, -1), 6), "t")
    g.add(gem(V(0, 0.22, -0.62), 0.22, 0.06, (0, 0, -1), 4), "t")                                 # royal forge crest
    g.add(gem(V(0, 0.22, -0.68), 0.1, 0.05, (0, 0, -1), 4), "o")
    g.at(None)
    # one big layered pauldron on the left shoulder
    g.add(rbox((0.98, 0.34, 1.12), V(-1.12, 0.8, 0), 0.14, 3), "i")
    g.add(rbox((1.02, 0.07, 1.16), V(-1.12, 0.64, 0), 0.03), "t")
    g.add(rbox((0.9, 0.26, 1.04), V(-1.2, 0.48, 0), 0.08), "i")
    g.add(rbox((0.94, 0.06, 1.08), V(-1.2, 0.36, 0), 0.02), "t")
    g.add(gem(V(-1.12, 0.84, -0.6), 0.1, 0.05, (0, 0, -1), 6), "o")
    for sx in (-1, 1):                                                                            # heavy gauntlets
        g.add(rbox((0.9, 0.56, 1.02), V(sx * 1.05, -0.38, 0), 0.07), "k")
        g.add(rbox((0.94, 0.07, 1.06), V(sx * 1.05, -0.12, 0), 0.03), "t")
        g.add(rbox((0.06, 0.4, 0.6), V(sx * 1.52, -0.38, 0), 0.03), "i")
        g.add(rbox((0.86, 0.34, 0.98), V(sx * 1.05, -0.78, 0), 0.08), "k")
    boots(g, "k", "t", 0.7)
    for sx in (-1, 1):
        g.add(rbox((0.82, 0.28, 0.24), V(sx * 0.35, -2.5, -0.6), 0.07), "i")
    # short boxed beard + moustache
    g.at("Head")
    g.add(rbox((0.86, 0.3, 0.16), V(0, HY - 0.5, -0.57), 0.07), "h")
    g.add(rbox((0.56, 0.2, 0.15), V(0, HY - 0.68, -0.54), 0.07), "h")
    for sx in (-1, 1):
        g.add(rbox((0.14, 0.5, 0.2), V(sx * 0.56, HY - 0.3, -0.5), 0.05), "h")
        g.add(tube([V(sx * 0.02, HY - 0.27, -0.66), V(sx * 0.2, HY - 0.3, -0.66), V(sx * 0.34, HY - 0.4, -0.64)], [0.06, 0.055, 0.015], 6), "h")
    put_npc("Smith", g, C)
    hair("Smith", HSET["spiky"](), (42, 26, 20))


# ================================================================ 2. general store
def shop():
    C = {"m": mat("CPm", (0.17, 0.46, 0.22), rough=0.65),            # leaf green bodice / skirt
         "c": mat("CPc", (0.95, 0.9, 0.78), rough=0.85),             # cream apron, kerchief
         "d": mat("CPd", (0.36, 0.21, 0.11), rough=0.75),            # leather
         "t": mat("CPt", (0.94, 0.72, 0.3), metal=0.75, rough=0.3),  # brass
         "r": mat("CPr", (0.82, 0.2, 0.2), rough=0.6)}               # red ties
    body("Shop", (0, 0, 0), (0.97, 0.8, 0.67), True, (0.96, 0.93, 0.85), (0.76, 0.7, 0.58), (0.36, 0.21, 0.11),
         (0.22, 0.13, 0.07), face="Bright")
    g = NG().at("UpperTorso")
    for sx in (-1, 1):                                                                            # laced bodice
        g.add(rbox((0.56, 0.9, 0.09), V(sx * 0.46, -0.04, -0.53), 0.03), "m")
        g.add(rbox((0.09, 0.9, 1.02), V(sx * 0.8, -0.04, 0), 0.03), "m")
        g.add(tube([V(sx * 0.19, 0.4, -0.59), V(sx * 0.19, -0.5, -0.59)], 0.028, 6), "t")
        g.add(tube([V(sx * 0.5, 0.42, -0.56), V(sx * 0.62, 0.93, -0.3), V(sx * 0.62, 0.93, 0.3), V(sx * 0.5, 0.42, 0.55)], 0.055, 6), "m")
        g.add(rbox((0.94, 0.4, 1.08), V(sx * 1.08, 0.62, 0), 0.18, 3), "c")                        # puffed sleeves
        g.add(rbox((0.92, 0.09, 1.06), V(sx * 1.06, 0.4, 0), 0.03), "m")
    g.add(rbox((1.62, 0.9, 0.09), V(0, -0.04, 0.53), 0.03), "m")
    for k, y in enumerate((0.28, 0.02, -0.24)):
        g.add(tube([V(-0.18, y + 0.12, -0.6), V(0.18, y - 0.12, -0.6)], 0.022, 5), "r")
        g.add(tube([V(0.18, y + 0.12, -0.6), V(-0.18, y - 0.12, -0.6)], 0.022, 5), "r")
    g.add(prism([V(-0.26, 0.93, -0.56), V(0.26, 0.93, -0.56), V(0, 0.62, -0.6)], (0, 0, -1), 0.05), "r")      # neck scarf
    g.at("LowerTorso")
    skirt(g, "m", "t", -1.85, 0.2)
    g.add(panel(V(-0.58, -0.62, -0.66), V(0.58, -0.62, -0.66), V(-0.72, -1.62, -0.84), V(0.72, -1.62, -0.84), 0.05, 4, 4, wave=0.03), "c")  # apron
    g.add(tube([V(-0.72, -1.62, -0.88), V(0.72, -1.62, -0.88)], 0.03, 6), "r")
    for sx in (-1, 1):
        g.add(rbox((0.36, 0.32, 0.07), V(sx * 0.28, -1.08, -0.8), 0.03), "d")                       # apron pockets
        g.add(gem(V(sx * 0.28, -1.0, -0.85), 0.045, 0.03, (0, 0, -1), 6), "t")
    g.add(rbox((1.68, 0.16, 1.24), V(0, -0.56, 0), 0.04), "d")
    g.add(rbox((0.24, 0.22, 0.07), V(0, -0.56, -0.66), 0.04), "t")
    g.add(rbox((0.26, 0.42, 0.36), V(0.98, -0.86, -0.2), 0.12), "d")                                # coin purse
    g.add(rbox((0.28, 0.09, 0.38), V(0.99, -0.68, -0.2), 0.03), "t")
    for sx in (-1, 1):                                                                             # bow at the back
        g.add(tube([V(0, -0.56, 0.68), V(sx * 0.4, -0.4, 0.78), V(sx * 0.46, -0.68, 0.76), V(0, -0.58, 0.7)], 0.05, 6), "c")
        g.add(tube([V(0, -0.58, 0.7), V(sx * 0.26, -1.25, 0.9)], [0.07, 0.04], 6), "c")
    g.at(None)
    for sx in (-1, 1):
        g.add(rbox((0.86, 0.14, 1.0), V(sx * 1.05, -0.5, 0), 0.04), "c")
    boots(g, "d", "t", 0.5)
    g.at("Head")
    # kerchief tied over the crown, knot with two ends on the right
    g.add(loft(V(0, HY + 0.44, 0.02), 0.82, 0.84, ((1.0, 0.0), (1.02, 0.14), (0.96, 0.3), (0.8, 0.43), (0.52, 0.52), (0.18, 0.56))), "c")
    g.add(loft(V(0, HY + 0.44, 0.02), 0.85, 0.87, ((0.99, -0.02), (1.01, 0.04), (0.99, 0.11))), "r")
    g.add(gem(V(0.84, HY + 0.48, 0.1), 0.15, 0.1, (1, 0, 0), 6), "r")
    for a, b in (((0.84, 0.44, 0.16), (1.02, 0.02, 0.34)), ((0.84, 0.46, 0.06), (1.1, 0.16, -0.08))):
        g.add(tube([V(a[0], HY + a[1], a[2]), V(b[0], HY + b[1], b[2])], [0.09, 0.025], 6), "r")
    put_npc("Shop", g, C)
    hair("Shop", HSET["ponytail"](), (168, 92, 44), {"y": 0.47, "r": (0.76, 0.78), "keep_z": 0.84})


# ================================================================ 3. royal vault
def vault():
    C = {"w": mat("CVw", (0.9, 0.9, 0.93), rough=0.6),               # white coat
         "n": mat("CVn", (0.07, 0.1, 0.3), rough=0.6),               # navy
         "t": mat("CVt", (0.93, 0.71, 0.27), metal=0.85, rough=0.28),  # gold
         "d": mat("CVd", (0.06, 0.06, 0.08), rough=0.45),            # black shoes
         "g": mat("CVg", (0.8, 0.92, 1.0), rough=0.05, glow=0.2),    # monocle glass
         "h": mat("CVh", (0.76, 0.78, 0.84), rough=0.5),             # silver moustache
         "b": mat("CVb", (0.15, 0.55, 0.85), rough=0.1, glow=0.4)}   # sapphire
    body("Vault", (0, 0, 0), (0.9, 0.69, 0.55), True, (0.95, 0.94, 0.9), (0.72, 0.71, 0.68), (0.08, 0.1, 0.24),
         (0.05, 0.06, 0.16), face="Calm")
    g = NG().at("UpperTorso")
    for sx in (-1, 1):
        g.add(rbox((0.54, 1.24, 0.1), V(sx * 0.52, 0.16, -0.53), 0.03), "w")
        g.add(rbox((0.1, 1.24, 1.02), V(sx * 0.8, 0.16, 0), 0.03), "w")
        g.add(prism([V(sx * 0.22, 0.86, -0.6), V(sx * 0.66, 0.86, -0.6), V(sx * 0.28, 0.12, -0.6)], (0, 0, -1), 0.06), "n")   # lapels
        g.add(tube([V(sx * 0.24, 0.86, -0.66), V(sx * 0.27, 0.12, -0.66), V(sx * 0.66, 0.86, -0.66)], 0.022, 5), "t")
        for y in (0.0, -0.3):
            g.add(gem(V(sx * 0.4, y, -0.6), 0.065, 0.04, (0, 0, -1), 8), "t")
    g.add(rbox((1.62, 1.24, 0.1), V(0, 0.16, 0.53), 0.03), "w")
    g.add(rbox((0.46, 1.1, 0.07), V(0, 0.14, -0.5), 0.03), "n")                                     # waistcoat
    for y in (0.1, -0.14, -0.38):
        g.add(gem(V(0, y, -0.55), 0.04, 0.03, (0, 0, -1), 6), "t")
    g.add(prism([V(-0.22, 0.92, -0.56), V(0.22, 0.92, -0.56), V(0, 0.46, -0.58)], (0, 0, -1), 0.06), "w")  # cravat
    g.add(gem(V(0, 0.74, -0.63), 0.09, 0.05, (0, 0, -1), 6), "b")
    for sx in (-1, 1):                                                                              # epaulettes with fringe
        g.add(rbox((0.92, 0.14, 1.04), V(sx * 1.1, 0.86, 0), 0.06), "t")
        g.add(rbox((0.6, 0.1, 0.66), V(sx * 1.1, 0.96, 0), 0.04), "n")
        for k in range(7):
            z = -0.42 + k * 0.14
            g.add(tube([V(sx * 1.55, 0.84, z), V(sx * 1.58, 0.56, z)], [0.035, 0.025], 5), "t")
    g.add(tube([V(-0.62, 0.7, -0.62), V(-0.3, 0.36, -0.66), V(0.0, 0.3, -0.67), V(0.3, 0.2, -0.64), V(0.34, -0.1, -0.62)], 0.022, 5), "t")  # watch chain
    g.at("LowerTorso")
    g.add(rbox((1.66, 0.2, 1.22), V(0, -0.58, 0), 0.04), "n")
    g.add(gem(V(0, -0.58, -0.64), 0.12, 0.05, (0, 0, -1), 4), "t")
    # tailcoat: two long tails at the back, short flaps on the sides
    tails = panel(V(0.06, -0.62, 0.58), V(0.84, -0.62, 0.58), V(0.14, -2.05, 0.82), V(0.8, -2.2, 0.8), 0.05, 5, 3)
    both(g, tails, "w")
    both(g, tube([V(0.06, -0.62, 0.62), V(0.14, -2.05, 0.87), V(0.8, -2.2, 0.85), V(0.84, -0.62, 0.62)], 0.03, 6), "t")
    side_ = panel(V(0.84, -0.62, -0.2), V(0.84, -0.62, 0.52), V(0.9, -1.1, -0.24), V(0.92, -1.45, 0.6), 0.05, 3, 3)
    both(g, side_, "w")
    both(g, tube([V(0.89, -0.62, -0.22), V(0.94, -1.1, -0.26), V(0.96, -1.45, 0.62)], 0.028, 5), "t")
    for sx in (-1, 1):
        g.add(gem(V(sx * 0.3, -0.72, 0.68), 0.07, 0.04, (0, 0, 1), 8), "t")
    g.at(None)
    gloves(g, "w", "n", "t")
    for sx in (-1, 1):                                                                              # gold stripe + polished shoes
        g.add(rbox((0.05, 1.5, 0.12), V(sx * 0.77, -1.5, 0), 0.01), "t")
    boots(g, "d", "w", 0.38)
    g.at("Head")
    top = HY + 0.56
    g.add(disc(V(0, top, 0.02), 0.92, 0.07, 20), "n")
    g.add(tube([V(0, top, 0.02), V(0, top + 0.82, 0.02)], [0.56, 0.62], 16), "n")
    g.add(tube([V(0, top + 0.06, 0.02), V(0, top + 0.24, 0.02)], [0.595, 0.605], 16), "t")
    g.add(disc(V(0, top + 0.83, 0.02), 0.62, 0.04, 16), "n")
    g.add(gem(V(0, top + 0.16, -0.61), 0.1, 0.05, (0, 0, -1), 6), "b")
    gy, gz = HY + 0.02, -0.7
    g.add(ring_band(V(0.27, gy, gz), 0.17, 0.03, 14, "z"), "t")                                     # monocle
    g.add(tube([V(0.27, gy, gz - 0.01), V(0.27, gy, gz + 0.01)], 0.15, 14), "g")
    g.add(tube([V(0.38, gy - 0.12, gz), V(0.52, gy - 0.42, -0.66), V(0.5, gy - 0.9, -0.56)], 0.014, 4), "t")
    for sx in (-1, 1):                                                                              # curled moustache
        g.add(tube([V(sx * 0.02, HY - 0.3, -0.66), V(sx * 0.22, HY - 0.34, -0.67), V(sx * 0.38, HY - 0.28, -0.65),
                    V(sx * 0.42, HY - 0.18, -0.63)], [0.065, 0.055, 0.03, 0.012], 6), "h")
    put_npc("Vault", g, C)
    hair("Vault", HSET["side_swept"](), (190, 194, 208), {"y": 0.545, "r": 0.84})


# ================================================================ 4. clothier
def boutique():
    C = {"m": mat("CBm", (0.34, 0.1, 0.4), rough=0.55),              # plum gown
         "r": mat("CBr", (0.86, 0.26, 0.5), rough=0.55),             # rose
         "c": mat("CBc", (0.97, 0.9, 0.92), rough=0.8),              # lace
         "t": mat("CBt", (0.95, 0.74, 0.38), metal=0.8, rough=0.28),  # gold
         "d": mat("CBd", (0.14, 0.06, 0.16), rough=0.6),             # dark plum
         "y": mat("CBy", (1.0, 0.86, 0.35), rough=0.7),              # measuring tape
         "g": mat("CBg", (0.2, 0.55, 0.3), rough=0.7)}               # rose leaves
    body("Boutique", (0, 0, 0), (0.98, 0.82, 0.72), True, (0.34, 0.1, 0.4), (0.2, 0.06, 0.26), (0.14, 0.06, 0.16),
         (0.1, 0.04, 0.12), face="Bright")
    g = NG().at("UpperTorso")
    g.add(rbox((1.62, 0.86, 0.09), V(0, -0.06, -0.53), 0.03), "m")
    g.add(rbox((1.62, 0.86, 0.09), V(0, -0.06, 0.53), 0.03), "m")
    for sx in (-1, 1):
        g.add(rbox((0.09, 0.86, 1.02), V(sx * 0.8, -0.06, 0), 0.03), "m")
        g.add(tube([V(sx * 0.7, 0.38, -0.6), V(sx * 0.2, 0.2, -0.61), V(0, 0.36, -0.62)], 0.032, 6), "t")      # sweetheart neckline
        g.add(tube([V(sx * 0.34, 0.2, -0.6), V(sx * 0.14, -0.5, -0.6)], 0.025, 5), "t")
    for k in range(6):                                                                              # lace collar
        x = -0.55 + k * 0.22
        g.add(prism([V(x - 0.11, 0.94, -0.55), V(x + 0.11, 0.94, -0.55), V(x, 0.68, -0.58)], (0, 0, -1), 0.04), "c")
    g.add(rbox((0.8, 0.1, 0.9), V(0, 0.98, 0), 0.04), "d")                                            # choker
    g.add(gem(V(0, 0.95, -0.48), 0.09, 0.05, (0, 0, -1), 6), "r")
    # measuring tape round the neck, both ends hanging
    for sx, end in ((-1, -0.55), (1, -0.15)):
        g.add(tube([V(0, 0.98, 0.52), V(sx * 0.5, 0.97, 0.2), V(sx * 0.52, 0.9, -0.5), V(sx * 0.46, 0.3, -0.66), V(sx * 0.5, end, -0.66)], 0.045, 4), "y")
        for k in range(5):
            g.add(rbox((0.09, 0.018, 0.02), V(sx * (0.46 + 0.008 * k), 0.24 - k * 0.1, -0.71), 0.004), "d")
    # rose half cape over the left shoulder
    g.add(rbox((1.06, 0.16, 1.16), V(-0.98, 0.93, 0), 0.07), "r")
    g.add(panel(V(-1.5, 0.9, -0.58), V(-0.5, 0.9, -0.62), V(-1.78, -0.3, -0.66), V(-0.9, 0.1, -0.7), 0.05, 4, 4, wave=0.04), "r")
    g.add(panel(V(0.1, 0.9, 0.62), V(-1.5, 0.9, 0.58), V(-0.1, -1.5, 0.78), V(-1.75, -1.1, 0.7), 0.05, 6, 5, wave=0.06), "r")
    g.add(tube([V(-1.78, -0.3, -0.7), V(-0.9, 0.1, -0.75)], 0.032, 6), "t")
    g.add(tube([V(-0.1, -1.5, 0.84), V(-1.75, -1.1, 0.76)], 0.032, 6), "t")
    g.add(gem(V(-0.52, 0.86, -0.68), 0.14, 0.06, (0, 0, -1), 8), "t")
    for sx in (-1, 1):                                                                               # flared sleeve ends
        g.add(rbox((1.0, 0.3, 1.14), V(sx * 1.06, -0.4, 0), 0.12, 3, taper=(0.82, 0.82)), "m")
        g.add(rbox((1.04, 0.08, 1.18), V(sx * 1.06, -0.55, 0), 0.03), "c")
        g.add(rbox((0.82, 0.28, 0.96), V(sx * 1.05, -0.78, 0), 0.07), "d")
    g.at("LowerTorso")
    skirt(g, "m", "t", -2.35, 0.42, front_open=0.2)
    g.add(panel(V(-0.3, -0.62, -0.54), V(0.3, -0.62, -0.54), V(-0.46, -2.28, -0.84), V(0.46, -2.28, -0.84), 0.04, 6, 3, wave=0.04), "c")   # lace underskirt
    g.add(rbox((1.68, 0.24, 1.24), V(0, -0.56, 0), 0.06), "r")                                        # sash
    for k in range(5):                                                                               # fabric rose on the hip
        a = k * math.tau / 5
        g.add(gem(V(0.62 + math.cos(a) * 0.13, -0.58 + math.sin(a) * 0.13, -0.68), 0.11, 0.06, (0, 0, -1), 6), "r")
    g.add(gem(V(0.62, -0.58, -0.75), 0.08, 0.06, (0, 0, -1), 6), "t")
    g.at(None)
    boots(g, "d", "t", 0.4)
    g.at("Head")
    # tilted beret with a rose and a feather
    tilt = Matrix.Rotation(math.radians(-14), 3, "Z")
    c = V(0.04, HY + 0.64, 0.02)

    def hat(vf, k):
        v, f = vf
        g.add(([c + tilt @ (Vector(p) - c) for p in v], f), k)

    hat(loft(c + V(0, -0.15, 0), 0.81, 0.83, ((0.98, -0.03), (1.0, 0.06), (0.99, 0.13))), "d")
    hat(loft(c + V(0.08, -0.05, 0), 0.9, 0.89, ((0.92, 0.0), (1.07, 0.09), (1.08, 0.2), (0.94, 0.32), (0.66, 0.4), (0.24, 0.44))), "m")
    hat(gem(c + V(0.08, 0.41, 0), 0.09, 0.09, (0, 1, 0), 6), "d")
    for k in range(5):
        a = k * math.tau / 5
        hat(gem(c + V(0.64 + math.cos(a) * 0.14, 0.02 + math.sin(a) * 0.14, -0.86), 0.12, 0.07, (0, 0, -1), 6), "r")
    hat(gem(c + V(0.64, 0.02, -0.94), 0.08, 0.06, (0, 0, -1), 6), "t")
    hat(gem(c + V(0.88, -0.04, -0.85), 0.12, 0.04, (0, 0, -1), 4), "g")
    hat(tube([c + V(0.74, 0.1, -0.8), c + V(1.06, 0.5, -0.3), c + V(1.02, 0.84, 0.3), c + V(0.8, 0.94, 0.85)], [0.03, 0.1, 0.09, 0.015], 6), "c")
    for sx in (-1, 1):
        g.add(gem(V(sx * 0.68, HY - 0.34, -0.02), 0.08, 0.1, (sx, 0, 0), 6), "t")                       # earrings
    put_npc("Boutique", g, C)
    hair("Boutique", HSET["waves"](), (232, 192, 126), {"y": 0.53, "tilt": -14, "r": (0.75, 0.77)})


# ================================================================ 5. world market broker
def market():
    C = {"m": mat("CMm", (0.03, 0.4, 0.42), rough=0.6),              # teal robe
         "d": mat("CMd", (0.02, 0.2, 0.24), rough=0.65),             # dark teal
         "s": mat("CMs", (0.95, 0.56, 0.1), rough=0.65),             # saffron
         "c": mat("CMc", (0.95, 0.91, 0.8), rough=0.8),              # turban cloth
         "t": mat("CMt", (0.93, 0.71, 0.27), metal=0.85, rough=0.28),  # gold
         "l": mat("CMl", (0.34, 0.19, 0.1), rough=0.75),             # leather
         "r": mat("CMr", (0.85, 0.1, 0.16), rough=0.1, glow=0.3),    # ruby
         "b": mat("CMb", (0.2, 0.55, 0.9), rough=0.15, glow=0.3),    # globe blue
         "h": mat("CMh", (0.07, 0.05, 0.05), rough=0.55)}            # beard
    body("Market", (0, 0, 0), (0.66, 0.45, 0.31), True, (0.95, 0.91, 0.8), (0.74, 0.69, 0.58), (0.35, 0.2, 0.1),
         (0.22, 0.12, 0.06), face="Calm")
    g = NG().at("UpperTorso")
    for sx in (-1, 1):                                                                                # wrapped robe
        g.add(rbox((0.5, 1.24, 0.1), V(sx * 0.54, 0.16, -0.53), 0.03), "m")
        g.add(rbox((0.1, 1.24, 1.02), V(sx * 0.8, 0.16, 0), 0.03), "m")
        g.add(tube([V(sx * 0.44, 0.9, -0.61), V(-sx * 0.1, -0.1, -0.62 - 0.01 * sx)], 0.075, 6), "s")    # crossed collar bands
    g.add(rbox((1.62, 1.24, 0.1), V(0, 0.16, 0.53), 0.03), "m")
    g.add(tube([V(-0.55, 0.88, -0.56), V(-0.3, 0.42, -0.68), V(0, 0.28, -0.7), V(0.3, 0.42, -0.68), V(0.55, 0.88, -0.56)], 0.028, 6), "t")
    g.add(tube([V(0, 0.18, -0.66), V(0, 0.18, -0.74)], 0.19, 16), "t")                                   # globe medallion
    g.add(gem(V(0, 0.18, -0.76), 0.14, 0.09, (0, 0, -1), 10), "b")
    g.add(ring_band(V(0, 0.18, -0.8), 0.15, 0.018, 14, "z"), "t")
    # half cape over the right shoulder, held by a gold chain
    g.add(rbox((1.06, 0.16, 1.16), V(0.98, 0.93, 0), 0.07), "d")
    g.add(panel(V(1.5, 0.92, 0.6), V(0.0, 0.92, 0.64), V(1.8, -1.6, 0.76), V(0.1, -1.3, 0.8), 0.05, 6, 5, wave=0.05), "d")
    g.add(panel(V(1.54, 0.9, -0.5), V(1.54, 0.9, 0.56), V(1.78, -0.7, -0.4), V(1.8, -1.55, 0.7), 0.05, 5, 4, wave=0.04), "d")
    g.add(tube([V(1.82, -1.6, 0.8), V(0.1, -1.3, 0.85)], 0.035, 6), "t")
    g.add(tube([V(0.62, 0.9, -0.6), V(0.2, 0.62, -0.7), V(-0.5, 0.82, -0.6)], 0.03, 6), "t")
    g.at("LowerTorso")
    skirt(g, "m", "t", -2.3, 0.26, front_open=0.1)
    g.add(rbox((1.72, 0.4, 1.28), V(0, -0.52, 0), 0.1), "s")                                            # wide sash
    g.add(rbox((1.76, 0.07, 1.32), V(0, -0.52, 0), 0.02), "t")
    g.add(panel(V(-0.5, -0.66, -0.7), V(-0.12, -0.66, -0.7), V(-0.62, -1.7, -0.9), V(-0.2, -1.62, -0.9), 0.05, 4, 2), "s")  # sash tail
    g.add(tube([V(-0.62, -1.7, -0.94), V(-0.2, -1.62, -0.94)], 0.035, 6), "t")
    g.add(rbox((0.34, 0.46, 0.4), V(-0.98, -0.88, -0.15), 0.14), "l")                                    # trader's purse
    g.add(rbox((0.36, 0.09, 0.42), V(-0.99, -0.68, -0.15), 0.03), "t")
    g.add(gem(V(-1.17, -0.9, -0.15), 0.09, 0.05, (-1, 0, 0), 8), "t")
    g.at(None)
    for sx in (-1, 1):                                                                                 # broad sleeve cuffs, rings
        g.add(rbox((0.98, 0.36, 1.12), V(sx * 1.06, -0.36, 0), 0.1), "m")
        g.add(rbox((1.02, 0.1, 1.16), V(sx * 1.06, -0.55, 0), 0.03), "s")
        g.add(rbox((0.86, 0.1, 1.0), V(sx * 1.05, -0.68, 0), 0.03), "t")
    boots(g, "l", "t", 0.44)
    for sx in (-1, 1):                                                                                 # curled toes
        g.add(tube([V(sx * 0.35, -2.56, -0.5), V(sx * 0.35, -2.54, -0.76), V(sx * 0.35, -2.36, -0.82)], [0.13, 0.09, 0.025], 8), "l")
    g.at("Head")
    # wrapped turban: a solid dome of overlapping rounded wraps, saffron band, jewel and short feather
    g.add(loft(V(0, HY + 0.46, 0.02), 0.83, 0.85, ((0.98, 0.0), (1.05, 0.14), (1.02, 0.34), (0.94, 0.5), (0.74, 0.66), (0.44, 0.76), (0.14, 0.8))), "c")
    for y, tilt, scale, key, th in ((0.62, -9, 1.07, "c", 0.19), (0.84, 10, 1.0, "c", 0.18), (0.72, -9, 1.09, "s", 0.07), (0.95, 10, 0.98, "s", 0.06),
                                    (1.04, -7, 0.86, "c", 0.15)):
        g.add(loft(V(0, HY + y, 0.02), 0.83 * scale, 0.85 * scale, ((0.95, -th / 2), (1.02, 0.0), (0.95, th / 2)), tilt), key)
    g.add(gem(V(0, HY + 0.72, -0.86), 0.18, 0.07, (0, 0, -1), 6), "t")
    g.add(gem(V(0, HY + 0.72, -0.93), 0.11, 0.07, (0, 0, -1), 6), "r")
    g.add(tube([V(0, HY + 0.88, -0.84), V(0.04, HY + 1.36, -0.78), V(0.14, HY + 1.62, -0.5)], [0.05, 0.1, 0.015], 6), "c")
    g.add(panel(V(0.36, HY + 0.52, 0.84), V(-0.1, HY + 0.52, 0.88), V(0.42, HY - 0.75, 0.9), V(-0.02, HY - 0.9, 0.92), 0.05, 5, 3, wave=0.04), "c")
    # neat pointed beard
    g.add(rbox((0.7, 0.2, 0.14), V(0, HY - 0.5, -0.57), 0.06), "h")
    g.add(prism([V(-0.22, HY - 0.56, -0.6), V(0.22, HY - 0.56, -0.6), V(0, HY - 0.92, -0.56)], (0, 0, -1), 0.14), "h")
    for sx in (-1, 1):
        g.add(rbox((0.1, 0.44, 0.16), V(sx * 0.58, HY - 0.28, -0.48), 0.04), "h")
        g.add(tube([V(sx * 0.02, HY - 0.28, -0.66), V(sx * 0.2, HY - 0.32, -0.66), V(sx * 0.34, HY - 0.46, -0.63)], [0.05, 0.045, 0.012], 6), "h")
        g.add(ring_band(V(sx * 0.68, HY - 0.36, -0.02), 0.1, 0.025, 10, "x"), "t")
    put_npc("Market", g, C)
    hair("Market", HSET["curtain"](), (26, 20, 20), {"y": 0.52, "r": (0.77, 0.79)})


# ================================================================ hand props + the pose that shows them
exec(open(os.path.join(SCR, "capital_people_props.py"), encoding="utf-8").read())
if not globals().get("REST_POSE"):                                     # REST_POSE = export for the game
    N["NPC_MOVES"].update(globals().get("NPC_MOVES") or hold_moves())  # idles override the still pose

# ================================================================ build + preview
FIGS = (("Smith", smith, "Garrick - Blacksmith"), ("Shop", shop, "Maribel - General Store"), ("Vault", vault, "Cedric - Vault"),
        ("Boutique", boutique, "Vivienne - Clothier"), ("Market", market, "Rashid - World Market"))
GAP = 5.0
for i, (tag, fn, title) in enumerate(FIGS):
    off = (i * GAP, 0.0, 0.0)
    before = set(N["COLL"].objects)
    N["NPCB"].clear()
    fn()
    make_props(tag)
    N["npc_flush"](tag, off)
    for o in set(N["COLL"].objects) - before:
        o["fig"] = i
        o["pivot"] = off[0]
        if "_Hair" in o.name:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.normal_update()
            for f in bm.faces:
                f.smooth = True
            for e in bm.edges:
                e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(22))
            bm.to_mesh(o.data)
            bm.free()
    N["label"](title, (off[0], 0, -0.75), 0.36, mat("cp_lbl", (1.0, 0.86, 0.45), glow=1.0))
N["K"]["setup_world"]()
SC = N["sc"]
if SC.camera is None:
    _cam = bpy.data.objects.new("CP_cam", bpy.data.cameras.new("CP_cam"))
    SC.collection.objects.link(_cam)
    SC.camera = _cam
if not any(o.type == "LIGHT" for o in SC.collection.all_objects):
    for _nm, _rot, _e in (("key", (50, 0, -35), 3.2), ("fill", (70, 0, 55), 1.2), ("rim", (60, 0, 165), 2.0)):
        _l = bpy.data.objects.new("CP_" + _nm, bpy.data.lights.new("CP_" + _nm, "SUN"))
        _l.data.energy = _e
        _l.rotation_euler = tuple(math.radians(v) for v in _rot)
        SC.collection.objects.link(_l)


if not globals().get("NPC_MOVES"):                      # still pose: drop the keys so render() can turn the figures
    SC.frame_set(0)
    bpy.context.view_layer.update()
    for _o in [o for o in SC.collection.all_objects if "fig" in o]:
        _m = _o.matrix_world.copy()
        _o.animation_data_clear()
        _o.matrix_world = _m


def render(name="front", yaw=0):
    bpy.context.window.scene = SC
    objs = [o for o in SC.collection.all_objects if "fig" in o]
    R = Matrix.Rotation(math.radians(yaw), 4, "Z")
    base = {o: o.matrix_world.copy() for o in objs}
    for o in objs:
        c = Vector((o["pivot"], 0, 0))
        o.matrix_world = Matrix.Translation(c) @ R @ Matrix.Translation(-c) @ base[o]
    cam = SC.camera
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = GAP * len(FIGS) + 1.4
    cam.location = (GAP * (len(FIGS) - 1) / 2, -40, 2.7)
    cam.rotation_euler = (math.radians(90), 0, 0)
    SC.render.resolution_x, SC.render.resolution_y = 2000, 680
    SC.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    for o in objs:
        o.matrix_world = base[o]
    return SC.render.filepath


print("[CapitalPeople]", len([o for o in SC.objects if o.type == "MESH"]), "meshes")
