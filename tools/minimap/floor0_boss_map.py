"""
Painted minimap art for Floor 0 (Dawnhollow village) and the Floor 1 boss arena (World Tree).
Floor 0 is painted from data read out of the real game (terrain material raster floor0_raster.txt, building footprints, trees);
the boss arena is analytic (circle floor, trunk wall ring, tunnel, glow pattern).
North (+Z) is UP and screen RIGHT = -X, same as MinimapClient. col = (WX1 - x) * K, row = (WZ1 - z) * K.
Run: python tools/minimap/floor0_boss_map.py   -> Assets/Maps/Floor0/Floor0_map.png, Assets/Maps/Boss1/Boss1_map.png (+ .json)
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))


def gblur(a, sigma):
    if sigma <= 0: return a
    r = int(sigma * 3) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2).astype(np.float32); k /= k.sum()
    for ax in (0, 1):
        pad = [(0, 0)] * a.ndim; pad[ax] = (r, r)
        b = np.pad(a, pad, mode="edge")
        a = sum(k[i] * np.take(b, range(i, i + a.shape[ax]), axis=ax) for i in range(len(k)))
    return a.astype(np.float32)


def noise(W, H, scale, amp, seed):
    r = np.random.default_rng(seed)
    n = r.random((H // scale + 2, W // scale + 2)).astype(np.float32)
    im = Image.fromarray(n, mode="F").resize((W, H), Image.BICUBIC)
    return (np.asarray(im) - 0.5) * amp


class Canvas:
    def __init__(self, WX0, WX1, WZ0, WZ1, K, SS=2):
        self.WX0, self.WX1, self.WZ0, self.WZ1, self.K0, self.SS = WX0, WX1, WZ0, WZ1, K, SS
        self.K = K * SS
        self.W, self.H = int((WX1 - WX0) * self.K), int((WZ1 - WZ0) * self.K)

    def px(self, x, z):
        return ((self.WX1 - x) * self.K, (self.WZ1 - z) * self.K)

    def layer(self):
        return Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))

    def coords(self):
        xs = np.linspace(self.WX1, self.WX0, self.W)[None, :]
        zs = np.linspace(self.WZ1, self.WZ0, self.H)[:, None]
        return xs, zs

    def rect(self, dr, x, z, sx, sz, yaw_deg, fill, outline=None, ow=1.4):
        t = math.radians(yaw_deg)
        ax, az = math.cos(t), -math.sin(t)       # local X axis in world (x, z)
        bx, bz = math.sin(t), math.cos(t)        # local Z axis
        pts = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            wx = x + a * sx / 2 * ax + b * sz / 2 * bx
            wz = z + a * sx / 2 * az + b * sz / 2 * bz
            pts.append(self.px(wx, wz))
        dr.polygon(pts, fill=fill, outline=outline, width=int(ow * self.SS) if outline else 0)
        return pts

    def disc(self, dr, x, z, r, fill, outline=None, ow=1.2):
        cx, cy = self.px(x, z); rr = r * self.K
        dr.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=fill, outline=outline, width=int(ow * self.SS) if outline else 0)

    def blob(self, dr, x, z, r, fill, outline, seed, lobes=7):
        rg = random.Random(seed); cx, cy = self.px(x, z); pts = []
        for k in range(lobes * 4):
            a = math.tau * k / (lobes * 4)
            rr = r * self.K * (0.86 + 0.14 * math.sin(a * lobes + seed) + rg.uniform(-0.03, 0.03))
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        dr.polygon(pts, fill=fill, outline=outline)

    def finish(self, base, path):
        arr = np.asarray(base.convert("RGB"), np.float32)
        arr = (arr - 128) * 1.06 + 128
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        out = out.resize((int((self.WX1 - self.WX0) * self.K0), int((self.WZ1 - self.WZ0) * self.K0)), Image.LANCZOS)
        out.save(path)
        return out


def tree(cv, SH, BODY, x, z, r, c1, c2, c3, seed):
    sd, bd = ImageDraw.Draw(SH), ImageDraw.Draw(BODY)
    sx, sy = cv.px(x, z)
    sd.ellipse((sx - r * cv.K * 0.9 + 0.7 * cv.K, sy - r * cv.K * 0.7 + 1.1 * cv.K, sx + r * cv.K + 0.7 * cv.K, sy + r * cv.K * 0.9 + 1.1 * cv.K), fill=(10, 24, 12, 120))
    cv.blob(bd, x, z, r, c1, (22, 40, 22, 255), seed)
    cv.blob(bd, x + r * 0.15, z + r * 0.12, r * 0.78, c2, None, seed + 1)
    cv.blob(bd, x + r * 0.28, z + r * 0.24, r * 0.46, c3, None, seed + 2, 5)


# =====================================================================================================  FLOOR 0
def floor0():
    OUT = os.path.join(REPO, "Assets", "Maps", "Floor0"); os.makedirs(OUT, exist_ok=True)
    rows = [l.rstrip("\n") for l in open(os.path.join(HERE, "floor0_raster.txt"), encoding="utf-8") if l.strip()]
    rows = [(r + "." * 85)[:85] for r in rows]
    while len(rows) < 77: rows.append(rows[-1])
    cv = Canvas(-85, 85, -105, 49, 3.0)       # raster cells are 2 studs, centres x = 84 - 2j, z = 48 - 2i
    PAL = {"G": (124, 174, 90), "L": (88, 144, 76), "D": (186, 158, 110), "M": (104, 84, 64), "S": (222, 204, 150),
           "K": (128, 130, 136), "C": (186, 172, 148), "W": (84, 150, 212), "O": (120, 130, 110)}
    classes = {k: np.zeros((len(rows), 85), np.float32) for k in PAL}
    solid = np.zeros((len(rows), 85), np.float32)
    for i, row in enumerate(rows):
        for j, ch in enumerate(row):
            if ch in classes: classes[ch][i, j] = 1; solid[i, j] = 1

    def up(a, sigma):
        im = Image.fromarray(a, mode="F").resize((cv.W, cv.H), Image.BICUBIC)
        return gblur(np.asarray(im, np.float32), sigma)
    w = {k: up(v, 2.4 * cv.SS) for k, v in classes.items()}
    tot = sum(w.values()) + 1e-6
    img = np.zeros((cv.H, cv.W, 3), np.float32)
    for k, c in PAL.items(): img += (w[k] / tot)[..., None] * np.array(c, np.float32)
    img *= (1 + noise(cv.W, cv.H, 36, 0.09, 1) + noise(cv.W, cv.H, 12, 0.06, 2) + noise(cv.W, cv.H, 4, 0.03, 3))[..., None]
    # cobblestone texture: little stones on the C cells
    cob = (w["C"] / tot)
    rg = np.random.default_rng(9)
    st = (rg.random((cv.H // 6 + 1, cv.W // 6 + 1)) - 0.5).astype(np.float32)
    st = np.asarray(Image.fromarray(st, mode="F").resize((cv.W, cv.H), Image.NEAREST), np.float32)
    img *= (1 + cob * st * 0.16)[..., None]
    # beyond the island: abyss (soft edge) + cliff rim
    inside = gblur(up(solid, 0.0), 1.6 * cv.SS)
    abyss = np.array((56, 66, 90), np.float32) * (1 + noise(cv.W, cv.H, 30, 0.2, 5))[..., None]
    img = img * inside[..., None] + abyss * (1 - inside[..., None])
    edge = np.clip(1 - np.abs(inside - 0.5) * 2.2, 0, 1)
    img *= (1 - 0.45 * edge)[..., None]
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # fence line (x +-78.6, z -98.6 .. 43.5, gate gap in the north centre) + corner posts
    fl = cv.layer(); d = ImageDraw.Draw(fl)
    fen = [(78.6, 43.5), (78.6, -98.6), (-78.6, -98.6), (-78.6, 43.5), (-12, 43.5)]
    d.line([cv.px(*p) for p in fen], fill=(96, 66, 40, 255), width=int(1.2 * cv.K), joint="curve")
    d.line([cv.px(*p) for p in [(12, 43.5), (78.6, 43.5)]], fill=(96, 66, 40, 255), width=int(1.2 * cv.K))
    base = Image.alpha_composite(base, fl.filter(ImageFilter.GaussianBlur(0.5 * cv.SS)))

    # water highlights
    wl = cv.layer(); wd = ImageDraw.Draw(wl)
    wm = (w["W"] / tot) > 0.5
    ys, xs = np.nonzero(wm[::int(6 * cv.SS), ::int(6 * cv.SS)])
    rg2 = random.Random(3)
    for y, x in zip(ys, xs):
        if rg2.random() < 0.10:
            X, Y = x * 6 * cv.SS, y * 6 * cv.SS
            wd.line((X, Y, X + rg2.randint(10, 22) * cv.SS, Y), fill=(200, 232, 250, 150), width=2 * cv.SS)
    base = Image.alpha_composite(base, wl)

    SH, BODY = cv.layer(), cv.layer()
    sd, bd = ImageDraw.Draw(SH), ImageDraw.Draw(BODY)
    ink = (52, 40, 32, 255)
    B = [["WarpPedestal", -17.1, 28.5, 12.1, 12.1, 0], ["HouseC", 61.4, -30.9, 16.8, 14.2, 101.3], ["HouseB", -50.5, 27.8, 16.8, 17.6, -24.2],
         ["Shrine", -61.3, -31.7, 19.2, 20.8, -109.3], ["Fountain", 0, 0, 23.6, 23.6, 0], ["Inn", 45.3, 4, 28, 34.7, 90],
         ["NoticeBoard", 14, 28, 7.9, 5.6, 53.1], ["HouseA", 36, 31.9, 14.3, 16.2, 0], ["Gate", 0, 42.2, 21.4, 9, 0],
         ["Blacksmith", -51.9, -1.4, 26.2, 19.4, -90], ["Tailor", -29.3, -34.4, 19.8, 19.9, -135], ["Shop", 29.4, -33.4, 22.6, 18.7, 135],
         ["Stall1", 23.8, -13.9, 10.2, 5.1, 120.5], ["Props2", 44.2, -44, 4.5, 4.2, -45], ["Props1", -39.9, 11.9, 3.8, 4.5, 0],
         ["Footbridge", 5, -73, 16.5, 5.4, 90]]
    # a tree list (round / pine / blossom) + rocks, read from the game
    N = [["TreePine", -71.2, -83.8, 4.3], ["TreeRound", -70.7, -1.1, 5.5], ["TreeBlossom", 23.5, -54.3, 6.5], ["TreeRound", 61.7, -97.4, 6.1],
         ["TreePine", -61.1, -93.8, 5.2], ["TreeRound", 73.2, 9.2, 6.8], ["TreePine", -63.6, 17.6, 4.9], ["TreeRound", -9.4, -86.4, 6.7],
         ["TreePine", -68, 8.7, 5.2], ["TreeRound", -27.5, -83.5, 7.7], ["TreePine", -7.1, -48.5, 4.2], ["TreeRound", 61.9, 23.2, 6.1],
         ["TreeRound", 69, -10.8, 7.6], ["TreeRound", 72.8, 33.2, 6.4], ["TreeRound", 63.5, -81.1, 7.2], ["TreeBlossom", 38.1, -46, 5.4],
         ["TreeRound", -69.7, 25.9, 6], ["TreeBlossom", 54, -15.2, 6.3], ["TreeBlossom", 71.1, -0.3, 5], ["TreePine", -16.8, -41.6, 4.4],
         ["TreeRound", 68.6, -46.3, 7.3], ["TreeRound", -35.6, -17, 7.8], ["TreeRound", 17.6, -43.5, 7.3], ["TreeBlossom", -7.3, -37.6, 5.4],
         ["TreePine", -72.4, -13.3, 4.4], ["TreePine", -69.1, 36.6, 5.8], ["TreeRound", 66.8, -92.6, 7.3], ["TreeRound", 61.7, -76, 7.2],
         ["TreeRound", 51.8, 30.3, 6.8], ["TreePine", 13.6, -52.2, 4.6], ["TreePine", -33.6, -48.1, 5.4], ["TreeBlossom", -73.7, -18.8, 6.8],
         ["TreePine", 70.6, 18.6, 4.3], ["TreeRound", 57.4, -75.1, 7.8], ["TreeRound", -45, -73.9, 5.7], ["TreeRound", 49.9, -32.2, 5.8],
         ["TreePine", -74.5, 16.2, 5.3], ["TreeRound", -53.1, -83, 6.3], ["TreeBlossom", 23.6, 38.1, 5.1], ["TreePine", -31, 11.7, 4.2],
         ["TreeRound", -15.3, -29.3, 7.3], ["TreeRound", -20.8, -50.6, 5.6], ["TreeRound", 62.9, 39.4, 7.3], ["TreePine", -35.7, -92, 5.8],
         ["TreePine", -33.8, 29.6, 4.2], ["TreeRound", 58.2, -45.8, 6.5], ["TreePine", -60.6, -68.3, 5], ["TreeBlossom", 70.5, -94, 6],
         ["RockB", -33.5, -50.1, 4.3], ["RockB", -73.7, -48.2, 3.9], ["RockB", -0.8, -83.5, 3.9], ["RockB", 65.5, -54.7, 4.5],
         ["RockA", -57.9, -86.6, 1.8], ["RockA", 43, -69.1, 1.7], ["RockA", -10.4, -83, 2.3], ["RockA", 66, 12.2, 2.2], ["RockA", 70.7, -84.3, 2.5],
         ["RockA", -21.4, -55.4, 2.2], ["RockA", 15.2, -61.3, 1.8], ["RockA", -67.7, 19.5, 1.5], ["RockA", 62.2, -74.9, 1.7]]
    G = {"TreeRound": ((52, 110, 56, 255), (74, 138, 70, 255), (108, 168, 86, 255)), "TreePine": ((34, 84, 56, 255), (48, 106, 66, 255), (74, 134, 82, 255)),
         "TreeBlossom": ((206, 120, 150, 255), (232, 154, 178, 255), (250, 196, 212, 255))}
    # ---- buildings
    ROOF = {"Inn": (170, 84, 64), "Shop": (66, 118, 160), "Tailor": (140, 86, 150), "Blacksmith": (96, 98, 108), "Shrine": (196, 188, 170),
            "HouseA": (176, 96, 68), "HouseB": (96, 140, 104), "HouseC": (190, 150, 80), "Gate": (150, 146, 140), "WarpPedestal": (150, 146, 140),
            "NoticeBoard": (150, 108, 66), "Stall1": (210, 170, 70), "Props1": (130, 100, 70), "Props2": (130, 100, 70), "Footbridge": (150, 108, 66)}
    for n, x, z, sx, sz, yaw in B:
        if n == "Fountain": continue
        cv.rect(sd, x + 1.4, z - 1.8, sx, sz, yaw, (14, 16, 20, 110))
    for n, x, z, sx, sz, yaw in B:
        if n == "Fountain":
            cv.disc(bd, x, z, 11.8, (150, 144, 134, 255), ink, 1.6)
            cv.disc(bd, x, z, 9.6, (96, 168, 224, 255), (60, 100, 150, 255), 1.0)
            cv.disc(bd, x, z, 5.4, (118, 190, 236, 255))
            cv.disc(bd, x, z, 2.2, (196, 190, 178, 255), ink, 1.0)
            continue
        if n == "WarpPedestal":
            cv.disc(bd, x, z, 5.8, (130, 126, 120, 255), ink, 1.4); cv.disc(bd, x, z, 4.2, (60, 200, 235, 255), (20, 100, 130, 255), 1.0)
            cv.disc(bd, x, z, 2.2, (200, 250, 255, 255)); continue
        c = ROOF.get(n, (150, 140, 130))
        if n in ("Props1", "Props2", "Stall1", "NoticeBoard", "Footbridge"):
            cv.rect(bd, x, z, sx, sz, yaw, c + (255,), ink, 1.0)
            continue
        cv.rect(bd, x, z, sx, sz, yaw, c + (255,), ink, 1.6)
        cv.rect(bd, x, z, sx * 0.86, sz * 0.86, yaw, tuple(int(v * 1.12) for v in c) + (255,))
        # roof ridge + dark half (light from the top-left) so each building reads as a roof
        cv.rect(bd, x, z, sx * 0.1, sz * 0.9, yaw, tuple(int(v * 0.7) for v in c) + (255,))
    for k, (n, x, z, r) in enumerate(N):
        if n.startswith("Tree"):
            tree(cv, SH, BODY, x, z, r * 0.78, *G[n], k * 3)
        else:
            cv.disc(bd, x, z, r * 0.9, (128, 128, 134, 255), (36, 36, 40, 255), 1.0); cv.disc(bd, x - r * 0.2, z + r * 0.2, r * 0.45, (170, 170, 176, 255))
    # training yard: hay + target
    for n, x, z in [["HayBale", 55, -90], ["HayPile", 56, -95.5], ["ArcheryTarget", 56, -84.5], ["Cart", 10.5, -95.5], ["HayPile", 24, -96.5], ["HayBale", 40, -96.4]]:
        if n.startswith("Hay"): cv.disc(bd, x, z, 2.2, (226, 196, 96, 255), (110, 84, 36, 255), 0.9)
        elif n == "ArcheryTarget":
            cv.disc(bd, x, z, 2.6, (230, 230, 226, 255), ink, 0.9); cv.disc(bd, x, z, 1.6, (210, 60, 52, 255)); cv.disc(bd, x, z, 0.6, (240, 240, 236, 255))
        else: cv.rect(bd, x, z, 5, 3, 0, (140, 100, 62, 255), ink, 0.9)
    base = Image.alpha_composite(base, SH.filter(ImageFilter.GaussianBlur(1.2 * cv.SS)))
    base = Image.alpha_composite(base, BODY)
    out = cv.finish(base, os.path.join(OUT, "Floor0_map.png"))
    json.dump({"WX0": cv.WX0, "WX1": cv.WX1, "WZ0": cv.WZ0, "WZ1": cv.WZ1, "K": cv.K0, "w": out.width, "h": out.height}, open(os.path.join(OUT, "Floor0_map.json"), "w"))
    print("Floor0", out.size)


# =====================================================================================================  BOSS ARENA
def boss():
    OUT = os.path.join(REPO, "Assets", "Maps", "Boss1"); os.makedirs(OUT, exist_ok=True)
    CX, CZ = 0.0, 710.0
    cv = Canvas(-150, 150, 560, 860, 2.5)
    xs, zs = cv.coords()
    dx, dz = xs - CX, zs - CZ
    r = np.sqrt(dx * dx + dz * dz).astype(np.float32)
    ang = np.arctan2(dz, dx)
    # outer ground (mossy dark green) with soft edge to the abyss
    img = np.zeros((cv.H, cv.W, 3), np.float32)
    ground = np.array((66, 104, 58), np.float32) * (1 + noise(cv.W, cv.H, 30, 0.14, 1) + noise(cv.W, cv.H, 9, 0.08, 2))[..., None]
    img[:] = ground
    abyss = np.array((46, 54, 76), np.float32) * (1 + noise(cv.W, cv.H, 26, 0.2, 3))[..., None]
    gmask = np.clip((145.4 - r) / 1.6, 0, 1)
    # corridors (bridges) in/out keep the ground visible there
    cor = ((np.abs(dx) < 8.5) & ((zs < CZ - 60) | (zs > CZ + 60))).astype(np.float32)
    gm = np.maximum(gmask, cor)
    img = img * gm[..., None] + abyss * (1 - gm[..., None])
    rim = np.clip(1 - np.abs(r - 145) / 5.0, 0, 1) * (1 - cor)
    img *= (1 - 0.35 * rim)[..., None]
    # bridge decks (stone) south + north
    deck = (cor > 0) & (r > 70)
    stone = np.array((176, 168, 152), np.float32) * (1 + noise(cv.W, cv.H, 5, 0.12, 4))[..., None]
    edge = np.clip(1 - (8.5 - np.abs(dx)) / 1.4, 0, 1)
    img = np.where(deck[..., None], stone * (1 - 0.3 * edge[..., None]), img)
    # arena floor (brown) r < 70.5 with grain
    floor = np.clip((70.6 - r) / 1.2, 0, 1)
    brown = np.array((112, 80, 54), np.float32) * (1 + noise(cv.W, cv.H, 18, 0.12, 5) + noise(cv.W, cv.H, 5, 0.06, 6))[..., None]
    img = img * (1 - floor[..., None]) + brown * floor[..., None]
    # trunk wall ring (bark), r 70.5 .. 100 with radial grain + dark inner edge
    ring = np.clip((r - 70.4) / 1.0, 0, 1) * np.clip((101 - r) / 2.0, 0, 1)
    grain = 0.5 + 0.5 * np.sin(ang * 90 + noise(cv.W, cv.H, 40, 6, 7))
    bark = (np.array((78, 54, 38), np.float32) * (0.82 + 0.3 * grain)[..., None]) * (1 + noise(cv.W, cv.H, 6, 0.1, 8))[..., None]
    shade = np.clip((r - 70.5) / 30.0, 0, 1)
    bark = bark * (0.7 + 0.5 * shade)[..., None]
    img = img * (1 - ring[..., None]) + bark * ring[..., None]
    # tunnel mouth (south door) = dark arch in the wall + the north exit
    for sgn in (-1, 1):
        zc = CZ + sgn * 70.5
        mouth = ((np.abs(dx) < 9.5) & (np.abs(zs - zc) < 13)).astype(np.float32)
        mouth = gblur(mouth, 1.2 * cv.SS)
        img = img * (1 - 0.0 * mouth[..., None])
    # corridor floor continues through the wall as lit stone
    thr = ((np.abs(dx) < 7.5) & (np.abs(dz) > 56) & (np.abs(dz) < 101)).astype(np.float32)
    thr = gblur(thr, 0.8 * cv.SS)
    img = img * (1 - thr[..., None]) + np.array((150, 126, 100), np.float32) * (1 + noise(cv.W, cv.H, 5, 0.10, 9))[..., None] * thr[..., None]
    # glowing green pattern on the floor (flat, round = the boss's sigil)
    glow = np.zeros_like(r)
    for R0, wd in ((16, 1.2), (34, 1.0), (52, 1.4), (64, 0.9)):
        glow = np.maximum(glow, np.clip(1 - np.abs(r - R0) / wd, 0, 1))
    for k in range(8):
        a = k * math.tau / 8 + 0.1
        # distance from the radial line at angle a
        d_line = np.abs(-dx * math.sin(a) + dz * math.cos(a))
        along = dx * math.cos(a) + dz * math.sin(a)
        glow = np.maximum(glow, np.clip(1 - d_line / 0.9, 0, 1) * ((along > 18) & (along < 33)) * 1.0)
        glow = np.maximum(glow, np.clip(1 - d_line / 0.9, 0, 1) * ((along > 36) & (along < 51)))
    glow = np.maximum(glow, np.clip((7.5 - r) / 1.2, 0, 1))
    glow = glow * (r < 69)
    glg = gblur(glow.astype(np.float32), 1.4 * cv.SS)
    img = img + (glg[..., None] * np.array((60, 200, 110), np.float32)) * 0.9
    img = img + (glow[..., None] * np.array((120, 255, 170), np.float32)) * 0.45
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    # fence ring
    fl = cv.layer(); d = ImageDraw.Draw(fl)
    for a0 in np.arange(0, math.tau, math.tau / 360):
        pass
    pts = []
    segs = 360
    for k in range(segs + 1):
        a = k * math.tau / segs
        # skip door gaps (south / north +-0.14 rad)
        if abs(math.sin(a - math.pi / 2)) < 0.0 and False: continue
        pts.append((a, cv.px(CX + 144.2 * math.cos(a), CZ + 144.2 * math.sin(a))))
    run = []
    for a, p in pts:
        gap = min(abs(((a - math.pi / 2 + math.pi) % math.tau) - math.pi), abs(((a + math.pi / 2 + math.pi) % math.tau) - math.pi)) < 0.14
        if gap:
            if len(run) > 1: d.line(run, fill=(92, 62, 38, 255), width=int(1.1 * cv.K), joint="curve")
            run = []
        else: run.append(p)
    if len(run) > 1: d.line(run, fill=(92, 62, 38, 255), width=int(1.1 * cv.K), joint="curve")
    base = Image.alpha_composite(base, fl)
    # leafy canopy hints around the trunk (soft dark-green blobs on the wall ring) for depth
    SH, BODY = cv.layer(), cv.layer()
    bd = ImageDraw.Draw(BODY); rg = random.Random(21)
    for k in range(46):
        a = rg.uniform(0, math.tau); rr = rg.uniform(78, 98)
        if abs(math.cos(a)) < 0.2 and True: continue    # keep the tunnel mouths free (south / north)
        cv.blob(bd, CX + rr * math.cos(a), CZ + rr * math.sin(a), rg.uniform(3, 6.5), (44, 96, 52, 255), (22, 52, 30, 255), k)
        cv.blob(bd, CX + rr * math.cos(a) + 0.8, CZ + rr * math.sin(a) + 0.8, rg.uniform(1.5, 3.2), (90, 160, 84, 255), None, k + 99, 5)
    base = Image.alpha_composite(base, BODY)
    out = cv.finish(base, os.path.join(OUT, "Boss1_map.png"))
    json.dump({"WX0": cv.WX0, "WX1": cv.WX1, "WZ0": cv.WZ0, "WZ1": cv.WZ1, "K": cv.K0, "w": out.width, "h": out.height}, open(os.path.join(OUT, "Boss1_map.json"), "w"))
    print("Boss1", out.size)


if __name__ == "__main__":
    floor0()
    boss()
