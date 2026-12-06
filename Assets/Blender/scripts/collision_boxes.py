"""
(v2: ISLAND method - see bottom of the docstring)
Collision boxes for the Floor 3 desert props (user 2026-12-06: "the columns' collision outline is too big, I walk into a wall / into air - split it into
pieces placed side by side, same for the other models").
Cause: the solid MeshParts used CollisionFidelity Hull, and every colour mesh of a prop merges ALL its separate pieces (3 columns, 4 hoodoos ...), so the
convex hull filled the gaps between them. Fix: split each prop's solid geometry with a k-d split that cuts along EMPTY gaps until each leaf is
mostly filled, and write one tight box per leaf (studs, Roblox axes, relative to the prop pivot = G_ handle). A prop that stays one filled mass
("massif": boulders, mesas) is written with mode "hull" (keep Hull on its meshes, drop the old oversized Collider box).
Writes Assets/Blender/Floor3Desert/collision_boxes.json.  Run with scene DesertKit2 loaded:
    exec(open(r"<repo>/Assets/Blender/scripts/collision_boxes.py", encoding="utf-8").read())
"""
import bpy, json, os, math, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Floor3Desert", "collision_boxes.json")
K = 2.85
CELL = 0.4
SOLID = {
    "ButteSmall": ["red1", "red2", "red3", "red4", "red5"],
    "Cairn": ["rock", "rockDark", "rockLight", "rockPale"],
    "ColossusSeated": ["gold", "lapis", "lime", "limeDeep", "limeLight", "limeShade", "turq"],
    "ColumnsBroken": ["lime", "limeDeep", "limeLight", "limeShade"],
    "FriezeWall": ["lapis", "lime", "limeLight", "limeShade", "sandLight", "turq"],
    "HoodooCluster": ["red1", "red2", "red3", "red4", "red5"],
    "MesaL": ["red1", "red2", "red3", "red4", "red5"],
    "MesaM": ["red1", "red2", "red3", "red4", "red5"],
    "ObeliskTall": ["gold", "lime", "limeDeep", "limeLight", "limeShade", "turq"],
    "RockBoulderL": ["rock", "rockDark", "rockLight", "rockPale"],
    "RockBoulderM": ["rock", "rockDark", "rockLight", "rockPale"],
    "RockSpires": ["rock", "rockDark", "rockRed"],
    "SunStele": ["gold", "goldDeep", "lime", "limeDeep", "limeLight", "turq"],
    "WagonWreck": ["red2", "red3", "red4", "rockPale", "wagonCloth", "wagonWood"],
    "ColumnRow": ["lime", "limeDeep", "limeLight", "limeShade", "gold", "turq", "lapis", "sandLight"],
    "PylonGate": ["lime", "limeDeep", "limeLight", "limeShade", "gold", "turq", "lapis", "goldDeep"],
    "RibcageGiant": ["bone", "boneDark"],
    "SpineArc": ["bone", "boneDark"],
    "BuriedStairs": ["lime", "limeDeep", "limeLight", "limeShade", "sandLight"],
    "SkullBig": ["bone", "boneDark", "rockPale"],
}


def islands_of(prop, suffixes):
    """separate pieces (connected polygon islands) of the prop's solid meshes -> list of (lo, hi) in handle-local metres"""
    handle = bpy.data.objects["G_" + prop]
    inv = handle.matrix_world.inverted()
    out = []
    for s in suffixes:
        ob = bpy.data.objects.get(f"{prop}_{s}")
        if not ob:
            continue
        m = inv @ ob.matrix_world
        me = ob.data
        parent = list(range(len(me.vertices)))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for p in me.polygons:
            vs = list(p.vertices)
            for v in vs[1:]:
                ra, rb = find(vs[0]), find(v)
                if ra != rb:
                    parent[ra] = rb
        groups = {}
        for i, v in enumerate(me.vertices):
            groups.setdefault(find(i), []).append(m @ v.co)
        for pts in groups.values():
            if len(pts) >= 4:
                out.append(bbox(pts))
    return out


def bbox(pts):
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def vol(b):
    e = b[1] - b[0]
    return max(e.x, 0.01) * max(e.y, 0.01) * max(e.z, 0.01)


def inter(a, b, gap=0.06):
    lo = Vector((max(a[0].x, b[0].x), max(a[0].y, b[0].y), max(a[0].z, b[0].z)))
    hi = Vector((min(a[1].x, b[1].x), min(a[1].y, b[1].y), min(a[1].z, b[1].z)))
    e = hi - lo
    return e.x >= -gap and e.y >= -gap and e.z >= -gap, max(e.x, 0) * max(e.y, 0) * max(e.z, 0)


def union(a, b):
    return (Vector((min(a[0].x, b[0].x), min(a[0].y, b[0].y), min(a[0].z, b[0].z))),
            Vector((max(a[1].x, b[1].x), max(a[1].y, b[1].y), max(a[1].z, b[1].z))))


def merge(boxes, waste=1.3):
    """greedy: join two boxes that touch / overlap when the joined box adds at most (waste-1) empty volume"""
    boxes = list(boxes)
    changed = True
    while changed:
        changed = False
        boxes.sort(key=lambda b: -vol(b))
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                ok, iv = inter(boxes[i], boxes[j])
                if not ok:
                    continue
                u = union(boxes[i], boxes[j])
                if vol(u) <= waste * (vol(boxes[i]) + vol(boxes[j]) - iv):
                    boxes[i] = u
                    del boxes[j]
                    changed = True
                    break
            if changed:
                break
    return boxes


result, report = {}, []
HULL = {"ButteSmall", "Cairn", "MesaL", "MesaM", "RockBoulderL", "RockBoulderM", "ObeliskTall", "SunStele"}
for prop, sfx in SOLID.items():
    if prop in HULL:
        result[prop] = {"mode": "hull", "boxes": []}
        report.append(f"{prop}: hull")
        continue
    isl = islands_of(prop, sfx)
    merged = merge(isl)
    boxes = []
    for lo, hi in merged:
        ext = hi - lo
        if hi.z < 0.05 or lo.z > 2.6:  # underground / out of reach (> ~7.4 studs above the ground)
            continue
        if max(ext.x, ext.y, ext.z) < 0.5 or max(ext.x, ext.y) < 0.2:  # tiny rubble: walk through
            continue
        sh = 0.03
        lo2 = Vector((lo.x + ext.x * sh, lo.y + ext.y * sh, max(lo.z, 0.0)))
        hi2 = Vector((hi.x - ext.x * sh, hi.y - ext.y * sh, hi.z))
        c = (lo2 + hi2) / 2
        s = hi2 - lo2
        boxes.append([round(-c.x * K, 2), round(c.z * K, 2), round(c.y * K, 2), round(s.x * K, 2), round(s.z * K, 2), round(s.y * K, 2)])
    result[prop] = {"mode": "boxes", "boxes": boxes}
    report.append(f"{prop}: {len(isl)} islands -> {len(merged)} merged -> {len(boxes)} boxes")
with open(OUT, "w") as fh:
    json.dump(result, fh, indent=1)
print(" | ".join(report))
