"""DAGGER buff emblems (user 2026-12-04 "ไปทำบัฟของ dagger ต่อหน่อย"): the buff-emblem STANDARD (feedback-buff-emblem-height:
centre shape says what the buff does, standard frame = outer full ring r1.75 + half rings r1.52 / r1.32 turning opposite ways,
mist, feet + 10.6 studs) in the dagger's SHADOW PURPLE family (lilac core + violet aura, deep purple-black outline in game).
  * Shadow Edge   (crit chance)          : two daggers CROSSED, tips up, a sharp 4-point glint where the blades cross
  * Phantom Tempo (attack + move speed)  : one dagger flying to the right with 3 curved GHOST WISPS streaming behind it
                                           (curved wisps, not Rapid Nock's straight speed dashes)
  * Shadow Dance  (crit + tempo, clone)  : two daggers chasing each other round a circle (pinwheel) - you and your shadow
Same build as hawk / rapid / sniper: flat in the X/Z plane (normal = Y, faces -Y = the front), studs, one object per colour,
core + thin aura copy so it reads from the front AND the back. Scene "DaggerEmblems" = lineup preview (front camera).
    exec(open(r"<repo>/Assets/Blender/scripts/dagger_emblems.py", encoding="utf-8").read())
"""
import bpy
import math

LILAC = (0.74, 0.60, 1.0)
VIOLET = (0.55, 0.36, 0.95)
DEEP = (0.16, 0.06, 0.30)
WHITE = (0.95, 0.93, 1.0)
T = 0.06
SCENE = "DaggerEmblems"


def _mat(name, rgb, emit):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def _plate(vs, fs, outline, y, t=T):
    i0, n = len(vs), len(outline)
    for x, z in outline:
        vs.append((x, y - t / 2, z))
    for x, z in outline:
        vs.append((x, y + t / 2, z))
    fs.append(tuple(range(i0, i0 + n)))
    fs.append(tuple(reversed(range(i0 + n, i0 + 2 * n))))
    for k in range(n):
        a, b = i0 + k, i0 + (k + 1) % n
        fs.append((a, b, b + n, a + n))


def _arc(vs, fs, r, w, a0, a1, y, t=T, segs=None):
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    segs = segs or max(8, int(64 * abs(a1 - a0) / (2 * math.pi)))
    n = segs if full else segs + 1
    rows = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / segs
        c, s = math.cos(a), math.sin(a)
        rows.append(len(vs))
        for rr, yy in ((r - w / 2, y - t / 2), (r + w / 2, y - t / 2), (r + w / 2, y + t / 2), (r - w / 2, y + t / 2)):
            vs.append((c * rr, yy, s * rr))
    for i in range(n if full else n - 1):
        A, B = rows[i], rows[(i + 1) % n]
        for k in range(4):
            fs.append((A + k, A + (k + 1) % 4, B + (k + 1) % 4, B + k))
    if not full:
        fs.append(tuple(rows[0] + k for k in (3, 2, 1, 0)))
        fs.append(tuple(rows[-1] + k for k in range(4)))


def _xf(polys, ang_deg, dx=0.0, dz=0.0, s=1.0):
    a = math.radians(ang_deg)
    c, sn = math.cos(a), math.sin(a)
    return [[(dx + s * (x * c - z * sn), dz + s * (x * sn + z * c)) for x, z in p] for p in polys]


def _grow(poly, g):
    """outline pushed out by ~g (for the aura copy): scale about the centroid."""
    cx = sum(p[0] for p in poly) / len(poly)
    cz = sum(p[1] for p in poly) / len(poly)
    out = []
    for x, z in poly:
        dx, dz = x - cx, z - cz
        d = math.hypot(dx, dz) or 1
        out.append((x + dx / d * g, z + dz / d * g))
    return out


def dagger(L=1.5, w=0.16, gw=1.7):
    """a faceted dagger pointing +Z, the guard at z = 0 (tip at 0.66 L, pommel at -0.36 L): blade, fuller, guard, grip, pommel."""
    a = L * 0.66
    blade = [(0, a), (w, a * 0.30), (w * 0.85, 0.02), (-w * 0.85, 0.02), (-w, a * 0.30)]
    guard = [(-w * gw, -0.02), (w * gw, -0.02), (w * (gw + 0.3), -0.09), (w * gw, -0.16), (-w * gw, -0.16), (-w * (gw + 0.3), -0.09)]
    grip = [(-w * 0.42, -0.16), (w * 0.42, -0.16), (w * 0.36, -L * 0.30), (-w * 0.36, -L * 0.30)]
    pr = w * 0.62
    pommel = [(0, -L * 0.30 + 0.02), (pr, -L * 0.30 - pr), (0, -L * 0.30 - 2 * pr - 0.02), (-pr, -L * 0.30 - pr)]
    return [blade, guard, grip, pommel]


def star4(r, k=0.22):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rr = r if i % 2 == 0 else r * k
        pts.append((rr * math.cos(ang), rr * math.sin(ang)))
    return pts


def crescent(r_out, r_in, a0, a1, segs=14, off=0.0):
    """a curved sliver (wisp / swirl): outer arc a0->a1, inner arc back, inner circle shifted by off (tapered ends)."""
    outer = [(r_out * math.cos(a0 + (a1 - a0) * i / segs), r_out * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs + 1)]
    inner = []
    for i in range(segs, -1, -1):
        u = i / segs
        a = a0 + (a1 - a0) * u
        rr = r_in + (r_out - r_in) * (1 - math.sin(math.pi * u)) * 0.95   # pinched at both ends
        inner.append((rr * math.cos(a) + off, rr * math.sin(a)))
    return outer + inner


def blade_arc(r, w, a0, a1, segs=18, head=0.8):
    """a curved blade along radius r from a0 to a1: needle-thin at a0, widest near `head`, sharp point at a1."""
    top, bot = [], []
    for i in range(segs + 1):
        u = i / segs
        a = a0 + (a1 - a0) * u
        k = (u / head) ** 0.8 if u < head else (1 - u) / (1 - head)
        hw = w * 0.5 * max(0.0, k)
        top.append(((r + hw) * math.cos(a), (r + hw) * math.sin(a)))
        bot.append(((r - hw * 0.6) * math.cos(a), (r - hw * 0.6) * math.sin(a)))
    return top + bot[::-1]


def frame_outer():
    """8 slash slivers round r 1.75 with gaps (a ring cut by blades)."""
    return [blade_arc(1.75, 0.14, math.radians(i * 45 + 4), math.radians(i * 45 + 39), 12, 0.55) for i in range(8)]


def frame_mid():
    """2 karambit blades curving round r 1.52, points chasing each other."""
    return [blade_arc(1.52, 0.17, math.radians(30 + i * 180), math.radians(30 + i * 180 + 150), 22, 0.78) for i in range(2)]


def frame_inner():
    """3 claw rakes round r 1.32 (short, sharp, one direction)."""
    return [blade_arc(1.32, 0.12, math.radians(80 + i * 120), math.radians(80 + i * 120 + 70), 14, 0.7) for i in range(3)]


def shapes(key):
    """centre shape polygons (core) for each dagger buff, roughly inside r 1.15."""
    if key == "ShadowEdge":
        polys = _xf(dagger(1.75, 0.19), -12, -0.10, -0.10)                    # one upright blade, slightly tilted
        polys.append([(x + 0.30, z + 0.82) for x, z in star4(0.42)])           # the critical GLINT on the edge near the tip
        polys.append([(x + 0.62, z + 0.32) for x, z in star4(0.18)])
        polys.append([(x - 0.50, z + 0.55) for x, z in star4(0.13)])
        return polys
    if key == "PhantomTempo":
        polys = _xf(dagger(1.55, 0.17), -90, 0.30, 0.0)             # flying right (tip at +X)
        for dz, span, sc in ((0.44, 70, 0.8), (0.0, 85, 1.0), (-0.44, 70, 0.8)):
            w = crescent(0.80, 0.66, math.radians(180 - span / 2), math.radians(180 + span / 2), 14)
            polys.append([(x * sc + 0.05, z * 0.45 + dz) for x, z in w])  # curved ghost wisps trailing behind the pommel
        return polys
    if key == "ShadowDance":
        polys = _xf(dagger(1.2, 0.15), -40, -0.42, 0.18) + _xf(dagger(1.2, 0.15), 140, 0.42, -0.18)
        polys.append(crescent(1.08, 0.90, math.radians(35), math.radians(165), 16))     # swirl arcs chasing round
        polys.append(crescent(1.08, 0.90, math.radians(215), math.radians(345), 16))
        return polys
    raise KeyError(key)


def _obj(coll, name, vs, fs, mat, parent):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.parent = parent
    return ob


def build(key, coll, x=0.0, rings=True):
    root = bpy.data.objects.new(key + "EmblemRoot", None)
    coll.objects.link(root)
    root.location = (x, 0, 0)
    core, aura = ([], []), ([], [])
    for p in shapes(key):
        _plate(core[0], core[1], p, -0.05)
        _plate(aura[0], aura[1], _grow(p, 0.06), 0.0, T * 0.5)        # behind the core = violet rim
    _obj(coll, key + "_Core", core[0], core[1], _mat("DgEmb_Lilac", LILAC, 5.0), root)
    _obj(coll, key + "_Aura", aura[0], aura[1], _mat("DgEmb_Violet", VIOLET, 4.0), root)
    if rings:
        # DAGGER FRAME (user 2026-12-04 "วงกลมเปลี่ยนหน่อยให้เอาธีมของ dagger"): same 3 layers as the standard frame,
        # but cut from blades instead of plain rings: outer = 8 slash slivers, middle = 2 karambit blades, inner = 3 claw rakes
        for nm, polys, rgb, e in (("Outer", frame_outer(), LILAC, 3.0), ("HalfWhite", frame_mid(), WHITE, 4.0),
                                  ("HalfDeep", frame_inner(), VIOLET, 2.5)):
            vs, fs = [], []
            for p in polys:
                _plate(vs, fs, p, 0.0, 0.08)
            _obj(coll, key + "_Ring" + nm, vs, fs, _mat("DgEmb_Ring" + nm, rgb, e), root)
    return root


KEYS = ["ShadowEdge", "PhantomTempo", "ShadowDance"]

if __name__ == "__main__":
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for o in list(sc.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for i, k in enumerate(KEYS):
        build(k, sc.collection, (i - 1) * 4.2)
    # dark backdrop + front camera
    w = bpy.data.worlds.get("DgEmb_World") or bpy.data.worlds.new("DgEmb_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.03, 0.03, 0.06, 1)
    sc.world = w
    cd = bpy.data.cameras.new("DgEmb_cam")
    cd.type = "ORTHO"
    cd.ortho_scale = 13
    cam = bpy.data.objects.new("DgEmb_cam", cd)
    sc.collection.objects.link(cam)
    cam.location = (0, -12, 0)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    print("[DAGGER EMBLEMS]", KEYS)
