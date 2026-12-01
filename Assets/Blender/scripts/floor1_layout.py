"""
Aetherspire Online - Floor 1 (Verdant Glade) full layout: terrain heightmap + zone materials + paths + stream + prop
placement, previewed in Blender with collection instances of the F1Kit props (run floor1_kit.py first, or this script
builds the kit itself).

Everything is designed in ROBLOX STUDS (x, z); Blender shows it at 1/2.85 with Roblox (x, z) -> Blender (-x, z).
Floor 1 = x -156..156, z 85..525, ground top y = 3. Camp at (0, 305) r 25.6 (safe zone).
Zones: Meadow z<195 | Mosswood x>0 & 195<=z<400 | Sporecap Hollow x<0 & 195<=z<400 | Rootbound Ruins z>=400.

Writes Assets/Blender/Floor1/floor1_layout.json:
  terrain: {x0, z0, step, nx, nz, h[ ][ ] (studs above y=3), mat[ ][ ] (Roblox terrain material names)}
  props:   [{p: prop, x, z, y (studs above y=3), yaw (deg), s (scale)}]
  water:   stream centre points + width + level
"""
import bpy, math, random, json, os
from mathutils import Vector

S = 2.85
X0, X1, Z0, Z1 = -156, 156, 85, 525
STEP = 4
CAMP = (0, 305, 25.6)
rng = random.Random(77)

# ---------------- kit ----------------
F1_KIT_ONLY = True
exec(open(r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\scripts\floor1_kit.py", encoding="utf-8").read(), globals())
if not bpy.data.collections.get("F1Kit") or not bpy.data.collections["F1Kit"].children:
    build_kit()
KIT = {c.name[3:]: c for c in bpy.data.collections["F1Kit"].children}
rng = random.Random(77)   # (the kit script has its own rng; reset ours after loading it)
S, STEP, CAMP = 2.85, 4, (0, 305, 25.6)
X0, X1, Z0, Z1 = -156, 156, 85, 525   # (inn_v2.py also defines Z1 - set ours again after loading the kit)

# ---------------- paths & stream ----------------
MAIN = [(0, 85), (2, 140), (6, 175), (0, 220), (-4, 260), (0, 305), (5, 350), (0, 400), (-6, 450), (0, 525)]
BRANCHES = [
    [(0, 333), (40, 326), (80, 296), (115, 270)],          # camp north gate -> Mosswood
    [(0, 277), (-40, 284), (-80, 300), (-115, 320)],       # camp south gate -> Sporecap Hollow
    [(2, 140), (-45, 125), (-95, 130)],                    # meadow loop west
    [(6, 175), (55, 185), (100, 170)],                     # meadow loop east
    [(0, 440), (-60, 465), (-110, 480)],                   # ruins west
    [(0, 440), (60, 470), (105, 490)],                     # ruins east
]
PATH_W = {0: 10}                                          # main path width; branches 7


def stream_z(x):
    return 155 + 11 * math.sin(x / 27.0) + 5 * math.sin(x / 11.0 + 1.3)


STREAM_W = 9


def dist_seg(px, pz, a, b):
    vx, vz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * vx + (pz - a[1]) * vz) / (vx * vx + vz * vz)))
    return math.hypot(px - a[0] - vx * t, pz - a[1] - vz * t)


def dist_poly(px, pz, pts):
    return min(dist_seg(px, pz, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def path_dist(px, pz):
    d = dist_poly(px, pz, MAIN) - 5
    for b in BRANCHES:
        d = min(d, dist_poly(px, pz, b) - 3.5)
    return d   # <0 = on a path


def zone(x, z):
    if z < 195:
        return "meadow"
    if z >= 400:
        return "ruins"
    return "moss" if x > 0 else "hollow"


def smooth(e0, e1, v):
    t = max(0.0, min(1.0, (v - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def gauss(x, z, cx, cz, r, h):
    return h * math.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (r * r))


def height(x, z):
    h = 1.6 * math.sin(x / 23.0) * math.cos(z / 31.0) + 1.1 * math.sin((x + z) / 41.0)
    # mosswood hills
    h += gauss(x, z, 75, 245, 30, 5) + gauss(x, z, 115, 335, 28, 6) + gauss(x, z, 45, 370, 22, 3.5)
    # sporecap hollow: sunken bowl
    h += gauss(x, z, -80, 300, 55, -7.5)
    # ruins plateau + mounds
    h += 3.5 * smooth(385, 420, z) + gauss(x, z, -65, 480, 26, 4.5) + gauss(x, z, 75, 470, 24, 4)
    # meadow: gentle rolling
    h += gauss(x, z, -90, 110, 30, 2.2) + gauss(x, z, 95, 120, 28, 2.6)
    # rim: rise toward the side edges (natural walls under the cliffs)
    edge = min(x - X0, X1 - x)
    h += 4 * (1 - smooth(0, 14, edge))
    # flatten paths and the camp (blend toward a gentle path height)
    pd = path_dist(x, z)
    ph = 0.4 * math.sin(z / 40.0) + 3.5 * smooth(385, 420, z)
    h = h + (ph - h) * (1 - smooth(0, 6, pd))
    dc = math.hypot(x - CAMP[0], z - CAMP[1])
    h = h + (0 - h) * (1 - smooth(CAMP[2] + 2, CAMP[2] + 12, dc))
    # entrance / boss-gate pads flat
    for gz in (Z0, Z1):
        dg = math.hypot(x, z - gz)
        h = h + ((-1.5 if gz == Z0 else 1.5) - h) * (1 - smooth(10, 22, dg))   # level with the bridge decks (y 1.5 / 4.5)
    # stream bed last, so it also cuts under the bridge on the main path
    ds = abs(z - stream_z(x))
    h = h - 3.2 * (1 - smooth(STREAM_W / 2 - 1, STREAM_W / 2 + 3, ds))
    return h


def patch(x, z, sx, sz, ph):
    """smooth blobby noise in [-1, 1] (for natural material patches instead of per-cell random)"""
    return math.sin(x / sx + ph) * math.cos(z / sz - ph * 0.7) * 0.6 + math.sin((x - z) / (sx * 1.7) + ph * 2) * 0.4


def material(x, z, h):
    ds = abs(z - stream_z(x))
    if ds < STREAM_W / 2 + 1.5:
        return "Ground"
    pd = path_dist(x, z)
    zn = zone(x, z)
    if math.hypot(x - CAMP[0], z - CAMP[1]) < CAMP[2] + 1:
        return "Ground"
    if pd < 0:
        return "Cobblestone" if zn == "ruins" else "Ground"
    if zn == "moss":
        return "Grass" if patch(x, z, 13, 15, 2.2) > 0.5 else "LeafyGrass"
    if zn == "hollow":
        return "Mud" if h + patch(x, z, 7, 8, 0.6) * 1.5 < -6.3 else ("Ground" if patch(x, z, 9, 11, 0.3) > 0.55 else "LeafyGrass")
    if zn == "ruins":
        return "Slate" if patch(x, z, 8, 10, 1.7) > 0.62 else ("LeafyGrass" if patch(x, z, 14, 12, 0.9) > 0.4 else "Grass")
    return "Grass"


# ---------------- terrain grid ----------------
nx, nz = (X1 - X0) // STEP + 1, (Z1 - Z0) // STEP + 1
H = [[height(X0 + i * STEP, Z0 + j * STEP) for j in range(nz)] for i in range(nx)]
MAT = [[material(X0 + i * STEP, Z0 + j * STEP, H[i][j]) for j in range(nz)] for i in range(nx)]


def h_at(x, z):
    fi, fj = (x - X0) / STEP, (z - Z0) / STEP
    i, j = max(0, min(nx - 2, int(fi))), max(0, min(nz - 2, int(fj)))
    tx, tz = fi - i, fj - j
    a = H[i][j] * (1 - tx) + H[i + 1][j] * tx
    b = H[i][j + 1] * (1 - tx) + H[i + 1][j + 1] * tx
    return a * (1 - tz) + b * tz


# ---------------- prop placement ----------------
# (props were placed while the two camp branches still started at the camp centre; keep that for placement so the
#  approved layout doesn't reshuffle, then clear the final routes in the clean-up pass)
FINAL_BRANCHES = [list(b) for b in BRANCHES]
BRANCHES[0] = [(0, 305), (40, 300), (80, 290), (115, 270)]
BRANCHES[1] = [(0, 305), (-40, 310), (-80, 300), (-115, 320)]
placed = []   # (x, z, radius)


def free(x, z, r, path_pad=4):
    if not (X0 + 4 < x < X1 - 4 and Z0 + 4 < z < Z1 - 4):
        return False
    if path_dist(x, z) < path_pad + r * 0.5:
        return False
    if abs(z - stream_z(x)) < STREAM_W / 2 + 2 + r * 0.3:
        return False
    if math.hypot(x - CAMP[0], z - CAMP[1]) < CAMP[2] + 6 + r:
        return False
    if math.hypot(x, z - Z1) < 26 or math.hypot(x, z - Z0) < 22:
        return False
    for px, pz, pr in placed:
        if (x - px) ** 2 + (z - pz) ** 2 < (r + pr) ** 2:
            return False
    return True


PROPS_OUT = []


def put(prop, x, z, r, yaw=None, s=None, path_pad=4, force=False):
    if not force and not free(x, z, r, path_pad):
        return False
    placed.append((x, z, r))
    PROPS_OUT.append({"p": prop, "lm": force, "x": round(x, 2), "z": round(z, 2), "y": round(h_at(x, z), 2),
                      "yaw": round(rng.uniform(0, 360) if yaw is None else yaw, 1), "s": round(rng.uniform(0.85, 1.2) if s is None else s, 2)})
    return True


def scatter(zone_name, choices, count, r, tries=40, edge_bias=0.0):
    """choices: [(prop, weight)]; r = footprint radius (studs) for spacing."""
    tot = sum(w for _, w in choices)
    done = 0
    for _ in range(count * tries):
        if done >= count:
            break
        x, z = rng.uniform(X0 + 6, X1 - 6), rng.uniform(Z0 + 6, Z1 - 6)
        if zone(x, z) != zone_name:
            continue
        if edge_bias and rng.random() < edge_bias:
            # pull toward the side edges (dense forest walls, open middle)
            x = math.copysign(rng.uniform(60, 150), x)
        pick = rng.uniform(0, tot)
        for prop, w in choices:
            pick -= w
            if pick <= 0:
                break
        if put(prop, x, z, r):
            done += 1
    return done


def cluster(zone_name, prop_list, n_clusters, per, spread, r):
    for _ in range(n_clusters * 30):
        if n_clusters <= 0:
            break
        x, z = rng.uniform(X0 + 15, X1 - 15), rng.uniform(Z0 + 15, Z1 - 15)
        if zone(x, z) != zone_name or not free(x, z, spread * 0.5):
            continue
        n_clusters -= 1
        for k in range(per):
            a, d = rng.uniform(0, 2 * math.pi), spread * math.sqrt(rng.random())
            put(rng.choice(prop_list), x + math.cos(a) * d, z + math.sin(a) * d, r)


# landmarks first (they reserve space)
put("StoneBridge", 0.5, stream_z(0.5), 1, yaw=90, s=1.5, path_pad=-20, force=True)        # main path crosses the stream
for (x, z, yaw) in ((10, 132, 200), (12, 312, 160), (-12, 300, 20), (8, 405, 180)):
    put("Signpost", x, z, 2, yaw=yaw, s=1.0, path_pad=-20, force=True)
put("StatueHead", -38, 468, 8, yaw=35, s=1.6)
for (x, z) in ((-20, 425), (20, 425), (-20, 495), (20, 495)):
    put("RuinPillar", x, z, 3, s=1.15, path_pad=0)
put("RuinArch", 0, 412, 3, yaw=0, s=1.7, path_pad=-20, force=True)   # legs either side of the path                      # gateway into the ruins
put("RootArch", 115, 270, 4, yaw=-60, s=1.4, path_pad=-20, force=True)   # span across the branch end                     # end of the Mosswood branch
put("RootArch", -115, 320, 4, yaw=-60, s=1.3, path_pad=-20, force=True)                   # end of the Hollow branch
put("ShroomGiantB", -72, 278, 8, s=1.7, force=True)   # hero mushrooms (landmarks: never thinned)
put("ShroomGiantB", -98, 330, 8, s=1.4, force=True)                                                    # hero mushroom in the bowl centre

# fences along the meadow stretch of the main path
for z in range(100, 190, 14):
    for side in (-1, 1):
        if abs(z - stream_z(0)) > 10:
            put("FenceRail", side * 8.5, z, 1.5, yaw=90 + rng.uniform(-6, 6), s=1.0, path_pad=-20, force=True)

# MEADOW
scatter("meadow", [("TreeMeadowA", 3), ("TreeMeadowB", 3), ("TreeMeadowC", 2), ("TreeBlossom", 2)], 34, 8, edge_bias=0.35)
scatter("meadow", [("BushA", 2), ("BushB", 1)], 40, 4)
cluster("meadow", ["FlowersPink", "FlowersYellow", "FlowersMixed"], 18, 5, 10, 2.5)
scatter("meadow", [("RockS", 3), ("RockM", 2), ("RockL", 1)], 28, 4)
scatter("meadow", [("LogFallen", 1), ("Stump", 1)], 9, 5)
# MOSSWOOD (dense, forest walls toward the east edge)
scatter("moss", [("TreeOakA", 3), ("TreeOakB", 2), ("TreePineA", 2), ("TreePineB", 2)], 55, 9, edge_bias=0.3)
scatter("moss", [("MossRockA", 2), ("MossRockB", 2), ("MossRockC", 1)], 32, 5)
cluster("moss", ["Fern", "Fern", "BushB"], 20, 5, 9, 2.5)
scatter("moss", [("MossLog", 1), ("Stump", 1)], 12, 6)
# SPORECAP HOLLOW
scatter("hollow", [("ShroomGiantA", 3), ("ShroomGiantB", 1), ("ShroomGiantC", 3)], 42, 7)
scatter("hollow", [("TwistedTree", 1)], 16, 8, edge_bias=0.3)
cluster("hollow", ["ShroomCluster", "SporePod", "ShroomCluster"], 24, 5, 9, 2.5)
scatter("hollow", [("SporeRock", 2), ("RockM", 1)], 22, 5)
# ROOTBOUND RUINS
scatter("ruins", [("RuinPillar", 2), ("RuinPillarBroken", 3), ("RuinWall", 2)], 32, 6)
scatter("ruins", [("RuinArch", 1), ("RootArch", 1)], 5, 9)
cluster("ruins", ["CrystalCluster", "MossRockA", "CrystalCluster"], 10, 3, 7, 3)
scatter("ruins", [("TreeOakA", 1), ("TreePineB", 1), ("TreeOakB", 1)], 22, 9, edge_bias=0.5)
scatter("ruins", [("MossRockB", 2), ("MossRockC", 1), ("Fern", 2)], 32, 4)
cluster("ruins", ["FlowersMixed", "Fern", "FlowersPink"], 9, 4, 7, 2.5)

# EDGE CLIFFS: one continuous faceted rock wall per edge (uniform stone surface, no moss blobs), openings at the
# south entrance and the north boss gate. Built as meshes below (CLIFF_WALLS = list of (verts, faces) in studs).
CLIFF_WALLS = []


def cliff_wall(x0, z0, x1, z1, inward, seed):
    """Layered rock cliff along the segment: three ranks of chunky rock columns stepping back and up
    (front: low, light stone / middle / back: tall, darker), each column a slightly tapered block with a
    chamfered, tilted top. One colour per rank (no moss), so it reads as one rock mass with depth.
    inward = unit (x, z) pointing into the playfield. Adds (verts, faces, colour) to CLIFF_WALLS."""
    wr = random.Random(seed)
    L = math.hypot(x1 - x0, z1 - z0)
    tx, tz = (x1 - x0) / L, (z1 - z0) / L
    ix, iz = inward
    RANKS = [  # (outward from the edge d0..d1, height range, column width range, side colours, top colour)
        (-1.0, 4.5, (6, 11), (3.0, 5.0), ("rA0", "rA1", "rA2", "rAw"), "rAc"),
        (3.0, 9.5, (12, 18), (3.5, 6.0), ("rB0", "rB1", "rB2", "rBw"), "rBc"),
        (8.0, 17.0, (19, 28), (4.0, 7.0), ("rC0", "rC1", "rC2", "rCw"), "rCc"),
    ]
    for d0, d1, (hlo, hhi), (wlo, whi), sides, topcol in RANKS:
        groups = {}       # colour -> (verts, faces); each column gets one side shade, tops share a lighter cap shade

        def grp(c):
            return groups.setdefault(c, ([], []))
        u = -1.0
        while u < L + 1:
            w = wr.uniform(wlo, whi)
            u0, u1 = u, min(u + w, L + 1.5)
            u = u1 - wr.uniform(0.3, 0.9)                    # columns overlap a little
            dd0 = d0 + wr.uniform(-0.8, 0.8)
            dd1 = d1 + wr.uniform(-0.8, 0.8)
            mid = (u0 + u1) / 2
            cx, cz = x0 + tx * mid, z0 + tz * mid
            base = h_at(min(max(cx + ix * 3, X0 + 1), X1 - 1), min(max(cz + iz * 3, Z0 + 1), Z1 - 1)) - 3
            H = wr.uniform(hlo, hhi)
            tilt = wr.uniform(-1.5, 1.5)
            taper = wr.uniform(0.3, 0.8)
            ch = wr.uniform(0.8, 1.6)                       # chamfer on the inner top edge

            def P(uu, d, y):
                return (x0 + tx * uu - ix * d, y, z0 + tz * uu - iz * d)
            side = sides[wr.choices(range(4), weights=(4, 3, 3, 1.5))[0]]
            verts, faces = grp(side)
            b = len(verts)
            # bottom ring (4) then top ring (6: front edge chamfered)
            verts += [P(u0, dd0, base), P(u1, dd0, base), P(u1, dd1, base), P(u0, dd1, base)]
            top_front0, top_front1 = base + H + tilt - ch, base + H - tilt - ch
            verts += [P(u0 + taper, dd0 + taper, top_front0), P(u1 - taper, dd0 + taper, top_front1),
                      P(u1 - taper, dd0 + taper + ch, base + H - tilt), P(u1 - taper, dd1 - taper, base + H - tilt * 0.5),
                      P(u0 + taper, dd1 - taper, base + H + tilt * 0.5), P(u0 + taper, dd0 + taper + ch, base + H + tilt)]
            B0, B1, B2, B3 = b, b + 1, b + 2, b + 3
            T0, T1, T2, T3, T4, T5 = b + 4, b + 5, b + 6, b + 7, b + 8, b + 9
            faces += [(B0, B1, T1, T0),             # inner face (toward the playfield)
                      (B1, B2, T3, T2, T1),         # side +u
                      (B2, B3, T4, T3),             # back
                      (B3, B0, T0, T5, T4),         # side -u
                      (B3, B2, B1, B0)]             # bottom
            # lighter cap: chamfer + top as their own little shell on the cap colour
            cv, cf = grp(topcol)
            c0 = len(cv)
            cv += [verts[T0], verts[T1], verts[T2], verts[T3], verts[T4], verts[T5]]
            lift = (0, 0.06, 0)
            cv[:] = cv[:c0] + [(v[0] + lift[0], v[1] + lift[1], v[2] + lift[2]) for v in cv[c0:]]
            cf += [(c0, c0 + 1, c0 + 2, c0 + 5), (c0 + 5, c0 + 2, c0 + 3, c0 + 4)]
        for c, (vs, fs) in groups.items():
            CLIFF_WALLS.append((vs, fs, c))


GAP = 16
cliff_wall(X0, Z0, X0, Z1, (1, 0), 1)                 # west side
cliff_wall(X1, Z1, X1, Z0, (-1, 0), 2)                # east side
cliff_wall(X1, Z0, GAP, Z0, (0, 1), 3)                # south edge, right of the entrance
cliff_wall(-GAP, Z0, X0, Z0, (0, 1), 4)               # south edge, left of the entrance
cliff_wall(X0, Z1, -GAP, Z1, (0, -1), 5)              # north edge, left of the boss gate
cliff_wall(GAP, Z1, X1, Z1, (0, -1), 6)               # north edge, right of the boss gate

# ---------------- clean-up pass ----------------
BRANCHES[0], BRANCHES[1] = FINAL_BRANCHES[0], FINAL_BRANCHES[1]
# the blue aether crystals are saved for a future mining floor: swap them for ruin rubble / mossy rocks
_i = 0
for p in PROPS_OUT:
    if p["p"] == "CrystalCluster":
        _i += 1
        p["p"], p["s"] = ("MossRockB", 1.0) if _i % 2 == 1 else ("RuinPillarBroken", 0.75)
# 1) nothing with a collider may stand on a path (fences / signposts / bridge are meant to be there)
FOOT = {"TreeMeadowA": 2, "TreeMeadowB": 2, "TreeMeadowC": 2, "TreeBlossom": 2, "TreeOakA": 3.5, "TreeOakB": 3.5, "TreePineA": 2,
        "TreePineB": 2, "TwistedTree": 2, "ShroomGiantA": 2.5, "ShroomGiantB": 3, "ShroomGiantC": 2, "RockM": 2, "RockL": 3.5,
        "MossRockA": 1.5, "MossRockB": 2.5, "MossRockC": 4, "SporeRock": 2.5, "CrystalCluster": 2, "RuinPillar": 2,
        "RuinPillarBroken": 5, "RuinWall": 6.5, "StatueHead": 3.5, "LogFallen": 4, "MossLog": 5.5, "Stump": 1.5}
PROPS_OUT = [p for p in PROPS_OUT if p["lm"] or path_dist(p["x"], p["z"]) > FOOT.get(p["p"], 0) * p["s"] + 1]
# 2) half the trees and mushrooms: drop the half nearest to a path (keeps open fighting space, forest walls stay)
THIN = ["TreeMeadowA", "TreeMeadowB", "TreeMeadowC", "TreeBlossom", "TreeOakA", "TreeOakB", "TreePineA", "TreePineB",
        "TwistedTree", "ShroomGiantA", "ShroomGiantB", "ShroomGiantC", "ShroomCluster", "SporePod"]
keep = []
for name in THIN:
    group = sorted([p for p in PROPS_OUT if p["p"] == name and not p["lm"]], key=lambda p: path_dist(p["x"], p["z"]))
    keep += group[len(group) // 2:]
PROPS_OUT = [p for p in PROPS_OUT if p["p"] not in THIN or p["lm"]] + keep
# stone bridge deck level with the path either side of the stream
for p in PROPS_OUT:
    if p["p"] == "StoneBridge":
        p["y"] = round(0.4 * math.sin(p["z"] / 40.0) - 0.05, 2)

# ---------------- output JSON ----------------
out_dir = r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\Floor1"
os.makedirs(out_dir, exist_ok=True)
stream_pts = [[x, round(stream_z(x), 2)] for x in range(X0, X1 + 1, 6)]
with open(os.path.join(out_dir, "floor1_layout.json"), "w") as f:
    json.dump({"terrain": {"x0": X0, "z0": Z0, "step": STEP, "nx": nx, "nz": nz,
                           "h": [[round(v, 2) for v in col] for col in H], "mat": MAT},
               "props": PROPS_OUT, "stream": {"points": stream_pts, "width": STREAM_W, "level": -1.6},
               "camp": CAMP, "cliffs": [{"v": [[round(c, 2) for c in v] for v in vs], "f": fs, "c": col} for vs, fs, col in CLIFF_WALLS]}, f)
counts = {}
for p in PROPS_OUT:
    counts[p["p"]] = counts.get(p["p"], 0) + 1
print("[F1LAYOUT] props", len(PROPS_OUT), counts)

# ---------------- Blender preview ----------------
prev = reset_collection("F1Layout")
MATCOL = {"Grass": hexc("7DB548"), "LeafyGrass": hexc("5E9440"), "Ground": hexc("8A6E4E"), "Mud": hexc("5E4A52"),
          "Cobblestone": hexc("948A80"), "Rock": hexc("8C8790"), "Slate": hexc("6F6C78"), "Water": hexc("4FA8E8")}


def mat_for(name):
    m = bpy.data.materials.get("F1L_" + name) or bpy.data.materials.new("F1L_" + name)
    m.use_nodes = True
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(MATCOL[name]), 1)
    m.diffuse_color = (*lin(MATCOL[name]), 1)
    return m


me = bpy.data.meshes.new("F1Terrain")
verts = [(-(X0 + i * STEP) / S, (Z0 + j * STEP) / S, H[i][j] / S) for i in range(nx) for j in range(nz)]
faces, fmat = [], []
names = list(MATCOL.keys())
for i in range(nx - 1):
    for j in range(nz - 1):
        a = i * nz + j
        faces.append((a, a + nz, a + nz + 1, a + 1))
        fmat.append(names.index(MAT[i][j]))
me.from_pydata(verts, [], faces)
for n in names:
    me.materials.append(mat_for(n))
for poly, mi in zip(me.polygons, fmat):
    poly.material_index = mi
    poly.use_smooth = False
ter = bpy.data.objects.new("F1Terrain", me)
prev.objects.link(ter)
# stream water ribbon
wv, wf = [], []
for k, x in enumerate(range(X0, X1 + 1, 4)):
    zc = stream_z(x)
    wv += [(-x / S, (zc - STREAM_W / 2) / S, -1.6 / S), (-x / S, (zc + STREAM_W / 2) / S, -1.6 / S)]
    if k:
        b = 2 * k
        wf.append((b - 2, b, b + 1, b - 1))
wme = bpy.data.meshes.new("F1Water")
wme.from_pydata(wv, [], wf)
wme.materials.append(mat_for("Water"))
prev.objects.link(bpy.data.objects.new("F1Water", wme))
# cliff walls (one uniform stone material)
CLIFF_COLS = {  # tuned in Roblox (its sunlight + atmosphere wash colours out, so these are darker than they look here)
    "rA0": "6F6A79", "rA1": "645F70", "rA2": "5B5667", "rAw": "6E625A", "rAc": "8F899B",
    "rB0": "5C5769", "rB1": "524D5F", "rB2": "666173", "rBw": "5E544D", "rBc": "7E788B",
    "rC0": "4B4757", "rC1": "433F4F", "rC2": "524E5F", "rCw": "4E4642", "rCc": "6C6679"}
MATCOL.update({k: hexc(v) for k, v in CLIFF_COLS.items()})
for wi, (vs, fs, col) in enumerate(CLIFF_WALLS):
    cm = bpy.data.meshes.new(f"F1Cliff{wi}_{col}")
    cm.from_pydata([(-x / S, z / S, y / S) for x, y, z in vs], [], fs)
    cm.materials.append(mat_for(col))
    for poly in cm.polygons:
        poly.use_smooth = False
    prev.objects.link(bpy.data.objects.new(f"F1Cliff{wi}_{col}", cm))
# camp marker (the real camp collection if present)
camp = bpy.data.collections.get("CampV2")
if camp:
    e = bpy.data.objects.new("F1_Camp", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = camp
    e.location = (-CAMP[0] / S, CAMP[1] / S, 0)
    prev.objects.link(e)
# prop instances
for p in PROPS_OUT:
    c = KIT.get(p["p"])
    if not c:
        continue
    e = bpy.data.objects.new("F1_" + p["p"], None)
    e.instance_type = "COLLECTION"
    e.instance_collection = c
    e.location = (-p["x"] / S, p["z"] / S, p["y"] / S)
    e.rotation_euler = (0, 0, math.radians(p["yaw"]))
    e.scale = (p["s"],) * 3
    prev.objects.link(e)
sun = bpy.data.lights.new("F1Sun", "SUN")
sun.energy = 3.5
sun.color = (1.0, 0.94, 0.84)
so = bpy.data.objects.new("F1Sun", sun)
so.rotation_euler = (math.radians(48), math.radians(12), math.radians(-30))
prev.objects.link(so)
print("[F1LAYOUT] preview built")
