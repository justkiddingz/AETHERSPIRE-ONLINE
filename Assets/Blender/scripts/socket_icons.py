"""
Aetherspire - SOCKET SYSTEM ICONS (user 2026-12-10): 2 socket stones (items) + 6 blacksmith sub-menu icons that SAY what they do.
  Items : stone_drill (rock with a drill bit stuck in it), stone_boss (dark crystal in a gold ring)
  Menu  : ic_drill (drill bit boring into a socket plate), ic_boss (extra socket + boss crystal), ic_robux (green hex-ring socket + plus),
          ic_put (gem above an open socket + DOWN arrow), ic_take (gem lifted out of an empty socket + UP arrow), ic_combine (3 gems -> 1 big gem)
Style = asset-art-direction (same render rig + gem builder as gems_set.py: 3/4 ortho, key top-left, rim, Cycles, shadow catcher).
Output: Assets/Icons/Items/Socket/raw/<name>.png (512 px)  -> socket_icons_crop.py makes game/ 128 px + docs/asset_art/socket_icons_compare.png
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/socket_icons.py", encoding="utf-8").read())
Options (set before exec): SOCK_ONLY = ["ic_drill", ...]; GEM_SAMPLES = 64.
"""
import math
import os
import random

# ---- reuse the gem scene (materials, lights, camera, catcher, build_gem, clear) - everything above "import time" in gems_set.py
_src = open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\gems_set.py", encoding="utf-8").read()
_src = _src.split("import time\n\nonly =")[0]
exec(compile(_src, "gems_set_head", "exec"), globals())

OUTD = os.path.join(REPO, "Assets", "Icons", "Items", "Socket", "raw")
os.makedirs(OUTD, exist_ok=True)

STEEL = mat("steel", lin("9AA6B8"), metal=1.0, rough=0.34)
DARK_STEEL = mat("dsteel", lin("4A5568"), metal=1.0, rough=0.4)
BLACK = mat("blk", lin("14161F"), rough=0.5)
# ONE generic gem for Put / Take / Combine (user 2026-12-10: same colour + same shape so the meaning is easy to read)
TYPES["Generic"] = ("22D3EE", 6, [(0, 0), (0.9, 0.95), (0.9, 1.05), (0.55, 1.4), (0, 1.4)], 1.0, (0.9, 1.0), 0, False)
PLATE = mat("plate_navy", lin("33405F"), metal=0.55, rough=0.42)
BIT = mat("bit", lin("AEBBD2"), metal=0.75, rough=0.3, emit=lin("8FA3C4"), emit_k=0.35)
CHUCK = mat("chuck", lin("5E6E8C"), metal=0.6, rough=0.35)
AGOLD = mat("agold", lin("FFC24A"), metal=0.55, rough=0.28, emit=lin("FF9A10"), emit_k=0.22)


def glow(name, hexc, k=3.0):
    return mat(name, lin("FFFFFF"), emit=lin(hexc), emit_k=k)


def mk(name, bm, m, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return obj(name, me, m, smooth)


def group(objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    root = bpy.data.objects.new("root", None)
    COLL.objects.link(root)
    for o in objs:
        o.parent = root
    root.location = loc
    root.rotation_euler = tuple(math.radians(a) for a in rot)
    root.scale = (scale, scale, scale)
    return root


def cyl(name, r1, r2, depth, m, n=16, loc=(0, 0, 0), smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=depth)
    bmesh.ops.translate(bm, vec=(loc[0], loc[1], loc[2] + depth / 2), verts=bm.verts)
    return mk(name, bm, m, smooth)


def box(name, sx, sy, sz, m, loc):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return mk(name, bm, m)


def rock(name, seed, r, m, sub=2, squash=(1, 1, 1), jag=0.16, loc=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    rnd = random.Random(seed)
    for v in bm.verts:
        f = 1 + rnd.uniform(-jag, jag)
        v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2])) * f
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return mk(name, bm, m, False)


def ring_prism(name, n, ro, ri, h, m, rot=0.0, z0=0.0):
    bm = bmesh.new()

    def ring(r, z):
        return [bm.verts.new((r * math.cos(rot + 2 * math.pi * i / n), r * math.sin(rot + 2 * math.pi * i / n), z)) for i in range(n)]
    ob, ot, ib, it = ring(ro, z0), ring(ro, z0 + h), ring(ri, z0), ring(ri, z0 + h)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([ob[i], ob[j], ot[j], ot[i]])
        bm.faces.new([it[i], it[j], ib[j], ib[i]])
        bm.faces.new([ot[i], ot[j], it[j], it[i]])
        bm.faces.new([ib[i], ib[j], ob[j], ob[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mk(name, bm, m)


def drill_bit(r=0.34, length=1.3, lobes=3, twist=9.0, m=None):
    """tip at z=0 (pointing down), shank up; fluted like a real drill bit"""
    bm = bmesh.new()
    N, M = 24, 16
    rings = []
    for j in range(M + 1):
        t = j / M
        rr = max(0.02, r * min(1.0, t / 0.22))   # conical tip over the first 22 %, then the full round body
        ring = []
        for i in range(N):
            th = 2 * math.pi * i / N
            k = 1 + 0.16 * math.cos(lobes * th - twist * t)
            ring.append(bm.verts.new((rr * k * math.cos(th), rr * k * math.sin(th), t * length)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mk("bit", bm, m or STEEL, True)


def arrow(name, up, m, L=1.15, w=0.3, loc=(0, 0, 0)):
    shaft = cyl("sh", w * 0.42, w * 0.42, L * 0.55, m, 12, loc=(0, 0, 0))
    head = cyl("hd", w * 1.15, 0.0, L * 0.45, m, 12, loc=(0, 0, L * 0.55))
    root = group([shaft, head], loc=loc)
    if not up:   # head at the bottom
        root.rotation_euler = (math.pi, 0, 0)
        root.location = (loc[0], loc[1], loc[2] + L)
    return root


def plus(m, s=0.62, t=0.2, loc=(0, 0, 0)):
    h = (s - t) / 2   # three boxes that do not overlap (no glowing seam in the middle)
    a = box("p1", s, t, t, m, loc)
    b = box("p2", t, t, h, m, (loc[0], loc[1], loc[2] + t / 2 + h / 2))
    c = box("p3", t, t, h, m, (loc[0], loc[1], loc[2] - t / 2 - h / 2))
    return group([a, b, c])


def spark(m, loc, r=0.07):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return mk("spark", bm, m)


def socket_plate(rim_m, plate_m, glow_m, ro=1.05, ri=0.5, h=0.32, rot=0.0, core=None):
    parts = [ring_prism("plate", 6, ro, ri, h, plate_m, rot),
             ring_prism("rim", 6, ri + 0.13, ri, h + 0.07, rim_m, rot),
             cyl("floor", ri, ri, 0.04, glow_m, 6, loc=(0, 0, 0.13))]
    for o in parts[2:]:
        o.rotation_euler = (0, 0, rot)
    if core:
        parts.append(cyl("core", ri * 0.55, ri * 0.55, 0.05, core, 6, loc=(0, 0, 0.18)))
        parts[-1].rotation_euler = (0, 0, rot)
    return parts


# ---------------------------------------------------------------- the nine pictures
def stone_variant(tag, rock_hex, vein_hex, bit_m, chuck_m, band_m, spark_hex, veins=3, rock_scale=1.0, vein_k=1.6):
    """rock with a drill bit stuck in it: the Drill Stone and the Boss Socket Stone are the same picture in different colours"""
    rm = mat("rock_" + tag, lin(rock_hex), rough=0.85)
    r = rock("rk", 11, 0.95 * rock_scale, rm, 2, (1.0, 0.85, 0.72), 0.17, loc=(0, 0, 0.62 * rock_scale))
    r2 = rock("rk2", 5, 0.38, rm, 1, (1, 1, 0.8), 0.2, loc=(0.85, -0.35, 0.28))
    ore = glow("ore_" + tag, vein_hex, vein_k)
    spots = [(-0.5, -0.55, 0.62), (0.3, -0.72, 0.5), (0.62, 0.2, 0.95), (-0.2, 0.55, 0.9), (0.95, -0.55, 0.35)][:veins]
    vs = [rock("v", 20 + i, 0.17, ore, 1, (1, 1, 0.7), 0.25, loc=p) for i, p in enumerate(spots)]
    bit = drill_bit(0.36, 1.5, 2, 15.0, bit_m)
    chuck = cyl("chuck", 0.44, 0.44, 0.4, chuck_m, 10, loc=(0, 0, 1.5))
    band = cyl("band", 0.47, 0.47, 0.09, band_m, 10, loc=(0, 0, 1.5))
    g = group([bit, chuck, band], loc=(-0.2, 0.0, 0.85), rot=(0, 20, 0), scale=1.0)
    sp = [spark(glow(f"sp{tag}{i}", spark_hex, 7), p, 0.06 + 0.02 * (i % 2)) for i, p in enumerate([(-0.5, -0.1, 1.05), (-0.35, 0.3, 1.3), (-0.8, 0.15, 1.15), (0.05, -0.3, 1.45), (-0.62, -0.35, 1.5)])]
    return [r, r2, g] + vs + sp


def b_stone_drill():
    return stone_variant("d", "6B7691", "FF9A2E", BIT, CHUCK, AGOLD, "FFB347")


BIT_BOSS = mat("bit_boss", lin("D9B85A"), metal=0.8, rough=0.3, emit=lin("C99A2E"), emit_k=0.3)
CHUCK_BOSS = mat("chuck_boss", lin("3B2A5E"), metal=0.6, rough=0.35)
BAND_BOSS = mat("band_boss", lin("B08CFF"), metal=0.5, rough=0.25, emit=lin("8A3DFF"), emit_k=0.5)


def b_stone_boss():
    return stone_variant("b", "3A2766", "A24DFF", BIT_BOSS, CHUCK_BOSS, BAND_BOSS, "D9B8FF", veins=5, rock_scale=1.08, vein_k=0.9)


def b_stone_silver():
    sm = mat("silv_n", lin("E3E8F2"), metal=1.0, rough=0.16)
    glint = glow("glint", "BFE4FF", 4)
    a = rock("n1", 3, 0.82, sm, 2, (1.0, 0.82, 0.78), 0.11, loc=(0, 0, 0.62))
    b = rock("n2", 8, 0.46, sm, 2, (1, 1, 0.85), 0.14, loc=(0.95, -0.25, 0.36))
    c = rock("n3", 13, 0.32, sm, 1, (1, 1, 0.9), 0.15, loc=(-0.85, -0.4, 0.26))
    st = [spark(glint, p, 0.055) for p in [(0.5, -0.55, 1.2), (-0.45, -0.3, 1.1), (0.0, -0.1, 1.55)]]
    return [a, b, c] + st


def bmesh_sphere(r):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    me = bpy.data.meshes.new("sph")
    bm.to_mesh(me)
    bm.free()
    return me


def ic_drill_variant(tag, plate_m, hole_hex, bit_m, chuck_m, band_m, spark_hex):
    """the Drill-a-socket picture; Extra drill = the SAME picture in violet + gold colours"""
    parts = socket_plate(GOLD, plate_m, glow("hole_" + tag, hole_hex, 3.0), ro=0.98)
    bit = drill_bit(0.34, 1.5, 2, 15.0, bit_m)
    chuck = cyl("chuck", 0.4, 0.4, 0.45, chuck_m, 12, loc=(0, 0, 1.5))
    band = cyl("band", 0.43, 0.43, 0.08, band_m, 12, loc=(0, 0, 1.5))
    cap = cyl("cap", 0.22, 0.22, 0.4, chuck_m, 10, loc=(0, 0, 1.95))
    g = group([bit, chuck, band, cap], loc=(0.0, 0.0, 0.25), rot=(0, 0, 0), scale=1.0)
    sp = [spark(glow(f"ds{tag}{i}", spark_hex, 7), p, 0.06 + 0.02 * (i % 2)) for i, p in enumerate([(0.55, 0.15, 0.7), (-0.6, 0.1, 0.62), (0.3, -0.5, 0.9), (-0.3, 0.5, 0.8), (0.0, -0.62, 0.55), (0.75, -0.2, 1.0)])]
    return parts + [g] + sp


def b_ic_drill():
    return ic_drill_variant("o", STEEL, "FF8A1F", BIT, CHUCK, AGOLD, "FFB347")


def b_ic_boss():
    plate = mat("pl_p", lin("5B4A8C"), metal=0.9, rough=0.35)
    return ic_drill_variant("p", plate, "9B4DFF", BIT_BOSS, CHUCK_BOSS, BAND_BOSS, "D9B8FF")


def b_ic_robux():
    green = mat("rb_g", lin("19B866"), metal=0.7, rough=0.25, coat=1.0)
    ring = ring_prism("rb_ring", 6, 1.0, 0.5, 0.3, green, 0.0)
    ring.rotation_euler = (math.radians(90), 0, 0)
    inner = ring_prism("rb_in", 6, 0.5, 0.4, 0.38, GOLD, 0.0, z0=-0.04)
    inner.rotation_euler = (math.radians(90), 0, 0)
    face = ring_prism("rb_face", 6, 0.92, 0.82, 0.04, GOLD, 0.0, z0=0.28)
    face.rotation_euler = (math.radians(90), 0, 0)
    back = cyl("rb_back", 0.5, 0.5, 0.05, glow("rb_core", "35E08A", 1.6), 6, loc=(0, 0, 0.0))
    back.rotation_euler = (math.radians(90), 0, 0)
    g = group([ring, inner, face, back], loc=(0, 0.1, 1.0), rot=(-38, 0, 0))
    pl = plus(AGOLD, s=0.6, t=0.2)
    pl.location = (1.2, -0.6, 0.45)
    pb = [spark(glow(f"rs{i}", "A8FFD0", 6), p, 0.06) for i, p in enumerate([(-1.0, -0.3, 1.7), (1.05, 0.0, 1.9), (-0.75, 0.2, 0.3)])]
    return [g, pl] + pb


GEM_Z = 0.4   # Put and Take: the gem sits at the SAME height, only the arrow direction differs


def b_ic_put():
    parts = socket_plate(GOLD, PLATE, glow("hole_put", "FFD27A", 2.2), ro=0.95)
    gem = build_gem("Generic", 2, 0)
    gem.location = (0, 0, GEM_Z)
    gem.scale = (1.05, 1.05, 1.05)
    arr = arrow("a", False, AGOLD, L=1.25, loc=(1.4, 0, 0.5))
    return parts + [gem, arr]


def b_ic_take():
    parts = socket_plate(GOLD, PLATE, glow("hole_take", "27304A", 0.6), ro=0.95)
    gem = build_gem("Generic", 2, 0)
    gem.location = (0, 0, GEM_Z)
    gem.scale = (1.05, 1.05, 1.05)
    arr = arrow("a", True, AGOLD, L=1.25, loc=(1.4, 0, 0.5))
    st = [spark(glow(f"tk{i}", "9FC4FF", 6), p, 0.055) for i, p in enumerate([(-0.75, 0.0, 0.9), (0.75, 0.1, 1.0)])]
    return parts + [gem, arr] + st


def b_ic_combine():
    small = []
    for i, (x, y) in enumerate([(-1.0, -0.35), (0.0, -0.85), (1.0, -0.35)]):
        g = build_gem("Generic", 2, 0)
        g.location = (x, y, 0.0)
        g.scale = (0.66, 0.66, 0.66)
        small.append(g)
    big = build_gem("Generic", 2, 0)
    big.location = (0, 0.55, 0.45)
    big.scale = (1.25, 1.25, 1.25)
    halo = torus("halo", 1.25, 0.05, GOLD, loc=(0, 0.95, 1.2), rot=(math.radians(90), 0, 0))
    am = AGOLD
    ars = []
    for (x, y, rz) in [(-0.5, 0.0, -35), (0.0, -0.3, 0), (0.5, 0.0, 35)]:
        c = cyl("tri", 0.17, 0.0, 0.34, am, 10, loc=(0, 0, 0))
        ars.append(group([c], loc=(x, y, 0.1), rot=(-90, 0, rz)))
    st = [spark(glow(f"cs{i}", "BFF6FF", 6), p, 0.065) for i, p in enumerate([(-1.1, 0.9, 1.9), (1.15, 0.7, 1.5), (0.0, 0.3, 2.7)])]
    return small + [big, halo] + ars + st


BUILDERS = [("stone_drill", b_stone_drill), ("stone_boss", b_stone_boss),
            ("ic_drill", b_ic_drill), ("ic_boss", b_ic_boss), ("ic_robux", b_ic_robux),
            ("ic_put", b_ic_put), ("ic_take", b_ic_take), ("ic_combine", b_ic_combine)]

if globals().get("SOCK_NORENDER"):   # only define the builders (used by socket_stones_export.py)
    raise SystemExit
BUILDERS_ALL = BUILDERS + [("stone_silver", b_stone_silver)] if "b_stone_silver" in globals() else BUILDERS
if globals().get("SOCK_PREVIEW"):   # no export: put the named builders side by side in the scene, the user looks in Blender
    clear()
    names = SOCK_PREVIEW
    for i, nm in enumerate(names):
        fn = dict(BUILDERS_ALL)[nm]
        ob = fn()
        group(ob, loc=((i - (len(names) - 1) / 2) * globals().get("SOCK_SPACING", 3.4), 0, 0))
    cd.ortho_scale = 4.4 + globals().get("SOCK_SPACING", 3.4) * len(names) * 0.8
    cam.location = (0, -dist * math.cos(el), dist * math.sin(el) + 1.4)
    print("PREVIEW READY", names)
    raise SystemExit
sc.render.resolution_x = sc.render.resolution_y = 512
cd.ortho_scale = 5.2
cam.location = (0, -dist * math.cos(el), dist * math.sin(el) + 1.4)
only = globals().get("SOCK_ONLY") or [n for n, _ in BUILDERS]
for name, fn in BUILDERS:
    if name not in only:
        continue
    clear()
    objs = fn()
    # everything built at z=0 stands on the catcher; objects that are not yet under a root are grouped so clear() sees them
    sc.render.filepath = os.path.join(OUTD, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
print("SOCKET ICONS DONE")
