"""
Aetherspire Online - Floor 1 boss REWORK, FIVE fantasy concepts side by side (user 2026-12-11: "design each one in Blender, line them up").
Animals are allowed but must be special fantasy creatures; skills are free, only the damage PATTERN stays
(basic swipe, 90 deg cone, circle burst, lines, arena wipe with safe circles). Arena = Thornlord Briar Court (antler spires, briar hedges).
Low-poly faceted, front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
  A  BRIAR HYDRA        - five-headed thorn-vine serpent coiled on a root mound, flower crests
  B  NINE-TAIL SPIRIT FOX - giant white fox, antler crown, nine tails ending in glowing flowers
  C  GLADE WYRM         - legless bark-scaled dragon coiled round the dais, leaf wings, antler horns
  D  SPECTRAL ANTLER KING - ghost stag with huge glowing antlers and a wooden knight rider
  E  BRIAR KNIGHT LORD  - giant knight in thorn-and-antler armour, stag-head shield, thorn greatsword
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss1_concepts.py", encoding="utf-8").read(), {})
Scene "Boss1Concepts"; renders Boss1Rework/Boss1_ABCDE.png (+ one close-up per boss when B1_CLOSEUPS is set)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT1 = os.path.join(REPO, "Assets", "Blender", "Boss1Rework")
os.makedirs(OUT1, exist_ok=True)
_ns = globals()
V = Vector
_ns["STORM_TAGS"] = ""   # helpers only, no kit
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "storm_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector
_b5 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss5_concepts.py"), encoding="utf-8").read().replace("\r\n", "\n")
exec(_b5.split("# ---------------------------------------------------------------- shape helpers")[1]
     .split("# ---------------------------------------------------------------- A  FORGE TYRANT")[0], _ns)
V = Vector
TAU = math.tau

PAL.update({
    "w_barkL": hexc("8A6A48"), "w_bark": hexc("5E4330"), "w_barkD": hexc("37271B"),
    "w_vg": hexc("3E8A47"), "w_vgD": hexc("22552F"), "w_vgL": hexc("86C45A"), "w_vgS": hexc("B6E070"),
    "w_thorn": hexc("E0463A"), "w_thornD": hexc("8E2B2B"),
    "w_antler": hexc("E8D9A8"), "w_antlerD": hexc("B19B6A"),
    "w_spore": hexc("B07BFF"), "w_sporeD": hexc("6C48B8"), "w_sporeC": hexc("7DFFD0"),
    "w_eye": hexc("FFE45A"), "w_fur": hexc("F4F0E4"), "w_furG": hexc("BFE8C8"), "w_furD": hexc("3A5A44"),
    "w_pink": hexc("F27FA0"), "w_ghost": hexc("A8EBD0"), "w_ghostD": hexc("4FB899"), "w_ghostC": hexc("CFFFEA"),
    "w_stone": hexc("7C8470"), "w_stoneD": hexc("4A5246"), "w_moss": hexc("6E9A52"), "w_gold": hexc("E3AE45"),
    "w_ink": hexc("18241C"), "w_cream": hexc("EFE6CF"), "hero": hexc("7FA8C8"), "ob": hexc("2A2840"),
})
GLOW.update({"w_spore", "w_sporeC", "w_eye", "w_ghostC"})


def P(x, y, z):
    return V((x, y, z))


def leaf(acc, col, base, d, L, w, up=V((0, 0, 1)), depth=0.05):
    base, d = V(base), V(d).normalized()
    s = d.cross(up)
    if s.length < 1e-4:
        s = d.cross(V((1, 0, 0)))
    s = s.normalized() * w / 2
    plate(acc, col, [base, base + d * L * 0.4 + s, base + d * L, base + d * L * 0.4 - s], depth)


def antler(acc, col, base, d, L, r, depth, side=1.0, tipcol=None, lift=0.35):
    """branching antler: main beam + side tines that fork again"""
    base, d = V(base), V(d).normalized()
    mid = base + d * L * 0.5 + V((side * 0.12 * L, -0.08 * L, 0.0))
    tip = base + d * L + V((side * 0.1 * L, -0.12 * L, 0.0))
    limb(acc, col, [base, mid, tip], [r, r * 0.75, 0.012], 5)
    if tipcol:
        rock(acc, tipcol, tip, r * 1.1, seed=3, jit=0.0)
    if depth > 0:
        for t, sgn in ((0.42, 1), (0.7, -1)):
            at = base + d * L * t
            sub = (d * 0.75 + V((side * sgn * 0.9, -0.25, lift))).normalized()
            antler(acc, col, at, sub, L * 0.52, r * 0.62, depth - 1, side * sgn, tipcol, lift)


def eyes(acc, c, dx, r=0.09, col="w_eye", dz=0.0):
    for sx in (-1, 1):
        rock(acc, col, (c[0] + sx * dx, c[1], c[2] + dz), r, (1.5, 0.5, 0.7), seed=1, jit=0.0)


def thorns(acc, pts, n, rad, length, col="w_thorn", rng=None, outward=None):
    rng = rng or random.Random(5)
    for i in range(n):
        t = (i + 0.5) / n * (len(pts) - 1)
        k = min(int(t), len(pts) - 2)
        p = V(pts[k]).lerp(V(pts[k + 1]), t - k)
        o = (V(outward) if outward else V((rng.uniform(-1, 1), rng.uniform(-1, 0.3), rng.uniform(0.2, 1)))).normalized()
        spike(acc, col, p + o * rad * 0.8, p + o * (rad + length), 0.09)


def dais1(acc, rng):
    spun_at(acc, "w_stoneD", 0, 0, [(4.8, -0.5), (4.6, 0.0), (0.0, 0.0)], segs=14)
    ring(acc, "w_moss", (0, 0, 0.03), 3.7, 0.07, 36, math.pi / 2)
    ring(acc, "w_spore", (0, 0, 0.04), 2.5, 0.04, 30, math.pi / 2)
    for k in range(16):
        a = k * TAU / 16
        if math.sin(a) > -0.35:
            h = rng.uniform(1.0, 2.0)
            x, y = math.cos(a) * 4.5, math.sin(a) * 4.5
            spike(acc, "w_barkD", (x, y, -0.1), (x + 0.1, y, h), 0.2, 5)
            spike(acc, "w_thorn", (x + 0.1, y, h - 0.35), (x + 0.12, y, h + 0.1), 0.07, 4)


def hero(acc, x, y):
    box(acc, "hero", (x - 0.17, y, 0.4), (0.24, 0.3, 0.8))
    box(acc, "hero", (x + 0.17, y, 0.4), (0.24, 0.3, 0.8))
    box(acc, "hero", (x, y, 1.15), (0.66, 0.38, 0.7))
    box(acc, "hero", (x, y, 1.72), (0.4, 0.4, 0.4))
    box(acc, "ob", (x + 0.52, y - 0.2, 1.15), (0.08, 0.1, 1.3))


# ---------------------------------------------------------------- A  BRIAR HYDRA
def hydra(acc, rng):
    rock(acc, "w_bark", (0, 1.7, 1.3), 2.3, (1.4, 1.25, 0.7), sub=2, jit=0.1, seed=3)
    rock(acc, "w_barkD", (0, 2.6, 0.9), 1.8, (1.5, 1.1, 0.55), seed=4)
    for k in range(10):                                  # root ridges spreading over the dais
        a = k * TAU / 10 + 0.2
        c, s = math.cos(a), math.sin(a)
        limb(acc, "w_barkD" if k % 2 else "w_bark", [P(c * 1.6, 1.7 + s * 1.3, 0.8), P(c * 3.1, 1.7 + s * 2.6, 0.4), P(c * 4.0, 1.7 + s * 3.2, 0.08)],
             [0.55, 0.38, 0.12], 6)
    for k in range(7):                                   # glowing spore sacs along the back
        a = k * 0.8 - 2.4
        rock(acc, "w_spore", (math.sin(a) * 1.6, 2.4 + math.cos(a) * 0.8, 2.2 + (k % 2) * 0.35), 0.34 + 0.06 * (k % 3), (1, 1, 1.2), seed=k)
        spike(acc, "w_thorn", (math.sin(a) * 1.7, 2.4 + math.cos(a) * 0.9, 1.9), (math.sin(a) * 2.2, 2.5 + math.cos(a) * 1.2, 2.8), 0.12)
    heads = ((-4.0, 4.2, "w_pink"), (-2.0, 5.9, "w_sporeC"), (0.0, 7.3, "w_gold"), (2.0, 5.8, "w_spore"), (4.0, 4.3, "w_thorn"))
    for i, (hx, hh, fc) in enumerate(heads):
        base = P(hx * 0.32, 1.5, 2.1)
        sw = (1 if i % 2 else -1) * 0.7
        pts = [base, P(hx * 0.5 + sw, 1.2, hh * 0.35), P(hx * 0.95 - sw * 0.6, 0.1, hh * 0.68), P(hx * 1.02, -0.5, hh * 0.92), P(hx, -0.95, hh)]
        limb(acc, "w_vgD" if i % 2 else "w_vg", pts, [1.15, 0.8, 0.58, 0.46, 0.42], 8)
        for j in range(1, 3):                           # vine wraps around the neck
            c = V(pts[j])
            ring(acc, "w_vgL", c, 0.75 - j * 0.1, 0.07, 10, math.pi / 2)
        thorns(acc, pts, 6, 0.5, 0.45, rng=rng, outward=V((hx * 0.4, 0.3, 0.9)).normalized() if False else None)
        H = P(hx, -1.35, hh + 0.05)
        rock(acc, "w_vg", H, 0.62, (0.9, 1.15, 0.85), sub=1, jit=0.04, seed=i + 10)        # skull
        limb(acc, "w_vgL", [H + P(0, -0.3, -0.05), H + P(0, -1.2, -0.22)], [0.4, 0.27], 6)  # snout
        limb(acc, "w_vgD", [H + P(0, -0.15, -0.38), H + P(0, -1.0, -0.55)], [0.28, 0.14], 5)  # lower jaw
        rock(acc, "w_spore", H + P(0, -0.7, -0.38), 0.18, (1.2, 1.3, 0.5), seed=2, jit=0.0)   # mouth glow
        for sx in (-1, 1):
            spike(acc, "w_antler", H + P(sx * 0.2, -0.95, -0.2), H + P(sx * 0.22, -0.85, -0.78), 0.06)
        eyes(acc, H + P(0, -0.58, 0.22), 0.3, 0.1)
        for sx in (-1, 1):                              # antler horns
            antler(acc, "w_antler", H + P(sx * 0.25, 0.12, 0.45), P(sx * 0.55, 0.35, 1.0), 1.5, 0.11, 1, side=sx)
        for k in range(7):                              # flower crest behind the head
            a = (k - 3) * 0.42
            leaf(acc, fc, H + P(0, 0.3, 0.1), P(math.sin(a), 0.9, 0.45 + math.cos(a) * 0.55), 1.0, 0.45, up=P(0, 1, 0))
        rock(acc, fc, H + P(0, 0.35, 0.15), 0.17, seed=1, jit=0.0)


# ---------------------------------------------------------------- B  NINE-TAIL SPIRIT FOX
def fox(acc, rng):
    rock(acc, "w_fur", (0, -0.7, 2.7), 1.15, (0.95, 1.2, 1.05), seed=2)
    rock(acc, "w_fur", (0, 0.6, 2.6), 1.25, (0.85, 1.4, 0.92), seed=3)
    rock(acc, "w_furG", (0, 1.9, 2.6), 1.05, (0.9, 1.1, 0.95), seed=4)
    limb(acc, "w_fur", [P(0, -1.2, 3.1), P(0, -1.8, 4.0)], [0.75, 0.55], 7)
    H = P(0, -2.2, 4.4)
    rock(acc, "w_fur", H, 0.72, (1.05, 1.0, 0.9), sub=2, jit=0.04, seed=5)
    limb(acc, "w_fur", [H + P(0, -0.4, -0.12), H + P(0, -1.5, -0.4)], [0.46, 0.14], 7)
    rock(acc, "w_ink", H + P(0, -1.5, -0.4), 0.16, seed=1, jit=0.0)
    limb(acc, "w_furG", [H + P(0, -0.3, -0.32), H + P(0, -1.2, -0.5)], [0.3, 0.1], 5)
    eyes(acc, H + P(0, -0.66, 0.2), 0.4, 0.13, dz=0.0)
    for sx in (-1, 1):
        crack(acc, [H + P(sx * 0.45, -0.62, 0.05), H + P(sx * 0.78, -0.4, -0.18)], 0.04, "w_spore")   # cheek marks
        plate(acc, "w_fur", [H + P(sx * 0.15, 0.0, 0.55), H + P(sx * 0.85, 0.25, 1.95), H + P(sx * 0.75, 0.1, 0.5)], 0.09)   # ears
        plate(acc, "w_pink", [H + P(sx * 0.25, -0.03, 0.6), H + P(sx * 0.78, 0.18, 1.6), H + P(sx * 0.68, 0.07, 0.58)], 0.05)
        for k in range(3):                              # cheek ruff
            leaf(acc, "w_fur" if k % 2 == 0 else "w_furG", H + P(sx * 0.6, -0.2, -0.1 - k * 0.12), P(sx * 0.8, 0.5, -0.5 - k * 0.15), 1.1, 0.5)
        antler(acc, "w_antler", H + P(sx * 0.3, 0.05, 0.6), P(sx * 0.4, 0.2, 1.0), 2.0, 0.12, 2, side=sx, tipcol="w_sporeC")
    for k in range(5):                                  # chest bib
        leaf(acc, "w_fur", P((k - 2) * 0.25, -1.65, 3.5 - abs(k - 2) * 0.12), P((k - 2) * 0.15, -0.6, -1.0), 1.4, 0.5, up=P(0, 1, 0))
    for sx in (-1, 1):                                  # legs
        limb(acc, "w_fur", [P(sx * 0.55, -0.75, 2.4), P(sx * 0.58, -1.0, 1.25), P(sx * 0.5, -1.1, 0.2)], [0.42, 0.3, 0.22], 6)
        limb(acc, "w_furD", [P(sx * 0.5, -1.08, 0.9), P(sx * 0.5, -1.1, 0.12)], [0.26, 0.24], 6)
        rock(acc, "w_furD", (sx * 0.5, -1.3, 0.2), 0.3, (1, 1.3, 0.6), seed=2)
        limb(acc, "w_fur", [P(sx * 0.8, 1.9, 2.6), P(sx * 0.95, 2.5, 1.3), P(sx * 0.62, 2.1, 0.2)], [0.55, 0.36, 0.22], 6)
        limb(acc, "w_furD", [P(sx * 0.7, 2.25, 0.8), P(sx * 0.62, 2.1, 0.12)], [0.26, 0.24], 6)
        rock(acc, "w_furD", (sx * 0.62, 1.95, 0.2), 0.3, (1, 1.3, 0.6), seed=3)
        crack(acc, [P(sx * 1.15, -0.3, 3.1), P(sx * 1.25, 0.8, 3.0), P(sx * 1.18, 1.9, 3.05)], 0.05, "w_spore")   # flank glow line
    for k in range(6):                                  # spine tufts
        leaf(acc, "w_furG", P(0, -0.6 + k * 0.5, 3.6 - abs(k - 2) * 0.0), P(0, 0.2, 1.0), 0.8, 0.4, up=P(1, 0, 0))
    base = P(0, 2.6, 2.9)
    for i in range(9):                                  # nine tails
        t = (i - 4) / 4.0
        a = t * 1.25
        sa, ca = math.sin(a), math.cos(a)
        r = 1.0 - abs(t) * 0.18
        dz = 0.5 * math.sin(i * 1.9)
        pts = [base, base + P(sa * 1.3, 0.8, 0.9 + ca * 0.7), base + P(sa * 3.1, 1.8 + dz, 2.3 + ca * 1.6 * r),
               base + P(sa * 4.6, 2.9 + dz, 3.2 + ca * 2.3 * r), base + P(sa * 5.8, 3.8 + dz, 3.3 + ca * 2.0 * r)]
        limb(acc, "w_fur" if i % 2 else "w_furG", pts[:4], [0.3, 0.52, 0.4, 0.22], 6)
        limb(acc, "w_furG" if i % 2 else "w_fur", pts[2:], [0.4, 0.26, 0.1], 6)
        for k in range(3):                              # fluffy plume
            leaf(acc, "w_fur", pts[1] + P(0, 0.1, 0.1), (pts[2] - pts[1]).normalized() + P(sa * (k - 1) * 0.4, 0, (k - 1) * 0.15), 1.6, 0.5)
        tip = pts[4]
        rock(acc, "w_sporeC", tip, 0.2, seed=2, jit=0.0)
        for k in range(5):
            b = k * TAU / 5
            leaf(acc, "w_spore" if i % 2 else "w_pink", tip, P(math.cos(b) * 0.6 + sa * 0.5, 0.5, math.sin(b) * 0.6 + 0.35), 0.8, 0.38, up=P(0, 1, 0))


# ---------------------------------------------------------------- C  GLADE WYRM
def wyrm(acc, rng):
    n = 34
    path, rad = [], []
    for k in range(n + 1):
        u = k / n
        th = -math.pi / 2 - (1 - u) * 4.4 * math.pi
        R = 3.9 - 1.9 * u
        path.append(P(math.cos(th) * R, math.sin(th) * R, 0.7 + 1.1 * u))
        rad.append(0.1 + min(1.0, u * 3.0) * 0.55)
    neck = [P(0, -1.9, 1.9), P(0, -1.2, 3.2), P(0, -0.7, 4.8), P(0, -1.5, 6.2), P(0, -2.5, 6.6)]
    limb(acc, "w_vg", path, rad, 8)
    limb(acc, "w_vg", [path[-1]] + neck, [0.65, 0.68, 0.66, 0.6, 0.52, 0.45], 8)
    for i, p in enumerate(path[3::2]):                  # belly plates + dorsal leaf fins
        o = P(p.x, p.y, 0).normalized()
        leaf(acc, "w_vgL", p + P(0, 0, rad[3 + 2 * i] * 0.8), P(0, 0, 1), 0.7 + 0.4 * min(1, i / 6), 0.5, up=o)
        if i % 3 == 0:
            spike(acc, "w_thorn", p + P(0, 0, rad[3 + 2 * i] * 0.7), p + P(0, 0, rad[3 + 2 * i] + 0.95), 0.1)
        ring(acc, "w_barkL", p, rad[3 + 2 * i] * 1.02, 0.05, 8, math.pi / 2 if False else 0.0)
    for i in range(1, 5):                               # neck dorsal fins
        p = neck[i]
        leaf(acc, "w_vgL", p + P(0, 0.4, 0), P(0, 0.6, 0.8), 0.9, 0.45, up=P(1, 0, 0))
    ring(acc, "w_barkL", neck[2], 0.8, 0.07, 10, 0.0)
    tailtip = path[0]
    rock(acc, "w_barkD", tailtip, 0.38, (1, 1, 0.9), seed=3)
    for k in range(5):
        a = k * TAU / 5
        spike(acc, "w_thorn", tailtip, tailtip + P(math.cos(a) * 0.7, math.sin(a) * 0.7, 0.35), 0.1)
    H = neck[-1] + P(0, -0.2, 0.05)
    rock(acc, "w_vg", H, 0.72, (0.95, 1.25, 0.85), sub=2, jit=0.04, seed=6)
    limb(acc, "w_vgL", [H + P(0, -0.4, -0.08), H + P(0, -1.5, -0.35)], [0.48, 0.3], 7)
    limb(acc, "w_vgD", [H + P(0, -0.2, -0.4), H + P(0, -1.3, -0.6)], [0.32, 0.15], 5)
    rock(acc, "w_spore", H + P(0, -0.85, -0.42), 0.2, (1.2, 1.4, 0.5), seed=3, jit=0.0)
    for sx in (-1, 1):
        spike(acc, "w_antler", H + P(sx * 0.2, -1.1, -0.28), H + P(sx * 0.22, -1.0, -0.9), 0.07)
        antler(acc, "w_antler", H + P(sx * 0.3, 0.2, 0.5), P(sx * 0.5, 0.75, 0.75), 2.0, 0.13, 2, side=sx, tipcol="w_sporeC")
        for k in range(3):
            spike(acc, "w_thorn", H + P(sx * 0.62, -0.1 - k * 0.3, -0.25), H + P(sx * 0.95, -0.3 - k * 0.3, -0.5), 0.08)
    eyes(acc, H + P(0, -0.66, 0.26), 0.34, 0.11)
    hub = P(0, -0.2, 4.4)                               # leaf wings
    for sx in (-1, 1):
        limb(acc, "w_barkL", [hub + P(sx * 0.5, 0, 0), hub + P(sx * 2.2, 0.2, 1.8), hub + P(sx * 4.6, 0.5, 3.0)], [0.2, 0.15, 0.08], 5)
        for k in range(7):
            a = k / 6.0
            d = P(sx * (1.0 - a * 0.55), 0.35 - a * 0.6, 0.35 + (1 - a) * 0.75 - a * 1.0)
            leaf(acc, "w_vgL" if k % 2 else "w_vg", hub + P(sx * (0.5 + a * 3.4), 0.05, 0.1 + a * 1.9), d, 3.3 - a * 1.3, 1.15, up=P(0, 1, 0))
        crack(acc, [hub + P(sx * 0.6, 0.1, 0.1), hub + P(sx * 4.0, 0.25, 2.2)], 0.04, "w_sporeC")


# ---------------------------------------------------------------- D  SPECTRAL ANTLER KING
def stag(acc, rng):
    rock(acc, "w_ghost", (0, -0.9, 3.5), 1.4, (0.9, 1.25, 1.0), seed=2)
    rock(acc, "w_ghost", (0, 0.5, 3.4), 1.35, (0.85, 1.6, 0.95), seed=3)
    rock(acc, "w_ghostD", (0, 1.8, 3.35), 1.15, (0.9, 1.1, 0.95), seed=4)
    limb(acc, "w_ghost", [P(0, -1.8, 4.0), P(0, -2.5, 5.4)], [0.8, 0.52], 7)
    for k in range(5):                                  # neck mane of light
        leaf(acc, "w_ghostC", P(0, -1.9 + k * -0.12, 4.3 + k * 0.28), P(0, 0.9, -0.45), 1.4, 0.55, up=P(1, 0, 0))
    H = P(0, -3.1, 5.8)
    rock(acc, "w_ghost", H, 0.58, (0.85, 1.3, 0.85), sub=2, jit=0.04, seed=7)
    limb(acc, "w_ghost", [H + P(0, -0.35, -0.12), H + P(0, -1.35, -0.45)], [0.4, 0.16], 6)
    rock(acc, "w_ghostC", H + P(0, -1.4, -0.45), 0.15, seed=1, jit=0.0)
    eyes(acc, H + P(0, -0.58, 0.2), 0.3, 0.1, "w_ghostC")
    for sx in (-1, 1):
        plate(acc, "w_ghost", [H + P(sx * 0.3, 0.2, 0.3), H + P(sx * 1.35, 0.5, 0.65), H + P(sx * 0.5, 0.0, -0.05)], 0.07)
        antler(acc, "w_ghostC", H + P(sx * 0.3, 0.15, 0.4), P(sx * 0.45, 0.2, 1.0), 3.6, 0.15, 3, side=sx, lift=0.45)
    for sx in (-1, 1):                                  # legs
        limb(acc, "w_ghost", [P(sx * 0.6, -0.9, 2.7), P(sx * 0.62, -1.25, 1.5), P(sx * 0.58, -1.2, 0.2)], [0.36, 0.22, 0.16], 6)
        limb(acc, "w_ghost", [P(sx * 0.8, 1.9, 2.7), P(sx * 0.9, 2.5, 1.5), P(sx * 0.62, 2.1, 0.2)], [0.48, 0.28, 0.17], 6)
        for yy in (-1.2, 2.1):
            rock(acc, "w_ghostC", (sx * 0.6, yy - 0.05, 0.14), 0.24, (1, 1.3, 0.5), seed=2, jit=0.0)
        crack(acc, [P(sx * 1.2, -0.7, 3.5), P(sx * 1.3, 0.6, 3.4), P(sx * 1.2, 1.9, 3.4)], 0.05, "w_ghostC")
    ring(acc, "w_ghostD", P(0, 1.3, 4.9), 3.3, 0.07, 44, 0.0)                              # halo behind the rider
    ring(acc, "w_ghostD", P(0, 1.3, 4.9), 2.7, 0.05, 40, 0.0)
    for k in range(10):
        a = k * TAU / 10
        spike(acc, "w_ghostD", P(0, 1.3, 4.9) + P(math.sin(a) * 3.3, 0, math.cos(a) * 3.3), P(0, 1.3, 4.9) + P(math.sin(a) * 4.0, 0, math.cos(a) * 4.0), 0.08)
    # wooden knight rider
    sc = P(0, 0.2, 4.55)
    for sx in (-1, 1):
        limb(acc, "w_bark", [sc + P(sx * 0.45, 0.1, 0.05), sc + P(sx * 1.05, -0.3, -0.35), sc + P(sx * 1.15, -0.55, -1.1)], [0.26, 0.22, 0.16], 6)
    rock(acc, "w_vgD", sc + P(0, 0, 1.0), 0.75, (0.9, 0.7, 1.15), seed=2)
    plate(acc, "w_vg", [sc + P(-0.5, -0.5, 1.6), sc + P(0.5, -0.5, 1.6), sc + P(0.38, -0.55, 0.6), sc + P(-0.38, -0.55, 0.6)], 0.1)
    for sx in (-1, 1):
        rock(acc, "w_bark", sc + P(sx * 0.82, 0, 1.55), 0.34, seed=3)
        spike(acc, "w_antler", sc + P(sx * 0.9, 0, 1.7), sc + P(sx * 1.05, 0, 2.3), 0.08)
    rock(acc, "w_barkD", sc + P(0, 0, 2.15), 0.38, seed=4)
    eyes(acc, sc + P(0, -0.33, 2.15), 0.14, 0.05)
    for sx in (-1, 1):
        antler(acc, "w_antler", sc + P(sx * 0.18, 0, 2.4), P(sx * 0.4, 0, 1.0), 0.9, 0.05, 1, side=sx)
    limb(acc, "w_barkL", [sc + P(1.0, -0.8, -0.3), sc + P(1.0, -3.3, 2.1)], [0.06, 0.04], 5)
    leaf(acc, "w_spore", sc + P(1.0, -3.2, 2.1), P(0, 0.4, 0.5), 1.2, 0.45, up=P(1, 0, 0))


# ---------------------------------------------------------------- E  BRIAR KNIGHT LORD
def knight(acc, rng):
    for sx in (-1, 1):                                  # legs, greaves, sabatons
        limb(acc, "w_vgD", [P(sx * 0.62, 0, 3.3), P(sx * 0.66, -0.15, 1.8), P(sx * 0.62, 0, 0.5)], [0.52, 0.42, 0.38], 7)
        rock(acc, "w_bark", (sx * 0.64, -0.12, 2.0), 0.55, (1, 0.9, 0.7), seed=2)
        rock(acc, "w_barkD", (sx * 0.62, -0.35, 0.28), 0.55, (0.85, 1.5, 0.5), seed=3)
        spike(acc, "w_thorn", P(sx * 0.66, -0.55, 2.1), P(sx * 0.66, -1.0, 2.2), 0.12)
    rock(acc, "w_barkD", (0, 0, 3.4), 0.95, (1.15, 0.8, 0.5), seed=2)
    for k in range(5):                                  # tassets
        a = (k - 2) * 0.36
        leaf(acc, "w_vg", P(math.sin(a) * 0.95, -math.cos(a) * 0.65, 3.35), P(math.sin(a) * 0.4, -0.2, -1.0), 1.4, 0.55, up=P(0, 1, 0))
    rock(acc, "w_vgD", (0, 0, 4.6), 1.25, (1.15, 0.85, 1.15), sub=2, jit=0.04, seed=4)
    for k in range(3):                                  # breastplate ribs of bark
        plate(acc, "w_bark", [P(-0.8, -0.95, 5.1 - k * 0.5), P(0.8, -0.95, 5.1 - k * 0.5), P(0.7, -1.05, 4.75 - k * 0.5), P(-0.7, -1.05, 4.75 - k * 0.5)], 0.14)
    rock(acc, "w_spore", (0, -1.2, 4.7), 0.28, (1, 0.5, 1.3), seed=2, jit=0.0)
    for sx in (-1, 1):                                  # pauldrons with antlers
        rock(acc, "w_bark", (sx * 1.55, 0, 5.5), 0.82, (1.0, 0.9, 0.7), seed=3 + sx)
        rock(acc, "w_vg", (sx * 1.6, 0, 5.75), 0.62, (1.0, 0.9, 0.5), seed=4 + sx)
        antler(acc, "w_antler", P(sx * 1.7, 0, 6.0), P(sx * 0.5, 0.1, 1.0), 1.7, 0.1, 2, side=sx)
        for k in range(3):
            spike(acc, "w_thorn", P(sx * (1.8 + k * 0.15), -0.35, 5.5 - k * 0.15), P(sx * (2.4 + k * 0.15), -0.55, 5.2 - k * 0.3), 0.1)
    rock(acc, "w_barkD", (0, -0.05, 6.4), 0.62, (0.95, 0.95, 1.05), seed=5)                # helm
    rock(acc, "w_vgD", (0, -0.1, 6.55), 0.66, (0.95, 0.95, 0.8), seed=6)
    box(acc, "w_ink", (0, -0.58, 6.38), (0.6, 0.12, 0.14))
    eyes(acc, (0, -0.66, 6.38), 0.2, 0.07)
    for sx in (-1, 1):
        antler(acc, "w_antler", P(sx * 0.3, 0, 6.85), P(sx * 0.4, 0, 1.0), 1.9, 0.11, 2, side=sx, tipcol="w_spore")
    for k in range(5):
        a = (k - 2) * 0.4
        spike(acc, "w_thorn", P(math.sin(a) * 0.35, 0.3, 6.95), P(math.sin(a) * 0.55, 0.4, 7.4 - abs(k - 2) * 0.12), 0.07)
    # right arm + thorn greatsword
    limb(acc, "w_vgD", [P(1.6, 0, 5.3), P(2.3, -0.7, 4.3), P(2.5, -1.5, 3.5)], [0.4, 0.36, 0.3], 7)
    rock(acc, "w_bark", (2.5, -1.55, 3.45), 0.34, seed=2)
    limb(acc, "w_barkD", [P(2.5, -1.45, 2.8), P(2.5, -1.7, 3.9)], [0.12, 0.12], 6)
    box(acc, "w_gold", (2.5, -1.6, 3.75), (1.2, 0.2, 0.18))
    limb(acc, "w_bark", [P(2.5, -1.7, 3.9), P(2.5, -2.0, 6.5), P(2.55, -2.3, 9.0)], [0.2, 0.16, 0.04], 5)
    for k, z in enumerate((4.8, 5.7, 6.6, 7.5, 8.3)):
        sg = 1 if k % 2 == 0 else -1
        spike(acc, "w_thorn", P(2.5, -1.7 - (z - 3.9) * 0.065, z), P(2.5 + sg * 0.85, -1.85 - (z - 3.9) * 0.065, z + 0.55), 0.09)
    crack(acc, [P(2.5, -1.82, 4.1), P(2.52, -2.1, 7.4)], 0.045, "w_sporeC")
    # left arm + stag-head shield
    limb(acc, "w_vgD", [P(-1.6, 0, 5.3), P(-2.2, -0.8, 4.4), P(-2.2, -1.3, 3.8)], [0.4, 0.36, 0.3], 7)
    sc = P(-2.4, -1.6, 4.1)
    plate(acc, "w_bark", [sc + P(-1.3, 0, 1.6), sc + P(1.3, 0, 1.6), sc + P(1.45, 0, 0.0), sc + P(0, 0, -2.3), sc + P(-1.45, 0, 0.0)], 0.26)
    plate(acc, "w_vg", [sc + P(-1.0, -0.15, 1.3), sc + P(1.0, -0.15, 1.3), sc + P(1.1, -0.15, 0.0), sc + P(0, -0.15, -1.8), sc + P(-1.1, -0.15, 0.0)], 0.12)
    rock(acc, "w_antler", sc + P(0, -0.3, 0.25), 0.55, (0.8, 0.5, 1.1), seed=3)
    limb(acc, "w_antler", [sc + P(0, -0.35, 0.1), sc + P(0, -0.5, -0.75)], [0.3, 0.12], 6)
    rock(acc, "w_thorn", sc + P(0, -0.65, -0.82), 0.14, seed=1, jit=0.0)
    eyes(acc, sc + P(0, -0.6, 0.42), 0.2, 0.07)
    for sx in (-1, 1):
        antler(acc, "w_antler", sc + P(sx * 0.25, -0.3, 0.7), P(sx * 0.55, -0.1, 1.0), 1.4, 0.08, 2, side=sx)
    ring(acc, "w_gold", sc + P(0, -0.1, -0.2), 1.35, 0.05, 5 if False else 20, 0.0)
    for k in range(7):                                  # leaf cape
        x = (k - 3) * 0.45
        leaf(acc, "w_vgD" if k % 2 else "w_vg", P(x, 0.7, 5.9), P(x * 0.3, 0.25, -1.0), 4.2 - abs(k - 3) * 0.3, 0.75, up=P(0, 1, 0))
    thorns(acc, [P(0, 0.75, 5.8), P(0, 0.9, 4.0)], 5, 0.0, 0.5, rng=rng, outward=P(0, 1, 0.3))


# ---------------------------------------------------------------- scene + renders
BOSSES1 = (("A", hydra), ("B", fox), ("C", wyrm), ("D", stag), ("E", knight))
STEP = 15.0


def build_scene():
    scn = bpy.data.scenes.get("Boss1Concepts") or bpy.data.scenes.new("Boss1Concepts")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BOSSES1):
        rng = random.Random(11)
        acc = Acc("boss1" + tag)
        dais1(acc, rng)
        fn(acc, rng)
        hero(acc, -3.9, -3.4)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B1{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B1{tag}_{col}", me)
            ob.location.x = i * STEP
            scn.collection.objects.link(ob)
    world = bpy.data.worlds.get("B1_World") or bpy.data.worlds.new("B1_World")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.09, 0.07, 1)
    bg.inputs["Strength"].default_value = 1.0
    scn.world = world
    for name, energy, colour, rot in (("key", 4.4, (1.0, 0.97, 0.88), (52, 0, -38)), ("rim", 4.2, (0.6, 1.0, 0.8), (68, 0, 145)),
                                      ("fill", 2.4, (0.85, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B1_" + name, bpy.data.lights.new("B1_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B1_Cam", bpy.data.cameras.new("B1_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def aim(cam, target, offset, lens):
    cam.data.lens = lens
    cam.location = target + offset
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def render_all(closeups=False):
    scn, cam = build_scene()
    scn.render.resolution_x, scn.render.resolution_y = 2600, 760
    aim(cam, V((2 * STEP, 0, 4.0)), V((0, -88, 8.0)), 34)
    scn.render.filepath = os.path.join(OUT1, "Boss1_ABCDE.png")
    bpy.ops.render.render(write_still=True)
    if closeups:
        scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
        for i, (tag, _) in enumerate(BOSSES1):
            aim(cam, V((i * STEP, 0.3, 4.1)), V((-6.5, -23.5, 3.0)), 54)
            scn.render.filepath = os.path.join(OUT1, f"Boss1_{tag}.png")
            bpy.ops.render.render(write_still=True)
    print("rendered Boss1 concepts")


if not globals().get("B1_HELPERS_ONLY"):
    render_all(bool(globals().get("B1_CLOSEUPS")))
