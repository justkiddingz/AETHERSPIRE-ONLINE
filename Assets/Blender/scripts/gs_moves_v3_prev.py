# GREATSWORD one-hand moves v3 (user 2026-12-08: "redesign every move with more impact, one-handed, make them cool").
# exec'd INSIDE the greatsword namespace by gs_all_onehand.py (after IDLE0 and the carry pose exist). Strike times = the game's, unchanged.
# grip / head are authored on the CHEST (+x right, +y up, -z forward), so they follow every twist and spin. Feet turn with the body in spins.
# fixed reference the grips are authored against (NOT the idle: changing the idle must not move the attacks)
_REF = fk({"Root": T(0.02, -0.28, 0.03) @ A(2, -16, 0), "Waist": A(-2, -10, 0)})["UpperTorso"]

# the free (left) arm, posed on the body so it can never cross it: (shoulder, elbow)
ARM = {"bal": ((18, 0, -38), 35), "aim": ((80, 0, -18), 12), "back": ((-48, 0, -34), 18), "wide": ((8, 0, -82), 10),
       "low": ((32, 0, -26), 25), "high": ((150, 0, -26), 18), "fist": ((20, 0, -55), 115), "chest": ((42, 22, -16), 112),
       "guard": ((62, 0, -30), 70)}

STAND = ((0.65, 0.32, -30, 0), (-0.70, -0.42, 14, 0))
WIDE = ((0.80, 0.45, -28, 0), (-0.80, -0.50, 14, 0))
LUNGE = ((0.58, 0.45, -35, 0), (-0.55, -1.15, 6, 0))
STEP = ((0.58, 0.35, -26, 0), (-0.58, -0.85, 10, 0))
SPLIT = ((0.60, 0.55, -20, 0.95), (-0.55, -0.55, 8, 1.15))  # both feet off the ground


def _foot(f, yaw):
    x, z, a, up = f
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return (x * c + z * s, -x * s + z * c, a + yaw, up)


def P(t, y, z, lean, twist, grip, head, arm="bal", feet=STAND, waist=None, nod=2, ease="out", spin=False, flat=False, look=None):
    """one key. y/z = body drop and shift, lean < 0 = forward, twist > 0 = turned left."""
    wp, wy = waist if waist is not None else (lean * 0.6, twist * 0.5)
    root = ((0.0, y, z), (lean, twist, 0))
    F = fk({"Root": T(*root[0]) @ A(*root[1]), "Waist": A(wp, wy, 0)})["UpperTorso"] @ _REF.inverted()
    if spin:  # the grip is relative to the body only
        F = T(0, y, z) @ Ry(twist + wy) @ T(0, -y, -z) @ F.__class__.Identity(4) if False else F
    g = (F @ Vector((*grip, 1.0))).to_3d()
    h = F.to_3x3() @ Vector(head).normalized()
    rf, lf = feet
    if spin:
        rf, lf = _foot(rf, twist), _foot(lf, twist)
    neck = (nod, 0 if spin else max(-45, min(45, -(twist + wy) * 0.65)), 0) if look is None else look
    k = {"t": t, "ease": ease, "root": root, "waist": (wp, wy, 0), "neck": neck, "rf": rf, "lf": lf, "Rhold": (tuple(g), tuple(h), None),
         "rpole": (1, -0.6, 0.3), "Lfree": ((-1.4, -0.2, -0.3), (-0.4, -1.0, -0.2), (-1.0, 0.0, 0.0)), "arm": arm, "flat": flat}
    return k


def H(k, t, ease="linear", dy=0.0):
    """hold the same pose until t (a tiny settle)"""
    h = dict(k, t=t, ease=ease)
    (x, y, z), a = k["root"]
    h["root"] = ((x, y + dy, z), a)
    return h


def _I():
    return {"t": 0.0, "idle": True}


def _E(t):
    return {"t": t, "ease": "inout", "idle": True}


M = {}
# ---- BASIC 1  GUILLOTINE: wound right round, blade hanging far behind; one huge cross-body chop that ends low on the left
w = P(0.26, -0.62, 0.24, 10, -50, (1.20, 0.95, -0.15), (0.35, 0.45, 0.85), "aim", WIDE, nod=0)
c = P(0.36, -1.00, -0.55, -20, 28, (0.45, -0.25, -1.35), (-0.65, -0.45, -0.60), "back", LUNGE, ease="in", nod=6)
M["GreatswordChop1"] = (0.36, None, [_I(), P(0.14, -0.55, 0.16, 6, -38, (1.20, 0.80, -0.35), (0.40, 0.85, 0.40), "aim", WIDE), w,
    P(0.31, -0.55, -0.15, -4, -8, (0.95, 0.80, -1.10), (0.05, 0.85, -0.55), "bal", STEP, ease="in"), c,
    H(c, 0.52, "out", -0.06), H(c, 0.75), _E(1.0)])

# ---- BASIC 2  CYCLONE: a full turn with the blade at arm's length
def _spin(t, yaw, g, h, arm, y=-0.70, lean=-6, ease="linear"):
    return P(t, y, 0.0, lean, yaw, g, h, arm, WIDE, waist=(lean * 0.5, 0), spin=True, ease=ease)

c = _spin(0.34, -290, (1.55, 0.05, -0.75), (0.90, 0.02, -0.42), "wide", y=-0.82, lean=-10)
M["GreatswordSweep2"] = (0.34, None, [_I(), _spin(0.12, 40, (1.20, 0.35, -0.55), (0.75, 0.30, 0.60), "low", ease="out"),
    _spin(0.18, -35, (1.55, 0.10, -0.55), (1.0, 0.05, 0.25), "wide"), _spin(0.23, -125, (1.55, 0.05, -0.55), (1.0, 0.0, 0.10), "wide"),
    _spin(0.28, -210, (1.55, 0.05, -0.65), (1.0, 0.0, -0.10), "wide"), c, _spin(0.48, -330, (1.45, 0.10, -0.85), (0.60, 0.10, -0.80), "wide", -0.80, -8, "out"),
    H(_spin(0.68, -334, (1.45, 0.10, -0.85), (0.58, 0.10, -0.82), "wide", -0.80, -8), 0.68), _E(0.95)])

# ---- BASIC 3  METEOR: a hop with the blade arched behind the head, then everything drops
up = P(0.38, 0.45, 0.10, 14, -22, (1.10, 1.25, -0.20), (0.15, 0.45, 0.90), "aim", SPLIT, waist=(12, -12), nod=-6, ease="inout")
c = P(0.52, -1.35, -0.65, -26, 6, (0.85, -0.05, -1.40), (-0.05, -0.30, -0.95), "back", LUNGE, ease="in", nod=14)
M["GreatswordSlam3"] = (0.52, None, [_I(), P(0.20, -1.10, 0.20, -12, -30, (1.25, 0.20, -0.45), (0.45, -0.05, 0.90), "low", WIDE), up,
    P(0.46, 0.05, -0.25, -2, -6, (0.95, 1.05, -1.10), (0.0, 0.75, -0.65), "bal", SPLIT, ease="in"), c, H(c, 0.78, "out", -0.05), H(c, 0.86),
    P(1.06, -0.70, -0.25, -8, -14, (1.15, 0.20, -1.05), (0.10, 0.70, -0.70), "bal", STEP), _E(1.3)])

# ---- CINDER CLEAVE: blade dragged behind through the dash, rising cut, falling cut, then a drawn-bow stab
drag = P(0.17, -1.05, -0.15, -26, -34, (1.30, -0.15, 0.10), (0.30, -0.20, 0.93), "aim", ((0.45, -0.85, -8, 0.30), (-0.50, 0.75, 6, 0)), ease="linear", nod=14)
a1 = P(0.28, -0.60, -0.50, -6, 8, (0.85, 0.75, -1.30), (-0.20, 0.80, -0.55), "back", STEP, ease="in", nod=-4)
a2 = P(0.50, -1.10, -0.60, -22, 30, (0.40, -0.20, -1.35), (-0.75, -0.40, -0.52), "back", LUNGE, ease="in", nod=8)
draw = P(0.66, -0.90, 0.15, -4, -55, (1.35, 0.45, 0.05), (-0.05, 0.05, -1.0), "aim", WIDE, nod=4)
stab = P(0.78, -1.25, -0.80, -24, 24, (0.70, 0.35, -1.80), (-0.10, 0.02, -1.0), "back", LUNGE, ease="in", nod=12)
M["GsCinderCleave"] = (0.28, (0.28, 0.50, 0.78), [_I(),
    P(0.10, -1.20, 0.30, -14, -46, (1.30, -0.05, 0.05), (0.35, -0.15, 0.92), "aim", WIDE, nod=10), drag, H(drag, 0.22), a1,
    P(0.38, -0.45, -0.25, 6, -38, (1.20, 1.10, -0.30), (0.25, 0.70, 0.66), "aim", STEP), a2, draw, stab, H(stab, 0.92, "out", -0.05), H(stab, 0.98), _E(1.1)])

# ---- MOLTEN TWIST: leap in, bury the blade, wring it four times, rip it out to the sky
def _stick(t, yaw, edge_turn):
    return P(t, -0.95, -0.55, -14, yaw, (0.85, 0.15, -1.55), (-0.12, -0.08, -0.99), "fist", LUNGE, ease="inout", nod=6)

rip = P(1.24, -0.35, 0.05, 10, -28, (1.30, 1.15, -0.55), (0.55, 0.80, -0.15), "wide", WIDE, nod=-8)
M["GsUppercut"] = (0.30, None, [_I(), P(0.14, -0.80, 0.30, 4, -55, (1.35, 0.60, 0.0), (0.0, 0.12, -0.99), "aim", WIDE),
    P(0.24, -0.70, -0.20, -6, -20, (1.10, 0.45, -1.00), (-0.08, 0.02, -1.0), "aim", STEP, ease="in"), _stick(0.30, 20, 0),
    _stick(0.46, 30, 1), _stick(0.62, 6, -1), _stick(0.78, 30, 1), _stick(0.94, 6, -1), _stick(1.06, 22, 0), rip, H(rip, 1.34), _E(1.5)])

# ---- MAGMA CRUSHER: jump high, the flat of the blade comes down like an anvil
up = P(0.46, 0.60, 0.20, 16, -34, (1.20, 1.25, -0.15), (0.20, 0.55, 0.80), "high", SPLIT, waist=(12, -18), nod=-8, ease="inout")
c = P(0.60, -1.25, -0.65, -22, 12, (0.80, 0.15, -1.50), (-0.05, -0.12, -0.99), "wide", WIDE, ease="in", nod=10, flat=True)
M["GsMagmaCrusher"] = (0.60, None, [_I(), P(0.22, -1.05, 0.15, -10, -36, (1.30, 0.55, -0.30), (0.50, 0.75, 0.43), "low", WIDE), up,
    P(0.55, -0.10, -0.30, -2, -10, (0.95, 1.05, -1.10), (0.0, 0.70, -0.70), "aim", SPLIT, ease="in", flat=True), c,
    H(c, 0.80, "out", -0.08), H(c, 0.98), P(1.10, -0.65, -0.20, -6, -18, (1.20, 0.35, -0.90), (0.20, 0.80, -0.55), "bal", STEP), _E(1.25)])

# ---- VOLCANIC PLUNGE: leap, stab straight down, then lean the whole weight on it three times
def _plant(t, depth, ease):
    arm = "wide" if depth >= 1 else "low"
    return P(t, -0.95 - 0.17 * depth, -0.40, -12 - 3 * depth, 10, (0.95, 0.85 - 0.14 * depth, -1.40), (-0.06, -0.82, -0.57), arm, LUNGE,
             ease=ease, nod=10 - 6 * max(0, depth - 1))

up = P(0.28, 0.55, 0.15, 10, -18, (1.15, 1.30, -0.75), (-0.05, -0.55, -0.83), "high", SPLIT, nod=8)
M["GsPowerSlash"] = (0.70, (0.70, 1.10, 1.50), [_I(), up, P(0.38, -0.20, -0.20, -6, 0, (1.00, 1.00, -1.25), (-0.05, -0.85, -0.52), "aim", SPLIT, ease="in"),
    _plant(0.46, 0, "in"), _plant(0.58, -0.8, "out"), _plant(0.70, 1.0, "in"), _plant(0.84, 1.0, "linear"), _plant(0.98, -0.2, "out"),
    _plant(1.10, 2.0, "in"), _plant(1.24, 2.0, "linear"), _plant(1.38, 0.4, "out"), _plant(1.50, 3.0, "in"), _plant(1.95, 3.0, "linear"),
    P(2.22, -0.45, 0.10, 8, -30, (1.30, 1.00, -0.65), (0.45, 0.85, -0.25), "wide", WIDE), _E(2.6)])

# ---- FLAME WAVE: drag the point along the ground and hurl it up from underneath
low = P(0.22, -1.20, 0.30, -16, -48, (1.35, -0.10, 0.05), (0.30, -0.35, 0.89), "aim", WIDE, nod=12)
c = P(0.35, -0.95, -0.55, -14, 4, (1.00, 0.00, -1.40), (-0.05, -0.30, -0.95), "back", LUNGE, ease="in", nod=8)
top = P(0.50, -0.35, -0.35, 12, 22, (0.80, 1.20, -1.00), (-0.30, 0.92, 0.25), "back", STEP, nod=-10)
M["GsFlameWave"] = (0.35, None, [_I(), low, P(0.30, -1.20, -0.10, -18, -24, (1.30, -0.15, -0.60), (0.20, -0.55, 0.20), "bal", STEP, ease="in"),
    c, top, H(top, 0.64), _E(0.8)])

# ---- LEAP SLAM: crouch, fly with the blade bent right back, land on one knee with it driven in
air = P(0.62, 0.10, 0.05, 20, -16, (1.10, 1.25, -0.05), (0.20, 0.20, 0.96), "aim", ((0.55, 0.55, -26, 1.1), (-0.50, -0.45, 12, 1.4)), waist=(16, -8), nod=-6)
c = P(0.80, -1.60, -0.55, -26, 8, (0.90, -0.05, -1.40), (-0.05, -0.42, -0.91), "wide", ((0.62, 0.55, -18, 0.25), (-0.65, -0.95, 10, 0)), ease="in", nod=16)
M["GsLeapSlam"] = (0.80, None, [_I(), P(0.30, -1.40, 0.35, -18, -42, (1.35, -0.05, 0.05), (0.40, -0.10, 0.91), "low", WIDE, nod=12), air,
    P(0.72, 0.15, -0.10, 6, -4, (1.00, 1.30, -0.80), (0.0, 0.90, -0.40), "bal", SPLIT, ease="linear"), c, H(c, 1.00, "out", -0.05), H(c, 1.18),
    P(1.40, -0.60, -0.15, -4, -14, (1.20, 0.30, -0.95), (0.15, 0.80, -0.58), "bal", STEP), _E(1.6)])

# ---- BLAZING BLADE: a wheel of the blade, then it stands to the sky
hi = P(0.52, -0.35, 0.10, 8, -22, (1.20, 1.20, -0.75), (0.05, 0.99, -0.05), "fist", WIDE, nod=-12, ease="out")
M["GsBlazingBlade"] = (0.50, None, [_I(), P(0.14, -0.75, 0.0, -4, 16, (0.75, 0.30, -1.30), (-0.80, 0.55, -0.20), "low", WIDE),
    P(0.24, -0.85, -0.05, -8, 0, (1.20, -0.05, -1.20), (0.05, -0.45, -0.89), "low", WIDE, ease="linear"),
    P(0.36, -0.70, 0.0, 0, -26, (1.45, 0.45, -0.60), (0.95, 0.15, 0.25), "low", WIDE, ease="linear"), hi, H(hi, 0.80), _E(1.0)])

# ---- BLOODFIRE RAGE: down on one knee over the planted blade, then up with a roar
kneel = P(0.30, -1.65, 0.0, -14, -14, (1.10, 1.20, -1.35), (-0.05, -0.72, -0.69), "chest", ((0.65, 1.05, -18, 0.30), (-0.70, -0.80, 10, 0)), nod=28)
roar = P(0.85, -0.30, 0.15, 18, -12, (1.45, 1.10, -0.30), (0.60, 0.80, 0.05), "wide", WIDE, waist=(14, -8), nod=-26)
M["GsBloodfireRage"] = (0.55, None, [_I(), kneel, H(kneel, 0.55, "linear", -0.08), P(0.68, -0.90, 0.0, -10, -24, (1.10, 0.10, -1.15), (0.10, 0.20, -0.97), "low", WIDE),
    roar, H(roar, 0.98, "linear", -0.05), _E(1.1)])

# ---- EMBER HEART: stake the blade beside you and hammer your own chest
hit = P(0.30, -0.75, 0.05, -6, -10, (1.45, 0.90, -1.05), (0.12, -0.80, -0.59), "chest", WIDE, ease="in", nod=16)
roar = P(0.66, -0.40, 0.10, 16, -10, (1.45, 0.90, -1.05), (0.12, -0.80, -0.59), "wide", WIDE, nod=-24)
M["GsEmberHeart"] = (0.30, None, [_I(), P(0.16, -0.45, 0.10, 6, -4, (1.40, 0.90, -0.75), (0.08, -0.96, -0.20), "wide", WIDE), hit,
    H(hit, 0.50, "linear", -0.06), roar, _E(0.9)])

# ---- PARRY: side-on, the blade barred across the front, free hand out
guard = P(0.50, -0.95, 0.20, 4, 22, (1.00, 0.20, -1.40), (-0.78, 0.62, -0.08), "back", WIDE, ease="inout", nod=4, flat=True)
M["GsParry"] = (0.50, None, [_I(), P(0.20, -0.70, 0.10, 0, 6, (1.25, 0.45, -1.15), (-0.25, 0.96, -0.12), "bal", WIDE), guard, H(guard, 0.62), _E(0.7)])

# ---- PARRY COUNTER: knock it away and cut, then spin through a second time
a1 = P(0.22, -0.95, -0.50, -18, 26, (0.45, -0.15, -1.35), (-0.70, -0.40, -0.58), "back", LUNGE, ease="in", nod=8)
M["GsParryCounter"] = (0.22, (0.22, 0.50), [{"t": 0.0, "ease": None, "fromKey": "GsParry"},
    P(0.10, -0.70, 0.10, 8, -42, (1.20, 1.10, -0.35), (0.35, 0.80, 0.48), "aim", WIDE), a1,
    _spin(0.30, -40, (1.55, 0.15, -0.60), (0.95, 0.05, 0.30), "wide"), _spin(0.37, -135, (1.55, 0.05, -0.55), (1.0, 0.0, 0.10), "wide"),
    _spin(0.44, -220, (1.55, 0.05, -0.65), (1.0, 0.0, -0.15), "wide"), _spin(0.50, -295, (1.55, 0.05, -0.80), (0.88, 0.02, -0.47), "wide", -0.85, -10),
    _spin(0.66, -332, (1.45, 0.10, -0.85), (0.55, 0.12, -0.82), "wide", -0.82, -8, "out"), _E(1.0)])

# ---- SANGUINE BULWARK: slam the point into the ground and stand behind the blade
wall = P(0.50, -1.15, 0.15, -4, 14, (0.55, 1.05, -1.60), (-0.02, -0.99, -0.12), "wide", WIDE, ease="in", nod=6, flat=True)
M["GsBulwark"] = (0.50, None, [_I(), P(0.22, -0.40, 0.10, 8, -10, (1.05, 1.30, -1.10), (-0.05, -0.80, -0.60), "high", WIDE),
    wall, H(wall, 0.80, "linear", -0.04), _E(1.1)])

# the cutting edge follows the motion of the point (back edge trails)
for name, (strike, strikes, keys) in M.items():
    poses = [k for k in keys]
    tips = [None if "Rhold" not in k else Vector(k["Rhold"][0]) + Vector(k["Rhold"][1]) * 5.0 for k in poses]
    for i, k in enumerate(poses):
        if "Rhold" not in k:
            continue
        a = next((tips[j] for j in range(i - 1, -1, -1) if tips[j] is not None), tips[i])
        b = next((tips[j] for j in range(i + 1, len(tips)) if tips[j] is not None), tips[i])
        v = b - a if (b - a).length > 0.3 else Vector((0, -1, -0.2))
        h = Vector(k["Rhold"][1]).normalized()
        e = -v + h * v.dot(h)
        if k["flat"]:
            e = Vector((1, 0, 0)) - h * h.x
        if e.length < 0.1:
            e = h.orthogonal()
        k["Rhold"] = (k["Rhold"][0], tuple(h), tuple(e.normalized()))
    MOVES_SRC[name] = {"Strike": strike, "Keys": poses, **({"Strikes": strikes} if strikes else {})}


def solve_fit(k, label):  # noqa: F811  only the SWORD hand may move the grip (the left arm is replaced by offhand())
    for it in range(60):
        n0 = len(warnings)
        tr = solve_idle_key(k, _idle_spec, label)
        new = warnings[n0:]
        del warnings[n0:]
        if not any("Right hand" in w for w in new):
            warnings.extend(w for w in new if "Left hand" not in w)
            return tr
        W = fk(tr)
        sh = (W["UpperTorso"] @ T(1.15, 0.45, -0.35)).translation
        g, h, e = k["Rhold"]
        g = Vector(g) + (sh - Vector(g)) * 0.07
        k["Rhold"] = (tuple(g), h, e)
    warnings.append(label + " (UNFIXED): right hand")
    return tr


def offhand(moves, names):
    for name in names:
        for src_, built in zip(MOVES_SRC[name]["Keys"], moves[name]["Keys"]):
            pose = dict(built["pose"])
            if src_.get("idle"):
                pose = {j: m.copy() for j, m in IDLE0.items()}
            elif "arm" in src_:
                (sx, sy, sz), el = ARM[src_["arm"]]
                pose.update({"LeftShoulder": A(sx, sy, sz), "LeftElbow": A(el, 0, 0), "LeftWrist": A(0, 0, 0)})
            built["pose"] = pose
