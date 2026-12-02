"""
Aetherspire Online - TIER 1 GEAR (Lv 1-15), ANIME MMORPG style (user 2026-12-02: "not old-fashioned - cool anime,
modern fantasy MMO"). Sets follow the stat they are made for, 3 options per stat (original designs):
  STR  heavy, angular plate, big pauldrons, glowing core lines
       S1 Crimson Vanguard (black + crimson)   S2 Steel Bastion (white/silver + blue)   S3 Obsidian Berserker (dark iron + orange)
  DEX  fitted coats, hoods / masks / headbands, coat tails, straps, side glow lines
       D1 Shadow Strider (black + teal)        D2 Wind Ranger (white/green + gold)      D3 Azure Duelist (navy + silver)
  INT  long coats / robes with mantles, crystals, rune bands
       I1 Arcane Scholar (white/blue + gold)    I2 Starlight Oracle (indigo + star glow)  I3 Ember Sage (red/black + flame glow)
Pieces per set: Helmet, Armor, Gloves, Boots, Necklace, Ring. Same faceted edge-loop method (facet_lib.py).
Layout: three blocks side by side (STR | DEX | INT), one row per set, one column per piece, each piece fitted into a
0.6 m cell. Own scene "GearAnimeT1".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/gear_anime_t1.py", encoding="utf-8").read())
"""
import os, math, bpy
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCENE = "GearAnimeT1"
SIZE = 1.0
# palette per set: m = main, d = dark, t = trim / secondary, g = glow (emissive), k = accent
SETS = {
    "S1": dict(name="Crimson Vanguard", stat="STR", m=(0.16, 0.15, 0.18), d=(0.08, 0.07, 0.09), t=(0.72, 0.1, 0.12),
               g=(1.0, 0.25, 0.22), k=(0.75, 0.76, 0.8)),
    "S2": dict(name="Steel Bastion", stat="STR", m=(0.86, 0.88, 0.92), d=(0.5, 0.54, 0.62), t=(0.22, 0.3, 0.52),
               g=(0.4, 0.8, 1.0), k=(0.9, 0.75, 0.38)),
    "S3": dict(name="Obsidian Berserker", stat="STR", m=(0.22, 0.2, 0.22), d=(0.12, 0.1, 0.11), t=(0.45, 0.32, 0.25),
               g=(1.0, 0.55, 0.12), k=(0.6, 0.58, 0.56)),
    "D1": dict(name="Shadow Strider", stat="DEX", m=(0.1, 0.11, 0.13), d=(0.05, 0.05, 0.07), t=(0.22, 0.26, 0.3),
               g=(0.2, 0.95, 0.85), k=(0.75, 0.78, 0.82)),
    "D2": dict(name="Wind Ranger", stat="DEX", m=(0.9, 0.91, 0.88), d=(0.2, 0.42, 0.3), t=(0.3, 0.62, 0.4),
               g=(0.55, 1.0, 0.6), k=(0.92, 0.74, 0.34)),
    "D3": dict(name="Azure Duelist", stat="DEX", m=(0.12, 0.17, 0.36), d=(0.06, 0.08, 0.2), t=(0.78, 0.8, 0.86),
               g=(0.45, 0.7, 1.0), k=(0.92, 0.92, 0.96)),
    "I1": dict(name="Arcane Scholar", stat="INT", m=(0.92, 0.93, 0.96), d=(0.2, 0.34, 0.66), t=(0.9, 0.72, 0.32),
               g=(0.45, 0.85, 1.0), k=(0.26, 0.42, 0.78)),
    "I2": dict(name="Starlight Oracle", stat="INT", m=(0.24, 0.16, 0.42), d=(0.12, 0.08, 0.24), t=(0.78, 0.7, 0.95),
               g=(0.85, 0.7, 1.0), k=(0.95, 0.85, 0.5)),
    "I3": dict(name="Ember Sage", stat="INT", m=(0.5, 0.08, 0.1), d=(0.1, 0.06, 0.07), t=(0.85, 0.6, 0.28),
               g=(1.0, 0.5, 0.15), k=(0.2, 0.16, 0.16)),
}
VARIANTS = {"Base": {}}
SHARED = {"dark": (0.06, 0.06, 0.08), "glass": (0.55, 0.85, 1.0)}
GLOW = {"glass": 1.5}
for sid, s in SETS.items():
    for k in "mdtgk":
        SHARED[sid + k] = s[k]
    GLOW[sid + "g"] = 3.0
VERT_HOOK = None
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "facet_lib.py"), encoding="utf-8").read())


# ---------------------------------------------------------------- shape helpers
def ring(z, r, n=10, sx=1.0, sy=1.0, rot=0.0, x=0.0, y=0.0, wob=0.0):
    return [Vector((x + math.cos(math.radians(rot + k * 360 / n)) * r * sx * (1 + RNG.uniform(-wob, wob)),
                    y + math.sin(math.radians(rot + k * 360 / n)) * r * sy * (1 + RNG.uniform(-wob, wob)), z))
            for k in range(n)]


def revolve(dst, prof, col, n=10, sx=1.0, sy=1.0, rot=0.0, cap0="flat", cap1=None, colf=None, wob=0.015):
    rs = [ring(z, r, n, sx, sy, rot, wob=wob) for z, r in prof]
    add(dst, loft(rs, colf or (lambda i, j: col), cap0=cap0, cap1=cap1))


def tube(dst, pts, radii, col, n=6, squash=1.0, closed=False, cap=True):
    pts = [Vector(p) for p in pts]
    rs, m = [], len(pts)
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % m] - pts[(i - 1) % m]) if closed else (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)])
        t.normalize()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        w = t.cross(u).normalized()
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        rs.append([p + (u * math.cos(math.radians(k * 360 / n)) + w * math.sin(math.radians(k * 360 / n)) * squash) * r
                   for k in range(n)])
    if closed:
        rs.append(rs[0])
        add(dst, loft(rs, lambda i, j: col))
    else:
        add(dst, loft(rs, lambda i, j: col, cap0="flat" if cap else None, cap1="flat" if cap else None))


def gem(dst, c, r, h, col, n=6, nrm=(0, -1, 0)):
    nrm = Vector(nrm).normalized()
    sd = nrm.cross(Vector((0, 0, 1)))
    if sd.length < 1e-3:
        sd = Vector((1, 0, 0))
    sd.normalize()
    up = sd.cross(nrm).normalized()
    c = Vector(c)
    rim = [c + (sd * math.cos(math.radians(k * 360 / n)) + up * math.sin(math.radians(k * 360 / n))) * r for k in range(n)]
    v = rim + [c + nrm * h, c - nrm * h * 0.5]
    add(dst, (v, [((k, (k + 1) % n, n), col) for k in range(n)] + [(((k + 1) % n, k, n + 1), col) for k in range(n)]))


def plate(dst, pts, nrm, t, col):
    """closed thin plate from a polygon outline lying roughly in a plane (normal nrm)"""
    nrm = Vector(nrm).normalized()
    n = len(pts)
    lo = [Vector(p) - nrm * t / 2 for p in pts]
    hi = [Vector(p) + nrm * t / 2 for p in pts]
    f = [(tuple(range(n - 1, -1, -1)), col), (tuple(range(n, 2 * n)), col)]
    for k in range(n):
        a, b = k, (k + 1) % n
        f.append(((a, b, b + n, a + n), col))
    add(dst, (lo + hi, f))


def glowline(dst, pts, col, r=0.007):
    tube(dst, pts, r, col, n=4)


def xform(dst, sub, M, mirror=False):
    add(dst, ([M @ v for v in sub[0]], [(tuple(reversed(ix)) if mirror else ix, c) for ix, c in sub[1]]))


def torso(dst, secs, colf, n=12, cap_top="dark"):
    rs = [ring(z, 1.0, n, sx=w, sy=d, wob=0.02) for z, w, d in secs]
    add(dst, loft(rs, colf, cap0="flat", cap1=((0, 0, secs[-1][0] - 0.02), cap_top)))


# ================================================================ HELMETS
def helmet(sid):
    S = SETS[sid]["stat"]
    m, d, t, gl, k = (sid + c for c in "mdtgk")
    g = ([], [])
    if S == "STR":
        # angular full helm: 8-sided dome, dark visor band with a glow slit, cheek guards
        revolve(g, [(0.0, 0.15), (0.07, 0.165), (0.15, 0.15), (0.21, 0.1), (0.245, 0.03)], m, n=8, rot=22.5, sy=1.12,
                cap1=((0, 0, 0.25), m), colf=lambda i, j: d if j in (3, 4) else m)
        plate(g, [(-0.12, -0.17, 0.07), (0.12, -0.17, 0.07), (0.1, -0.175, 0.12), (-0.1, -0.175, 0.12)], (0, -1, 0), 0.02, d)
        glowline(g, [(-0.09, -0.19, 0.095), (0.09, -0.19, 0.095)], gl, r=0.008)
        for s in (-1, 1):
            plate(g, [(s * 0.15, -0.08, 0.1), (s * 0.165, -0.15, 0.04), (s * 0.13, -0.16, -0.06), (s * 0.15, -0.05, -0.02)],
                  (s, -0.3, 0), 0.02, t)
        if sid == "S1":      # swept-back horns
            for s in (-1, 1):
                add(g, horn(Vector((s * 0.12, 0.0, 0.17)), (s * 0.6, 0.3, 0.6), (0, 1, 0), 0.2, 0.03, t, d, bend=0.9, segs=4))
        elif sid == "S2":    # tall fin crest
            plate(g, [(0, -0.12, 0.2), (0, 0.0, 0.42), (0, 0.18, 0.3), (0, 0.12, 0.2)], (1, 0, 0), 0.02, t)
            glowline(g, [(0.012, -0.08, 0.24), (0.012, 0.0, 0.36), (0.012, 0.12, 0.28)], gl, r=0.005)
        else:                # three spikes + glow cracks
            for a in (-25, 0, 25):
                add(g, horn(Vector((math.sin(math.radians(a)) * 0.08, 0.02, 0.22)), (math.sin(math.radians(a)), 0.2, 1),
                            (0, 1, 0), 0.16, 0.03, k, d, bend=0.3, segs=3))
            glowline(g, [(0.06, -0.155, 0.17), (0.1, -0.14, 0.2), (0.13, -0.1, 0.18)], gl, r=0.005)
    elif S == "DEX":
        if sid == "D1":      # hood + face mask with a glow edge
            revolve(g, [(0.0, 0.17), (0.08, 0.175), (0.16, 0.15), (0.23, 0.1), (0.27, 0.04)], m, n=10, sy=1.12,
                    colf=lambda i, j: d if j in (2, 3, 4) else m)
            add(g, horn(Vector((0, 0.05, 0.25)), (0, 0.6, 0.8), (0, 1, -0.6), 0.2, 0.05, m, d, bend=1.0))
            plate(g, [(-0.14, -0.15, 0.0), (0.14, -0.15, 0.0), (0.1, -0.2, 0.07), (0, -0.22, 0.09), (-0.1, -0.2, 0.07)],
                  (0, -1, 0.3), 0.02, t)
            glowline(g, [(-0.1, -0.215, 0.075), (0, -0.235, 0.095), (0.1, -0.215, 0.075)], gl, r=0.005)
        elif sid == "D2":    # headband with long flowing tails + goggles
            revolve(g, [(0.06, 0.165), (0.11, 0.168)], m, n=10, sy=1.1, cap0="flat", cap1="flat")
            for s in (-1, 1):
                tube(g, [(s * 0.03, 0.17, 0.09), (s * 0.06, 0.3, 0.05), (s * 0.05, 0.42, -0.04), (s * 0.08, 0.5, -0.12)],
                     [0.022, 0.02, 0.016, 0.01], t, n=4, squash=0.25)
                revolve(g, [(0.12, 0.045), (0.15, 0.04)], k, n=8, cap0="flat", cap1=((0, 0, 0.152), "glass"))
            for o in g[0][-40:]:
                pass
            sub = ([], [])
            for s in (-1, 1):
                revolve(sub, [(0.0, 0.042), (0.03, 0.038)], k, n=8, cap0="flat", cap1=((0, 0, 0.034), "glass"))
                xform(g, sub, Matrix.Translation((s * 0.06, -0.15, 0.2)) @ Matrix.Rotation(math.radians(80), 4, "X"))
                sub = ([], [])
            glowline(g, [(-0.16, -0.06, 0.085), (0, -0.19, 0.085), (0.16, -0.06, 0.085)], gl, r=0.005)
        else:                # half helm with a wrap-around glass visor
            revolve(g, [(0.08, 0.165), (0.14, 0.16), (0.2, 0.12), (0.24, 0.05)], m, n=10, sy=1.1,
                    cap1=((0, 0, 0.245), m))
            plate(g, [(-0.16, -0.08, 0.06), (-0.12, -0.17, 0.05), (0.12, -0.17, 0.05), (0.16, -0.08, 0.06),
                      (0.16, -0.08, 0.11), (0.12, -0.18, 0.11), (-0.12, -0.18, 0.11), (-0.16, -0.08, 0.11)],
                  (0, -1, 0), 0.015, "glass")
            plate(g, [(0, -0.1, 0.24), (0, 0.05, 0.3), (0, 0.2, 0.22), (0, 0.1, 0.2)], (1, 0, 0), 0.015, t)
            glowline(g, [(-0.12, -0.17, 0.13), (0.12, -0.17, 0.13)], gl, r=0.005)
    else:  # INT
        if sid == "I1":      # circlet with a floating crystal + rune glow
            revolve(g, [(0.0, 0.16), (0.03, 0.165)], t, n=12, sy=1.1, cap0="flat", cap1="flat")
            gem(g, (0, -0.19, 0.03), 0.03, 0.035, gl)
            add(g, horn(Vector((0, -0.17, 0.12)), (0, 0, 1), (0, 1, 0), 0.12, 0.03, gl, gl, bend=0.0, segs=3))
            for s in (-1, 1):
                plate(g, [(s * 0.16, -0.02, 0.0), (s * 0.24, 0.06, 0.12), (s * 0.18, 0.04, 0.03)], (s, 0, 0), 0.012, k)
        elif sid == "I2":    # sharp wide-brim hat with a star
            revolve(g, [(0.0, 0.3), (0.02, 0.24), (0.04, 0.15), (0.16, 0.12), (0.28, 0.06)], m, n=8, rot=22.5,
                    cap0="flat", colf=lambda i, j: d if i == 0 else m)
            add(g, horn(Vector((0, 0.0, 0.27)), (0, 0.3, 1), (0, 1, -0.3), 0.18, 0.06, m, d, bend=0.8))
            revolve(g, [(0.05, 0.155), (0.08, 0.15)], t, n=8, rot=22.5, cap0="flat", cap1="flat")
            gem(g, (0, -0.16, 0.065), 0.035, 0.03, gl, n=4)
        else:                # hood with a horned crown and flame runes
            revolve(g, [(0.0, 0.17), (0.08, 0.17), (0.16, 0.145), (0.23, 0.1), (0.27, 0.04)], m, n=10, sy=1.1,
                    colf=lambda i, j: d if j in (2, 3, 4) else m)
            revolve(g, [(0.06, 0.178), (0.09, 0.18)], t, n=10, sy=1.1, cap0="flat", cap1="flat")
            for s in (-1, 1):
                add(g, horn(Vector((s * 0.1, -0.12, 0.1)), (s * 0.3, -0.2, 1), (0, 1, 0), 0.14, 0.02, t, gl, bend=0.5))
            gem(g, (0, -0.2, 0.08), 0.025, 0.025, gl)
    return g


# ================================================================ ARMOR (chest)
def armor(sid):
    S = SETS[sid]["stat"]
    m, d, t, gl, k = (sid + c for c in "mdtgk")
    g = ([], [])
    if S == "STR":
        torso(g, [(0.0, 0.17, 0.11), (0.12, 0.19, 0.12), (0.3, 0.23, 0.15), (0.44, 0.25, 0.14), (0.52, 0.11, 0.08)],
              lambda i, j: d if i == 0 or j in (5, 6, 7) else m, n=8)
        for z in (0.04, 0.09, 0.14):  # segmented abdomen
            revolve(g, [(z, 0.185), (z + 0.03, 0.19)], d, n=8, sx=1.0, sy=0.64, rot=22.5, cap0="flat", cap1="flat")
        gem(g, (0, -0.16, 0.33), 0.04, 0.03, gl, n=6)  # power core
        for s in (-1, 1):
            glowline(g, [(s * 0.04, -0.155, 0.33), (s * 0.15, -0.13, 0.4), (s * 0.2, -0.08, 0.45)], gl)
            sub = ([], [])
            if sid == "S1":      # angular layered pauldron
                plate(sub, [(0, -0.1, 0), (0.16, -0.08, -0.04), (0.2, 0.0, -0.1), (0.16, 0.1, -0.04), (0, 0.1, 0.02)],
                      (0.3, 0, 1), 0.03, t)
                plate(sub, [(0.02, -0.08, 0.04), (0.12, -0.06, 0.03), (0.14, 0.0, -0.02), (0.1, 0.08, 0.02), (0.02, 0.08, 0.05)],
                      (0.3, 0, 1), 0.03, m)
            elif sid == "S2":    # big rounded shield pauldron
                revolve(sub, [(0.0, 0.13), (0.05, 0.12), (0.09, 0.08), (0.11, 0.02)], m, n=8, sy=1.0,
                        cap1=((0, 0, 0.112), m), colf=lambda i, j: t if i == 0 else m)
            else:                # spiked pauldron
                revolve(sub, [(0.0, 0.11), (0.05, 0.1), (0.08, 0.05)], m, n=6, cap1=((0, 0, 0.09), d))
                for a in (-30, 30):
                    add(sub, horn(Vector((0.03, math.sin(math.radians(a)) * 0.05, 0.07)), (0.5, 0, 1), (0, 0, 1), 0.12,
                                  0.025, k, d, bend=0.2))
            xform(g, sub, Matrix.Translation((s * 0.24, 0, 0.44)) @ Matrix.Rotation(math.radians(s * 35), 4, "Y")
                  @ Matrix.Scale(s, 4, Vector((1, 0, 0))), mirror=s < 0)
    elif S == "DEX":
        torso(g, [(0.0, 0.16, 0.1), (0.14, 0.17, 0.11), (0.3, 0.2, 0.13), (0.44, 0.22, 0.12), (0.52, 0.1, 0.075)],
              lambda i, j: d if j in (5, 6, 7) else m, n=10)
        # high collar + crossing straps + coat tails behind
        revolve(g, [(0.5, 0.1), (0.62, 0.13)], t if sid != "D1" else d, n=10, sy=0.85, cap0="flat", cap1="flat")
        for s in (-1, 1):
            tube(g, [(s * 0.17, -0.1, 0.44), (0, -0.14, 0.24), (-s * 0.16, -0.1, 0.05)], 0.016, d if sid != "D2" else t,
                 n=4, squash=0.4)
            tail = [(s * 0.04, 0.1, 0.06), (s * 0.16, 0.08, 0.06), (s * 0.2, 0.06, -0.3 if sid == "D3" else -0.2),
                    (s * 0.06, 0.12, -0.36 if sid == "D3" else -0.24)]
            plate(g, tail, (0, 1, 0), 0.02, m)
            glowline(g, [(s * 0.2, -0.07, 0.42), (s * 0.19, -0.1, 0.2), (s * 0.15, -0.09, 0.03)], gl)
        if sid == "D1":   # scarf
            revolve(g, [(0.47, 0.13), (0.53, 0.14)], t, n=10, sy=0.9, cap0="flat", cap1="flat")
            tube(g, [(0.08, 0.1, 0.5), (0.14, 0.22, 0.4), (0.12, 0.3, 0.22)], [0.03, 0.025, 0.015], t, n=4, squash=0.3)
        elif sid == "D2":  # short one-shoulder cape
            plate(g, [(-0.25, -0.02, 0.48), (-0.05, 0.14, 0.52), (0.05, 0.16, 0.3), (-0.12, 0.16, 0.12), (-0.28, 0.08, 0.2)],
                  (0, 1, 0.2), 0.02, t)
            gem(g, (-0.2, -0.1, 0.46), 0.022, 0.02, k)
        else:              # light chest plate
            plate(g, [(-0.14, -0.13, 0.28), (0.14, -0.13, 0.28), (0.16, -0.12, 0.42), (0, -0.15, 0.46), (-0.16, -0.12, 0.42)],
                  (0, -1, 0), 0.02, t)
    else:  # INT robe-coat
        torso(g, [(-0.4, 0.27, 0.17), (-0.15, 0.22, 0.14), (0.05, 0.17, 0.11), (0.3, 0.2, 0.13), (0.44, 0.22, 0.12),
                  (0.52, 0.1, 0.075)], lambda i, j: d if j in (5, 6, 7) else m, n=12)
        revolve(g, [(-0.4, 0.272), (-0.36, 0.268)], t, n=12, sy=0.63, cap0="flat", cap1="flat")
        # mantle over the shoulders
        revolve(g, [(0.32, 0.3), (0.42, 0.27), (0.5, 0.14)], d if sid != "I3" else "dark", n=10, sy=0.6, cap0="flat",
                cap1="flat")
        revolve(g, [(0.315, 0.302), (0.33, 0.302)], t, n=10, sy=0.6, cap0="flat", cap1="flat")
        tube(g, [(0, -0.13, -0.38), (0, -0.12, 0.05), (0, -0.14, 0.3)], 0.01, t, n=4)
        gem(g, (0, -0.16, 0.25), 0.04, 0.045, gl)
        for s in (-1, 1):
            glowline(g, [(s * 0.05, -0.13, -0.35), (s * 0.12, -0.12, -0.1), (s * 0.09, -0.12, 0.15)], gl, r=0.006)
        if sid == "I2":
            for (x, z) in ((-0.15, -0.25), (0.17, -0.1), (-0.1, 0.05)):
                gem(g, (x, -0.17, z), 0.022, 0.012, gl, n=4)
        elif sid == "I3":
            revolve(g, [(0.5, 0.11), (0.62, 0.14)], t, n=10, sy=0.85, cap0="flat", cap1="flat")
    return g


# ================================================================ GLOVES (pair, palms to the viewer)
def gloves(sid):
    S = SETS[sid]["stat"]
    m, d, t, gl, k = (sid + c for c in "mdtgk")
    g = ([], [])
    for s in (-1, 1):
        sub = ([], [])
        tube(sub, [(0, 0, 0.2), (0, 0, 0.14), (0, 0, 0.09), (0, 0, 0.04), (0, 0, 0.0)],
             [0.042, 0.05, 0.06, 0.056, 0.04], m if S != "STR" else d, n=8, squash=0.5)
        add(sub, horn(Vector((-0.05, 0, 0.11)), (-1, 0, -0.5), (0, 0, -1), 0.065, 0.022, m if S != "STR" else d, d, bend=0.4))
        if S == "STR":    # gauntlet: big flared cuff plate, knuckle plates, glow
            tube(sub, [(0, 0, 0.32), (0, 0, 0.18)], [0.09, 0.06], m, n=6, squash=0.7)
            for z in (0.03, 0.075):
                plate(sub, [(-0.05, -0.035, z), (0.05, -0.035, z), (0.05, -0.04, z + 0.035), (-0.05, -0.04, z + 0.035)],
                      (0, -1, 0), 0.02, t)
            glowline(sub, [(0, -0.07, 0.3), (0, -0.05, 0.2)], gl)
        elif S == "DEX":  # bracer with glow strip, wrap straps
            tube(sub, [(0, 0, 0.34), (0, 0, 0.2)], [0.058, 0.05], t, n=8, squash=0.7)
            glowline(sub, [(0.03, -0.045, 0.33), (0.03, -0.04, 0.21)], gl)
            for z in (0.24, 0.29):
                tube(sub, [(-0.06, 0, z), (0, -0.05, z + 0.01), (0.06, 0, z)], 0.008, d, n=4)
        else:             # long elegant glove with rune band + crystal
            tube(sub, [(0, 0, 0.38), (0, 0, 0.2)], [0.055, 0.045], m, n=8, squash=0.7)
            revolve(sub, [(0.3, 0.058), (0.32, 0.058)], t, n=8, sy=0.7, cap0="flat", cap1="flat")
            glowline(sub, [(-0.055, -0.01, 0.33), (0, -0.045, 0.335), (0.055, -0.01, 0.33)], gl, r=0.005)
            gem(sub, (0, -0.035, 0.12), 0.018, 0.02, gl)
        M = Matrix.Translation((s * 0.1, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z")
        if s > 0:
            M = M @ Matrix.Scale(-1, 4, Vector((0, 1, 0)))
        xform(g, sub, M, mirror=s > 0)
    return g


# ================================================================ BOOTS (pair)
def boots(sid):
    S = SETS[sid]["stat"]
    m, d, t, gl, k = (sid + c for c in "mdtgk")
    g = ([], [])
    for s in (-1, 1):
        x = s * 0.1
        tall = 0.42 if S != "STR" else 0.38
        pts = [(x, 0.02, tall), (x, 0.02, 0.22), (x, 0.01, 0.08), (x, -0.07, 0.045), (x, -0.18, 0.035)]
        tube(g, pts, [0.07, 0.062, 0.066, 0.056, 0.035], m if S != "STR" else d, n=8, squash=0.85)
        plate(g, [(x - 0.06, 0.07, 0.0), (x + 0.06, 0.07, 0.0), (x + 0.06, -0.2, 0.0), (x - 0.06, -0.2, 0.0)], (0, 0, 1),
              0.02, "dark")
        if S == "STR":   # greave + pointed knee guard + glow
            plate(g, [(x - 0.06, -0.07, 0.08), (x + 0.06, -0.07, 0.08), (x + 0.07, -0.08, 0.3), (x, -0.1, 0.36),
                      (x - 0.07, -0.08, 0.3)], (0, -1, 0), 0.025, m)
            plate(g, [(x - 0.07, -0.09, 0.33), (x + 0.07, -0.09, 0.33), (x, -0.13, 0.46)], (0, -1, 0.3), 0.025, t)
            glowline(g, [(x, -0.105, 0.12), (x, -0.11, 0.28)], gl)
        elif S == "DEX":  # slim boots, straps, side glow line
            for z in (0.16, 0.28):
                revolve(g, [(z, 0.07), (z + 0.02, 0.07)], d, n=8, x=0, sy=1.0, cap0="flat", cap1="flat") if False else \
                    tube(g, [(x - 0.07, 0.02, z), (x, -0.06, z + 0.01), (x + 0.07, 0.02, z)], 0.01, t, n=4)
            glowline(g, [(x + s * 0.068, 0.02, 0.4), (x + s * 0.07, 0.0, 0.1)], gl)
        else:             # elegant boots, trim cuff + crystal
            tube(g, [(x, 0.02, 0.44), (x, 0.02, 0.39)], [0.08, 0.075], t, n=8)
            gem(g, (x, -0.06, 0.36), 0.016, 0.016, gl)
            glowline(g, [(x, -0.065, 0.3), (x, -0.07, 0.12)], gl, r=0.005)
    return g


# ================================================================ NECKLACE + RING
def necklace(sid):
    S = SETS[sid]["stat"]
    m, d, t, gl, k = (sid + c for c in "mdtgk")
    g = ([], [])
    pts = [(math.cos(math.radians(a)) * 0.13, 0, 0.12 + math.sin(math.radians(a)) * 0.12) for a in range(200, 341, 20)]
    tube(g, pts, 0.007, k if S != "INT" else t, n=5)
    if S == "STR":    # shield emblem with a glowing core
        plate(g, [(-0.05, 0, 0.03), (0.05, 0, 0.03), (0.05, 0, -0.03), (0, 0, -0.08), (-0.05, 0, -0.03)], (0, -1, 0),
              0.018, t)
        gem(g, (0, -0.012, -0.005), 0.018, 0.015, gl)
    elif S == "DEX":  # fang / feather blade
        add(g, horn(Vector((0, 0, 0.02)), (0, 0, -1), (0, -1, 0.2), 0.1, 0.022, m if sid != "D1" else t, gl, bend=0.2))
    else:             # crystal / star
        if sid == "I2":
            pts = [(math.cos(math.radians(90 + a * 36)) * (0.05 if a % 2 == 0 else 0.022), 0,
                    -0.02 + math.sin(math.radians(90 + a * 36)) * (0.05 if a % 2 == 0 else 0.022)) for a in range(10)]
            plate(g, pts, (0, -1, 0), 0.015, gl)
        else:
            add(g, horn(Vector((0, 0, 0.02)), (0, 0, -1), (0, -1, 0), 0.11, 0.03, gl, gl, bend=0.0))
            revolve(g, [(0.02, 0.025), (0.035, 0.022)], t, n=6, cap0="flat", cap1="flat")
    return g


def ring_piece(sid):
    S = SETS[sid]["stat"]
    m, d, t, gl, k = (sid + c for c in "mdtgk")
    g = ([], [])
    band = k if S != "INT" else t
    pts = [(math.cos(math.radians(a)) * 0.05, 0, math.sin(math.radians(a)) * 0.05) for a in range(0, 360, 30)]
    tube(g, pts, 0.012 if S == "STR" else 0.009, band, n=6, closed=True)
    if S == "STR":    # heavy signet
        plate(g, [(-0.026, -0.022, 0.062), (0.026, -0.022, 0.062), (0.026, 0.022, 0.062), (-0.026, 0.022, 0.062)],
              (0, 0, 1), 0.016, t)
        gem(g, (0, 0, 0.072), 0.012, 0.012, gl, n=4, nrm=(0, 0, 1))
    elif S == "DEX":  # twin small gems
        for x in (-0.014, 0.014):
            gem(g, (x, 0, 0.06), 0.011, 0.012, gl, nrm=(0, 0, 1))
    else:             # tall crystal
        add(g, horn(Vector((0, 0, 0.055)), (0, 0, 1), (0, 1, 0), 0.065, 0.017, gl, gl, bend=0.0))
    return g


# ================================================================ build + layout
PIECES = [("Helmet", helmet), ("Armor", armor), ("Gloves", gloves), ("Boots", boots), ("Necklace", necklace),
          ("Ring", ring_piece)]
BLOCKS = [("STR", ["S1", "S2", "S3"]), ("DEX", ["D1", "D2", "D3"]), ("INT", ["I1", "I2", "I3"])]
CELL = 0.6
for b, (stat, sids) in enumerate(BLOCKS):
    x0 = b * 6.8
    for row, sid in enumerate(sids):
        for col, (pname, fn) in enumerate(PIECES):
            g = fn(sid)
            ob = build(f"{sid}_{pname}", g[0], g[1], tint=0.04)
            bb = [Vector(c) for c in ob.bound_box]
            lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
            hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
            kk = CELL / max((hi - lo).x, (hi - lo).y, (hi - lo).z)
            ctr = (lo + hi) / 2
            ob.data.transform(Matrix.Scale(kk, 4) @ Matrix.Translation(-Vector((ctr.x, ctr.y, lo.z))))
            ob.location = (x0 + col * 0.85, 0, -row * 0.95)
        tx = bpy.data.curves.new(f"label_{sid}", "FONT")
        tx.body = f"{sid}  {SETS[sid]['name']}"
        tx.size = 0.13
        to = bpy.data.objects.new(f"label_{sid}", tx)
        sc.collection.objects.link(to)
        to.location = (x0 - 1.85, 0, -row * 0.95 + 0.22)
        to.rotation_euler = (math.radians(90), 0, 0)
        to.data.materials.append(material(sid + "t"))
    hd = bpy.data.curves.new(f"head_{stat}", "FONT")
    hd.body = stat
    hd.size = 0.3
    ho = bpy.data.objects.new(f"head_{stat}", hd)
    sc.collection.objects.link(ho)
    ho.location = (x0 + 1.8, 0, 0.9)
    ho.rotation_euler = (math.radians(90), 0, 0)
    ho.data.materials.append(material("S1t" if stat == "STR" else ("D1g" if stat == "DEX" else "I1d")))
preview_light()
print("[GEAR ANIME T1] built", len([o for o in sc.objects if o.type == "MESH"]), "pieces")
