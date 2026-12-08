"""
Aetherspire Online - WEAPONS FOR ALL 7 FLOORS (user 2026-12-03: "design the weapons, the existing ones are the base, match the tone of the
existing gear sets, start from Floor 1, sculpt every floor, then show me").

BASE  = the existing weapon builders (class_weapons.py: Greatsword, Sword, Shield, DaggerR/L, Staff, Grimoire + bow_lowpoly.py: Bow).
        Their geometry is reused untouched; this script re-colours them with the floor's gear-set palette (SETS7, copied from gear_floors.py)
        and adds the floor's "power ornament" (same ladder as the armor: gear_floors.py header):
          1 Verdant Glade   leaf sprouts                    5 Cinder Depths   horns + spikes
          2 Mistfen Marsh   extra layered guard plate       6 Stormreach      wing blades
          3 Sunscar Dunes   sun-disc emblem                 7 Aether Sanctum  halo + orbiting crystals
          4 Frostveil       ice crystals
TONE  = per floor: STR set -> Greatsword + Sword&Shield, DEX set -> Daggers + Bow, INT set -> Staff + Grimoire.
        NO GLOW (same rule as normal gear): accent colour is a plain polished colour, glow stays reserved for skins.
Layout: scene "WeaponFloors", one row per floor (Floor 1 on top), 8 columns. Collections "F<n>_<Weapon>".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/weapon_floors.py", encoding="utf-8").read())
  optional globals before exec:  WF_FLOORS = [1]  (build only those floors)
"""
import os, math, re, bpy, bmesh
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")

# ------------------------------------------------------------------ the 21 gear palettes (m main, d dark, t trim, g accent, k metal, c cape)
P = lambda m, d, t, g, k, c: dict(m=m, d=d, t=t, g=g, k=k, c=c)
SETS7 = {
    1: {"STR": ("Sprout Guard", P((0.36, 0.48, 0.3), (0.16, 0.2, 0.14), (0.62, 0.52, 0.36), (0.6, 1.0, 0.5), (0.55, 0.56, 0.58), (0.36, 0.48, 0.3))),
        "DEX": ("Glade Runner", P((0.3, 0.52, 0.36), (0.14, 0.18, 0.15), (0.88, 0.86, 0.78), (0.6, 1.0, 0.5), (0.6, 0.48, 0.32), (0.4, 0.62, 0.36))),
        "INT": ("Leafbound", P((0.86, 0.84, 0.74), (0.16, 0.2, 0.15), (0.42, 0.62, 0.36), (0.6, 1.0, 0.55), (0.72, 0.62, 0.38), (0.42, 0.6, 0.36)))},
    2: {"STR": ("Bogplate", P((0.3, 0.42, 0.42), (0.1, 0.13, 0.14), (0.6, 0.46, 0.3), (0.35, 1.0, 0.85), (0.5, 0.56, 0.56), (0.24, 0.36, 0.36))),
        "DEX": ("Shadow Strider", P((0.09, 0.1, 0.12), (0.04, 0.04, 0.05), (0.14, 0.42, 0.42), (0.2, 1.0, 0.88), (0.6, 0.66, 0.7), (0.12, 0.3, 0.32))),
        "INT": ("Mistweaver", P((0.36, 0.3, 0.5), (0.1, 0.09, 0.14), (0.55, 0.78, 0.76), (0.7, 0.6, 1.0), (0.6, 0.62, 0.7), (0.26, 0.42, 0.44)))},
    3: {"STR": ("Sunforged", P((0.8, 0.62, 0.36), (0.36, 0.2, 0.12), (0.95, 0.78, 0.34), (1.0, 0.75, 0.3), (0.86, 0.7, 0.4), (0.7, 0.3, 0.18))),
        "DEX": ("Dune Stalker", P((0.78, 0.66, 0.48), (0.3, 0.2, 0.14), (0.64, 0.3, 0.2), (1.0, 0.7, 0.3), (0.86, 0.72, 0.42), (0.7, 0.36, 0.22))),
        "INT": ("Mirage", P((0.9, 0.82, 0.64), (0.2, 0.32, 0.36), (0.95, 0.76, 0.32), (0.4, 0.95, 0.9), (0.3, 0.62, 0.66), (0.24, 0.55, 0.6)))},
    4: {"STR": ("Frost Bastion", P((0.88, 0.9, 0.94), (0.1, 0.11, 0.14), (0.2, 0.36, 0.78), (0.35, 0.78, 1.0), (0.62, 0.66, 0.74), (0.92, 0.93, 0.96))),
        "DEX": ("Rime Duelist", P((0.62, 0.76, 0.9), (0.08, 0.12, 0.2), (0.86, 0.9, 0.96), (0.5, 0.9, 1.0), (0.9, 0.93, 0.97), (0.48, 0.66, 0.86))),
        "INT": ("Glacier", P((0.93, 0.94, 0.97), (0.08, 0.09, 0.14), (0.92, 0.72, 0.3), (0.4, 0.82, 1.0), (0.22, 0.4, 0.82), (0.22, 0.4, 0.82)))},
    5: {"STR": ("Obsidian", P((0.14, 0.13, 0.14), (0.06, 0.05, 0.06), (0.3, 0.27, 0.26), (1.0, 0.48, 0.08), (0.42, 0.4, 0.4), (0.09, 0.08, 0.09))),
        "DEX": ("Ashrunner", P((0.12, 0.1, 0.1), (0.05, 0.04, 0.04), (0.36, 0.2, 0.14), (1.0, 0.45, 0.1), (0.45, 0.4, 0.38), (0.14, 0.1, 0.1))),
        "INT": ("Ember Sage", P((0.5, 0.06, 0.08), (0.07, 0.05, 0.06), (0.86, 0.6, 0.26), (1.0, 0.42, 0.1), (0.16, 0.12, 0.12), (0.62, 0.08, 0.1)))},
    6: {"STR": ("Tempest", P((0.3, 0.32, 0.38), (0.08, 0.08, 0.12), (0.5, 0.35, 0.85), (0.45, 0.85, 1.0), (0.75, 0.8, 0.88), (0.22, 0.2, 0.42))),
        "DEX": ("Gale Ranger", P((0.82, 0.85, 0.9), (0.1, 0.1, 0.14), (0.4, 0.7, 0.95), (0.5, 0.9, 1.0), (0.75, 0.6, 0.95), (0.5, 0.62, 0.86))),
        "INT": ("Starlight", P((0.24, 0.13, 0.44), (0.06, 0.05, 0.1), (0.86, 0.74, 0.4), (0.8, 0.62, 1.0), (0.62, 0.5, 0.86), (0.42, 0.24, 0.66)))},
    7: {"STR": ("Aether Paladin", P((0.95, 0.95, 0.98), (0.12, 0.12, 0.16), (0.95, 0.78, 0.35), (0.4, 0.92, 1.0), (0.9, 0.78, 0.45), (0.96, 0.96, 0.99))),
        "DEX": ("Spirewalker", P((0.94, 0.95, 0.98), (0.06, 0.06, 0.09), (0.9, 0.76, 0.36), (0.4, 0.92, 1.0), (0.86, 0.88, 0.94), (0.4, 0.92, 1.0))),
        "INT": ("Sovereign", P((0.96, 0.96, 0.99), (0.1, 0.1, 0.16), (0.95, 0.78, 0.35), (0.4, 0.92, 1.0), (0.3, 0.5, 0.95), (0.25, 0.42, 0.9)))},
}
FLOOR_NAMES = {1: "Verdant Glade", 2: "Mistfen Marsh", 3: "Sunscar Dunes", 4: "Frostveil Peaks", 5: "Cinder Depths", 6: "Stormreach Ruins", 7: "Aether Sanctum"}
ORNAMENT = {1: "leaf sprouts", 2: "layered guard", 3: "sun emblem", 4: "ice crystals", 5: "horns + spikes", 6: "wing blades", 7: "halo + orbit crystals"}


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def weapon_palette(p):
    """gear-set palette -> colour table of the base weapon builders (sRGB, metallic). No emission anywhere."""
    m, d, t, g, k = p["m"], p["d"], p["t"], p["g"], p["k"]
    white = (1, 1, 1)
    leather = mix(d, m, 0.30)
    return {
        "steel": (mix(k, white, 0.12), 0.8), "darksteel": (mix(d, k, 0.30), 0.8), "iron": (mix(d, k, 0.18), 0.8), "gold": (t, 0.8),
        "leather": (leather, 0.0), "wood": (mix(d, m, 0.22), 0.0),
        "ember": (g, 0.0), "ruby": (mix(g, d, 0.15), 0.0), "navy": (mix(m, d, 0.25), 0.1), "skyglow": (g, 0.0), "violet": (g, 0.0),
        "arcane": (g, 0.0), "arcane2": (mix(g, white, 0.45), 0.0), "cover": (mix(m, d, 0.45), 0.0), "pages": (mix((0.92, 0.86, 0.70), m, 0.12), 0.0),
        "sigil": (g, 0.0), "ribbon": (p["c"], 0.0), "ink": (mix(d, m, 0.2), 0.0),
        # ornament colours
        "o_main": (m, 0.0), "o_dark": (d, 0.0), "o_trim": (t, 0.8), "o_acc": (g, 0.0), "o_metal": (k, 0.8),
    }


# ------------------------------------------------------------------ load the base builders (class_weapons.py without its run block)
src = open(os.path.join(SCRIPTS, "class_weapons.py"), encoding="utf-8").read()
src = src[:src.index('if __name__ == "__main__" or True:')]
CW = {"__name__": "class_weapons_lib"}
exec(src, CW)
Weapon0 = CW["Weapon"]
CUR = {"prefix": "", "pal": {}, "L": 1, "kind": None}  # state of the build in progress


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def wmaterial(name, prefix=None):
    rgb, metal = CUR["pal"][name]
    mname = f"{prefix or CUR['prefix']}mat_{name}"
    m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(rgb), 1)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = 0.35 if metal else 0.7
    m.diffuse_color = (*lin(rgb), 1)
    return m


# ------------------------------------------------------------------ ornaments (2D designs in (u across, v along the weapon), floor ladder)
def rot2(pts, ang, c=(0, 0)):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]


def leaf2(c, ln, wd, ang):
    pts = []
    n = 6
    for i in range(n + 1):
        t = i / n
        pts.append((wd * math.sin(math.pi * t) ** 0.8, ln * t))
    for i in range(n - 1, 0, -1):
        t = i / n
        pts.append((-wd * math.sin(math.pi * t) ** 0.8, ln * t))
    return [(x + c[0], y + c[1]) for x, y in rot2(pts, ang)]


def star2(c, r_out, r_in, n):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi / 2 + i * math.pi / n
        pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return pts


def ring2(c, r, w, n=18):
    """annulus as a list of quads (each an outline)"""
    out = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        out.append([(c[0] + r * math.cos(a0), c[1] + r * math.sin(a0)), (c[0] + r * math.cos(a1), c[1] + r * math.sin(a1)),
                    (c[0] + (r - w) * math.cos(a1), c[1] + (r - w) * math.sin(a1)), (c[0] + (r - w) * math.cos(a0), c[1] + (r - w) * math.sin(a0))])
    return out


WING6 = 0.72  # floor 6 wing size factor (user 2026-12-04: wings a bit smaller on every floor-6 weapon)


def ornament(L, a):
    """returns [("prism", colour, outline, thick_scale)] + [("gem", colour, centre2D, (ru, rt, rv))] for floor L.
    a: c=(u, v) anchor on the weapon (guard / crown / riser), span = half width of the guard, s = size factor."""
    cu, cv = a["c"]
    sp, s = a["span"], a["s"]
    items = []
    P_ = lambda col, pts, th=1.0: items.append(("prism", col, pts, th))
    G_ = lambda col, c, r: items.append(("gem", col, c, r))
    if L == 1:  # leaf sprouts: a leaf on each guard tip + a bud above the centre
        for sg in (-1, 1):
            P_("o_acc", leaf2((cu + sg * sp * 0.78, cv + 0.015 * s), 0.17 * s, 0.045 * s, -sg * math.radians(55)))
        P_("o_acc", leaf2((cu, cv + 0.05 * s), 0.19 * s, 0.05 * s, 0.0))
        P_("o_main", leaf2((cu, cv + 0.05 * s), 0.12 * s, 0.03 * s, 0.0), 1.6)
    elif L == 2:  # a second, layered guard plate under the first + a trim band
        P_("o_dark", [(cu - sp * 0.95, cv - 0.01 * s), (cu + sp * 0.95, cv - 0.01 * s), (cu + sp * 0.62, cv - 0.10 * s), (cu, cv - 0.14 * s), (cu - sp * 0.62, cv - 0.10 * s)], 1.5)
        P_("o_trim", [(cu - sp * 0.80, cv - 0.045 * s), (cu + sp * 0.80, cv - 0.045 * s), (cu + sp * 0.74, cv - 0.065 * s), (cu - sp * 0.74, cv - 0.065 * s)], 1.9)
        G_("o_acc", (cu, cv - 0.05 * s), (0.03 * s, 0.03 * s, 0.03 * s))
    elif L == 3:  # sun-disc emblem (12 points) with a gem
        P_("o_trim", star2((cu, cv + 0.02 * s), 0.17 * s, 0.11 * s, 12), 1.5)
        P_("o_dark", star2((cu, cv + 0.02 * s), 0.095 * s, 0.075 * s, 12), 2.2)
        G_("o_acc", (cu, cv + 0.02 * s), (0.045 * s, 0.035 * s, 0.045 * s))
    elif L == 4:  # ice crystals: a cluster of shards rising from the guard + one on each tip
        for sg in (-1, 1):
            G_("o_acc", (cu + sg * sp * 0.60, cv + 0.12 * s), (0.028 * s, 0.022 * s, 0.13 * s))
            G_("o_acc", (cu + sg * sp * 0.30, cv + 0.09 * s), (0.022 * s, 0.018 * s, 0.09 * s))
            G_("o_acc", (cu + sg * sp * 0.97, cv + 0.03 * s), (0.020 * s, 0.016 * s, 0.07 * s))
        G_("o_acc", (cu, cv + 0.16 * s), (0.034 * s, 0.026 * s, 0.17 * s))
        P_("o_metal", [(cu - sp * 0.8, cv - 0.01 * s), (cu + sp * 0.8, cv - 0.01 * s), (cu + sp * 0.5, cv + 0.035 * s), (cu - sp * 0.5, cv + 0.035 * s)], 1.5)
    elif L == 5:  # horns curling up from the guard + short spikes + tattered tail
        for sg in (-1, 1):
            horn = [(cu + sg * sp * 0.30, cv + 0.01 * s), (cu + sg * sp * 0.95, cv + 0.02 * s), (cu + sg * sp * 1.12, cv + 0.17 * s), (cu + sg * sp * 1.02, cv + 0.34 * s),
                    (cu + sg * sp * 0.88, cv + 0.19 * s), (cu + sg * sp * 0.60, cv + 0.09 * s)]
            P_("o_dark", horn if sg > 0 else list(reversed(horn)), 1.7)
            tipc = [(cu + sg * sp * 1.02, cv + 0.34 * s), (cu + sg * sp * 0.97, cv + 0.25 * s), (cu + sg * sp * 1.08, cv + 0.24 * s)]
            P_("o_acc", tipc if sg > 0 else list(reversed(tipc)), 1.9)
            P_("o_metal", [(cu + sg * sp * 0.15, cv + 0.02 * s), (cu + sg * sp * 0.30, cv + 0.02 * s), (cu + sg * sp * 0.22, cv + 0.16 * s)] if sg > 0 else
               [(cu + sg * sp * 0.30, cv + 0.02 * s), (cu + sg * sp * 0.15, cv + 0.02 * s), (cu + sg * sp * 0.22, cv + 0.16 * s)], 1.4)
        P_("o_main", [(cu - 0.03 * s, cv - 0.02 * s), (cu + 0.03 * s, cv - 0.02 * s), (cu + 0.05 * s, cv - 0.22 * s), (cu + 0.01 * s, cv - 0.18 * s), (cu - 0.02 * s, cv - 0.27 * s),
                       (cu - 0.05 * s, cv - 0.19 * s)], 1.2)
    elif L == 6:  # wing blades: three swept feathers on each side behind the guard
        for sg in (-1, 1):
            for k_, (ln, ang, off) in enumerate(((0.62, 12, 0.0), (0.52, 32, 0.0), (0.40, 52, 0.0))):
                x0 = cu + sg * sp * 0.20
                ln *= WING6
                f = [(0.0, 0.0), (sg * ln * s, 0.0), (sg * (ln + 0.10 * WING6) * s, -0.045 * s * WING6), (sg * ln * s * 0.96, -0.10 * s * WING6), (0.0, -0.065 * s * WING6)]
                f = rot2(f, sg * math.radians(ang))
                pts = [(x0 + x, cv + 0.01 * s + y) for x, y in f]
                P_("o_metal" if k_ != 1 else "o_main", pts if sg > 0 else list(reversed(pts)), 1.3 + 0.3 * k_)
        G_("o_acc", (cu, cv + 0.02 * s), (0.04 * s, 0.03 * s, 0.05 * s))
    elif L == 7:  # halo + orbiting crystals
        for q in ring2((cu, cv + 0.20 * s), 0.30 * s, 0.035 * s, 20):
            P_("o_trim", q, 1.3)
        for i in range(5):
            ang = math.radians(90 + 72 * i)
            G_("o_acc", (cu + 0.30 * s * math.cos(ang), cv + 0.20 * s + 0.30 * s * math.sin(ang)), (0.028 * s, 0.022 * s, 0.07 * s))
        G_("o_acc", (cu, cv + 0.20 * s), (0.04 * s, 0.03 * s, 0.07 * s))
        for sg in (-1, 1):
            P_("o_metal", leaf2((cu + sg * sp * 0.5, cv + 0.02 * s), 0.30 * s, 0.05 * s, -sg * math.radians(70)), 1.3)
    return items


# ------------------------------------------------------------------ extras hook: runs inside Weapon.finish() of the base builders
ANCHORS = {  # (u, v) anchor, half span, size factor, face planes (y) for flat ornaments
    "Greatsword": dict(c=(0.0, 0.27), span=0.34, s=1.0, faces=(-0.040, 0.040)),
    "Sword": dict(c=(0.0, 0.07), span=0.19, s=0.55, faces=(-0.030, 0.030)),
    "Shield": dict(c=(0.0, 0.30), span=0.26, s=0.75, faces=(-0.062,)),
    "DaggerR": dict(c=(0.0, 0.215), span=0.11, s=0.33, faces=(-0.022, 0.022)),
    "DaggerL": dict(c=(0.0, 0.215), span=0.11, s=0.33, faces=(-0.022, 0.022)),
    "Staff": dict(c=(0.0, 1.29), span=0.25, s=0.95, faces=(-0.012, 0.012)),
    "GrimoireBack": dict(c=(-0.10, 0.16), span=0.12, s=0.42, faces=(0.046,)),
}


class Weapon(Weapon0):
    def __init__(self, name, ox, pivot=(0.0, 0.0, 0.0)):
        self.base_name = name
        super().__init__(CUR["prefix"] + name, ox, pivot)

    def finish(self):
        a = ANCHORS.get(self.base_name)
        if a and CUR["L"]:
            for kind, col, geo, th in ornament(CUR["L"], a):
                if kind == "prism":  # flat plate on every face plane of the weapon (both sides of a blade, only the front of a shield)
                    t2 = 0.020 * a["s"] * th
                    for fy in a["faces"]:
                        self.prism(col, geo, fy, fy + t2) if fy > 0 else self.prism(col, geo, fy - t2, fy)
                else:  # gem: centred on the weapon's own plane (one copy)
                    fy = a["faces"][0] if len(a["faces"]) == 1 else 0.0
                    self.gem(col, (geo[0], fy, geo[1]), th, segs=5, rings=3)
        return super().finish()


CW["Weapon"] = Weapon
CW["material"] = wmaterial

# ------------------------------------------------------------------ the Bow (module-level script: patched source)
BOW_SRC = open(os.path.join(SCRIPTS, "bow_lowpoly.py"), encoding="utf-8").read()


def bow_extras(L, LIMB):
    """Per-floor ornaments laid along BOTH limbs of the bow (bow plane = YZ, thickness X). Returns ornament-style items."""
    out = []
    n = len(LIMB)

    def at(t):
        i = max(1, min(n - 2, int(t * (n - 1))))
        c = LIMB[i]
        T = (LIMB[i + 1] - LIMB[i - 1]).normalized()
        return c, T, Vector((T.y, -T.x))

    def both(col, pts, th=1.3):  # mirrored onto the lower limb
        out.append(("prism", col, [tuple(q) for q in pts], th))
        out.append(("prism", col, [(q[0], -q[1]) for q in pts], th))

    def blade(c, d, ln, wd, col, th=1.3, mid=0.45):  # diamond leaf / shard / spike pointing along d
        pp = Vector((-d.y, d.x))
        both(col, [c, c + d * ln * mid + pp * wd, c + d * ln, c + d * ln * mid - pp * wd], th)

    def band(c, T, N, wd, ln, col, th=1.6):  # wrap plate across the limb
        both(col, [c - N * wd - T * ln, c + N * wd - T * ln, c + N * wd + T * ln, c - N * wd + T * ln], th)

    if L == 1:  # leafy vine: wrap bands + leaves alternating sides
        for k, t in enumerate((0.22, 0.38, 0.54, 0.70, 0.84)):
            c, T, N = at(t)
            band(c, T, N, 0.058 - 0.02 * t, 0.010, "o_main")
            sg = 1 if k % 2 == 0 else -1
            blade(c + N * sg * 0.03, (N * sg * 0.75 + T * 0.65).normalized(), 0.15 - 0.03 * t, 0.045, "o_acc")
            blade(c - N * sg * 0.03, (-N * sg * 0.6 + T * 0.8).normalized(), 0.10, 0.03, "o_acc")
    elif L == 2:  # layered armour plates stepping up the limb + a trim stripe on each
        for k, t in enumerate((0.14, 0.28, 0.42, 0.56, 0.70)):
            c, T, N = at(t)
            band(c, T, N, 0.080 - 0.030 * t, 0.040, "o_metal", 2.2)
            band(c + T * 0.010, T, N, 0.086 - 0.030 * t, 0.009, "o_acc", 2.8)
            band(c - T * 0.030, T, N, 0.072 - 0.030 * t, 0.006, "o_dark", 2.6)
        c, T, N = at(0.88)
        band(c, T, N, 0.04, 0.03, "o_metal", 1.8)
    elif L == 3:  # sun discs on the limbs + gold caps
        for t, r in ((0.30, 0.075), (0.60, 0.058)):
            c, T, N = at(t)
            out.append(("prism", "o_trim", star2((c.x, c.y), r, r * 0.66, 12), 1.5))
            out.append(("prism", "o_trim", star2((c.x, -c.y), r, r * 0.66, 12), 1.5))
            out.append(("prism", "o_dark", star2((c.x, c.y), r * 0.55, r * 0.45, 12), 2.2))
            out.append(("prism", "o_dark", star2((c.x, -c.y), r * 0.55, r * 0.45, 12), 2.2))
        for t in (0.18, 0.45, 0.78):
            c, T, N = at(t)
            band(c, T, N, 0.055 - 0.02 * t, 0.012, "o_acc")
    elif L == 4:  # ice shard clusters bursting out of the limbs
        for t in (0.20, 0.40, 0.60, 0.80):
            c, T, N = at(t)
            for sg in (1, -1):
                for ang, ln in ((0.0, 0.17), (0.55, 0.12), (-0.55, 0.12)):
                    d = (N * sg * math.cos(ang) + T * math.sin(ang)).normalized()
                    blade(c + N * sg * 0.02, d, ln * (1.1 - 0.35 * t), 0.022, "o_acc", 1.2, 0.35)
        for t in (0.30, 0.65):
            c, T, N = at(t)
            band(c, T, N, 0.056 - 0.02 * t, 0.012, "o_metal")
    elif L == 5:  # curved horns / spikes along the back + ember bands
        for t in (0.20, 0.36, 0.52, 0.68, 0.82):
            c, T, N = at(t)
            blade(c + N * 0.02, (N * 0.7 + T * 0.7).normalized(), 0.27 - 0.08 * t, 0.034, "o_metal", 1.8, 0.30)
            blade(c + N * 0.02, (N * 0.7 + T * 0.7).normalized(), 0.27 - 0.08 * t, 0.014, "o_acc", 2.4, 0.30)
            blade(c - N * 0.02, (-N * 0.8 + T * 0.6).normalized(), 0.13, 0.024, "o_metal", 1.6, 0.30)
        for t in (0.28, 0.60):
            c, T, N = at(t)
            band(c, T, N, 0.056 - 0.02 * t, 0.010, "o_acc")
        c, T, N = at(0.93)
        blade(c, T, 0.10, 0.03, "o_acc", 1.5, 0.3)
    elif L == 6:  # swept feather blades on each limb, trailing back toward the grip
        for t in (0.20, 0.36, 0.52):
            c, T, N = at(t)
            for k, (ln, sw) in enumerate(((0.30, 0.55), (0.24, 0.80), (0.18, 1.05))):
                d = (N * math.cos(sw) - T * math.sin(sw)).normalized()
                blade(c, d, ln * WING6 * (1.15 - 0.45 * t), 0.045 * WING6, "o_metal" if k != 1 else "o_main", 1.2 + 0.3 * k, 0.5)
        c, T, N = at(0.80)
        blade(c, T, 0.12, 0.035, "o_main", 1.4)
    elif L == 7:  # small halos round each limb + orbiting crystals
        for t in (0.34, 0.66):
            c, T, N = at(t)
            for q in ring2((c.x, c.y), 0.11 - 0.02 * t, 0.020, 16):
                out.append(("prism", "o_trim", q, 1.4))
            for q in ring2((c.x, -c.y), 0.11 - 0.02 * t, 0.020, 16):
                out.append(("prism", "o_trim", q, 1.4))
            for k in range(4):
                ang = math.radians(45 + 90 * k)
                r = 0.11 - 0.02 * t
                for zs in (1, -1):
                    cc = Vector((c.x + r * math.cos(ang), zs * (c.y + r * math.sin(ang))))
                    d = Vector((math.cos(ang), zs * math.sin(ang)))
                    both_pts = [cc, cc + d * 0.04 + Vector((-d.y, d.x)) * 0.018, cc + d * 0.11, cc + d * 0.04 - Vector((-d.y, d.x)) * 0.018]
                    out.append(("prism", "o_acc", [tuple(q) for q in both_pts], 1.2))
        for t in (0.18, 0.50, 0.82):
            c, T, N = at(t)
            band(c, T, N, 0.055 - 0.02 * t, 0.010, "o_acc")
    return out


def build_bow(prefix, p, L, ox, oy):
    pal = weapon_palette(p)
    col = {  # bow_lowpoly COL keys -> floor palette (+ ornament keys)
        "limb": mix(p["m"], p["d"], 0.35), "inlay": p["g"], "silver": mix(p["k"], (1, 1, 1), 0.1), "leather": mix(p["d"], p["m"], 0.3),
        "crystal": mix(p["g"], (1, 1, 1), 0.35), "string": mix(p["k"], (1, 1, 1), 0.7),
        "o_main": p["m"], "o_dark": p["d"], "o_trim": p["t"], "o_acc": p["g"], "o_metal": p["k"],
    }
    s = BOW_SRC
    s = re.sub(r"COL = \{.*?\n\}\n", "COL = %r\n" % (col,), s, count=1, flags=re.S)
    s = s.replace('COLL = "Bow"', 'COLL = %r' % (prefix + "Bow",)).replace("OFFSET_X = 8.0", "OFFSET_X = %r" % (ox,))
    s = s.replace('"Bow_" + name', '%r + name' % (prefix + "Bow_",))
    s = s.replace('if name in ("inlay", "crystal"):', "if False:")  # no glow
    s = s.replace('print("[BOW]', 'pass  # print("[BOW]')
    ns = {"__name__": "bow_lib"}
    exec(s, ns)
    # ornament on the riser (bow plane = YZ: u = Y across / toward the archer, v = Z along the limbs)
    a = dict(c=(0.0, 0.0), span=0.12, s=0.62)
    bms = {}
    riser_orn = [] if L == 6 else ornament(L, a)  # floor 6: no wings on the riser (user 2026-12-03), only the limb feathers
    for kind, c_, geo, th in riser_orn + bow_extras(L, ns["LIMB"]):
        bm = bms.setdefault(c_, bmesh.new())
        if kind == "prism":
            t = 0.012 * 0.42 * th
            pts = [(u, v) for u, v in geo]
            f = [bm.verts.new((-t, u, v)) for u, v in pts]
            b = [bm.verts.new((t, u, v)) for u, v in pts]
            bm.faces.new(f)
            bm.faces.new(list(reversed(b)))
            n = len(pts)
            for i in range(n):
                bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
        else:
            g = bmesh.ops.create_uvsphere(bm, u_segments=5, v_segments=3, radius=1.0)
            for v in g["verts"]:
                v.co = Vector((v.co.x * th[1], v.co.y * th[0] + geo[0], v.co.z * th[2] + geo[1]))
    for i, (c_, bm) in enumerate(bms.items()):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ns["make"]("Orn_" + c_, c_ if c_ in col else "o_acc", bm)
    coll = bpy.data.collections[prefix + "Bow"]
    for ob in coll.objects:
        ob.location.y += oy
    return coll


# ------------------------------------------------------------------ the Spear (Galewind Spear base, user 2026-12-04: "the spear too!")
SPEAR_SRC = open(os.path.join(SCRIPTS, "spear_lowpoly.py"), encoding="utf-8").read()


SPEAR_SHAPE = {  # per floor: (head length x, head width x, head ornament size, shaft ornament size) - every floor reads differently (user 2026-12-04)
    1: (1.10, 0.78, 0.85, 0.40), 2: (1.10, 0.78, 0.85, 0.42), 3: (1.10, 0.78, 0.85, 0.42), 4: (1.10, 0.78, 0.85, 0.40),
    5: (1.10, 0.78, 0.85, 0.45), 6: (1.10, 0.78, 0.80, 0.42), 7: (1.10, 0.78, 0.80, 0.42),
}


def build_spear(prefix, p, L, ox, oy):
    """spear_lowpoly.py re-coloured with the floor's DEX palette (no emission) + the floor ornament on the head's socket (both faces)."""
    col = {
        "steel": mix(p["k"], (1, 1, 1), 0.12) if L not in (1, 4) else (mix(p["m"], (1, 1, 1), 0.28) if L == 1 else mix(p["m"], p["d"], 0.18)),
        "gold": p["t"], "wood": mix(p["d"], p["m"], 0.22), "wrap": mix(p["d"], p["m"], 0.30),
        "jade": p["g"], "cloth": p["c"], "clothDark": mix(p["c"], p["d"], 0.5),
    }
    s = SPEAR_SRC
    s = re.sub(r"COL = \{.*?\n\}\n", "COL = %r\n" % (col,), s, count=1, flags=re.S)
    s = s.replace('COLL = "Spear"', "COLL = %r" % (prefix + "Spear",)).replace("OFFSET_X = 7.0", "OFFSET_X = %r" % (ox,))
    s = s.replace('"Spear_" + colname', "%r + colname" % (prefix + "Spear_",))
    s = s.replace('if name == "jade":', "if False:")  # no glow
    LM, WM, HS, SS = SPEAR_SHAPE[L]
    s = s.replace("HL = 0.62", "HL = %r" % (0.62 * LM,))
    s = s.replace("(0.50, 0.066, 0.017), (0.57, 0.032, 0.012)]", "(0.50, 0.066, 0.017), (0.57, 0.032, 0.012)]\nprof = [(z * %r, w * %r, t) for z, w, t in prof]" % (LM, WM))
    s = s.replace('bpy.data.materials.get("SP_" + name) or bpy.data.materials.new("SP_" + name)',
                  "bpy.data.materials.get(%r + name) or bpy.data.materials.new(%r + name)" % (prefix + "SP_", prefix + "SP_"))
    s = s.replace('print("[SPEAR]', 'pass  # print("[SPEAR]')
    ns = {"__name__": "spear_lib"}
    exec(s, ns)
    # ornament: socket anchor (u across the blade = X, v along the spear = Z), flat plates on both faces of the head (Y)
    a = dict(c=(0.0, ns["HEAD_BASE"] - 0.02), span=0.115, s=HS)
    a2 = dict(c=(0.0, 0.30), span=0.07, s=SS)  # a second, smaller ornament set on the shaft (above the lower grip)
    faces = (-0.050, 0.050)
    bms = {}
    for kind, c_, geo, th in ornament(L, a) + ornament(L, a2):
        bm = bms.setdefault(c_, bmesh.new())
        if kind == "prism":
            t2 = 0.020 * 0.5 * th
            for fy in faces:
                y0, y1 = (fy, fy + t2) if fy > 0 else (fy - t2, fy)
                f = [bm.verts.new((u, y0, v)) for u, v in geo]
                b = [bm.verts.new((u, y1, v)) for u, v in geo]
                bm.faces.new(f)
                bm.faces.new(list(reversed(b)))
                n = len(geo)
                for i in range(n):
                    bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
        else:
            g = bmesh.ops.create_uvsphere(bm, u_segments=5, v_segments=3, radius=1.0)
            for v in g["verts"]:
                v.co = Vector((v.co.x * th[0] + geo[0], v.co.y * th[1], v.co.z * th[2] + geo[1]))
    CUR["pal"] = weapon_palette(p)
    coll = bpy.data.collections[prefix + "Spear"]
    for c_, bm in bms.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(prefix + "Spear_" + c_)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(prefix + "Spear_" + c_, me)
        coll.objects.link(ob)
        ob.data.materials.append(wmaterial(c_, prefix + "SP_"))
        for pl in ob.data.polygons:
            pl.use_smooth = False
        ob.location = (ox, 0, 0)
    for ob in coll.objects:
        ob.location.y += oy
    return coll


# ------------------------------------------------------------------ scene + build
SC = bpy.data.scenes.get("WeaponFloors") or bpy.data.scenes.new("WeaponFloors")
bpy.context.window.scene = SC
for ob in list(SC.objects):
    if ob.name.startswith("F") and "_" in ob.name:
        pass


def place(coll, oy):
    for ob in coll.objects:
        ob.location.y += oy


def move_to_scene(coll):
    for sc in bpy.data.scenes:
        if coll.name in sc.collection.children:
            sc.collection.children.unlink(coll)
    if coll.name not in SC.collection.children:
        SC.collection.children.link(coll)


# (user 2026-12-08) every floor greatsword has a blade twice as wide; the guard grows a little, grip and pommel do not.
GS_BLADE_WIDE = globals().get("GS_BLADE_WIDE", 2.0)


def widen_greatsword(coll, f):
    if f == 1.0:
        return
    k = CW["GREATSWORD_SCALE"]
    half = 0.130 * k
    guard = 1 + (f - 1) * 0.4
    for ob in coll.objects:
        blade = ob.data.materials[0].name.split("_mat_")[-1] in ("steel", "ember")  # only the blade and its groove use these
        for v in ob.data.vertices:
            x, y, z = v.co
            zz, ax = z / k, abs(x)
            if blade or zz > 0.5:  # blade from its very root, the back teeth and anything riding on it
                nx = ax * f if ax <= half + 1e-4 else half * f + (ax - half) * 1.25
                v.co.x = math.copysign(nx, x)
                v.co.y = y * (1 + (f - 1) * 0.2)
            elif zz > 0.20 and ax > 0.06 * k:  # guard and its ornaments
                v.co.x = math.copysign(0.06 * k + (ax - 0.06 * k) * guard, x)
        ob.data.update()


COLS = {"Greatsword": 0.0, "Sword": 1.3, "Shield": 2.2, "DaggerR": 3.2, "DaggerL": 3.6, "Bow": 4.8, "Staff": 6.0, "GrimoireBack": 7.3, "Spear": 9.0}
ROW = 3.2
NINJA_ROLES = {"flat": "navy", "edge": "steel", "spine": "o_dark", "fit": "gold", "wrap": "iron", "cross": "leather", "venom": "ember"}
floors = globals().get("WF_FLOORS") or [1, 2, 3, 4, 5, 6, 7]
built = {}
for fl in floors:
    oy = -(fl - 1) * ROW
    for stat, (sname, pal0) in SETS7[fl].items():
        CUR["pal"] = weapon_palette(pal0)
        CUR["L"] = fl
        prefix = f"F{fl}{stat[0]}_"
        CUR["prefix"] = prefix
        if stat == "STR":
            CW["greatsword"](COLS["Greatsword"])
            widen_greatsword(bpy.data.collections[prefix + "Greatsword"], GS_BLADE_WIDE)
            CW["sword"](COLS["Sword"])
            CW["shield"](COLS["Shield"])
        elif stat == "DEX":
            CW["dagger"]("DaggerR", COLS["DaggerR"], +1, NINJA_ROLES)
            CW["dagger"]("DaggerL", COLS["DaggerL"], -1, NINJA_ROLES)
            build_bow(prefix, pal0, fl, COLS["Bow"], 0.0)
            build_spear(prefix, pal0, fl, COLS["Spear"], 0.0)  # DEX line (light + fast, wind spear)
        else:
            CW["staff"](COLS["Staff"])
            CW["grimoire_back"](COLS["GrimoireBack"])
            CW["grimoire_front"](COLS["GrimoireBack"], CW["GRIMOIRE_OPEN"])
        for c in list(bpy.data.collections):
            if c.name.startswith(prefix):
                place(c, oy)
                move_to_scene(c)
                built[c.name] = len(c.objects)
bpy.context.view_layer.update()
print("[WeaponFloors] built:", built)
