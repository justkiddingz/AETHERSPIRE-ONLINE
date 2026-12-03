"""
Aetherspire Online - export the 21 floor gear sets as in-game SKIN pieces (user 2026-12-02: skin / wardrobe menu).
Every piece (Helmet, Armor, Gloves, Boots, Necklace, Ring) of every set is split by the BODY PART it must follow when
the character animates (sleeves -> arms, gloves -> lower arm / hand, boots -> lower leg / foot, capes -> torso) and
written in that body part's LOCAL frame, exactly like outfit_gen.export_kit (CharacterLook clothes format).
One object per (set, slot, body part, material key):   K__<Set>__<Slot>__<Body>__<Key>
Three anchor cubes give the frame: Anchor_O (origin), Anchor_X (+1 X = right), Anchor_F (-1 Z = front).
Output: Assets/Blender/Skins/skins_F<n>.glb (one per floor) + skins_meta.json (colours per set + material key,
which helmets hide the hair). NORMAL GEAR NEVER GLOWS: the "g" key is a plain accent colour.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/gear_skin_export.py", encoding="utf-8").read())
"""
import os, json, bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "Skins")
os.makedirs(OUT, exist_ok=True)

GF = {"GF_NO_RUN": True}
exec(open(os.path.join(SCRIPTS, "gear_floors.py"), encoding="utf-8").read(), GF)
ALL_CODES = [c for row in GF["ALL"] for c in row]
NS = GF["build_scene"]("SkinExport", ALL_CODES, [])   # registers the palettes, builds nothing
geo_any, REST, SETS, layer_push = NS["geo_any"], NS["REST"], NS["SETS"], NS["layer_push"]

SLOTS = ("Helmet", "Armor", "Gloves", "Boots", "Necklace", "Ring")
KEEP_HAIR = {"F1S", "F1I", "F7I"}    # headband / circlet / crown: hair stays visible
ARM = ("UpperArm", "LowerArm", "Hand")
LEG = ("LowerLeg", "Foot")


def body_for(slot, c):
    """which body part a sub-piece (centroid c, HRP space) follows"""
    side = "Right" if c.x >= 0 else "Left"
    if slot == "Helmet":
        return "Head"
    if slot == "Necklace":
        return "UpperTorso"
    if slot == "Ring":   # the wrist bracelet (gear_t1.ring_worn) follows the forearm
        return "RightLowerArm"
    if slot == "Boots":
        return side + ("Foot" if c.y < -2.43 else "LowerLeg")
    if slot == "Gloves" or (slot == "Armor" and abs(c.x) > 0.72 and c.y > -0.95):
        return min((side + p for p in ARM), key=lambda b: abs(REST[b][1] - c.y))
    return "UpperTorso" if c.y > -0.54 else "LowerTorso"


def to_bl(v):  # roblox -> blender (-x, z, y)
    return Vector((-v[0], v[2], v[1]))


# ---------------------------------------------------------------- in-game clearance (user 2026-12-02: "black
# flickering" in game). Roblox's depth buffer at the MMO camera distance needs more room than Blender:
#   thick shells (>= THIN) are inflated along their normals by BASE + STEP * layer (+ slot bonus);
#   thin pieces (plates, straps, glow lines, gems) are MOVED outward as a whole (radially from their body part,
#   ellipsoid-normalised) by that amount + THIN_EXTRA, so they always sit on top of the shell under them and keep
#   their real thickness (inflating a thin plate would sink it into the shell).
LAYERS = "mcdktg"
BASE, STEP, THIN, THIN_EXTRA = 0.03, 0.01, 0.15, 0.02
SLOT_BONUS = {"Helmet": 0.0, "Armor": 0.0, "Cape": 0.0, "Gloves": 0.05, "Boots": 0.0, "Necklace": 0.03, "Ring": 0.012}
# the inner suit the game shows under armor / boots = plain shirt + pants WITHOUT the decorations (collar, pocket,
# placket, hem, cuffs, knee patches, belt, buckle): those poke up to the gear surface and flicker (SkinService.SUIT_KEEP)
SUIT_KEEP = {"Body", "LeftSleeve", "RightSleeve", "LeftForearm", "RightForearm", "Hips", "LeftThigh", "RightThigh",
             "LeftShin", "RightShin"}


def newell(pts, faces):
    nrm = [Vector() for _ in pts]
    for face in faces:
        n = Vector()
        for a, b in zip(face, list(face[1:]) + [face[0]]):
            pa, pb = pts[a], pts[b]
            n += Vector(((pa.y - pb.y) * (pa.z + pb.z), (pa.z - pb.z) * (pa.x + pb.x), (pa.x - pb.x) * (pa.y + pb.y)))
        for i in face:
            nrm[i] += n
    return nrm


def clear_push(local_rbx, faces, key, slot, body, extra=0.0):
    """local_rbx: verts in the body part's local ROBLOX frame -> returns Blender-frame verts with clearance"""
    pts = [to_bl(p) for p in local_rbx]
    if slot == "Ring":   # the worn bracelet (gear_t1.ring_worn) is built off the hand with its own gap: no inflation
        return pts
    d = BASE + STEP * LAYERS.index(key) + SLOT_BONUS[slot] + extra
    lo = [min(p[k] for p in local_rbx) for k in range(3)]
    hi = [max(p[k] for p in local_rbx) for k in range(3)]
    span = min(hi[k] - lo[k] for k in range(3))
    # a band WRAPPED round the body part (cuff, belt, collar ring: its x and z extent both contain the part's axis)
    # must grow, not slide sideways
    wraps = lo[0] < 0 < hi[0] and lo[2] < 0 < hi[2]
    if span >= THIN or wraps:
        nrm = newell(pts, faces)
        return [p + (n.normalized() * d if n.length > 1e-9 else Vector()) for p, n in zip(pts, nrm)]
    c = sum(local_rbx, Vector()) / len(local_rbx)
    h = [x / 2 for x in NS["SIZES"][body]]
    e = Vector((c.x / h[0], c.y / h[1], c.z / h[2]))
    if body in ("Head", "UpperTorso", "LowerTorso") or e.length < 1e-6:
        e = e if e.length > 1e-6 else Vector((0, 1, 0))
    else:   # limbs: radial around the limb's long axis unless the piece sits at the very end
        e = Vector((e.x, e.y if abs(e.y) > 0.95 else 0.0, e.z)) if Vector((e.x, 0, e.z)).length > 0.2 else e
    move = to_bl(e.normalized() * (d + THIN_EXTRA))
    return [p + move for p in pts]


def srgb255(rgb):
    return [int(round(max(0, min(1, x)) * 255)) for x in rgb]


scn = bpy.data.scenes.get("SkinKit") or bpy.data.scenes.new("SkinKit")
meta = {"sets": {}, "keepHair": sorted(KEEP_HAIR)}
for code in ALL_CODES:
    P = SETS[code]
    meta["sets"][code] = {"name": P["name"], "stat": P["stat"], "floor": GF["SETS21"][code][0],
                          "colors": {k: srgb255(P["cape" if k == "c" else k]) for k in "mdtgkc"}}

EXTRA = {}   # (set, slot, body, key, j) -> extra clearance added by the auto-fix pass


def cape_parts(parts):
    """(user 2026-12-03) the BACK CAPE of an armor is exported as its own "Cape" pieces so players can hide it (it
    covers the weapon on the back). Still part of the Armor item. Cape = a cloth ("c") panel hanging from the
    shoulders (top y > 0.85, down past y -1.2, behind the body) + the hem tubes along its bottom edge.
    NOT capes: back tabards, coat tails, scarf tails, wings, INT skirt hems."""
    idx = set()
    for i, (v, f, key) in enumerate(parts):
        if key == "c" and len(v) >= 40 and min(p.z for p in v) > 0.45 and max(p.y for p in v) > 0.85                 and min(p.y for p in v) < -1.2:
            idx.add(i)
    if idx:
        for i, (v, f, key) in enumerate(parts):
            if key in ("t", "g") and min(p.z for p in v) > 0.85 and max(p.y for p in v) < -1.2:
                idx.add(i)
    return idx


def build_groups():
    groups = {}
    for code in ALL_CODES:
        for slot0 in SLOTS:
            g = geo_any(code, slot0)
            capes = cape_parts(g.parts) if slot0 == "Armor" else set()
            for i, (v, faces, key) in enumerate(g.parts):
                slot = "Cape" if i in capes else slot0
                c = sum(v, Vector()) / len(v)
                body = body_for(slot, c)
                r = Vector(REST[body])
                lst = groups.setdefault((code, slot, body, key), [])
                pts = clear_push([p - r for p in v], faces, key, slot, body, EXTRA.get((code, slot, body, key, len(lst)), 0.0))
                lst.append((pts, faces))
    return groups


# ---------------------------------------------------------------- GAME-ACCURATE check scene "SkinCheck"
# Each set on the real body + the in-game inner suit (ShirtLong + PantsLong, NOT pushed - exactly what the game
# shows under armor) + the exported pieces at the rest pose. Scan with gear_zfight_check.scan("SkinCheck").
def build_check():
    ck = bpy.data.scenes.get("SkinCheck") or bpy.data.scenes.new("SkinCheck")
    for ob in list(ck.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    G0 = NS["GROUND"]

    def put(name, pts_bl, faces, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in pts_bl], [], faces)
        me.validate()
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        ck.collection.objects.link(ob)

    items = NS["OG"]["all_items"]()
    skin_m = NS["mat"]("skin", (0.95, 0.8, 0.68))
    suit_m = NS["mat"]("suit", (0.07, 0.07, 0.09))
    for i, code in enumerate(ALL_CODES):
        off = Vector(((i % 7) * 4.6, 0, -(i // 7) * 8.0 + G0))
        for part, size in NS["SIZES"].items():
            v, fc = NS["rbox"](size, Vector(REST[part]), 0.04 if part != "Head" else 0.0, 1)
            put(f"{code}_body{part}", [to_bl(p) + off for p in v], fc, skin_m)
        for it in ("ShirtLong", "PantsLong"):
            for p in items[it]:
                if p.name not in SUIT_KEEP:
                    continue
                c = Vector(REST[p.body])
                put(f"{code}_suit{it}{p.name}", [to_bl(Vector(x) + c) + off for x in p.v], p.f, suit_m)
        for (cd, slot, body, key), pieces in ALL_GROUPS.items():
            if cd != code or slot == "Ring":   # the bracelet is widened over gloves / sleeves in game (SkinService)
                continue
            base = to_bl(Vector(REST[body])) + off
            m = NS["mat"](code + key, SETS[code]["cape" if key == "c" else key])
            for j, (pts, fc) in enumerate(pieces):
                put(f"{code}_G~{slot}~{body}~{key}~{j}", [p + base for p in pts], fc, m)
    return ck



# ---------------------------------------------------------------- auto-fix: scan the game-accurate scene, push every
# gear piece that still shares a surface (within FIX_TOL) with another colour a bit further out, repeat
ZF = {}
exec(open(os.path.join(SCRIPTS, "gear_zfight_check.py"), encoding="utf-8").read(), ZF)
FIX_TOL, FIX_STEP = 0.012, 0.012
fix_log = []
for it in range(5):
    ALL_GROUPS = build_groups()
    build_check()
    res = ZF["scan_game"]("SkinCheck", tol=FIX_TOL, raw=True)
    pairs = [x for v in res.values() for x in v]
    fix_log.append(len(pairs))
    if not pairs:
        break

    def pid(n):   # "F1S_G~Armor~UpperTorso~m~3" -> key tuple (None for body / suit)
        if "_G~" not in n:
            return None
        code, rest = n.split("_G~")
        slot, body, key, j = rest.split("~")
        return (code, slot, body, key, int(j))
    for a, b, _d, _g in pairs:
        pa, pb = pid(a), pid(b)
        if pa and pb:
            target = pa if LAYERS.index(pa[3]) > LAYERS.index(pb[3]) else pb
        else:
            target = pa or pb
        EXTRA[target] = EXTRA.get(target, 0.0) + FIX_STEP
print("[SkinExport] auto-fix: overlapping surfaces per pass", fix_log, "- pieces nudged", len(EXTRA))

stats = {}
for f, row in enumerate(GF["ALL"], start=1):
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    groups = {k: v for k, v in ALL_GROUPS.items() if k[0] in row}
    for (code, slot, body, key), pieces in groups.items():
        allv, allf = [], []
        for pts, faces in pieces:
            b = len(allv)
            allv += pts
            allf += [[i + b for i in fc] for fc in faces]
        cen = sum(allv, Vector()) / len(allv)
        name = f"K__{code}__{slot}__{body}__{key}"
        me = bpy.data.meshes.new(name)
        me.from_pydata([p - cen for p in allv], [], allf)
        me.validate()
        m = bpy.data.materials.get("SK_" + key) or bpy.data.materials.new("SK_" + key)
        me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        ob.location = cen
        scn.collection.objects.link(ob)
    for nm, at in (("Anchor_O", (0, 0, 0)), ("Anchor_X", (1.0, 0, 0)), ("Anchor_F", (0, 0, -1.0))):
        v, fc = NS["rbox"]((0.06, 0.06, 0.06), at, 0)
        me = bpy.data.meshes.new(nm)
        me.from_pydata([to_bl(p) for p in v], [], fc)
        ob = bpy.data.objects.new(nm, me)
        scn.collection.objects.link(ob)
    path = os.path.join(OUT, f"skins_F{f}.glb")
    prev = bpy.context.window.scene
    bpy.context.window.scene = scn
    with bpy.context.temp_override(scene=scn, view_layer=scn.view_layers[0]):
        kw = dict(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False, export_apply=True,
                  export_animations=False, export_cameras=False, export_lights=False, export_materials="EXPORT")
        try:
            bpy.ops.export_scene.gltf(export_vertex_color="NONE", **kw)
        except TypeError:
            bpy.ops.export_scene.gltf(export_colors=False, **kw)
    bpy.context.window.scene = prev
    tris = max(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scn.objects)
    stats[f] = (len(scn.objects), tris, round(os.path.getsize(path) / 1024))
# wrist cover per set (user 2026-12-03, the Ring slot = wrist BRACELET): how far each set's Gloves / Armor reach out
# round the arm at the bracelet's height (real vertices, not bounding boxes). SkinService widens the bracelet to it.
# The MAIN shell counts (85th percentile of the points): thin fins / guards may poke through the bracelet.
WRIST_Y, WRIST_H, WRIST_Q = NS["WRIST_Y"], 0.075, 0.85
wrist_pts = {}
for (code, slot, body, key), pieces in ALL_GROUPS.items():
    if slot not in ("Gloves", "Armor") or body not in ("RightLowerArm", "RightHand"):
        continue
    ry = REST[body][1]
    for pts, _f in pieces:
        for p in pts:          # Blender frame, body-local: x = -x, y = z, z = y
            if abs(p.z + ry - WRIST_Y) <= WRIST_H:
                lst = wrist_pts.setdefault((code, slot), ([], []))
                lst[0].append(abs(p.x))
                lst[1].append(abs(p.y))
for (code, slot), (xs, zs) in wrist_pts.items():
    xs.sort()
    zs.sort()
    q = lambda a: round(a[min(len(a) - 1, int(len(a) * WRIST_Q))], 3)
    meta["sets"][code].setdefault("wrist", {})[slot] = [q(xs), q(zs)]
for code in ALL_CODES:
    meta["sets"][code]["cape"] = any(k[0] == code and k[1] == "Cape" for k in ALL_GROUPS)
with open(os.path.join(OUT, "skins_meta.json"), "w", encoding="utf-8") as fh:
    json.dump(meta, fh, indent=1)
for ob in list(scn.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for sn in ("SkinExport",):
    if sn in bpy.data.scenes and len(bpy.data.scenes) > 1:
        bpy.data.scenes.remove(bpy.data.scenes[sn])
print("[SkinExport] floor: (objects, max tris, KB)", stats)
