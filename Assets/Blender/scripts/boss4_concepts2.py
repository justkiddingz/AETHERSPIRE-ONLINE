"""
Aetherspire Online - Floor 4 boss, round 2: SIX new concepts in the original concept style (user 2026-12-11: the glacier beast and
glacier titan rounds "ไม่เวิค" -> back to our usual approach, 6 new designs). Same stage as boss4_concepts.py (snowy moon altar, ice
peaks, prayer flags), same frost palette; none repeats round 1 (Monarch, Warden, Witch, Ronin, Jotun). Fantasy beings, no skulls.
Each one carries a Floor 4 mechanic in its look (crystals to break, ice pillars to hide behind, knockback, freeze).
  A  HOLLOW MOURNER   - an empty hood floating in a ragged cloak, long sleeves with ice claws, SIX moon lanterns orbiting (lanterns = crystals)
  B  LUNAR IDOL       - a giant cracked moon mask floating before a crescent, two huge stone hands that slam (raid-boss hands)
  C  RIME LANCER      - a centaur knight of ice: frozen steed body, armoured rider, long glacier lance, crescent kite shield
  D  AURORA WYRM      - an ice serpent-dragon coiled round a glacier spire, aurora frill, swept horns (spire = the pillar to hide behind)
  E  THRONE SOVEREIGN - the kingdom's Ice Throne walking on four stone legs, the frozen queen sealed in its seat, two claw-arms
  F  SUMMIT ASCETIC   - a four-armed frost monk floating cross-legged, third-eye glow, a wheel of 12 ice prayer beads behind
Front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss4_concepts2.py", encoding="utf-8").read(), {})
Scene "Boss4Concepts2"; renders Boss4Rework/Boss4v2_<A..F>.png close-ups (sheet built outside Blender)
"""
import bpy, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B4C_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau
PAL.update({"f_void": hexc("0A1120"), "f_moon": hexc("E8ECF2")})


def crescent(acc, col, c, r, th, a0=0.15, a1=0.85, depth=0.3, y=0.0, n=16):
    """vertical crescent in the XZ plane (faces -Y), centre c, outer radius r, max thickness th"""
    c = V(c)
    out, inn = [], []
    for i in range(n + 1):
        u = i / n
        a = math.pi * 2 * (a0 + (a1 - a0) * u)
        t = th * math.sin(math.pi * u) + 0.03
        out.append(c + P(math.cos(a) * r, y, math.sin(a) * r))
        inn.append(c + P(math.cos(a) * (r - t), y, math.sin(a) * (r - t)))
    plate(acc, col, out + inn[::-1], depth)


def hand4(acc, palm, s=1.0, col="f_silver", face=V((0, -1, 0)), up=V((0, 0, 1))):
    palm, face, up = V(palm), V(face).normalized(), V(up).normalized()
    side = up.cross(face).normalized()
    rock(acc, col, palm, 0.55 * s, (1.0, 0.45, 1.1), sub=1, jit=0.05, seed=3)
    for i in range(4):
        u = (i - 1.5) / 1.5
        b = palm + up * 0.5 * s + side * u * 0.38 * s
        limb(acc, col, [b, b + up * 0.45 * s + side * u * 0.08 * s, b + up * 0.8 * s - face * 0.25 * s], [0.13 * s, 0.11 * s, 0.08 * s], 6)
    limb(acc, col, [palm + side * 0.5 * s, palm + side * 0.85 * s + up * 0.3 * s - face * 0.2 * s], [0.13 * s, 0.09 * s], 6)   # thumb
    ring(acc, "f_rune", palm - face * 0.27 * s, 0.32 * s, 0.03, 16, 0.0)


# ---------------------------------------------------------------- A  HOLLOW MOURNER
def mourner(acc, rng):
    spun_at(acc, "f_navy", 0, 0, [(1.35, 1.1), (1.05, 2.1), (0.72, 3.4), (0.95, 4.0), (0.0, 4.05)], segs=14)
    for k in range(14):                                                      # ragged hem
        a = k * TAU / 14
        spike(acc, ("f_navy", "f_navyL")[k % 2], P(math.cos(a) * 1.25, math.sin(a) * 1.25, 1.2),
              P(math.cos(a) * 1.45, math.sin(a) * 1.45, 0.45 - (k % 3) * 0.12), 0.28, 4)
    ring(acc, "f_silver", P(0, 0, 1.6), 1.18, 0.05, 22, math.pi / 2)
    for k in range(10):                                                      # frost mantle
        a = math.pi * (1.05 + 0.9 * k / 9)
        spike(acc, "f_iceL", P(math.cos(a) * 0.9, math.sin(a) * 0.6 + 0.1, 4.0), P(math.cos(a) * 1.35, math.sin(a) * 0.8, 4.45 + (k % 2) * 0.2), 0.12, 4)
    H = P(0, -0.05, 4.6)
    rock(acc, "f_navyL", H, 0.62, (1.0, 1.05, 1.25), sub=2, jit=0.03, seed=4)          # hood
    spike(acc, "f_navyL", H + P(0, 0.35, 0.3), H + P(0, 0.95, 0.9), 0.35, 5)
    rock(acc, "f_void", H + P(0, -0.38, -0.05), 0.4, (0.95, 0.5, 1.05), seed=1, jit=0.0)  # empty face
    eyes(acc, H + P(0, -0.55, 0.02), 0.14, 0.06, "f_glowW")
    for k in range(5):
        icicle(acc, H + P(-0.4 + k * 0.2, -0.45, 0.62), -0.3 - (k % 2) * 0.2, 0.05)     # icicle crown (pointing up)
    for sx in (-1, 1):                                                       # long hanging sleeves + ice claws
        sh = P(sx * 0.85, 0, 3.85)
        el = sh + P(sx * 0.55, -0.55, -0.9)
        cu = el + P(sx * 0.2, -0.75, -0.6)
        limb(acc, "f_navyL", [sh, el, cu], [0.28, 0.32, 0.45], 6)
        spike(acc, "f_navy", cu + P(0, 0.1, -0.1), cu + P(sx * 0.1, 0.2, -1.1), 0.35, 4)
        for k in range(4):
            a = -0.5 + k * 0.33
            spike(acc, "f_iceL", cu + P(math.sin(a) * 0.25, -0.2, -0.1), cu + P(math.sin(a) * 0.45, -0.85, -0.45), 0.06, 4)
        for k in range(4):
            q = cu + P(sx * 0.05 * k, 0.05, -0.3 - 0.2 * k)
            ring(acc, "f_silverD", q, 0.07, 0.02, 8, 0.6 if k % 2 else 2.2)
    for k in range(6):                                                       # six moon lanterns orbiting
        a = k * TAU / 6 + 0.25
        L = P(math.cos(a) * 2.5, math.sin(a) * 2.0, 2.6 + 0.6 * math.sin(k * 1.7))
        limb(acc, "f_silverD", [L + P(0, 0, 0.35), L + P(0, 0, 0.75)], [0.02, 0.02], 4)
        rock(acc, "f_silverD", L + P(0, 0, 0.32), 0.14, (1.2, 1.2, 0.5), seed=2)
        rock(acc, "f_glowW", L, 0.2, (1, 1, 1.25), seed=k, jit=0.0)
        for j in range(4):
            b = j * TAU / 4
            limb(acc, "f_silver", [L + P(math.cos(b) * 0.2, math.sin(b) * 0.2, 0.3), L + P(math.cos(b) * 0.22, math.sin(b) * 0.22, -0.28)], [0.02, 0.02], 3)
        spike(acc, "f_silver", L + P(0, 0, -0.28), L + P(0, 0, -0.5), 0.1, 4)


# ---------------------------------------------------------------- B  LUNAR IDOL
def idol(acc, rng):
    crescent(acc, "f_moon", P(0, 0.9, 4.0), 2.7, 0.9, a0=0.1, a1=0.68, depth=0.35)
    ring(acc, "f_glow", P(0, 0.95, 4.0), 2.85, 0.03, 40, 0.0)
    M = P(0, -0.1, 4.0)
    rock(acc, "f_silver", M, 1.35, (1.0, 0.42, 1.3), sub=2, jit=0.02, seed=3)          # the mask
    rock(acc, "f_silverD", M + P(0, 0.2, 0), 1.25, (1.05, 0.5, 1.32), sub=1, jit=0.03, seed=4)
    for sx in (-1, 1):
        plate(acc, "f_void", [M + P(sx * 0.2, -0.6, 0.35), M + P(sx * 0.75, -0.55, 0.45), M + P(sx * 0.7, -0.55, 0.2), M + P(sx * 0.25, -0.6, 0.15)], 0.06)
        box(acc, "f_glowW", tuple(M + P(sx * 0.48, -0.64, 0.3)), (0.32, 0.03, 0.07))
        crack(acc, [M + P(sx * 0.5, -0.6, 0.15), M + P(sx * 0.55, -0.58, -0.4), M + P(sx * 0.45, -0.52, -0.95)], 0.035, "f_glow")   # tear-cracks
    box(acc, "f_void", tuple(M + P(0, -0.58, -0.6)), (0.5, 0.05, 0.06))                # closed mouth line
    rock(acc, "f_glow", M + P(0, -0.58, 0.95), 0.16, (1, 0.6, 1.3), seed=1, jit=0.0)      # brow gem
    crack(acc, [M + P(0, -0.57, 0.8), M + P(0.3, -0.5, 1.15), M + P(0.2, -0.35, 1.5)], 0.04, "f_glow")
    for k in range(7):                                                       # prayer cloth strips hanging under the mask
        x = -0.9 + k * 0.3
        plate(acc, ("f_navyL", "f_snow", "f_aurora")[k % 3], [M + P(x - 0.12, 0.0, -1.35), M + P(x + 0.12, 0.0, -1.35),
                                                             M + P(x + 0.1, 0.1, -2.6 + (k % 2) * 0.4), M + P(x - 0.1, 0.1, -2.6 + (k % 2) * 0.4)], 0.02)
    hand4(acc, P(-2.6, -0.7, 2.0), 1.1, up=V((0.25, 0, 1)))
    hand4(acc, P(2.7, -0.9, 3.0), 1.1, up=V((-0.2, -0.2, 1)))
    for sx in (-1, 1):                                                       # cuff rings where the arms would be
        ring(acc, "f_glow", P(sx * 2.62, -0.7 + (0.1 if sx > 0 else 0), 1.0 + (1.0 if sx > 0 else 0)), 0.45, 0.04, 16, math.pi / 2)
    for k in range(9):
        a = rng.uniform(0, TAU)
        rock(acc, "f_stone", P(math.cos(a) * 2.2, 0.4 + math.sin(a) * 1.0, rng.uniform(1.0, 6.0)), rng.uniform(0.12, 0.28), sub=1, jit=0.2, seed=k)


# ---------------------------------------------------------------- C  RIME LANCER
def lancer(acc, rng):
    Bd = P(0, 0.9, 1.95)
    rock(acc, "f_ice", Bd, 1.0, (0.72, 1.55, 0.72), sub=2, jit=0.04, seed=2)          # steed body of ice
    rock(acc, "f_navy", Bd + P(0, 0, 0.45), 0.9, (0.82, 1.4, 0.4), seed=3)             # barding
    for k in range(5):
        y = -0.6 + k * 0.4
        plate(acc, ("f_silver", "f_navyL")[k % 2], [Bd + P(-0.78, y - 0.18, 0.25), Bd + P(-0.78, y + 0.18, 0.25), Bd + P(-0.72, y + 0.2, -0.45), Bd + P(-0.72, y - 0.2, -0.45)], 0.03)
        plate(acc, ("f_silver", "f_navyL")[k % 2], [Bd + P(0.78, y - 0.18, 0.25), Bd + P(0.78, y + 0.18, 0.25), Bd + P(0.72, y + 0.2, -0.45), Bd + P(0.72, y - 0.2, -0.45)], 0.03)
    for sx in (-1, 1):
        for fy, kz in ((-0.8, -0.3), (1.0, 0.25)):
            top = Bd + P(sx * 0.45, fy, -0.3)
            knee = top + P(sx * 0.05, kz, -0.85)
            ft = P(top.x + sx * 0.05, top.y + kz * 0.4 - 0.2, 0.18)
            limb(acc, "f_iceD", [top, knee, ft], [0.26, 0.17, 0.16], 6)
            rock(acc, "f_silver", ft, 0.2, (1, 1.2, 0.6), seed=4)
    for k in range(6):                                                       # tail of ice shards
        spike(acc, ("f_iceL", "f_ice")[k % 2], Bd + P(0, 1.45, 0.25), Bd + P(-0.4 + k * 0.16, 2.6 + (k % 2) * 0.3, -0.9 + k * 0.15), 0.12, 4)
    W = Bd + P(0, -1.05, 0.55)
    limb(acc, "f_iceD", [Bd + P(0, -0.9, 0.2), W + P(0, -0.05, 0.6)], [0.5, 0.42], 7)    # waist joining the steed
    T = W + P(0, -0.1, 1.2)
    rock(acc, "f_silver", T, 0.58, (1.15, 0.8, 1.05), sub=2, jit=0.03, seed=5)
    rock(acc, "f_glow", T + P(0, -0.47, 0.1), 0.14, seed=1, jit=0.0)
    for sx in (-1, 1):
        rock(acc, "f_iceL", T + P(sx * 0.7, 0, 0.35), 0.35, (1.2, 1.0, 0.7), sub=1, jit=0.05, seed=6)
        spike(acc, "f_iceL", T + P(sx * 0.8, 0, 0.5), T + P(sx * 1.15, 0.25, 1.1), 0.12, 4)
    H = T + P(0, -0.05, 0.85)
    rock(acc, "f_silver", H, 0.3, (0.9, 1.0, 1.15), sub=2, jit=0.02, seed=7)
    box(acc, "f_glow", tuple(H + P(0, -0.29, 0.03)), (0.3, 0.04, 0.05))
    plate(acc, "f_iceL", [H + P(0, -0.15, 0.25), H + P(0, 0.2, 0.35), H + P(0, 1.2, 0.95), H + P(0, 0.4, 0.15)], 0.06)   # crest fin
    plate(acc, "f_navyL", [T + P(-0.6, 0.35, 0.4), T + P(0.6, 0.35, 0.4), T + P(0.9, 1.7, -1.0), T + P(-0.9, 1.7, -1.0)], 0.04)  # cape
    sr = T + P(0.7, 0, 0.2)
    g = sr + P(0.3, -0.45, -0.45)
    limb(acc, "f_silverD", [sr, sr + P(0.25, 0, -0.35), g], [0.15, 0.13, 0.11], 6)
    d = V((0.05, -1, 0.28)).normalized()
    limb(acc, "f_silver", [g - d * 0.9, g + d * 1.2], [0.07, 0.07], 6)
    spike(acc, "f_silver", g + d * 1.2, g + d * 1.45, 0.22, 6)                          # vamplate
    spike(acc, "f_iceL", g + d * 1.4, g + d * 4.0, 0.2, 5)                              # glacier lance
    sl = T + P(-0.7, 0, 0.2)
    limb(acc, "f_silverD", [sl, sl + P(-0.3, -0.3, -0.4)], [0.15, 0.12], 6)
    S = sl + P(-0.45, -0.5, -0.45)
    plate(acc, "f_navy", [S + P(0, 0, 0.75), S + P(0, -0.1, 0.75) + P(-0.0, 0, 0), S + P(-0.5, 0, 0.55), S + P(-0.45, 0, -0.4), S + P(0, 0, -1.1),
                          S + P(0.45, 0, -0.4), S + P(0.5, 0, 0.55)], 0.1)
    crescent(acc, "f_moon", S + P(0, -0.08, 0.05), 0.35, 0.14, a0=0.2, a1=0.8, depth=0.05)


# ---------------------------------------------------------------- D  AURORA WYRM
def wyrm(acc, rng):
    crystal(acc, P(0, 0.5, 0), 6.2, 0.7, "f_iceD")
    crystal(acc, P(0.5, 0.9, 0), 3.6, 0.4, "f_ice", lean=(0.4, 0.3))
    crystal(acc, P(-0.6, 0.8, 0), 2.8, 0.35, "f_iceL", lean=(-0.4, 0.2))
    pts, rad = [], []
    N = 26
    for i in range(N):
        u = i / (N - 1)
        a = -1.2 + u * TAU * 2.0
        r = 1.5 - 0.35 * u
        pts.append(P(math.cos(a) * r, 0.5 + math.sin(a) * r, 0.35 + 3.9 * u))
        rad.append(0.32 + 0.22 * math.sin(math.pi * min(1, u * 1.4)))
    tail = [P(-2.6, -0.8, 0.1), P(-2.0, 0.2, 0.15)]
    allp = tail + pts
    limb(acc, "f_navyL", allp, [0.12, 0.22] + rad, 7)
    for i in range(2, len(allp) - 1, 2):                                   # dorsal ice fins + belly plates
        q, nx = allp[i], allp[i + 1]
        out = V((q.x, q.y - 0.5, 0)).normalized() if (q.x or q.y - 0.5) else V((1, 0, 0))
        spike(acc, ("f_iceL", "f_ice")[(i // 2) % 2], q + out * 0.2 + P(0, 0, 0.2), q + out * 0.75 + P(0, 0, 0.55) + (nx - q) * 0.4, 0.13, 4)
        rock(acc, "f_silver", q - out * 0.18, 0.2, (1, 1, 0.5), seed=i)
    nk = pts[-1]
    H = P(0.2, -1.5, 5.1)
    limb(acc, "f_navyL", [nk, nk + P(0.1, -0.5, 0.5), H + P(0, 0.45, -0.1)], [0.42, 0.38, 0.34], 7)
    rock(acc, "f_navyL", H, 0.48, (0.8, 1.4, 0.7), sub=2, jit=0.03, seed=5)
    rock(acc, "f_navy", H + P(0, -0.3, -0.3), 0.32, (0.8, 1.3, 0.45), seed=6)          # jaw
    for k in range(6):
        icicle(acc, H + P(-0.2 + k * 0.08, -0.55 + (k % 2) * 0.1, -0.3), 0.18, 0.03)    # fangs
    rock(acc, "f_glowW", H + P(0, -0.35, -0.15), 0.12, seed=1, jit=0.0)                # cold breath glow
    eyes(acc, H + P(0, -0.42, 0.15), 0.22, 0.06, "f_glow")
    for sx in (-1, 1):
        limb(acc, "f_iceL", [H + P(sx * 0.22, 0.2, 0.25), H + P(sx * 0.5, 0.9, 0.6), H + P(sx * 0.6, 1.6, 0.6)], [0.1, 0.07, 0.01], 5)
        for k in range(3):                                                   # aurora frill fanning from the cheeks
            a = 0.4 + k * 0.45
            plate(acc, ("f_aurora", "f_glow", "f_aurora")[k], [H + P(sx * 0.3, 0.3, 0.0), H + P(sx * (0.6 + 0.6 * math.cos(a)), 0.55, 0.6 * math.sin(a) - 0.2),
                                                              H + P(sx * (0.5 + 0.8 * math.cos(a + 0.3)), 0.8, 0.8 * math.sin(a + 0.3) - 0.2)], 0.02)
    for sx in (-1, 1):                                                       # two small fore-claws gripping the spire
        q = pts[18]
        limb(acc, "f_navy", [q, q + P(sx * 0.4, -0.3, -0.3), q + P(sx * 0.55, -0.1, -0.6)], [0.14, 0.11, 0.08], 5)


# ---------------------------------------------------------------- E  THRONE SOVEREIGN
def throne(acc, rng):
    S = P(0, 0.2, 1.7)
    box(acc, "f_stone", tuple(S), (2.6, 2.0, 0.5))
    box(acc, "f_silverD", tuple(S + P(0, 0, 0.3)), (2.4, 1.8, 0.1))
    for sx in (-1, 1):                                                       # four stone legs, walking
        for sy in (-1, 1):
            hip = S + P(sx * 1.15, sy * 0.85, -0.2)
            kn = hip + P(sx * 0.9, sy * 0.4, 0.5)
            ft = P(hip.x + sx * 1.3, hip.y + sy * 0.7, 0.1)
            limb(acc, "f_stoneD", [hip, kn, ft], [0.25, 0.2, 0.16], 5)
            spike(acc, "f_iceL", kn, kn + P(sx * 0.3, sy * 0.1, 0.55), 0.12, 4)
            spike(acc, "f_stoneD", ft + P(0, 0, 0.1), ft + P(0, 0, -0.15), 0.2, 4)
    Bk = S + P(0, 0.9, 1.9)
    plate(acc, "f_iceD", [Bk + P(-1.25, 0, -1.7), Bk + P(1.25, 0, -1.7), Bk + P(1.35, 0, 1.0), Bk + P(0.7, 0, 1.9), Bk + P(0, 0, 2.6),
                          Bk + P(-0.7, 0, 1.9), Bk + P(-1.35, 0, 1.0)], 0.35)       # tall backrest
    plate(acc, "f_ice", [Bk + P(-0.9, -0.2, -1.5), Bk + P(0.9, -0.2, -1.5), Bk + P(1.0, -0.2, 0.9), Bk + P(0, -0.2, 2.1), Bk + P(-1.0, -0.2, 0.9)], 0.06)
    for k in range(7):                                                       # crown of spikes on the backrest
        a = math.pi * (0.15 + 0.7 * k / 6)
        crystal(acc, Bk + P(-math.cos(a) * 1.25, 0.1, 1.0 + math.sin(a) * 1.4), 0.6 + (1 - abs(k - 3) / 3) * 0.7, 0.13, "f_iceL", lean=(-math.cos(a) * 0.4, 0.0))
    rock(acc, "f_glow", Bk + P(0, -0.3, 1.5), 0.3, (1, 0.5, 1.3), seed=1, jit=0.0)       # the throne's eye
    ring(acc, "f_silver", Bk + P(0, -0.32, 1.5), 0.42, 0.05, 18, 0.0)
    Q = S + P(0, 0.35, 0.3)                                                   # the frozen queen in the seat
    spun_at(acc, "f_navyL", Q.x, Q.y, [(0.7, Q.z), (0.55, Q.z + 0.6), (0.3, Q.z + 1.5), (0.0, Q.z + 1.55)], segs=12)
    rock(acc, "f_skin", Q + P(0, -0.05, 1.8), 0.24, (0.9, 0.9, 1.1), sub=2, jit=0.02, seed=4)
    ring(acc, "f_silver", Q + P(0, -0.05, 2.05), 0.2, 0.03, 12, math.pi / 2)
    for k in range(5):
        crystal(acc, Q + P(-0.16 + k * 0.08, -0.05, 2.05), 0.18 + (k % 2) * 0.1, 0.03, "f_iceL")
    for k in range(9):                                                       # ice sealing her in, grown up from the seat
        a = k * TAU / 9
        crystal(acc, Q + P(math.cos(a) * 0.7, math.sin(a) * 0.5, 0), 1.1 + (k % 3) * 0.4, 0.17, ("f_ice", "f_iceL")[k % 2], lean=(math.cos(a) * -0.2, math.sin(a) * -0.15))
    for sx in (-1, 1):                                                       # armrests that became claw-arms
        A0 = S + P(sx * 1.25, 0.2, 0.5)
        E = A0 + P(sx * 0.6, -0.9, 0.9)
        Wr = E + P(sx * 0.1, -1.1, -0.4)
        limb(acc, "f_stone", [A0, E, Wr], [0.3, 0.26, 0.22], 6)
        rock(acc, "f_iceD", E, 0.32, sub=1, jit=0.08, seed=5)
        for k in range(3):
            a = -0.45 + k * 0.45
            spike(acc, "f_iceL", Wr, Wr + P(math.sin(a) * 0.4 + sx * 0.1, -0.7, -0.35), 0.1, 4)
        plate(acc, ("f_navyL", "f_aurora")[sx > 0], [A0 + P(sx * 0.15, -0.2, 0.0), A0 + P(sx * 0.15, 0.4, 0.0), A0 + P(sx * 0.2, 0.4, -1.3), A0 + P(sx * 0.2, -0.2, -1.1)], 0.02)


# ---------------------------------------------------------------- F  SUMMIT ASCETIC
def ascetic(acc, rng):
    D = P(0, 0.2, 0.9)
    spun_at(acc, "f_stone", D.x, D.y, [(0.0, D.z - 0.35), (0.9, D.z - 0.1), (1.15, D.z), (0.0, D.z + 0.02)], segs=10)
    rock(acc, "f_snow", D + P(0, 0, 0.05), 1.05, (1, 1, 0.12), seed=2)
    ring(acc, "f_glow", D + P(0, 0, -0.35), 0.95, 0.03, 20, math.pi / 2)
    L = D + P(0, 0, 0.35)
    for sx in (-1, 1):                                                       # crossed legs in a wide robe
        limb(acc, "f_navyL", [L + P(sx * 0.15, 0.05, 0.1), L + P(sx * 0.85, -0.25, 0.05), L + P(-sx * 0.35, -0.55, 0.0)], [0.3, 0.28, 0.22], 6)
    spun_at(acc, "f_navy", L.x, L.y, [(0.75, L.z + 0.05), (0.6, L.z + 0.5), (0.0, L.z + 0.55)], segs=12)
    T = L + P(0, 0.05, 1.25)
    rock(acc, "f_skin", T, 0.62, (1.2, 0.8, 1.05), sub=2, jit=0.03, seed=3)
    for k in range(3):
        a = k * 0.45 - 0.45
        limb(acc, "f_rune", [T + P(a, -0.5, 0.35), T + P(a * 1.2, -0.52, -0.05), T + P(a, -0.5, -0.4)], [0.025, 0.025, 0.025], 4)
    plate(acc, "f_aurora", [T + P(0.55, -0.1, 0.5), T + P(0.8, -0.05, 0.3), T + P(-0.5, -0.45, -0.7), T + P(-0.75, -0.35, -0.45)], 0.03)   # sash
    for k in range(11):                                                      # ice bead necklace
        a = math.pi * (1.15 + 0.7 * k / 10)
        rock(acc, "f_iceL", T + P(math.cos(a) * 0.5, -0.1 + math.sin(a) * 0.38, 0.45 - math.sin(math.pi * k / 10) * 0.35), 0.07, seed=k, jit=0.0)
    H = T + P(0, -0.05, 0.9)
    rock(acc, "f_skin", H, 0.32, (0.9, 0.95, 1.1), sub=2, jit=0.02, seed=4)
    eyes(acc, H + P(0, -0.3, 0.02), 0.11, 0.035, "f_glowW")
    rock(acc, "f_glow", H + P(0, -0.3, 0.17), 0.06, (0.6, 0.5, 1.4), seed=1, jit=0.0)     # third eye
    for k in range(5):
        a = math.pi * (0.2 + 0.6 * k / 4)
        crystal(acc, H + P(math.cos(a) * 0.3, 0.05, 0.12 + math.sin(a) * 0.22), 0.25 + (k == 2) * 0.25, 0.05, "f_iceL", lean=(math.cos(a) * 0.15, 0))
    for sx in (-1, 1):
        sh = T + P(sx * 0.65, 0, 0.4)                                        # upper arms raised, orbs above
        e = sh + P(sx * 0.55, 0, 0.35)
        w = e + P(sx * 0.1, -0.1, 0.65)
        limb(acc, "f_skin", [sh, e, w], [0.16, 0.13, 0.1], 6)
        rock(acc, "f_glowW", w + P(0, 0, 0.35), 0.22, seed=sx + 3, jit=0.0)
        ring(acc, "f_glow", w + P(0, 0, 0.35), 0.32, 0.025, 14, math.pi / 2)
        sh2 = T + P(sx * 0.55, -0.05, 0.05)                                  # lower arms forward, cupping a moon shard
        e2 = sh2 + P(sx * 0.35, -0.35, -0.35)
        w2 = P(sx * 0.18, T.y - 0.75, T.z - 0.35)
        limb(acc, "f_skin", [sh2, e2, w2], [0.14, 0.12, 0.1], 6)
    crystal(acc, P(0, T.y - 0.8, T.z - 0.4), 0.55, 0.14, "f_glowW")
    C = T + P(0, 0.75, 0.6)                                                   # wheel of 12 ice prayer beads
    ring(acc, "f_silver", C, 2.0, 0.04, 40, 0.0)
    ring(acc, "f_silverD", C, 1.55, 0.03, 36, 0.0)
    for k in range(12):
        a = k * TAU / 12
        q = C + P(math.cos(a) * 2.0, 0, math.sin(a) * 2.0)
        rock(acc, ("f_ice", "f_glow")[k % 3 == 0], q, 0.26 if k % 3 else 0.33, sub=1, jit=0.04, seed=k)
        limb(acc, "f_silverD", [C + P(math.cos(a) * 1.55, 0, math.sin(a) * 1.55), q], [0.02, 0.02], 3)
    for sx in (-1, 1):                                                       # prayer-flag streamers off the wheel
        for k in range(4):
            q = C + P(sx * (2.05 + 0.0), 0.0, -0.2 - k * 0.45)
            plate(acc, ("f_navyL", "f_snow", "f_aurora", "f_snow")[k], [q + P(0, 0, 0.18), q + P(sx * 0.45, 0, 0.18), q + P(sx * 0.4, 0, -0.18), q + P(0, 0, -0.18)], 0.02)


# ---------------------------------------------------------------- scene
BOSSES2 = (("A", mourner), ("B", idol), ("C", lancer), ("D", wyrm), ("E", throne), ("F", ascetic))
STEP = 16.0


def build2():
    scn = bpy.data.scenes.get("Boss4Concepts2") or bpy.data.scenes.new("Boss4Concepts2")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BOSSES2):
        rng = random.Random(71)
        acc = Acc("b4v" + tag)
        dais4(acc, rng)
        fn(acc, rng)
        hero(acc, -3.9, -3.4)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B4V{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B4V{tag}_{col}", me)
            ob.location.x = i * STEP
            scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B4C_World") or bpy.data.worlds.new("B4C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.42, 0.5, 0.62, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (0.95, 0.97, 1.0), (52, 0, -38)), ("rim", 3.8, (0.6, 0.85, 1.0), (68, 0, 145)),
                                      ("fill", 2.0, (0.8, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B4V_" + name, bpy.data.lights.new("B4V_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B4V_Cam", bpy.data.cameras.new("B4V_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run2():
    scn, cam = build2()
    scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
    for i, (tag, _) in enumerate(BOSSES2):
        off = {"C": V((-15.5, -8.0, 4.2))}.get(tag, V((-6.5, -16.5, 4.2)))
        aim(cam, V((i * STEP, 0.2 if tag == "C" else -0.3, 2.9 if tag == "C" else 3.1)), off, 46)
        scn.render.filepath = os.path.join(OUT4, f"Boss4v2_{tag}.png")
        bpy.ops.render.render(write_still=True)
    print("rendered boss4 concepts v2")


if not globals().get("B4V_HELPERS_ONLY"):
    run2()
