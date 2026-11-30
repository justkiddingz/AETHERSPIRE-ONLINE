"""
Aetherspire Online - Stormcaller Quiver (matches bow_lowpoly.py; same low-poly faceted family)
Run inside Blender (live MCP or headless). Builds collection "Quiver" at X = OFFSET_X.

Same layout as the in-game Assets.Weapons.Quiver so the back mount still fits:
  tube axis = Z (Roblox Y), origin = tube centre, arrows stick out of the top (+Z).
  Tube 0.91 m long (2.6 studs at 2.85 studs/m), ~0.33 m across.
Parts (one colour each): Tube (deep blue leather), Rims (silver), Strap (brown leather),
  Emblem (cyan lightning bolt, Neon in Roblox), Shafts (dark wood), Fletching (white), FletchTips (blue),
  Heads hidden inside the tube.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

COLL = "Quiver"
OFFSET_X = 9.5
COL = {
    "tube": (0.16, 0.22, 0.42),
    "silver": (0.78, 0.80, 0.86),
    "leather": (0.30, 0.18, 0.12),
    "emblem": (0.35, 0.85, 1.00),
    "wood": (0.33, 0.22, 0.14),
    "feather": (0.93, 0.96, 1.00),
    "feathertip": (0.25, 0.55, 0.95),
}
L = 0.91          # tube length
R0, R1 = 0.15, 0.17  # radius bottom / top


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    m = bpy.data.materials.get("Quiver_" + name) or bpy.data.materials.new("Quiver_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(COL[name]), 1)
    bsdf.inputs["Roughness"].default_value = 0.5
    if name == "emblem":
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*lin(COL[name]), 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 2.5
    m.diffuse_color = (*lin(COL[name]), 1)
    return m


old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)


def make(name, colname, bm):
    name = "Quiver_" + name
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(material(colname))
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (OFFSET_X, 0, 0)
    return ob


def ring(r, z, n=8, rot=math.pi / 8):
    return [(r * math.cos(i * 2 * math.pi / n + rot), r * math.sin(i * 2 * math.pi / n + rot), z) for i in range(n)]


def loft(bm, rings, cap_bottom=True, cap_top=True, open_top=False):
    vs = [[bm.verts.new(p) for p in rg] for rg in rings]
    for a, b in zip(vs, vs[1:]):
        n = len(a)
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if cap_bottom:
        bm.faces.new(list(reversed(vs[0])))
    if cap_top:
        bm.faces.new(vs[-1])
    return vs


# tube: octagonal, slightly wider at the top, with an inner wall so it reads as open at the top
bm = bmesh.new()
outer = [ring(R0, -L / 2), ring((R0 + R1) / 2, 0), ring(R1, L / 2)]
inner = [ring(R1 - 0.02, L / 2), ring(R1 - 0.03, L / 2 - 0.08)]
vs = loft(bm, outer, cap_top=False)
vi = [[bm.verts.new(p) for p in rg] for rg in inner]
n = 8
for i in range(n):  # lip: outer top ring -> inner top ring
    bm.faces.new((vs[-1][i], vs[-1][(i + 1) % n], vi[0][(i + 1) % n], vi[0][i]))
    bm.faces.new((vi[0][i], vi[0][(i + 1) % n], vi[1][(i + 1) % n], vi[1][i]))
bm.faces.new(vi[1])  # inner floor (dark, hidden under the arrows)
make("Tube", "tube", bm)

# silver rims (top + bottom) and brown strap bands
bm = bmesh.new()
for z0, z1, r in ((L / 2 - 0.045, L / 2 + 0.01, R1 + 0.014), (-L / 2 - 0.01, -L / 2 + 0.05, R0 + 0.014)):
    loft(bm, [ring(r, z0), ring(r, z1)])
make("Rims", "silver", bm)
bm = bmesh.new()
for zc in (0.16, -0.22):
    r = R0 + (R1 - R0) * (zc + L / 2) / L + 0.008
    loft(bm, [ring(r, zc - 0.03), ring(r, zc + 0.03)])
make("Strap", "leather", bm)

# lightning-bolt emblem on both faces (+Y and -Y), slightly raised
bolt = [(-0.035, 0.12), (0.045, 0.12), (0.005, 0.03), (0.05, 0.03), (-0.04, -0.13), (-0.005, -0.02), (-0.05, -0.02)]
bm = bmesh.new()
for side in (-1, 1):
    y0 = side * ((R0 + R1) / 2 * math.cos(math.pi / 8) + 0.002)
    y1 = y0 + side * 0.012
    f = [bm.verts.new((x * side, y1, z - 0.04)) for x, z in bolt]
    b = [bm.verts.new((x * side, y0, z - 0.04)) for x, z in bolt]
    bm.faces.new(f if side < 0 else list(reversed(f)))
    bm.faces.new(list(reversed(b)) if side < 0 else b)
    k = len(bolt)
    for i in range(k):
        quad = (f[(i + 1) % k], f[i], b[i], b[(i + 1) % k])
        bm.faces.new(quad if side < 0 else tuple(reversed(quad)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
make("Emblem", "emblem", bm)

# arrows: shafts with nocks, 3-vane fletching (white) with blue tips, sticking out of the top
ARROWS = [(-0.06, -0.04, 0.47, 8, -6), (0.065, -0.03, 0.43, -7, 5), (0.0, 0.07, 0.5, 4, 2),
          (-0.07, 0.06, 0.41, -3, -8), (0.06, 0.07, 0.45, 9, 6)]  # x, y, protrusion, tiltX, tiltY (deg)
shafts, vanes, tips = bmesh.new(), bmesh.new(), bmesh.new()
for x, y, out, tx, ty in ARROWS:
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(tx), 4, "X") @ Matrix.Rotation(math.radians(ty), 4, "Y")
    top = L / 2 + out
    base = -L / 2 + 0.1
    rs = [ring(0.011, base, 6), ring(0.011, top, 6), ring(0.016, top + 0.012, 6), ring(0.008, top + 0.03, 6)]
    vs = loft(shafts, rs)
    for rg in vs:
        for v in rg:
            v.co = M @ v.co
    for a in range(3):  # vanes
        ang = a * 2 * math.pi / 3 + math.radians(15)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        z0, z1 = top - 0.2, top - 0.02
        quad = [d * 0.011 + Vector((0, 0, z0)), d * 0.05 + Vector((0, 0, z0 + 0.05)),
                d * 0.05 + Vector((0, 0, z1 - 0.03)), d * 0.011 + Vector((0, 0, z1))]
        nrm = d.cross(Vector((0, 0, 1))) * 0.003
        fv = [vanes.verts.new(M @ (p + nrm)) for p in quad]
        bv = [vanes.verts.new(M @ (p - nrm)) for p in quad]
        vanes.faces.new(fv)
        vanes.faces.new(list(reversed(bv)))
        for i in range(4):
            vanes.faces.new((fv[(i + 1) % 4], fv[i], bv[i], bv[(i + 1) % 4]))
        # blue tip strip at the top of each vane
        tq = [d * 0.011 + Vector((0, 0, z1 - 0.045)), d * 0.05 + Vector((0, 0, z1 - 0.06)),
              d * 0.05 + Vector((0, 0, z1 - 0.03)), d * 0.011 + Vector((0, 0, z1))]
        tf = [tips.verts.new(M @ (p + nrm * 1.6)) for p in tq]
        tb = [tips.verts.new(M @ (p - nrm * 1.6)) for p in tq]
        tips.faces.new(tf)
        tips.faces.new(list(reversed(tb)))
        for i in range(4):
            tips.faces.new((tf[(i + 1) % 4], tf[i], tb[i], tb[(i + 1) % 4]))
for b in (vanes, tips):
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
make("Shafts", "wood", shafts)
make("Fletching", "feather", vanes)
make("FletchTips", "feathertip", tips)

bpy.context.view_layer.update()
tris = 0
for o in coll.objects:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
print("[QUIVER] parts", len(coll.objects), "tris", tris)
