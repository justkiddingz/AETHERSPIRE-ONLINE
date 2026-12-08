"""SWORD & SHIELD REWORK game meshes, "fortress of light" (approved preview sws_rework_all.py, user 2026-12-08 "เอาของดาบโล่เข้าเกมได้เลย").
Same mapping as bow_rw_kit.py / spear_rw_kit.py: authored with loc3(roblox) -> blender (-x, z, y), so local coords in game = the numbers here.
Export: Assets/Blender/SwsRework/SwsReworkKit.glb -> Studio ReplicatedStorage.Assets.FX.SwsReworkFX
"""
import os, math
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(compile(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_rw_kit.py"), encoding="utf-8").read()
             .split("# ---------------- great bow limbs")[0]
             .replace('"BowReworkKit"', '"SwsReworkKit"'), "kit_head", "exec"))
OUT = os.path.join(REPO, "Assets", "Blender", "SwsRework", "SwsReworkKit.glb")


def flat(name, polys, th):
    bm = bmesh.new()
    for poly in polys:
        prism(bm, [(x, y, 0) for x, y in poly], th)
    finish(name, bm)


def R(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------------- crenellated wall (base at y 0, XY plane)
CREN = [(-1.7, 0), (1.7, 0), (1.7, 4.2), (1.0, 4.2), (1.0, 3.6), (0.35, 3.6), (0.35, 4.2), (-0.35, 4.2), (-0.35, 3.6), (-1.0, 3.6), (-1.0, 4.2), (-1.7, 4.2)]
flat("WallBody", [CREN], 0.2)
flat("WallBase", [R(-1.7, 0, 1.7, 0.35)], 0.36)
flat("WallBand", [R(-1.7, 3.05, 1.7, 3.35)], 0.36)
flat("WallCross", [R(-0.18, 0.8, 0.18, 2.7), R(-0.75, 1.9, 0.75, 2.2)], 0.34)
frame = []
c = Vector((0, 2.1, 0))
for i in range(len(CREN)):
    a, b = Vector((*CREN[i], 0)), Vector((*CREN[(i + 1) % len(CREN)], 0))
    bi, ai = c + (b - c) * 0.9, c + (a - c) * 0.9
    frame.append([(a.x, a.y), (b.x, b.y), (bi.x, bi.y), (ai.x, ai.y)])
flat("FrameWall", frame, 0.18)
flat("FrameCross", [R(-0.12, 1.0, 0.12, 2.7), R(-0.6, 2.0, 0.6, 2.22)], 0.2)

# ---------------- gate
flat("GatePosts", [R(-2.5, 0, -1.9, 3.4), R(1.9, 0, 2.5, 3.4)], 0.55)
arch = []
for i in range(10):
    a, b = math.pi * i / 10, math.pi * (i + 1) / 10
    arch.append([(math.cos(j) * r, 3.4 + math.sin(j) * r * 0.75) for j, r in ((a, 2.5), (b, 2.5), (b, 1.9), (a, 1.9))])
flat("GateArch", arch, 0.5)
flat("GateBars", [R(x - 0.09, 0.2, x + 0.09, 4.4) for x in (-1.2, -0.4, 0.4, 1.2)], 0.2)
flat("GateRails", [R(-1.9, y, 1.9, y + 0.16) for y in (1.1, 2.5)], 0.24)
flat("GateSpire", [[(-0.45, 4.9), (0.45, 4.9), (0, 5.9)]], 0.3)

# ---------------- battlement tooth, floor tile, floor cross
flat("Merlon", [[(-0.9, 0), (0.9, 0), (0.9, 1.5), (0.45, 1.5), (0.45, 1.0), (-0.45, 1.0), (-0.45, 1.5), (-0.9, 1.5)]], 0.28)
flat("MerlonBand", [R(-0.9, 0.3, 0.9, 0.55)], 0.34)
flat("Tile", [[(-0.9, 0), (0, -0.9), (0.9, 0), (0, 0.9)]], 0.05)
flat("TileCross", [R(-0.12, -0.65, 0.12, 0.65), R(-0.45, 0.08, 0.45, 0.3)], 0.1)
flat("CrossLong", [[(-0.45, -2.2), (0.45, -2.2), (0.2, 4.0), (-0.2, 4.0)]], 0.05)
flat("CrossBar", [R(-2.6, 0.8, 2.6, 1.35)], 0.05)

# ---------------- church window (Second Wind)
outline = [(-2.4, 0), (-2.4, 4.2)] + [(-2.4 + 2.4 * math.sin(i / 8 * math.pi / 2), 4.2 + 2.9 * (1 - math.cos(i / 8 * math.pi / 2))) for i in range(1, 9)]
outline += [(-x, y) for x, y in reversed(outline[:-1])]
win = []
c = Vector((0, 3.0, 0))
for a, b in zip(outline, outline[1:]):
    va, vb = Vector((*a, 0)), Vector((*b, 0))
    bi, ai = c + (vb - c) * 0.88, c + (va - c) * 0.88
    win.append([(va.x, va.y), (vb.x, vb.y), (bi.x, bi.y), (ai.x, ai.y)])
flat("WinArch", win, 0.16)
flat("WinBars", [R(-0.09, 0, 0.09, 6.4), R(-2.2, 2.2, 2.2, 2.38), R(-2.2, 4.2, 2.2, 4.36)], 0.1)

# ---------------- basic attack: crest + cuts
flat("Crest", [[(0, -0.9), (0.55, -0.4), (0.7, 0.2), (0.7, 0.7), (0, 0.52), (-0.7, 0.7), (-0.7, 0.2), (-0.55, -0.4)]], 0.08)
flat("CrestCross", [R(-0.09, -0.6, 0.09, 0.42), R(-0.42, 0.02, 0.42, 0.2)], 0.14)


def crescent(name, width, span=2.0, n=18):  # radius 1, XY plane, bulging toward +Y
    polys = []
    pts = []
    for i in range(n + 1):
        u = i / n
        a = math.pi / 2 - span / 2 + span * u
        w = width * math.sin(math.pi * u) + 0.008
        pts.append(((math.cos(a), math.sin(a)), (math.cos(a) * (1 - w), math.sin(a) * (1 - w))))
    for (o0, i0), (o1, i1) in zip(pts, pts[1:]):
        polys.append([o0, o1, i1, i0])
    flat(name, polys, 0.04)


crescent("Cres", 0.21)
crescent("CresThin", 0.08)


# ---------------- rings / stars (XZ plane, radius 1), diamond
def ring(name, width, gaps=True):
    bm = bmesh.new()
    for i in range(48):
        if gaps and i % 12 in (10, 11):
            continue
        prism(bm, [(math.cos(j / 48 * math.tau) * r, 0, math.sin(j / 48 * math.tau) * r) for j, r in ((i, 1), (i + 1, 1), (i + 1, 1 + width), (i, 1 + width))], 0.04)
    finish(name, bm)


ring("RingGap", 0.13)
ring("RingThin", 0.06)


def star(name, n):
    bm = bmesh.new()
    for i in range(n):
        a = i / n * math.tau
        r = 1.0 if i % 2 == 0 else 0.55
        prism(bm, [(math.cos(a - 0.15) * 0.2, 0, math.sin(a - 0.15) * 0.2), (math.cos(a) * r, 0, math.sin(a) * r),
                   (math.cos(a + 0.15) * 0.2, 0, math.sin(a + 0.15) * 0.2)], 0.05)
    finish(name, bm)


star("Burst", 12)
star("Burst16", 16)

bm = bmesh.new()
v = [bm.verts.new(loc3(*p)) for p in ((0.5, 0, 0), (-0.5, 0, 0), (0, 0.5, 0), (0, -0.5, 0), (0, 0, 0.5), (0, 0, -0.5))]
for a in (0, 1):
    for b in (2, 3):
        for cc in (4, 5):
            bm.faces.new([v[a], v[b], v[cc]])
finish("Dia", bm)


# ---------------- buff emblems (XY plane, turned to face the screen in game)
def arc(r0, r1, a0, a1, n=24):
    out = []
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        out.append([(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0),
                    (math.cos(b) * r1, math.sin(b) * r1), (math.cos(a) * r1, math.sin(a) * r1)])
    return out


flat("EmDisc", [[(math.cos(i / 8 * math.tau + math.pi / 8) * 1.9, math.sin(i / 8 * math.tau + math.pi / 8) * 1.9) for i in range(8)]], 0.05)
teeth = []
for i in range(8):
    a = i / 8 * math.tau
    co, si = math.cos(a), math.sin(a)
    teeth.append([(co * r - si * w, si * r + co * w) for r, w in ((1.98, -0.3), (2.4, -0.3), (2.4, 0.3), (1.98, 0.3))])
flat("EmRing", arc(1.78, 2.02, 0, math.tau, 48) + teeth, 0.05)
flat("EmArcA", arc(1.46, 1.66, 0.3, 2.9), 0.05)
flat("EmArcB", arc(1.5, 1.6, 3.5, 5.6), 0.05)
flat("SymShield", [[(0, -1.25), (0.75, -0.6), (0.95, 0.25), (0.95, 1.0), (0, 0.75), (-0.95, 1.0), (-0.95, 0.25), (-0.75, -0.6)]], 0.08)
flat("SymShieldCross", [R(-0.13, -0.85, 0.13, 0.6), R(-0.6, 0.0, 0.6, 0.27)], 0.08)
flat("SymNail", [R(-0.18, -0.6, 0.18, 0.95), [(-0.42, -0.55), (0.42, -0.55), (0, -1.35)], R(-0.7, 0.95, 0.7, 1.28)], 0.08)
links = []
for x in (-0.72, 0.72):
    links += [R(x - 0.34, 0.34, x + 0.34, 0.48), R(x - 0.34, -0.34, x + 0.34, -0.2), R(x - 0.34, -0.2, x - 0.2, 0.34), R(x + 0.2, -0.2, x + 0.34, 0.34)]
flat("SymLinks", links, 0.08)
flat("SymHeal", [R(-0.24, -1.1, 0.24, 1.1), R(-0.72, 0.08, 0.72, 0.56)], 0.08)
wings = []
for s in (-1, 1):
    for i in range(3):
        y = 0.2 - i * 0.42
        wings.append([(s * 0.35, y - 0.12), (s * (1.35 - i * 0.2), y + 0.45), (s * (1.15 - i * 0.2), y), (s * 0.35, y - 0.34)])
flat("SymWings", wings, 0.08)

for name, pt in (("REF", (0, 0, 0)), ("AXIS", (1, 2, 3))):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.1)
    for vv in bm.verts:
        vv.co += Vector(loc3(*pt))
    finish(name, bm)

for o in SC.collection.all_objects:
    o.select_set(o in made)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
bpy.context.window.scene = prev
print("[SWS KIT]", len(made), "meshes", sum(len(o.data.polygons) for o in made), "faces ->", os.path.getsize(OUT))
