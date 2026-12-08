"""Greatsword rework: three directions drawn as flat 2D concept pictures (user 2026-12-08 "I can't picture them, draw all
three in 2D"). Blood Rage theme (crimson + black, no liquid), the sword held in TWO hands. Concept only.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_concepts_2d.py", encoding="utf-8").read())
Writes Assets/Blender/GreatswordRework2/concept_{demon,living,graveyard}.png, scenes GS2D_*.
"""
import bpy, math, os, random
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "GreatswordRework2")
os.makedirs(OUT, exist_ok=True)
rng = random.Random(7)

INK = "0d0710"
BLACK = "170a12"
DARK = "3a0b17"
BLOOD = "8e1024"
CRIM = "e0203a"
HOT = "ff7a66"
PALE = "ffe3d6"
STEEL = "8d93a8"
STEEL_L = "d5dae8"
ARMOR = "2c3049"
ARMOR_L = "4a5178"
SKIN = "f0b898"
HAIR = "d8d4dc"
_mats = {}
SC = None
LAYER = 0


def mat(color, alpha=1.0):
    key = (color, round(alpha, 2))
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new("G2D_%s_%d" % (color, int(alpha * 100)))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    rgb = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    em.inputs[0].default_value = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb] + [1]
    if alpha >= 1:
        nt.links.new(em.outputs[0], out.inputs[0])
    else:
        mix = nt.nodes.new("ShaderNodeMixShader")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        else:
            m.blend_method = "BLEND"
    _mats[key] = m
    return m


def raw(verts, faces, color, alpha=1.0):
    global LAYER
    LAYER += 1
    me = bpy.data.meshes.new("g2d")
    me.from_pydata([(x, 0, z) for x, z in verts], [], faces)
    me.materials.append(mat(color, alpha))
    o = bpy.data.objects.new("g2d", me)
    o.location.y = -LAYER * 0.02
    SC.collection.objects.link(o)
    return o


def fill(pts, color, alpha=1.0):
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in pts]])
    return raw(pts, [list(t) for t in tris], color, alpha)


def circle(c, r, color, alpha=1.0, n=28, ry=None):
    ry = r if ry is None else ry
    return fill([(c[0] + math.cos(i / n * math.tau) * r, c[1] + math.sin(i / n * math.tau) * ry) for i in range(n)], color, alpha)


def stroke(pts, width, color, alpha=1.0, taper=False, closed=False):
    """A ribbon along a polyline. taper = thin at both ends."""
    if closed:
        pts = list(pts) + [pts[0]]
    n = len(pts)
    left, right = [], []
    for i, p in enumerate(pts):
        a = Vector(pts[max(0, i - 1)])
        b = Vector(pts[min(n - 1, i + 1)])
        d = b - a
        if closed and (i == 0 or i == n - 1):
            d = Vector(pts[1]) - Vector(pts[-2])
        d = d.normalized() if d.length > 1e-6 else Vector((1, 0))
        w = width / 2
        if taper:
            w *= max(0.04, math.sin(math.pi * i / (n - 1)) ** 0.7)
        nv = Vector((-d.y, d.x)) * w
        left.append((p[0] + nv.x, p[1] + nv.y))
        right.append((p[0] - nv.x, p[1] - nv.y))
    verts = left + right
    faces = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
    return raw(verts, faces, color, alpha)


def shape(pts, color, line=0.55, lcolor=INK, glow=None, gw=2.4):
    if glow:
        for k, a in ((3.0, 0.10), (2.0, 0.18), (1.0, 0.45)):
            stroke(pts, gw * k, glow, a, closed=True)
    fill(pts, color)
    if line:
        stroke(pts, line, lcolor, closed=True)


def curve(ctrl, n=10):
    p = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = (Vector(q) for q in p[i - 1:i + 3])
        for s in range(n):
            t = s / n
            q = 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
            out.append((q.x, q.y))
    out.append(tuple(ctrl[-1]))
    return out


def limb(a, b, ra, rb, color, line=0.55, light=None, lcolor=INK):
    a, b = Vector(a), Vector(b)
    base = math.atan2((b - a).y, (b - a).x)
    pts = []
    for i in range(9):
        t = base + math.pi / 2 + i / 8 * math.pi
        pts.append((a.x + math.cos(t) * ra, a.y + math.sin(t) * ra))
    for i in range(9):
        t = base - math.pi / 2 + i / 8 * math.pi
        pts.append((b.x + math.cos(t) * rb, b.y + math.sin(t) * rb))
    shape(pts, color, line, lcolor)
    if light:
        d = (b - a).normalized()
        nv = Vector((-d.y, d.x))
        if nv.y < 0:
            nv = -nv
        stroke([tuple(a + nv * ra * 0.5), tuple(b + nv * rb * 0.5)], min(ra, rb) * 0.45, light, taper=True)


def move(pts, origin, ang, s=1.0):
    c, sn = math.cos(ang), math.sin(ang)
    return [(origin[0] + (x * c - y * sn) * s, origin[1] + (x * sn + y * c) * s) for x, y in pts]


# ------------------------------------------------------------------ the sword (local: grip at 0, blade along +x)
def greatsword(grip, ang, s=1.0, glow=None, blade=STEEL, edge=STEEL_L, core=BLOOD, ghost=False):
    m = lambda p: move(p, grip, ang, s)
    body = [(5, -2.9), (27, -3.5), (35, 0), (27, 3.5), (5, 2.9)]
    if ghost:
        shape(m(body), BLACK, 0.8 * s, CRIM, glow=glow, gw=2.6 * s)
        stroke(m([(8, 0), (30, 0)]), 1.2 * s, CRIM, taper=True)
        shape(m([(3.5, -6.5), (6.5, -5), (6.5, 5), (3.5, 6.5), (4.5, 0)]), DARK, 0.6 * s, CRIM)
        limb(m([(-7, 0)])[0], m([(4, 0)])[0], 1.1 * s, 1.1 * s, DARK)
        return
    limb(m([(-7.5, 0)])[0], m([(4, 0)])[0], 0.85 * s, 0.85 * s, "3b2a2a")
    circle(m([(-8.2, 0)])[0], 1.35 * s, BLOOD)
    shape(m(body), blade, 0.65 * s, glow=glow, gw=2.0 * s)
    fill(m([(5, 0), (35, 0), (27, 3.5), (5, 2.9)]), edge)
    fill(m([(7, -0.9), (25, -1.1), (30, 0), (25, 1.1), (7, 0.9)]), core)
    stroke(m([(8, 0), (27, 0)]), 0.5 * s, HOT, taper=True)
    shape(m([(3.2, -5.6), (6, -4.4), (6, 4.4), (3.2, 5.6), (4.4, 0)]), "5b2230", 0.6 * s)
    circle(m([(4.8, 0)])[0], 1.0 * s, CRIM)


# ------------------------------------------------------------------ the player (blocky anime, both hands on the grip)
def arm(sh, hand, bend, color, s):
    sh, hand = Vector(sh), Vector(hand)
    d = hand - sh
    nv = Vector((-d.y, d.x)).normalized()
    el = (sh + hand) / 2 + nv * bend * s
    limb(tuple(sh), tuple(el), 2.0 * s, 1.7 * s, color, light=ARMOR_L)
    limb(tuple(el), tuple(hand), 1.9 * s, 1.5 * s, color, light=ARMOR_L)
    circle(tuple(hand), 1.7 * s, SKIN)
    stroke([(hand.x + math.cos(i / 20 * math.tau) * 1.7 * s, hand.y + math.sin(i / 20 * math.tau) * 1.7 * s) for i in range(20)],
           0.45 * s, INK, closed=True)


def hero(x, z, s, hips, chest, head, feet, grip, ang, sword_s=1.0, bends=(-3.5, 4.0), sword=True, eyes=CRIM, face=1):
    P = lambda q: (x + q[0] * s, z + q[1] * s)
    hips, chest, head, grip = P(hips), P(chest), P(head), P(grip)
    lf, rf = P(feet[0]), P(feet[1])
    c, sn = math.cos(ang), math.sin(ang)
    h1 = (grip[0] + c * 1.6 * s, grip[1] + sn * 1.6 * s)          # leading hand near the guard
    h2 = (grip[0] - c * 4.2 * s, grip[1] - sn * 4.2 * s)          # second hand near the pommel
    sh_b = (chest[0] - 3.2 * s, chest[1] + 2.0 * s)
    sh_f = (chest[0] + 3.4 * s, chest[1] + 1.4 * s)
    # back leg + back arm
    for foot, side, col in ((lf, -1, "20233a"), (rf, 1, ARMOR)):
        hp = (hips[0] + side * 2.2 * s, hips[1])
        knee = ((hp[0] + foot[0]) / 2 + 2.4 * s * face, (hp[1] + foot[1]) / 2 + 0.6 * s)
        limb(hp, knee, 2.8 * s, 2.2 * s, col, light=ARMOR_L if side > 0 else None)
        limb(knee, foot, 2.4 * s, 2.0 * s, col, light=ARMOR_L if side > 0 else None)
        shape([(foot[0] - 2.2 * s, foot[1] - 2.2 * s), (foot[0] + 4.0 * s * face, foot[1] - 2.2 * s),
               (foot[0] + 3.2 * s * face, foot[1] + 0.6 * s), (foot[0] - 2.2 * s, foot[1] + 1.4 * s)], "14121c", 0.5 * s)
    # coat tail
    shape(curve([(chest[0] - 3 * s, chest[1]), (hips[0] - 9 * s, hips[1] - 1 * s), (hips[0] - 15 * s, hips[1] - 8 * s),
                 (hips[0] - 7 * s, hips[1] - 5 * s), (hips[0] - 1 * s, hips[1] - 2 * s)], 8), BLOOD, 0.55 * s)
    arm(sh_b, h2, bends[0], "20233a", s)
    # torso
    shape([(hips[0] - 3.8 * s, hips[1] - 1), (hips[0] + 3.8 * s, hips[1] - 1), (chest[0] + 5.2 * s, chest[1] + 3.2 * s),
           (chest[0] - 5.0 * s, chest[1] + 3.6 * s)], ARMOR, 0.6 * s)
    shape([(chest[0] - 1.2 * s, chest[1] + 3.3 * s), (chest[0] + 4.9 * s, chest[1] + 3.0 * s), (chest[0] + 2.6 * s, chest[1] - 1.6 * s)],
          ARMOR_L, 0.35 * s)
    stroke([(hips[0] - 3.8 * s, hips[1]), (hips[0] + 3.8 * s, hips[1])], 1.6 * s, BLOOD)
    # head
    circle(head, 4.4 * s, SKIN)
    stroke([(head[0] + math.cos(i / 24 * math.tau) * 4.4 * s, head[1] + math.sin(i / 24 * math.tau) * 4.4 * s) for i in range(24)],
           0.55 * s, INK, closed=True)
    hx, hz = head
    shape([(hx - 4.8 * s, hz - 1.5 * s), (hx - 8.5 * s, hz + 0.5 * s), (hx - 5.6 * s, hz + 1.6 * s), (hx - 7.6 * s, hz + 5.2 * s),
           (hx - 2.6 * s, hz + 4.4 * s), (hx - 1.4 * s, hz + 7.6 * s), (hx + 1.6 * s, hz + 4.8 * s), (hx + 5.8 * s, hz + 5.4 * s),
           (hx + 4.6 * s, hz + 1.4 * s), (hx + 2.4 * s, hz + 2.4 * s), (hx + 0.4 * s, hz + 0.8 * s), (hx - 1.6 * s, hz + 2.2 * s),
           (hx - 3.2 * s, hz - 2.4 * s)], HAIR, 0.5 * s)
    stroke([(hx + 1.4 * s * face, hz - 0.2 * s), (hx + 3.8 * s * face, hz + 0.3 * s)], 0.9 * s, eyes)
    # sword, then the front arm over it
    if sword:
        greatsword(grip, ang, s * sword_s, glow=CRIM)
    arm(sh_f, h1, bends[1], ARMOR, s)
    shape([(sh_f[0] - 3 * s, sh_f[1] + 1 * s), (sh_f[0] + 1 * s, sh_f[1] + 4 * s), (sh_f[0] + 3.4 * s, sh_f[1] + 0.4 * s),
           (sh_f[0], sh_f[1] - 1.8 * s)], BLOOD, 0.5 * s)
    circle((h2[0], h2[1]), 1.35 * s, SKIN)


def dummy(x, z, s=1.0):
    limb((x, z), (x, z + 13 * s), 1.0 * s, 1.0 * s, "4d3320")
    limb((x - 6 * s, z + 12 * s), (x + 6 * s, z + 12 * s), 0.9 * s, 0.9 * s, "4d3320")
    shape([(x - 4 * s, z + 5 * s), (x + 4 * s, z + 5 * s), (x + 4.6 * s, z + 14 * s), (x - 4.6 * s, z + 14 * s)], "a57f45", 0.6 * s)
    circle((x, z + 18 * s), 3.6 * s, "c29a58")
    stroke([(x - 4 * s, z + 8 * s), (x + 4 * s, z + 8 * s)], 0.9 * s, "6d4f2a")


def spikes(cx, z, spread, n, height, lean=0.0):
    for i in range(n):
        u = (i + 0.5) / n * 2 - 1
        x = cx + u * spread + rng.uniform(-1.5, 1.5)
        h = height * (1 - 0.45 * abs(u)) * rng.uniform(0.65, 1.15)
        w = h * 0.16 + 0.8
        tip = (x + u * h * 0.35 + lean, z + h)
        shape([(x - w, z), tip, (x + w, z)], BLACK, 0.45, CRIM)
        fill([(x - w * 0.35, z), (tip[0] - u * 0.3, z + h * 0.62), (x + w * 0.3, z)], BLOOD)


def cracks(cx, z, length, n=11):
    for i in range(n):
        d = -1 if i % 2 else 1
        pts = [(cx, z - 0.5)]
        x, y = cx, z - 0.5
        for k in range(5):
            x += d * length / 5 * rng.uniform(0.6, 1.1)
            y += rng.uniform(-1.9, 1.1) - (i // 2) * 0.12
            pts.append((x, y))
        stroke(pts, 1.5, CRIM, taper=True)
        stroke(pts, 0.45, HOT, taper=True)


def embers(n, x0, x1, z0, z1):
    for i in range(n):
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        r = rng.uniform(0.2, 0.75)
        fill([(x, z - r * 2.4), (x + r * 0.7, z), (x, z + r * 2.4), (x - r * 0.7, z)], rng.choice((CRIM, HOT, BLOOD)), 0.85)


def slash(ctrl, width):
    pts = curve(ctrl, 14)
    stroke(pts, width * 2.3, CRIM, 0.16, taper=True)
    stroke(pts, width * 1.6, BLACK, 0.92, taper=True)
    stroke(pts, width, BLOOD, taper=True)
    stroke(pts, width * 0.52, CRIM, taper=True)
    stroke(pts, width * 0.16, PALE, taper=True)


# ------------------------------------------------------------------ canvas
def canvas(name):
    global SC, LAYER
    old = bpy.data.scenes.get(name)
    if old:
        for o in list(old.collection.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        SC = old
    else:
        SC = bpy.data.scenes.new(name)
    LAYER = 0
    cam = bpy.data.cameras.new(name + "_cam")
    cam.type = "ORTHO"
    cam.ortho_scale = 160
    ob = bpy.data.objects.new(name + "_cam", cam)
    ob.location = (80, -600, 56)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    SC.collection.objects.link(ob)
    SC.camera = ob
    r = SC.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 1120, 100
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            r.engine = engine
            break
        except TypeError:
            pass
    SC.view_settings.view_transform = "Standard"
    # dusky sky, lighter near the horizon so the black shapes read
    top, mid = (30, 24, 44), (112, 78, 96)
    for i in range(46):
        u = min(1.0, i / 39)
        col = "%02x%02x%02x" % tuple(int(mid[k] + (top[k] - mid[k]) * u ** 0.8) for k in range(3))
        z = 20 + i * 2.0
        fill([(0, z), (160, z), (160, z + 2.1), (0, z + 2.1)], col)
    fill([(0, 0), (160, 0), (160, 20.2), (0, 20.2)], "2a2230")
    for i in range(9):
        z = 20 - i * 2.2
        stroke([(0, z), (160, z)], 0.3, "3d3044")


def label(text, x, z, size, color):
    global LAYER
    LAYER += 1
    cu = bpy.data.curves.new("g2d_text", "FONT")
    cu.body = text
    cu.size = size
    cu.align_x = "LEFT"
    font = r"C:\Windows\Fonts\tahomabd.ttf"
    if os.path.exists(font):
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new("g2d_text", cu)
    o.location = (x, -62, z)
    o.rotation_euler = (math.pi / 2, 0, 0)
    cu.materials.append(mat(color))
    SC.collection.objects.link(o)


def title(name, sub):
    for o in [fill([(-2, 100), (162, 100), (162, 113), (-2, 113)], "0f0a14")]:
        o.location.y = -60
    stroke([(0, 100), (160, 100)], 0.5, CRIM).location.y = -61
    label(name, 4, 105.2, 4.8, PALE)
    label(sub, 4, 101.7, 2.7, "e9a6ad")


def render(name, file):
    SC.render.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True, scene=SC.name)


# ================================================================== 1. rage demon
def demon():
    canvas("GS2D_Demon")
    cx = 54
    for r, a in ((46, 0.06), (36, 0.09), (27, 0.12)):
        circle((cx, 52), r, CRIM, a, 48, r * 0.9)
    # body rising out of the player's back
    body = curve([(cx - 4, 20), (cx - 14, 34), (cx - 24, 46), (cx - 31, 62), (cx - 20, 67), (cx - 8, 64), (cx, 68),
                  (cx + 10, 63), (cx + 24, 66), (cx + 31, 58), (cx + 21, 46), (cx + 12, 32), (cx + 6, 20)], 6)
    shape(body, BLACK, 1.0, CRIM, glow=CRIM)
    for a, b, c in (((-18, 58), (-8, 50), (-3, 38)), ((20, 57), (10, 49), (5, 36)), ((-1, 55), (0, 44), (1, 30))):
        stroke(curve([(cx + a[0], a[1]), (cx + b[0], b[1]), (cx + c[0], c[1])]), 1.4, CRIM, taper=True)
    # shoulder spikes
    for x, z, tx, tz in ((-30, 62, -40, 76), (-23, 66, -27, 79), (24, 66, 29, 79), (30, 59, 41, 71)):
        shape([(cx + x - 3, z - 2), (cx + tx, tz), (cx + x + 3, z + 1)], DARK, 0.6, CRIM)
    # head + horns
    for d in (-1, 1):
        horn = curve([(cx + d * 5, 75), (cx + d * 15, 78), (cx + d * 19, 85), (cx + d * 16, 87.5)], 8)
        stroke(horn, 5.0, CRIM, taper=True)
        stroke(horn, 3.4, BLACK, taper=True)
    shape([(cx - 9, 76), (cx, 80), (cx + 9, 76), (cx + 7.5, 67), (cx + 3, 61), (cx, 63), (cx - 3, 61), (cx - 7.5, 67)], DARK, 0.9, CRIM)
    for d in (-1, 1):
        shape([(cx + d * 1.4, 70.5), (cx + d * 6.6, 73.5), (cx + d * 5.0, 69.2)], HOT, 0.3, PALE, glow=CRIM, gw=1.2)
    shape([(cx - 5, 66.5), (cx - 3, 64), (cx - 1.5, 66), (cx, 63.6), (cx + 1.5, 66), (cx + 3, 64), (cx + 5, 66.5), (cx, 67.6)], PALE, 0.4)
    # arms + the colossal shadow blade coming down
    for a, b, ra, rb in (((cx - 25, 60), (cx - 26, 78), 5.8, 4.4), ((cx - 26, 78), (cx + 7, 83), 4.8, 3.6),
                         ((cx + 23, 60), (cx + 36, 74), 6.0, 4.4), ((cx + 36, 74), (cx + 20, 80), 4.6, 3.8)):
        limb(a, b, ra, rb, DARK, 0.8, lcolor=CRIM)
        stroke([(a[0] * 0.8 + b[0] * 0.2, a[1] * 0.8 + b[1] * 0.2), (a[0] * 0.2 + b[0] * 0.8, a[1] * 0.2 + b[1] * 0.8)], 1.2, BLOOD, taper=True)
    grip = (cx + 16, 80.5)
    slash([(40, 82), (84, 92), (122, 72), (126, 40), (112, 21)], 8.5)
    greatsword(grip, math.radians(-33), 2.35, glow=CRIM, ghost=True)
    circle((grip[0] + 1.5, grip[1] - 1), 4.4, BLACK)
    circle((grip[0] - 6, grip[1] + 2), 3.8, BLACK)
    for k in range(4):
        stroke([(grip[0] - 2 + k * 2, grip[1] - 3), (grip[0] + k * 2, grip[1] + 2.5)], 0.6, CRIM, taper=True)
    dummy(126, 20, 1.05)
    cracks(112, 19, 34)
    spikes(116, 19, 18, 9, 16)
    # the player, two hands, same cut as the demon
    hero(54, 20, 1.12, (-1, 13), (2, 22), (3.5, 31), ((-11, 2), (10, 2)), (13, 23), math.radians(-22), 0.95, bends=(-4.5, 4.5))
    slash([(70, 52), (84, 47), (93, 37), (94, 27)], 3.4)
    embers(70, 8, 150, 20, 82)
    title("1. อสูรคลั่ง", "ร่างอสูรโผล่จากหลังเรา ฟันตามเราด้วยดาบเงาเล่มมหึมา")
    render("GS2D_Demon", "concept_demon.png")


# ================================================================== 2. living blade
def living():
    canvas("GS2D_Living")
    for r, a in ((40, 0.05), (28, 0.08)):
        circle((102, 46), r * 1.2, CRIM, a, 48, r)
    grip = (50, 45)
    ang = math.radians(4)
    m = lambda p: move(p, grip, ang)
    # the blade splits into two jaws
    up = curve([(10, 4), (28, 14), (48, 22), (68, 19), (84, 6), (72, 9), (50, 11), (30, 6), (14, 1.5)], 8)
    low = curve([(10, -4), (28, -12), (48, -19), (68, -17), (82, -5), (70, -8), (50, -9), (30, -5), (14, -1.5)], 8)
    shape(curve([m([(12, 0)])[0], m([(40, 9)])[0], m([(72, 6)])[0], m([(80, 0)])[0], m([(70, -7)])[0], m([(40, -8)])[0],
                 m([(12, 0)])[0]], 8), DARK, 0)
    for k, a in ((0, 0.5), (1, 0.3)):
        stroke(m([(14, 0), (34, 3 - k * 6), (56, -1), (76, 1 - k * 3)]), 3.4 - k, CRIM, a, taper=True)
    dummy(113, 33, 1.05)
    for jaw, sign, line in ((up, -1, [(22, 8.5), (30, 6.5), (38, 8), (46, 10.5), (54, 10.8), (62, 10), (70, 8.8), (77, 7.5)]),
                            (low, 1, [(24, -5), (32, -5.5), (40, -7.5), (48, -9), (56, -8.8), (64, -8.2), (72, -7), (78, -5.5)])):
        shape(m(jaw), BLACK, 1.0, CRIM, glow=CRIM, gw=2.2)
        for i, (x, y) in enumerate(line):
            h = 5.8 if i % 2 else 3.8
            shape(m([(x - 2.0, y + sign * -0.6), (x + 1.0, y + sign * h), (x + 2.2, y + sign * -0.4)]), PALE, 0.4)
        stroke(m([(x, y - sign * 4.2) for x, y in line[1:-1]]), 1.5, STEEL, taper=True)
        for x, y in line[1:-1:2]:
            tip = (x - 5, y - sign * 13)
            shape(m([(x - 3, y - sign * 5), tip, (x + 2, y - sign * 6)]), DARK, 0.5, CRIM)
    # guard becomes a head with one eye
    shape(m([(0, -9), (9, -11), (18, -5), (19, 0), (18, 5), (9, 11), (0, 9), (4, 0)]), BLACK, 0.9, CRIM, glow=CRIM)
    eye = m([(11, 0.5)])[0]
    circle(eye, 5.0, HOT, ry=3.6)
    circle(eye, 1.6, INK, ry=3.3)
    circle((eye[0] - 1.8, eye[1] + 1.4), 0.8, PALE)
    stroke(m([(5, 5.5), (11, 6.6), (17, 3.8)]), 1.4, DARK, taper=True)
    # cords binding the blade to the arms
    for ctrl in ([(48, 45), (40, 54), (31, 48), (27, 40)], [(46, 43), (39, 33), (30, 36), (24, 44)], [(52, 40), (44, 28), (34, 28), (31, 20)]):
        stroke(curve(ctrl, 12), 2.2, BLACK, taper=True)
        stroke(curve(ctrl, 12), 0.8, CRIM, taper=True)
    hero(28, 20, 1.18, (0, 13), (4, 21.5), (6.5, 30), ((-13, 2), (9, 2)), (19, 21.5), ang, sword=False, bends=(-5.0, 5.0))
    limb(m([(-9, 0)])[0], m([(3, 0)])[0], 1.2, 1.2, "3b2a2a")
    for q in ((1, 0), (-5.5, 0)):
        c = m([q])[0]
        circle(c, 2.1, SKIN)
        stroke([(c[0] + math.cos(i / 20 * math.tau) * 2.1, c[1] + math.sin(i / 20 * math.tau) * 2.1) for i in range(20)], 0.5, INK, closed=True)
    # bite sparks
    for a in range(10):
        t = a / 10 * math.tau
        d = (math.cos(t), math.sin(t))
        stroke([(115 + d[0] * 11, 36 + d[1] * 9), (115 + d[0] * 24, 36 + d[1] * 19)], 1.6, HOT if a % 2 else CRIM, taper=True)
    cracks(113, 19, 24, 7)
    embers(60, 40, 156, 20, 80)
    title("2. ดาบมีชีวิต", "ใบดาบแยกเป็นปาก มีเขี้ยวและดวงตา ท่าปิดขยายใหญ่แล้วงับเป้า")
    render("GS2D_Living", "concept_living.png")


# ================================================================== 3. blade graveyard
def planted(x, z, s, ang, deep=9.0, glow=False):
    """A black-crimson sword stuck in the ground (or falling), point down."""
    a = ang - math.pi / 2
    grip = (x - math.cos(a) * (35 - deep) * s, z - math.sin(a) * (35 - deep) * s)
    greatsword(grip, a, s, glow=CRIM if glow else None, blade=BLACK, edge=DARK, core=CRIM)
    stroke(move([(6, 2.9), (27, 3.5), (35, 0), (27, -3.5), (6, -2.9)], grip, a, s), 0.45 * s + 0.15, CRIM)


def graveyard():
    canvas("GS2D_Graveyard")
    for r, a in ((50, 0.05), (34, 0.08)):
        circle((84, 78), r * 1.3, CRIM, a, 48, r * 0.35)
        stroke([(84 + math.cos(i / 48 * math.tau) * r * 1.2, 80 + math.sin(i / 48 * math.tau) * r * 0.2) for i in range(48)],
               1.2, CRIM, 0.7, closed=True)
    # far ring of planted swords
    for x, z, s, a in ((16, 24, 0.62, -0.12), (36, 26, 0.55, 0.10), (62, 27, 0.5, -0.06), (106, 27, 0.5, 0.08), (130, 26, 0.58, -0.14),
                       (150, 24, 0.66, 0.12)):
        planted(x, z, s, a, 7)
    # falling from the sky
    for x, z, s, a in ((104, 62, 1.45, 0.10), (136, 55, 1.05, 0.16), (30, 66, 0.9, -0.08), (66, 72, 0.6, -0.02)):
        for k in (-3.2, 0, 3.2):
            stroke([(x + k - math.sin(a) * 4, z + 10 * s), (x + k - math.sin(a) * 22, z + 36 * s)], 1.3, CRIM, 0.55, taper=True)
        planted(x, z, s, a, 0, True)
    dummy(106, 20, 1.05)
    planted(122, 19, 1.0, 0.22, 8, True)
    planted(92, 19, 0.8, -0.2, 8, True)
    cracks(60, 19, 62, 13)
    spikes(106, 19, 20, 11, 19)
    spikes(26, 19, 14, 7, 10)
    # the player drives the sword into the ground with both hands: the whole field answers
    hero(54, 20, 1.15, (-3, 10.5), (-0.5, 19), (1.5, 28), ((-14, 2), (10, 2)), (16, 28), math.radians(-90), 0.82, bends=(-6.0, 6.0))
    for r in (13, 24):
        stroke([(72 + math.cos(i / 40 * math.tau) * r, 20 + math.sin(i / 40 * math.tau) * r * 0.2) for i in range(40)], 1.1, CRIM, closed=True)
    planted(146, 17, 1.35, 0.18, 9, True)
    planted(10, 16, 1.2, -0.2, 9, True)
    embers(75, 4, 156, 19, 84)
    title("3. สุสานดาบ", "ปักดาบลงพื้น ดาบยักษ์ร่วงจากฟ้าและแทงขึ้นมา ปักค้างเต็มสนาม")
    render("GS2D_Graveyard", "concept_graveyard.png")


for fn in (demon, living, graveyard):
    fn()
print("[GS 2D] saved to", OUT)
