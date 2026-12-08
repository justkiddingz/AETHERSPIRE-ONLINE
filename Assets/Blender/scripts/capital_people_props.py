"""
Aetherspire Online - HAND PROPS of the five capital shopkeepers (user 2026-12-07: "make the props in their hands first,
ones that say what they do"; the idle comes after). Executed inside capital_people.py.

    Smith    : forging hammer + tongs gripping a glowing ingot
    Shop     : red potion bottle + shopping basket (bread, apple, bottle)
    Vault    : giant golden key + little treasure chest
    Boutique : tailor scissors + dress on a hanger
    Market   : balance scale (coins against gems) + sack of gold

HOLD = how each hand is held while showing the prop (wrist, finger direction, back-of-hand direction; character space:
+X right, +Y up, -Z forward). Props are drawn upright in that pose and stored in hand space, so they follow any idle.
"""
FIST = ((0, 0, -1), (0, -1, 0))                 # forearm forward, thumb up: a handle through the fist stands upright
HANG = ((0, -1, 0), (0, 0, 1))                  # arm down
HOLD = {
    "Smith":    {"R": ((1.7, -0.18, -0.55),) + FIST, "L": ((-1.65, -0.2, -0.62),) + FIST},
    "Shop":     {"R": ((1.6, -0.08, -0.76), (0, 0, -1), (-1, 0, 0)), "L": ((-1.64, -0.34, -0.5),) + HANG},
    "Vault":    {"R": ((1.68, -0.12, -0.58),) + FIST, "L": ((-1.52, -0.18, -0.82), (0, 0, -1), (1, 0, 0))},
    "Boutique": {"R": ((1.68, -0.02, -0.6),) + FIST, "L": ((-1.66, 0.22, -0.76),) + FIST},
    "Market":   {"R": ((1.65, -0.2, -0.62), (0, 0, -1), (-1, 0, 0)), "L": ((-1.66, -0.02, -0.76),) + FIST},
}


def held(tag, side):
    """offset from the hand centre (upright, as seen in the HOLD pose) -> point in hand space"""
    _, finger, up = HOLD[tag][side]
    y = -Vector(finger).normalized()
    z = Vector(up)
    z = (z - y * z.dot(y)).normalized()
    R = Matrix((y.cross(z), y, z)).transposed()
    c = Vector(N["REST"]["RightHand" if side == "R" else "LeftHand"])
    return lambda x, u, f: c + R.transposed() @ Vector((x, u, f))


class Prop:
    def __init__(self, tag, side):
        self.g = NG().at("RightHand" if side == "R" else "LeftHand")
        self.P = held(tag, side)

    def add(self, vf, key):
        v, f = vf
        self.g.add(([self.P(*p) for p in v], f), key)

    def tube(self, pts, r, key, n=8):
        self.add(tube([V(*p) for p in pts], r, n), key)

    def box(self, size, at, key, bevel=0.04, **kw):
        self.add(rbox(size, V(*at), bevel, **kw), key)

    def gem(self, at, r, h, d, key, n=6):
        self.add(gem(V(*at), r, h, d, n), key)

    def ring(self, at, r, t, key, axis="z", n=18):
        self.add(ring_band(V(*at), r, t, n, axis), key)


def prop_mats():
    return {"iron": mat("PRiron", (0.42, 0.45, 0.52), metal=0.85, rough=0.3), "dark": mat("PRdark", (0.12, 0.12, 0.15), metal=0.6, rough=0.4),
            "wood": mat("PRwood", (0.4, 0.22, 0.1), rough=0.7), "gold": mat("PRgold", (1.0, 0.74, 0.22), metal=0.85, rough=0.25),
            "hot": mat("PRhot", (1.0, 0.42, 0.06), glow=2.2), "red": mat("PRred", (0.95, 0.1, 0.18), rough=0.1, glow=0.5),
            "glass": mat("PRglass", (0.75, 0.9, 1.0), rough=0.08, glow=0.15), "cork": mat("PRcork", (0.66, 0.46, 0.26), rough=0.9),
            "cream": mat("PRcream", (0.96, 0.9, 0.76), rough=0.8), "straw": mat("PRstraw", (0.78, 0.55, 0.22), rough=0.85),
            "bread": mat("PRbread", (0.86, 0.55, 0.2), rough=0.8), "leaf": mat("PRleaf", (0.2, 0.6, 0.22), rough=0.6),
            "blue": mat("PRblue", (0.12, 0.45, 0.95), rough=0.1, glow=0.45), "teal": mat("PRteal", (0.06, 0.55, 0.62), rough=0.55),
            "rose": mat("PRrose", (0.9, 0.3, 0.52), rough=0.5), "steel": mat("PRsteel", (0.82, 0.86, 0.94), metal=0.55, rough=0.22),
            "sack": mat("PRsack", (0.55, 0.38, 0.2), rough=0.9)}


def props_smith():
    h = Prop("Smith", "R")                                          # forging hammer, head leaning outwards
    lean = lambda u: (u * 0.2, u, -u * 0.05)
    h.tube([lean(-0.46), lean(1.4)], 0.095, "wood")
    for u in (-0.5, 0.55):
        h.tube([lean(u), lean(u + 0.13)], 0.125, "gold")
    c = V(*lean(1.62))
    R = Matrix.Rotation(math.radians(-11), 3, "Z")

    def head(size, x, key, bevel):
        v, f = rbox(size, c + V(x, 0, 0), bevel)
        h.add(([c + R @ (Vector(p) - c) for p in v], f), key)

    head((1.14, 0.58, 0.58), 0.0, "iron", 0.1)
    for x in (-0.55, 0.55):
        head((0.18, 0.68, 0.68), x, "dark", 0.04)
    head((0.26, 0.63, 0.63), 0.0, "gold", 0.03)
    h.gem((c.x, c.y, c.z - 0.33), 0.14, 0.06, (0, 0, -1), "hot")
    t = Prop("Smith", "L")                                          # tongs holding a hot ingot up and out
    for sx in (-1, 1):
        t.tube([(sx * 0.22 + 0.1, -0.36, 0.06), (sx * 0.05, -0.02, 0), (-sx * 0.11 - 0.14, 0.45, -0.1),
                (sx * 0.28 - 0.3, 0.85, -0.18), (sx * 0.27 - 0.4, 1.18, -0.22)], 0.09, "steel")
    t.gem((-0.12, 0.4, -0.17), 0.11, 0.07, (0, 0, -1), "gold", 8)
    t.box((0.72, 0.42, 0.36), (-0.4, 1.22, -0.22), "hot", 0.07)
    return h, t


def props_shop():
    p = Prop("Shop", "R")                                           # big potion on the open palm
    p.add(tube([V(0, u, 0) for u in (0.4, 0.52, 0.74, 0.96, 1.06)], [0.18, 0.34, 0.4, 0.3, 0.13], 10), "red")
    p.tube([(0, 1.04, 0), (0, 1.3, 0)], 0.12, "glass")
    p.tube([(0, 1.26, 0), (0, 1.33, 0)], 0.17, "gold")
    p.tube([(0, 1.33, 0), (0, 1.5, 0)], 0.12, "cork")
    p.box((0.34, 0.26, 0.05), (0, 0.72, -0.4), "cream", 0.02)
    p.gem((0, 0.72, -0.45), 0.08, 0.04, (0, 0, -1), "red", 4)
    b = Prop("Shop", "L")                                           # basket hanging from the hand
    b.tube([(-0.62, -0.62, 0), (-0.42, -0.14, 0), (0, 0.06, 0), (0.42, -0.14, 0), (0.62, -0.62, 0)], 0.065, "wood")
    b.box((1.28, 0.58, 0.82), (0, -0.9, 0), "straw", 0.1, taper=(1.12, 1.1))
    b.box((1.46, 0.11, 0.94), (0, -0.62, 0), "wood", 0.04)
    b.box((1.36, 0.08, 0.89), (0, -0.92, 0), "wood", 0.03)
    b.tube([(-0.28, -0.7, -0.08), (-0.5, -0.24, -0.1), (-0.74, 0.12, -0.12)], 0.16, "bread")
    for k in range(3):
        b.tube([(-0.36 - k * 0.12, -0.42 + k * 0.18, -0.25), (-0.5 - k * 0.12, -0.5 + k * 0.18, -0.26)], 0.032, "cream", 5)
    b.gem((0.14, -0.44, -0.18), 0.23, 0.22, (0, 0, -1), "red", 8)
    b.tube([(0.14, -0.22, -0.18), (0.2, -0.1, -0.2)], 0.028, "wood", 5)
    b.gem((0.28, -0.13, -0.22), 0.11, 0.04, (0, 0, -1), "leaf", 4)
    b.tube([(0.46, -0.66, 0.05), (0.52, -0.2, 0.05)], 0.15, "blue")
    b.tube([(0.52, -0.2, 0.05), (0.54, -0.02, 0.05)], 0.07, "cork")
    return p, b


def props_vault():
    k = Prop("Vault", "R")                                          # giant golden key
    k.tube([(0, -0.95, 0), (0, 1.05, 0)], 0.085, "gold")
    k.ring((0, 1.46, 0), 0.38, 0.075, "gold")
    for dx, du in ((-0.42, 1.46), (0.42, 1.46), (0, 1.9)):
        k.gem((dx, du, 0), 0.11, 0.09, (0, 0, -1), "gold", 8)
    k.gem((0, 1.46, -0.03), 0.18, 0.13, (0, 0, -1), "blue", 8)
    k.gem((0, 1.46, 0.03), 0.18, 0.13, (0, 0, 1), "blue", 8)
    k.tube([(-0.37, 1.46, 0), (0.37, 1.46, 0)], 0.035, "gold", 6)
    for u in (0.66, 0.96, -0.6):
        k.tube([(0, u, 0), (0, u + 0.1, 0)], 0.13, "gold")
    k.box((0.34, 0.14, 0.1), (0.2, -0.9, 0), "gold", 0.02)
    k.box((0.26, 0.12, 0.1), (0.16, -0.68, 0), "gold", 0.02)
    c = Prop("Vault", "L")                                          # little treasure chest on the palm
    c.box((0.98, 0.44, 0.66), (0, 0.63, 0), "wood", 0.05)
    c.box((1.02, 0.28, 0.7), (0, 0.99, 0), "wood", 0.13)
    c.box((1.04, 0.08, 0.72), (0, 0.85, 0), "gold", 0.02)
    for x in (-0.34, 0.34):
        c.box((0.12, 0.74, 0.74), (x, 0.77, 0), "gold", 0.03)
    c.box((0.2, 0.24, 0.06), (0, 0.82, -0.38), "gold", 0.03)
    c.gem((0, 0.82, -0.43), 0.07, 0.04, (0, 0, -1), "blue")
    return k, c


def props_boutique():
    s = Prop("Boutique", "R")                                       # big tailor scissors, blades up and open
    for sx in (-1, 1):
        s.ring((sx * 0.3, -0.8, -0.04 * sx), 0.26, 0.08, "rose")
        s.tube([(sx * 0.2, -0.56, -0.04 * sx), (0, 0, 0), (-sx * 0.08, 0.55, 0)], 0.08, "gold")
        z = 0.04 * sx
        s.add(prism([V(sx * 0.12, 0.45, z), V(-sx * 0.3, 0.62, z), V(-sx * 0.56, 1.92, z), V(-sx * 0.3, 1.45, z)],
                    (0, 0, -1), 0.08), "steel")
    s.gem((0, 0.56, -0.12), 0.13, 0.07, (0, 0, -1), "gold", 8)
    d = Prop("Boutique", "L")                                       # dress on a hanger
    d.tube([(0.1, -0.2, 0), (0.1, 0.04, 0), (0, 0.18, 0), (-0.12, 0.06, 0)], 0.04, "gold", 6)
    d.tube([(0.1, -0.2, 0), (0.1, -0.36, 0)], 0.04, "gold", 6)
    d.tube([(-0.5, -0.62, 0), (0.1, -0.36, 0), (0.7, -0.62, 0), (-0.5, -0.62, 0)], 0.045, "wood", 6)
    d.add(panel(V(-0.34, -0.6, -0.07), V(0.54, -0.6, -0.07), V(-0.12, -1.2, -0.07), V(0.32, -1.2, -0.07), 0.14, 4, 3), "teal")
    d.add(panel(V(-0.12, -1.2, -0.08), V(0.32, -1.2, -0.08), V(-0.62, -2.15, -0.14), V(0.82, -2.15, -0.14), 0.16, 5, 6, wave=0.07), "teal")
    for x in (-0.42, 0.62):
        d.box((0.34, 0.24, 0.2), (x, -0.68, -0.07), "cream", 0.1)
    d.box((0.5, 0.11, 0.2), (0.1, -1.2, -0.08), "gold", 0.03)
    d.gem((0.1, -1.2, -0.2), 0.1, 0.05, (0, 0, -1), "rose", 6)
    d.tube([(-0.62, -2.15, -0.24), (0.82, -2.15, -0.24)], 0.045, "gold", 6)
    d.tube([(-0.2, -0.6, -0.16), (0.1, -0.86, -0.17), (0.4, -0.6, -0.16)], 0.03, "gold", 6)
    return s, d


def props_market():
    b = Prop("Market", "L")                                         # balance scale
    b.tube([(0, -0.62, 0), (0, 1.55, 0)], 0.07, "gold")
    b.gem((0, -0.68, 0), 0.13, 0.12, (0, 0, -1), "gold", 8)
    b.gem((0, 1.7, 0), 0.13, 0.14, (0, 0, -1), "blue", 8)
    b.tube([(-0.78, 1.4, 0), (0, 1.53, 0), (0.78, 1.4, 0)], 0.065, "gold")
    for sx, drop in ((-1, 0.0), (1, 0.0)):
        x, u = sx * 0.78, 0.66 + drop
        for dx, dz in ((-0.3, 0), (0.3, 0), (0, 0.3)):
            b.tube([(x, 1.4, 0), (x + dx, u, dz)], 0.024, "gold", 4)
        b.add(tube([V(x, u - 0.1, 0), V(x, u, 0)], [0.2, 0.36], 12), "gold")
        if sx < 0:
            for dx, du, dz in ((-0.13, 0.04, 0.02), (0.13, 0.04, -0.06), (0.0, 0.12, 0.05)):
                b.tube([(x + dx, u + du - 0.04, dz), (x + dx, u + du + 0.04, dz)], 0.13, "gold", 10)
        else:
            for dx, dz, key in ((-0.12, 0, "red"), (0.13, -0.04, "blue"), (0.02, 0.1, "leaf")):
                b.gem((x + dx, u + 0.12, dz), 0.13, 0.12, (0, 0, -1), key, 6)
    s = Prop("Market", "R")                                         # sack of gold on the palm
    s.add(tube([V(0, u, 0) for u in (0.4, 0.5, 0.74, 0.98, 1.1)], [0.26, 0.42, 0.44, 0.27, 0.14], 10), "sack")
    s.add(tube([V(0, 1.08, 0), V(0, 1.3, 0)], [0.14, 0.27], 10), "sack")
    s.tube([(0, 1.06, 0), (0, 1.15, 0)], 0.18, "red")
    for dx, du, dz in ((-0.1, 1.3, 0.04), (0.12, 1.34, -0.03), (0.0, 1.4, 0.08)):
        s.tube([(dx, du - 0.035, dz), (dx, du + 0.035, dz)], 0.12, "gold", 10)
    s.tube([(0, 0.74, -0.43), (0, 0.74, -0.49)], 0.17, "gold", 12)
    s.gem((0, 0.74, -0.5), 0.09, 0.04, (0, 0, -1), "gold", 4)
    return b, s


PROPS = {"Smith": props_smith, "Shop": props_shop, "Vault": props_vault, "Boutique": props_boutique, "Market": props_market}


def make_props(tag):
    M = prop_mats()
    for p in PROPS[tag]():
        put_npc(tag, p.g, M)


def hold_moves():
    """a still pose per NPC that shows the props (used until the new idles exist)"""
    out = {}
    for tag, hd in HOLD.items():
        def pose(ph, hd=hd):
            return {"root": ((0, -0.08, 0), (0, 0, 0)), "waist": (0, 0, 0), "neck": (0, 0, 0),
                    "rf": (0.4, 0.0, -8, 0), "lf": (-0.42, -0.06, 8, 0), "Rfree": hd["R"], "Lfree": hd["L"],
                    "rpole": (1, -0.7, 0.4), "lpole": (-1, -0.7, 0.4)}
        spec = AN["IdleSpec"]("Hold" + tag, "hold", 1.0, 2, pose)
        out[tag] = (AN["build_idle"](spec), 1.0)
        print("[hold %s]" % tag, AN["warnings"][:2] or "ok")
    return out
