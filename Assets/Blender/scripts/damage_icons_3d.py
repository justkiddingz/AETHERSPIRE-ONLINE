"""
Aetherspire - damage-type icons as STYLIZED 3D RENDERS (user 2026-12-02 Global Asset Art Direction: no flat vector icons;
volume, thickness, stylized light + shadow, material reflections, 3/4 camera, key light top-left, thin rim light,
contact shadow). Every icon = a small modelled object rendered in Cycles on a transparent background.
  phys (steel sword), fire (layered flame + ember core), thunder (faceted bolt), wind (glassy gust ribbons),
  frost (ice crystal cluster), crit (faceted gold star burst)
Scene "DmgIcons3D"; output Assets/Icons/Damage/3d/<name>.png (256 px).
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/damage_icons_3d.py", encoding="utf-8").read())
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Damage", "3d")
os.makedirs(OUT, exist_ok=True)
RES = 256

sc = bpy.data.scenes.get("DmgIcons3D") or bpy.data.scenes.new("DmgIcons3D")
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.context.window.scene = sc
COLL = sc.collection


# ---------------------------------------------------------------- materials
def mat(name, base, metal=0.0, rough=0.4, emit=None, emit_k=0.0, trans=0.0, coat=0.0, ior=1.45):
    m = bpy.data.materials.get("DI_" + name) or bpy.data.materials.new("DI_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in (("Transmission Weight", trans), ("Transmission", trans), ("Coat Weight", coat), ("IOR", ior)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*(emit or base), 1)
            break
    b.inputs["Emission Strength"].default_value = emit_k
    return m


def lin(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 for x in c)


STEEL = mat("steel", lin((205, 210, 222)), metal=1.0, rough=0.22)
GOLD = mat("gold", lin((235, 175, 70)), metal=1.0, rough=0.25)
LEATHER = mat("leather", lin((90, 52, 32)), rough=0.7)
GEM = mat("gem", lin((80, 170, 255)), rough=0.05, emit=lin((90, 180, 255)), emit_k=1.5, coat=1.0)
FLAME_O = mat("flame_o", lin((255, 80, 20)), rough=0.35, emit=lin((255, 70, 10)), emit_k=3.0)
FLAME_M = mat("flame_m", lin((255, 160, 40)), rough=0.3, emit=lin((255, 150, 30)), emit_k=4.0)
FLAME_I = mat("flame_i", lin((255, 240, 170)), rough=0.3, emit=lin((255, 235, 160)), emit_k=6.0)
BOLT = mat("bolt", lin((255, 205, 40)), metal=0.3, rough=0.2, emit=lin((255, 200, 40)), emit_k=2.0, coat=1.0)
BOLT_CORE = mat("bolt_core", lin((255, 250, 210)), emit=lin((255, 250, 220)), emit_k=8.0)
WIND = mat("wind", lin((70, 230, 170)), rough=0.08, trans=0.55, emit=lin((60, 220, 160)), emit_k=0.8, coat=1.0)
ICE = mat("ice", lin((150, 215, 255)), rough=0.05, trans=0.7, emit=lin((120, 200, 255)), emit_k=0.6, coat=1.0, ior=1.31)
ICE_DEEP = mat("ice_deep", lin((60, 140, 230)), rough=0.08, trans=0.4, emit=lin((60, 140, 255)), emit_k=0.5, coat=1.0)
CRIT = mat("crit", lin((255, 170, 30)), metal=0.85, rough=0.18, emit=lin((255, 140, 20)), emit_k=1.2)
CRIT_CORE = mat("crit_core", lin((255, 245, 200)), emit=lin((255, 240, 190)), emit_k=7.0)


def mesh_obj(name, bm, m, parent=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def bevel_mod(ob, w=0.03, seg=3):
    md = ob.modifiers.new("bev", "BEVEL")
    md.width = w
    md.segments = seg
    md.limit_method = "ANGLE"
    return ob


def prism(name, outline, depth, m, parent, z=0.0):
    """closed slab from a 2D outline in the XZ plane (Y = thickness)"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, -depth / 2 + z, y)) for x, y in outline]
    f = bm.faces.new(vs)
    bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in bm.verts:
        if abs(v.co.y - (-depth / 2 + z)) > 1e-6 or v not in vs:
            pass
    ext = [v for v in bm.verts if v not in vs]
    for v in ext:
        v.co.y = depth / 2 + z
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, m, parent)


def empty(name):
    e = bpy.data.objects.new(name, None)
    COLL.objects.link(e)
    return e


# ---------------------------------------------------------------- the 6 objects (each under an empty, ~2 units tall)
def make_sword():
    r = empty("ICON_phys")
    blade = prism("blade", [(-0.13, -0.2), (0.13, -0.2), (0.13, 1.35), (0, 1.62), (-0.13, 1.35)], 0.07, STEEL, r)
    bevel_mod(blade, 0.03, 3)
    fuller = prism("fuller", [(-0.025, -0.1), (0.025, -0.1), (0.025, 1.2), (-0.025, 1.2)], 0.075, mat("fuller", lin((120, 130, 150)), metal=1, rough=0.35), r)
    guard = prism("guard", [(-0.5, -0.32), (0.5, -0.32), (0.42, -0.2), (-0.42, -0.2)], 0.16, GOLD, r)
    bevel_mod(guard, 0.035, 3)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.07, radius2=0.07, depth=0.5)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(0, 3, "X"))
    for v in bm.verts:
        v.co.z -= 0.6
    mesh_obj("grip", bm, LEATHER, r, smooth=True)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.12)
    for v in bm.verts:
        v.co.z -= 0.92
    mesh_obj("pommel", bm, GOLD, r, smooth=True)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.07)
    for v in bm.verts:
        v.co.z -= 0.26
        v.co.y -= 0.08
    mesh_obj("gem", bm, GEM, r)
    r.rotation_euler = (0, math.radians(-38), 0)
    return r


def tongue(name, m, r, h, x, lean, y, twist, parent):
    """one flame tongue: a soft body that thins to a sharp, slightly curling tip"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1.0)
    for v in bm.verts:
        z = v.co.z  # -1..1
        if z < -0.1:   # rounded bottom
            v.co.x *= r
            v.co.y *= r * 0.85
            v.co.z = z * r * 0.75
        else:
            k = (z + 0.1) / 1.1
            taper = (1 - k) ** 2.2
            v.co.x *= r * taper
            v.co.y *= r * 0.85 * taper
            v.co.z = -0.1 * r + k * h
            a = k * twist
            x0, y0 = v.co.x, v.co.y
            v.co.x = x0 * math.cos(a) - y0 * math.sin(a) + lean * k * k * h
            v.co.y = x0 * math.sin(a) + y0 * math.cos(a)
    for v in bm.verts:
        v.co.x += x
        v.co.y += y
    return mesh_obj(name, bm, m, parent, smooth=True)


def make_fire():
    r = empty("ICON_fire")
    # outer orange tongues (big centre + side tongues curling outward), then yellow, then white-hot core
    for i, (x, h, lean, rad, tw) in enumerate(((0, 1.9, 0.12, 0.55, 1.2), (-0.42, 1.2, -0.35, 0.36, -1.5), (0.45, 1.35, 0.3, 0.38, 1.6),
                                                 (-0.2, 0.9, -0.5, 0.28, -2.0), (0.25, 0.8, 0.55, 0.25, 2.0))):
        tongue(f"o{i}", FLAME_O, rad, h, x, lean, 0.05, tw, r)
    for i, (x, h, lean, rad, tw) in enumerate(((0.02, 1.35, 0.1, 0.4, 1.0), (-0.28, 0.85, -0.3, 0.24, -1.4), (0.3, 0.95, 0.28, 0.25, 1.4))):
        tongue(f"m{i}", FLAME_M, rad, h, x, lean, -0.12, tw, r)
    tongue("core", FLAME_I, 0.24, 0.8, 0.0, 0.05, -0.28, 0.8, r)
    r.location.z = -0.5
    return r


def make_thunder():
    r = empty("ICON_thunder")
    pts = [(0.25, 1.0), (-0.45, -0.05), (-0.02, -0.05), (-0.3, -1.0), (0.5, 0.15), (0.06, 0.15), (0.35, 1.0)]
    b = prism("bolt", pts, 0.34, BOLT, r)
    bevel_mod(b, 0.05, 2)
    core = prism("core", [(x * 0.55, y * 0.82) for x, y in pts], 0.36, BOLT_CORE, r)
    core.location.y = -0.005
    r.rotation_euler = (0, math.radians(-8), math.radians(-24))
    return r


def make_wind():
    """a swirling STORM / tornado (user 2026-12-02: clearer than straight gust lines): three glassy wind ribbons spiral
    up from a sharp point and fan out at the top, a pale inner core funnel and a few flying leaves for direction"""
    r = empty("ICON_wind")
    WIND_PALE = mat("wind_pale", lin((120, 235, 200)), rough=0.1, trans=0.75, emit=lin((90, 230, 190)), emit_k=0.5, coat=1.0)
    turns, n = 2.6, 64
    for i in range(3):
        cu = bpy.data.curves.new(f"swirl{i}", "CURVE")
        cu.dimensions = "3D"
        sp = cu.splines.new("NURBS")
        sp.points.add(n - 1)
        ph = i * 2 * math.pi / 3
        for k in range(n):
            t = k / (n - 1)
            a = ph + t * turns * 2 * math.pi
            rad = 0.08 + 0.78 * t ** 1.25
            z = -1.0 + 2.05 * t
            sp.points[k].co = (rad * math.cos(a), rad * math.sin(a), z, 1)
            sp.points[k].radius = 0.25 + 1.0 * t      # ribbon thickens as the storm widens
        sp.use_endpoint_u = True
        sp.order_u = 4
        cu.bevel_depth = 0.075
        cu.bevel_resolution = 4
        cu.use_fill_caps = True
        ob = bpy.data.objects.new(f"swirl{i}", cu)
        ob.data.materials.append(WIND if i != 1 else WIND_PALE)
        COLL.objects.link(ob)
        ob.parent = r
    # inner funnel (thin pale cone) so it reads as one vortex, not loose strings
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.04, radius2=0.42, depth=1.7)
    for v in bm.verts:
        v.co.z += 0.05
    mesh_obj("funnel", bm, WIND_PALE, r, smooth=True)
    # flying leaves (direction + scale cue)
    LEAF = mat("leaf", lin((120, 220, 90)), rough=0.5)
    for k, (a, z) in enumerate(((0.5, 0.55), (2.6, 0.15), (4.3, 0.85))):
        bm = bmesh.new()
        vs = [bm.verts.new(c) for c in ((0, 0, -0.1), (0.07, 0, 0), (0, 0, 0.12), (-0.07, 0, 0))]
        bm.faces.new(vs)
        ob = mesh_obj(f"leaf{k}", bm, LEAF, r)
        sol = ob.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = 0.02
        rad = 0.25 + 0.75 * ((z + 1) / 2.05) ** 1.25 + 0.12
        ob.location = (rad * math.cos(a), rad * math.sin(a), z)
        ob.rotation_euler = (0.6, 0.3 * k, a)
    r.rotation_euler = (math.radians(6), 0, 0)
    return r


def ice_spike(name, h, rad, m, parent, loc, rot):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=rad, radius2=rad, depth=h)
    top = max(v.co.z for v in bm.verts)
    for v in bm.verts:
        if abs(v.co.z - top) < 1e-6:
            v.co.z = top
    tip = bm.verts.new((0, 0, h / 2 + rad * 1.4))
    topf = [f for f in bm.faces if all(abs(v.co.z - top) < 1e-6 for v in f.verts)]
    ring = list(topf[0].verts)
    bmesh.ops.delete(bm, geom=topf, context="FACES_ONLY")
    ring.sort(key=lambda v: math.atan2(v.co.y, v.co.x))
    for i in range(len(ring)):
        bm.faces.new((ring[i], ring[(i + 1) % len(ring)], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, m, parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def make_frost():
    r = empty("ICON_frost")
    ice_spike("c0", 1.5, 0.26, ICE, r, (0, 0, 0.05), (0, 0, 0))
    ice_spike("c1", 1.0, 0.2, ICE, r, (-0.38, 0.05, -0.15), (0, math.radians(-32), 0))
    ice_spike("c2", 1.1, 0.21, ICE, r, (0.4, 0.0, -0.1), (0, math.radians(30), 0))
    ice_spike("c3", 0.7, 0.15, ICE_DEEP, r, (-0.15, -0.25, -0.45), (math.radians(25), math.radians(-60), 0))
    ice_spike("c4", 0.65, 0.14, ICE_DEEP, r, (0.2, -0.25, -0.45), (math.radians(25), math.radians(62), 0))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.35)
    for v in bm.verts:
        v.co.z = v.co.z * 0.45 - 0.62
    mesh_obj("base", bm, ICE_DEEP, r)
    return r


def make_crit():
    r = empty("ICON_crit")
    bm = bmesh.new()
    n = 8
    c_front = bm.verts.new((0, -0.46, 0))
    c_back = bm.verts.new((0, 0.46, 0))
    ring = []
    for k in range(n * 2):
        a = math.radians(k * 180 / n + 90)
        rr = 1.0 if k % 2 == 0 else 0.42
        ring.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    for k in range(n * 2):
        a, b = ring[k], ring[(k + 1) % (n * 2)]
        bm.faces.new((c_front, a, b))
        bm.faces.new((c_back, b, a))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh_obj("star", bm, CRIT, r)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.2)
    for v in bm.verts:
        v.co *= 0.75
        v.co.y -= 0.34
    mesh_obj("spark", bm, CRIT_CORE, r, smooth=True)
    r.rotation_euler = (math.radians(8), math.radians(14), math.radians(-18))
    return r


ICONS = {"dmg_phys": make_sword, "dmg_fire": make_fire, "dmg_thunder": make_thunder, "dmg_wind": make_wind,
         "dmg_frost": make_frost, "dmg_crit": make_crit}
roots = {k: fn() for k, fn in ICONS.items()}
for i, (k, rt) in enumerate(roots.items()):
    rt.location.x += i * 6  # spread out (each rendered alone)

# ---------------------------------------------------------------- render setup: Cycles, transparent, 3/4 camera
try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 96
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
try:
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
except Exception:
    pass
if not sc.world:
    sc.world = bpy.data.worlds.new("DI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("DI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("DI_cam", cam_data)
COLL.objects.link(cam)
sc.camera = cam


def light(name, kind, energy, color, size=1.0):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


key = light("DI_key", "AREA", 330, (1.0, 0.96, 0.9), 3.5)
rim = light("DI_rim", "AREA", 220, (0.75, 0.85, 1.0), 1.5)
fill = light("DI_fill", "AREA", 50, (0.8, 0.85, 1.0), 3.0)
catcher = None
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3)
catcher = mesh_obj("DI_shadow", bm, mat("catch", (1, 1, 1)))
catcher.is_shadow_catcher = True


def aim(ob, target):
    d = (target - ob.location).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


for name, rt in roots.items():
    for other in roots.values():
        hide = other is not rt
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = hide
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in rt.children_recursive if ob.type in ("MESH", "CURVE") for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    size = max(hi - lo)
    # 3/4 view: from front-left and a little above
    cam.location = c + Vector((-0.55, -1.0, 0.42)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = size * 1.1
    key.location = c + Vector((-2.4, -2.0, 5.2))
    aim(key, c)
    rim.location = c + Vector((2.6, 2.6, 1.2))
    aim(rim, c)
    fill.location = c + Vector((2.5, -3.0, -0.5))
    aim(fill, c)
    catcher.location = (c.x, c.y, lo.z - 0.02)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name)
for rt in roots.values():
    for ob in [rt] + list(rt.children_recursive):
        ob.hide_render = False
print("[DmgIcons3D] done ->", OUT)
