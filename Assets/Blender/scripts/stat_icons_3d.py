"""
Aetherspire - STAT icons as stylized 3D renders (user 2026-12-02: an icon in front of every stat in the bag's Status
panel and in the Passive tree). Follows docs/ASSET_ART_DIRECTION.md: modelled here, Cycles, 3/4 ortho camera, key
top-left, fill, thin rim, contact shadow, material-correct. Reuses the kit + materials of damage_icons_3d.py.
Output: Assets/Icons/Stats/<name>.png (256 render) and Assets/Icons/Stats/game/<name>.png (cropped 128).
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/stat_icons_3d.py", encoding="utf-8").read())
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "damage_icons_3d.py"), encoding="utf-8").read()
src = src.split("\nICONS = {")[0].replace('"DmgIcons3D"', '"StatIcons3D"')
exec(src)  # helpers: mat, lin, mesh_obj, bevel_mod, prism, empty, make_sword, make_crit, ... + materials
OUT = os.path.join(REPO, "Assets", "Icons", "Stats")
os.makedirs(OUT, exist_ok=True)

RED = mat("ruby", lin((225, 40, 55)), rough=0.12, emit=lin((255, 60, 70)), emit_k=0.9, coat=1.0)
BLUE = mat("sapph", lin((50, 120, 255)), rough=0.08, trans=0.35, emit=lin((70, 140, 255)), emit_k=1.4, coat=1.0)
GREEN = mat("emer", lin((40, 200, 90)), rough=0.1, emit=lin((60, 230, 110)), emit_k=1.0, coat=1.0)
VIOLET = mat("amet", lin((150, 70, 235)), rough=0.1, emit=lin((170, 90, 255)), emit_k=1.3, coat=1.0)
DARK = mat("dark", lin((30, 32, 40)), rough=0.5)
CREAM = mat("cream", lin((240, 228, 200)), rough=0.8)
PURPLE_LEATHER = mat("pleather", lin((95, 40, 120)), rough=0.6)
FEATHER = mat("feather", lin((245, 248, 255)), rough=0.6)
FEATHER_TIP = mat("feather_tip", lin((90, 200, 255)), rough=0.5)
MINT = mat("mint", lin((90, 230, 170)), rough=0.4)
SAND = mat("sand", lin((255, 190, 80)), rough=0.6, emit=lin((255, 170, 60)), emit_k=0.4)
SAND_P = mat("sand_p", lin((190, 110, 255)), rough=0.6, emit=lin((170, 90, 255)), emit_k=0.6)
GLASS = mat("glass", lin((220, 240, 255)), rough=0.02, trans=0.9, coat=1.0)
POISON = mat("poison", lin((120, 220, 50)), rough=0.1, trans=0.4, emit=lin((120, 230, 40)), emit_k=0.9, coat=1.0)
BUBBLE = mat("bubble", lin((110, 190, 255)), rough=0.02, trans=0.85, emit=lin((90, 170, 255)), emit_k=0.35, coat=1.0)
EL_F = mat("elf", lin((255, 100, 30)), rough=0.2, emit=lin((255, 90, 20)), emit_k=2.0)
EL_T = mat("elt", lin((255, 215, 40)), rough=0.2, emit=lin((255, 210, 40)), emit_k=2.0)
EL_W = mat("elw", lin((70, 230, 170)), rough=0.2, emit=lin((60, 220, 160)), emit_k=1.5)
EL_I = mat("eli", lin((110, 190, 255)), rough=0.1, emit=lin((100, 180, 255)), emit_k=1.5, coat=1.0)
CRIT_RED = mat("crit_red", lin((235, 50, 40)), metal=0.7, rough=0.2, emit=lin((255, 60, 30)), emit_k=1.4)


def sphere(name, r, m, parent, loc=(0, 0, 0), scale=(1, 1, 1), seg=24, ico=None):
    bm = bmesh.new()
    if ico is not None:
        bmesh.ops.create_icosphere(bm, subdivisions=ico, radius=r)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg * 2 // 3), radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0] + loc[0], v.co.y * scale[1] + loc[1], v.co.z * scale[2] + loc[2]))
    return mesh_obj(name, bm, m, parent, smooth=ico is None)


def cyl(name, r1, r2, depth, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), seg=24, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    ob = mesh_obj(name, bm, m, parent, smooth=smooth)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def box(name, size, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.04):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    ob = mesh_obj(name, bm, m, parent)
    ob.location = loc
    ob.rotation_euler = rot
    if bev:
        bevel_mod(ob, bev, 2)
    return ob


def torus(name, R, r, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), arc=360):
    bm = bmesh.new()
    segs, rs = 36, 10
    rings = []
    for i in range(segs + (0 if arc >= 360 else 1)):
        a = math.radians(arc * i / segs)
        ring = []
        for j in range(rs):
            b = 2 * math.pi * j / rs
            ring.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rings.append(ring)
    n = len(rings)
    for i in range(n if arc >= 360 else n - 1):
        a, b2 = rings[i], rings[(i + 1) % n]
        for j in range(rs):
            bm.faces.new((a[j], a[(j + 1) % rs], b2[(j + 1) % rs], b2[j]))
    ob = mesh_obj(name, bm, m, parent, smooth=True)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def star_obj(name, m, parent, r_out=1.0, r_in=0.42, depth=0.46, n=8, loc=(0, 0, 0), scale=1.0):
    bm = bmesh.new()
    cf = bm.verts.new((0, -depth, 0))
    cb = bm.verts.new((0, depth, 0))
    ring = []
    for k in range(n * 2):
        a = math.radians(k * 180 / n + 90)
        rr = r_out if k % 2 == 0 else r_in
        ring.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    for k in range(n * 2):
        a, b = ring[k], ring[(k + 1) % (n * 2)]
        bm.faces.new((cf, a, b))
        bm.faces.new((cb, b, a))
    for v in bm.verts:
        v.co = v.co * scale + Vector(loc)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, m, parent)


def gem(name, m, parent, r=0.8, h=1.25, loc=(0, 0, 0)):
    """faceted crown-cut gem: octagon girdle, pointed pavilion, flat-ish table"""
    bm = bmesh.new()
    n = 8
    top = [bm.verts.new((0.6 * r * math.cos(2 * math.pi * k / n), 0.6 * r * math.sin(2 * math.pi * k / n), 0.45 * h)) for k in range(n)]
    mid = [bm.verts.new((r * math.cos(2 * math.pi * (k + 0.5) / n), r * math.sin(2 * math.pi * (k + 0.5) / n), 0.15 * h)) for k in range(n)]
    tip = bm.verts.new((0, 0, -0.6 * h))
    bm.faces.new(top)
    for k in range(n):
        bm.faces.new((top[k], mid[k], top[(k + 1) % n]))
        bm.faces.new((mid[k], mid[(k + 1) % n], top[(k + 1) % n]))
        bm.faces.new((mid[k], tip, mid[(k + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for v in bm.verts:
        v.co += Vector(loc)
    return mesh_obj(name, bm, m, parent)


# ---------------------------------------------------------------- the icons
def i_heart():
    r = empty("S_heart")
    pts = []
    for k in range(60):
        t = 2 * math.pi * k / 60
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x / 17, y / 17))
    h = prism("heart", pts, 0.5, RED, r)
    bevel_mod(h, 0.12, 4)
    h.data.polygons.foreach_set("use_smooth", [True] * len(h.data.polygons))
    return r


def i_mana():
    r = empty("S_mana")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=0.62)
    for v in bm.verts:
        if v.co.z > 0:
            k = min(1.0, v.co.z / 0.62)
            s = max(0.0, 1 - k) ** 1.1
            v.co.x *= s
            v.co.y *= s
            v.co.z = k * 1.15
    mesh_obj("drop", bm, BLUE, r, smooth=True)
    sphere("glint", 0.18, mat("glint", lin((210, 235, 255)), emit=lin((200, 230, 255)), emit_k=5), r, loc=(0, -0.05, -0.05))
    return r


def i_sword():
    return make_sword()


def i_hammer():
    r = empty("S_hammer")
    box("head", (1.1, 0.55, 0.55), STEEL, r, loc=(0, 0, 0.62), bev=0.07)
    box("band", (0.22, 0.6, 0.6), GOLD, r, loc=(0, 0, 0.62), bev=0.03)
    cyl("handle", 0.08, 0.08, 1.6, LEATHER, r, loc=(0, 0, -0.2))
    sphere("knob", 0.13, GOLD, r, loc=(0, 0, -1.02))
    r.rotation_euler = (0, math.radians(-30), 0)
    return r


def i_shield():
    r = empty("S_shield")
    cyl("plate", 0.9, 0.9, 0.16, STEEL, r, rot=(math.radians(90), 0, 0), seg=32)
    torus("rim", 0.9, 0.08, GOLD, r, rot=(math.radians(90), 0, 0))
    sphere("boss", 0.26, GOLD, r, loc=(0, -0.12, 0), scale=(1, 0.6, 1))
    return r


def i_helmet():
    r = empty("S_helmet")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=0.78)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.25], context="VERTS")
    for v in bm.verts:
        v.co.z *= 1.1
    ob = mesh_obj("dome", bm, STEEL, r, smooth=True)
    sol = ob.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.06
    box("visor", (0.9, 0.2, 0.12), DARK, r, loc=(0, -0.68, -0.05), bev=0.03)
    torus("brim", 0.76, 0.06, GOLD, r, loc=(0, 0, -0.27))
    crest = prism("crest", [(-0.08, 0.6), (0.08, 0.6), (0.06, 1.25), (-0.3, 1.05)], 0.12, GOLD, r)
    crest.rotation_euler = (0, 0, math.radians(90))
    return r


def i_crit():
    return make_crit()


def i_critdmg():
    r = empty("S_critdmg")
    star_obj("star", CRIT_RED, r)
    sphere("core", 0.16, CRIT_CORE, r, loc=(0, -0.34, 0))
    r.rotation_euler = (math.radians(8), math.radians(14), math.radians(-18))
    return r


def dagger(name, parent, ang):
    d = empty(name)
    d.parent = parent
    b = prism("blade", [(-0.1, -0.1), (0.1, -0.1), (0.07, 1.0), (0, 1.2), (-0.07, 1.0)], 0.06, STEEL, d)
    bevel_mod(b, 0.025, 2)
    box("guard", (0.5, 0.12, 0.1), GOLD, d, loc=(0, 0, -0.15), bev=0.02)
    cyl("grip", 0.055, 0.055, 0.45, LEATHER, d, loc=(0, 0, -0.42))
    d.rotation_euler = (0, math.radians(ang), 0)
    return d


def i_daggers():
    r = empty("S_daggers")
    dagger("d1", r, 32)
    dagger("d2", r, -32)
    torus("swoosh", 1.0, 0.035, mat("swoosh", lin((140, 220, 255)), emit=lin((140, 220, 255)), emit_k=2.0), r,
          loc=(0, 0.2, 0.1), rot=(math.radians(90), 0, math.radians(20)), arc=150)
    return r


def hourglass(name, sand):
    r = empty(name)
    for z in (0.95, -0.95):
        cyl("cap", 0.62, 0.62, 0.12, GOLD, r, loc=(0, 0, z), seg=6, smooth=False)
    for a in (30, 150, 270):
        cyl("post", 0.05, 0.05, 1.8, GOLD, r, loc=(0.52 * math.cos(math.radians(a)), 0.52 * math.sin(math.radians(a)), 0))
    cyl("bulb_t", 0.06, 0.44, 0.85, GLASS, r, loc=(0, 0, 0.45))
    cyl("bulb_b", 0.44, 0.06, 0.85, GLASS, r, loc=(0, 0, -0.45))
    cyl("sand_t", 0.05, 0.26, 0.35, sand, r, loc=(0, 0, 0.25))
    cyl("sand_b", 0.36, 0.05, 0.38, sand, r, loc=(0, 0, -0.66))
    cyl("stream", 0.02, 0.02, 0.5, sand, r, loc=(0, 0, -0.2))
    return r


def i_hourglass():
    return hourglass("S_hourglass", SAND)


def i_hourglass_cast():
    return hourglass("S_hourglass_cast", SAND_P)


def i_magic():
    r = empty("S_magic")
    sphere("orb", 0.6, VIOLET, r, loc=(0, 0, 0.25))
    sphere("glint", 0.15, mat("vglint", lin((240, 220, 255)), emit=lin((240, 220, 255)), emit_k=6), r, loc=(-0.15, -0.4, 0.45))
    cyl("cup", 0.3, 0.5, 0.25, GOLD, r, loc=(0, 0, -0.38))
    for a in (90, 210, 330):
        p = prism("prong", [(-0.06, -0.3), (0.06, -0.3), (0.02, 0.45), (-0.02, 0.45)], 0.08, GOLD, r)
        p.location = (0.45 * math.cos(math.radians(a)), 0.45 * math.sin(math.radians(a)), 0)
        p.rotation_euler = (0, math.radians(-18), math.radians(a - 90))
    return r


def i_critres():
    r = i_shield()
    r.name = "S_critres"
    star_obj("emblem", CRIT, r, r_out=0.48, r_in=0.2, depth=0.1, loc=(0, -0.2, 0))
    return r


def feather(name, parent, length, m_body, m_tip, ang, off=(0, 0, 0)):
    f = empty(name)
    f.parent = parent
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.2, v.co.y * 0.05, (v.co.z * 0.5 + 0.5) * length))
        v.co.x += 0.06 * math.sin(v.co.z * 2.2)
    mesh_obj("vane", bm, m_body, f, smooth=True)
    sphere("tip", 1.0, m_tip, f, loc=(0.04, 0, length * 0.85), scale=(0.15, 0.055, 0.2 * length))
    cyl("quill", 0.02, 0.012, length * 1.05, mat("quill", lin((220, 200, 160)), rough=0.4), f, loc=(0, -0.03, length * 0.5))
    f.rotation_euler = (0, math.radians(ang), 0)
    f.location = off
    return f


def i_wing():
    r = empty("S_wing")
    for k in range(5):
        feather(f"f{k}", r, 1.0 + 0.22 * k, FEATHER, FEATHER_TIP, -15 + k * 22, (0.0, 0.0, -0.7))
    r.rotation_euler = (0, math.radians(-20), 0)
    return r


def i_feather():
    r = empty("S_feather")
    feather("f", r, 1.9, MINT, mat("mint_tip", lin((40, 150, 120)), rough=0.4), -32, (0, 0, -0.9))
    return r


def i_attr(code, m):
    def fn():
        r = empty("S_" + code)
        gem("gem", m, r)
        return r
    return fn


def i_elem():
    r = empty("S_elem")
    sphere("core", 0.35, mat("prism_core", lin((255, 255, 255)), emit=lin((255, 255, 255)), emit_k=3), r)
    for k, m in enumerate((EL_F, EL_T, EL_W, EL_I)):
        a = math.radians(45 + 90 * k)
        sphere(f"e{k}", 0.34, m, r, loc=(0.62 * math.cos(a), 0, 0.62 * math.sin(a)))
    torus("ring", 0.62, 0.035, GOLD, r, rot=(math.radians(90), 0, 0))
    return r


def i_arrow():
    r = empty("S_arrow")
    cyl("shaft", 0.045, 0.045, 2.0, mat("wood", lin((150, 100, 55)), rough=0.6), r)
    cyl("head", 0.16, 0.0, 0.42, STEEL, r, loc=(0, 0, 1.2), seg=4, smooth=False)
    for a in (0, 120, 240):
        p = prism("fletch", [(0, -1.0), (0.22, -0.95), (0.18, -0.55), (0, -0.6)], 0.02, mat("fletch", lin((200, 60, 60)), rough=0.6), r)
        p.rotation_euler = (0, 0, math.radians(a))
    r.rotation_euler = (0, math.radians(-40), 0)
    return r


def i_book():
    r = empty("S_book")
    box("cover", (1.3, 0.34, 1.6), PURPLE_LEATHER, r, bev=0.05)
    box("pages", (1.2, 0.26, 1.52), CREAM, r, loc=(0.06, 0, 0), bev=0.02)
    for x, z in ((-0.6, 0.75), (0.6, 0.75), (-0.6, -0.75), (0.6, -0.75)):
        box("corner", (0.16, 0.38, 0.16), GOLD, r, loc=(x, 0, z), bev=0.02)
    star_obj("rune", mat("rune", lin((120, 220, 255)), emit=lin((120, 220, 255)), emit_k=4), r, r_out=0.38, r_in=0.16, depth=0.03,
             n=6, loc=(0, -0.19, 0.05))
    r.rotation_euler = (0, 0, math.radians(-20))
    return r


def i_orbit():
    r = empty("S_orbit")
    sphere("orb", 0.48, mat("orb_c", lin((80, 230, 255)), rough=0.05, emit=lin((80, 230, 255)), emit_k=2.2, coat=1.0), r)
    torus("ring", 0.85, 0.045, GOLD, r, rot=(math.radians(70), math.radians(20), 0))
    sphere("moon", 0.14, VIOLET, r, loc=(0.82, -0.1, 0.25))
    return r


def i_area():
    r = empty("S_area")
    AREA = mat("area", lin((255, 170, 60)), emit=lin((255, 150, 40)), emit_k=2.5)
    cyl("disc", 0.9, 0.9, 0.06, mat("area_d", lin((255, 140, 40)), trans=0.5, emit=lin((255, 120, 30)), emit_k=1.0), r)
    torus("w1", 0.95, 0.07, AREA, r)
    torus("w2", 0.6, 0.05, AREA, r, loc=(0, 0, 0.05))
    sphere("hit", 0.22, mat("area_c", lin((255, 240, 200)), emit=lin((255, 240, 200)), emit_k=5), r, loc=(0, 0, 0.15))
    r.rotation_euler = (math.radians(-35), 0, 0)
    return r


def i_poison():
    r = empty("S_poison")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=0.6)
    for v in bm.verts:
        if v.co.z > 0:
            k = min(1.0, v.co.z / 0.6)
            s = max(0.0, 1 - k) ** 1.1
            v.co.x *= s
            v.co.y *= s
            v.co.z = k * 1.05
    mesh_obj("drop", bm, POISON, r, smooth=True)
    for k, (x, z, s) in enumerate(((0.62, 0.6, 0.14), (0.78, 0.25, 0.1), (-0.6, 0.75, 0.09))):
        sphere(f"b{k}", s, POISON, r, loc=(x, 0, z))
    return r


def i_chain():
    r = empty("S_chain")
    for k in range(3):
        torus(f"l{k}", 0.34, 0.08, STEEL, r, loc=(0, 0, -0.6 + 0.58 * k), rot=(0, math.radians(90 * (k % 2)), 0) if True else None)
        r.children[-1].scale = (1, 1, 1.45)
    r.rotation_euler = (0, math.radians(-35), 0)
    return r


def i_pen():
    r = empty("S_pen")
    box("plate", (1.0, 0.18, 1.2), STEEL, r, bev=0.04)
    a = i_arrow()
    a.parent = r
    a.rotation_euler = (math.radians(80), 0, math.radians(-25))
    sphere("spark", 0.16, CRIT_CORE, r, loc=(0, -0.12, 0))
    return r


def i_ward():
    r = empty("S_ward")
    sphere("bubble", 0.95, BUBBLE, r, seg=32)
    gem("gem", BLUE, r, r=0.32, h=0.55)
    return r


def i_tower():
    r = empty("S_tower")
    pts = [(-0.6, 0.85), (0.6, 0.85), (0.6, -0.35), (0, -1.0), (-0.6, -0.35)]
    t = prism("tower", pts, 0.2, STEEL, r)
    bevel_mod(t, 0.06, 3)
    box("v", (0.14, 0.24, 1.4), GOLD, r, loc=(0, -0.02, 0.0), bev=0.02)
    box("h", (0.9, 0.24, 0.14), GOLD, r, loc=(0, -0.02, 0.35), bev=0.02)
    return r


def i_res():
    r = i_shield()
    r.name = "S_res"
    for k, m in enumerate((EL_F, EL_T, EL_W, EL_I)):
        a = math.radians(45 + 90 * k)
        sphere(f"g{k}", 0.16, m, r, loc=(0.55 * math.cos(a), -0.14, 0.55 * math.sin(a)))
    return r


ICONS = {
    "heart": i_heart, "mana": i_mana, "sword": i_sword, "hammer": i_hammer, "shield": i_shield, "helmet": i_helmet,
    "crit": i_crit, "critdmg": i_critdmg, "daggers": i_daggers, "hourglass": i_hourglass, "hourglass_cast": i_hourglass_cast,
    "magic": i_magic, "critres": i_critres, "wing": i_wing, "feather": i_feather, "str": i_attr("str", RED),
    "dex": i_attr("dex", GREEN), "int": i_attr("int", VIOLET), "elem": i_elem, "arrow": i_arrow, "book": i_book,
    "orbit": i_orbit, "area": i_area, "poison": i_poison, "chain": i_chain, "pen": i_pen, "ward": i_ward,
    "tower": i_tower, "res": i_res,
}
roots = {}
for i, (k, fn) in enumerate(ICONS.items()):
    rt = fn()
    rt.location.x += i * 6
    roots[k] = rt

# ---------------------------------------------------------------- render (same rig as damage_icons_3d.py)
try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 64
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 256
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
try:
    sc.view_settings.view_transform = "Standard"
except Exception:
    pass
if not sc.world:
    sc.world = bpy.data.worlds.new("SI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6
cam_data = bpy.data.cameras.new("SI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("SI_cam", cam_data)
COLL.objects.link(cam)
sc.camera = cam


def light(name, kind, energy, color, size=1.0):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


key = light("SI_key", "AREA", 330, (1.0, 0.96, 0.9), 3.5)
rim = light("SI_rim", "AREA", 220, (0.75, 0.85, 1.0), 1.5)
fill = light("SI_fill", "AREA", 50, (0.8, 0.85, 1.0), 3.0)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3)
catcher = mesh_obj("SI_shadow", bm, mat("catch", (1, 1, 1)))
catcher.is_shadow_catcher = True


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


for name, rt in roots.items():
    for other in roots.values():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not rt
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in rt.children_recursive if ob.type in ("MESH", "CURVE") for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    cam.location = c + Vector((-0.55, -1.0, 0.42)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = max(hi - lo) * 1.1
    key.location = c + Vector((-2.4, -2.0, 5.2))
    aim(key, c)
    rim.location = c + Vector((2.6, 2.6, 1.2))
    aim(rim, c)
    fill.location = c + Vector((2.5, -3.0, -0.5))
    aim(fill, c)
    catcher.location = (c.x, c.y, lo.z - 0.02)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
print("[StatIcons3D] rendered", len(roots))
