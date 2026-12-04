"""
Floor 1 (Verdant Glade) painted minimap art (user 2026-12-04: "take it from above and turn it into art").
Paints a stylised top-down map from the SAME data the game terrain was built from (Assets/Blender/Floor1/floor1_layout.json +
the analytic height / material / path / stream functions of floor1_layout.py).  North (= +Z, the way up the spire) is UP and
screen RIGHT = -X, the same orientation as the 3D view at camera yaw 0 and as MinimapClient.
Output: Assets/Maps/Floor1/Floor1_map_full.png (preview) + Floor1_map_N.png / Floor1_map_S.png (two <=1024 wide tiles for Roblox).
Run:  python tools/minimap/floor1_map.py
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(REPO, "Assets", "Maps", "Floor1")
os.makedirs(OUT, exist_ok=True)
LAYOUT = json.load(open(os.path.join(REPO, "Assets", "Blender", "Floor1", "floor1_layout.json")))

# world window (studs) and scale
WX0, WX1, WZ0, WZ1 = -170.0, 170.0, 70.0, 540.0
SS = 2                 # supersample factor
K_OUT = 3.0            # final px per stud
K = K_OUT * SS
W, H = int((WX1 - WX0) * K), int((WZ1 - WZ0) * K)
X0, X1, Z0, Z1 = -156, 156, 85, 525
CAMP = (0, 305, 25.6)
rng = random.Random(5)


def px(x, z):          # world -> image pixel (north up, screen right = -X)
    return ((WX1 - x) * K, (WZ1 - z) * K)


# ---------------------------------------------------------------- analytic terrain (copied from floor1_layout.py)
MAIN = [(0, 85), (2, 140), (6, 175), (0, 220), (-4, 260), (0, 305), (5, 350), (0, 400), (-6, 450), (0, 525)]
BRANCHES = [
    [(0, 333), (40, 326), (80, 296), (115, 270)], [(0, 277), (-40, 284), (-80, 300), (-115, 320)],
    [(2, 140), (-45, 125), (-95, 130)], [(6, 175), (55, 185), (100, 170)],
    [(0, 440), (-60, 465), (-110, 480)], [(0, 440), (60, 470), (105, 490)],
]
STREAM_W = 9


def stream_z(x):
    return 155 + 11 * math.sin(x / 27.0) + 5 * math.sin(x / 11.0 + 1.3)


def dist_seg(px_, pz, a, b):
    vx, vz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px_ - a[0]) * vx + (pz - a[1]) * vz) / (vx * vx + vz * vz)))
    return math.hypot(px_ - a[0] - vx * t, pz - a[1] - vz * t)


def dist_poly(px_, pz, pts):
    return min(dist_seg(px_, pz, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def path_dist(x, z):
    d = dist_poly(x, z, MAIN) - 5
    for b in BRANCHES:
        d = min(d, dist_poly(x, z, b) - 3.5)
    return d


def zone(x, z):
    if z < 195: return "meadow"
    if z >= 400: return "ruins"
    return "moss" if x > 0 else "hollow"


def smooth(e0, e1, v):
    t = max(0.0, min(1.0, (v - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def gauss(x, z, cx, cz, r, h):
    return h * math.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (r * r))


def height(x, z):
    h = 1.6 * math.sin(x / 23.0) * math.cos(z / 31.0) + 1.1 * math.sin((x + z) / 41.0)
    h += gauss(x, z, 75, 245, 30, 5) + gauss(x, z, 115, 335, 28, 6) + gauss(x, z, 45, 370, 22, 3.5)
    h += gauss(x, z, -80, 300, 55, -7.5)
    h += 3.5 * smooth(385, 420, z) + gauss(x, z, -65, 480, 26, 4.5) + gauss(x, z, 75, 470, 24, 4)
    h += gauss(x, z, -90, 110, 30, 2.2) + gauss(x, z, 95, 120, 28, 2.6)
    edge = min(x - X0, X1 - x)
    h += 4 * (1 - smooth(0, 14, edge))
    return h


def patch(x, z, sx, sz, ph):
    return math.sin(x / sx + ph) * math.cos(z / sz - ph * 0.7) * 0.6 + math.sin((x - z) / (sx * 1.7) + ph * 2) * 0.4


def material(x, z, h):
    zn = zone(x, z)
    if zn == "moss":
        return "Grass" if patch(x, z, 13, 15, 2.2) > 0.5 else "LeafyGrass"
    if zn == "hollow":
        return "Mud" if h + patch(x, z, 7, 8, 0.6) * 1.5 < -6.3 else ("Ground" if patch(x, z, 9, 11, 0.3) > 0.55 else "LeafyGrass")
    if zn == "ruins":
        return "Slate" if patch(x, z, 8, 10, 1.7) > 0.62 else ("LeafyGrass" if patch(x, z, 14, 12, 0.9) > 0.4 else "Grass")
    return "Grass"


PAL = {  # painterly, warm, slightly desaturated
    "Grass": (122, 172, 88), "LeafyGrass": (86, 142, 74), "Ground": (178, 150, 104),
    "Mud": (104, 84, 64), "Slate": (128, 130, 136),
}
ZONE_TINT = {"meadow": (1.04, 1.04, 0.98), "moss": (0.98, 1.0, 0.9), "hollow": (0.82, 0.92, 1.0), "ruins": (0.98, 0.98, 1.02)}

# ---------------------------------------------------------------- coarse grid (1 stud) -> upsample
GS = 1.0
gx = np.arange(WX0, WX1 + GS, GS); gz = np.arange(WZ0, WZ1 + GS, GS)
Hg = np.zeros((len(gz), len(gx)), np.float32)
mats = {m: np.zeros_like(Hg) for m in PAL}
tint = np.ones((len(gz), len(gx), 3), np.float32)
print("sampling terrain grid", Hg.shape)
for j, z in enumerate(gz):
    for i, x in enumerate(gx):
        h = height(x, z)
        Hg[j, i] = h
        mats[material(x, z, h)][j, i] = 1.0
        tint[j, i] = ZONE_TINT[zone(x, z)]


def gblur(a, sigma):
    r = int(sigma * 3) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2).astype(np.float32); k /= k.sum()
    for ax in (0, 1):
        pad = [(0, 0), (0, 0)]; pad[ax] = (r, r)
        b = np.pad(a, pad, mode="edge")
        a = sum(k[i] * np.take(b, range(i, i + a.shape[ax]), axis=ax) for i in range(len(k)))
    return a.astype(np.float32)


def up(a, sigma=0.0):
    """grid (z ascending, x ascending) -> image array (north up, east = -X)"""
    im = Image.fromarray(a.astype(np.float32), mode="F")
    im = im.transpose(Image.FLIP_TOP_BOTTOM).transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((W, H), Image.BICUBIC)
    a = np.asarray(im, np.float32)
    if sigma:
        a = gblur(a, sigma)
    return a


print("blending ground")
w = {m: up(mats[m], 3.2 * SS) for m in PAL}
tot = sum(w.values()) + 1e-6
img = np.zeros((H, W, 3), np.float32)
for m, c in PAL.items():
    img += (w[m] / tot)[..., None] * np.array(c, np.float32)
tn = np.stack([up(tint[..., k], 6 * SS) for k in range(3)], axis=-1)
img *= tn

# fine painterly noise (two octaves)
def noise(scale, amp, seed):
    r = np.random.default_rng(seed)
    n = r.random((H // scale + 2, W // scale + 2)).astype(np.float32)
    im = Image.fromarray(n, mode="F").resize((W, H), Image.BICUBIC)
    return (np.asarray(im) - 0.5) * amp
nz = noise(40, 0.10, 1) + noise(14, 0.06, 2) + noise(5, 0.03, 3)
img *= (1 + nz)[..., None]

# hillshade (light from top-left, lifts hills / darkens slopes away from the light)
Hu = up(Hg, 2.0 * SS)
gy, gxx = np.gradient(Hu)
shade = 1 + np.clip((-gxx * 0.6 + -gy * 0.6) * 9.0, -0.22, 0.22)
img *= shade[..., None]

# outside the walkable floor: cliff rock
xs = np.linspace(WX1, WX0, W)[None, :]
zs = np.linspace(WZ1, WZ0, H)[:, None]
dx_in = np.minimum(xs - X0, X1 - xs)
dz_in = np.minimum(zs - Z0, Z1 - zs)
d_in = np.minimum(dx_in, dz_in).astype(np.float32)           # > 0 inside the floor
cliff = np.clip(0.5 - d_in / 3.0, 0, 1)                      # soft edge, 1 outside
rock = np.array((74, 68, 66), np.float32) * (1 + noise(18, 0.22, 4))[..., None]
img = img * (1 - cliff[..., None]) + rock * cliff[..., None]
# inner cliff shadow (gives the walls some depth) + dark rim line
rim = np.clip(1 - d_in / 10.0, 0, 1) * (1 - cliff)
img *= (1 - 0.30 * rim)[..., None]
line = np.clip(1 - np.abs(d_in) / 0.9, 0, 1)
img = img * (1 - 0.65 * line[..., None]) + np.array((22, 20, 22), np.float32) * 0.65 * line[..., None]

base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

# ---------------------------------------------------------------- vector layer helpers
def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def poly_px(pts):
    return [px(x, z) for x, z in pts]


def thick_line(d, pts, wstud, fill):
    p = poly_px(pts)
    wp = max(1, int(wstud * K))
    d.line(p, fill=fill, width=wp, joint="curve")
    r = wp / 2
    for (x, y) in p:
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def smooth_pts(pts, n=8):  # Catmull-Rom-ish smoothing of a polyline
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            f = lambda a, b, c, e: 0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (-a + 3 * b - 3 * c + e) * t ** 3)
            out.append((f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])))
    out.append(pts[-1])
    return out


# ---------------------------------------------------------------- paths
ink = (58, 44, 30, 255)
pl = layer(); d = ImageDraw.Draw(pl)
routes = [(smooth_pts(MAIN), 10.0)] + [(smooth_pts(b), 7.0) for b in BRANCHES]
for pts, wd in routes:
    thick_line(d, pts, wd + 1.6, (92, 70, 44, 255))      # dark edge
for pts, wd in routes:
    thick_line(d, pts, wd, (214, 190, 140, 255))         # sand
for pts, wd in routes:
    thick_line(d, pts, wd * 0.45, (230, 210, 165, 255))  # worn centre
# ruins path = cobblestone tone
cob = layer(); dc = ImageDraw.Draw(cob)
ruins_main = [(x, z) for (x, z) in smooth_pts(MAIN) if z >= 400]
thick_line(dc, ruins_main, 10.0, (176, 168, 156, 255))
for b in BRANCHES[4:]:
    thick_line(dc, smooth_pts(b), 7.0, (176, 168, 156, 255))
pl = Image.alpha_composite(pl, cob)
pl_a = pl.filter(ImageFilter.GaussianBlur(0.8 * SS))
base = Image.alpha_composite(base, pl_a)

# camp clearing
cl = layer(); d = ImageDraw.Draw(cl)
cx, cy = px(CAMP[0], CAMP[1]); cr = CAMP[2] * K
d.ellipse((cx - cr - 5, cy - cr - 5, cx + cr + 5, cy + cr + 5), fill=(92, 70, 44, 255))
d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=(206, 182, 132, 255))
d.ellipse((cx - cr * 0.7, cy - cr * 0.7, cx + cr * 0.7, cy + cr * 0.7), outline=(150, 120, 80, 255), width=int(0.7 * K))
d.ellipse((cx - 3.2 * K, cy - 3.2 * K, cx + 3.2 * K, cy + 3.2 * K), fill=(70, 56, 48, 255))
d.ellipse((cx - 1.8 * K, cy - 1.8 * K, cx + 1.8 * K, cy + 1.8 * K), fill=(255, 150, 50, 255))
d.ellipse((cx - 0.9 * K, cy - 0.9 * K, cx + 0.9 * K, cy + 0.9 * K), fill=(255, 230, 130, 255))
base = Image.alpha_composite(base, cl.filter(ImageFilter.GaussianBlur(0.6 * SS)))

# ---------------------------------------------------------------- stream
sp = [tuple(p) for p in LAYOUT["stream"]["points"]]
sl = layer(); d = ImageDraw.Draw(sl)
spp = smooth_pts(sp)
thick_line(d, spp, STREAM_W + 2.6, (46, 92, 140, 255))
thick_line(d, spp, STREAM_W, (84, 150, 212, 255))
thick_line(d, spp, STREAM_W * 0.55, (118, 184, 232, 255))
thick_line(d, spp, STREAM_W * 0.18, (190, 228, 248, 255))
base = Image.alpha_composite(base, sl.filter(ImageFilter.GaussianBlur(0.7 * SS)))

# ---------------------------------------------------------------- props (shadows first, then bodies bottom-to-top)
SH = layer(); BODY = layer()
sd = ImageDraw.Draw(SH); bd = ImageDraw.Draw(BODY)


def disc(dr, x, z, r, fill, outline=None, ow=1.2):
    cx, cy = px(x, z); rr = r * K
    dr.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=fill, outline=outline, width=int(ow * SS) if outline else 0)


def blob(dr, x, z, r, fill, outline, seed, lobes=7):
    r_ = random.Random(seed)
    cx, cy = px(x, z)
    pts = []
    for k in range(lobes * 4):
        a = math.tau * k / (lobes * 4)
        rr = r * K * (0.86 + 0.14 * math.sin(a * lobes + seed) + r_.uniform(-0.03, 0.03))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    dr.polygon(pts, fill=fill, outline=outline)
    return cx, cy


def tree(x, z, r, c1, c2, c3, seed):
    sx, sy = px(x, z)
    sd.ellipse((sx - r * K * 0.9 + 0.7 * K, sy - r * K * 0.7 + 1.1 * K, sx + r * K * 1.0 + 0.7 * K, sy + r * K * 0.9 + 1.1 * K), fill=(10, 24, 12, 120))
    blob(bd, x, z, r, c1, (22, 40, 22, 255), seed)
    blob(bd, x + r * 0.15, z + r * 0.12, r * 0.78, c2, None, seed + 1)
    blob(bd, x + r * 0.28, z + r * 0.24, r * 0.46, c3, None, seed + 2, 5)


def rock(x, z, r, c, hi, seed):
    r_ = random.Random(seed)
    cx, cy = px(x, z)
    sd.ellipse((cx - r * K + 0.5 * K, cy - r * K * 0.7 + 0.9 * K, cx + r * K + 0.5 * K, cy + r * K * 0.9 + 0.9 * K), fill=(20, 20, 24, 110))
    pts = []
    n = 7
    for k in range(n):
        a = math.tau * k / n + r_.uniform(-0.2, 0.2)
        rr = r * K * r_.uniform(0.75, 1.05)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    bd.polygon(pts, fill=c, outline=(36, 36, 40, 255))
    bd.polygon([(cx + (px_ - cx) * 0.55 - r * K * 0.12, cy + (py_ - cy) * 0.55 - r * K * 0.15) for px_, py_ in pts], fill=hi)


def rect(dr, x, z, w_, h_, yaw, fill, outline):
    a = -math.radians(yaw)
    cx, cy = px(x, z)
    pts = []
    for sx_, sz_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lx, ly = sx_ * w_ * K / 2, sz_ * h_ * K / 2
        pts.append((cx + lx * math.cos(a) - ly * math.sin(a), cy + lx * math.sin(a) + ly * math.cos(a)))
    dr.polygon(pts, fill=fill, outline=outline)


GREEN = {"oak": ((52, 110, 56, 255), (74, 138, 70, 255), (108, 168, 86, 255)),
         "meadow": ((70, 132, 66, 255), (98, 160, 80, 255), (134, 190, 98, 255)),
         "pine": ((34, 84, 56, 255), (48, 106, 66, 255), (74, 134, 82, 255)),
         "blossom": ((206, 120, 150, 255), (232, 154, 178, 255), (250, 196, 212, 255)),
         "twisted": ((66, 52, 72, 255), (90, 70, 96, 255), (122, 98, 128, 255))}
props = sorted(LAYOUT["props"], key=lambda p: -p["z"])
seed = 0
for p in props:
    n, x, z, s = p["p"], p["x"], p["z"], p.get("s", 1.0)
    seed += 1
    if n.startswith("TreeOak"): tree(x, z, 6.0 * s, *GREEN["oak"], seed)
    elif n.startswith("TreeMeadow"): tree(x, z, 5.0 * s, *GREEN["meadow"], seed)
    elif n.startswith("TreePine"): tree(x, z, 4.6 * s, *GREEN["pine"], seed)
    elif n == "TreeBlossom": tree(x, z, 5.4 * s, *GREEN["blossom"], seed)
    elif n == "TwistedTree": tree(x, z, 5.0 * s, *GREEN["twisted"], seed)
    elif n.startswith("Bush"): tree(x, z, 2.3 * s, (60, 118, 62, 255), (84, 148, 74, 255), (118, 178, 92, 255), seed)
    elif n == "Fern": disc(bd, x, z, 1.1 * s, (74, 150, 84, 255))
    elif n.startswith("Flowers"):
        col = {"FlowersPink": (240, 130, 170, 255), "FlowersYellow": (250, 214, 90, 255)}.get(n, (240, 240, 250, 255))
        for k in range(4):
            disc(bd, x + math.cos(k * 1.7) * 1.2, z + math.sin(k * 1.7) * 1.2, 0.55, col)
    elif n in ("RockS", "RockM", "RockL"): rock(x, z, {"RockS": 1.3, "RockM": 2.1, "RockL": 3.4}[n] * s, (128, 128, 134, 255), (170, 170, 176, 255), seed)
    elif n.startswith("MossRock"): rock(x, z, 2.2 * s, (116, 124, 112, 255), (120, 168, 92, 255), seed)
    elif n == "SporeRock": rock(x, z, 2.0 * s, (86, 90, 110, 255), (110, 210, 200, 255), seed)
    elif n.startswith("ShroomGiant"):
        r = {"ShroomGiantA": 4.2, "ShroomGiantB": 5.2, "ShroomGiantC": 3.4}[n] * s
        tree(x, z, r, (104, 70, 150, 255), (140, 100, 190, 255), (176, 140, 224, 255), seed)
        for k in range(3): disc(bd, x + math.cos(k * 2.1 + seed) * r * 0.45, z + math.sin(k * 2.1 + seed) * r * 0.45, r * 0.13, (236, 226, 250, 255))
    elif n == "ShroomCluster":
        for k in range(3): disc(bd, x + math.cos(k * 2.1) * 1.3, z + math.sin(k * 2.1) * 1.3, 1.0, (140, 100, 190, 255), (50, 30, 80, 255), 0.8)
    elif n == "SporePod": disc(bd, x, z, 1.1 * s, (120, 235, 220, 255), (40, 100, 110, 255), 0.8)
    elif n == "RuinPillar": rect(bd, x, z, 1.9 * s, 1.9 * s, p.get("yaw", 0), (186, 180, 168, 255), (60, 56, 52, 255))
    elif n == "RuinPillarBroken": rect(bd, x, z, 1.5 * s, 1.5 * s, p.get("yaw", 0), (160, 154, 144, 255), (60, 56, 52, 255))
    elif n == "RuinWall": rect(bd, x, z, 7.0 * s, 1.7 * s, p.get("yaw", 0), (176, 170, 158, 255), (60, 56, 52, 255))
    elif n == "RuinArch": rect(bd, x, z, 6.0 * s, 2.0 * s, p.get("yaw", 0), (190, 184, 170, 255), (60, 56, 52, 255))
    elif n == "RootArch": disc(bd, x, z, 3.2 * s, (0, 0, 0, 0), (110, 78, 50, 255), 2.4)
    elif n in ("Stump", "LogFallen", "MossLog"): rect(bd, x, z, 3.2 * s, 1.3 * s, p.get("yaw", 0), (128, 92, 60, 255), (60, 40, 26, 255))
    elif n == "FenceRail": rect(bd, x, z, 5.0 * s, 0.7 * s, p.get("yaw", 0), (140, 100, 62, 255), (60, 40, 26, 255))
    elif n == "Signpost": disc(bd, x, z, 1.0, (150, 108, 66, 255), (60, 40, 26, 255), 0.8)
    elif n == "StoneBridge": rect(bd, x, z, 12.0, 15.0, 90, (170, 164, 152, 255), (56, 52, 48, 255))
base = Image.alpha_composite(base, SH.filter(ImageFilter.GaussianBlur(1.2 * SS)))
base = Image.alpha_composite(base, BODY)

# ---------------------------------------------------------------- gate markers (floor bridges at both ends) + final polish
gl = layer(); d = ImageDraw.Draw(gl)
for gz in (Z0, Z1):
    x_, y_ = px(0, gz)
    d.rounded_rectangle((x_ - 9 * K, y_ - 2.2 * K, x_ + 9 * K, y_ + 2.2 * K), radius=int(1.2 * K), fill=(150, 142, 134, 255), outline=(40, 36, 36, 255), width=int(1.2 * SS))
base = Image.alpha_composite(base, gl)
# grain + soft overall contrast so the little map reads at ~1.4 px / stud
arr = np.asarray(base.convert("RGB"), np.float32)
arr = (arr - 128) * 1.06 + 128
final = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
final = final.resize((int((WX1 - WX0) * K_OUT), int((WZ1 - WZ0) * K_OUT)), Image.LANCZOS)
final.save(os.path.join(OUT, "Floor1_map_full.png"))
hh = final.height // 2
final.crop((0, 0, final.width, hh)).save(os.path.join(OUT, "Floor1_map_N.png"))
final.crop((0, hh, final.width, final.height)).save(os.path.join(OUT, "Floor1_map_S.png"))
json.dump({"WX0": WX0, "WX1": WX1, "WZ0": WZ0, "WZ1": WZ1, "K": K_OUT, "w": final.width, "h": final.height, "split": hh,
           "note": "col = (WX1 - x) * K, row = (WZ1 - z) * K ; N tile = rows 0..split, S tile = rows split..h"},
          open(os.path.join(OUT, "Floor1_map.json"), "w"), indent=1)
print("saved", final.size, "split", hh)
