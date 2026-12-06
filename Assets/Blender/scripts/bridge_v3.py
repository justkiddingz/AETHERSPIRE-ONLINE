"""
Aetherspire Online - floor-to-floor bridge v3 (2026-12-06): ONE continuous long bridge, any length (the v2 bridge was 41 studs and the
stretched / tiled copies looked wrong: pillars collided mid-span).  Same look as bridge_v2 (inn_v2.py kit + palette), widened to the
in-game 22 stud walkway (7.7 m), pillars + lanterns + banners ONLY at the two ends, lantern posts along the rails, deeper timber arch.
Origin = centre of the deck TOP surface; deck runs along local Y (Roblox Z after import).  Collider in game stays the old walk Part.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/bridge_v3.py", encoding="utf-8").read())
  -> builds collection "BridgeV3" for 92.5 and 90 stud bridges and exports Assets/Blender/BridgeV3/Bridge_92.glb / Bridge_90.glb
     (+ _parts.json / _palette.json, same format as export_desert_glb.py).
"""
import bpy, math, random, json, os, re
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
DH_KIT_ONLY = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "inn_v2.py"), encoding="utf-8").read(), globals())
PAL.update({"clothCream": hexc("F4ECD8")})
K = 2.85
W = 7.7                    # deck width (X), metres = 22 studs
DECK_T = 0.22
END_EXTRA = 1.2            # sills + lantern arms beyond the deck on both ends (measured on bridge_v2: bbox 15.6 m for L 14.4)


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def seg3(k, col, p0, p1, t):
    p0, p1 = Vector(p0), Vector(p1)
    z = (p1 - p0).normalized()
    x = z.cross(Vector((0, 0, 1)))
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    k.box(col, (p0 + p1) / 2, (t, t, (p1 - p0).length), basisM(x, y, z))


def pillar(k, x, y, h=2.4):
    z = -0.6
    k.box("stoneDark", (x, y, z + 0.2), (1.05, 1.05, 0.4), bevel=0.05, jitter=0.03)
    z += 0.4
    i = 0
    while z < h - 0.3:
        bh = 0.55
        s = 0.82 - i * 0.03 + random.uniform(-0.03, 0.03)
        k.box("stone" if i % 2 == 0 else "stoneDark", (x, y, z + bh / 2), (s, s, bh - 0.03), rz(random.uniform(-5, 5)), bevel=0.05, jitter=0.03)
        z += bh
        i += 1
    k.box("stoneDark", (x, y, z + 0.1), (0.98, 0.98, 0.2), bevel=0.04)
    k.pyramid("roofRed", (x, y, z + 0.2), 0.55, 0.45)
    k.gem("gold", (x, y, z + 0.72), (0.08, 0.08, 0.1), segs=6, rings=4)
    return z


def hanging_lantern(k, x, y, z, out):
    o = Vector(out)
    k.box("iron", Vector((x, y, z)) + o * 0.45, (0.06, 0.06, 0.06))
    seg3(k, "iron", (x, y, z), Vector((x, y, z)) + o * 0.7, 0.07)
    c = Vector((x, y, z - 0.35)) + o * 0.7
    k.box("iron", c + Vector((0, 0, 0.2)), (0.3, 0.3, 0.06))
    k.box("iron", c - Vector((0, 0, 0.18)), (0.26, 0.26, 0.05))
    k.box("lampglow", c, (0.2, 0.2, 0.28))
    k.pyramid("iron", c + Vector((0, 0, 0.22)), 0.18, 0.16)
    seg3(k, "iron", Vector((x, y, z)) + o * 0.7, c + Vector((0, 0, 0.3)), 0.03)


def banner(k, x, y, z, face_y):
    k.box("iron", (x, y + face_y * 0.46, z + 0.02), (0.75, 0.06, 0.06))
    pts = [(-0.3, 0), (-0.3, -1.1), (0, -0.85), (0.3, -1.1), (0.3, 0)]
    k.prism("accentBlue", pts, 0.05, basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), (x, y + face_y * 0.47, z)))
    k.box("gold", (x, y + face_y * 0.5, z - 0.05), (0.62, 0.04, 0.08))
    k.box("gold", (x, y + face_y * 0.5, z - 0.5), (0.18, 0.04, 0.18), Matrix.Rotation(math.pi / 4, 4, "Y"))
    k.box("aether", (x, y + face_y * 0.52, z - 0.5), (0.09, 0.04, 0.09), Matrix.Rotation(math.pi / 4, 4, "Y"))


def lamp_post(k, x, y, side):
    """tall rail post with a hanging lantern pointing to the outside edge"""
    k.box("wood", (x, y, 1.0), (0.2, 0.2, 2.0), bevel=0.02)
    k.gem("woodLight", (x, y, 2.04), (0.12, 0.12, 0.09), segs=6, rings=3)
    hanging_lantern(k, x, y, 1.9, (side, 0, 0))


def build_bridge(L):
    random.seed(9)
    k = Kit("Bridge")
    for s in (-1, 1):   # heavy stringers
        k.box("wood", (s * (W / 2 - 0.15), 0, -DECK_T - 0.2), (0.34, L + 0.2, 0.45), bevel=0.04)
    n = int(L / 0.5)
    for i in range(n):  # staggered deck planks
        y = -L / 2 + (i + 0.5) * L / n
        k.box("woodLight" if i % 3 else "wood", (random.uniform(-0.06, 0.06), y, -DECK_T / 2 + random.uniform(-0.02, 0.02)),
              (W - 0.1 + random.uniform(-0.2, 0.1), L / n - 0.05, DECK_T), rz(random.uniform(-1.5, 1.5)), bevel=0.02)
        if i % 4 == 0:
            for s in (-1, 1):
                k.box("iron", (s * (W / 2 - 0.35), y, 0.005), (0.08, 0.08, 0.02))
    # rails: posts every ~1.75 m, top / mid rail, rope swags
    posts = max(4, int(round((L - 2.0) / 1.75)))
    step = (L - 2.0) / posts
    for s in (-1, 1):
        x = s * (W / 2 - 0.12)
        for i in range(posts + 1):
            y = -L / 2 + 1.0 + i * step
            k.box("wood", (x, y, 0.55), (0.18, 0.18, 1.1), bevel=0.02)
            k.gem("woodLight", (x, y, 1.15), (0.11, 0.11, 0.08), segs=6, rings=3)
            if i < posts:
                y2 = y + step
                for j in range(3):
                    t0, t1 = j / 3, (j + 1) / 3
                    sag = lambda t: 0.82 - 0.22 * math.sin(t * math.pi)
                    seg3(k, "clothCream", (x, y + (y2 - y) * t0, sag(t0)), (x, y + (y2 - y) * t1, sag(t1)), 0.05)
        k.box("woodLight", (x, 0, 1.08), (0.14, L - 1.8, 0.12), bevel=0.02)
        k.box("wood", (x, 0, 0.42), (0.1, L - 1.8, 0.09))
    # lantern posts along the rails (every ~7 m, staggered), clear of the end pillars
    nlp = max(1, int(round((L - 7.0) / 7.0)))
    for i in range(nlp):
        y = -L / 2 + 3.5 + (L - 7.0) * (i + 0.5) / nlp
        for s in (-1, 1):
            lamp_post(k, s * (W / 2 - 0.12), y + (0.9 if s > 0 else -0.9), s)
    # underneath: deep timber arch truss + braces + cross beams (long span)
    sagd = 0.9 + 0.045 * L
    for s in (-1, 1):
        x = s * (W / 2 - 0.25)
        m = max(8, int(round(L / 1.4)))
        pts = [Vector((x, -L / 2 + 0.3 + (L - 0.6) * t / m, -0.5 - sagd * math.sin(math.pi * t / m))) for t in range(m + 1)]
        for i in range(m):
            seg3(k, "wood", pts[i], pts[i + 1], 0.3)
        for i in range(1, m, 2):
            seg3(k, "woodLight", pts[i], Vector((x, pts[i].y, -DECK_T - 0.3)), 0.16)
    nb = max(5, int(round(L / 3.2)))
    for i in range(nb):
        y = -L / 2 + 1.5 + i * (L - 3.0) / (nb - 1)
        k.box("wood", (0, y, -DECK_T - 0.42), (W - 0.2, 0.22, 0.2), bevel=0.02)
    for i in range(nb - 1):   # X braces between cross beams
        y0 = -L / 2 + 1.5 + i * (L - 3.0) / (nb - 1)
        y1 = y0 + (L - 3.0) / (nb - 1)
        seg3(k, "wood", (-W / 2 + 0.4, y0, -DECK_T - 0.45), (W / 2 - 0.4, y1, -DECK_T - 0.45), 0.14)
        seg3(k, "wood", (W / 2 - 0.4, y0, -DECK_T - 0.45), (-W / 2 + 0.4, y1, -DECK_T - 0.45), 0.14)
    # end gates: stone pillars with lanterns + banners, stone sill (ONLY here, never mid-span)
    for sy in (-1, 1):
        y = sy * (L / 2 - 0.35)
        k.box("stone", (0, sy * (L / 2 + 0.05), -0.12), (W + 0.6, 0.7, 0.3), bevel=0.05, jitter=0.03)
        for sx in (-1, 1):
            x = sx * (W / 2 + 0.25)
            top = pillar(k, x, y)
            hanging_lantern(k, x, y, top - 0.3, (0, sy, 0))
            banner(k, x, y, top - 0.35, -sy)
    return k


def export(objs, glb_path):
    tmp = bpy.data.collections.new("_export_tmp")
    bpy.context.scene.collection.children.link(tmp)
    parts, copies = {}, []
    for ob in objs:
        me = ob.data.copy()
        me.transform(ob.matrix_world)
        for v in me.vertices:
            v.co = v.co * K
        vs = [v.co for v in me.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        for v in me.vertices:
            v.co -= c
        cp = bpy.data.objects.new(ob.name + "_x", me)
        cp.location = c
        tmp.objects.link(cp)
        copies.append((cp, ob.name))
        parts[ob.name] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)], "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
    for cp, name in copies:
        cp.name = name + "_E"
        cp.data.name = name
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for cp, _ in copies:
        cp.select_set(True)
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=True, export_cameras=False, export_lights=False)
    base = os.path.splitext(glb_path)[0]
    pal = {}
    for ob in objs:
        m = ob.data.materials[0]
        col = re.sub(r"\.\d+$", "", ob.name)
        pal[col] = [round(255 * x) for x in m.diffuse_color[:3]]
    with open(base + "_parts.json", "w") as f:
        json.dump(parts, f, indent=1)
    with open(base + "_palette.json", "w") as f:
        json.dump(pal, f, indent=1)
    for cp, _ in copies:
        me = cp.data
        bpy.data.objects.remove(cp, do_unlink=True)
        bpy.data.meshes.remove(me)
    bpy.data.collections.remove(tmp)
    return parts


OUT = os.path.join(REPO, "Assets", "Blender", "BridgeV3")
RESULT = {}
for tag, studs in (("92", 92.5), ("90", 90.0)):
    coll = reset_collection("BridgeV3_" + tag)
    L = studs / K - END_EXTRA
    objs = build_bridge(L).finish()
    parts = export(objs, os.path.join(OUT, f"Bridge_{tag}.glb"))
    ys = [p["size"][1] for p in parts.values()]
    RESULT[tag] = (round(L, 2), round(max(ys), 1), sum(len(o.data.polygons) for o in objs))
print("BRIDGE_V3 (L m, longest part studs, faces):", RESULT)
