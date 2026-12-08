"""
All hairstyles rebuilt with the Silver technique (user 2026-12-07: "very good, now improve the hairstyles we already
have with the same technique, and keep this one too"). Old versions: hair_gen.py (12 styles). New list = Silver + 12.
Every lock = one ridged leaf ribbon (hair_silver.lock); layers: cap -> back drape -> crown layer -> sides -> bangs ->
loose strands / tufts / ties. Space = Roblox head-local (see hair_silver.py).
Run inside Blender: scene "HairSet" = all 13 on the real character. render_sheets() writes Assets/Blender/Hair/set_*.png
"""
import math
import os
import random

import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
HS = {"HS_NO_RUN": True, "__name__": "hair_silver"}
exec(open(os.path.join(SCR, "hair_silver.py"), encoding="utf-8").read(), HS)
surf, lock, Mesh, C, OUT = HS["surf"], HS["lock"], HS["Mesh"], HS["C"], HS["OUT"]


def rng(seed):
    r = random.Random(seed)
    return lambda a: (r.random() * 2 - 1) * a


def wrap(a):
    return ((a + 180) % 360) - 180


def behind(pts):
    """long hair hangs behind the shoulders, never through the torso"""
    for p in pts:
        if p.y < -0.5:
            k = min(1.0, (-0.5 - p.y) / 0.25)
            p.z = max(p.z, p.z + (0.56 - p.z) * k)
    return pts


def lk(m, keys, w, n=14, **kw):
    """keys = (phi, y, lift[, fluff])"""
    lock(m, behind([surf(*k) for k in keys]), w, n=n, **kw)


# ------------------------------------------------------------------ building blocks
def drape(m, phi, end, w, flick=0.12, sway=0.0, lift=0.09, wave=0.0, n=14):
    """a lock hanging from the crown down the back / side; `flick` kicks the tip out (negative = curls in)"""
    d = wrap(phi - 180)
    keys = [(180 + d * 0.35, 0.67, 0.02), (180 + d * 0.8, 0.42, lift * 0.8)]
    steps = max(2, int((0.42 - end) / 0.42))
    for i in range(1, steps + 1):
        t = i / (steps + 1)
        y = 0.42 + (end - 0.42) * t
        keys.append((phi + sway * t + wave * (1 if i % 2 else -1), y, lift + (0.02 if i % 2 and wave else 0)))
    keys.append((phi + sway, end + 0.12, max(0.0, lift * 0.5 + flick * 0.35)))
    keys.append((phi + sway + math.copysign(5, d or 1) * (1 if flick > 0 else -1), end, max(-0.04, lift * 0.4 + flick)))
    lk(m, keys, w, n=max(n, 10 + steps * 3))


def layer(m, phi, end, w, lift=0.15, sway=0.0):
    """shorter lock from the very top, over the drape (volume)"""
    d = wrap(phi - 180)
    lk(m, [(180 + d * 0.2, 0.69, 0.03), (180 + d * 0.65, 0.47, lift * 0.85), (phi - sway * 0.5, (0.47 + end) / 2, lift),
           (phi, end + 0.14, lift * 0.8), (phi + sway, end, lift + 0.02)], w, n=12)


def bang(m, root, phi, y, w, lift=0.14, bow=0.115, root_y=0.665, mid=0.55):
    """a lock from the top that falls over the forehead to (phi, y)"""
    d = wrap(phi - root)
    lk(m, [(root, root_y, 0.015), (root + d * 0.3, min(0.665, y + (0.665 - y) * 0.82), bow),
           (root + d * mid, y + (0.665 - y) * 0.42, bow), (phi - d * 0.06, y + 0.05, lift * 0.8), (phi, y, lift)], w, n=13,
       root=0.35)


def roots(m, part=0.0, reach=34, drop=0.43, w=0.15):
    """both sides of a parting overlap, so the parting is a crease in hair and never a hole"""
    for s in (-1, 1):
        lock(m, [surf(part - s * 4, 0.665, 0.03), surf(part + s * 5, 0.62, 0.045, 0.75), surf(part + s * 17, 0.54, 0.05, 0.35),
                 surf(part + s * reach, drop, 0.06, 0.15), surf(part + s * (reach + 18), drop - 0.13, 0.09, 0.0)],
             w, n=12, root=0.8)
        lock(m, [surf(part, 0.66, 0.02), surf(part + s * 4, 0.57, 0.03, 0.5), surf(part + s * 11, 0.50, 0.045, 0.1),
                 surf(part + s * 24, 0.40, 0.075, 0.0)], w * 0.57, n=9, root=0.7)


def side(m, s, p0, y0, p1, y1, p2, y2, p3, y3, w, flick=0.18, lift=0.10, n=14):
    """side lock swept from the top front, back and down over the ear"""
    lk(m, [(s * p0, y0, 0.03), (s * p1, y1, lift), (s * p2, y2, lift + 0.01), (s * (p3 - 9), y3 + 0.03, max(0.02, flick * 0.55)),
           (s * p3, y3 + 0.05, flick + 0.05)], w, n=n)


def strand(m, p0, p1, y1, p2, y2, p3, y3, w, lift=0.14):
    """a thin loose strand"""
    lk(m, [(p0, 0.665, 0.03), (p1, y1, lift), (p2, y2, lift), (p3, y3, lift - 0.03)], w, n=10, root=0.5, thick=0.5)


def tuft(m, p0, p1, y1, p2, y2, w, lift=0.2):
    """short airy lock lifting off the top"""
    lk(m, [(p0, 0.66, 0.03), (p1, y1, lift * 0.55), (p2, y2, lift)], w, n=9, root=0.5)


def ahoge(m, lean=-1.0, size=1.0):
    base = Vector((0.03, 0.94, 0.08))
    lock(m, [base + Vector(v) * size for v in ((0, 0, 0), (0.02, 0.22, -0.03), (-0.10 * -lean, 0.31, -0.19),
                                                (-0.19 * -lean, 0.22, -0.32), (-0.19 * -lean, 0.11, -0.38))],
         0.042 * size, n=12, root=0.8, belly=0.3, thick=0.4, face=Vector((0.4, 0.2, 1)))


def spike(m, phi, y, direction, length, w, bend=(0, 0, 0)):
    base = surf(phi, y, -0.02)
    d = Vector(direction).normalized()
    b = Vector(bend)
    pts = [base, base + d * length * 0.4 + b * 0.15, base + d * length * 0.75 + b * 0.5, base + d * length + b]
    start = len(m.m)
    lock(m, pts, w * 0.84, n=9, root=0.95, belly=0.12, thick=0.85, face=(base - C))
    m.m[start:] = [0] * (len(m.m) - start)


def tail(m, J, tie, out, length, n_locks=11, spread=0.15, w=0.16, curl=0.18):
    """a ponytail: ridged locks from one tie, swelling out then gathering into points"""
    tie, out = Vector(tie), Vector(out).normalized()
    perp = out.cross(Vector((0, 1, 0)))
    if perp.length < 1e-3:
        perp = Vector((1, 0, 0))
    perp.normalize()
    other = out.cross(perp).normalized()
    for i in range(n_locks):
        a = math.tau * i / n_locks
        off = (perp * math.cos(a) + other * math.sin(a))
        r = spread * (1.0 if i % 2 else 0.6)
        ln = length * (0.78 + 0.11 * (i % 3)) + J(0.05)
        pts = [tie + off * r * 0.25,
               tie + out * 0.30 + off * r * 1.2 + Vector((0, -ln * 0.12, 0)),
               tie + out * 0.40 + off * r * 1.7 + Vector((0, -ln * 0.45, 0)),
               tie + out * 0.34 + off * r * 1.4 + Vector((0, -ln * 0.75, 0)),
               tie + out * (0.34 + curl) + off * r * 1.1 + Vector((0, -ln, 0))]
        lock(m, pts, w + J(0.015), n=16, root=0.55, face=off + out * 0.4)
    for i in range(7):  # the tie itself
        a = math.tau * i / 7
        off = (perp * math.cos(a) + other * math.sin(a)) * 0.09
        lock(m, [tie + off - out * 0.05, tie + off * 1.35 + out * 0.04, tie + off + out * 0.13], 0.055, mat=1, n=5,
             root=0.9, face=off)


def ear(m, s):
    """cat-ear shaped tuft"""
    base = surf(s * 90, 0.60, 0.0)
    base.x = s * 0.38
    base.y, base.z = 0.84, 0.0
    tip = base + Vector((s * 0.17, 0.38, 0.02))
    for dx, dz, w in ((-0.14, 0.0, 0.10), (0.10, 0.02, 0.10), (-0.02, -0.07, 0.13), (-0.02, 0.09, 0.12)):
        b = base + Vector((s * dx, -0.08, dz))
        lock(m, [b, b.lerp(tip, 0.5) + Vector((s * dx * 0.2, 0.02, dz * 0.3)), tip], w, n=8, root=0.9, belly=0.25,
             face=Vector((0, 0.1, dz if dz else -1)))


def fringe(m, J, spec, root=0.0):
    """spec: (end phi, end y, half width)"""
    for k, (phi, y, w) in enumerate(spec):
        bang(m, root + (phi - root) * 0.18, phi, y + J(0.015), w, lift=0.12 + 0.015 * (k % 3), bow=0.105 + 0.014 * (k % 3))


def crown_fill(m, J, lift=0.07, end=0.25, w=0.17, skip=52, step=30):
    """short layer all round the top so the cap never shows between locks"""
    for phi in range(-180, 180, step):
        if abs(phi) < skip:
            continue
        layer(m, phi % 360, end + J(0.06), w, lift=lift, sway=J(6))


# ------------------------------------------------------------------ styles
def fluffy():
    J, m = rng(11), Mesh()
    HS["skull_cap"](m, back=-0.38)
    for p in (112, 138, 160, 180, 200, 222, 248):
        drape(m, p, -0.70 + abs(wrap(p - 180)) * 0.0028, 0.15, flick=0.20, lift=0.10)
    for p in (96, 130, 163, 197, 230, 264):
        layer(m, p, -0.34 + J(0.07), 0.17, lift=0.17 + J(0.02), sway=J(10))
    for s in (-1, 1):
        side(m, s, 14, 0.66, 66, 0.54, 112, 0.28, 148, 0.02, 0.14, flick=0.22, lift=0.13)
        side(m, s, 22, 0.66, 66, 0.42, 92, 0.06, 112, -0.30, 0.12, flick=0.21)
        side(m, s, 40, 0.65, 72, 0.36, 80, 0.0, 86, -0.42, 0.095, flick=0.16)
        side(m, s, 90, 0.665, 120, 0.50, 146, 0.24, 168, -0.12, 0.13, flick=0.22, lift=0.14)
    roots(m, 0.0, reach=26, drop=0.46, w=0.13)
    fringe(m, J, ((-62, 0.16, 0.11), (-44, 0.30, 0.12), (-28, 0.22, 0.10), (-13, 0.31, 0.11), (1, 0.15, 0.075),
                  (13, 0.32, 0.11), (30, 0.21, 0.11), (45, 0.30, 0.12), (63, 0.15, 0.11)))
    for k, (p0, p1, y1, p2, y2) in enumerate(((10, 60, 0.70, 105, 0.66), (-20, -75, 0.70, -118, 0.60), (70, 130, 0.70, 165, 0.58),
                                              (-90, -140, 0.68, -175, 0.52), (0, -34, 0.70, -60, 0.64), (160, 200, 0.62, 225, 0.44),
                                              (30, 40, 0.68, 70, 0.74))):
        tuft(m, p0, p1, y1, p2, y2, 0.10, lift=0.24 + J(0.03))
    ahoge(m)
    ahoge(m, 1.0, 0.75)
    return m


def curtain():
    J, m = rng(12), Mesh()
    HS["skull_cap"](m, back=-0.34)
    for p in (115, 140, 162, 180, 198, 220, 245):
        drape(m, p, -0.56, 0.16, flick=0.09, wave=4.0)
    for p in (100, 140, 180, 220, 260):
        layer(m, p, -0.25 + J(0.05), 0.18, lift=0.14, sway=J(8))
    crown_fill(m, J, lift=0.08)
    roots(m, 0.0, reach=36, drop=0.42, w=0.16)
    for s in (-1, 1):
        for p, y, w, lf in ((50, 0.24, 0.14, 0.17), (66, 0.04, 0.15, 0.16), (80, -0.18, 0.13, 0.15), (96, -0.40, 0.11, 0.17)):
            lk(m, [(s * 4, 0.665, 0.02), (s * p * 0.35, 0.66, 0.13), (s * p * 0.75, 0.44, 0.12), (s * (p + 4), y + 0.22, 0.09),
                   (s * (p - 5), y + 0.08, 0.10), (s * (p + 9), y, lf)], w, n=16)
        side(m, s, 40, 0.65, 90, 0.44, 120, 0.12, 140, -0.30, 0.13, flick=0.14)
    strand(m, -3, -18, 0.55, -24, 0.30, -12, 0.06, 0.032)
    strand(m, 4, 24, 0.54, 20, 0.34, 30, 0.12, 0.026)
    return m


def spiky():
    J, m = rng(13), Mesh()
    HS["skull_cap"](m, front=0.52, back=-0.30)
    up_back = Vector((0, 0.62, 0.55))
    for y, step, length, w, k_out in ((0.66, 60, 0.62, 0.16, 0.55), (0.60, 36, 0.60, 0.17, 0.8), (0.44, 30, 0.48, 0.15, 1.0),
                                      (0.22, 30, 0.40, 0.13, 1.0)):
        for i in range(int(360 / step)):
            phi = wrap(-180 + i * step + (step / 2 if y < 0.62 else 0) + J(7))
            if abs(phi) < (60 if y < 0.5 else 20) or (y < 0.3 and abs(phi) < 105):
                continue
            a = math.radians(phi)
            out = Vector((math.sin(a), 0, -math.cos(a)))
            d = out * k_out + up_back * (1.0 if y > 0.5 else 0.55)
            spike(m, phi, y, d, length + J(0.08), w, bend=(0, 0.04 + J(0.05), 0.10))
    for p in (125, 152, 180, 208, 235):
        drape(m, p, -0.52 + J(0.04), 0.14, flick=0.22)
    roots(m, -12, reach=30, drop=0.47, w=0.13)
    fringe(m, J, ((-48, 0.22, 0.13), (-18, 0.33, 0.12), (6, 0.17, 0.11), (27, 0.31, 0.12), (52, 0.21, 0.13)), root=-8)
    for s in (-1, 1):
        side(m, s, 30, 0.66, 70, 0.46, 78, 0.12, 82, -0.26, 0.09, flick=0.14)
    return m


def side_swept():
    J, m = rng(14), Mesh()
    HS["skull_cap"](m, front=0.52, back=-0.32, part=38)
    for p in (120, 145, 165, 180, 195, 215, 240):
        drape(m, p, -0.44, 0.15, flick=0.05, lift=0.06)
    # the long top, all combed from the parting on the right across to the left
    for k, (p, y, w, lf) in enumerate(((-26, 0.34, 0.12, 0.15), (-48, 0.22, 0.14, 0.16), (-70, 0.10, 0.15, 0.17),
                                       (-92, 0.14, 0.15, 0.18), (-118, 0.18, 0.15, 0.19), (-146, 0.14, 0.15, 0.18))):
        lk(m, [(38, 0.665, 0.02), (38 + (p - 38) * 0.3, 0.665, 0.15), (38 + (p - 38) * 0.62, 0.62 - k * 0.015, 0.17),
               (p + 8, y + 0.12, 0.13), (p, y, lf)], w, n=16)
    for p, y, w in ((-4, 0.44, 0.11), (14, 0.48, 0.09)):
        bang(m, 36, p - 14, y - 0.14, w, lift=0.16, bow=0.15)
    for k, (p, y) in enumerate(((62, 0.30), (82, 0.14), (108, 0.02), (140, -0.10))):
        side(m, 1, 38, 0.665, 38 + (p - 38) * 0.45, 0.56, 38 + (p - 38) * 0.75, y + 0.24, p + 14, y - 0.06, 0.13, flick=0.11)
    for p in (150, 185, 220):
        layer(m, p, -0.10 + J(0.04), 0.18, lift=0.11, sway=-8)
    side(m, -1, 60, 0.60, 76, 0.36, 82, 0.04, 90, -0.30, 0.11, flick=0.08, lift=0.07)
    roots(m, 38, reach=22, drop=0.48, w=0.11)
    tuft(m, 30, -20, 0.74, -70, 0.66, 0.11, lift=0.20)
    tuft(m, 50, 110, 0.70, 150, 0.56, 0.10, lift=0.18)
    return m


def emo():
    J, m = rng(15), Mesh()
    HS["skull_cap"](m, back=-0.38, part=34)
    for p in (112, 138, 160, 180, 200, 222, 248):
        drape(m, p, -0.66 + J(0.06), 0.15, flick=0.18)
    for p in (95, 135, 180, 225, 265):
        layer(m, p, -0.30 + J(0.08), 0.18, lift=0.16, sway=J(10))
    crown_fill(m, J, lift=0.09)
    # the long sharp fringe falling over the left eye
    for p, y, w, lf in ((-8, 0.14, 0.11, 0.16), (-22, -0.06, 0.14, 0.17), (-38, -0.16, 0.15, 0.18), (-56, -0.28, 0.14, 0.18),
                        (-74, -0.36, 0.13, 0.18)):
        lk(m, [(34, 0.665, 0.02), (34 + (p - 34) * 0.35, 0.66, 0.14), (34 + (p - 34) * 0.72, 0.46, 0.15), (p - 3, y + 0.17, 0.14),
               (p + 4, y, lf)], w, n=16)
    roots(m, 34, reach=22, drop=0.46, w=0.12)
    for p, y in ((48, 0.20), (62, 0.02)):
        bang(m, 36, p, y, 0.11, lift=0.14)
    for s in (-1, 1):
        side(m, s, 40, 0.65, 80, 0.38, 92, 0.0, 96, -0.52, 0.12, flick=0.15)
        side(m, s, 70, 0.66, 108, 0.44, 128, 0.10, 142, -0.40, 0.13, flick=0.18, lift=0.13)
    strand(m, -20, -60, 0.50, -70, 0.10, -62, -0.30, 0.028, lift=0.18)
    tuft(m, 80, 140, 0.70, 180, 0.60, 0.11, lift=0.22)
    tuft(m, -40, -100, 0.70, -150, 0.56, 0.11, lift=0.20)
    return m


def bob():
    J, m = rng(16), Mesh()
    HS["skull_cap"](m, front=0.50, side=-0.10, back=-0.42)
    for p in range(66, 295, 19):  # jaw length, ends rolled in
        drape(m, p, -0.60, 0.17, flick=-0.09, lift=0.15)
    for p in range(75, 286, 35):
        layer(m, p, -0.32, 0.20, lift=0.19, sway=0)
    crown_fill(m, J, lift=0.10, end=0.20)
    for s in (-1, 1):
        lk(m, [(s * 20, 0.665, 0.02), (s * 50, 0.62, 0.15), (s * 66, 0.30, 0.15), (s * 68, -0.20, 0.13), (s * 58, -0.56, 0.06)],
           0.12, n=16)
        lk(m, [(s * 30, 0.665, 0.02), (s * 70, 0.58, 0.16), (s * 82, 0.22, 0.17), (s * 82, -0.24, 0.16), (s * 70, -0.62, 0.07)],
           0.15, n=16)
    for k, p in enumerate((-48, -32, -16, 0, 16, 32, 48)):  # straight, even bangs
        bang(m, p * 0.15, p, 0.25 + 0.012 * (k % 2), 0.12, lift=0.11, bow=0.12 + 0.008 * (k % 2))
    tuft(m, 0, 60, 0.72, 100, 0.62, 0.09, lift=0.16)
    return m


def _long_back(m, J, end=-1.95, wave=0.0, sway=0.0, flick=0.14):
    for p in (120, 142, 162, 180, 198, 218, 240):
        drape(m, p, end * (1.0 - abs(wrap(p - 180)) * 0.0022) + J(0.07), 0.17, flick=flick, wave=wave, sway=sway, lift=0.10)
    for p in (132, 152, 171, 189, 208, 228):
        drape(m, p, end * 0.72 + J(0.12), 0.14, flick=flick + 0.04, wave=-wave, sway=sway * 0.7, lift=0.14)
    for p in (104, 256):
        drape(m, p, end * 0.62, 0.13, flick=flick, wave=wave, sway=sway * 0.6, lift=0.10)
    for p in (110, 145, 180, 215, 250):
        layer(m, p, -0.32 + J(0.08), 0.18, lift=0.17, sway=J(8))


def _frame_locks(m, end=-1.0, wave=0.0, flick=0.12):
    """the two locks in front of the ears that frame the face"""
    for s in (-1, 1):
        for p, e, w in ((72, end, 0.10), (62, end * 0.55, 0.075)):
            lk(m, [(s * 22, 0.665, 0.02), (s * 52, 0.58, 0.13), (s * (p + wave), 0.20, 0.14), (s * (p - wave), -0.22, 0.12),
                   (s * (p + wave * 0.7), (e - 0.22) / 2, 0.11), (s * (p + 6), e, flick)], w, n=18)


def long_cat():
    J, m = rng(17), Mesh()
    HS["skull_cap"](m, back=-0.42)
    _long_back(m, J, end=-1.95, flick=0.12)
    _frame_locks(m, -1.25)
    crown_fill(m, J, lift=0.09)
    roots(m, 0.0, reach=28, drop=0.46, w=0.13)
    fringe(m, J, ((-58, 0.12, 0.12), (-38, 0.24, 0.12), (-18, 0.28, 0.11), (0, 0.16, 0.085), (18, 0.28, 0.11),
                  (38, 0.23, 0.12), (58, 0.12, 0.12)))
    ear(m, 1)
    ear(m, -1)
    return m


def windy():
    J, m = rng(18), Mesh()
    HS["skull_cap"](m, back=-0.40, part=24)
    _long_back(m, J, end=-1.6, sway=26, wave=3, flick=0.26)
    for k, (p, y) in enumerate(((-70, -0.55), (-100, -0.70), (-130, -0.60))):  # blown to the left
        lk(m, [(10, 0.665, 0.02), (-40, 0.62, 0.15), (p + 10, 0.20, 0.17), (p - 14, y * 0.4, 0.22), (p - 34, y, 0.46)], 0.13, n=18)
    side(m, 1, 30, 0.665, 70, 0.46, 100, 0.0, 140, -0.62, 0.13, flick=0.16, n=18)
    side(m, 1, 40, 0.66, 66, 0.30, 70, -0.20, 100, -0.90, 0.10, flick=0.14, n=18)
    crown_fill(m, J, lift=0.10)
    roots(m, 24, reach=26, drop=0.46, w=0.13)
    for p, y, w in ((-10, 0.20, 0.10), (-28, 0.16, 0.12), (-48, 0.06, 0.13), (-70, -0.04, 0.12)):
        bang(m, 24, p, y, w, lift=0.20, bow=0.14)
    bang(m, 26, 56, 0.14, 0.12)
    for p3, y3, y2 in ((-96, -0.10, 0.28), (-120, 0.30, 0.54), (-140, -0.34, 0.12)):
        lk(m, [(0, 0.665, 0.03), (-40, 0.66, 0.18), (p3 + 40, y2, 0.22), (p3, y3, 0.44)], 0.05, n=14, root=0.6, thick=0.45)
    tuft(m, 20, -40, 0.74, -100, 0.70, 0.11, lift=0.28)
    tuft(m, 90, 160, 0.70, 215, 0.56, 0.11, lift=0.26)
    return m


def waves():
    J, m = rng(19), Mesh()
    HS["skull_cap"](m, back=-0.42)
    _long_back(m, J, end=-1.85, wave=5, flick=0.14)
    crown_fill(m, J, lift=0.10)
    roots(m, 0.0, reach=36, drop=0.42, w=0.16)
    for s in (-1, 1):
        for p, e, w in ((56, -0.45, 0.13), (70, -1.05, 0.14), (86, -1.45, 0.14)):
            lk(m, [(s * 4, 0.665, 0.02), (s * p * 0.4, 0.65, 0.13), (s * p * 0.82, 0.40, 0.13), (s * (p + 8), 0.10, 0.12),
                   (s * (p - 5), -0.20, 0.11), (s * (p + 7), (e - 0.2) / 2 - 0.08, 0.14), (s * (p - 3), e, 0.16)], w, n=20)
    strand(m, 3, 20, 0.54, 30, 0.28, 20, 0.04, 0.028)
    strand(m, -5, -28, 0.52, -26, 0.30, -40, 0.06, 0.028)
    return m


def layered_cat():
    J, m = rng(20), Mesh()
    HS["skull_cap"](m, back=-0.40)
    for p, e in ((112, -0.80), (134, -1.20), (156, -0.95), (180, -1.30), (204, -0.95), (226, -1.20), (248, -0.80)):
        drape(m, p, e, 0.17, flick=0.22, lift=0.10)
    for p in (122, 146, 168, 192, 214, 238):
        drape(m, p, -0.64 + J(0.12), 0.14, flick=0.25, lift=0.14)
    for p in (100, 138, 180, 222, 260):
        layer(m, p, -0.26 + J(0.10), 0.19, lift=0.19, sway=J(12))
    _frame_locks(m, -0.80, wave=5, flick=0.20)
    for s in (-1, 1):
        side(m, s, 30, 0.66, 78, 0.48, 108, 0.14, 132, -0.34, 0.13, flick=0.24, lift=0.13)
    crown_fill(m, J, lift=0.09)
    roots(m, 0.0, reach=28, drop=0.46, w=0.13)
    fringe(m, J, ((-56, 0.14, 0.12), (-36, 0.26, 0.12), (-14, 0.20, 0.11), (3, 0.30, 0.09), (20, 0.19, 0.11),
                  (39, 0.27, 0.12), (59, 0.13, 0.12)))
    ear(m, 1)
    ear(m, -1)
    return m


def _pulled_back(m, J, tie_phi, tie_y):
    """locks combed from the hairline into the tie (neat top for tied styles)"""
    tie = surf(tie_phi, tie_y, 0.05)
    for p, y in ((56, 0.50), (80, 0.22), (102, 0.0), (126, -0.24), (152, -0.34), (180, -0.36), (208, -0.34), (234, -0.24),
                 (258, 0.0), (280, 0.22), (304, 0.50)):
        d = wrap(tie_phi - p)
        a = surf(p, y, 0.0, 0.3)
        b = surf(p + d * 0.35, y + (tie_y - y) * 0.45, 0.09)
        c = surf(p + d * 0.75, y + (tie_y - y) * 0.85, 0.09)
        lock(m, [a, b, c, tie], 0.17, n=12, root=0.45, belly=0.4)
    for p in (0, 25, -25):
        lock(m, [surf(p, 0.54, 0.02, 0.1), surf(p * 1.2, 0.665, 0.08), surf(p * 1.8 if p else 180, 0.665, 0.10), tie], 0.16,
             n=14, root=0.45)


def ponytail():
    J, m = rng(21), Mesh()
    HS["skull_cap"](m, back=-0.34)
    _pulled_back(m, J, 180, 0.52)
    roots(m, 0.0, reach=30, drop=0.45, w=0.14)
    fringe(m, J, ((-54, 0.12, 0.12), (-34, 0.26, 0.12), (-12, 0.30, 0.10), (6, 0.16, 0.08), (26, 0.27, 0.12),
                  (50, 0.18, 0.12)))
    _frame_locks(m, -0.85, wave=4)
    tie = surf(180, 0.52, 0.10)
    tail(m, J, tie, (0, 0.55, 1), 2.0, n_locks=14, spread=0.23, w=0.19, curl=0.2)
    ahoge(m, 1.0, 0.7)
    return m


def twin_tails():
    J, m = rng(22), Mesh()
    HS["skull_cap"](m, back=-0.34)
    for p in (140, 165, 195, 220):
        drape(m, p, -0.52, 0.15, flick=0.14, lift=0.05)
    crown_fill(m, J, lift=0.05, end=0.10, w=0.20, skip=30, step=26)
    roots(m, 0.0, reach=30, drop=0.45, w=0.14)
    fringe(m, J, ((-56, 0.12, 0.12), (-36, 0.25, 0.12), (-15, 0.30, 0.11), (2, 0.18, 0.085), (18, 0.30, 0.11),
                  (37, 0.24, 0.12), (57, 0.12, 0.12)))
    _frame_locks(m, -0.70, wave=4)
    for s in (-1, 1):
        side(m, s, 10, 0.665, 50, 0.64, 90, 0.58, 128, 0.46, 0.15, flick=0.05)
        tie = surf(s * 108, 0.50, 0.08)
        tail(m, J, tie, (s, 0.35, 0.45), 1.75, n_locks=10, spread=0.18, w=0.17, curl=0.12)
    return m


STYLES = [  # id, builder, preview colour (hair colour is chosen separately in game)
    ("Silver", HS["build_hair"], (200, 206, 222)),
    ("Fluffy", fluffy, (150, 96, 62)),
    ("Curtain", curtain, (222, 184, 112)),
    ("Spiky", spiky, (178, 54, 56)),
    ("SideSwept", side_swept, (70, 84, 132)),
    ("Emo", emo, (78, 66, 96)),
    ("Bob", bob, (150, 96, 62)),
    ("LongCat", long_cat, (232, 168, 180)),
    ("Windy", windy, (112, 170, 168)),
    ("Waves", waves, (222, 184, 112)),
    ("LayeredCat", layered_cat, (200, 206, 222)),
    ("Ponytail", ponytail, (178, 54, 56)),
    ("TwinTails", twin_tails, (232, 168, 180)),
]
GROUP, PAIR = 8.4, 3.4   # distance between styles / between "hair alone" and "on the character"


def spot(i):
    """where the character of style i stands (head centre); its loose hair is PAIR to the left"""
    return Vector((i * GROUP, 0, 0))


def build_set():
    scn = bpy.data.scenes.get("HairSet") or bpy.data.scenes.new("HairSet")
    for ob in list(scn.collection.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    coll = scn.collection
    og, gm, fg = {"OG_NO_RUN": True}, {}, {"FG_NO_RUN": True}
    for g, f in ((og, "outfit_gen.py"), (gm, "game_mannequin.py"), (fg, "face_gen.py")):
        exec(open(os.path.join(SCR, f), encoding="utf-8").read(), g)
    mat, obj = HS["mat"], HS["obj"]
    skin = mat("HS_Skin", (232, 192, 154), 0.7)
    shirt = mat("HS_Shirt", (40, 150, 160), 0.8)
    pants = mat("HS_Pants", (92, 60, 160), 0.8)
    report = []
    for i, (name, fn, col) in enumerate(STYLES):
        at = spot(i)
        before = set(coll.objects)
        hair = fn()
        main = mat("HSet_" + name, col, 0.38)
        under = mat("HSet_%s_u" % name, (128, 136, 162) if name == "Silver" else tuple(int(c * 0.80) for c in col), 0.6)
        obj("Hair_" + name, hair.v, hair.f, [main, under], coll, at, hair.m)
        alone = obj("HairAlone_" + name, hair.v, hair.f, [main, under], coll, at - Vector((PAIR, 0, 0)), hair.m)
        HS["add_character"](coll, at, og, gm, fg, skin, shirt, pants)
        for ob in set(coll.objects) - before:
            ob["fig"] = i
            ob["pivot"] = at.x - PAIR if ob == alone else at.x
        txt = bpy.data.curves.new("T_" + name, "FONT")
        txt.body, txt.size, txt.align_x = name, 0.34, "CENTER"
        to = bpy.data.objects.new("T_" + name, txt)
        to.location, to.rotation_euler = at + Vector((-PAIR / 2, -1.2, 1.45)), (math.radians(90), 0, 0)
        to.data.materials.append(mat("HSet_label", (235, 238, 250), 0.9))
        coll.objects.link(to)
        report.append("%s %d" % (name, sum(len(f) - 2 for f in hair.f)))
    HS["lights_and_camera"](scn)
    print("tris:", ", ".join(report))
    return scn


def render_row(prefix="row", per=4, yaw=0, suffix="front"):
    """pictures of the row, `per` styles at a time"""
    scn = bpy.context.window.scene
    cam = scn.camera
    scn.render.resolution_x, scn.render.resolution_y = 2200, 520
    figs = [o for o in scn.collection.objects if "fig" in o]
    R = Matrix.Rotation(math.radians(yaw), 4, "Z")
    for o in figs:
        c = Vector((o["pivot"], 0, 0))
        o.matrix_world = Matrix.Translation(c) @ R @ Matrix.Translation(-c)
    out = []
    for k in range(0, len(STYLES), per):
        cam.data.ortho_scale = GROUP * per
        cam.location = (k * GROUP + (per - 1) * GROUP / 2 - PAIR / 2, -30, -0.95)
        cam.rotation_euler = (math.radians(90), 0, 0)
        scn.render.filepath = os.path.join(OUT, "%s_%s_%d.png" % (prefix, suffix, k // per + 1))
        bpy.ops.render.render(write_still=True)
        out.append(scn.render.filepath)
    for o in figs:
        o.matrix_world = Matrix.Identity(4)
    return out


if not globals().get("HSET_NO_RUN"):
    build_set()
