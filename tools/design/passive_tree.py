"""Aetherspire PASSIVE TREE v1 - data + balance proof (user 2026-12-02).

Design (docs/claude-memory/design-decisions.md):
  * start in the centre, 1 point / 2 levels + 1 per floor boss = 57 points
  * 3 corners STR (top) / DEX (lower right) / INT (lower left), each with offence + defence + speed
  * 5 elements: Physical, Fire, Thunder, Wind, Frost
      - ELEMENT RING: ring 1 touches the start -> any element costs 1 point
      - ELEMENT POCKETS: every wedge has a "foreign" element node in its own flavour (e.g. DEX fire = fire + crit)
      - CONVERSION: weapon Mastery notables convert physical damage into an element
  * 8 weapons, one 45-degree WEDGE each. Every wedge has the SAME graph shape -> equal distances by construction.
    Wedges are linked on rings 3 and 5 (hybrid paths). Weapon Mastery cluster on ring 6, Keystone on ring 7.
  * small nodes ~10 "power units" (PU), notables ~30, mastery notable ~35, attribute nodes 0 PU (+5 STR/DEX/INT,
    the player chooses which when allocating), keystones 0 PU (rule changers, judged by hand).

Balance proof: each weapon gets a RELEVANCE profile (how much each stat helps that weapon). A greedy optimiser spends
20 / 40 / 57 points for that weapon (best relevant PU per point, whole paths) and reports the power reached.
Pass = every weapon within +-10 % of the average at every budget.

Outputs: docs/passive_tree.json, docs/passive_tree.png, tools/sheets/tables.json tabs
"Passive Tree (แผน)" + "Passive Balance (แผน)".
    python tools/design/passive_tree.py
"""
import heapq
import json
import math
import os
from collections import defaultdict

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT_JSON = os.path.join(ROOT, "docs", "passive_tree.json")
OUT_PNG = os.path.join(ROOT, "docs", "passive_tree.png")
TABLES = os.path.join(ROOT, "tools", "sheets", "tables.json")

# ---------------------------------------------------------------- stats: label, unit, PU per unit, group
STATS = {
    "phys": ("Physical damage", "%", 1.0, "off"), "fire": ("Fire damage", "%", 1.0, "off"),
    "thunder": ("Thunder damage", "%", 1.0, "off"), "wind": ("Wind damage", "%", 1.0, "off"),
    "frost": ("Frost damage", "%", 1.0, "off"), "elem": ("Elemental damage", "%", 1.0, "off"),
    "melee": ("Melee damage", "%", 1.0, "off"), "proj": ("Projectile damage", "%", 1.0, "off"),
    "spell": ("Spell damage", "%", 1.0, "off"), "orb": ("Orb damage", "%", 1.0, "off"),
    "area": ("Area damage", "%", 1.0, "off"), "dot": ("Damage over time", "%", 1.0, "off"),
    "ailment": ("Status chance (Burn/Shock/Chill/Bleed)", "%", 1.0, "off"), "pen": ("Armour / resist penetration", "%", 2.0, "off"),
    "crit": ("Crit chance", "% pts", 6.0, "off"), "critdmg": ("Crit damage", "%", 0.8, "off"),
    "as": ("Attack speed", "%", 2.5, "spd"), "cast": ("Cast speed", "%", 2.5, "spd"),
    "speed": ("Attack & cast speed", "%", 2.5, "spd"),  # generic speed nodes help every weapon equally
    "ms": ("Move speed", "%", 2.5, "spd"), "cdr": ("Cooldown reduction", "%", 3.0, "spd"),
    "hp": ("Max HP", "%", 1.25, "def"), "def": ("Defense", "%", 0.8, "def"), "eva": ("Evasion", "%", 0.8, "def"),
    "ward": ("Aether Ward", "%", 0.8, "def"), "block": ("Block chance", "% pts", 4.0, "def"),
    "res": ("Elemental resistance", "%", 1.0, "def"), "mp": ("Max MP", "%", 0.5, "spd"),
}
for w in ("GS", "SP", "XB", "BW", "DG", "ST", "OR", "SH"):
    STATS["w_" + w] = (w + " weapon damage", "%", 1.0, "off")

# ---------------------------------------------------------------- the 8 weapons / wedges
WEAPONS = [  # code, angle, name TH, name EN, native element, attack stat, speed stat, style stats, defence (primary, secondary), foreign pocket element
    ("GS", -90, "ดาบใหญ่", "Greatsword", "fire", "melee", "as", ("area", "phys"), ("def", "hp"), "thunder"),
    ("SP", -45, "หอก", "Spear", "wind", "melee", "as", ("critdmg", "phys"), ("def", "eva"), "frost"),
    ("XB", 0, "หน้าไม้", "Crossbow", "phys", "proj", "as", ("pen", "critdmg"), ("eva", "def"), "fire"),
    ("BW", 45, "ธนู", "Bow", "thunder", "proj", "as", ("crit", "critdmg"), ("eva", "hp"), "frost"),
    ("DG", 90, "ดาบคู่สั้น", "Daggers", "phys", "melee", "as", ("ailment", "dot"), ("eva", "ward"), "fire"),
    ("ST", 135, "คทา", "Staff", "frost", "spell", "cast", ("area", "spell"), ("ward", "hp"), "thunder"),
    ("OR", 180, "Summoner Orb", "Summoner", "elem", "orb", "cast", ("orb", "crit"), ("ward", "eva"), "wind"),
    ("SH", 225, "ดาบโล่", "Sword & Shield", "phys", "melee", "as", ("block", "phys"), ("def", "ward"), "wind"),
]
CORNER = {"STR": -90, "DEX": 30, "INT": 150}

# notable / keystone names per wedge: ring-4 notable, ring-6 defence notable, mastery notable (+ conversion), keystone
NAMES = {
    "GS": ("Ember Might", "Iron Hearth", "Cinder Edge", ("Unbreakable", "+30% HP, +40% Defense, -10% move & attack speed")),
    "SP": ("Gale Thrust", "Windguard", "Piercing Gale", ("Wind Walker", "+1% damage per 1% move speed above base")),
    "XB": ("Bolt Breaker", "Steady Stance", "Siege Bolt", ("Deadeye", "Projectiles always pierce; -20% attack speed")),
    "BW": ("Storm Volley", "Fleetfoot", "Thunder Arrow", ("Glass Edge", "Crit damage x2, -40% max HP")),
    "DG": ("Venom Dance", "Shadow Veil", "Hemorrhage", ("Shadow Step", "After a dash your next hit always crits")),
    "ST": ("Frostbloom", "Aether Mantle", "Glacial Focus", ("Aether Heart", "50% of damage taken hits MP first")),
    "OR": ("Orbital Chorus", "Warding Orbs", "Twin Satellites", ("Legion", "+2 orbs, each orb deals -35% damage")),
    "SH": ("Bulwark Strike", "Sanctified Wall", "Shield Bash", ("Holy Bulwark", "Block also works against spells")),
}
CONVERT = {"GS": "fire", "SP": "wind", "XB": "pen", "BW": "thunder", "DG": "dot", "ST": "frost", "OR": "elem", "SH": "block"}
GENERIC = ["hp", "res"]
UTIL = ["ms", "cdr", "mp"]

# a typical small-node amount per stat (each ~10 PU)
AMT = {k: round(10 / v[2], 1) for k, v in STATS.items()}
AMT.update({"crit": 1.5, "block": 2.5, "def": 12, "eva": 12, "ward": 12, "critdmg": 12, "mp": 16, "pen": 5})


class Tree:
    def __init__(self):
        self.nodes = {}
        self.edges = set()

    def add(self, nid, kind, ring, deg, stats=None, name="", wedge=None, desc=""):
        self.nodes[nid] = dict(id=nid, kind=kind, ring=ring, deg=deg, stats=stats or {}, name=name, wedge=wedge, desc=desc)
        return nid

    def link(self, a, b):
        self.edges.add(tuple(sorted((a, b))))


def small(stat, mult=1.0):
    return {stat: round(AMT[stat] * mult, 1)}


def build():
    t = Tree()
    t.add("START", "start", 0, 0)
    R = {}
    for wi, (code, ang, th, en, el, atk, spd, style, dfn, foreign) in enumerate(WEAPONS):
        n = lambda tag: f"{code}_{tag}"
        a = ang
        # ring 1 - element ring (1 point from start)
        r1 = t.add(n("r1"), "small", 1, a, small(el), wedge=code)
        t.link("START", r1)
        # ring 2 - attribute + generic
        r2a = t.add(n("r2a"), "attr", 2, a - 9, {}, wedge=code)
        r2b = t.add(n("r2b"), "small", 2, a + 9, small(GENERIC[wi % 2]), wedge=code)
        t.link(r1, r2a); t.link(r1, r2b)
        # ring 3 - style / foreign element pocket (in this wedge's flavour) / defence
        r3a = t.add(n("r3a"), "small", 3, a - 15, small(style[0]), wedge=code)
        r3b = t.add(n("r3b"), "small", 3, a, {**small(foreign), **small(style[0], 0.5)}, wedge=code, desc="element pocket")
        r3c = t.add(n("r3c"), "small", 3, a + 15, small(dfn[0]), wedge=code)
        t.link(r2a, r3a); t.link(r2a, r3b); t.link(r2b, r3b); t.link(r2b, r3c)
        # ring 4 - notable / speed / attribute
        nm = NAMES[code]
        r4a = t.add(n("r4a"), "notable", 4, a - 12, {**small(el, 1.5), **small(style[1], 1.5)}, nm[0], code)
        r4b = t.add(n("r4b"), "small", 4, a + 1, small("speed"), wedge=code)
        r4c = t.add(n("r4c"), "attr", 4, a + 14, {}, wedge=code)
        t.link(r3a, r4a); t.link(r3b, r4b); t.link(r3c, r4c)
        # ring 5
        r5a = t.add(n("r5a"), "small", 5, a - 15, small(atk), wedge=code)
        r5b = t.add(n("r5b"), "small", 5, a, small(dfn[1]), wedge=code)
        r5c = t.add(n("r5c"), "small", 5, a + 15, small(UTIL[wi % 3]), wedge=code)
        t.link(r4a, r5a); t.link(r4a, r5b); t.link(r4b, r5b); t.link(r4c, r5c)
        # ring 6 - weapon mastery cluster + defence notable
        me = t.add(n("m0"), "mastery", 6, a - 8, small("w_" + code), wedge=code)
        m1 = t.add(n("m1"), "mastery", 6.6, a - 14, small(spd), wedge=code)
        m2 = t.add(n("m2"), "mastery", 7.2, a - 10, small("w_" + code), wedge=code)
        m3 = t.add(n("m3"), "mastery", 6.6, a - 1, small(style[0]), wedge=code)
        conv = CONVERT[code]
        mn = t.add(n("mN"), "mnotable", 7.8, a - 6, {"w_" + code: 20, conv: round(AMT[conv] * 1.5, 1)}, nm[2], code,
                   desc=("Converts 30% physical damage to " + conv) if conv in ("fire", "wind", "thunder", "frost", "elem") else "")
        t.link(r5a, me); t.link(r5b, me); t.link(me, m1); t.link(m1, m2); t.link(m2, mn); t.link(me, m3)
        dn = t.add(n("dN"), "notable", 6, a + 13, {"hp": 8, dfn[0]: 18, "res": 6}, nm[1], code)
        t.link(r5c, dn); t.link(r5b, dn)
        # ring 7/8 - keystone
        ks = t.add(n("K"), "keystone", 8.8, a + 3, {}, nm[3][0], code, nm[3][1])
        t.link(mn, ks); t.link(dn, ks)
        R[code] = dict(r3a=r3a, r3c=r3c, r5a=r5a, r5c=r5c)
    # hybrid links between neighbouring wedges (rings 3 and 5)
    codes = [w[0] for w in WEAPONS]
    for i, c in enumerate(codes):
        nx = codes[(i + 1) % len(codes)]
        t.link(R[c]["r3c"], R[nx]["r3a"])
        t.link(R[c]["r5c"], R[nx]["r5a"])
    return t


# ---------------------------------------------------------------- relevance profiles (assumptions, documented)
COMMON = {"hp": 1, "res": 1, "ms": 0.6, "cdr": 0.6, "mp": 0.3, "speed": 1}
PROFILE = {
    "GS": dict(phys=1, fire=1, melee=1, area=1, crit=.5, critdmg=.6, **{"as": .8}, ailment=.4, dot=.3, elem=.5, pen=.5, **{"def": 1, "eva": .3, "ward": .3}),
    "SP": dict(phys=1, wind=1, melee=1, area=.4, crit=.7, critdmg=.8, **{"as": 1}, elem=.5, pen=.6, **{"def": .8, "eva": .8, "ward": .2}),
    "XB": dict(phys=1, proj=1, pen=1, crit=.7, critdmg=.8, **{"as": .8}, area=.4, elem=.3, fire=.3, **{"def": .6, "eva": .8, "ward": .2}),
    "BW": dict(thunder=1, proj=1, crit=1, critdmg=1, **{"as": 1}, elem=.5, phys=.3, ailment=.4, **{"def": .3, "eva": 1, "ward": .3}),
    "DG": dict(phys=1, melee=1, ailment=1, dot=1, crit=.8, critdmg=.6, **{"as": 1}, pen=.4, **{"def": .2, "eva": .8, "ward": .6}),
    "ST": dict(frost=1, spell=1, area=1, cast=1, elem=1, fire=.4, thunder=.4, wind=.4, crit=.5, critdmg=.5, ailment=.4, **{"def": .3, "eva": .3, "ward": 1}),
    "OR": dict(orb=1, elem=1, cast=1, area=.5, crit=.5, critdmg=.5, frost=.6, thunder=.6, wind=.6, fire=.6, spell=.4, **{"def": .3, "eva": .3, "ward": 1}),
    "SH": dict(phys=1, melee=1, **{"as": .8}, crit=.4, critdmg=.4, area=.4, pen=.4, block=1, **{"def": 1, "eva": .1, "ward": .7}),
}
for c, p in PROFILE.items():
    for k, v in COMMON.items():
        p.setdefault(k, v)
    p["w_" + c] = 1


def pu(stats, profile=None):
    out = defaultdict(float)
    for k, v in stats.items():
        val = v * STATS[k][2] * (profile.get(k, 0) if profile is not None else 1)
        out[STATS[k][3]] += val
    return out


def optimise(t, code, budget):
    """greedy: repeatedly buy the reachable path with the best relevant-PU per point"""
    adj = defaultdict(list)
    for a, b in t.edges:
        adj[a].append(b)
        adj[b].append(a)
    prof = PROFILE[code]
    val = {n: sum(pu(d["stats"], prof).values()) for n, d in t.nodes.items()}
    owned = {"START"}
    spent = 0
    while spent < budget:
        # multi-source Dijkstra from the owned set (cost 1 per new node)
        dist, prev = {}, {}
        pq = [(0, o) for o in owned]
        for o in owned:
            dist[o] = 0
        heapq.heapify(pq)
        while pq:
            dcur, u = heapq.heappop(pq)
            if dcur > dist.get(u, 1e9):
                continue
            for v in adj[u]:
                nd = dcur + (0 if v in owned else 1)
                if nd < dist.get(v, 1e9):
                    dist[v], prev[v] = nd, u
                    heapq.heappush(pq, (nd, v))
        best, best_path = 0, None
        for n2, dd in dist.items():
            if n2 in owned or dd > budget - spent or dd == 0:
                continue
            path, cur = [], n2
            while cur not in owned:
                path.append(cur)
                cur = prev[cur]
            gain = sum(val[p] for p in path)
            ratio = gain / len(path)
            if ratio > best:
                best, best_path = ratio, path
        if not best_path:
            break
        owned.update(best_path)
        spent += len(best_path)
    tot = defaultdict(float)
    for n2 in owned:
        for g, v in pu(t.nodes[n2]["stats"], prof).items():
            tot[g] += v
    return tot, owned


def balance(t):
    rows = []
    for budget in (20, 40, 57):
        res = {c: optimise(t, c, budget)[0] for c, *_ in WEAPONS}
        tot = {c: sum(v.values()) for c, v in res.items()}
        avg = sum(tot.values()) / len(tot)
        for c, v in res.items():
            rows.append((budget, c, round(v["off"]), round(v["def"]), round(v["spd"]), round(tot[c]), round((tot[c] / avg - 1) * 100, 1)))
    return rows


# ---------------------------------------------------------------- drawing (from the data)
def font(size, bold=False):
    for f in ("tahomabd.ttf" if bold else "tahoma.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(os.path.join("C:/Windows/Fonts", f), size)
        except OSError:
            pass
    return ImageFont.load_default()


EL_COL = {"fire": (255, 120, 50), "wind": (140, 235, 190), "thunder": (110, 180, 255), "frost": (170, 225, 255),
          "phys": (205, 205, 215), "elem": (220, 160, 255)}


def draw(t):
    W = H = 2500
    C = (W // 2, H // 2 + 60)
    RAD = 105
    img = Image.new("RGB", (W, H), (12, 16, 30))
    glow = Image.new("RGB", (W, H), (12, 16, 30))
    gd = ImageDraw.Draw(glow)
    cols = {"STR": (235, 90, 80), "DEX": (90, 210, 120), "INT": (130, 120, 255)}

    def ccol(deg):
        pts = [(-90, cols["STR"]), (30, cols["DEX"]), (150, cols["INT"]), (270, cols["STR"])]
        d = (deg + 90) % 360 - 90
        for (a0, c0), (a1, c1) in zip(pts, pts[1:]):
            if a0 <= d <= a1:
                k = (d - a0) / (a1 - a0)
                return tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
        return cols["STR"]
    for deg in range(0, 360, 2):
        c = ccol(deg)
        gd.pieslice((C[0] - 1000, C[1] - 1000, C[0] + 1000, C[1] + 1000), deg - 1, deg + 2,
                    fill=tuple(int(12 + (c[i] - 12) * 0.3) for i in range(3)))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(50)), 0.9)
    d = ImageDraw.Draw(img, "RGBA")

    def pos(nd):
        r = nd["ring"] * RAD
        a = math.radians(nd["deg"])
        return (C[0] + r * math.cos(a), C[1] + r * math.sin(a))
    for a, b in t.edges:
        d.line([pos(t.nodes[a]), pos(t.nodes[b])], fill=(210, 200, 170, 120), width=3)
    for nd in t.nodes.values():
        x, y = pos(nd)
        k = nd["kind"]
        col = ccol(nd["deg"])
        el = next((s for s in nd["stats"] if s in EL_COL), None)
        if k == "start":
            d.ellipse((x - 44, y - 44, x + 44, y + 44), fill=(30, 36, 64), outline=(236, 196, 112), width=6)
            d.text((x, y), "START", font=font(22, True), fill=(236, 196, 112), anchor="mm")
        elif k == "keystone":
            r = 26
            d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=(255, 215, 120), outline=(90, 60, 20))
            d.text((x, y + 44), nd["name"], font=font(20, True), fill=(255, 225, 150), anchor="mm")
        elif k in ("notable", "mnotable"):
            r = 20 if k == "notable" else 24
            d.ellipse((x - r, y - r, x + r, y + r), fill=(28, 32, 54), outline=(236, 196, 112) if k == "mnotable" else col, width=5)
            d.text((x, y + r + 16), nd["name"], font=font(17, True), fill=(235, 235, 245), anchor="mm")
        elif k == "attr":
            d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=(180, 180, 200), outline=(30, 30, 40), width=2)
        else:
            r = 10 if k != "mastery" else 11
            fill = EL_COL.get(el, tuple(min(255, c + 60) for c in col))
            d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=(20, 20, 30), width=2)
    for code, ang, th, en, *_ in WEAPONS:
        a = math.radians(ang)
        x, y = C[0] + 10.4 * RAD * math.cos(a), C[1] + 10.4 * RAD * math.sin(a)
        d.text((x, y - 14), th, font=font(30, True), fill=(255, 255, 255), anchor="mm")
        d.text((x, y + 18), en, font=font(20), fill=(200, 205, 225), anchor="mm")
    for nm, ang in CORNER.items():
        a = math.radians(ang)
        x, y = C[0] + 5.2 * RAD * math.cos(a) * 0.35, C[1] + 5.2 * RAD * math.sin(a) * 0.35
    d.text((40, 30), "Aetherspire - Passive Tree v1 (data + balance)", font=font(42, True), fill=(236, 196, 112))
    d.text((40, 86), "8 wedges (one per weapon), identical shape = equal distances · ring 1 = element ring (any element 1 point) ·"
           " ring 6-7 = weapon Mastery · diamonds = Keystones", font=font(22), fill=(210, 215, 235))
    lg = [("circle", (255, 120, 50), "element node (colour = element)"), ("square", (180, 180, 200), "attribute node: +5 STR / DEX / INT (you choose)"),
          ("ring", (235, 235, 245), "notable"), ("gold", (236, 196, 112), "weapon Mastery notable (+conversion)"),
          ("dia", (255, 215, 120), "keystone")]
    for i, (k, col, txt) in enumerate(lg):
        x, y = 50, H - 210 + i * 38
        if k == "circle":
            d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=col)
        elif k == "square":
            d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=col)
        elif k in ("ring", "gold"):
            d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=col, width=5)
        else:
            d.polygon([(x, y - 14), (x + 14, y), (x, y + 14), (x - 14, y)], fill=col)
        d.text((x + 30, y), txt, font=font(22), fill=(225, 228, 240), anchor="lm")
    img.save(OUT_PNG)


def fmt_stats(st):
    out = []
    for k, v in st.items():
        lab, unit = STATS[k][0], STATS[k][1]
        out.append(f"+{v:g}{'%' if unit.startswith('%') else ''} {lab}")
    return ", ".join(out)


if __name__ == "__main__":
    t = build()
    kinds = defaultdict(int)
    for nd in t.nodes.values():
        kinds[nd["kind"]] += 1
    print("nodes", len(t.nodes), dict(kinds), "edges", len(t.edges))
    rows = balance(t)
    for budget in (20, 40, 57):
        print(f"--- {budget} points: weapon  off def spd  total  vs avg")
        for r in rows:
            if r[0] == budget:
                print("   ", r[1:])
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump({"nodes": list(t.nodes.values()), "edges": sorted(t.edges)}, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    draw(t)
    # sheet tabs
    tabs = json.load(open(TABLES, encoding="utf-8"))
    nrows = [["id", "อาวุธ (ลิ่ม)", "ชนิด", "วง", "ชื่อ", "ค่าที่ได้", "หมายเหตุ"]]
    KTH = {"start": "จุดเริ่ม", "small": "โหนดเล็ก", "attr": "Attribute (+5 เลือก STR/DEX/INT)", "notable": "Notable",
           "mastery": "Mastery", "mnotable": "Mastery Notable", "keystone": "Keystone"}
    for nd in sorted(t.nodes.values(), key=lambda n: (str(n["wedge"]), n["ring"])):
        nrows.append([nd["id"], nd["wedge"] or "-", KTH[nd["kind"]], nd["ring"], nd["name"],
                      fmt_stats(nd["stats"]) if nd["kind"] != "attr" else "+5 STR / DEX / INT (ผู้เล่นเลือก)", nd["desc"]])
    tabs["Passive Tree (แผน)"] = {"note": "Passive tree v1 (2026-12-02) generated by tools/design/passive_tree.py - image docs/passive_tree.png", "rows": nrows}
    brows = [["แต้ม", "อาวุธ", "รุก (PU)", "รับ (PU)", "ความเร็ว (PU)", "รวม", "ต่างจากค่าเฉลี่ย %"]]
    brows += [list(r) for r in rows]
    tabs["Passive Balance (แผน)"] = {"note": "Greedy optimiser per weapon (relevance profiles in passive_tree.py). PASS = within +-10% of the average.", "rows": brows}
    json.dump(tabs, open(TABLES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT_JSON, OUT_PNG, "+ sheet tabs")
