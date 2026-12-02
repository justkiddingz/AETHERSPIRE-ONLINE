"""
Z-fighting check for gear scenes: finds faces of DIFFERENT objects (= different materials) on the same character that
lie on the same axis-aligned plane, face the same way and overlap -> they flicker when the camera moves.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/gear_zfight_check.py", encoding="utf-8").read())
then  scan("GearFloors")  -> Counter {(objA, objB): overlapping face pairs}. Empty = clean.
"""
import bpy, collections
from mathutils import Vector


def scan(scene_name, tol=0.002, ignore=("skin",)):
    sc = bpy.data.scenes[scene_name]
    buckets = collections.defaultdict(list)
    for ob in sc.objects:
        if ob.type != "MESH" or any(ob.name.endswith("_" + i) for i in ignore):
            continue
        mw, me = ob.matrix_world, ob.data
        tag = ob.name.split("_")[0]
        for p in me.polygons:
            if p.area < 1e-5:
                continue
            n = (mw.to_3x3() @ p.normal).normalized()
            ax = max(range(3), key=lambda k: abs(n[k]))
            if abs(n[ax]) < 0.999:
                continue
            vs = [mw @ me.vertices[i].co for i in p.vertices]
            c = sum(vs, Vector()) / len(vs)
            lo = [min(v[k] for v in vs) for k in range(3)]
            hi = [max(v[k] for v in vs) for k in range(3)]
            buckets[(tag, ax, round(c[ax] / tol))].append((ob.name, lo, hi, n[ax] > 0))
    hits = collections.Counter()
    for key, fs in buckets.items():
        o = [k for k in range(3) if k != key[1]]
        for i in range(len(fs)):
            for j in range(i + 1, len(fs)):
                a, b = fs[i], fs[j]
                if a[0] == b[0] or a[3] != b[3]:
                    continue
                if all(min(a[2][k], b[2][k]) - max(a[1][k], b[1][k]) > 0.01 for k in o):
                    hits[tuple(sorted((a[0], b[0])))] += 1
    return hits


def _faces(ob):
    mw, out = ob.matrix_world, []
    for p in ob.data.polygons:
        n = (mw.to_3x3() @ p.normal).normalized()
        ax = max(range(3), key=lambda k: abs(n[k]))
        if abs(n[ax]) < 0.999 or p.area < 1e-5:
            continue
        vs = [mw @ ob.data.vertices[i].co for i in p.vertices]
        out.append((ax, n[ax] > 0, sum(v[ax] for v in vs) / len(vs), [min(v[k] for v in vs) for k in range(3)],
                    [max(v[k] for v in vs) for k in range(3)]))
    return out


def pairs(scene_name, a_name, b_name, lim=3, tol=0.0045):
    """print where two objects have near-coplanar overlapping faces (to find the piece that causes a scan() hit)"""
    sc = bpy.data.scenes[scene_name]
    A, B, c = _faces(sc.objects[a_name]), _faces(sc.objects[b_name]), 0
    for a in A:
        for b in B:
            if a[0] == b[0] and a[1] == b[1] and abs(a[2] - b[2]) < tol:
                o = [k for k in range(3) if k != a[0]]
                if all(min(a[4][k], b[4][k]) - max(a[3][k], b[3][k]) > 0.01 for k in o):
                    print(a_name, b_name, "axis", a[0], round(a[2], 4), round(b[2], 4),
                          [round(x, 3) for x in a[3]], [round(x, 3) for x in a[4]], "|",
                          [round(x, 3) for x in b[3]], [round(x, 3) for x in b[4]])
                    c += 1
                    if c >= lim:
                        return


def scan_game(scene_name="SkinCheck", tol=0.012, skip_down=True, raw=False):
    """In-game check (scene built by gear_skin_export.build_check): faces of DIFFERENT materials on the same set that
    face the same way, lie within `tol` studs of each other and overlap -> flicker risk in Roblox. At least one side
    must be gear (objects named <set>_body* / <set>_suit* are the character). skip_down: ignore downward faces
    (the MMO camera looks from above). Returns {set: [(a, b, axis, gap)]}."""
    B = collections.defaultdict(list)
    for ob in bpy.data.scenes[scene_name].objects:
        if ob.type != "MESH":
            continue
        mw, me = ob.matrix_world, ob.data
        code = ob.name.split("_")[0]
        matn = me.materials[0].name if me.materials else ""
        for p in me.polygons:
            if p.area < 1e-5:
                continue
            n = (mw.to_3x3() @ p.normal).normalized()
            ax = max(range(3), key=lambda k: abs(n[k]))
            if abs(n[ax]) < 0.995 or (skip_down and ax == 2 and n[ax] < 0):
                continue
            vs = [mw @ me.vertices[i].co for i in p.vertices]
            c = sum(vs, Vector()) / len(vs)
            B[(code, ax, n[ax] > 0, round(c[ax] / tol))].append(
                (ob.name, matn, c[ax], [min(v[k] for v in vs) for k in range(3)], [max(v[k] for v in vs) for k in range(3)]))

    def gear(n):
        return "_body" not in n and "_suit" not in n
    out = collections.defaultdict(set)
    for key in list(B.keys()):
        code, ax, sgn, b = key
        fs = B[key] + B.get((code, ax, sgn, b + 1), [])
        o = [k for k in range(3) if k != ax]
        for i in range(len(B[key])):
            for j in range(i + 1, len(fs)):
                a, c = fs[i], fs[j]
                if a[1] == c[1] or abs(a[2] - c[2]) > tol or not (gear(a[0]) or gear(c[0])):
                    continue
                if all(min(a[4][k], c[4][k]) - max(a[3][k], c[3][k]) > 0.02 for k in o):
                    if raw:
                        out[code].add((a[0], c[0], "XYZ"[ax] + ("+" if sgn else "-"), round(abs(a[2] - c[2]), 4)))
                    else:
                        out[code].add((a[0].split("_", 1)[1].rstrip("0123456789"), c[0].split("_", 1)[1].rstrip("0123456789"),
                                       "XYZ"[ax] + ("+" if sgn else "-"), round(abs(a[2] - c[2]), 4)))
    return out
