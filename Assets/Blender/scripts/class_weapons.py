"""
Aetherspire Online - iconic CLASS weapons (low-poly faceted, same family as greatsword_lowpoly.py / spear_lowpoly.py / bow_lowpoly.py)
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/class_weapons.py", encoding="utf-8").read())
Builds one collection per weapon, laid out in a row along +X (X = 10 .. 20).

Class -> iconic weapon (user 2026-12-02):
  Warrior    Sword + Shield     "Dawnguard Sword" + "Dawnguard Shield"   steel / gold / sky-blue light
  Shadow     Dual Daggers       "Nightfang Daggers" (right + mirrored left) dark steel / violet glow
  Berserker  Greatsword         "Ember Greatsword" (2026-12-03: replaces the Ember Greataxe; the old greataxe() code is kept but no longer built)
  Ranger     Bow                (already built: bow_lowpoly.py)
  Mage       Staff              "Aether Staff"   twisted wood, gold crown, floating arcane crystal
  Summoner   Grimoire           "Soul Grimoire"  dark violet cover, gold fittings, glowing sigil; opens (two hinged halves GrimoireBack / GrimoireFront)

Units metres, 1 m = 1 stud later (x2.85 in the Roblox import, see CLAUDE.md). Weapons point +Z (axe / sword / dagger / staff head up);
the flat of blades faces +-Y. Origin of every part = the main grip (shield: its centre, book: its centre), so Roblox can weld it
to the hand. Each colour is a separate object (a Roblox MeshPart = one colour).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

PALETTE = {  # name: (sRGB, metallic, emission strength)
    "steel": ((0.74, 0.77, 0.82), 0.8, 0),
    "darksteel": ((0.30, 0.31, 0.38), 0.8, 0),
    "iron": ((0.30, 0.27, 0.32), 0.8, 0),
    "gold": ((0.88, 0.65, 0.24), 0.8, 0),
    "leather": ((0.32, 0.17, 0.10), 0.0, 0),
    "wood": ((0.30, 0.20, 0.13), 0.0, 0),
    "ember": ((1.00, 0.36, 0.08), 0.0, 3.0),
    "ruby": ((0.85, 0.08, 0.10), 0.0, 1.0),
    "navy": ((0.12, 0.26, 0.55), 0.1, 0),
    "skyglow": ((0.40, 0.72, 1.00), 0.0, 3.0),
    "violet": ((0.70, 0.30, 1.00), 0.0, 3.0),
    "arcane": ((0.25, 0.70, 1.00), 0.0, 3.0),
    "arcane2": ((0.60, 0.92, 1.00), 0.0, 3.0),
    "cover": ((0.16, 0.12, 0.30), 0.0, 0),
    "pages": ((0.92, 0.86, 0.70), 0.0, 0),
    "sigil": ((0.55, 1.00, 0.85), 0.0, 3.0),
    "ribbon": ((0.72, 0.12, 0.30), 0.0, 0),
    "ink": ((0.20, 0.14, 0.26), 0.0, 0),
}


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    rgb, metal, emit = PALETTE[name]
    m = bpy.data.materials.get("CW_" + name) or bpy.data.materials.new("CW_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(rgb), 1)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = 0.35 if metal else 0.7
    if emit:
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*lin(rgb), 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*lin(rgb), 1)
    return m


class Weapon:
    """Collects geometry per colour (one bmesh each) and writes one object per colour into its own collection."""

    def __init__(self, name, ox, pivot=(0.0, 0.0, 0.0)):
        self.name, self.ox, self.pivot = name, ox, Vector(pivot)  # pivot: the object origin (e.g. a book's hinge)
        self.acc, self.bev = {}, {}
        old = bpy.data.collections.get(name)
        if old:
            for ob in list(old.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(old)
        self.coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.coll)

    def bm(self, col, bevel=None):
        if bevel is not None:
            self.bev[col] = bevel
        return self.acc.setdefault(col, bmesh.new())

    # ---- shapes (all write into the colour's bmesh)
    def loft(self, col, stations, tip=None, closed_base=True, bevel=None):
        """stations: [(z, [(x, y), ...])] rings with the same vertex count -> quads between rings."""
        bm = self.bm(col, bevel)
        rings = [[bm.verts.new((x, y, z)) for x, y in pts] for z, pts in stations]
        for a, b in zip(rings, rings[1:]):
            n = len(a)
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if closed_base:
            bm.faces.new(list(reversed(rings[0])))
        if tip is not None:
            t = bm.verts.new(tip)
            n = len(rings[-1])
            for i in range(n):
                bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], t))
        else:
            bm.faces.new(rings[-1])

    def prism(self, col, outline, y0, y1, bevel=None):
        """flat plate: outline [(x, z)] extruded between y0 and y1."""
        bm = self.bm(col, bevel)
        f = [bm.verts.new((x, y0, z)) for x, z in outline]
        b = [bm.verts.new((x, y1, z)) for x, z in outline]
        bm.faces.new(f)
        bm.faces.new(list(reversed(b)))
        n = len(outline)
        for i in range(n):
            bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))

    def box(self, col, c, s, bevel=None):
        x, y, z = c
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        self.prism(col, [(x - hx, z - hz), (x + hx, z - hz), (x + hx, z + hz), (x - hx, z + hz)], y - hy, y + hy, bevel)

    def gem(self, col, c, r, segs=6, rings=4, rot=None):
        bm = self.bm(col)
        g = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
        for v in g["verts"]:
            co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
            if rot:
                co = rot @ co
            v.co = co + Vector(c)

    def finish(self):
        tris = 0
        for col, bm in self.acc.items():
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="EAR_CLIP")
            me = bpy.data.meshes.new(f"{self.name}_{col}")
            bm.normal_update()
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(f"{self.name}_{col}", me)
            self.coll.objects.link(ob)
            w = self.bev.get(col, 0)
            if w:
                md = ob.modifiers.new("Bevel", "BEVEL")
                md.width, md.segments = w, 1
                md.limit_method, md.angle_limit = "ANGLE", math.radians(30)
                deps = bpy.context.evaluated_depsgraph_get()
                nm = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
                ob.modifiers.clear()
                old = ob.data
                ob.data = nm
                nm.name = f"{self.name}_{col}"
                bpy.data.meshes.remove(old)
            ob.data.materials.append(material(col))
            for p in ob.data.polygons:
                p.use_smooth = False
            if self.pivot.length > 0:
                ob.data.transform(Matrix.Translation(-self.pivot))
            ob.location = (self.ox + self.pivot.x, self.pivot.y, self.pivot.z)
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
        return tris


def octa(r, rot=0.0, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(i * math.pi / 4 + math.pi / 8 + rot), cy + r * math.sin(i * math.pi / 4 + math.pi / 8 + rot)) for i in range(8)]


def hexsec(w, t, flat=0.5, cx=0.0):
    """blade section: edges at +-w, flat faces of half-width w*flat at +-t."""
    return [(cx - w, 0), (cx - w * flat, -t), (cx + w * flat, -t), (cx + w, 0), (cx + w * flat, t), (cx - w * flat, t)]


def mirrored(half):
    """half outline (x >= 0, listed bottom -> top) -> full symmetric outline"""
    return [(x, z) for x, z in half] + [(-x, z) for x, z in reversed(half) if x > 1e-9]


# =====================================================================================================================
# BERSERKER - Ember Greataxe: single big crescent blade on +X, back spike on -X, fire inlay, ruby sockets
# =====================================================================================================================
def greataxe(ox):
    w = Weapon("Greataxe", ox)
    # shaft + grip wrap + rings (z = 0 is the main grip)
    w.loft("wood", [(-0.56, octa(0.030)), (0.0, octa(0.034)), (1.30, octa(0.034))])
    w.loft("leather", [(-0.32, octa(0.040)), (-0.10, octa(0.043)), (0.12, octa(0.040))])
    for z in (-0.33, 0.13, -0.50):
        w.loft("gold", [(z - 0.013, octa(0.050)), (z + 0.013, octa(0.050))])
    # iron socket collar around the head
    w.loft("iron", [(0.94, octa(0.046)), (0.985, octa(0.066)), (1.675, octa(0.066)), (1.72, octa(0.046))], bevel=0.006)
    # iron head body (connects blade, spike and collar)
    w.prism("iron", [(-0.07, 1.00), (0.14, 0.95), (0.18, 1.70), (-0.07, 1.64)], -0.040, 0.040, bevel=0.008)
    # the big crescent blade (steel) - outer edge sweeps up and down into two horns, concave bite in the middle
    zc, R, A = 1.33, 0.40, 0.58

    def arc(k, r=1.0, n=10):  # half-moon edge, convex toward +X, swept horns at both ends
        pts = []
        for i in range(n + 1):
            a = math.radians(-90 + i * 180 / n)
            x = 0.06 + A * k * (math.cos(a) ** 0.85) * (1 + 0.10 * abs(math.sin(a)) ** 3)
            pts.append((x, zc + R * r * math.sin(a)))
        return pts

    w.prism("steel", arc(1.0), -0.022, 0.022, bevel=0.007)
    # fire inlay: a glowing crescent band just inside the cutting edge, both faces
    band = arc(0.80) + list(reversed(arc(0.60)))
    w.prism("ember", band, -0.0245, -0.020)
    w.prism("ember", band, 0.020, 0.0245)
    # back spike (iron) on the -X side, slightly hooked upward
    w.prism("iron", [(-0.05, 1.20), (-0.05, 1.48), (-0.22, 1.50), (-0.44, 1.42), (-0.28, 1.31), (-0.14, 1.20)], -0.030, 0.030, bevel=0.006)
    # top spike
    w.loft("steel", [(1.64, octa(0.038)), (1.76, octa(0.028))], tip=(0, 0, 1.98), bevel=0.004)
    # ruby sockets on the collar (front + back)
    for s in (-1, 1):
        w.gem("ruby", (0, s * 0.062, 1.33), (0.028, 0.020, 0.042), segs=6, rings=4)
        w.gem("gold", (0, s * 0.056, 1.33), (0.040, 0.020, 0.054), segs=8, rings=4)
    # pommel
    w.gem("gold", (0, 0, -0.60), (0.062, 0.062, 0.075), segs=6, rings=4)
    w.gem("ruby", (0, 0, -0.675), (0.028, 0.028, 0.040), segs=4, rings=4)
    return w.finish()


# =====================================================================================================================
# BERSERKER - Ember Greatsword (user 2026-12-03: "change the Berserker from the axe to a greatsword, model a new one"):
# two-handed, broad slab blade with a jagged back edge, ember fuller, swept iron crossguard, long wrapped grip. Origin = middle of grip.
# =====================================================================================================================
GREATSWORD_SCALE = 0.66  # total 1.58 m = 4.5 studs after x2.85, still just under the 4.6-stud character (user 2026-12-03: "a little longer")


def greatsword(ox):
    w = Weapon("Greatsword", ox)
    # long two-hand grip (z -0.24 .. 0.22) with gold rings, heavy pommel
    w.loft("leather", [(-0.24, octa(0.034)), (-0.05, octa(0.038)), (0.22, octa(0.034))])
    for z in (-0.20, 0.0, 0.19):
        w.loft("gold", [(z - 0.012, octa(0.046)), (z + 0.012, octa(0.046))])
    w.gem("iron", (0, 0, -0.31), (0.070, 0.070, 0.070), segs=6, rings=4)
    w.gem("ruby", (0, 0, -0.385), (0.030, 0.030, 0.040), segs=4, rings=4)
    # swept iron crossguard, tips drooping toward the grip, ruby in the middle
    half = [(0.0, -0.04), (0.22, -0.04), (0.32, -0.10), (0.34, -0.03), (0.27, 0.04), (0.0, 0.04)]  # (2026-12-03) flat bar: the middle no longer rises up the blade, only the tips droop
    w.prism("iron", [(x, z + 0.27) for x, z in mirrored(half)], -0.034, 0.034, bevel=0.008)
    for s_ in (-1, 1):
        w.gem("ruby", (0, s_ * 0.036, 0.27), (0.028, 0.020, 0.040), segs=6, rings=4)
        w.gem("gold", (0, s_ * 0.030, 0.27), (0.040, 0.020, 0.054), segs=8, rings=4)
    # the broad blade (steel) sits directly on the crossguard, like the one-handed sword
    prof = [(0.28, 0.130, 0.022), (1.00, 0.130, 0.022), (1.42, 0.130, 0.022), (1.66, 0.082, 0.016)]  # starts right on the crossguard (user 2026-12-03)  # (user 2026-12-03) the blade is the SAME width all the way, ending in a short angled point
    w.loft("steel", [(z, hexsec(wd, t)) for z, wd, t in prof], tip=(0.0, 0, 1.96), closed_base=True)
    # ember fuller (glowing groove) on both faces
    for s_ in (-1, 1):
        w.loft("ember", [(z, [(-wd, s_ * (t - 0.003)), (-wd * 0.6, s_ * (t + 0.003)), (wd * 0.6, s_ * (t + 0.003)), (wd, s_ * (t - 0.003))])
                         for z, wd, t in ((0.42, 0.024, 0.022), (1.05, 0.024, 0.022), (1.45, 0.024, 0.022))], tip=(0, s_ * 0.0185, 1.58))
    # jagged back edge: iron teeth along -X between z 0.75 and 1.40
    for i in range(5):
        z0 = 0.78 + i * 0.13
        w.prism("iron", [(-0.130, z0), (-0.130, z0 + 0.10), (-0.205, z0 + 0.03)], -0.017, 0.017, bevel=0.004)
    tris = w.finish()
    for ob in w.coll.objects:  # (user 2026-12-03: 'a little smaller') whole weapon scaled about the grip centre
        ob.data.transform(Matrix.Scale(GREATSWORD_SCALE, 4))
    return tris


# =====================================================================================================================
# WARRIOR - Dawnguard Sword (one-handed, wide gold wing guard, sky-blue light fuller) + Dawnguard Shield (heater, cross emblem)
# =====================================================================================================================
def sword(ox):
    w = Weapon("Sword", ox, pivot=(0.0, 0.0, -0.07))  # origin = middle of the leather grip (was at the guard: the hand sat on the crossguard)
    prof = [(0.10, 0.042, 0.014), (0.20, 0.050, 0.014), (0.55, 0.045, 0.012), (0.76, 0.037, 0.010), (0.87, 0.020, 0.008)]
    w.loft("steel", [(z, hexsec(wd, t)) for z, wd, t in prof], tip=(0, 0, 0.95))
    # light fuller strip on both faces
    for s in (-1, 1):
        w.loft("skyglow", [(z, [(-wd, s * (t - 0.004)), (-wd * 0.6, s * (t + 0.002)), (wd * 0.6, s * (t + 0.002)), (wd, s * (t - 0.004))])
                           for z, wd, t in ((0.20, 0.014, 0.014), (0.50, 0.016, 0.0125), (0.72, 0.010, 0.0105))], tip=(0, s * 0.011, 0.80))
    # gold wing guard
    half = [(0.0, 0.035), (0.05, 0.035), (0.13, 0.05), (0.19, 0.095), (0.15, 0.085), (0.09, 0.085), (0.0, 0.10)]
    w.prism("gold", mirrored(half), -0.028, 0.028, bevel=0.006)
    for s in (-1, 1):
        w.gem("skyglow", (0, s * 0.030, 0.07), (0.016, 0.012, 0.026), segs=6, rings=4)
    # grip + ring + pommel
    w.loft("leather", [(-0.20, octa(0.021)), (-0.07, octa(0.024)), (0.06, octa(0.021))])
    w.loft("gold", [(-0.115, octa(0.029)), (-0.095, octa(0.029))])
    w.gem("gold", (0, 0, -0.24), (0.042, 0.042, 0.048), segs=6, rings=4)
    w.gem("skyglow", (0, 0, -0.285), (0.016, 0.016, 0.022), segs=4, rings=4)
    return w.finish()


def shield(ox):
    w = Weapon("Shield", ox)
    # front faces -Y.  Heater outline (x, z); centre of the shield = origin (grip bar is on the back)
    outline = [(-0.27, 0.32), (0.0, 0.35), (0.27, 0.32), (0.29, 0.10), (0.21, -0.15), (0.0, -0.40), (-0.21, -0.15), (-0.29, 0.10)]
    inner = [(x * 0.84, z * 0.84 - 0.01) for x, z in outline]
    w.prism("steel", outline, -0.034, 0.034, bevel=0.008)
    w.prism("navy", inner, -0.050, -0.030, bevel=0.005)
    cross = [(-0.035, 0.24), (0.035, 0.24), (0.035, 0.10), (0.19, 0.10), (0.19, 0.03), (0.035, 0.03), (0.035, -0.28), (-0.035, -0.28),
             (-0.035, 0.03), (-0.19, 0.03), (-0.19, 0.10), (-0.035, 0.10)]
    w.prism("gold", cross, -0.060, -0.048, bevel=0.003)
    w.gem("gold", (0, -0.062, 0.065), (0.075, 0.032, 0.075), segs=8, rings=4)
    w.gem("skyglow", (0, -0.088, 0.065), (0.034, 0.016, 0.034), segs=6, rings=4)
    # rivets on the rim
    for x, z in ((-0.22, 0.27), (0.22, 0.27), (-0.24, 0.07), (0.24, 0.07), (-0.14, -0.15), (0.14, -0.15)):
        w.gem("gold", (x, -0.037, z), (0.016, 0.012, 0.016), segs=5, rings=3)
    # back: two leather arm straps + an iron hand bar (the Roblox weld point = centre)
    w.prism("leather", [(-0.16, 0.14), (0.16, 0.14), (0.16, 0.085), (-0.16, 0.085)], 0.034, 0.060)
    w.prism("leather", [(-0.16, -0.10), (0.16, -0.10), (0.16, -0.155), (-0.16, -0.155)], 0.034, 0.060)
    w.box("iron", (0, 0.075, 0.0), (0.22, 0.034, 0.030), bevel=0.005)
    return w.finish()


# =====================================================================================================================
# SHADOW - Nightfang Dagger (sgn = +1 right hand, -1 mirrored left): short curved blade, violet edge glow, hooked guard, ring pommel
# =====================================================================================================================
def dagger(name, ox, sgn):
    w = Weapon(name, ox)
    z0, z1 = 0.085, 0.43
    cur = lambda z: sgn * 0.038 * ((z - z0) / (z1 - z0)) ** 2
    prof = [(0.085, 0.040, 0.012), (0.14, 0.050, 0.012), (0.25, 0.048, 0.011), (0.35, 0.034, 0.009), (0.41, 0.014, 0.006)]
    w.loft("darksteel", [(z, hexsec(wd, t, cx=cur(z))) for z, wd, t in prof], tip=(cur(0.46), 0, 0.46))
    for s in (-1, 1):  # violet edge glow strip
        w.loft("violet", [(z, [(cur(z) - wd, s * (t - 0.003)), (cur(z) - wd * 0.5, s * (t + 0.0015)), (cur(z) + wd * 0.5, s * (t + 0.0015)), (cur(z) + wd, s * (t - 0.003))])
                          for z, wd, t in ((0.15, 0.010, 0.012), (0.26, 0.012, 0.011), (0.36, 0.007, 0.009))], tip=(cur(0.40), s * 0.0085, 0.40))
    # hooked guard: wide on one side, short on the other
    half = [(0.0, 0.050), (0.04, 0.050), (0.10, 0.060), (0.14, 0.095), (0.09, 0.088), (0.0, 0.098)]
    w.prism("iron", mirrored(half), -0.020, 0.020, bevel=0.004)
    w.gem("violet", (0, 0.021, 0.072), (0.014, 0.009, 0.022), segs=6, rings=4)
    w.gem("violet", (0, -0.021, 0.072), (0.014, 0.009, 0.022), segs=6, rings=4)
    # grip: dark wrap with gold bands, then a ring pommel
    w.loft("leather", [(-0.10, octa(0.017)), (-0.02, octa(0.019)), (0.05, octa(0.017))])
    for z in (-0.085, -0.025, 0.035):
        w.loft("iron", [(z - 0.007, octa(0.022)), (z + 0.007, octa(0.022))])
    w.gem("iron", (0, 0, -0.125), (0.034, 0.020, 0.040), segs=6, rings=4)
    w.gem("violet", (0, 0, -0.165), (0.014, 0.012, 0.020), segs=4, rings=4)
    return w.finish()


# =====================================================================================================================
# MAGE - Aether Staff: twisted wood, gold crown of 4 curved prongs, floating arcane crystal + 3 shards
# =====================================================================================================================
def staff(ox):
    w = Weapon("Staff", ox)
    st = []
    z = -0.78
    k = 0
    while z <= 1.04:
        st.append((round(z, 3), octa(0.030 if k % 2 == 0 else 0.037, rot=k * 0.22)))
        z += 0.09
        k += 1
    w.loft("wood", st)
    w.loft("leather", [(-0.17, octa(0.043)), (0.0, octa(0.046)), (0.17, octa(0.043))])
    for z in (-0.18, 0.18):
        w.loft("gold", [(z - 0.011, octa(0.053)), (z + 0.011, octa(0.053))])
    w.loft("gold", [(-0.78, octa(0.032)), (-0.84, octa(0.036))], tip=(0, 0, -0.97), bevel=0.003)  # butt cap + spike
    w.loft("gold", [(0.98, octa(0.050)), (1.03, octa(0.066)), (1.08, octa(0.054))], bevel=0.004)  # collar
    path = ((1.07, 0.030), (1.16, 0.095), (1.28, 0.125), (1.42, 0.097), (1.52, 0.046))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        stn = []
        for zz, rad in path:
            cx, cy = rad * math.cos(a), rad * math.sin(a)
            h = 0.013
            stn.append((zz, [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]))
        w.loft("gold", stn)
    w.gem("arcane", (0, 0, 1.29), (0.072, 0.072, 0.145), segs=6, rings=4)
    w.gem("arcane2", (0, 0, 1.29), (0.036, 0.036, 0.085), segs=6, rings=4)
    for c, r in (((0.17, 0.02, 1.50), 0.030), ((-0.13, 0.11, 1.12), 0.024), ((0.02, -0.17, 1.36), 0.027)):
        w.gem("arcane2", c, (r, r, r * 1.6), segs=4, rings=3)
    return w.finish()


# =====================================================================================================================
# SUMMONER - Soul Grimoire, OPENABLE (user 2026-12-02): two hinged halves, the origin of each half = the spine hinge axis (Z).
#   GrimoireBack  = back board + spine + right page block (+ ink lines)       stays in the hand
#   GrimoireFront = front board (sigil, corners, clasp) + left page block (+ summoning circle)   rotates about the hinge:
#                   rotation_euler.z = 0 closed ... -pi = fully open (lies left of the spine, both pages face the viewer, -Y); the game model is held at -90 deg (GRIMOIRE_OPEN)
# =====================================================================================================================
GRIMOIRE_OPEN = -math.pi / 2  # front half swings toward -Y (away from the back half); 0 = closed, -pi = flat open
GW, GH, GT = 0.30, 0.40, 0.08  # width x, height z, thickness y (closed)
GB = 0.016                     # board thickness


def grimoire_back(ox, name="GrimoireBack"):
    w = Weapon(name, ox, pivot=(-GW / 2, 0, 0))
    w.box("cover", (0, GT / 2 - GB / 2, 0), (GW, GB, GH), bevel=0.005)                  # back board
    w.box("cover", (-GW / 2 - 0.004, 0, 0), (0.014, GT, GH), bevel=0.004)               # spine
    w.box("pages", (0.006, GT / 4 - 0.001, 0), (GW - 0.020, GT / 2 - GB - 0.002, GH - 0.030))  # right page block (face at y = 0)
    for z in (-0.12, -0.04, 0.04, 0.12):                                               # spine bands
        w.box("gold", (-GW / 2 - 0.008, 0, z), (0.014, GT + 0.008, 0.016), bevel=0.003)
    for sx in (1,):                                                                    # back corner caps (fore edge)
        for sz in (-1, 1):
            w.box("gold", (sx * (GW / 2 - 0.022), GT / 2 - GB / 2, sz * (GH / 2 - 0.022)), (0.050, GB + 0.010, 0.050), bevel=0.004)
    for i, z in enumerate((0.13, 0.09, 0.05, 0.01, -0.03, -0.07, -0.11)):              # ink lines on the right page
        w.box("ink", (0.05 - (0.012 if i % 3 == 2 else 0), -0.0005, z), (0.17 - (0.05 if i % 3 == 2 else 0), 0.002, 0.012))
    w.box("ribbon", (0.045, 0.0, -GH / 2 - 0.075), (0.020, 0.006, 0.150))                # bookmark hanging below
    w.prism("ribbon", [(0.035, -GH / 2 - 0.150), (0.055, -GH / 2 - 0.150), (0.055, -GH / 2 - 0.180), (0.045, -GH / 2 - 0.160), (0.035, -GH / 2 - 0.180)], -0.003, 0.003)
    return w.finish()


def grimoire_front(ox, angle=0.0, name="GrimoireFront"):
    w = Weapon(name, ox, pivot=(-GW / 2, 0, 0))
    w.box("cover", (0, -(GT / 2 - GB / 2), 0), (GW, GB, GH), bevel=0.005)               # front board
    w.box("pages", (0.006, -(GT / 4 - 0.001), 0), (GW - 0.020, GT / 2 - GB - 0.002, GH - 0.030))  # left page block (face at y = 0)
    for sx in (-1, 1):                                                                 # front corner caps (4)
        for sz in (-1, 1):
            w.box("gold", (sx * (GW / 2 - 0.022), -(GT / 2 - GB / 2), sz * (GH / 2 - 0.022)), (0.050, GB + 0.010, 0.050), bevel=0.004)
    octo = [(0.085 * math.cos(i * math.pi / 4 + math.pi / 8), 0.085 * math.sin(i * math.pi / 4 + math.pi / 8)) for i in range(8)]
    fy = -GT / 2  # outer face of the front board
    w.prism("gold", octo, fy - 0.014, fy + 0.001, bevel=0.003)
    w.prism("sigil", [(x * 0.72, z * 0.72) for x, z in octo], fy - 0.020, fy - 0.010)
    star = [(0, 0.052), (0.013, 0.013), (0.052, 0), (0.013, -0.013), (0, -0.052), (-0.013, -0.013), (-0.052, 0), (-0.013, 0.013)]
    w.prism("gold", star, fy - 0.028, fy - 0.019)
    w.box("gold", (GW / 2 + 0.004, 0, 0), (0.030, GT + 0.012, 0.062), bevel=0.004)      # clasp (on the fore edge)
    w.gem("sigil", (GW / 2 + 0.014, fy - 0.004, 0), (0.012, 0.010, 0.018), segs=6, rings=3)
    # summoning circle on the left page (visible once open): a glowing ring + 6-point rune, face at y = 0 (faces -Y after the flip)
    ring_o = [(0.11 * math.cos(i * math.pi / 8), 0.11 * math.sin(i * math.pi / 8)) for i in range(16)]
    ring_i = [(0.092 * math.cos(i * math.pi / 8), 0.092 * math.sin(i * math.pi / 8)) for i in range(16)]
    w.prism("sigil", ring_o, -0.0004, 0.0016)
    w.prism("pages", ring_i, -0.0004, 0.0030)  # page-coloured disc cut-out so only the ring glows
    tri1 = [(0.075 * math.cos(math.radians(90 + 120 * k)), 0.075 * math.sin(math.radians(90 + 120 * k))) for k in range(3)]
    tri2 = [(0.075 * math.cos(math.radians(270 + 120 * k)), 0.075 * math.sin(math.radians(270 + 120 * k))) for k in range(3)]
    w.prism("sigil", tri1, -0.0004, 0.0034)
    w.prism("sigil", tri2, -0.0004, 0.0040)
    w.gem("sigil", (0, 0.0035, 0), (0.016, 0.006, 0.016), segs=6, rings=3)
    ob = w.finish()
    for o in w.coll.objects:
        o.rotation_euler = (0, 0, angle)
    return ob


if __name__ == "__main__" or True:
    out = {}
    out["Greatsword"] = greatsword(10.0)
    out["Sword"] = sword(12.0)
    out["Shield"] = shield(13.0)
    out["DaggerR"] = dagger("DaggerR", 15.0, +1)
    out["DaggerL"] = dagger("DaggerL", 15.4, -1)
    out["Staff"] = staff(17.0)
    out["GrimoireBack"] = grimoire_back(19.0)
    out["GrimoireFront"] = grimoire_front(19.0, GRIMOIRE_OPEN)  # ONE book, held ajar (user 2026-12-02: ~45 degrees, then opened wider to 90 on request, no closed / fully-open copies)
    bpy.context.view_layer.update()
    print("[CW] tris:", out)
