"""UI KIT - player card, FLAT 2D drafts (user 2026-12-09: "ลองทำ 1,2,3 เป็นแบบที่เป็น 2D ใน blender").
Same theme as the round menu icons (navy + thin gold rings + cream), base = "B Arcane Orb". Three different STRUCTURES:
  1 Orb + Banner   (level orb, one panel with a pointed end, 3 pill bars)
  2 Ring Gauge     (EXP is the ring round the orb, only HP + MP bars)
  3 Open Blades    (no panel: slanted bars that float beside the orb)
Everything is flat polygons with gradients (emission only, Standard view transform), 1 unit = 1 HUD pixel.
    exec(open(r"<repo>/Assets/Blender/scripts/ui_card_2d.py", encoding="utf-8").read())
Output: scene "UICard2D", Assets/Blender/UIKit/card_2d_variants.png
"""
import bpy, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "UIKit")
SCENE = "UICard2D"


def lin(h, a=1.0):
    def c(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(int(h[0:2], 16)), c(int(h[2:4], 16)), c(int(h[4:6], 16)), a)


NAVY_T, NAVY_B = "2B3A66", "131B36"
GOLD_T, GOLD_B = "F6D58E", "B98A3E"
CREAM = "FFF3D8"
INK = "0A0F20"
HP = ("FF6B6B", "C22B45")
MP = ("63B4FF", "2A62C9")
XP = ("FFE08A", "E0A233")

old = bpy.data.scenes.get(SCENE)
if old:
    for o in list(old.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scn = old
else:
    scn = bpy.data.scenes.new(SCENE)
bpy.context.window.scene = scn


def material():
    m = bpy.data.materials.get("UI2D_vcol")
    if m:
        return m
    m = bpy.data.materials.new("UI2D_vcol")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    att = nt.nodes.new("ShaderNodeAttribute")
    att.attribute_name = "col"
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(att.outputs["Color"], em.inputs["Color"])
    nt.links.new(att.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


MAT = material()
Z = [0.0]
ORIGIN = [0.0, 0.0, 1.0]  # x, y, scale of the card being drawn


def place(x, y):
    return (ORIGIN[0] + x * ORIGIN[2], ORIGIN[1] + y * ORIGIN[2])


def poly(pts, top, bottom=None, a=1.0, ab=None):
    """filled polygon with a vertical gradient; draw order = call order."""
    bottom = bottom or top
    ab = a if ab is None else ab
    Z[0] += 0.01
    P = [place(*p) for p in pts]
    me = bpy.data.meshes.new("u")
    me.from_pydata([(x, y, 0) for x, y in P], [], [list(range(len(P)))])
    ys = [p[1] for p in P]
    lo, hi = min(ys), max(ys)
    ct, cb = lin(top, a), lin(bottom, ab)
    att = me.attributes.new("col", "FLOAT_COLOR", "POINT")
    for i, (_, y) in enumerate(P):
        k = (y - lo) / (hi - lo or 1)
        att.data[i].color = tuple(cb[j] + (ct[j] - cb[j]) * k for j in range(4))
    me.materials.append(MAT)
    o = bpy.data.objects.new("u", me)
    o.location.z = Z[0]
    scn.collection.objects.link(o)
    return o


def circle(cx, cy, r, n=96):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rrect(x0, y0, x1, y1, r, n=8):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def grow(pts, d):
    """offset a (mostly convex, counter-clockwise) outline outward by d."""
    out, n = [], len(pts)
    for i in range(n):
        ax, ay = pts[i - 1]
        bx, by = pts[i]
        cx, cy = pts[(i + 1) % n]
        e1, e2 = (bx - ax, by - ay), (cx - bx, cy - by)
        l1, l2 = math.hypot(*e1) or 1e-9, math.hypot(*e2) or 1e-9
        n1, n2 = (e1[1] / l1, -e1[0] / l1), (e2[1] / l2, -e2[0] / l2)
        k = max(1 + n1[0] * n2[0] + n1[1] * n2[1], 0.35)
        out.append((bx + (n1[0] + n2[0]) * d / k, by + (n1[1] + n2[1]) * d / k))
    return out


def shadow(pts, dy=-3, spread=7, strength=0.09):
    for i in range(5, 0, -1):
        poly([(x, y + dy) for x, y in grow(pts, spread * i / 5)], "000000", a=strength)


def framed(pts, face=(NAVY_T, NAVY_B), face_a=0.96, rim=2.2, inner=True):
    """the menu-icon frame: dark edge, gold rim, dark gap, navy face, hairline gold inside."""
    shadow(pts)
    poly(grow(pts, rim + 1.0), INK)
    poly(grow(pts, rim), GOLD_T, GOLD_B)
    poly(pts, INK)
    poly(grow(pts, -1.0), face[0], face[1], a=face_a)
    if inner:
        poly(grow(pts, -3.6), GOLD_T, GOLD_B, a=0.55)
        poly(grow(pts, -4.4), face[0], face[1])


def diamond(cx, cy, r, gem=("BFE6FF", "3E86E0")):
    d = [(cx + r, cy), (cx, cy + r * 1.35), (cx - r, cy), (cx, cy - r * 1.35)]
    poly(grow(d, 2.4), INK)
    poly(grow(d, 1.4), GOLD_T, GOLD_B)
    poly(d, gem[0], gem[1])
    poly([(cx, cy + r * 1.35), (cx - r, cy), (cx, cy)], "FFFFFF", a=0.35)


_FONTS = [r"C:\Windows\Fonts\seguisb.ttf", r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
FONT = bpy.data.fonts.load(next(p for p in _FONTS if os.path.exists(p)), check_existing=True)


def text(s, x, y, size, color=CREAM, align="CENTER", outline=1.1):
    def one(dx, dy, col):
        Z[0] += 0.01
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.font, cu.size = s, FONT, size * ORIGIN[2]
        cu.align_x, cu.align_y = align, "CENTER"
        m = bpy.data.materials.get("UI2D_t" + col)
        if not m:
            m = bpy.data.materials.new("UI2D_t" + col)
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = lin(col)
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(em.outputs[0], out.inputs["Surface"])
        cu.materials.append(m)
        o = bpy.data.objects.new("t", cu)
        px, py = place(x + dx, y + dy)
        o.location = (px, py, Z[0])
        scn.collection.objects.link(o)
    if outline:
        for i in range(12):
            a = i * math.pi / 6
            one(outline * math.cos(a), outline * math.sin(a), INK)
    one(0, 0, color)


def pill_bar(x0, y0, x1, y1, frac, cols, shape=None):
    """trough + gradient fill + top shine. shape(x0, y0, x1, y1) gives the outline."""
    shape = shape or (lambda a, b, c, d: rrect(a, b, c, d, (d - b) / 2))
    o = shape(x0, y0, x1, y1)
    poly(grow(o, 2.0), INK)
    poly(grow(o, 1.1), GOLD_T, GOLD_B, a=0.85)
    poly(o, "0B1124", "18213D")
    fx = x0 + (x1 - x0) * frac
    f = shape(x0 + 1, y0 + 1, fx - 1, y1 - 1)
    poly(f, cols[0], cols[1])
    h = y1 - y0
    poly(shape(x0 + 4, y0 + h * 0.60, fx - 4, y1 - 2), "FFFFFF", a=0.28, ab=0.04)


def orb(cx, cy, r, level="5"):
    framed(circle(cx, cy, r), face=("33477C", "101730"), face_a=1.0, rim=3.0)
    for i in range(30, 0, -1):  # soft blue glow, low in the glass
        poly(circle(cx, cy - r * 0.34, r * 0.02 * i), "4C8DFF", a=0.012)
    text("LV", cx, cy + r * 0.42, r * 0.30, GOLD_T)
    text(level, cx, cy - r * 0.12, r * 0.92, CREAM, outline=1.6)


# ------------------------------------------------------------------ the three structures (card box about 330 x 92)
def card_banner():
    panel = [(52, -34), (300, -34), (330, 0), (300, 34), (52, 34)]
    framed(panel)
    diamond(318, 0, 4.5)
    pill_bar(88, 6, 292, 24, 1.0, HP)
    pill_bar(92, -13, 292, 1, 1.0, MP)
    pill_bar(88, -26, 292, -19, 0.605, XP)
    text("180 / 180", 190, 15, 14)
    text("70 / 70", 192, -6, 12.5)
    text("HP", 108, 15, 11.5, align="CENTER")
    text("MP", 108, -6, 10.5)
    orb(46, 0, 42)
    diamond(46, -42, 5.5)
    framed(rrect(262, -43, 306, -30, 6), rim=1.2, inner=False)
    text("60.5%", 284, -36.5, 10.5, XP[0], outline=0)


def ring_arc(cx, cy, r0, r1, frac, cols):
    n = max(int(90 * frac), 1)
    for i in range(n):
        a0 = math.pi / 2 - 2 * math.pi * frac * i / n
        a1 = math.pi / 2 - 2 * math.pi * frac * (i + 1.08) / n
        poly([(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
              (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))], cols[0])


def card_ring():
    def tab(x0, y0, x1, y1):
        return rrect(x0, y0, x1, y1, 7)
    framed(tab(60, 1, 320, 31))
    framed(tab(60, -30, 276, -2))
    pill_bar(92, 8, 310, 24, 1.0, HP)
    pill_bar(92, -23, 266, -9, 1.0, MP)
    text("180 / 180", 201, 16, 14)
    text("70 / 70", 179, -16, 12.5)
    cx, cy = 48, 0
    shadow(circle(cx, cy, 46))
    poly(circle(cx, cy, 47), INK)
    poly(circle(cx, cy, 46), GOLD_T, GOLD_B)
    poly(circle(cx, cy, 43.8), "0B1124")
    ring_arc(cx, cy, 36.5, 43.8, 0.605, XP)
    for i in range(10):  # tick every 10 %
        a = math.pi / 2 - 2 * math.pi * i / 10
        c, s = math.cos(a), math.sin(a)
        poly([(cx + 36.5 * c - 0.8 * s, cy + 36.5 * s + 0.8 * c), (cx + 36.5 * c + 0.8 * s, cy + 36.5 * s - 0.8 * c),
              (cx + 43.8 * c + 0.8 * s, cy + 43.8 * s - 0.8 * c), (cx + 43.8 * c - 0.8 * s, cy + 43.8 * s + 0.8 * c)], INK)
    orb(cx, cy, 33)
    diamond(cx, 46, 4.5)
    framed(rrect(25, -52, 71, -38, 7), rim=1.2, inner=False)
    text("60.5%", 48, -45, 10.5, XP[0], outline=0)


def card_blades():
    def blade(x0, y0, x1, y1):
        s = (y1 - y0) * 0.75
        return [(x0, y0), (x1 - s, y0), (x1, y1), (x0, y1)]
    # spine behind the bars
    framed([(40, -30), (92, -30), (112, 30), (40, 30)], inner=False)
    pill_bar(76, 7, 326, 27, 1.0, HP, blade)
    pill_bar(76, -11, 296, 2, 1.0, MP, blade)
    pill_bar(76, -25, 260, -18, 0.605, XP, blade)
    text("180 / 180", 200, 17, 14)
    text("70 / 70", 188, -4.5, 12)
    text("60.5%", 265, -22, 11, XP[0], align="LEFT")
    cx, cy = 46, 0
    for sgn in (1, -1):  # two small gold blades cradling the orb
        t = [(cx - 12, cy + sgn * 37), (cx + 12, cy + sgn * 37), (cx, cy + sgn * 59)]
        t = t if sgn > 0 else t[::-1]  # keep counter-clockwise for grow()
        poly(grow(t, 2.2), INK)
        poly(t, GOLD_T, GOLD_B)
    d = [(cx + 44, cy), (cx, cy + 44), (cx - 44, cy), (cx, cy - 44)]
    framed(d, face=("33477C", "101730"), face_a=1.0, rim=3.0)
    for i in range(30, 0, -1):
        poly(circle(cx, cy - 10, 0.72 * i), "4C8DFF", a=0.012)
    text("LV", cx, cy + 17, 11, GOLD_T)
    text("5", cx, cy - 7, 34, CREAM, outline=1.6)


# ------------------------------------------------------------------ sheet
W, H = 1200, 1180


def label(s, x, y, size=26):
    ORIGIN[:] = [0, 0, 1]
    text(s, x, y, size, CREAM, align="LEFT", outline=1.6)


ORIGIN[:] = [0, 0, 1]
poly([(0, 0), (W, 0), (W, H), (0, H)], "7C9A77", "A9C3D6")  # a mid-tone, game-like backdrop
for name, fn, y in (("1  Orb + Banner", card_banner, 1005), ("2  Ring Gauge  (EXP = ring)", card_ring, 695),
                    ("3  Open Blades", card_blades, 385)):
    label(name, 60, y + 140)
    ORIGIN[:] = [150, y, 2.7]
    fn()
label("real in-game size", 60, 205, 22)
for i, fn in enumerate((card_banner, card_ring, card_blades)):
    ORIGIN[:] = [40 + i * 390, 105, 1.0]
    fn()

cam = bpy.data.cameras.new("UI2D_cam")
cam.type, cam.ortho_scale = "ORTHO", max(W, H)
co = bpy.data.objects.new("UI2D_cam", cam)
co.location = (W / 2, H / 2, 500)
cam.clip_end = 2000
scn.collection.objects.link(co)
scn.camera = co
r = scn.render
r.engine = "BLENDER_EEVEE"
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.image_settings.file_format = "PNG"
scn.view_settings.view_transform = "Standard"
scn.eevee.taa_render_samples = 32
os.makedirs(OUT, exist_ok=True)
r.filepath = os.path.join(OUT, "card_2d_variants.png")
bpy.ops.render.render(write_still=True, scene=SCENE)
print("[UI 2D] ->", r.filepath)
