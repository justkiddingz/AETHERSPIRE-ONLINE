"""
Aetherspire Online - CAPITAL -> GAME (user 2026-12-07: "put it in the game").
Writes Assets/Blender/Capital/Kit/capital_kit.glb (every unique piece once, in studs) and capital_layout.json
(where each piece stands, taken from the approved concept scene "Capital", + collider boxes). Adds the pieces the game
needs on top of the kit: ground with real channels for Roblox water, paving tiles, plateau underside.
Run inside the Blender session that holds the "Capital" scene.
"""
import json
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
K = {"__name__": "capital_kit"}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "capital_kit.py"), encoding="utf-8").read(), K)
C, OUT = K["C"], K["OUT"]
S = 2.85
CH = -1.6                       # channel floor
RI, RO, CW = 14.5, 19.5, 2.5    # moat inner / outer radius, canal half width
CS = 36.0                       # the canals start outside the ring streets (user 2026-12-07: the plaza walk was cut)
EDGE, CUT = 74.0, 16.0          # plateau half size and corner cut
OCT = [(-EDGE + CUT, -EDGE), (EDGE - CUT, -EDGE), (EDGE, -EDGE + CUT), (EDGE, EDGE - CUT), (EDGE - CUT, EDGE),
       (-EDGE + CUT, EDGE), (-EDGE, EDGE - CUT), (-EDGE, -EDGE + CUT)]
GCOL = []                       # colliders that belong to the ground: [kind, cx, cy, z0, z1, sx, sy, rz]


def face(k, col, pts, normal):
    bm = k.acc.setdefault(col, bmesh.new())
    f = bm.faces.new([bm.verts.new(Vector(p)) for p in pts])
    f.normal_update()
    if f.normal.dot(Vector(normal)) < 0:
        f.normal_flip()
    return f


def arc(r, a0, a1, n):
    return [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def ground(k):
    a0 = math.asin(CW / RO)
    for s in (1, -1):                                   # north and south halves around moat + canals
        outer = [(EDGE, CW), (EDGE, EDGE - CUT), (EDGE - CUT, EDGE), (-EDGE + CUT, EDGE), (-EDGE, EDGE - CUT), (-EDGE, CW)]
        pts = outer + arc(RO, math.pi - a0, a0, 48)
        face(k, "paving2", [(x, y * s, 0) for x, y in pts], (0, 0, 1))
        b0 = math.asin(CW / 27.0)
        ring_ = arc(27.0, b0, math.pi - b0, 64) + arc(RO, math.pi - a0, a0, 48)
        face(k, "paving", [(x, y * s, 0.015) for x, y in ring_], (0, 0, 1))
    face(k, "paving", [(x, y, 0.01) for x, y in arc(RI, 0, math.tau, 64)[:-1]], (0, 0, 1))
    # channel floor + walls
    for i in range(64):
        t0, t1 = math.tau * i / 64, math.tau * (i + 1) / 64
        p = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z)
        face(k, "stoneDark", [p(RI, t0, CH), p(RO, t0, CH), p(RO, t1, CH), p(RI, t1, CH)], (0, 0, 1))
        m = (t0 + t1) / 2
        face(k, "stone", [p(RI, t0, CH), p(RI, t1, CH), p(RI, t1, 0.01), p(RI, t0, 0.01)], (math.cos(m), math.sin(m), 0))
        face(k, "stone", [p(RO, t0, CH), p(RO, t1, CH), p(RO, t1, 0), p(RO, t0, 0)], (-math.cos(m), -math.sin(m), 0))
    for sx in (-1, 1):
        # paved ground from the moat rim to the start of the canal
        for col, z, far in (("paving2", 0.0, CS), ("paving", 0.015, 27.0)):
            pts = arc(RO, -a0, a0, 12)
            end = arc(far, a0, -a0, 12) if far == 27.0 else [(far, CW), (far, -CW)]
            if far == 27.0:
                end = arc(far, math.asin(CW / far), -math.asin(CW / far), 12)
            face(k, col, [(sx * x, y, z) for x, y in pts + end], (0, 0, 1))
        face(k, "stone", [(sx * CS, -CW, CH), (sx * CS, CW, CH), (sx * CS, CW, 0), (sx * CS, -CW, 0)], (sx, 0, 0))
        face(k, "stoneDark", [(sx * CS, -CW, CH + 0.01), (sx * EDGE, -CW, CH + 0.01), (sx * EDGE, CW, CH + 0.01),
                              (sx * CS, CW, CH + 0.01)], (0, 0, 1))
        for sy in (-1, 1):
            face(k, "stone", [(sx * CS, sy * CW, CH), (sx * EDGE, sy * CW, CH), (sx * EDGE, sy * CW, 0), (sx * CS, sy * CW, 0)],
                 (0, -sy, 0))
    # skirt round the plateau (lower where the canals pour out)
    for i in range(8):
        (x0, y0), (x1, y1) = OCT[i], OCT[(i + 1) % 8]
        n = Vector((y1 - y0, x0 - x1, 0)).normalized()
        if abs(abs(x0) - EDGE) < 0.1 and abs(x0 - x1) < 0.1:          # east / west edge: notch for the waterfall
            lo, hi = sorted((y0, y1))
            for a, b, top in ((lo, -CW, 0.0), (-CW, CW, CH), (CW, hi, 0.0)):
                face(k, "stoneDark", [(x0, a, -4.2), (x0, b, -4.2), (x0, b, top), (x0, a, top)], n)
        else:
            face(k, "stoneDark", [(x0, y0, -4.2), (x1, y1, -4.2), (x1, y1, 0), (x0, y0, 0)], n)

    def slab(col, x0, x1, y0, y1, top, th=0.14):
        k.box(col, ((x0 + x1) / 2, (y0 + y1) / 2, top - th / 2), (x1 - x0, y1 - y0, th))

    slab("paving", -6.5, 6.5, -67, -25, 0.07)
    slab("paving", -5.5, 5.5, 25, 67, 0.07)
    for sx in (-1, 1):
        slab("gold", sx * 6.2 - 0.17, sx * 6.2 + 0.17, -66, -26, 0.115, 0.05)
        for sy in (-1, 1):
            a, b = sorted((sy * 3.3, sy * 43.0))
            slab("paving", sx * 33 - 3, sx * 33 + 3, a, b, 0.14)
    slab("paving", -55, 55, -36.5, -31.5, 0.158)
    slab("paving", -55, 55, 31.5, 36.5, 0.158)
    # the shrine lawn is built in Studio (CapitalPaving) so it can step round the house (user 2026-12-07)
    k.cyl("white2", (-48, 50, 0.0), 13, 0.3, 32)
    k.ring("red", (-48, 50, 0.3), 11.8, 11.2, 0.06, 32)
    for i in range(36):                                    # arena wall with a way in towards the plaza (south-east)
        a = math.tau * (i + 0.5) / 36
        if abs(math.atan2(math.sin(a + math.pi / 4), math.cos(a + math.pi / 4))) < 0.34:
            continue
        c = (-48 + 13.6 * math.cos(a), 50 + 13.6 * math.sin(a))
        k.box("white", (c[0], c[1], 0.55), (1.2, math.tau * 13.6 / 36 + 0.05, 1.1), rz=a)
        GCOL.append(["box", c[0], c[1], 0, 1.1, 1.2, math.tau * 13.6 / 36 + 0.05, a])
    for r, w, n in ((19.95, 0.9, 96), (14.1, 0.8, 72)):    # moat rims, open at the four bridges
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            d = min(abs(math.atan2(math.sin(a - q * math.pi / 2), math.cos(a - q * math.pi / 2))) for q in range(4))
            if d * r < 3.2:
                continue
            ln = math.tau * r / n + 0.04
            k.box("white", (r * math.cos(a), r * math.sin(a), 0.27), (w, ln, 0.55), rz=a)
            GCOL.append(["box", r * math.cos(a), r * math.sin(a), 0, 0.55, w, ln, a])
    for i in range(96):                                    # gold plaza ring
        a = math.tau * (i + 0.5) / 96
        if True:                                           # unbroken ring
            k.box("gold", (25.9 * math.cos(a), 25.9 * math.sin(a), 0.045), (0.6, math.tau * 25.9 / 96 + 0.03, 0.07), rz=a)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for a, b in ((CS, 72.5),):                     # canal kerbs
                x0, x1 = sorted((sx * a, sx * b))
                slab("white", x0, x1, sy * 2.9 - 0.4, sy * 2.9 + 0.4, 0.5, 0.5)
                GCOL.append(["box", (x0 + x1) / 2, sy * 2.9, 0, 0.5, x1 - x0, 0.8, 0])
        # ring-street edge + the low wall where the canal begins
        slab("paving", sx * 33 - 3, sx * 33 + 3, -3.4, 3.4, 0.14, 0.4)
        GCOL.append(["box", sx * 33, 0, -0.35, 0.1, 6.0, 6.8, 0])
        x = sx * 33 + sx * 2.8
        slab("white", x - 0.2, x + 0.2, -3.3, 3.3, 0.7, 0.6)
        GCOL.append(["box", x, 0, 0, 0.7, 0.4, 6.6, 0])
    for (x, y), r in (((0.0, -27.0), 3.0), ((47.0, 47.0), 6.6)):      # warp + shrine pads
        z = 0.0 if r < 5 else 0.1
        k.cyl("stone", (x, y, z), r, 0.2, 24)
        k.ring("gold", (x, y, z + 0.2), r - 0.3, r - 0.55, 0.03, 32)


def plain(name, bm, names):
    me = K["finish_mesh"]("KIT_" + name, bm, names, K["BUILD_UV"], K["BUILD_MAT"])
    K["REPORT"][name] = {"tris": K["tri_count"](me), "parts": 1}
    return [me]


def ground_piece():
    k = C["Kit"]()
    ground(k)
    for bm in k.acc.values():
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm, names = K["combine"](k.acc)
    return plain("Ground", bm, names)


def tiles_piece():
    scn = bpy.data.scenes["Capital"]
    acc = {}
    for ob in scn.collection.objects:
        if ob.type == "MESH" and ob.data.name.startswith("CAP_tiles_"):
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.normal_update()
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES")
            acc[ob.data.name.split("_")[2].split(".")[0]] = bm
    bm, names = K["combine"](acc)
    return plain("Tiles", bm, names)


def underside_piece():
    k = C["Kit"]()
    scn = bpy.data.scenes["Capital"]
    for ob in scn.collection.objects:
        if ob.type == "MESH" and ob.data.name.startswith("CAP_plateau_"):
            col = ob.data.name.split("_")[2].split(".")[0]
            if col.startswith("rock"):
                bm = bmesh.new()
                bm.from_mesh(ob.data)
                bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -1.0))
                k.acc[col] = bm
    k.poly("stoneDark", [(x * 75 / 74, y * 75 / 74) for x, y in OCT], 1.8, Matrix.Translation((0, 0, -3.3)))
    bm, names = K["combine"](k.acc)
    return plain("Underside", bm, names)


# ---------------------------------------------------------------- colliders per piece (metres, piece local)
def B(cx, cy, sx, sy, h, z0=0.0):
    return ["box", cx, cy, z0, h, sx, sy, 0]


def CY(cx, cy, r, h):
    return ["cyl", cx, cy, 0.0, h, r * 2, r * 2, 0]


def house(W, D, f):
    return [B(0, 0, W + 0.4, D + 0.4, 0.6 + 3.2 + 2.9 * (f - 1) + D * 0.48)]


COLS = {
    "HouseA": house(7.0, 6.0, 2), "HouseB": house(8.5, 6.5, 3), "HouseC": house(6.0, 5.5, 3),
    "HouseRed": house(9.0, 6.0, 2), "HouseShopTeal": house(8.0, 6.0, 2), "HouseShopRed": house(7.5, 6.0, 2),
    "Smithy": [B(0, 0, 13.6, 9.4, 0.4), B(4.1, 0.3, 5.0, 8.0, 9.2), B(-2.7, 3.7, 8.2, 0.8, 4.4), B(-6.4, 1.8, 0.8, 4.2, 3.4),
               B(-3.4, 2.7, 3.2, 1.8, 10.6), CY(-6.4, -0.5, 0.4, 4.5), CY(-2.1, -0.5, 0.4, 4.5), CY(1.4, -0.5, 0.4, 4.5),
               B(-2.6, -2.6, 2.2, 0.9, 1.8), B(-5.2, -2.4, 1.1, 2.0, 1.35), CY(0.8, -2.8, 0.48, 1.0), B(5.5, -4.5, 2.0, 0.9, 0.9)],
    "Shop": [B(0, 0, 12.4, 8.4, 11.0), CY(-5.9, -5.45, 0.18, 3.4), CY(5.9, -5.45, 0.18, 3.4), B(-6.95, -2.0, 1.0, 2.2, 1.0),
             B(6.9, -2.4, 1.1, 2.1, 1.6)],
    "Boutique": [B(0, 0.35, 11.4, 8.0, 10.0), B(-3.35, -4.0, 3.5, 1.2, 3.4), B(3.35, -4.0, 3.5, 1.2, 3.4),
                 CY(-5.9, -3.9, 0.62, 2.4), CY(5.9, -3.9, 0.62, 2.4)],
    "Vault": [B(0, -0.2, 13.0, 10.4, 0.4), B(0, -0.2, 12.2, 9.6, 0.8), B(0, 0.5, 11.5, 8.4, 9.0),
              CY(-4.1, -4.25, 0.5, 6.0), CY(-2.35, -4.25, 0.5, 6.0), CY(2.35, -4.25, 0.5, 6.0), CY(4.1, -4.25, 0.5, 6.0),
              B(-5.6, -5.0, 1.3, 0.9, 1.5), B(5.6, -5.0, 1.3, 0.9, 1.5)],
    "WorldMarket": [B(0, 0.2, 8.4, 6.0, 8.3), B(-1.5, -3.15, 4.3, 1.05, 1.9), B(4.7, -2.4, 0.9, 0.9, 1.4), CY(-4.7, -2.4, 0.4, 0.85)],
    "GuildHall": [B(0, 0, 15.4, 9.4, 12.0), CY(-7.8, -3.8, 1.7, 11.0), CY(7.8, -3.8, 1.7, 11.0), CY(-4.6, -6.0, 0.4, 4.6),
                  CY(-2.0, -6.0, 0.4, 4.6), CY(2.0, -6.0, 0.4, 4.6), CY(4.6, -6.0, 0.4, 4.6)],
    "Gate": [B(-7.2, 0, 6.0, 6.6, 15.0), B(7.2, 0, 6.0, 6.6, 15.0)],
    "Wall8m": [B(0, 0, 8.1, 2.8, 6.4)],
    "Tower": [CY(0, 0, 3.15, 11.0)],
    "WaterGate": [B(0, 0, 7.2, 1.2, 6.4, -1.6)],
    "Spire": [CY(0, 0, 13.5, 0.55), CY(0, 0, 12.2, 1.1), CY(0, 0, 10.9, 1.65), CY(0, 0, 8.6, 13.0)],
    "Lamp": [CY(0, 0, 0.34, 4.0)], "BannerBlue": [CY(0, 0, 0.45, 6.0)], "BannerRed": [CY(0, 0, 0.45, 6.0)],
    "Planter": [B(0, 0, 3.4, 1.2, 1.5)],
    "TreeRound": [CY(0, 0, 0.28, 3.0)], "TreeTall": [CY(0, 0, 0.28, 3.0)], "TreeTier": [CY(0, 0, 0.28, 3.0)],
}


# ---------------------------------------------------------------- where everything stands (from the concept scene)
def layout():
    scn = bpy.data.scenes["Capital"]
    names = {"houseA": "HouseA", "houseB": "HouseB", "houseC": "HouseC", "houseD": "HouseRed", "shop2": "HouseShopRed",
             "smithy": "Smithy", "boutique": "Boutique", "vault": "Vault", "worldmarket": "WorldMarket", "guild": "GuildHall",
             "gate": "Gate", "wall": "Wall8m", "tower": "Tower", "watergate": "WaterGate", "spire": "Spire", "bridge": "Bridge",
             "lamp": "Lamp", "banner": "BannerBlue", "bannerR": "BannerRed", "planter": "Planter", "bed": "TreeBed",
             "FlowersPink": "FlowersPink", "FlowersYellow": "FlowersYellow", "Daisies": "FlowersYellow",
             "GrassClump": "GrassClump", "Fern": "Fern"}
    inst = {}
    for ob in scn.collection.objects:
        if ob.type != "MESH":
            continue
        dn, grp = ob.data.name, ob.get("grp")
        parts = dn.split("_")
        key = parts[1].split(".")[0] if parts[0] == "CAP" else parts[0].split(".")[0]
        colour, piece = None, None
        if key == "shop":
            piece = "Shop" if grp == "shop" else "HouseShopTeal"
        elif key in names:
            piece = names[key]
        elif key.startswith("CityBush"):
            if grp != "tree":
                continue                                   # planter bushes are added with the planter
            piece, colour = "Bush", key[8:]
        elif key.startswith("City"):
            for shape in ("Round", "Tall", "Tier"):
                if key[4:].startswith(shape):
                    piece, colour = "Tree" + shape, key[4 + len(shape):]
        if not piece:
            continue
        x, y, z = ob.location
        rz, s = ob.rotation_euler.z, ob.scale.x
        spot = (piece, round(x, 2), round(y, 2), round(z, 2), colour)
        sx = 1.0
        if piece == "Wall8m":
            xs = [v.co.x for v in ob.data.vertices]
            sx = (max(xs) - min(xs)) / 8.0
        e = inst.get(spot)
        if not e:
            inst[spot] = {"p": piece, "x": x, "y": y, "z": z, "rz": rz, "s": s, "sx": sx, "c": colour, "rzs": {round(rz, 3)}}
        else:
            e["rzs"].add(round(rz, 3))
            e["sx"] = max(e["sx"], sx)
    out = []
    for e in inst.values():
        e["thick"] = e["p"].startswith("Tree") and len(e.pop("rzs")) > 1
        e.pop("rzs", None)
        out.append(e)
        if e["p"] == "Planter":
            for dx, colour in ((-1.1, "Pink"), (0.0, "Green"), (1.1, "Yellow")):
                out.append({"p": "Bush", "x": e["x"] + dx * math.cos(e["rz"]), "y": e["y"] + dx * math.sin(e["rz"]),
                            "z": e["z"] + 0.6, "rz": e["rz"], "s": 0.55, "sx": 1.0, "c": colour, "thick": False})
    return out


def export():
    P = K["build_all"]()
    P["Ground"], P["Tiles"], P["Underside"] = ground_piece(), tiles_piece(), underside_piece()
    scn = bpy.data.scenes.get("CapitalExport") or bpy.data.scenes.new("CapitalExport")
    for ob in list(scn.collection.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    meta = {}

    def put(name, me):
        ob = bpy.data.objects.new(name, me)
        scn.collection.objects.link(ob)
        return ob

    for piece, meshes in P.items():
        meta[piece] = []
        for me in meshes:
            c = me.copy()
            c.transform(Matrix.Scale(S, 4))
            ob = put(me.name, c)
            glow = me.name.split("_Glow_")[1].split(".")[0] if "_Glow_" in me.name else None
            meta[piece].append({"name": ob.name, "glow": glow, "color": C["PAL"][glow] if glow else None, "tris": K["tri_count"](c)})
    for name, at in (("KIT_Origin", (0, 0, 0)), ("KIT_AxisX", (20, 0, 0)), ("KIT_AxisY", (0, 40, 0))):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        me.transform(Matrix.Translation(at))
        put(name, me)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "capital_kit.glb"), export_format="GLB", use_selection=True,
                              use_active_scene=True, export_apply=True, export_animations=False, export_materials="EXPORT")
    lay = layout()
    data = {"scale": S, "pieces": meta, "layout": lay, "colliders": COLS, "ground": GCOL,
            "water": {"ri": RI, "ro": RO, "cw": CW, "edge": EDGE, "floor": CH, "start": CS}}
    json.dump(data, open(os.path.join(OUT, "capital_layout.json"), "w"), separators=(",", ":"))
    count = {}
    for e in lay:
        count[e["p"]] = count.get(e["p"], 0) + 1
    print(count)
    print("instances", len(lay), "ground colliders", len(GCOL), "tris", {p: sum(m["tris"] for m in meta[p]) for p in ("Ground", "Tiles", "Underside")})
    print("glb bytes", os.path.getsize(os.path.join(OUT, "capital_kit.glb")))


def export_ground(name="capital_ground_v2.glb"):
    """only the ground mesh (same bounding box as the one in the game, so it can be swapped in place)"""
    K["build_all"]()                                    # sets up the shared palette UVs
    me = ground_piece()[0].copy()
    me.transform(Matrix.Scale(S, 4))
    scn = bpy.data.scenes.new("CapitalGroundExport")
    ob = bpy.data.objects.new("KIT_Ground", me)
    scn.collection.objects.link(ob)
    path = os.path.join(OUT, name)
    with bpy.context.temp_override(scene=scn, view_layer=scn.view_layers[0]):
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                                  export_apply=True, export_animations=False, export_materials="EXPORT")
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.scenes.remove(scn)
    return path
