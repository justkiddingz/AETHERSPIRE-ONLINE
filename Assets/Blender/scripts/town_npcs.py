"""
Aetherspire Online - TOWN NPCs (Dawnhollow, Floor 0), user 2026-12-03: "design NPCs for the main town, standing still,
for the blacksmith system and the shop, plus props - sculpt two in Blender to show me first".

Built on the REAL in-game character (gear_t1.py kit -> real R15 meshes, outfit_gen SIZES/REST, BlockHead + face_gen
face, hair_gen hair), Modern Anime MMORPG look, chunky stylized props that match the Dawnhollow v2 village.
Everything is authored in ROBLOX HumanoidRootPart space (studs, +X right, +Y up, -Z front, ground y = -2.7)
and converted by the kit (Blender = (-x, z, y + GROUND)).

  Smith    Doran Ashforge  - blacksmith: charcoal work shirt (bare forearms), heat-proof leather apron with copper
                             trim, tool belt + tongs, heavy left bracer, towel on the right shoulder,
                             SIGNATURE = brass forge goggles pushed up on the forehead; holds a forging hammer.
           props: anvil on a stump, stone forge with hood + chimney + embers, quench barrel, weapon rack.
  Merchant Lisette Coinwell - shopkeeper: cream blouse, teal vest-coat with gold trim and coat tails, belt with coin
                             pouch, satchel on the back, SIGNATURE = wide-brim merchant hat with a feather;
                             holds a ledger.
           props: shop counter with cloth runner, potions, balance scale, coins, open book; crates, sack, scroll barrel.

Scene "TownNPC". Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/town_npcs.py", encoding="utf-8").read())
"""
import os, math, bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
K = {"GT1_SCENE": "TownNPC", "GT1_NO_RUN": True}
exec(open(os.path.join(SCR, "gear_t1.py"), encoding="utf-8").read(), K)
HG = {"HG_NO_RUN": True}
exec(open(os.path.join(SCR, "hair_gen.py"), encoding="utf-8").read(), HG)

rbox, prism, tube, gem, panel, arc_plate, ring_band, sq_band = (K[n] for n in (
    "rbox", "prism", "tube", "gem", "panel", "arc_plate", "ring_band", "sq_band"))
mirror_x, place_vf, flush, mat, G = K["mirror_x"], K["place_vf"], K["flush"], K["mat"], K["G"]
REST, SIZES, GROUND, OG, FG, GM = K["REST"], K["SIZES"], K["GROUND"], K["OG"], K["FG"], K["GM"]
sc, COLL = K["sc"], K["COLL"]
GY = -GROUND                       # ground level in HRP space
HEAD = Vector(REST["Head"])

# ---------------------------------------------------------------- animation rig (class_idle_common: R15 rig, IK, playback)
AN = globals().get("AN")
if AN is None:
    os.environ["AETHERSPIRE_REPO"] = REPO
    AN = {}
    exec(open(os.path.join(SCR, "class_idle_common.py"), encoding="utf-8").read(), AN)
RIG_REST = {p: m.translation.copy() for p, m in AN["fk"]({}).items()}   # rig rest = outfit REST (head origin 1.4)
NPC_MOVES = globals().get("NPC_MOVES") or {}   # tag -> (move, length) from town_npc_idles.py; none = rest pose
NPCB = {}   # (tag, part, material name) -> [material, [(pts, faces, uvs)], smooth]
BOX = {p: (Vector(REST[p]), Vector(SIZES[p])) for p in SIZES}


def npc_add(tag, part, vf, m, uvs=None, smooth=False):
    """queue a piece of an NPC (ROBLOX rest-pose coords) on body part `part`; anti z-fight layer push like place_vf"""
    v, f = vf
    pts = K["layer_push"]([Vector(x) for x in v], f, m.name) if uvs is None else [Vector(x) for x in v]
    NPCB.setdefault((tag, part, m.name), [m, [], smooth])[1].append((pts, [list(x) for x in f], uvs))


def auto_part(pts):
    c = sum(pts, Vector()) / len(pts)
    best, bd = None, 1e9
    for p, (r, s) in BOX.items():
        inside = all(abs(c[k] - r[k]) <= s[k] / 2 + 0.12 for k in range(3))
        d = (c - r).length - (100 if inside else 0)
        if d < bd:
            best, bd = p, d
    return best


class NG(K["G"]):
    """G that remembers the body part each piece is worn on (g.at("UpperTorso"); g.at(None) = pick by position)"""
    cur = None

    def at(self, part):
        self.cur = part
        return self

    def add(self, vf, key):
        if "@" not in key and self.cur:
            key = key + "@" + self.cur
        return super().add(vf, key)


def npc_flush(tag, off):
    """one object per (body part, material), mesh in the part's LOCAL frame; animated with the idle if there is one"""
    roff = AN["T"](-off[0], off[2], off[1])
    move = NPC_MOVES.get(tag)
    fps = AN["FPS"]
    objs = []
    for (tg, part, mname), (m, pieces, smooth) in NPCB.items():
        if tg != tag:
            continue
        r = RIG_REST[part]
        allv, allf, alluv = [], [], []
        for pts, f, uvs in pieces:
            b = len(allv)
            allv += [Vector((-(p.x - r.x), p.z - r.z, p.y - r.y)) for p in pts]
            allf += [[i + b for i in fc] for fc in f]
            alluv += list(uvs) if uvs else [(0, 0)] * len(pts)
        me = bpy.data.meshes.new(f"{tag}_{part}_{mname}")
        me.from_pydata(allv, [], allf)
        me.validate()
        if smooth:
            layer = me.uv_layers.new(name="UVMap")
            for poly in me.polygons:
                for li in poly.loop_indices:
                    u, vv = alluv[me.loops[li].vertex_index]
                    layer.data[li].uv = (u, 1.0 - vv)
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        for poly in me.polygons:
            poly.use_smooth = smooth
        me.materials.append(m)
        ob = bpy.data.objects.new(f"{tag}_{part}_{mname[4:] if mname.startswith('GT1_') else mname}", me)
        ob.rotation_mode = "QUATERNION"
        ob["npc_part"] = part
        COLL.objects.link(ob)
        objs.append((ob, part))
    if move is None:
        for ob, part in objs:
            ob.matrix_world = AN["to_bl"](roff @ AN["T"](*RIG_REST[part]))
        return
    mv, length = move
    for fr in range(int(round(length * fps)) + 1):
        tr, _ = AN["pose_at"](mv, fr / fps)
        W = AN["fk"](tr)
        for ob, part in objs:
            ob.matrix_world = AN["to_bl"](roff @ W[part])
            ob.keyframe_insert("location", frame=fr)
            ob.keyframe_insert("rotation_quaternion", frame=fr)
    for ob, _ in objs:   # loop forever when the timeline plays past the end
        if ob.animation_data and ob.animation_data.action:
            for fc in K_fcurves(ob.animation_data.action):
                fc.modifiers.new("CYCLES")


def K_fcurves(action):
    if hasattr(action, "fcurves") and action.fcurves is not None:
        try:
            return list(action.fcurves)
        except TypeError:
            pass
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


def V(*a):
    return Vector(a)


def cyl(c, r, h, n=10):
    """vertical closed cylinder standing on c"""
    c = Vector(c)
    return tube([c, c + V(0, h, 0)], r, n)


def disc(c, r, h, n=16):
    c = Vector(c)
    return tube([c - V(0, h / 2, 0), c + V(0, h / 2, 0)], r, n)


def put(tag, g, mats, off):
    for j, (v, f, key) in enumerate(g.parts):
        place_vf(f"{tag}_{j}", (v, f), mats[key], off)


def put_npc(tag, g, mats):
    for v, f, key in g.parts:
        k, _, part = key.partition("@")
        npc_add(tag, part or auto_part(v), (v, f), mats[k])


# ---------------------------------------------------------------- round head (STANDARD for every NPC)
# User 2026-12-03: NPC heads = the PLAYER's head, never a sharp cube. Geometry = Assets/Blender/Character/RoundHead.glb
# (the same bevelled cube as Assets.Character.RoundHead, mesh rbxassetid://111432958579224), scaled to the head size.
# In Roblox the exported head piece is swapped for a clone of Assets.Character.RoundHead (identical mesh asset).
_ROUND_HEAD = None


def round_head_vf(size, centre):
    global _ROUND_HEAD
    if _ROUND_HEAD is None:
        path = os.path.join(REPO, "Assets", "Blender", "Character", "RoundHead.glb")
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        ob = next(o for o in new if o.type == "MESH")
        me = ob.data
        pts = [ob.matrix_world @ v.co for v in me.vertices]
        lo = [min(p[k] for p in pts) for k in range(3)]
        hi = [max(p[k] for p in pts) for k in range(3)]
        c = [(lo[k] + hi[k]) / 2 for k in range(3)]
        span = [max(1e-6, hi[k] - lo[k]) for k in range(3)]
        # Blender (x, y, z) -> HRP space (-x, z, y), unit cube centred at 0
        unit = [((-(p.x - c[0])) / span[0], (p.z - c[2]) / span[2], (p.y - c[1]) / span[1]) for p in pts]
        faces = [list(poly.vertices) for poly in me.polygons]   # (x,y,z)->(-x,z,y) has det +1: winding kept
        _ROUND_HEAD = (unit, faces)
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
    unit, faces = _ROUND_HEAD
    return ([V(x * size[0] + centre[0], y * size[1] + centre[1], z * size[2] + centre[2]) for x, y, z in unit], faces)


# ---------------------------------------------------------------- body: real character, NPC clothes + skin tone
def body(tag, off, skin, shirt_long, shirt, shirt_dark, pants, pants_dark, face="Calm"):
    skin_m = mat(tag + "skin", skin, rough=0.7)
    for part, size in SIZES.items():
        path = os.path.join(GM["MESH_DIR"], part + ".mesh")
        if part != "Head" and os.path.exists(path):
            verts, faces = GM["read_mesh_v2"](path)
            lo = [min(v[k] for v in verts) for k in range(3)]
            hi = [max(v[k] for v in verts) for k in range(3)]
            c = [(lo[k] + hi[k]) / 2 for k in range(3)]
            s = [size[k] / max(1e-6, hi[k] - lo[k]) for k in range(3)]
            rc = REST[part]
            v = [V((x - c[0]) * s[0] + rc[0], (y - c[1]) * s[1] + rc[1], (z - c[2]) * s[2] + rc[2]) for x, y, z in verts]
            npc_add(tag, part, (v, [list(reversed(fc)) for fc in faces]), skin_m)
        elif part == "Head":
            npc_add(tag, part, round_head_vf(size, REST[part]), skin_m)   # player's round head
        else:
            npc_add(tag, part, rbox(size, V(*REST[part]), 0.0, 1), skin_m)
    tints = {"Shirt": shirt, "ShirtDark": shirt_dark, "Pants": pants, "PantsDark": pants_dark}
    items = OG["all_items"]()
    for it in ("ShirtLong" if shirt_long else "ShirtShort", "PantsLong", "Shoes"):
        for p in items[it]:
            col = tints[p.tint] if p.tint else tuple(x / 255 for x in p.color)
            m = mat(f"{tag}suit_{it}_{p.tint or p.name}", col, rough=0.8)
            c = Vector(REST[p.body])
            npc_add(tag, p.body, ([Vector(x) + c for x in p.v], p.f), m)
    for fp in FG["faces"]()[face]:
        npc_add(tag, "Head", ([Vector(x) + HEAD for x in fp.v], fp.f),
                mat("face_" + str(fp.color), tuple(x / 255 for x in fp.color)))


def hair(tag, style, tint, off):
    hm = HG["STYLES"][style]()
    npc_add(tag, "Head", ([Vector(p) + HEAD for p in hm.v], hm.f), HG["hair_material"](tag + "_HairMat", tint),
            uvs=list(hm.uv) if hm.uv else [(0, 0)] * len(hm.v), smooth=True)


def label(text, at, size, m):
    tx = bpy.data.curves.new("lbl_" + text, "FONT")
    tx.body = text
    tx.size = size
    tx.align_x = "CENTER"
    ob = bpy.data.objects.new("lbl_" + text, tx)
    COLL.objects.link(ob)
    ob.location = at
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.data.materials.append(m)


# ================================================================ NPC 1: blacksmith
def smith(off):
    C = {"m": mat("SMm", (0.30, 0.18, 0.11), rough=0.75),           # apron leather
         "d": mat("SMd", (0.14, 0.09, 0.06), rough=0.8),            # dark leather (belt, bracer, gloves)
         "t": mat("SMt", (0.86, 0.47, 0.2), metal=0.7, rough=0.35),  # copper trim / rivets
         "k": mat("SMk", (0.45, 0.46, 0.5), metal=0.8, rough=0.35),  # iron
         "c": mat("SMc", (0.9, 0.86, 0.76), rough=0.85),            # towel
         "g": mat("SMg", (0.95, 0.62, 0.18), metal=0.2, rough=0.15)}  # goggle lens (amber glass, no glow)
    body("Smith", off, (0.8, 0.58, 0.43), False, (0.2, 0.2, 0.23), (0.11, 0.11, 0.13), (0.24, 0.2, 0.17),
         (0.13, 0.11, 0.09), face="Cool")
    g = NG().at("LowerTorso")
    # --- apron (front bib down to the knees) + copper edge
    TL, TR, BL, BR = V(-0.46, 0.7, -0.53), V(0.46, 0.7, -0.53), V(-0.72, -1.85, -0.58), V(0.72, -1.85, -0.58)
    g.add(panel(TL, TR, BL, BR, 0.05, rows=6, cols=4, bulge=(0, 0, -0.03)), "m")
    g.add(tube([TL + V(0, 0, -0.03), BL + V(0, 0, -0.03), BR + V(0, 0, -0.03), TR + V(0, 0, -0.03)], 0.03, 6), "t")
    g.add(tube([TL + V(0, 0, -0.03), TR + V(0, 0, -0.03)], 0.03, 6), "t")
    g.add(rbox((0.62, 0.36, 0.05), V(0.2, -1.05, -0.6), 0.02), "d")                 # big pocket
    g.add(rbox((0.66, 0.06, 0.07), V(0.2, -0.87, -0.61), 0.02), "t")
    g.add(rbox((0.3, 0.26, 0.05), V(-0.25, 0.32, -0.57), 0.02), "d")                # chest pocket + pencil
    g.add(tube([V(-0.32, 0.36, -0.6), V(-0.3, 0.58, -0.6)], 0.025, 6), "t")
    g.at("UpperTorso")
    # --- neck straps over the shoulders (outside the block head), down the back to the belt
    for sx in (-1, 1):
        g.add(tube([V(sx * 0.42, 0.7, -0.56), V(sx * 0.63, 0.93, -0.36), V(sx * 0.66, 0.95, 0.0),
                    V(sx * 0.63, 0.93, 0.36), V(sx * 0.5, 0.4, 0.52), V(sx * 0.35, -0.5, 0.53)], 0.035, 6), "m")
        g.add(gem(V(sx * 0.42, 0.68, -0.6), 0.05, 0.04, (0, 0, -1), 6), "t")       # rivets
    g.at("LowerTorso")
    # --- tool belt over the apron, pouches, hammer loop, tongs
    g.add(rbox((1.6, 0.2, 1.22), V(0, -0.62, 0), 0.05), "d")
    g.add(rbox((0.26, 0.22, 0.06), V(0, -0.62, -0.63), 0.03), "t")
    for sx in (-1, 1):
        g.add(rbox((0.16, 0.34, 0.36), V(sx * 0.86, -0.82, -0.18), 0.05), "d")
        g.add(rbox((0.18, 0.1, 0.38), V(sx * 0.87, -0.68, -0.18), 0.03), "m")
    for dx in (-0.05, 0.05):                                                         # tongs on the left hip
        g.add(tube([V(-0.84, -0.66, 0.2), V(-0.86 + dx, -1.15, 0.22), V(-0.88 + dx * 3, -1.6, 0.24)], 0.025, 5), "k")
    g.at(None)
    # --- left forearm: heavy bracer with an iron plate; right: wrist wrap
    g.add(rbox((0.84, 0.62, 0.99), V(-1.05, -0.24, 0), 0.06), "d")
    g.add(rbox((0.07, 0.52, 0.62), V(-1.5, -0.24, 0), 0.03), "k")
    for y in (-0.06, -0.42):
        g.add(gem(V(-1.54, y, 0), 0.04, 0.03, (1, 0, 0), 6), "t")
    g.add(rbox((0.8, 0.14, 0.95), V(1.05, -0.5, 0), 0.04), "c")
    # --- thick work gloves
    for sx in (-1, 1):
        g.add(rbox((0.8, 0.34, 0.95), V(sx * 1.05, -0.76, 0), 0.07), "d")
        g.add(rbox((0.86, 0.12, 1.0), V(sx * 1.05, -0.58, 0), 0.04), "m")
    # --- heavy boots with steel toe caps (over the pants hem)
    for sx in (-1, 1):
        g.add(rbox((0.84, 0.5, 1.0), V(sx * 0.35, -2.2, 0), 0.06), "d")
        g.add(rbox((0.88, 0.08, 1.04), V(sx * 0.35, -1.98, 0), 0.03), "t")
        g.add(rbox((0.8, 0.26, 0.26), V(sx * 0.35, -2.56, -0.6), 0.06), "k")
    g.at("UpperTorso")
    # --- towel over the right shoulder (front + back)
    g.add(rbox((0.62, 0.07, 1.1), V(1.0, 0.95, 0), 0.03), "c")
    g.add(panel(V(0.74, 0.95, -0.54), V(1.3, 0.95, -0.54), V(0.76, 0.2, -0.55), V(1.3, 0.28, -0.55), 0.06, 3, 2), "c")
    g.add(panel(V(1.3, 0.95, 0.54), V(0.74, 0.95, 0.54), V(1.28, 0.38, 0.55), V(0.78, 0.32, 0.55), 0.06, 3, 2), "c")
    g.add(rbox((0.58, 0.06, 0.03), V(1.03, 0.4, -0.58), 0.01), "t")                  # stripe
    # --- SIGNATURE: forge goggles pushed up on the forehead (strap round the hair)
    gy = HEAD.y + 0.36
    g.at("Head")
    sq_band(gy, 0.72, 0.73, 0.1, 0.06, "d", g, cz=0.04)
    for sx in (-1, 1):
        x = sx * 0.27
        g.add(tube([V(x, gy, -0.68), V(x, gy, -0.86)], 0.19, 10), "t")
        g.add(tube([V(x, gy, -0.8), V(x, gy, -0.89)], 0.14, 10), "g")
    g.add(rbox((0.16, 0.08, 0.08), V(0, gy, -0.8), 0.02), "t")
    # --- forging hammer, gripped mid-palm in the right hand, head forward-down
    g.at("RightHand")
    hc = V(*REST["RightHand"])
    d = V(0, -0.45, -1).normalized()
    g.add(tube([hc - d * 0.3, hc + d * 1.2], 0.06, 8), "m")
    hh = hc + d * 1.2
    g.add(rbox((0.3, 0.62, 0.32), hh, 0.05), "k")
    g.add(rbox((0.36, 0.1, 0.38), hh + V(0, -0.33, 0), 0.03), "k")
    g.add(rbox((0.34, 0.06, 0.36), hh + V(0, 0.0, 0), 0.02), "t")
    put_npc("Smith", g, C)
    hair("Smith", "Spiky", (120, 52, 36), off)


def smith_props(off):
    P = {"m": mat("SPwood", (0.52, 0.34, 0.2), rough=0.8), "d": mat("SPwoodDark", (0.33, 0.21, 0.12), rough=0.85),
         "k": mat("SPiron", (0.22, 0.23, 0.26), metal=0.85, rough=0.4), "t": mat("SPsteel", (0.7, 0.72, 0.78), metal=0.9, rough=0.25),
         "s": mat("SPstone", (0.56, 0.54, 0.6), rough=0.9), "S": mat("SPstoneDark", (0.38, 0.36, 0.42), rough=0.9),
         "c": mat("SPcoal", (0.08, 0.07, 0.07), rough=0.9), "e": mat("SPember", (1.0, 0.42, 0.1), glow=3.0),
         "w": mat("SPwater", (0.2, 0.45, 0.6), rough=0.1), "b": mat("SPbrass", (0.86, 0.6, 0.25), metal=0.8, rough=0.3),
         "l": mat("SPleather", (0.36, 0.2, 0.12), rough=0.7)}
    g = G()
    # --- anvil on a stump (character's left, a little in front)
    ax, az = -2.6, -1.0
    g.add(cyl(V(ax, GY, az), 0.62, 1.05, 10), "m")
    g.add(disc(V(ax, GY + 1.06, az), 0.56, 0.03, 10), "d")
    ty = GY + 1.08
    g.add(rbox((1.0, 0.24, 0.72), V(ax, ty + 0.12, az), 0.05), "k")
    g.add(rbox((0.52, 0.34, 0.44), V(ax, ty + 0.4, az), 0.05, taper=(1.3, 1.2)), "k")
    g.add(rbox((1.5, 0.34, 0.62), V(ax, ty + 0.72, az), 0.06), "k")
    g.add(rbox((1.44, 0.04, 0.56), V(ax, ty + 0.9, az), 0.015), "t")
    g.add(tube([V(ax - 0.72, ty + 0.78, az), V(ax - 1.05, ty + 0.76, az), V(ax - 1.32, ty + 0.72, az)], [0.17, 0.11, 0.03], 8), "k")
    g.add(rbox((0.7, 0.07, 0.14), V(ax + 0.1, ty + 0.95, az - 0.1), 0.02), "b")      # glowing-hot bar? no: brass blank
    # --- stone forge with hood + chimney (character's right, behind)
    fx, fz = 3.0, 1.6
    g.add(rbox((2.7, 1.3, 1.9), V(fx, GY + 0.65, fz), 0.1), "s")
    for i, y in enumerate((0.35, 0.75)):                                             # stone courses
        g.add(rbox((2.76, 0.06, 1.96), V(fx, GY + y, fz), 0.02), "S")
    g.add(rbox((2.9, 0.18, 2.05), V(fx, GY + 1.36, fz), 0.06), "S")
    g.add(rbox((1.8, 0.1, 1.2), V(fx, GY + 1.47, fz - 0.05), 0.04), "c")
    for i in range(9):
        a = i * 2.4
        g.add(gem(V(fx - 0.7 + (i % 5) * 0.35, GY + 1.54, fz - 0.4 + (i // 5) * 0.5 + 0.1 * math.sin(a)), 0.13, 0.08, (0, 1, 0), 5), "e")
    for sx in (-1, 1):
        g.add(rbox((0.16, 1.7, 0.16), V(fx + sx * 1.25, GY + 2.3, fz + 0.8), 0.03), "k")
    g.add(rbox((2.3, 0.7, 1.7), V(fx, GY + 3.3, fz + 0.1), 0.06, taper=(1.15, 1.1)), "k")
    g.add(rbox((2.4, 0.1, 1.8), V(fx, GY + 2.98, fz + 0.1), 0.03), "b")
    g.add(cyl(V(fx, GY + 3.6, fz + 0.2), 0.32, 1.6, 8), "k")
    g.add(disc(V(fx, GY + 5.2, fz + 0.2), 0.42, 0.1, 8), "k")
    # bellows on the forge's side
    g.add(prism([V(fx + 1.4, GY + 0.9, fz - 0.5), V(fx + 1.4, GY + 0.9, fz + 0.5), V(fx + 2.3, GY + 0.75, fz),
                 ], (0, 1, 0), 0.32), "l")
    g.add(tube([V(fx + 2.3, GY + 0.8, fz), V(fx + 2.75, GY + 0.8, fz)], 0.04, 6), "m")
    # --- quench barrel (character's right, in front)
    bx, bz = 3.4, -0.6
    g.add(cyl(V(bx, GY, bz), 0.62, 1.25, 12), "m")
    for y in (0.2, 1.05):
        g.add(ring_band(V(bx, GY + y, bz), 0.64, 0.035, 14, "y"), "k")
    g.add(disc(V(bx, GY + 1.16, bz), 0.56, 0.04, 12), "w")
    g.add(tube([V(bx + 0.2, GY + 1.1, bz - 0.1), V(bx + 0.5, GY + 1.6, bz + 0.2)], 0.04, 6), "k")   # tongs in it
    # --- weapon rack (character's left, behind) with finished swords + an axe
    rx, rz = -3.1, 1.5
    for sx in (-1, 1):
        g.add(rbox((0.16, 2.2, 0.16), V(rx + sx * 1.1, GY + 1.1, rz), 0.03), "d")
    for y in (0.5, 1.8):
        g.add(rbox((2.4, 0.12, 0.14), V(rx, GY + y, rz + 0.12), 0.03), "m")
    for i, x in enumerate((-0.7, -0.25, 0.2)):
        b = V(rx + x, GY + 0.3, rz - 0.05)
        g.add(prism([b + V(-0.07, 0, 0), b + V(0.07, 0, 0), b + V(0.07, 1.35, 0), b + V(0, 1.5, 0), b + V(-0.07, 1.35, 0)], (0, 0, 1), 0.04), "t")
        g.add(rbox((0.36, 0.06, 0.08), b + V(0, -0.0, 0), 0.02), "b")
        g.add(tube([b, b + V(0, -0.3, 0)], 0.04, 6), "l")
    ax2 = V(rx + 0.75, GY + 0.1, rz - 0.05)
    g.add(tube([ax2, ax2 + V(0, 1.6, 0)], 0.045, 6), "m")
    g.add(prism([ax2 + V(0.04, 1.2, 0), ax2 + V(0.42, 1.05, 0), ax2 + V(0.48, 1.55, 0), ax2 + V(0.04, 1.5, 0)], (0, 0, 1), 0.05), "t")
    put("SmithProps", g, P, off)


# ================================================================ NPC 2: merchant
def merchant(off):
    C = {"m": mat("MEm", (0.08, 0.42, 0.44), rough=0.6),            # teal vest-coat
         "d": mat("MEd", (0.3, 0.19, 0.12), rough=0.75),            # brown leather
         "t": mat("MEt", (0.92, 0.73, 0.32), metal=0.75, rough=0.3),  # gold trim
         "k": mat("MEk", (0.05, 0.22, 0.25), rough=0.6),            # dark teal (hat band, lining)
         "c": mat("MEc", (0.55, 0.34, 0.22), rough=0.75),           # hat felt
         "g": mat("MEg", (0.95, 0.96, 0.98), rough=0.5)}            # feather / book pages
    body("Merchant", off, (0.96, 0.82, 0.7), True, (0.93, 0.89, 0.8), (0.72, 0.64, 0.52), (0.12, 0.16, 0.22),
         (0.07, 0.09, 0.13), face="Bright")
    g = NG().at("UpperTorso")
    # --- vest: open front (the blouse shows), back, sides; gold edges + buttons
    for sx in (-1, 1):
        g.add(rbox((0.5, 1.22, 0.08), V(sx * 0.47, 0.16, -0.52), 0.03), "m")
        g.add(rbox((0.08, 1.22, 1.0), V(sx * 0.78, 0.16, 0), 0.03), "m")
        g.add(tube([V(sx * 0.21, 0.78, -0.57), V(sx * 0.2, -0.45, -0.57)], 0.03, 6), "t")
        for y in (0.45, 0.15, -0.15):
            g.add(gem(V(sx * 0.32, y, -0.57), 0.045, 0.03, (0, 0, -1), 6), "t")
        # lapels
        g.add(prism([V(sx * 0.22, 0.78, -0.58), V(sx * 0.6, 0.78, -0.58), V(sx * 0.3, 0.35, -0.58)], (0, 0, -1), 0.04), "k")
    g.add(rbox((1.56, 1.22, 0.08), V(0, 0.16, 0.52), 0.03), "m")
    g.add(rbox((1.6, 0.12, 0.08), V(0, 0.8, 0.53), 0.03), "k")
    g.at("LowerTorso")
    # --- coat tails below the belt (front split, sides, back)
    front = panel(V(-0.78, -0.58, -0.56), V(-0.18, -0.58, -0.56), V(-0.86, -1.85, -0.62), V(-0.24, -1.75, -0.64), 0.05, 4, 3)
    g.add(front, "m")
    g.add(mirror_x(front), "m")
    for sx in (-1, 1):
        g.add(tube([V(sx * 0.18, -0.6, -0.6), V(sx * 0.24, -1.76, -0.68), V(sx * 0.86, -1.86, -0.66)], 0.03, 6), "t")
    side = panel(V(0.82, -0.58, -0.5), V(0.82, -0.58, 0.5), V(0.92, -1.85, -0.56), V(0.92, -1.85, 0.56), 0.05, 4, 3)
    g.add(side, "m")
    g.add(mirror_x(side), "m")
    g.add(panel(V(0.8, -0.58, 0.56), V(-0.8, -0.58, 0.56), V(0.9, -1.95, 0.64), V(-0.9, -1.95, 0.64), 0.05, 4, 4, wave=0.03), "m")
    g.add(tube([V(0.9, -1.95, 0.68), V(-0.9, -1.95, 0.68)], 0.03, 6), "t")
    # --- belt, buckle, coin pouch (right hip)
    g.add(rbox((1.64, 0.16, 1.2), V(0, -0.56, 0), 0.04), "d")
    g.add(rbox((0.22, 0.2, 0.06), V(0, -0.56, -0.62), 0.03), "t")
    g.add(rbox((0.18, 0.36, 0.3), V(0.98, -0.82, -0.25), 0.09), "d")
    g.add(rbox((0.2, 0.08, 0.32), V(0.99, -0.66, -0.25), 0.03), "t")
    g.add(gem(V(1.09, -0.84, -0.25), 0.07, 0.04, (1, 0, 0), 8), "t")
    g.at("UpperTorso")
    # --- satchel on the back + strap across the chest (right shoulder -> left hip)
    g.add(rbox((0.95, 0.72, 0.34), V(-0.2, -0.65, 0.82), 0.08), "d")
    g.add(rbox((0.98, 0.34, 0.37), V(-0.2, -0.44, 0.84), 0.06), "c")
    g.add(gem(V(-0.2, -0.6, 1.02), 0.07, 0.04, (0, 0, 1), 6), "t")
    for k, x in enumerate((-0.45, -0.25, 0.0)):                                      # scrolls sticking out
        g.add(tube([V(x, -0.3, 0.84), V(x + 0.08, 0.35 + 0.08 * k, 0.86)], 0.06, 8), "g")
    g.add(tube([V(0.66, 0.93, -0.3), V(0.6, 0.85, -0.6), V(0.0, 0.2, -0.62), V(-0.62, -0.45, -0.6),
                V(-0.85, -0.5, -0.2), V(-0.7, -0.4, 0.6)], 0.035, 6), "d")
    g.add(tube([V(0.66, 0.93, -0.3), V(0.66, 0.95, 0.1), V(0.6, 0.85, 0.56), V(0.2, -0.3, 0.62)], 0.035, 6), "d")
    g.at(None)
    # --- cuffs + short gloves
    for sx in (-1, 1):
        g.add(rbox((0.86, 0.16, 1.0), V(sx * 1.05, -0.48, 0), 0.04), "m")
        g.add(rbox((0.9, 0.05, 1.04), V(sx * 1.05, -0.56, 0), 0.02), "t")
    # --- ankle boots
    for sx in (-1, 1):
        g.add(rbox((0.82, 0.36, 0.98), V(sx * 0.35, -2.32, 0), 0.06), "d")
        g.add(rbox((0.86, 0.06, 1.02), V(sx * 0.35, -2.15, 0), 0.02), "t")
    g.at("Head")
    # --- SIGNATURE: wide-brim merchant hat with a feather (sits on the hair)
    hy = HEAD.y + 0.62
    g.add(disc(V(0, hy, 0.04), 1.08, 0.06, 20), "c")
    g.add(rbox((1.3, 0.62, 1.34), V(0, hy + 0.34, 0.04), 0.18, 3, taper=(1.12, 1.12)), "c")
    g.add(rbox((1.48, 0.14, 1.52), V(0, hy + 0.1, 0.04), 0.06), "k")
    g.add(gem(V(0.78, hy + 0.12, -0.2), 0.08, 0.05, (1, 0, 0), 6), "t")
    g.add(tube([V(0.76, hy + 0.1, -0.1), V(0.86, hy + 0.5, 0.15), V(0.82, hy + 0.85, 0.55), V(0.66, hy + 0.98, 0.95)],
               [0.03, 0.11, 0.1, 0.02], 6), "g")
    g.add(tube([V(0.79, hy + 0.12, -0.12), V(0.92, hy + 0.36, 0.2), V(0.92, hy + 0.55, 0.5)], [0.025, 0.07, 0.015], 6), "m")
    # --- ledger in the left hand (spine through the middle of the palm)
    g.at("LeftHand")
    hc = V(*REST["LeftHand"])
    g.add(rbox((0.16, 0.86, 0.62), hc + V(0, -0.22, -0.12), 0.03), "d")
    g.add(rbox((0.13, 0.8, 0.56), hc + V(0, -0.22, -0.15), 0.01), "g")
    g.add(rbox((0.18, 0.08, 0.64), hc + V(0, -0.5, -0.12), 0.01), "t")
    put_npc("Merchant", g, C)
    hair("Merchant", "Ponytail", (150, 86, 52), off)


def merchant_props(off):
    P = {"m": mat("MPwood", (0.6, 0.41, 0.25), rough=0.8), "d": mat("MPwoodDark", (0.38, 0.25, 0.15), rough=0.85),
         "c": mat("MPcloth", (0.08, 0.42, 0.44), rough=0.7), "t": mat("MPgold", (0.92, 0.73, 0.32), metal=0.8, rough=0.3),
         "r": mat("MPred", (0.85, 0.12, 0.18), rough=0.15), "b": mat("MPblue", (0.18, 0.42, 0.95), rough=0.15),
         "n": mat("MPgreen", (0.3, 0.8, 0.35), rough=0.15), "k": mat("MPcork", (0.62, 0.45, 0.3), rough=0.8),
         "s": mat("MPsack", (0.82, 0.72, 0.52), rough=0.95), "p": mat("MPpaper", (0.95, 0.92, 0.84), rough=0.8),
         "i": mat("MPiron", (0.3, 0.3, 0.33), metal=0.8, rough=0.4)}
    g = G()
    # --- counter (character's left side), cloth runner with gold fringe
    cx, cz = -3.3, -0.4
    g.add(rbox((3.2, 1.4, 1.3), V(cx, GY + 0.7, cz), 0.05), "m")
    for x in (-1.0, 0.0, 1.0):
        g.add(rbox((0.08, 1.3, 0.04), V(cx + x + 0.5, GY + 0.7, cz - 0.66), 0.01), "d")
    g.add(rbox((3.45, 0.14, 1.55), V(cx, GY + 1.47, cz), 0.04), "d")
    g.add(rbox((1.3, 0.04, 1.6), V(cx + 0.2, GY + 1.55, cz), 0.01), "c")
    g.add(rbox((1.3, 0.7, 0.04), V(cx + 0.2, GY + 1.2, cz - 0.81), 0.01), "c")
    g.add(rbox((1.3, 0.06, 0.05), V(cx + 0.2, GY + 0.84, cz - 0.83), 0.01), "t")
    top = GY + 1.56
    # potions (red / blue / green)
    for i, (x, z, k, s) in enumerate(((-1.35, -0.3, "r", 1.0), (-1.05, -0.45, "b", 0.85), (-1.2, 0.1, "n", 1.1),
                                      (-0.8, 0.05, "r", 0.8), (0.95, 0.35, "b", 1.0))):
        p = V(cx + x, top, cz + z)
        g.add(tube([p, p + V(0, 0.08 * s, 0), p + V(0, 0.28 * s, 0), p + V(0, 0.36 * s, 0), p + V(0, 0.48 * s, 0)],
                   [0.12 * s, 0.17 * s, 0.15 * s, 0.06 * s, 0.06 * s], 10), k)
        g.add(cyl(p + V(0, 0.48 * s, 0), 0.07 * s, 0.09, 8), "k")
    # balance scale
    sp = V(cx + 0.95, top, cz - 0.25)
    g.add(cyl(sp, 0.2, 0.06, 10), "t")
    g.add(tube([sp, sp + V(0, 0.8, 0)], 0.03, 6), "t")
    g.add(tube([sp + V(-0.42, 0.78, 0), sp + V(0.42, 0.82, 0)], 0.025, 6), "t")
    for sx, dy in ((-1, 0.0), (1, 0.04)):
        e = sp + V(sx * 0.42, 0.78 + dy, 0)
        for dz in (-0.1, 0.1):
            g.add(tube([e, e + V(0, -0.4, dz)], 0.008, 4), "t")
        g.add(disc(e + V(0, -0.42, 0), 0.16, 0.03, 10), "t")
    # coin stacks + open book
    for i, (x, z, n) in enumerate(((0.35, -0.3, 4), (0.5, -0.1, 6), (0.25, 0.0, 3))):
        g.add(cyl(V(cx + x, top, cz + z), 0.1, 0.04 * n, 10), "t")
    for sx in (-1, 1):
        g.add(rbox((0.42, 0.04, 0.55), V(cx - 0.2 + sx * 0.22, top + 0.03 + 0.02, cz + 0.25), 0.01), "p")
    g.add(rbox((0.92, 0.03, 0.6), V(cx - 0.2, top + 0.015, cz + 0.25), 0.01), "d")
    # --- crates (character's right, behind) + sack + scroll barrel
    for (x, y, z, s) in ((2.6, 0.0, 1.3, 1.1), (2.65, 1.1, 1.3, 0.9), (3.7, 0.0, 0.9, 0.95)):
        b = V(x, GY + y + s / 2, z)
        g.add(rbox((s, s, s), b, 0.04), "m")
        for ax in range(2):
            for sgn in (-1, 1):
                off_ = V(0, 0, sgn * (s / 2 + 0.02)) if ax == 0 else V(sgn * (s / 2 + 0.02), 0, 0)
                size = (s + 0.04, 0.12, 0.05) if ax == 0 else (0.05, 0.12, s + 0.04)
                for dy in (-s / 2 + 0.08, s / 2 - 0.08):
                    g.add(rbox(size, b + off_ + V(0, dy, 0), 0.02), "d")
    g.add(rbox((0.9, 1.0, 0.8), V(1.7, GY + 0.5, 1.9), 0.3, 3, taper=(1.15, 1.15)), "s")
    g.add(tube([V(1.7, GY + 1.0, 1.9), V(1.7, GY + 1.18, 1.9)], [0.2, 0.12], 8), "s")
    g.add(ring_band(V(1.7, GY + 1.02, 1.9), 0.2, 0.025, 10, "y"), "d")
    bx, bz = -2.2, 1.6
    g.add(cyl(V(bx, GY, bz), 0.5, 1.0, 12), "m")
    for y in (0.15, 0.85):
        g.add(ring_band(V(bx, GY + y, bz), 0.52, 0.03, 14, "y"), "i")
    for i, (dx, dz, h) in enumerate(((-0.15, -0.1, 1.5), (0.15, 0.05, 1.7), (0.0, 0.2, 1.4), (0.2, -0.2, 1.3))):
        g.add(tube([V(bx + dx, GY + 0.6, bz + dz), V(bx + dx * 1.6, GY + h, bz + dz * 1.6)], 0.08, 8), "p")
        g.add(tube([V(bx + dx * 1.6, GY + h - 0.1, bz + dz * 1.6), V(bx + dx * 1.6, GY + h - 0.18, bz + dz * 1.6)], 0.09, 8), "c")
    put("MerchantProps", g, P, off)


# ================================================================ build
SMITH_OFF, MERCH_OFF = (0.0, 0.0, 0.0), (11.0, 0.0, 0.0)
smith(SMITH_OFF)
smith_props(SMITH_OFF)
merchant(MERCH_OFF)
merchant_props(MERCH_OFF)
flush()
npc_flush("Smith", SMITH_OFF)
npc_flush("Merchant", MERCH_OFF)
if NPC_MOVES:
    sc.render.fps = AN["FPS"]
    sc.frame_start = 0
    sc.frame_end = int(round(max(l for _, l in NPC_MOVES.values()) * AN["FPS"]))
    sc.frame_set(0)
# ground pads
for nm, off, col in (("Smith", SMITH_OFF, (0.42, 0.36, 0.3)), ("Merchant", MERCH_OFF, (0.5, 0.55, 0.4))):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=5.2, depth=0.1, location=(off[0], 0.2, -0.05))
    pad = bpy.context.active_object
    pad.name = f"pad_{nm}"
    pad.data.materials.append(mat("pad_" + nm, col, rough=0.95))
    if pad.users_collection and pad.users_collection[0] != COLL:
        for c in pad.users_collection:
            c.objects.unlink(pad)
        COLL.objects.link(pad)
label("Blacksmith - Doran Ashforge", (SMITH_OFF[0], 0, 6.9), 0.4, mat("lblA", (1.0, 0.6, 0.25), glow=1.0))
label("Merchant - Lisette Coinwell", (MERCH_OFF[0], 0, 6.9), 0.4, mat("lblB", (0.4, 0.9, 0.85), glow=1.0))
K["setup_world"]()
print("[TownNPC]", len([o for o in sc.objects if o.type == "MESH"]), "meshes")
