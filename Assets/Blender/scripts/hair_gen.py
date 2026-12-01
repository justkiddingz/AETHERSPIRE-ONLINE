"""Anime hair generator for the square-head character (Aetherspire Online).

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/hair_gen.py").read())

A hairstyle = a smooth cap that hugs the 1.2-stud cube head + many tapered, curved LOCKS (clumps of
strands with a sharp tip). Each lock grows from near the crown, follows the cap surface to the hairline
and then continues as a free tip (gravity + outward flick). That gives the layered, spiky "anime fluffy"
look of References/Char/hair_1.jpg.

Space: ROBLOX head-local (head centre at origin, +X = character's right, +Y up, -Z = front, studs).
The hair is one untextured mesh, recoloured in game (CharacterLook tint "Hair").
Preview scene "HairGen": square head + shoulders, hair shown in a few colours.
"""
import math
import os
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "CharacterKit")
HEAD = 1.2  # cube head edge

# ---------------------------------------------------------------- cap (rounded box shell over the head)
CAP_C = Vector((0, 0.07, 0.04))
CAP_H = Vector((0.68, 0.66, 0.70))
CAP_P = 7.0


def cap_radius(d):
    """distance from CAP_C to the superellipsoid surface along unit direction d"""
    s = sum((abs(d[i]) / CAP_H[i]) ** CAP_P for i in range(3))
    return s ** (-1.0 / CAP_P)


def cap_point(d, lift=0.0):
    d = d.normalized()
    return CAP_C + d * (cap_radius(d) + lift)


def azimuth_dir(phi, y):
    """direction from CAP_C toward azimuth phi (0 = front, +pi/2 = character's right) at height y (local)"""
    x, z = math.sin(phi), -math.cos(phi)
    # walk out to the rounded-box wall at that height
    v = Vector((x * 0.7, y - CAP_C.y, z * 0.7))
    return v.normalized()


def hairline(phi):
    """height where the hair cap ends (front high, back low)"""
    a = abs(phi) / math.pi  # 0 front .. 1 back
    front, side, back = 0.40, -0.05, -0.48
    if a < 0.5:
        k = (1 - math.cos(a * 2 * math.pi)) / 2
        return front + (side - front) * k
    k = (1 - math.cos((a - 0.5) * 2 * math.pi)) / 2
    return side + (back - side) * k


def slerp_dir(a, b, t):
    q = a.rotation_difference(b)
    return (Quaternion().slerp(q, t) @ a).normalized()


# ---------------------------------------------------------------- one lock
class Mesh:
    """vertices, faces and a per-vertex UV (u across a lock, v from root 0 to tip 1)"""
    def __init__(self):
        self.v, self.f, self.uv = [], [], []

    def add(self, verts, faces, uvs=None):
        base = len(self.v)
        self.v += verts
        self.uv += uvs if uvs else [(0.5, 0.12)] * len(verts)
        self.f += [[i + base for i in face] for face in faces]


# Per-style silhouette controls (set by STYLES wrappers):
#   flare: how much of each lock's outward flare is kept (1 = full, modern styles ~0.25)
#   curl:  inward C-curl of the tips toward the head (modern "งุ้มเข้า" ends)
SHAPE = {"flare": 0.25, "curl": 0.11, "start": 0.38, "density": 1.0, "dense": 1.8}


def keep_out_of_head(p, margin=0.04):
    """push a point that ended up inside the 1.2 cube head back to its surface"""
    h = 0.6 + margin
    if abs(p.x) < h and abs(p.z) < h and -h < p.y < h:
        dx, dz = h - abs(p.x), h - abs(p.z)
        if dx < dz:
            p.x = math.copysign(h, p.x)
        else:
            p.z = math.copysign(h, p.z)
    return p


def lock_path(phi, start_t, end_y, tip_len, flare, gravity, sweep, lift=0.025, crown=None, n_cap=7, n_tip=None,
              crown_lift=0.12, wave=0.0, waves=2.0, back=0.0, wind=0.0, flick=0.0):
    """flick: the last part of the tip curls outward + up (modern anime ends);
    wave: side-to-side waviness of the free tip (amplitude, studs), waves = number of half waves;
    back: pull the tip toward the back of the head (keeps long hair behind the shoulders)"""
    n_tip = n_tip or max(5, int(5 + tip_len * 2.6))  # keeps the longest styles under 20k triangles
    # only ~1 in 4 locks runs all the way from the crown; the rest start part-way (layered, less busy on top)
    frac = (math.sin(phi * 12.9898 + end_y * 78.233) * 43758.5453) % 1.0
    if crown is None and frac >= 0.45:
        start_t = max(start_t, SHAPE.get("start", 0.38) + 0.25 * frac)
    """points of a lock: along the cap from the crown toward (phi, end_y), then a free tip"""
    crown = crown or Vector((0.0, 1.0, 0.32)).normalized()
    end_dir = azimuth_dir(phi, end_y)
    pts = []
    for i in range(n_cap + 1):
        t = start_t + (1 - start_t) * i / n_cap
        d = slerp_dir(crown, end_dir, t)
        # the root lies ON the hair surface and the lock lifts off gradually (no floating stubs)
        ramp = min(1.0, (i / n_cap) / 0.4)
        ramp = ramp * ramp * (3 - 2 * ramp)
        pts.append(cap_point(d, 0.012 + (lift + 0.03 * t + crown_lift * (1 - t) ** 2) * ramp))
    # free tip: continue along the last tangent, bend by gravity, flick outward, sweep sideways
    p1 = pts[-1]
    tan = (pts[-1] - pts[-2]).normalized()
    out = Vector((math.sin(phi), 0, -math.cos(phi)))
    side = Vector((math.cos(phi), 0, math.sin(phi)))  # tangent around the head (toward +phi)
    for i in range(1, n_tip + 1):
        k = i / n_tip
        curl = SHAPE["curl"]
        flick_dir = (out * 0.7 + Vector((0, 1, 0))) if SHAPE["flare"] >= 0.99 else (-out * 0.8 + Vector((0, 0.35, 0)))
        p = (p1 + tan * tip_len * k + Vector((0, -gravity, 0)) * k * k
             + out * flare * SHAPE["flare"] * k * k + side * sweep * k * k + Vector((wind, 0, back)) * k * k
             + side * wave * math.sin(k * waves * math.pi) * min(1.0, k * 3)
             + flick_dir * flick * k ** 4
             - out * curl * tip_len * k ** 3)  # tips tuck in toward the head
        pts.append(keep_out_of_head(p))
    return pts


# cross-section of a lock: a thick, rounded clump with a shallow groove down the middle (two sub-strands)
# (s = across the width -1..1, h = height above the cap surface as a fraction of the thickness)
SECTION = [(-1.0, 0.0), (-0.45, 0.5), (0.0, 1.0), (0.45, 0.5), (1.0, 0.0), (0.0, -0.3)]  # slim ribbon, centre ridge


SECTION_THIN = [(-1.0, 0.0), (0.0, 0.9), (1.0, 0.0), (0.0, -0.4)]


def lock_mesh(pts, width, thick, root_w=0.3, twist=0.0, taper=0.55, section=None):
    """tapered clump along pts with a sharp tip; returns verts, faces, uvs"""
    n = len(pts)
    verts, faces, uvs = [], [], []
    rings = []
    sec = section or SECTION
    ns = len(sec)
    for i, p in enumerate(pts[:-1]):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        tan = (b - a).normalized()
        nrm = (p - CAP_C).normalized()
        bi = tan.cross(nrm).normalized()
        if twist:
            bi = (Quaternion(tan, twist * i / n) @ bi).normalized()
        nn = bi.cross(tan).normalized()
        if nn.dot(p - CAP_C) < 0:
            nn = -nn
        t = i / (n - 1)
        tp = max(taper, 1.05)  # needle: even taper from the root to a sharp point (like the reference)
        w = width * min(1.0, root_w + t * 5.0) * (1 - t) ** tp
        # some volume, but slim (about a fifth of the width)
        th = max(thick * 0.6, w * 0.22) * (1 - t) ** 0.8 + 0.005
        rings.append(len(verts))
        for sx, h in sec:
            verts.append(p + bi * (w * sx) + nn * (th * h))
            uvs.append(((sx + 1) / 2, t))
    tip = len(verts)
    verts.append(pts[-1])
    uvs.append((0.5, 1.0))
    for r in range(len(rings) - 1):
        a, b = rings[r], rings[r + 1]
        for j in range(ns):
            j2 = (j + 1) % ns
            faces.append([a + j, b + j, b + j2, a + j2])
    last = rings[-1]
    for j in range(ns):
        faces.append([last + j, tip, last + (j + 1) % ns])
    faces.append([rings[0] + j for j in range(ns)])  # close the root
    return verts, faces, uvs


def cap_mesh(res=28):
    """the shell under the locks (only the part above the hairline)"""
    verts, faces = [], []
    idx = {}
    for i in range(res + 1):
        el = -math.pi / 2 + math.pi * i / res
        for j in range(res * 2):
            az = 2 * math.pi * j / (res * 2)
            d = Vector((math.cos(el) * math.sin(az), math.sin(el), -math.cos(el) * math.cos(az)))
            idx[(i, j)] = len(verts)
            verts.append(cap_point(d, 0.0))
    keep = set()
    for (i, j), vi in idx.items():
        p = verts[vi]
        phi = math.atan2(p.x, -p.z)
        if p.y > hairline(phi) - 0.06:
            keep.add(vi)
    for i in range(res):
        for j in range(res * 2):
            q = [idx[(i, j)], idx[(i, (j + 1) % (res * 2))], idx[(i + 1, (j + 1) % (res * 2))], idx[(i + 1, j)]]
            if all(v in keep for v in q):
                faces.append(q)
    used = sorted({v for f in faces for v in f})
    remap = {v: k for k, v in enumerate(used)}
    return [verts[v] for v in used], [[remap[v] for v in f] for f in faces]


# ---------------------------------------------------------------- styles
def style_fluffy(seed=7):
    """References/Char/hair_1.jpg: fluffy layered wolf-cut, pointed bangs, flicked sides and nape, ahoge"""
    rnd = random.Random(seed)
    m = Mesh()
    m.add(*cap_mesh())

    def J(a):
        return (rnd.random() * 2 - 1) * a

    # back + nape: layered, flick outward at the ends (kept above the shoulders)
    for k in range(15):
        phi = math.pi * (0.55 + 0.45 * k / 14) * (1 if k % 2 == 0 else -1)
        phi = math.copysign(min(abs(phi), math.pi), phi)
        pts = lock_path(phi + J(0.08), 0.15 + J(0.08), hairline(phi) + 0.08, 0.3 + J(0.06),
                        flare=0.2 + J(0.05), gravity=0.05, sweep=J(0.08))
        m.add(*lock_mesh(pts, 0.27 + J(0.03), 0.055, twist=J(0.4)))
    # sides: over the temples, strong outward flicks (the "fluffy" silhouette)
    for side in (1, -1):
        for k in range(7):
            phi = side * (0.8 + 0.75 * k / 6)
            pts = lock_path(phi + J(0.05), 0.2 + J(0.08), hairline(phi) + 0.1, 0.34 + J(0.06),
                            flare=0.28 + J(0.06), gravity=0.05, sweep=side * J(0.05), lift=0.04)
            m.add(*lock_mesh(pts, 0.26 + J(0.03), 0.05, twist=J(0.5)))
    # top layer: shorter locks that end high and stick out -> volume + spiky outline (not over the face)
    for k in range(18):
        phi = -math.pi + 2 * math.pi * (k + 0.5) / 18
        if abs(phi) < 0.6:
            continue
        endy = hairline(phi) + 0.3 + rnd.random() * 0.15
        pts = lock_path(phi + J(0.08), 0.05, endy, 0.3 + J(0.06), flare=0.12, gravity=0.1,
                        sweep=J(0.06), lift=0.08, crown_lift=0.18)
        m.add(*lock_mesh(pts, 0.27 + J(0.03), 0.055, twist=J(0.4)))
    # bangs: dense pointed clumps over the forehead down to the eyes, swept to the character's left, crossing
    for k, (phi, length, sweep, w) in enumerate([
            # tips stop just above the eyes (eye top ~0.13); one longer lock falls between the eyes
            (-0.74, 0.2, -0.03, 0.22), (-0.55, 0.24, -0.08, 0.24), (-0.36, 0.18, 0.06, 0.2),
            (-0.2, 0.26, -0.1, 0.24), (-0.02, 0.36, 0.04, 0.2), (0.14, 0.24, -0.1, 0.24),
            (0.32, 0.18, 0.05, 0.2), (0.5, 0.24, -0.06, 0.24), (0.72, 0.2, 0.04, 0.22),
            (-0.1, 0.16, 0.12, 0.18), (0.26, 0.15, -0.12, 0.17)]):
        pts = lock_path(phi + J(0.03), 0.08, hairline(phi) + 0.02, length + J(0.03),
                        flare=0.04, gravity=0.05, sweep=sweep, lift=0.05 + 0.014 * (k % 3), crown_lift=0.15)
        m.add(*lock_mesh(pts, w * 0.75, 0.04, twist=J(0.3), taper=1.1))
    # ahoge: two thin strands arching up from the crown
    for s, (dx, h) in enumerate([(0.05, 0.36), (-0.08, 0.28)]):
        base = cap_point(Vector((dx, 1, 0.25)), 0.04)
        pts = [base + Vector((dx * k / 6 * 1.5, h * math.sin(math.pi * k / 6 * 0.9), -0.32 * k / 6)) for k in range(7)]
        m.add(*lock_mesh(pts, 0.06, 0.03, root_w=0.9))
    return m



def wisps(m, J, n, seed_phis=None, length=(0.35, 0.6), width=(0.05, 0.085), endy_off=(0.05, 0.35), flick=0.08,
          skip_front=0.0):
    """fine stray strands that break the silhouette (the 'modern UGC anime hair' look)"""
    phis = seed_phis or [J(math.pi) for _ in range(n)]
    for phi in phis:
        if abs(phi) < skip_front:
            continue
        pts = lock_path(phi, 0.2 + abs(J(0.15)), hairline(phi) + endy_off[0] + abs(J(endy_off[1])),
                        length[0] + abs(J(length[1] - length[0])), flare=0.18 + J(0.08), gravity=0.03 + J(0.04),
                        sweep=J(0.12), lift=0.07, crown_lift=0.15, flick=flick + J(0.04), wave=J(0.03), n_cap=6)
        m.add(*lock_mesh(pts, width[0] + abs(J(width[1] - width[0])), 0.025, root_w=0.8, twist=J(0.6),
                         taper=0.7, section=SECTION_THIN))


def style_fluffy_v3(seed=17):
    """References/Char/hair_1.jpg, modern take: tall messy crown, many narrow layered locks with flicked ends,
    side flicks, stray wisps breaking the silhouette, crossed pointed bangs that stop above the eyes, 2 ahoge"""
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    # under layer (nape + sides): flicks outward at the ends
    locks(m, J, ring(22, 0.95), lambda p: hairline(p) + 0.04, lambda p: 0.5 if abs(p) > 2.0 else 0.44,
          flare=0.26, grav=0.02, width=0.19, start=0.25, lift=0.02, crown_lift=0.05, back=0.04)
    # main layer: narrow locks rising from a tall crown; uneven lengths; ends curl out and up
    for k, phi in enumerate(ring(40, 0.62)):
        longer = (k % 3 == 0)
        pts = lock_path(phi + J(0.06), 0.03 + abs(J(0.05)), hairline(phi) + 0.14 + abs(J(0.16)),
                        (0.5 if longer else 0.36) + abs(J(0.1)), flare=0.26 + J(0.06), gravity=0.05, sweep=J(0.09),
                        lift=0.1, crown_lift=0.36, flick=0.08 + J(0.04), wave=J(0.03), n_cap=7)
        m.add(*lock_mesh(pts, 0.14 + J(0.025), 0.045, twist=J(0.5), taper=0.6))
    # crown tufts: short locks standing up at the top for height
    for k in range(4):
        az = 2 * math.pi * k / 4 + 0.4 + J(0.2)
        d = Vector((0.35 * math.sin(az), 1.0, 0.35 * -math.cos(az) + 0.15)).normalized()
        base = cap_point(d, 0.05)
        out = Vector((d.x, 0, d.z)).normalized() if Vector((d.x, 0, d.z)).length > 1e-3 else Vector((0, 0, 1))
        pts = [base + (out * 0.5 + Vector((0, 0.6, 0)) + Vector((0, 0, 0.2))).normalized() * 0.36 * (i / 6)
               + out * 0.12 * (i / 6) ** 2 for i in range(7)]
        m.add(*lock_mesh(pts, 0.2 + J(0.03), 0.07, root_w=0.9, twist=J(0.4), taper=0.8))
    # side burns: longer pointed locks over the temples
    for sgn in (1, -1):
        for k, phi in enumerate(spread(0.8, 1.15, 3)):
            pts = lock_path(sgn * phi + J(0.04), 0.15, hairline(phi) + 0.06, 0.42 + 0.05 * k, flare=0.08,
                            gravity=0.08, sweep=-sgn * 0.04, lift=0.04, crown_lift=0.15, flick=0.05)
            m.add(*lock_mesh(pts, 0.17 + J(0.02), 0.045, twist=J(0.3), taper=0.7))
    # bangs: narrow, crossing, varied; tips stop above the eyes except one between them
    for k, (phi, length, sw, w) in enumerate([
            (-0.72, 0.22, -0.05, 0.17), (-0.56, 0.27, 0.05, 0.16), (-0.42, 0.2, -0.07, 0.15),
            (-0.28, 0.3, 0.08, 0.17), (-0.14, 0.22, -0.06, 0.15), (0.0, 0.38, 0.03, 0.14),
            (0.14, 0.24, 0.07, 0.15), (0.28, 0.31, -0.08, 0.17), (0.42, 0.21, 0.06, 0.15),
            (0.56, 0.27, -0.05, 0.16), (0.72, 0.22, 0.05, 0.17), (-0.07, 0.18, 0.12, 0.12), (0.2, 0.17, -0.12, 0.12)]):
        for extra, dphi in ((0, 0.0), (1, 0.07)):
            if extra and k % 2:
                continue
            pts = lock_path(phi + dphi + J(0.02), 0.45, hairline(phi) + 0.04, length * (0.85 if extra else 1) + J(0.02),
                            flare=0.05, gravity=0.04, sweep=sw * (-0.6 if extra else 1), lift=0.05 + 0.012 * ((k + extra) % 4),
                            crown_lift=0.24, flick=0.03)
            m.add(*lock_mesh(pts, w * 0.72, 0.035, twist=J(0.3), taper=1.1))
    # stray wisps around the silhouette (not over the face)
    wisps(m, J, 18, length=(0.4, 0.65), endy_off=(0.08, 0.3), flick=0.06, skip_front=0.6)
    # two ahoge arching up from the crown
    for dx, h, lean in [(0.06, 0.5, -0.34), (-0.1, 0.38, -0.26)]:
        base = cap_point(Vector((dx, 1, 0.2)), 0.25)
        pts = [base + Vector((dx * 2.2 * k / 7, h * math.sin(math.pi * k / 7 * 0.85), lean * k / 7)) for k in range(8)]
        m.add(*lock_mesh(pts, 0.07, 0.03, root_w=0.9, taper=0.6, section=SECTION_THIN))
    return m

# ---------------------------------------------------------------- style building blocks
def _rng(seed):
    rnd = random.Random(seed)
    return rnd, (lambda a: (rnd.random() * 2 - 1) * a)


def spread(a0, a1, n):
    return [a0 + (a1 - a0) * i / max(1, n - 1) for i in range(n)]


def ring(n, skip_front=0.0, offset=0.5):
    out = []
    for k in range(n):
        phi = -math.pi + 2 * math.pi * (k + offset) / n
        if abs(phi) >= skip_front:
            out.append(phi)
    return out


def both_sides(a0, a1, n):
    return spread(a0, a1, n) + [-x for x in spread(a0, a1, n)]


def _v(x, phi):
    return x(phi) if callable(x) else x


def thin_out(items, density=None):
    """keep about `density` of the items, evenly spread (fewer, cleaner locks)"""
    d = SHAPE["density"] if density is None else density
    out = []
    for i, it in enumerate(items):
        if math.floor((i + 1) * d) != math.floor(i * d):
            out.append(it)
    return out


def locks(m, J, phis, endy, tip, flare=0.15, grav=0.06, sweep=0.0, width=0.26, thick=0.05, start=0.12,
          lift=0.04, crown_lift=0.12, wave=0.0, waves=2.0, back=0.0, wind=0.0, crown=None, jit=0.05, twist=0.4,
          taper=0.55):
    phis = thin_out(phis)
    if SHAPE.get("dense", 1.0) > 1.0 and len(phis) > 1:  # add a lock between each pair
        more = []
        for i, a in enumerate(phis):
            more.append(a)
            b = phis[(i + 1) % len(phis)]
            gap = (b - a + math.pi) % (2 * math.pi) - math.pi
            extra = SHAPE["dense"] - 1.0  # fraction of pairs that get an extra lock between them
            if abs(gap) < 0.9 and math.floor((i + 1) * extra) != math.floor(i * extra):
                more.append(a + gap * 0.5)
        phis = more
    for phi in phis:
        t = _v(tip, phi)
        pts = lock_path(phi + J(jit), max(0.0, start + J(0.06)), _v(endy, phi), max(0.05, t + J(0.05 + 0.06 * t)),
                        flare=_v(flare, phi) + J(0.04), gravity=_v(grav, phi), sweep=_v(sweep, phi) + J(0.04),
                        lift=lift, crown_lift=crown_lift, wave=_v(wave, phi), waves=waves, back=_v(back, phi),
                        wind=_v(wind, phi), crown=crown)
        m.add(*lock_mesh(pts, (_v(width, phi) + J(0.03)) * 0.62, thick, twist=J(twist), taper=taper))


def bangs(m, J, spec, crown=None, grav=0.05, wave=0.0, flare=0.04):
    """spec: (phi, length, sweep, width)"""
    for k, (phi, length, sw, w) in enumerate(spec):
        pts = lock_path(phi + J(0.03), 0.45, hairline(phi) + 0.02, length + J(0.03), flare=flare, gravity=grav,
                        sweep=sw, lift=0.05 + 0.014 * (k % 3), crown_lift=0.15, crown=crown, wave=wave)
        m.add(*lock_mesh(pts, w * 0.75, 0.04, twist=J(0.3), taper=1.1))


def tuft(m, x):
    """cat-ear shaped tuft of hair on top of the head"""
    base = cap_point(Vector((x, 1.0, -0.05)), 0.02)
    sgn = 1 if x > 0 else -1
    for dx in (-0.07, 0.0, 0.07):
        pts = [base + Vector((dx * (1 - k / 6) + sgn * 0.1 * k / 6, 0.4 * k / 6, 0.04 * k / 6)) for k in range(7)]
        m.add(*lock_mesh(pts, 0.2, 0.07, root_w=0.95))


def tail(m, J, tie, out_dir, length, n=8, rad=0.13, flare=0.22, wave=0.04, width=0.27):
    """bundle of long locks from a hair tie (ponytail / twin tails)"""
    out_dir = Vector(out_dir).normalized()
    perp = Vector((-out_dir.z, 0, out_dir.x))
    steps = max(8, int(6 + length * 6))
    for i in range(n):
        a = 2 * math.pi * i / n + J(0.3)
        off = Vector((math.cos(a) * rad, math.sin(a) * rad * 0.7, math.sin(a) * rad))
        ln = length * (0.85 + 0.3 * (i % 3) / 2) + J(0.1)
        pts = []
        for k in range(steps + 1):
            kk = k / steps
            p = (Vector(tie) + off * (1 + kk * 0.6) + out_dir * 0.38 * math.sqrt(kk) + Vector((0, -ln * kk ** 1.15, 0))
                 + (off.normalized() if off.length > 1e-4 else out_dir) * flare * SHAPE["flare"] * kk * kk
                 - (off.normalized() if off.length > 1e-4 else out_dir) * 0.08 * kk ** 3
                 + perp * wave * math.sin(kk * 2 * math.pi + i))
            pts.append(p)
        m.add(*lock_mesh(pts, width + J(0.03), 0.06, root_w=0.85, twist=J(0.4), taper=0.3))
    knot = [Vector(tie) + out_dir * 0.02 * k for k in range(4)]  # the tie
    m.add(*lock_mesh(knot, 0.2, 0.12, root_w=1.0))


FRINGE = [(-0.74, 0.2, -0.03, 0.22), (-0.55, 0.24, -0.08, 0.24), (-0.36, 0.18, 0.06, 0.2),
          (-0.2, 0.26, -0.1, 0.24), (-0.02, 0.36, 0.04, 0.2), (0.14, 0.24, -0.1, 0.24),
          (0.32, 0.18, 0.05, 0.2), (0.5, 0.24, -0.06, 0.24), (0.72, 0.2, 0.04, 0.22)]


def base_top(m, J, n=14, tip=0.28, flare=0.14, grav=0.08, wave=0.0, crown_lift=0.18):
    locks(m, J, ring(n, 0.6), lambda p: hairline(p) + 0.3 + abs(J(0.08)), tip, flare=flare, grav=grav,
          lift=0.08, crown_lift=crown_lift, start=0.05, wave=wave)


def curtain_bangs(m, J, n=5, base_len=0.28, step=0.06, sweep=0.14, wave=0.03):
    part = Vector((0, 1.0, -0.3)).normalized()
    for sgn in (1, -1):  # parted in the middle, curving outward
        for k, phi in enumerate(spread(0.1, 0.72, n)):
            pts = lock_path(sgn * phi + J(0.03), 0.02, hairline(phi) + 0.02, base_len + step * k + J(0.03),
                            flare=0.05, gravity=0.04, sweep=sgn * (sweep + 0.02 * k), lift=0.05 + 0.012 * (k % 2),
                            crown_lift=0.2, crown=part, wave=wave)
            m.add(*lock_mesh(pts, 0.23 + J(0.02), 0.045, twist=J(0.3)))


# ---------------------------------------------------------------- SHORT styles
def style_curtain(seed=11):
    """References/Char/hair_3.jpg: messy wavy hair with a middle part and curtain bangs"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    locks(m, J, ring(12, 1.9), lambda p: hairline(p) + 0.06, 0.3, flare=0.16, grav=0.06, width=0.27, wave=0.035)
    locks(m, J, both_sides(0.9, 1.9, 6), lambda p: hairline(p) + 0.1, 0.32, flare=0.2, grav=0.06, wave=0.04,
          sweep=lambda p: math.copysign(0.06, p), width=0.26)
    base_top(m, J, 14, wave=0.03)
    curtain_bangs(m, J)
    for x in (0.06, -0.05):  # loose strands over the parting
        base = cap_point(Vector((x, 0.9, -1)), 0.05)
        pts = [base + Vector((x * 0.6 * k / 6, -0.42 * k / 6, -0.04 * math.sin(k / 6 * math.pi))) for k in range(7)]
        m.add(*lock_mesh(pts, 0.08, 0.03, root_w=0.9))
    return m


def style_spiky(seed=21):
    """(my design) bold shounen spikes pointing up and back"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    # big spikes standing up and back from the whole top of the head
    for ring_el, n, ln, w in [(0.95, 6, 0.72, 0.24), (0.7, 10, 0.66, 0.24), (0.42, 13, 0.52, 0.22)]:
        for k in range(n):
            az = 2 * math.pi * (k + 0.5 * (ring_el < 0.9)) / n + J(0.15)
            if ring_el < 0.6 and abs(math.atan2(math.sin(az), -math.cos(az))) < 0.75:
                continue  # leave the forehead to the bangs
            d = Vector((math.cos(ring_el) * math.sin(az), math.sin(ring_el), -math.cos(ring_el) * math.cos(az)))
            base = cap_point(d, 0.02)
            out = Vector((d.x, 0, d.z))
            direc = (out * 0.55 + Vector((0, 0.75, 0)) + Vector((0, 0, 0.45))).normalized()
            L = ln + J(0.08)
            pts = [base + direc * L * (k2 / 6) + Vector((0, 0, 0.08)) * (k2 / 6) ** 2 for k2 in range(7)]
            m.add(*lock_mesh(pts, w + J(0.03), 0.1, root_w=0.9, twist=J(0.3), taper=0.9))
    locks(m, J, ring(10, 2.0), lambda p: hairline(p) + 0.1, 0.3, flare=0.3, grav=-0.08, back=0.12, width=0.28)
    locks(m, J, both_sides(0.9, 1.9, 5), lambda p: hairline(p) + 0.12, 0.26, flare=0.22, grav=-0.04,
          sweep=lambda p: math.copysign(0.12, p), width=0.24)
    bangs(m, J, [(-0.55, 0.2, -0.04, 0.24), (-0.22, 0.27, 0.02, 0.26), (0.1, 0.25, -0.03, 0.26),
                 (0.42, 0.21, 0.04, 0.24)], grav=0.02, flare=0.1)
    return m


def style_sideswept(seed=31):
    """(my design) clean short sides, long top swept across from a side part"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    locks(m, J, both_sides(0.8, 2.3, 7), lambda p: hairline(p) + 0.14, 0.12, flare=0.05, grav=0.02, width=0.25,
          thick=0.04, lift=0.02)
    locks(m, J, ring(8, 2.3), lambda p: hairline(p) + 0.12, 0.14, flare=0.06, grav=0.03, width=0.26, thick=0.04)
    part = Vector((0.45, 1.0, 0.1)).normalized()
    locks(m, J, spread(-0.3, -2.6, 12), lambda p: hairline(p) + 0.34, 0.32, flare=0.14, grav=0.08, width=0.3,
          thick=0.06, lift=0.07, start=0.02, crown_lift=0.2, crown=part)
    fr = Vector((0.5, 1.0, -0.25)).normalized()
    for k, phi in enumerate(spread(-0.15, -0.95, 5)):
        pts = lock_path(phi, 0.02, hairline(phi) + 0.0, 0.3 + 0.03 * k, flare=0.06, gravity=0.1, sweep=-0.16,
                        lift=0.06 + 0.012 * (k % 2), crown_lift=0.22, crown=fr)
        m.add(*lock_mesh(pts, 0.3 + J(0.02), 0.05, twist=J(0.3)))
    return m


def style_emo(seed=41):
    """(my design) messy layers with a long sharp fringe over one eye"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    locks(m, J, ring(12, 1.8), lambda p: hairline(p) + 0.08, 0.34, flare=0.24, grav=0.03, width=0.27)
    locks(m, J, both_sides(0.8, 1.8, 6), lambda p: hairline(p) + 0.1, 0.36, flare=0.14, grav=0.08, width=0.26)
    base_top(m, J, 14)
    fr = Vector((0.32, 1.0, -0.1)).normalized()
    for k, phi in enumerate(spread(0.3, -0.75, 6)):
        pts = lock_path(phi + J(0.03), 0.02, hairline(phi) + 0.02, 0.5 + 0.04 * k + J(0.04), flare=0.04,
                        gravity=0.08, sweep=-0.13, lift=0.06 + 0.014 * (k % 3), crown_lift=0.2, crown=fr)
        m.add(*lock_mesh(pts, 0.27 + J(0.02), 0.05, twist=J(0.3)))
    return m


def style_bob(seed=51):
    """(my design) rounded jaw-length bob with blunt pointed bangs"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    locks(m, J, ring(22, 0.75), lambda p: hairline(p) + 0.06, lambda p: max(0.12, hairline(p) + 0.06 + 0.46),
          flare=-0.04, grav=0.04, width=0.32, thick=0.06, lift=0.05)
    base_top(m, J, 12, tip=0.2, flare=0.06, grav=0.1)
    bangs(m, J, [(phi, 0.21 + 0.03 * (k % 2), 0.0, 0.25) for k, phi in enumerate(spread(-0.72, 0.72, 9))], grav=0.04)
    return m


# ---------------------------------------------------------------- LONG styles (kept behind the shoulders)
def long_base(m, J, tip_back=1.9, tip_side=1.4, wave=0.03, flare=0.12, wind=0.0):
    # inner layer (fills the gaps) + outer layer of wide, slowly tapering locks
    locks(m, J, ring(16, 1.7, 0.0), lambda p: hairline(p) + 0.03, tip_back * 0.85, flare=flare * 0.6, grav=0.2,
          back=0.12, width=0.42, thick=0.05, lift=0.015, wave=wave * 0.6, waves=3.0, wind=wind, taper=0.3)
    locks(m, J, ring(22, 1.5), lambda p: hairline(p) + 0.05, tip_back, flare=flare, grav=0.2, back=0.15,
          width=0.4, thick=0.055, wave=wave, waves=3.0, wind=wind, taper=0.32)
    locks(m, J, both_sides(0.95, 1.6, 5), lambda p: hairline(p) + 0.08, tip_side, flare=flare * 0.8, grav=0.15,
          back=0.4, width=0.34, wave=wave, waves=3.0, wind=wind, taper=0.35)
    locks(m, J, [0.8, -0.8], lambda p: hairline(p) + 0.04, 0.85, flare=0.02, grav=0.08, width=0.2, wave=wave,
          wind=wind * 0.5)  # face-framing side locks


def style_long_cat(seed=61):
    """References/Char/hair_2.jpg #1: long straight layered hair with cat-ear tufts"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    long_base(m, J)
    base_top(m, J, 12)
    tuft(m, 0.38)
    tuft(m, -0.38)
    bangs(m, J, FRINGE)
    return m


def style_windy(seed=71):
    """References/Char/hair_2.jpg #2: long wispy hair blown to one side"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    long_base(m, J, tip_back=1.7, tip_side=1.3, wave=0.05, flare=0.2, wind=0.55)
    base_top(m, J, 14, flare=0.2, wave=0.03)
    bangs(m, J, [(a, ln, s + 0.06, w) for a, ln, s, w in FRINGE], wave=0.02)
    return m


def style_waves(seed=81):
    """References/Char/hair_2.jpg #3: long loose waves with a middle part"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    long_base(m, J, tip_back=1.8, tip_side=1.5, wave=0.1, flare=0.2)
    base_top(m, J, 12, wave=0.04)
    curtain_bangs(m, J, n=4, base_len=0.32, step=0.08, sweep=0.16, wave=0.04)
    return m


def style_layered_cat(seed=91):
    """References/Char/hair_2.jpg #4: fluffy uneven layers to the collarbone with cat-ear tufts"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    locks(m, J, ring(16, 1.5), lambda p: hairline(p) + 0.06, lambda p: 0.7 + 0.35 * abs(math.sin(p * 5)),
          flare=0.22, grav=0.1, back=0.12, width=0.3, wave=0.04)
    locks(m, J, both_sides(0.85, 1.5, 4), lambda p: hairline(p) + 0.08, 0.6, flare=0.2, grav=0.08, back=0.25,
          width=0.27, wave=0.04)
    base_top(m, J, 14, flare=0.18)
    tuft(m, 0.36)
    tuft(m, -0.36)
    bangs(m, J, FRINGE)
    return m


def style_ponytail(seed=101):
    """(my design) high ponytail, neat top, side locks"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    tie = cap_point(Vector((0, 0.55, 1.0)), 0.04)
    locks(m, J, ring(18, 0.7), lambda p: hairline(p) + 0.05, 0.08, flare=0.0, grav=0.0, width=0.3, thick=0.04,
          lift=0.03, start=0.3, crown_lift=0.0)
    bangs(m, J, FRINGE)
    locks(m, J, [0.78, -0.78], lambda p: hairline(p) + 0.04, 0.6, flare=0.02, grav=0.06, width=0.18, wave=0.03)
    tail(m, J, tie, (0, 0.4, 1), 1.8, n=13, rad=0.17, flare=0.22, wave=0.05, width=0.32)
    return m


def style_twintails(seed=111):
    """(my design) twin tails tied high on both sides"""
    global J
    rnd, J = _rng(seed)
    m = Mesh()
    m.add(*cap_mesh())
    locks(m, J, ring(18, 0.7), lambda p: hairline(p) + 0.05, 0.1, flare=0.02, grav=0.02, width=0.3, thick=0.04,
          lift=0.03, start=0.25)
    base_top(m, J, 10, tip=0.18, flare=0.08)
    bangs(m, J, FRINGE)
    for sgn in (1, -1):
        tie = cap_point(Vector((sgn * 1.0, 0.55, 0.35)), 0.04)
        tail(m, J, tie, (sgn, 0.2, 0.45), 1.8, n=11, rad=0.15, flare=0.2, wave=0.05, width=0.3)
    return m


SHORT = ["Fluffy", "Curtain", "Spiky", "SideSwept", "Emo", "Bob"]
LONG = ["LongCat", "Windy", "Waves", "LayeredCat", "Ponytail", "TwinTails"]


def _styled(fn, flare=0.25, curl=0.11, wisp=14, seed=3, filler=26, dense=1.8):
    """run a style with its silhouette settings and add inward-curling stray strands"""
    def build():
        SHAPE.update(flare=flare, curl=curl, dense=dense)
        m = fn()
        # filler layer: short wide locks hugging the head so no scalp shows between the locks (full, dense hair)
        _, J3 = _rng(seed + 50)
        crown = Vector((0.0, 1.0, 0.32)).normalized()
        locks(m, J3, ring(filler, 0.62), lambda p: hairline(p) + 0.1, 0.12, flare=0.0, grav=0.02, width=0.34,
              thick=0.035, start=0.1, lift=0.012, crown_lift=0.04, twist=0.15, crown=crown)
        if wisp:
            _, J2 = _rng(seed)
            wisps(m, J2, wisp, length=(0.35, 0.6), endy_off=(0.08, 0.3), flick=0.06, skip_front=0.7)
        SHAPE.update(flare=0.25, curl=0.11, dense=1.8)
        return m
    return build


STYLES = {
    "Fluffy": _styled(style_fluffy_v3, flare=0.45, curl=0.07, wisp=0, filler=12),  # ref hair_1: fuller
    "Curtain": _styled(style_curtain, seed=4),
    "Spiky": _styled(style_spiky, flare=1.0, curl=0.0, wisp=0),  # flared spikes ARE the style
    "SideSwept": _styled(style_sideswept, seed=5),
    "Emo": _styled(style_emo, seed=6),
    "Bob": _styled(style_bob, curl=0.16, wisp=8, seed=7),
    "LongCat": _styled(style_long_cat, curl=0.08, seed=8, filler=12, dense=1.4),
    "Windy": _styled(style_windy, flare=0.6, curl=0.05, seed=9, filler=14, dense=1.4),
    "Waves": _styled(style_waves, curl=0.08, seed=10, filler=16, dense=1.4),
    "LayeredCat": _styled(style_layered_cat, curl=0.12, seed=11),
    "Ponytail": _styled(style_ponytail, curl=0.08, wisp=8, seed=12),
    "TwinTails": _styled(style_twintails, curl=0.08, wisp=8, seed=13),
}


# ---------------------------------------------------------------- Blender preview / export
def to_bl(v, off=(0, 0, 0)):  # roblox (x, y, z) -> blender (-x, z, y)
    return Vector((-v.x + off[0], v.z + off[1], v.y + off[2]))


def mat(name, rgb, rough=0.55):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = tuple((c / 255) ** 2.2 for c in rgb)
    bsdf.inputs["Base Color"].default_value = (*lin, 1)
    bsdf.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*lin, 1)
    return m


def make_obj(name, verts, faces, material, coll, off=(0, 0, 0), smooth=False, uvs=None, center=False):
    import bmesh
    pts = [to_bl(Vector(v), off) for v in verts]
    c = sum(pts, Vector()) / len(pts) if center else Vector()
    me = bpy.data.meshes.new(name)
    me.from_pydata([q - c for q in pts], [], faces)
    me.validate()
    if uvs:
        layer = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                u, v = uvs[me.loops[li].vertex_index]
                layer.data[li].uv = (u, 1.0 - v)
    # every face must point OUTWARD (Roblox does not draw back faces -> holes)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = c
    coll.objects.link(ob)
    return ob


# ---------------------------------------------------------------- strand texture (tinted in game)
TEX_W, TEX_H = 256, 512


def make_hair_texture():
    """light grey strand texture: dark roots, fine strands, an anime highlight band, darker edges.
    It is multiplied by the chosen hair colour in game (SurfaceAppearance.Color)."""
    rnd = random.Random(5)
    img = bpy.data.images.get("HairStrands") or bpy.data.images.new("HairStrands", TEX_W, TEX_H, alpha=False)
    if img.size[0] != TEX_W or img.size[1] != TEX_H:
        img.scale(TEX_W, TEX_H)
    strands = [1.0] * TEX_W  # no strand lines drawn on the hair: clean, smooth surface
    # the anime highlight band: a soft gentle wave across the lock
    band = [0.24 + 0.03 * math.sin(i / TEX_W * 2 * math.pi * 2) for i in range(TEX_W)]
    px = [0.0] * (TEX_W * TEX_H * 4)
    for y in range(TEX_H):
        v = 1.0 - y / (TEX_H - 1)  # image rows go bottom -> top; v = 0 at the root (top row)
        root = 0.55 + 0.45 * min(1.0, v / 0.28)
        tip = 1.0 - 0.18 * max(0.0, (v - 0.75) / 0.25)
        for x in range(TEX_W):
            u = x / (TEX_W - 1)
            edge = 0.9 + 0.1 * math.sin(math.pi * u) ** 0.6
            val = strands[x] * root * tip * edge
            d = abs(v - band[x])
            if d < 0.035:
                val = min(1.0, val + 0.35 * (1 - d / 0.035))
            k = (y * TEX_W + x) * 4
            px[k] = px[k + 1] = px[k + 2] = val
            px[k + 3] = 1.0
    img.pixels = px
    path = os.path.join(OUT_DIR, "hair_strands.png")
    os.makedirs(OUT_DIR, exist_ok=True)
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return img


def hair_material(name, tint):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.get("HairStrands") or make_hair_texture()
    mix = next((n for n in nt.nodes if n.type == "MIX" or n.type == "MIX_RGB"), None)
    if tint is None:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:  # preview only: multiply by a hair colour
        if mix is None:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs[0].default_value = 1.0
        ins = [i for i in mix.inputs if i.type == "RGBA"]
        outs = [o for o in mix.outputs if o.type == "RGBA"]
        nt.links.new(tex.outputs["Color"], ins[0])
        ins[1].default_value = (*(((c / 255) ** 2.2) for c in tint), 1)
        nt.links.new(outs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    return m


def box(size, at=(0, 0, 0)):
    sx, sy, sz = (s / 2 for s in size)
    v = [Vector((at[0] + x, at[1] + y, at[2] + z)) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    return v, f


HAIR_COLORS = [(38, 34, 40), (105, 64, 38), (232, 192, 112), (205, 210, 220), (165, 40, 45)]


def build_preview(style="Fluffy"):
    scn = bpy.data.scenes.get("HairGen") or bpy.data.scenes.new("HairGen")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    coll = scn.collection
    hair = STYLES[style]()
    skin = mat("HG_Skin", (234, 184, 146), 0.7)
    shirt = mat("HG_Shirt", (42, 62, 122), 0.8)
    dark = mat("HG_Dark", (30, 26, 30), 0.5)
    for i, col in enumerate([HAIR_COLORS[0], HAIR_COLORS[3], HAIR_COLORS[4]]):
        off = ((1 - i) * 2.6, 0, 3.0)  # blender offset, head centre ~3 m up
        make_obj(f"HG_Head{i}", *box((HEAD, HEAD, HEAD)), skin, coll, off)
        make_obj(f"HG_Torso{i}", *box((1.4, 1.44, 0.85), (0, -1.31, 0)), shirt, coll, off)
        for x in (-0.24, 0.24):
            make_obj(f"HG_Eye{i}{x}", *box((0.15, 0.22, 0.04), (x, 0.03, -0.615)), dark, coll, off)
        ob = make_obj(f"HG_Hair{i}", hair.v, hair.f, mat(f"HG_Hair{i}", col, 0.45), coll, off, smooth=False)
        ob["style"] = style
    if not scn.world:
        scn.world = bpy.data.worlds.new("HG_World")
    sun = bpy.data.objects.new("HG_Sun", bpy.data.lights.new("HG_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(45), 0, math.radians(-30))
    coll.objects.link(sun)
    print(f"{style}: {len(hair.v)} verts, {len(hair.f)} faces")
    return scn


def build_grid():
    """all 12 styles: short row in front, long row behind"""
    scn = bpy.data.scenes.get("HairGen") or bpy.data.scenes.new("HairGen")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    coll = scn.collection
    skin = mat("HG_Skin", (234, 184, 146), 0.7)
    shirt = mat("HG_Shirt", (42, 62, 122), 0.8)
    dark = mat("HG_Dark", (30, 26, 30), 0.5)
    make_hair_texture()
    hairm = hair_material("HG_HairTex", (92, 62, 44))
    for row, names in enumerate([SHORT, LONG]):
        for i, name in enumerate(names):
            off = ((2.5 - i) * 2.6, row * 8.0, 3.0)
            make_obj(f"HG_Head_{name}", *box((HEAD, HEAD, HEAD)), skin, coll, off)
            make_obj(f"HG_Torso_{name}", *box((1.4, 1.44, 0.85), (0, -1.31, 0)), shirt, coll, off)
            for x in (-0.26, 0.26):
                make_obj(f"HG_Eye_{name}{x}", *box((0.15, 0.24, 0.04), (x, 0.0, -0.615)), dark, coll, off)
            hm = STYLES[name]()
            make_obj(f"HG_Hair_{name}", hm.v, hm.f, hairm, coll, off, smooth=True, uvs=hm.uv)
            print(name, len(hm.f), "faces")
    if not scn.world:
        scn.world = bpy.data.worlds.new("HG_World")
    sun = bpy.data.objects.new("HG_Sun", bpy.data.lights.new("HG_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(45), 0, math.radians(-30))
    coll.objects.link(sun)


def export_hair():
    """Assets/Blender/CharacterKit/hair_kit.glb: every style (UVs + embedded strand texture) + anchors"""
    scn = bpy.data.scenes.get("HairExport") or bpy.data.scenes.new("HairExport")
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    coll = scn.collection
    make_hair_texture()
    m = hair_material("KIT_HairTex", None)
    for hid, fn in STYLES.items():
        hm = fn()
        make_obj(f"K__Hair__{hid}__Head__Hair__Hair", hm.v, hm.f, m, coll, smooth=True, uvs=hm.uv, center=True)
    grey = mat("KIT_anchor", (255, 0, 255))
    for nm, at in [("Anchor_O", (0, 0, 0)), ("Anchor_X", (1, 0, 0)), ("Anchor_F", (0, 0, -1))]:
        make_obj(nm, *box((0.06, 0.06, 0.06), at), grey, coll, center=True)
    path = os.path.join(OUT_DIR, "hair_kit.glb")
    with bpy.context.temp_override(scene=scn, view_layer=scn.view_layers[0]):
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                                  export_apply=True, export_animations=False, export_cameras=False,
                                  export_lights=False)
    print("exported", path)
    return path


if globals().get("HG_EXPORT"):
    export_hair()
elif not globals().get("HG_NO_RUN"):
    build_grid()
