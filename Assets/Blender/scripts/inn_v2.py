"""
Aetherspire Online - Dawnhollow Inn v2 PROTOTYPE (chunky stylized low-poly, cozy fantasy MMO).
Visual direction from References/Dawnhollow/ (not copied): layered chunky tile roof with thick eaves and bargeboards,
heavy timber, cream plaster, big corner quoin stones, arched windows, hanging sign, chunky chimney, front yard.
Designed to read well from the game's top-down isometric camera (roof + front yard carry the look).

Run inside Blender -> collection "InnV2" (one object per colour, named "Inn_<colour>", origin = ground centre,
front door = local -Y) + collection "InnV2_Preview" (grass ground + sun, preview only, not exported).
Units metres (2.85 studs/m in Roblox).

Shared village palette (Dawnhollow v2) - keep these values for every building:
  plaster F1E2C4  woodLight A8643A  wood 5E3A24  stone A9A3B0  stoneDark 7C7688
  roofRed C2553A  roofRedDark A8452F  accentBlue 4C5FA8  (+ glow: lampglow, aether)
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

random.seed(7)
COLL = "InnV2"
PREVIEW = "InnV2_Preview"
NAME = "Inn"


def hexc(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


PAL = {  # sRGB
    "plaster": hexc("F1E2C4"), "woodLight": hexc("A8643A"), "wood": hexc("5E3A24"),
    "stone": hexc("A9A3B0"), "stoneDark": hexc("7C7688"),
    "roofRed": hexc("C2553A"), "roofRedDark": hexc("A8452F"), "accentBlue": hexc("4C5FA8"),
    "glass": hexc("3B4F7A"), "gold": hexc("E3AE45"), "iron": hexc("35313B"),
    "lampglow": hexc("FFCB73"), "aether": hexc("73E5FF"),
    "flowerPink": hexc("F27FA0"), "flowerYellow": hexc("FFD45A"), "leaf": hexc("5E9E45"),
}
GLOW = {"lampglow", "aether"}

UP = Vector((0, 0, 1))


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    m = bpy.data.materials.get("DH2_" + name) or bpy.data.materials.new("DH2_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(PAL[name]), 1)
    bsdf.inputs["Roughness"].default_value = 0.25 if name == "glass" else 0.85
    if name in GLOW:
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*lin(PAL[name]), 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 1.6
    m.diffuse_color = (*lin(PAL[name]), 1)
    return m


def reset_collection(name):
    old = bpy.data.collections.get(name)
    if old:
        for ob in list(old.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(old)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def basisM(U, V, W, o=(0, 0, 0)):
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = U[i], V[i], W[i], o[i]
    return m


def jit(a):
    return Vector(((random.random() - 0.5) * a, (random.random() - 0.5) * a, (random.random() - 0.5) * a))


class Kit:
    """Accumulates geometry per colour, then makes one object per colour."""

    def __init__(self, name):
        self.name = name
        self.acc = {}

    def merge(self, col, t, M=None):
        if M is not None:
            bmesh.ops.transform(t, matrix=M, verts=t.verts)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        me = bpy.data.meshes.new("tmp")
        t.to_mesh(me)
        t.free()
        self.acc.setdefault(col, bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, col, c, s, M=None, bevel=0.0, jitter=0.0):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        for v in t.verts:
            v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
        if bevel > 0:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        if jitter:
            for v in t.verts:
                v.co += jit(jitter)
        self.merge(col, t, Matrix.Translation(Vector(c)) @ (M or Matrix.Identity(4)))

    def cyl(self, col, c, r, h, segs=8, r_top=None, rot=math.pi / 8):
        t = bmesh.new()
        rings = []
        for z, rr in ((0, r), (h, r if r_top is None else r_top)):
            rings.append([t.verts.new((rr * math.cos(i * 2 * math.pi / segs + rot), rr * math.sin(i * 2 * math.pi / segs + rot), z)) for i in range(segs)])
        a, b = rings
        for i in range(segs):
            t.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
        t.faces.new(list(reversed(a)))
        t.faces.new(b)
        self.merge(col, t, Matrix.Translation(Vector(c)))

    def ring(self, col, c, ro, ri, h, segs=8, rot=math.pi / 8):
        t = bmesh.new()
        L = lambda r, z: [t.verts.new((r * math.cos(i * 2 * math.pi / segs + rot), r * math.sin(i * 2 * math.pi / segs + rot), z)) for i in range(segs)]
        ob, ot, ib, it = L(ro, 0), L(ro, h), L(ri, 0), L(ri, h)
        for i in range(segs):
            j = (i + 1) % segs
            t.faces.new((ob[i], ob[j], ot[j], ot[i]))
            t.faces.new((ib[j], ib[i], it[i], it[j]))
            t.faces.new((ot[i], ot[j], it[j], it[i]))
            t.faces.new((ob[j], ob[i], ib[i], ib[j]))
        self.merge(col, t, Matrix.Translation(Vector(c)))

    def gem(self, col, c, r, segs=6, rings=4):
        t = bmesh.new()
        bmesh.ops.create_uvsphere(t, u_segments=segs, v_segments=rings, radius=1.0)
        for v in t.verts:
            v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
        self.merge(col, t, Matrix.Translation(Vector(c)))

    def prism(self, col, pts, thick, M):
        """Polygon pts [(u, v)] extruded +-thick/2 along w; M maps (u, v, w) -> local."""
        t = bmesh.new()
        f = [t.verts.new((u, v, thick / 2)) for u, v in pts]
        b = [t.verts.new((u, v, -thick / 2)) for u, v in pts]
        t.faces.new(f)
        t.faces.new(list(reversed(b)))
        n = len(pts)
        for i in range(n):
            t.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
        self.merge(col, t, M)

    def hexa(self, col, quad, n):
        """Slab from a quad (4 Vectors) and an offset vector n."""
        t = bmesh.new()
        lo = [t.verts.new(p) for p in quad]
        hi = [t.verts.new(p + n) for p in quad]
        t.faces.new(list(reversed(lo)))
        t.faces.new(hi)
        for i in range(4):
            j = (i + 1) % 4
            t.faces.new((lo[i], lo[j], hi[j], hi[i]))
        self.merge(col, t)

    def pyramid(self, col, c, a, h, b=None):
        t = bmesh.new()
        b = a if b is None else b
        base = [t.verts.new((x, y, 0)) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
        top = t.verts.new((0, 0, h))
        t.faces.new(list(reversed(base)))
        for i in range(4):
            t.faces.new((base[i], base[(i + 1) % 4], top))
        self.merge(col, t, Matrix.Translation(Vector(c)))

    def finish(self):
        objs = []
        for col, bm in self.acc.items():
            name = f"{self.name}_{col}"
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(name, me)
            coll.objects.link(ob)
            ob.data.materials.append(material(col))
            for p in ob.data.polygons:
                p.use_smooth = False
            objs.append(ob)
        self.acc = {}
        return objs


class Face:
    """A wall face: O = point on the wall surface at (u=0, z=0); t = along the wall; n = outward normal.
    Local box axes: X = t, Y = n, Z = up.  ang rotates inside the wall plane."""

    def __init__(self, O, t, n):
        self.O, self.t, self.n = Vector(O), Vector(t), Vector(n)

    def p(self, u, z, o=0.0):
        return self.O + self.t * u + UP * z + self.n * o

    def R(self, ang=0.0):
        return basisM(self.t, self.n, UP) @ Matrix.Rotation(ang, 4, "Y")

    def box(self, k, col, u, z, o, su, sn, sz, ang=0.0, bevel=0.0, jitter=0.0):
        k.box(col, self.p(u, z, o), (su, sn, sz), self.R(ang), bevel, jitter)

    def prism(self, k, col, pts, u, z, o, thick):
        k.prism(col, pts, thick, basisM(self.t, UP, self.n, self.p(u, z, o)))


def arch_pts(w, h, segs=4):
    r = w / 2
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h)]
    for i in range(1, segs):
        a = math.pi * i / segs
        pts.append((r * math.cos(a), h + r * math.sin(a)))
    pts.append((-w / 2, h))
    return pts


def octagon(r, n=8):
    return [(r * math.cos(i * 2 * math.pi / n + math.pi / n), r * math.sin(i * 2 * math.pi / n + math.pi / n)) for i in range(n)]


def arc_blocks(k, F, col, u, zc, R, thick, depth, o, segs, gap=0.03, bevel=0.02):
    """Blocks around a half circle (centre u, zc) of radius R (block centre line), radial size thick."""
    for i in range(segs):
        a0, a1 = math.pi * i / segs, math.pi * (i + 1) / segs
        am = (a0 + a1) / 2
        L = 2 * (R + thick / 2) * math.sin((a1 - a0) / 2) - gap
        cm = R * math.cos((a1 - a0) / 2)
        F.box(k, col, u + cm * math.cos(am), zc + cm * math.sin(am), o, L, depth, thick, ang=-(am + math.pi / 2), bevel=bevel)


# ---------- reusable building parts ----------
def window(k, F, u, zb, w, h, shutters=None, flowerbox=False, keystone=False):
    r = w / 2
    F.prism(k, "glass", arch_pts(w, h), u, zb, 0.0, 0.1)
    fw = 0.17
    for s in (-1, 1):
        F.box(k, "wood", u + s * (w / 2 + fw / 2), zb + h / 2, 0.07, fw, 0.2, h + 0.04, bevel=0.02)
    arc_blocks(k, F, "wood", u, zb + h, r + fw / 2, fw, 0.2, 0.07, 4)
    F.box(k, "wood", u, zb + (h + r) / 2, 0.06, 0.07, 0.12, h + r - 0.05)
    F.box(k, "wood", u, zb + h * 0.62, 0.06, w, 0.12, 0.07)
    F.box(k, "woodLight", u, zb - 0.07, 0.13, w + 0.5, 0.34, 0.15, bevel=0.03)
    if keystone:
        F.box(k, "stone", u, zb + h + r + 0.12, 0.1, 0.28, 0.26, 0.34, bevel=0.03)
    if shutters:
        sw = w * 0.5
        for s in (-1, 1):
            cu = u + s * (w / 2 + fw + sw / 2 + 0.02)
            F.box(k, shutters, cu, zb + h / 2 + 0.05, 0.05, sw, 0.08, h + 0.1, bevel=0.02)
            for zz in (0.25, 0.75):
                F.box(k, "wood", cu, zb + (h + 0.1) * zz, 0.1, sw + 0.04, 0.05, 0.08)
    if flowerbox:
        F.box(k, "woodLight", u, zb - 0.32, 0.24, w + 0.35, 0.4, 0.3, bevel=0.03)
        F.box(k, "wood", u, zb - 0.32, 0.45, w + 0.4, 0.04, 0.08)
        n = max(3, int((w + 0.2) / 0.22))
        for j in range(n):
            uu = u - (w + 0.1) / 2 + (j + 0.5) * (w + 0.1) / n
            k.gem("leaf", F.p(uu, zb - 0.12, 0.26), (0.13, 0.13, 0.12), segs=5, rings=3)
            if j % 2 == 0 or random.random() < 0.4:
                col = "flowerPink" if (j // 2) % 2 == 0 else "flowerYellow"
                k.gem(col, F.p(uu + 0.03, zb - 0.02, 0.34), (0.09, 0.09, 0.08), segs=5, rings=3)


def round_window(k, F, u, zc, r):
    F.prism(k, "woodLight", octagon(r + 0.16), u, zc, 0.04, 0.14)
    F.prism(k, "glass", octagon(r), u, zc, 0.1, 0.06)
    F.box(k, "wood", u, zc, 0.14, 0.07, 0.06, 2 * r)
    F.box(k, "wood", u, zc, 0.14, 2 * r, 0.06, 0.07)


def door(k, F, u, floor, w=1.6, h=1.75):
    r = w / 2
    F.prism(k, "woodLight", arch_pts(w, h, 6), u, floor, 0.0, 0.14)
    for x in (-0.55, -0.28, 0.28, 0.55):
        ln = h + math.sqrt(max(r * r - x * x, 0)) - 0.12
        F.box(k, "wood", u + x * r / 0.8, floor + ln / 2 + 0.04, 0.07, 0.045, 0.06, ln)
    F.box(k, "wood", u, floor + (h + r) / 2, 0.08, 0.09, 0.08, h + r - 0.06)
    for zz in (0.45, 1.35):
        F.box(k, "iron", u, floor + zz, 0.1, w * 0.86, 0.06, 0.11)
    for s in (-1, 1):
        k.gem("gold", F.p(u + s * 0.17, floor + 0.95, 0.14), (0.07, 0.07, 0.07), segs=6, rings=4)
    # stone surround: jamb blocks + voussoir arch + keystone
    for s in (-1, 1):
        for i in range(4):
            bw = 0.42 if i % 2 == 0 else 0.32
            F.box(k, "stone", u + s * (r + bw / 2 - 0.02), floor + h / 4 * (i + 0.5), 0.1, bw, 0.3, h / 4 - 0.03, bevel=0.03, jitter=0.02)
    arc_blocks(k, F, "stone", u, floor + h, r + 0.17, 0.34, 0.3, 0.1, 7, gap=0.04, bevel=0.03)
    F.box(k, "stoneDark", u, floor + h + r + 0.2, 0.14, 0.32, 0.36, 0.44, bevel=0.03)


def brace(k, F, u0, z0, u1, z1, o=0.05, col="wood", w=0.18):
    L = math.hypot(u1 - u0, z1 - z0)
    F.box(k, col, (u0 + u1) / 2, (z0 + z1) / 2, o, L, 0.12, w, ang=-math.atan2(z1 - z0, u1 - u0))


def lantern(k, F, u, z):
    F.box(k, "iron", u, z + 0.42, 0.2, 0.07, 0.4, 0.07)
    F.box(k, "iron", u, z + 0.3, 0.04, 0.12, 0.08, 0.3)
    c = F.p(u, z, 0.42)
    k.box("iron", c + UP * 0.2, (0.36, 0.36, 0.06))
    k.box("iron", c - UP * 0.2, (0.3, 0.3, 0.06))
    k.box("lampglow", c, (0.24, 0.24, 0.34))
    k.pyramid("iron", c + UP * 0.23, 0.22, 0.2)


def hanging_sign(k, F, u, z, icon="mug"):
    """Bracket sticks out of the wall; the board hangs perpendicular to the wall (readable from both sides)."""
    F.box(k, "wood", u, z, 0.62, 0.14, 1.3, 0.16, bevel=0.02)
    F.box(k, "wood", u, z - 0.32, 0.1, 0.12, 0.12, 0.6)
    F.box(k, "wood", u, z - 0.2, 0.32, 0.1, 0.55, 0.1, ang=0.0)
    for o in (0.3, 1.0):
        F.box(k, "iron", u, z - 0.17, o, 0.04, 0.04, 0.22)
    zc = z - 0.68
    F.box(k, "wood", u, zc, 0.65, 0.1, 1.16, 0.84, bevel=0.03)
    F.box(k, "woodLight", u, zc, 0.65, 0.16, 1.0, 0.68, bevel=0.03)
    if icon == "mug":
        F.box(k, "gold", u, zc - 0.05, 0.6, 0.22, 0.32, 0.34, bevel=0.02)
        F.box(k, "gold", u, zc - 0.03, 0.83, 0.2, 0.09, 0.2)
        F.box(k, "plaster", u, zc + 0.15, 0.6, 0.23, 0.38, 0.1, bevel=0.02)


def banner(k, F, u, ztop, length=1.25):
    F.box(k, "iron", u, ztop + 0.04, 0.16, 0.95, 0.07, 0.07)
    for s in (-1, 1):
        F.box(k, "iron", u + s * 0.42, ztop + 0.04, 0.08, 0.06, 0.16, 0.06)
    pts = [(-0.36, 0), (-0.36, -length), (0, -length + 0.28), (0.36, -length), (0.36, 0)]
    F.prism(k, "accentBlue", pts, u, ztop, 0.12, 0.05)
    F.box(k, "gold", u, ztop - 0.07, 0.15, 0.76, 0.04, 0.1)
    F.box(k, "gold", u, ztop - length * 0.45, 0.15, 0.2, 0.04, 0.2, ang=math.pi / 4)
    F.box(k, "aether", u, ztop - length * 0.45, 0.17, 0.1, 0.04, 0.1, ang=math.pi / 4)


def tile_plane(k, P, u, d, n, hx, Ls, deck_t=0.26, tw=0.8, row=0.58, th=0.16, skip=None,
               cols=("roofRed", "roofRedDark"), dark_p=0.16, deck_col="wood"):
    """Chunky tiled roof plane. P = top centre (on the ridge), u = along ridge, d = down-slope, n = outward normal."""
    k.hexa(deck_col, [P - u * hx, P + u * hx, P + u * hx + d * Ls, P - u * hx + d * Ls], n * deck_t)
    tl = row * 1.45
    Rb = basisM(u, d, n)
    i = 0
    while True:
        tc = Ls + 0.12 - tl / 2 - i * row
        if tc < tl * 0.3:
            break
        x = -hx - (tw / 2 if i % 2 else 0.0)
        while x < hx - 1e-4:
            x0, x1 = max(x, -hx), min(x + tw, hx)
            x += tw
            if x1 - x0 < 0.18:
                continue
            xc = (x0 + x1) / 2
            if skip and skip(xc, tc):
                continue
            tilt = math.radians(12 + random.uniform(-3, 3))
            spin = math.radians(random.uniform(-4, 4))
            lift = deck_t + th / 2 + math.sin(tilt) * tl * 0.4
            c = P + u * xc + d * (tc + random.uniform(-0.03, 0.03)) + n * lift
            M = Rb @ Matrix.Rotation(spin, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
            col = cols[1] if random.random() < dark_p else cols[0]
            k.box(col, c, (x1 - x0 - 0.06, tl, th), M)
        i += 1


def gable_roof(k, c, axis, span, length, z0, rise, eave=0.7, side=0.55, deck_t=0.26, ends=(True, True),
               skip=None, tw=0.8, row=0.58, cols=("roofRed", "roofRedDark"), trim="woodLight"):
    """Gable roof over a span x length footprint centred at c. axis = ridge direction ('X' or 'Y').
    ends = (bargeboard at the -axis end, at the +axis end). skip(s, x, t) hides tiles (s = side -1/+1)."""
    hs = span / 2
    a = math.atan2(rise, hs)
    Ls = (hs + eave) / math.cos(a)
    u, acr = (Vector((1, 0, 0)), Vector((0, 1, 0))) if axis == "X" else (Vector((0, 1, 0)), Vector((1, 0, 0)))
    zr = z0 + rise
    P = Vector((c[0], c[1], zr))
    hx = length / 2 + side
    for s in (-1, 1):
        d = acr * (s * math.cos(a)) - UP * math.sin(a)
        n = acr * (s * math.sin(a)) + UP * math.cos(a)
        sk = (lambda x, t, s=s: skip(s, x, t)) if skip else None
        tile_plane(k, P, u, d, n, hx, Ls, deck_t, tw=tw, row=row, skip=sk, cols=cols)
        for e, on in zip((-1, 1), ends):
            if not on:
                continue
            B = basisM(u, d, n)
            k.box(trim, P + u * (e * (hx - 0.1)) + d * (Ls / 2 + 0.06) + n * (deck_t + 0.16), (0.34, Ls + 0.34, 0.44), B, bevel=0.04)
            for tt in (0.3, 0.62, 0.92):
                k.box("iron", P + u * (e * (hx + 0.08)) + d * (Ls * tt) + n * (deck_t + 0.18), (0.06, 0.13, 0.13), B)
    for e, on in zip((-1, 1), ends):
        if not on:
            continue
        pc = P + u * (e * (hx - 0.1)) + UP * (deck_t / math.cos(a) + 0.18)
        k.box(trim, pc, (0.42, 0.62, 0.62), basisM(u, acr, UP) @ Matrix.Rotation(math.pi / 4, 4, "X"), bevel=0.05)
        k.box("iron", pc + u * (e * 0.23), (0.06, 0.15, 0.15), basisM(u, acr, UP))
    ncap = max(1, int(round(2 * hx / 0.56)))
    for i in range(ncap):
        x = -hx + 2 * hx * (i + 0.5) / ncap
        k.box(cols[1], P + u * x + UP * (deck_t / math.cos(a) + 0.04), (2 * hx / ncap - 0.04, 0.4, 0.4),
              basisM(u, acr, UP) @ Matrix.Rotation(math.pi / 4, 4, "X"))
    return dict(a=a, zr=zr, Ls=Ls, hx=hx, u=u, acr=acr)


def gable_wall(k, c, axis, span, length, z0, rise, e, col="plaster"):
    """Triangle wall closing the gable at the e (-1/+1) end."""
    u, acr = (Vector((1, 0, 0)), Vector((0, 1, 0))) if axis == "X" else (Vector((0, 1, 0)), Vector((1, 0, 0)))
    o = Vector((c[0], c[1], 0)) + u * (e * (length / 2 - 0.08))
    k.prism(col, [(-span / 2, z0), (span / 2, z0), (0, z0 + rise)], 0.16, basisM(acr, UP, u, o))


# ---------- the Inn ----------
FL = 0.5                      # top of the stone foundation
W1, D1, H1 = 8.0, 5.6, 3.0    # ground floor walls
JET = 0.25                    # jetty beam band
W2, D2, H2 = 8.4, 6.2, 2.5    # upper floor (jettied out)
Z1 = FL + H1                  # 3.5
Z2 = Z1 + JET                 # 3.75
Z3 = Z2 + H2                  # 6.25 (eaves)
RISE = 3.0
DORM_W, DORM_Y0, DORM_Y1, DORM_TOP, DORM_RISE = 2.6, -D2 / 2, -0.6, Z3 + 1.35, 1.0


def build_inn():
    k = Kit(NAME)

    # --- foundation: dark core + chunky perimeter blocks (gap for the front steps)
    k.box("stoneDark", (0, 0, FL / 2), (W1 + 0.4, D1 + 0.4, FL))
    for sy in (-1, 1):
        n = 9
        for i in range(n):
            x = -(W1 + 0.5) / 2 + (i + 0.5) * (W1 + 0.5) / n
            if sy < 0 and abs(x) < 1.3:
                continue
            k.box("stone", (x, sy * (D1 / 2 + 0.22), FL / 2 + random.uniform(-0.02, 0.04)),
                  ((W1 + 0.5) / n - 0.06, 0.5, FL + random.uniform(0, 0.08)),
                  Matrix.Rotation(math.radians(random.uniform(-3, 3)), 4, "Z"), bevel=0.06, jitter=0.04)
    for sx in (-1, 1):
        n = 6
        for i in range(n):
            y = -(D1 + 0.5) / 2 + (i + 0.5) * (D1 + 0.5) / n
            k.box("stone", (sx * (W1 / 2 + 0.22), y, FL / 2 + random.uniform(-0.02, 0.04)),
                  (0.5, (D1 + 0.5) / n - 0.06, FL + random.uniform(0, 0.08)),
                  Matrix.Rotation(math.radians(random.uniform(-3, 3)), 4, "Z"), bevel=0.06, jitter=0.04)

    # --- walls
    k.box("plaster", (0, 0, FL + H1 / 2), (W1, D1, H1), bevel=0.03)
    k.box("wood", (0, 0, Z1 + JET / 2), (W2 + 0.12, D2 + 0.12, JET), bevel=0.03)
    k.box("plaster", (0, 0, Z2 + H2 / 2), (W2, D2, H2), bevel=0.03)
    k.box("wood", (0, 0, Z3 - 0.06), (W2 + 0.1, D2 + 0.1, 0.2), bevel=0.02)

    # --- quoin stones at the ground-floor corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(6):
                big = (i % 2 == 0)
                sxz, syz = (0.86, 0.6) if big else (0.6, 0.86)
                cx = sx * (W1 / 2 + 0.08 - sxz / 2)
                cy = sy * (D1 / 2 + 0.08 - syz / 2)
                col = "stoneDark" if random.random() < 0.2 else "stone"
                k.box(col, (cx, cy, FL + 0.25 + i * 0.5), (sxz, syz, 0.46), bevel=0.05, jitter=0.04)

    # --- jetty corbels under the upper floor (front + back)
    for sy in (-1, 1):
        for x in (-3.4, -1.3, 1.3, 3.4):
            k.box("wood", (x, sy * (D1 / 2 + 0.12), Z1 - 0.12), (0.22, 0.42, 0.42),
                  Matrix.Rotation(math.radians(45), 4, "X"), bevel=0.02)

    # --- faces
    Fg = Face((0, -D1 / 2, 0), (1, 0, 0), (0, -1, 0))       # ground front
    Fu = Face((0, -D2 / 2, 0), (1, 0, 0), (0, -1, 0))       # upper front
    Bg = Face((0, D1 / 2, 0), (-1, 0, 0), (0, 1, 0))
    Bu = Face((0, D2 / 2, 0), (-1, 0, 0), (0, 1, 0))
    Sg = {e: Face((e * W1 / 2, 0, 0), (0, e, 0), (e, 0, 0)) for e in (-1, 1)}
    Su = {e: Face((e * W2 / 2, 0, 0), (0, e, 0), (e, 0, 0)) for e in (-1, 1)}

    # front ground floor: arched door, flower-box windows, lanterns, steps, hanging sign
    door(k, Fg, 0, FL)
    k.box("stone", Fg.p(0, 0.38, 0.38), (2.5, 0.6, 0.26), bevel=0.05, jitter=0.02)
    k.box("stone", Fg.p(0, 0.13, 0.9), (2.9, 0.6, 0.26), bevel=0.05, jitter=0.02)
    for u in (-2.6, 2.6):
        window(k, Fg, u, FL + 0.95, 1.2, 1.0, flowerbox=True, keystone=True)
    for u in (-1.45, 1.45):
        lantern(k, Fg, u, FL + 2.05)
    hanging_sign(k, Fg, 3.55, Z1 - 0.1)

    # front upper floor: timber frame, windows with flower boxes, banners
    for u in (-W2 / 2 + 0.12, -2.05, 0, 2.05, W2 / 2 - 0.12):
        Fu.box(k, "wood", u, Z2 + H2 / 2, 0.04, 0.24, 0.16, H2)
    for s in (-1, 1):
        brace(k, Fu, s * 0.15, Z2 + 0.12, s * 1.93, Z3 - 0.18)
    for u in (-3.1, 3.1):
        window(k, Fu, u, Z2 + 0.55, 0.9, 0.75, flowerbox=True)
    for u in (-1.05, 1.05):
        banner(k, Fu, u, Z3 - 0.3, 1.25)

    # sides: shuttered windows (blue accent), timber, round gable window
    for e in (-1, 1):
        window(k, Sg[e], 0, FL + 1.0, 1.0, 0.9, shutters="accentBlue", keystone=True)
        window(k, Su[e], 0, Z2 + 0.55, 0.8, 0.7, shutters="accentBlue")
        for u in (-D2 / 2 + 0.12, D2 / 2 - 0.12):
            Su[e].box(k, "wood", u, Z2 + H2 / 2, 0.04, 0.24, 0.16, H2)
        for s in (-1, 1):
            brace(k, Su[e], s * (D2 / 2 - 0.26), Z2 + 0.12, s * 1.05, Z3 - 0.18)
        Gf = Face((e * (W2 / 2 - 0.08), 0, 0), (0, e, 0), (e, 0, 0))
        round_window(k, Gf, 0, Z3 + 1.15, 0.42)
        Gf.box(k, "wood", 0, Z3 + 0.25, 0.1, D2 - 0.3, 0.12, 0.18)
        Gf.box(k, "wood", 0, Z3 + 2.15, 0.1, 0.2, 0.12, 0.6)

    # back: plain windows + timber
    for u in (-2.0, 2.0):
        window(k, Bg, u, FL + 1.0, 0.9, 0.9, keystone=True)
        window(k, Bu, u, Z2 + 0.55, 0.8, 0.7)
    for u in (-W2 / 2 + 0.12, 0, W2 / 2 - 0.12):
        Bu.box(k, "wood", u, Z2 + H2 / 2, 0.04, 0.24, 0.16, H2)

    # --- main roof (ridge along X) with a hole on the front slope for the dormer
    a_main = math.atan2(RISE, D2 / 2)
    tan_d = DORM_RISE / (DORM_W / 2)

    def skip_main(s, x, t):
        if s > 0 or abs(x) > DORM_W / 2 + 0.5:
            return False
        hd = t * math.cos(a_main)
        if hd > D2 / 2 - 0.05:              # eave overhang in front of the dormer wall stays tiled
            return False
        z_main = Z3 + RISE - hd * math.tan(a_main)
        z_dorm = DORM_TOP + DORM_RISE - abs(x) * tan_d   # dormer roof deck height above this tile
        return z_main < z_dorm + 0.15

    for e in (-1, 1):
        gable_wall(k, (0, 0), "X", D2, W2, Z3, RISE, e)
    gable_roof(k, (0, 0), "X", D2, W2, Z3, RISE, eave=0.75, side=0.55, skip=skip_main)

    # --- front dormer (wall dormer over the door) with the inn emblem on its gable
    dl = DORM_Y1 - DORM_Y0
    dc = (0, (DORM_Y0 + DORM_Y1) / 2)
    k.box("plaster", (0, dc[1], (Z3 - 0.2 + DORM_TOP) / 2), (DORM_W, dl, DORM_TOP - Z3 + 0.2))
    Fd = Face((0, DORM_Y0, 0), (1, 0, 0), (0, -1, 0))
    for s in (-1, 1):
        Fd.box(k, "wood", s * (DORM_W / 2 - 0.1), (Z3 - 0.2 + DORM_TOP) / 2, 0.04, 0.22, 0.16, DORM_TOP - Z3 + 0.2)
    Fd.box(k, "wood", 0, DORM_TOP - 0.06, 0.05, DORM_W + 0.08, 0.16, 0.18)
    window(k, Fd, 0, Z3 + 0.15, 0.9, 0.35)
    gable_wall(k, dc, "Y", DORM_W, dl, DORM_TOP, DORM_RISE, -1)
    gable_roof(k, dc, "Y", DORM_W + 0.1, dl, DORM_TOP, DORM_RISE, eave=0.45, side=0.4, ends=(True, False), tw=0.62, row=0.46)
    # emblem plaque: round board + gold mug
    Fe = Face((0, DORM_Y0 - 0.08, 0), (1, 0, 0), (0, -1, 0))
    ze = DORM_TOP + 0.4
    Fe.prism(k, "wood", octagon(0.42), 0, ze, 0.04, 0.12)
    Fe.prism(k, "woodLight", octagon(0.34), 0, ze, 0.09, 0.08)
    Fe.box(k, "gold", -0.03, ze - 0.03, 0.14, 0.24, 0.08, 0.26, bevel=0.02)
    Fe.box(k, "gold", 0.15, ze - 0.02, 0.14, 0.08, 0.08, 0.15)
    Fe.box(k, "plaster", -0.03, ze + 0.12, 0.15, 0.28, 0.08, 0.07)

    # --- chimney (back slope, right side): stacked chunky stones, wood band, cap
    cx, cy = 2.5, 1.55
    z = 7.0
    for i in range(5):
        hgt = 0.7 + random.uniform(-0.05, 0.05)
        sz = 1.0 + random.uniform(-0.06, 0.08)
        k.box("stone" if i % 2 == 0 else "stoneDark", (cx + random.uniform(-0.04, 0.04), cy, z + hgt / 2), (sz, sz, hgt),
              Matrix.Rotation(math.radians(random.uniform(-5, 5)), 4, "Z"), bevel=0.06, jitter=0.03)
        z += hgt
    k.box("woodLight", (cx, cy, z - 0.45), (1.16, 1.16, 0.16), bevel=0.02)
    k.box("stoneDark", (cx, cy, z + 0.1), (1.28, 1.28, 0.22), bevel=0.04)
    k.box("iron", (cx, cy, z + 0.21), (0.62, 0.62, 0.04))

    # --- front yard (Inn's own terrace): flagstones, outdoor table, barrels, flower tubs
    for i in range(5):
        for j, xo in enumerate((-0.45, 0.45)):
            x = xo + (0.22 if i % 2 else -0.05) * (1 if j else -1) * 0.5 + random.uniform(-0.06, 0.06)
            y = -D1 / 2 - 1.55 - i * 0.75 + random.uniform(-0.06, 0.06)
            s = random.uniform(0.62, 0.78)
            k.box("stone" if random.random() < 0.75 else "stoneDark", (x, y, 0.05), (s, s * 0.85, 0.1),
                  Matrix.Rotation(random.uniform(-0.25, 0.25), 4, "Z"), bevel=0.03)
    tx, ty = -3.3, -5.4
    k.cyl("wood", (tx, ty, 0), 0.14, 0.72)
    k.cyl("woodLight", (tx, ty, 0.72), 0.75, 0.1)
    for s in (-1, 1):
        k.box("woodLight", (tx, ty + s * 1.05, 0.46), (1.5, 0.42, 0.1), bevel=0.02)
        for sx in (-1, 1):
            k.box("wood", (tx + sx * 0.6, ty + s * 1.05, 0.21), (0.1, 0.36, 0.42))
    for dx, dy in ((-0.25, 0.15), (0.3, -0.1)):
        k.cyl("gold", (tx + dx, ty + dy, 0.82), 0.09, 0.16, segs=6)
    for x, y in ((3.0, -3.85), (3.72, -3.62)):
        k.cyl("woodLight", (x, y, 0), 0.32, 0.82)
        for zz in (0.14, 0.62):
            k.ring("iron", (x, y, zz), 0.34, 0.3, 0.07)
        k.cyl("wood", (x, y, 0.82), 0.28, 0.03)
    k.box("woodLight", (3.4, -4.6, 0.3), (0.62, 0.62, 0.6), Matrix.Rotation(0.3, 4, "Z"), bevel=0.04)
    for s in (-1, 1):
        x, y = s * 1.85, -D1 / 2 - 0.85
        k.cyl("woodLight", (x, y, 0), 0.36, 0.45, segs=8)
        k.ring("iron", (x, y, 0.3), 0.38, 0.34, 0.07)
        k.gem("leaf", (x, y, 0.7), (0.42, 0.42, 0.38), segs=7, rings=4)
        for j in range(4):
            a = j * math.pi / 2 + 0.4
            k.gem("flowerPink" if j % 2 else "flowerYellow", (x + math.cos(a) * 0.28, y + math.sin(a) * 0.28, 0.92), (0.1, 0.1, 0.08), segs=5, rings=3)

    return k.finish()


def preview_ground(name, size=28, center=(0, -1.5)):
    """Grass plane + warm sun in their own collection (preview only, never exported)."""
    prev = reset_collection(name)
    gm = bpy.data.materials.get("DH2_previewGrass") or bpy.data.materials.new("DH2_previewGrass")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc("7DB548")), 1)
    gm.diffuse_color = (*lin(hexc("7DB548")), 1)
    bpy.ops.mesh.primitive_plane_add(size=size, location=(center[0], center[1], 0))
    g = bpy.context.active_object
    g.name = name + "_Ground"
    g.data.materials.append(gm)
    for c in g.users_collection:
        c.objects.unlink(g)
    prev.objects.link(g)
    sun_data = bpy.data.lights.new(name + "_Sun", type="SUN")
    sun_data.energy = 3.5
    sun_data.color = (1.0, 0.93, 0.82)
    sun = bpy.data.objects.new(name + "_Sun", sun_data)
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    prev.objects.link(sun)


def report(tag, objs):
    bpy.context.view_layer.update()
    tris = 0
    for o in objs:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
    print(f"[{tag}] objects", len(objs), sorted(o.name for o in objs), "tris", tris)


# DH_KIT_ONLY = True before exec() -> only load the kit (used by the other Dawnhollow v2 building scripts)
if not globals().get("DH_KIT_ONLY"):
    coll = reset_collection(COLL)
    objs = build_inn()
    preview_ground(PREVIEW)
    report("INN_V2", objs)

