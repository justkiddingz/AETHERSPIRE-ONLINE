"""UI KIT - player status card (bottom-left HP / MP / EXP), user 2026-12-08.

Direction: base = design "B Arcane Orb" (level in a glass orb on the left, glass panel, pill bars), colours = the menu
button icons (Assets/Icons/_sheet_menu.png): deep navy enamel + gold rims + cream-white, soft blue glow.
This card is the FIRST piece of the game's UI kit: the same materials / rims / gems will frame every future window,
so keep them reusable (see docs/UI_KIT_PROCESS.md).

Built as code (curves extruded into 3D, bevelled gold, glass orb), rendered in Cycles, front orthographic camera
(UI frames face the screen; the 3D look comes from bevels + top-left key light + rim light).
Three variants stacked in scene "UICard"; render -> Assets/Blender/UIKit/card_variants.png
    os.environ["AETHERSPIRE_REPO"] = r"<repo>"; exec(open(r"<repo>/Assets/Blender/scripts/ui_card_kit.py").read())
RENDER = False before exec to only build (look in the viewport).
"""
import bpy, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "UIKit")
SCENE = "UICard"

# ------------------------------------------------------------------ palette (from the menu icons)
NAVY = (0.010, 0.018, 0.060)
NAVY_HI = (0.035, 0.060, 0.170)
GOLD = (1.00, 0.66, 0.28)
GOLD_LIGHT = (1.00, 0.85, 0.55)
CREAM = (1.00, 0.93, 0.80)
GLOW = (0.30, 0.60, 1.00)


# ------------------------------------------------------------------ materials
def mat(name, base, metal=0.0, rough=0.4, emit=None, estr=0.0, trans=0.0, coat=0.0, alpha=1.0, ior=1.45):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    def s(key, v):
        if key in b.inputs:
            b.inputs[key].default_value = v
    s("Base Color", base + (1,))
    s("Metallic", metal)
    s("Roughness", rough)
    s("Transmission Weight", trans)
    s("IOR", ior)
    s("Coat Weight", coat)
    s("Coat Roughness", 0.08)
    s("Alpha", alpha)
    if emit:
        s("Emission Color", emit + (1,))
        s("Emission Strength", estr)
    m.diffuse_color = base + (1,)
    if alpha < 1:
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m


def materials():
    return {
        "gold": mat("UIK_Gold", GOLD, metal=1.0, rough=0.28),
        "goldL": mat("UIK_GoldLight", GOLD_LIGHT, metal=1.0, rough=0.22),
        "navy": mat("UIK_NavyEnamel", NAVY, rough=0.32, coat=0.6),
        "navyHi": mat("UIK_NavyHi", NAVY_HI, rough=0.35, coat=0.4),
        "trough": mat("UIK_Trough", (0.004, 0.006, 0.018), rough=0.5),
        "cream": mat("UIK_Cream", CREAM, rough=0.35, emit=CREAM, estr=0.25),
        "glass": mat("UIK_OrbGlass", (0.02, 0.045, 0.18), rough=0.12, coat=1.0, emit=(0.10, 0.25, 0.9), estr=0.45),  # glossy arcane orb (glass read too milky)
        "core": mat("UIK_OrbCore", (0.05, 0.10, 0.35), rough=0.5, emit=(0.22, 0.42, 1.0), estr=2.2),
        "hp": mat("UIK_HP", (0.55, 0.02, 0.04), rough=0.2, coat=1.0, emit=(1.0, 0.10, 0.12), estr=0.25),
        "mp": mat("UIK_MP", (0.03, 0.16, 0.65), rough=0.2, coat=1.0, emit=(0.15, 0.4, 1.0), estr=0.25),
        "exp": mat("UIK_EXP", (0.85, 0.50, 0.08), rough=0.2, coat=1.0, emit=(1.0, 0.7, 0.25), estr=0.3),
        "shine": mat("UIK_Shine", (1, 1, 1), rough=0.1, emit=(1, 1, 1), estr=0.4, alpha=0.18),
        "gem": mat("UIK_Gem", (0.45, 0.70, 1.0), rough=0.03, trans=0.85, coat=1.0, emit=(0.3, 0.55, 1.0), estr=0.8, ior=1.6),
        "back": mat("UIK_Backdrop", (0.16, 0.22, 0.16), rough=0.9),
    }


# ------------------------------------------------------------------ geometry helpers (X right, Z up, camera looks +Y)
COLL = None


def link(ob):
    COLL.objects.link(ob)
    return ob


def roundrect(cx, cz, w, h, r, seg=6):
    r = min(r, w / 2, h / 2)
    pts = []
    for (ax, az, a0) in ((cx + w / 2 - r, cz + h / 2 - r, 0), (cx - w / 2 + r, cz + h / 2 - r, 90),
                         (cx - w / 2 + r, cz - h / 2 + r, 180), (cx + w / 2 - r, cz - h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((ax + r * math.cos(a), az + r * math.sin(a)))
    return pts


def circle(cx, cz, r, n=48, a0=0.0, a1=360.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + (0 if a1 - a0 >= 360 else 1))]


def slab(name, pts, y, depth, bevel, m):
    """flat 2D outline extruded toward the camera; front face at y - depth - bevel."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = depth / 2
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts):
        sp.points[i].co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    ob = link(bpy.data.objects.new(name, cu))
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = (0, y - depth / 2, 0)
    cu.materials.append(m)
    return ob


def tube(name, pts, y, radius, m, closed=True):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts):
        sp.points[i].co = (x, y, z, 1)
    sp.use_cyclic_u = closed
    ob = link(bpy.data.objects.new(name, cu))
    cu.materials.append(m)
    return ob


def sphere(name, x, y, z, r, m, seg=48, ring=24):
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    ob.location = (x, y, z)
    me.materials.append(m)
    return ob


def gem(name, x, y, z, s, m, rot=0.0, sz=None):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = (x, y, z)
    ob.scale = (s, s * 0.6, sz or s * 1.3)
    ob.rotation_euler = (0, math.radians(rot), 0)
    me.materials.append(m)
    return ob


def text(name, body, x, y, z, size, m, align="CENTER", font_bold=True):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.size = size
    cu.extrude = 0.004
    for fp in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"):
        if font_bold and os.path.exists(fp):
            try:
                cu.font = bpy.data.fonts.load(fp, check_existing=True)
            except Exception:
                pass
            break
    ob = link(bpy.data.objects.new(name, cu))
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = (x, y, z)
    cu.materials.append(m)
    return ob


# ------------------------------------------------------------------ shared card parts
CARD_W = 3.4


def bars(M, z0, gems=False, ends=None):
    """HP / MP / EXP bars in gold-piped troughs (x 0.86 .. 3.22)."""
    x0, x1 = 0.88, 3.20
    w = x1 - x0
    rows = (("hp", 0.69, 0.19, 1.0, "HP 180 / 180"), ("mp", 0.47, 0.16, 1.0, "MP 70 / 70"), ("exp", 0.29, 0.075, 0.605, None))
    for key, zc, h, frac, label in rows:
        zc += z0
        slab(f"Trough_{key}", roundrect(x0 + w / 2, zc, w + 0.04, h + 0.04, (h + 0.04) / 2, 8), -0.055, 0.01, 0.006, M["trough"])
        tube(f"Pipe_{key}", roundrect(x0 + w / 2, zc, w + 0.07, h + 0.07, (h + 0.07) / 2, 10), -0.065, 0.0075, M["goldL"])
        fw = w * frac
        slab(f"Fill_{key}", roundrect(x0 + fw / 2, zc, fw, h, h / 2, 8), -0.075, 0.012, h * 0.22, M[key])
        if h > 0.1:
            slab(f"Shine_{key}", roundrect(x0 + fw / 2, zc + h * 0.2, fw - h * 0.6, h * 0.28, h * 0.14, 6), -0.105, 0.002, 0.004, M["shine"])
        if label:
            text(f"Txt_{key}", label, x0 + w / 2, -0.13, zc - 0.005, h * 0.62, M["cream"])
        if ends == "gem":
            gem(f"EndGem_{key}", x1 + 0.09, -0.08, zc, 0.035, M["gem"])
        elif ends == "diamond":
            gem(f"EndGem_{key}", x1 + 0.09, -0.08, zc, 0.03, M["goldL"])
    text("Txt_exp", "EXP 60.5%", x1, -0.10, z0 + 0.17, 0.085, M["cream"], align="RIGHT")


def orb(M, cx, cz, r=0.31):
    sphere("OrbGlass", cx, -0.32, cz, r, M["glass"])
    sphere("OrbCore", cx, -0.32, cz, r * 0.86, M["core"])
    sp = sphere("OrbSpec", cx - r * 0.42, -0.32 - r * 0.72, cz + r * 0.48, r * 0.16, M["shine"], 24, 12)
    sp.scale = (1.4, 0.4, 0.8)
    sp.rotation_euler = (0, math.radians(35), 0)
    text("Txt_LV", "LV", cx, -0.70, cz + r * 0.46, 0.08, M["goldL"])
    text("Txt_Lvl", "5", cx, -0.70, cz - r * 0.08, 0.30, M["cream"])


def panel(M, z0, chamfer=False, x0=0.30):
    w, h = CARD_W - x0, 0.84
    cx, cz = x0 + w / 2, z0 + 0.52
    seg = 1 if chamfer else 8
    r = 0.16
    slab("PanelGold", roundrect(cx, cz, w + 0.07, h + 0.07, r + 0.035, seg), 0.02, 0.05, 0.014, M["gold"])
    slab("PanelEnamel", roundrect(cx, cz, w, h, r, seg), 0.0, 0.04, 0.008, M["navy"])
    tube("PanelInnerLine", roundrect(cx, cz, w - 0.10, h - 0.10, r - 0.05, seg), -0.05, 0.006, M["goldL"])
    return cx, cz, w, h


# ------------------------------------------------------------------ the three variants
def variant_1(M, z0):
    """GILDED ORB: closest to B - rounded navy enamel, double gold rim, orb in a gold bezel with 4 prongs."""
    panel(M, z0)
    ox, oz = 0.40, z0 + 0.52
    tube("Bezel", circle(ox, oz, 0.355, 64), -0.30, 0.035, M["gold"])
    tube("BezelInner", circle(ox, oz, 0.405, 64), -0.22, 0.012, M["goldL"])
    for a in (90, 0, 270, 180):
        gem(f"Prong_{a}", ox + 0.42 * math.cos(math.radians(a)), -0.28, oz + 0.42 * math.sin(math.radians(a)), 0.035, M["goldL"])
    orb(M, ox, oz)
    bars(M, z0, ends="diamond")


def variant_2(M, z0):
    """CROWNED FILIGREE: orb in a gold crescent cradle with a small crown, gold scrollwork at the right end, gem on top."""
    cx, cz, w, h = panel(M, z0)
    ox, oz = 0.40, z0 + 0.52
    tube("Cradle", circle(ox, oz, 0.39, 40, 195, 345), -0.26, 0.035, M["gold"], closed=False)
    for side in (-1, 1):  # scroll ends of the cradle
        a0 = 195 if side < 0 else 345
        ex, ez = ox + 0.39 * math.cos(math.radians(a0)), oz + 0.39 * math.sin(math.radians(a0))
        spiral = [(ex + side * 0.07 * (1 - t / 18) * math.cos(math.radians(90 + side * t * 25)) - side * 0.0,
                   ez + 0.07 * (1 - t / 18) * math.sin(math.radians(90 + side * t * 25)) - 0.07) for t in range(18)]
        tube(f"CradleScroll_{side}", spiral, -0.26, 0.014, M["goldL"], closed=False)
    for i, dx in enumerate((-0.11, 0.0, 0.11)):  # crown spikes
        hgt = 0.16 if dx == 0 else 0.11
        slab(f"Crown_{i}", [(ox + dx - 0.05, oz + 0.33), (ox + dx, oz + 0.33 + hgt), (ox + dx + 0.05, oz + 0.33)], -0.24, 0.03, 0.01, M["gold"])
    gem("CrownGem", ox, -0.30, oz + 0.43, 0.035, M["gem"])
    orb(M, ox, oz)
    # filigree scrolls at the right end (top + bottom corners) + a gem on the top edge
    rx = CARD_W - 0.02
    for side in (1, -1):
        base_z = cz + side * (h / 2 + 0.02)
        pts = []
        for t in range(26):
            rr = 0.12 * (1 - t / 30)
            a = math.radians(180 + side * t * 22)
            pts.append((rx - 0.14 + rr * math.cos(a) * -1, base_z - side * 0.02 + rr * math.sin(a) * side))
        tube(f"Filigree_{side}", pts, -0.06, 0.012, M["goldL"], closed=False)
    gem("TopGem", cx + 0.25, -0.07, cz + h / 2 + 0.04, 0.05, M["gem"])
    slab("TopGemSeat", roundrect(cx + 0.25, cz + h / 2 + 0.04, 0.2, 0.06, 0.03, 4), -0.03, 0.02, 0.01, M["gold"])
    bars(M, z0, ends="gem")


def variant_3(M, z0):
    """WINGED HALO: chamfered (cut-corner) panel, orb with a gold halo and gold feather wings, crystal gems at bar ends."""
    panel(M, z0, chamfer=True)
    ox, oz = 0.40, z0 + 0.52
    for side in (1, -1):  # feather wings fanning out to the upper-left and lower-left behind the orb
        for i in range(4):
            ang = side * (28 + i * 22) + 180
            length = 0.42 - i * 0.05
            a = math.radians(ang)
            tip = (ox + math.cos(a) * (0.30 + length), oz + math.sin(a) * (0.30 + length))
            perp = (-math.sin(a) * 0.05, math.cos(a) * 0.05)
            base = (ox + math.cos(a) * 0.26, oz + math.sin(a) * 0.26)
            mid = (ox + math.cos(a) * (0.30 + length * 0.55), oz + math.sin(a) * (0.30 + length * 0.55))
            pts = [(base[0] + perp[0] * 0.6, base[1] + perp[1] * 0.6), (mid[0] + perp[0], mid[1] + perp[1]), tip,
                   (mid[0] - perp[0], mid[1] - perp[1]), (base[0] - perp[0] * 0.6, base[1] - perp[1] * 0.6)]
            slab(f"Feather_{side}_{i}", pts, 0.0 - i * 0.004, 0.025, 0.008, M["gold"] if i % 2 == 0 else M["goldL"])
    tube("Halo", circle(ox, oz, 0.37, 64), -0.30, 0.022, M["goldL"])
    tube("HaloOuter", circle(ox, oz, 0.43, 64), -0.18, 0.01, M["gold"])
    orb(M, ox, oz)
    bars(M, z0, ends="gem")


# ------------------------------------------------------------------ scene, lights, camera, render
def look_at(ob, target):
    d = (target[0] - ob.location.x, target[1] - ob.location.y, target[2] - ob.location.z)
    from mathutils import Vector
    ob.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()


def build():
    global COLL
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for ob in list(sc.collection.all_objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(sc.collection.children):
        bpy.data.collections.remove(c)
    COLL = bpy.data.collections.new("UICardKit")
    sc.collection.children.link(COLL)
    bpy.context.window.scene = sc
    M = materials()
    labels = ("1  Gilded Orb", "2  Crowned Filigree", "3  Winged Halo")
    for i, fn in enumerate((variant_1, variant_2, variant_3)):
        z0 = -i * 1.55
        fn(M, z0)
        text(f"Title_{i}", labels[i], 0.0, -0.2, z0 + 1.15, 0.13, M["cream"], align="LEFT")
    # backdrop (game-like green so the card is judged on the world, not on black)
    bd = slab("Backdrop", roundrect(1.6, -1.0, 9, 7, 0.01, 1), 0.6, 0.02, 0.0, M["back"])
    # lights: key warm top-left, fill cool front-right, rim behind
    tgt = (1.6, 0, -1.0)
    for name, loc, energy, col, size in (("Key", (-3.5, -6, 4.5), 900, (1.0, 0.94, 0.85), 4.0),
                                         ("Fill", (6, -6, -2), 250, (0.75, 0.85, 1.0), 5.0),
                                         ("Rim", (3, 3, 5), 700, (0.8, 0.9, 1.0), 3.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.color, ld.size = energy, col, size
        lo = link(bpy.data.objects.new(name, ld))
        lo.location = loc
        look_at(lo, tgt)
    cd = bpy.data.cameras.new("UICam")
    cd.type = "ORTHO"
    cd.ortho_scale = 4.7
    cam = link(bpy.data.objects.new("UICam", cd))
    cam.location = (1.55, -8, -1.0)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    w = sc.world or bpy.data.worlds.new("UIKWorld")
    sc.world = w
    w.use_nodes = True
    bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bgn.inputs[0].default_value = (0.03, 0.035, 0.05, 1)
    bgn.inputs[1].default_value = 0.6
    r = sc.render
    try:
        r.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    r.resolution_x, r.resolution_y = 1100, 1150
    r.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    return sc


def render(sc):
    os.makedirs(OUT, exist_ok=True)
    sc.render.filepath = os.path.join(OUT, "card_variants.png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    return sc.render.filepath


sc = build()
if globals().get("RENDER", True):
    print("[UI CARD] rendered:", render(sc))
print("[UI CARD] built scene", SCENE)
