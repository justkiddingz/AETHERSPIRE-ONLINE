"""Soul Grimoire - IN-BATTLE LOOK preview (user 2026-12-07 picked A3 + B2 shapes but not the solid toy look: show the real skill).
Clip 1 = Shadow Swap (A3 blade dancer: form from smoke -> cut, cut -> rise -> cross finisher -> burst to smoke).
Clip 2 = Giant's Fist (B2 horned: pool opens -> rises -> left smash, right smash -> two-hand slam -> sinks).
The look is only what Roblox can do: near-black see-through body + glowing rim (ForceField shell), smoke / flame wisps (particles),
neon eyes and blades, trails / crescent meshes, ground circle. Frame-posed from Python (no keyframes).
Use: exec(this) once, then render_range(first, last). Frames -> GS_FRAMES folder; bloom + mp4 are made outside Blender.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
V = Vector
src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "grim_shadow_concepts.py"), encoding="utf-8").read()
src, stage = src.split("# ---------------------------------------------------------------- stage")
src = src.replace('"GrimShadows"', '"GrimSkillFX"') + stage[stage.index("def player(root):"):stage.index("def text(")]
exec(src)  # SC, lin, mat, add, empty, limb, blob, blade, claws, eyes + the hunter / giant builders
SC = SC  # noqa
FRAMES = os.path.join(REPO, "Assets", "Blender", "GrimShadows", "frames")
os.makedirs(FRAMES, exist_ok=True)


# ---------------------------------------------------------------- materials
def new_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m


def node(t, kind, **inputs):
    n = t.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def math_(t, op, a, b=None):
    n = t.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            t.links.new(x, n.inputs[i])
    return n.outputs[0]


def fx_mat(name, core, rim, core_a, rim_a, strength=1.0, rim_strength=3.0, smoke=0.0, fade_z=None):
    """emission over transparency: dark see-through core, bright rim, optional noise holes and a dissolving bottom.
    Per-object opacity = custom property 'fx'."""
    m = new_mat(name)
    t = m.node_tree
    out = t.nodes.new("ShaderNodeOutputMaterial")
    lw = node(t, "ShaderNodeLayerWeight", Blend=0.35)
    edge = math_(t, "POWER", lw.outputs["Facing"], 4.0)
    col = t.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs[6].default_value = tuple(c * strength for c in lin(core)[:3]) + (1,)
    col.inputs[7].default_value = tuple(c * rim_strength for c in lin(rim)[:3]) + (1,)
    t.links.new(edge, col.inputs[0])
    em = node(t, "ShaderNodeEmission", Strength=1.0)
    t.links.new(col.outputs[2], em.inputs["Color"])
    alpha = math_(t, "ADD", core_a, math_(t, "MULTIPLY", edge, rim_a - core_a))
    geo = t.nodes.new("ShaderNodeNewGeometry")
    if smoke:
        mp = t.nodes.new("ShaderNodeMapping")
        mp.name = "scroll"
        mp.inputs["Scale"].default_value = (2.2, 2.2, 1.0)
        t.links.new(geo.outputs["Position"], mp.inputs["Vector"])
        nz = node(t, "ShaderNodeTexNoise", Scale=1.6, Detail=2.0)
        t.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        hole = math_(t, "MULTIPLY", math_(t, "SUBTRACT", nz.outputs["Fac"], 0.40), 6.0)
        hole.node.use_clamp = True
        alpha = math_(t, "MULTIPLY", alpha, math_(t, "ADD", 1.0 - smoke, math_(t, "MULTIPLY", hole, smoke)))
    if fade_z:
        sep = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(geo.outputs["Position"], sep.inputs[0])
        h = math_(t, "DIVIDE", math_(t, "SUBTRACT", sep.outputs["Z"], fade_z[0]), fade_z[1] - fade_z[0])
        h.node.use_clamp = True
        alpha = math_(t, "MULTIPLY", alpha, h)
    at = t.nodes.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "OBJECT", "fx"
    alpha = math_(t, "MULTIPLY", alpha, at.outputs["Fac"])
    tr = t.nodes.new("ShaderNodeBsdfTransparent")
    mx = t.nodes.new("ShaderNodeMixShader")
    t.links.new(alpha, mx.inputs["Fac"])
    t.links.new(tr.outputs[0], mx.inputs[1])
    t.links.new(em.outputs[0], mx.inputs[2])
    t.links.new(mx.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "DITHERED"
    return m


H_BODY = fx_mat("fxHBody", "05010D", "A94DFF", 0.96, 1.0, 1.0, 3.0, 0.15, (0.15, 1.35))
H_DARK = fx_mat("fxHDark", "020006", "6A24C8", 0.98, 1.0, 1.0, 1.8, 0.0, (0.15, 1.35))
H_VEIL = fx_mat("fxHVeil", "0C0320", "B45CFF", 0.7, 0.9, 1.0, 2.2, 0.7, (0.15, 1.6))
G_BODY = fx_mat("fxGBody", "05010D", "9B3DFF", 0.97, 1.0, 1.0, 3.0, 0.12, (0.0, 1.4))
G_DARK = fx_mat("fxGDark", "020006", "5C1DB8", 0.98, 1.0, 1.0, 1.8, 0.0, (0.0, 1.4))
G_VEIL = fx_mat("fxGVeil", "0C0320", "A84CF0", 0.7, 0.9, 1.0, 2.2, 0.7, (0.0, 1.8))
NEON = fx_mat("fxNeon", "B45CFF", "F0D0FF", 1.0, 1.0, 3.0, 4.0)
WHITE = fx_mat("fxWhite", "F6E8FF", "FFFFFF", 1.0, 1.0, 5.0, 5.0)
SLASH = fx_mat("fxSlash", "9A3BFF", "E2B8FF", 0.75, 1.0, 3.0, 4.0)
SMOKE = fx_mat("fxSmoke", "07010F", "4E1C96", 0.75, 0.15, 1.0, 1.2, 0.8)
FLAME = fx_mat("fxFlame", "4A17A0", "C98BFF", 0.45, 0.1, 1.2, 2.0, 0.75)


def tag(o, value=1.0):
    o["fx"] = float(value)
    return o


def tree(o):
    yield o
    for c in o.children:
        yield from tree(c)


def set_fx(root, value):
    for o in tree(root):
        if o.type == "MESH":
            o["fx"] = float(value * o.get("base", 1.0))
            o.hide_render = value <= 0.01


# ---------------------------------------------------------------- shadows (concept shapes, battle materials)
def build_shadow(fn, body, dark, veil, name):
    g = globals()
    g.update(DARK=body, DEEP=veil, MID=dark, EDGE=veil, GLOW=NEON, HOT=WHITE, CLAW=NEON, BONE=dark, POOL=veil)
    pool_fn = g["pool"]
    g["pool"] = lambda *a, **k: None  # the battle pool is its own object
    root = empty(name)
    fn(root)
    g["pool"] = pool_fn
    for o in tree(root):
        if o.type == "MESH":
            o["fx"] = 1.0
            o.visible_shadow = False
    return root


def child(root, prefix):
    return next(c for c in root.children if c.name.split(".")[0] == prefix)


def tongue(parent, material, base, height, radius, bend, seed):
    rng = random.Random(seed)
    b = V(base)
    pts = [(0, 0, 0), (bend * 0.5 + rng.uniform(-0.05, 0.05), 0, height * 0.4), (-bend * 0.3, 0, height * 0.72), (bend, 0, height)]
    o = limb(parent, pts, [radius * 0.55, radius, radius * 0.45, 0], material, 5, rng.random())
    o.location = b
    o["fx"], o["h"], o["phase"] = 1.0, height, rng.random()
    o["bx"], o["by"], o["bz"] = b.x, b.y, b.z
    o.visible_shadow = False
    return o


hunter = build_shadow(hunter_dancer, H_BODY, H_DARK, H_VEIL, "hunterfx")
giant = build_shadow(giant_horned, G_BODY, G_DARK, G_VEIL, "giantfx")
rng = random.Random(4)
H_FLAMES = [tongue(hunter, FLAME if i % 3 == 0 else SMOKE, (rng.uniform(-0.45, 0.45), rng.uniform(0.0, 0.4), rng.uniform(0.2, 1.9)),
                   rng.uniform(0.5, 1.1), rng.uniform(0.1, 0.2), rng.uniform(-0.3, 0.3), i) for i in range(34)]
G_FLAMES = [tongue(giant, FLAME if i % 3 == 0 else SMOKE, (rng.uniform(-1.4, 1.4), rng.uniform(0.1, 0.8), rng.uniform(0.0, 3.0)),
                   rng.uniform(0.9, 1.9), rng.uniform(0.18, 0.38), rng.uniform(-0.45, 0.45), 100 + i) for i in range(52)]


# ---------------------------------------------------------------- effects
def crescent(name, radius, width, sweep, material):
    bm = bmesh.new()
    n = 24
    rows = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(-sweep / 2 + sweep * t)
        w = width * math.sin(math.pi * min(0.98, max(0.02, t ** 0.7)))
        rows.append((bm.verts.new((math.cos(a) * radius, 0, math.sin(a) * radius)),
                     bm.verts.new((math.cos(a) * (radius - w), 0, math.sin(a) * (radius - w)))))
    for a, b in zip(rows, rows[1:]):
        bm.faces.new([a[0], b[0], b[1], a[1]])
    o = add(name, bm, material, None)
    tag(o, 0)
    o.visible_shadow = False
    return o


def ring(radius, width, material, n=48, z=0.04):
    bm = bmesh.new()
    inner = [bm.verts.new((math.cos(i / n * math.tau) * (radius - width), math.sin(i / n * math.tau) * (radius - width), z)) for i in range(n)]
    outer = [bm.verts.new((math.cos(i / n * math.tau) * radius, math.sin(i / n * math.tau) * radius, z)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([inner[i], outer[i], outer[j], inner[j]])
    o = add("ring", bm, material, None)
    tag(o, 0)
    o.visible_shadow = False
    return o


def rune_circle(radius, loc):
    root = empty("circle", None, loc)
    for r, w in ((radius, 0.09), (radius * 0.86, 0.035), (radius * 0.45, 0.05)):
        o = ring(r, w, NEON)
        o.parent = root
    for i in range(14):
        a = i / 14 * math.tau
        p = V((math.cos(a) * radius * 0.72, math.sin(a) * radius * 0.72, 0.045))
        o = limb(root, [p + V((-0.07, -0.07, 0)), p + V((0.02, 0.09, 0)), p + V((0.1, -0.05, 0))], [0.022, 0.022, 0.0], NEON, 3)
        tag(o, 0)
    for i in range(6):
        a, b = i / 6 * math.tau, (i + 2) / 6 * math.tau
        o = limb(root, [(math.cos(a) * radius * 0.86, math.sin(a) * radius * 0.86, 0.04),
                        (math.cos(b) * radius * 0.86, math.sin(b) * radius * 0.86, 0.04)], [0.025, 0.025], NEON, 3)
        tag(o, 0)
    return root


def ground_pool(radius, loc):
    r = random.Random(8)
    bm = bmesh.new()
    vs = [bm.verts.new((math.cos(i / 40 * math.tau) * radius * (r.uniform(0.72, 0.9) if i % 2 else r.uniform(0.95, 1.2)),
                        math.sin(i / 40 * math.tau) * radius * (r.uniform(0.72, 0.9) if i % 2 else r.uniform(0.95, 1.2)), 0.025))
          for i in range(40)]
    bm.faces.new(vs)
    o = add("bpool", bm, G_DARK, None, loc)
    o.data.materials[0] = fx_mat("fxPool", "06020F", "30105C", 0.85, 0.6, 1.0, 1.0, 0.35)
    tag(o, 0)
    return o


def shards(n, material, seed):
    r = random.Random(seed)
    out = []
    for i in range(n):
        o = limb(None, [(-0.16, 0, 0), (0, 0, 0), (0.22, 0, 0)], [0, 0.035, 0], material, 4)
        tag(o, 0)
        d = V((r.uniform(-1, 1), r.uniform(-0.8, 0.5), r.uniform(-0.3, 1))).normalized()
        o["dx"], o["dy"], o["dz"], o["sp"] = d.x, d.y, d.z, r.uniform(0.6, 1.5)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = d.to_track_quat("X", "Z")
        out.append(o)
    return out


def burst(parts, centre, age, life, reach, gravity=1.5, scale=1.0):
    for o in parts:
        if age < 0 or age > life:
            o.hide_render = True
            continue
        k = age / life
        d = V((o["dx"], o["dy"], o["dz"]))
        o.hide_render = False
        o.location = V(centre) + d * (reach * o["sp"] * (1 - (1 - k) ** 2)) + V((0, 0, -gravity * k * k))
        o.scale = (scale * (1.2 - k),) * 3
        o["fx"] = 1.0 - k * k


def dummy(loc):
    root = empty("dummy", None, loc)
    wood = mat("wood", "7A5636", 0.8)
    straw = mat("straw", "C9A94E", 0.9)
    limb(root, [(0, 0, 0), (0, 0, 0.8)], [0.12, 0.12], wood, 6)
    limb(root, [(0, 0, 0.7), (0, 0, 1.0), (0, 0, 1.45), (0, 0, 1.6)], [0.25, 0.42, 0.36, 0.15], straw, 9)
    limb(root, [(-0.7, 0, 1.3), (0.7, 0, 1.3)], [0.1, 0.1], wood, 5)
    blob(root, (0, 0, 1.88), (0.27, 0.27, 0.29), straw, 1, 0.05, 2)
    return root


def book(loc):
    root = empty("book", None, loc)
    cover = mat("cover", "3B1A66", 0.4, "5A2A99", 0.4)
    for s in (-1, 1):
        for w, th, m, z in ((0.36, 0.035, cover, 0.0), (0.32, 0.045, WHITE, 0.035)):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1)
            for v in bm.verts:
                v.co = V((v.co.x * w + s * w / 2, v.co.y * 0.46 * w / 0.36, v.co.z * th + z))
            o = add("page", bm, m, root)
            o.rotation_euler = (0, math.radians(-s * 24), 0)
            tag(o, 0.8 if m == WHITE else 1.0)
    return root


# ---------------------------------------------------------------- stage
CX = -4.2
caster = empty("caster", None, (CX, 0, 0))
player(caster)
caster.rotation_euler = (0, 0, math.radians(90))
for o in tree(caster):
    o.visible_shadow = True
spell_book = book((CX + 0.75, -0.55, 1.55))
spell_book.rotation_euler = (math.radians(35), 0, math.radians(-20))
caster_circle = rune_circle(1.15, (CX, 0, 0))

d1 = dummy((0.5, 0.0, 0))
d2 = dummy((2.3, -1.5, 0))
d3 = dummy((2.6, 1.7, 0))

floor_m = mat("floor", "4A4663", 0.95)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60)
add("floor", bm, floor_m, None)
rg = random.Random(12)
for i in range(70):
    x, y = rg.uniform(-14, 14), rg.uniform(-4, 14)
    if -6 < x < 5 and -3 < y < 3:
        continue
    blob(None, (x, y, 0.0), (rg.uniform(0.1, 0.5),) * 3, mat("rock", "35314C", 0.9), 1, 0.3, i)

target_circle = rune_circle(1.5, (0.5, 0, 0))
big_circle = rune_circle(4.4, (1.4, 0, 0))
pool_o = ground_pool(3.1, (3.3, 0.9, 0))
h_glow = ring(0.9, 0.9, fx_mat("fxHg", "7A2BE0", "7A2BE0", 0.35, 0.0, 2.0, 2.0, 0.6))

S1 = crescent("s1", 1.45, 0.42, 150, SLASH)
S2 = crescent("s2", 1.45, 0.42, 150, SLASH)
X1 = crescent("x1", 2.1, 0.6, 165, SLASH)
X2 = crescent("x2", 2.1, 0.6, 165, SLASH)
X1c = crescent("x1c", 2.05, 0.16, 150, WHITE)
X2c = crescent("x2c", 2.05, 0.16, 150, WHITE)
flash = blob(None, (0, 0, 0), (1, 1, 1), WHITE, 2, 0.35, 5)
tag(flash, 0)
SP1, SP2, SP3 = shards(14, NEON, 1), shards(14, NEON, 2), shards(36, NEON, 3)
SMK = shards(30, SMOKE, 9)
shock1, shock2, shock3 = ring(1.0, 0.18, NEON), ring(1.0, 0.1, WHITE), ring(1.0, 0.45, SLASH)
DEBRIS = []
for i in range(34):
    o = blob(None, (0, 0, 0), (0.14, 0.14, 0.18), mat("debris", "57517A", 0.9), 1, 0.4, i)
    a = rg.uniform(0, math.tau)
    o["a"], o["r"], o["u"] = a, rg.uniform(0.8, 3.6), rg.uniform(1.0, 3.2)
    o.hide_render = True
    DEBRIS.append(o)
CRACKS = []
for i in range(11):
    a = i / 11 * math.tau + rg.uniform(-0.2, 0.2)
    pts = [(0, 0, 0.035)]
    for k in range(1, 6):
        r = k * rg.uniform(0.65, 0.85)
        aa = a + rg.uniform(-0.2, 0.2)
        pts.append((math.cos(aa) * r, math.sin(aa) * r, 0.035))
    o = limb(None, pts, [0.09, 0.075, 0.06, 0.045, 0.025, 0], NEON, 4)
    tag(o, 0)
    CRACKS.append(o)
SPIKES = []
for i in range(16):
    a = i / 16 * math.tau
    r = rg.uniform(2.6, 3.6)
    o = limb(None, [(0, 0, 0), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.7), (math.cos(a) * 0.45, math.sin(a) * 0.45, 1.35)],
             [0.2, 0.1, 0], H_DARK, 4)
    o.location = (1.4 + math.cos(a) * r, math.sin(a) * r, 0)
    tag(o, 0)
    SPIKES.append(o)

# ---------------------------------------------------------------- lights / camera / render
world = bpy.data.worlds.get("GrimFXWorld") or bpy.data.worlds.new("GrimFXWorld")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = lin("4E4A72")
bg.inputs["Strength"].default_value = 0.85
SC.world = world


def sun(name, color, power, rx, rz):
    l = bpy.data.lights.new(name, "SUN")
    l.color, l.energy = lin(color)[:3], power
    o = bpy.data.objects.new(name, l)
    SC.collection.objects.link(o)
    o.rotation_euler = (math.radians(rx), 0, math.radians(rz))


sun("key", "E8E2FF", 2.2, 48, -35)
sun("rim", "9C6BFF", 2.5, -55, 25)


def point(name, color):
    l = bpy.data.lights.new(name, "POINT")
    l.color, l.energy, l.shadow_soft_size = lin(color)[:3], 0.0, 0.5
    o = bpy.data.objects.new(name, l)
    SC.collection.objects.link(o)
    return o


hit_light = point("hitlight", "B060FF")
sum_light = point("sumlight", "8C3CF0")

cam = bpy.data.cameras.new("fxcam")
cam.lens = 42
co = bpy.data.objects.new("fxcam", cam)
SC.collection.objects.link(co)
SC.camera = co
SC.render.engine = "BLENDER_EEVEE"
SC.eevee.taa_render_samples = 16
SC.view_settings.view_transform = "Standard"
SC.render.resolution_x, SC.render.resolution_y = 960, 540
SC.render.image_settings.file_format = "PNG"


def look(pos, target, shake=0.0, seed=0):
    r = random.Random(seed)
    j = V((r.uniform(-1, 1), 0, r.uniform(-1, 1))) * shake
    co.location = V(pos) + j
    co.rotation_euler = (V(target) + j - V(pos) - j).to_track_quat("-Z", "Y").to_euler()


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def keys(f, table):
    """table = [(frame, value or tuple)]; smooth interpolation"""
    if f <= table[0][0]:
        return table[0][1]
    for (a, va), (b, vb) in zip(table, table[1:]):
        if f <= b:
            k = ease((f - a) / (b - a))
            if isinstance(va, tuple):
                return tuple(x + (y - x) * k for x, y in zip(va, vb))
            return va + (vb - va) * k
    return table[-1][1]


def rot(o, deg):
    o.rotation_euler = tuple(math.radians(a) for a in deg)


def flames(parts, f, opacity, scale=1.0):
    for o in parts:
        t = (f * 0.045 * (1.0 + o["phase"] * 0.6) + o["phase"]) % 1.0
        o.location = (o["bx"], o["by"], o["bz"] + t * o["h"] * 0.9 * scale)
        s = (0.35 + math.sin(math.pi * t)) * scale
        o.scale = (s * 0.8, s * 0.8, (0.6 + t) * scale)
        o["fx"] = float(opacity * math.sin(math.pi * min(0.97, t + 0.03)))
        o.hide_render = o["fx"] <= 0.01


def swipe(o, f, start, centre, tilt, spin, life=7, size=1.0):
    age = f - start
    if age < 0 or age > life:
        o.hide_render = True
        return
    k = age / life
    o.hide_render = False
    o.location = centre
    o.rotation_euler = (0, math.radians(tilt + spin * ease(min(1, age / 3.0))), 0)
    o.scale = (size * (0.7 + 0.45 * ease(k)),) * 3
    o["fx"] = float(1.0 - max(0.0, k - 0.25) / 0.75)


def recoil(d, base, f, hits, power=1.0):
    off, tilt = 0.0, 0.0
    for h, p in hits:
        a = f - h
        if 0 <= a < 12:
            k = math.exp(-a / 3.0) * p * power
            off += 0.28 * k
            tilt += 16 * k * math.cos(a * 1.1)
    d.location = (base[0] + off, base[1], 0)
    d.rotation_euler = (0, math.radians(tilt), 0)


def hide_all():
    for o in [S1, S2, X1, X2, X1c, X2c, flash, shock1, shock2, shock3, pool_o] + CRACKS + SPIKES:
        o.hide_render = True
    for o in DEBRIS:
        o.hide_render = True
    for group in (SP1, SP2, SP3, SMK):
        for o in group:
            o.hide_render = True
    for c in (target_circle, big_circle):
        set_fx(c, 0)


CLIP1 = 105  # Shadow Swap
CLIP2 = 135  # Giant's Fist


def clip1(f):
    show = keys(f, [(5, 0.0), (15, 1.0), (72, 1.0), (88, 0.0)])
    set_fx(hunter, show)
    set_fx(giant, 0)
    for o in G_FLAMES:
        o.hide_render = True
    set_fx(d2, 0)
    set_fx(d3, 0)
    for d in (d2, d3):
        for o in tree(d):
            o.hide_render = True
    set_fx(target_circle, keys(f, [(2, 0.0), (10, 1.0), (60, 0.6), (80, 0.0)]))
    target_circle.rotation_euler = (0, 0, f * 0.06)
    set_fx(caster_circle, keys(f, [(0, 0.0), (6, 1.0), (50, 0.5), (90, 0.0)]))
    caster_circle.rotation_euler = (0, 0, -f * 0.04)
    # the hunter: forms behind the target, drops in, cut, cut, leaps, cross cut, bursts away
    pos = keys(f, [(5, (2.5, 0.35, 1.4)), (18, (2.0, 0.25, 0.25)), (24, (1.6, 0.2, 0.15)), (34, (1.5, 0.15, 0.15)),
                   (44, (2.1, 0.2, 0.9)), (50, (2.2, 0.2, 1.25)), (55, (1.35, 0.05, 0.05)), (70, (1.35, 0.05, 0.1)), (90, (1.8, 0.1, 0.7))])
    hunter.location = (pos[0], pos[1] - 0.45, pos[2])
    s = keys(f, [(5, (0.5, 0.5, 1.7)), (15, (1.12, 1.12, 1.12)), (72, (1.12, 1.12, 1.12)), (90, (1.6, 1.6, 0.6))])
    hunter.scale = s
    rot(hunter, (0, 0, keys(f, [(5, -70), (22, -52), (32, -86), (44, -60), (55, -64)])))
    body, head = child(hunter, "body"), child(hunter, "head")
    lean = keys(f, [(14, 0), (20, -10), (24, 24), (32, 18), (44, -18), (50, -24), (55, 40), (68, 36), (80, 8)])
    rot(body, (lean * 0.45, 0, 0))
    rot(head, (lean * 0.35, 0, 0))
    armR = keys(f, [(12, (0, -10, 0)), (20, (35, -95, 25)), (24, (-75, 5, -45)), (36, (-60, 0, -35)), (46, (-20, -120, 10)),
                    (51, (-25, -130, 10)), (55, (-80, 35, -55)), (68, (-75, 35, -55)), (82, (-10, -20, 0))])
    armL = keys(f, [(12, (0, 10, 0)), (22, (20, 40, 0)), (29, (30, 100, -25)), (34, (-75, -5, 45)), (46, (-20, 120, -10)),
                    (51, (-25, 130, -10)), (55, (-80, -35, 55)), (68, (-75, -35, 55)), (82, (-10, 20, 0))])
    for n in ("armR", "armL"):
        child(hunter, n).scale = (1.3, 1.3, 1.3)
    rot(child(hunter, "armR"), armR)
    rot(child(hunter, "armL"), armL)
    flames(H_FLAMES, f, show * 0.9)
    h_glow.location = (pos[0], pos[1], 0.0)
    h_glow["fx"], h_glow.hide_render = float(show), show <= 0.01
    h_glow.scale = (1.4, 1.4, 1)
    chest = (0.5, -0.55, 1.25)
    swipe(S1, f, 23, chest, -35, 115, 8)
    swipe(S2, f, 33, chest, 215, -115, 8)
    swipe(X1, f, 54, chest, -10, 55, 14)
    swipe(X2, f, 55, chest, 190, -55, 14)
    swipe(X1c, f, 54, (0.5, -0.62, 1.25), -10, 55, 9)
    swipe(X2c, f, 55, (0.5, -0.62, 1.25), 190, -55, 9)
    burst(SP1, chest, f - 24, 10, 1.5)
    burst(SP2, chest, f - 34, 10, 1.5)
    burst(SP3, chest, f - 56, 18, 3.0, 2.0, 1.4)
    burst(SMK, (pos[0], pos[1], 1.3), f - 72, 26, 2.2, -0.8, 5.0)
    burst_age = f - 55
    if 0 <= burst_age < 3:
        flash.hide_render = False
        flash.location = (0.5, -0.3, 1.25)
        flash.scale = (0.22 + 0.09 * burst_age,) * 3
        flash["fx"] = 1.0 - burst_age / 3
    if 0 <= burst_age < 16:
        k = ease(burst_age / 16)
        shock1.hide_render = False
        shock1.location = (0.5, 0, 0.02)
        shock1.scale = (0.4 + 2.4 * k, 0.4 + 2.4 * k, 1)
        shock1["fx"] = 1 - k
    recoil(d1, (0.5, 0, 0), f, [(24, 0.8), (34, 0.8), (55, 2.0)])
    hit_light.location = (0.4, -1.0, 1.5)
    hit_light.data.energy = sum(max(0, 1 - (f - h) / 6) * p for h, p in ((24, 150), (34, 150), (55, 420)) if f >= h)
    sum_light.location = (pos[0], pos[1] - 0.8, 2.0)
    sum_light.data.energy = 130 * show
    shake = sum(max(0, 1 - (f - h) / 6) * p for h, p in ((24, 0.05), (34, 0.05), (55, 0.16)) if f >= h)
    look((-1.2, -12.8, 5.0), (-0.6, 0, 1.65), shake, f)
    rot(spell_book, (35, math.sin(f * 0.18) * 5, -20))
    spell_book.location = (CX + 0.75, -0.55, 1.55 + 0.08 * math.sin(f * 0.2) + keys(f, [(0, 0.0), (8, 0.35), (55, 0.25), (90, 0.0)]))


def clip2(f):
    set_fx(hunter, 0)
    for o in H_FLAMES:
        o.hide_render = True
    h_glow.hide_render = True
    for d in (d1, d2, d3):
        for o in tree(d):
            if o.type == "MESH":
                o.hide_render = False
    show = keys(f, [(8, 0.0), (22, 1.0), (104, 1.0), (128, 0.0)])
    set_fx(giant, show)
    set_fx(big_circle, keys(f, [(0, 0.0), (10, 1.0), (100, 0.7), (122, 0.0)]))
    big_circle.rotation_euler = (0, 0, f * 0.025)
    set_fx(caster_circle, keys(f, [(0, 0.0), (6, 1.0), (60, 0.5), (110, 0.0)]))
    caster_circle.rotation_euler = (0, 0, -f * 0.04)
    pool_o.hide_render = False
    ps = keys(f, [(2, 0.1), (16, 1.0), (108, 1.05), (130, 0.1)])
    pool_o.scale = (ps, ps, 1)
    pool_o["fx"] = keys(f, [(2, 0.0), (10, 1.0), (118, 1.0), (132, 0.0)])
    z = keys(f, [(8, -4.4), (30, 0.0), (66, 0.0), (76, 0.45), (82, -0.2), (100, -0.1), (130, -4.6)])
    giant.location = (3.5, 0.9, z)
    giant.scale = (1.25, 1.25, 1.25)
    rot(giant, (0, 0, keys(f, [(8, -55), (40, -42), (46, -74), (54, -76), (60, -46), (70, -62)])))
    body, head = child(giant, "body"), child(giant, "head")
    lean = keys(f, [(26, -8), (34, -14), (43, 20), (52, 6), (57, 22), (66, -14), (76, -24), (82, 34), (96, 30), (112, 0)])
    rot(body, (lean * 0.4, 0, 0))
    rot(head, (lean * 0.5, 0, 0))
    rot(child(giant, "armL"), keys(f, [(24, (0, 25, 0)), (36, (-95, 30, 0)), (43, (-5, -5, 25)), (56, (-20, 10, 10)),
                                         (68, (-125, 35, 0)), (77, (-140, 25, 10)), (82, (-8, -10, 25)), (98, (-8, -8, 22)), (115, (0, 20, 0))]))
    rot(child(giant, "armR"), keys(f, [(24, (0, -25, 0)), (40, (-10, -15, 0)), (50, (-95, -30, 0)), (57, (-5, 5, -25)),
                                         (68, (-125, -35, 0)), (77, (-140, -25, -10)), (82, (-8, 10, -25)), (98, (-8, 8, -22)), (115, (0, -20, 0))]))
    flames(G_FLAMES, f, show * 0.85, 1.0)
    for i, o in enumerate(SPIKES):
        g = keys(f - (i % 4), [(80, 0.0), (85, 1.25), (108, 1.0), (124, 0.0)])
        o.hide_render = g <= 0.01
        o.scale = (g, g, g)
        o["fx"] = 1.0
    # impacts
    L, R, C = (1.4, -0.9, 0.2), (1.9, 1.2, 0.2), (1.3, 0.0, 0.2)
    burst(SP1, L, f - 43, 12, 2.2)
    burst(SP2, R, f - 57, 12, 2.2)
    burst(SP3, C, f - 82, 24, 5.0, 2.5, 2.0)
    burst(SMK, (1.6, 0.2, 0.3), f - 82, 30, 4.0, -1.0, 6.5)
    for ring_o, start, centre, size, life in ((shock1, 43, L, 2.2, 14), (shock2, 57, R, 2.2, 14), (shock3, 82, C, 5.6, 22)):
        a = f - start
        if 0 <= a < life:
            k = ease(a / life)
            ring_o.hide_render = False
            ring_o.location = (centre[0], centre[1], 0.03)
            ring_o.scale = (0.4 + size * k, 0.4 + size * k, 1)
            ring_o["fx"] = 1 - k
    a = f - 82
    if 0 <= a < 14:
        shock1.hide_render = False
        shock1.location = (C[0], C[1], 0.06)
        k = ease(a / 14)
        shock1.scale = (0.4 + 4.4 * k,) * 2 + (1,)
        shock1["fx"] = 1 - k
    if 0 <= a < 3:
        flash.hide_render = False
        flash.location = (1.3, 0, 0.5)
        flash.scale = (0.4 + 0.18 * a,) * 3
        flash["fx"] = 1 - a / 3
    for o in CRACKS:
        if a >= 0:
            o.hide_render = False
            g = min(1.0, (a + 1) / 4)
            o.location = (C[0], C[1], 0.0)
            o.scale = (g, g, 1)
            o["fx"] = keys(f, [(82, 1.0), (104, 1.0), (128, 0.0)])
    if 0 <= a < 26:
        t = a / 26
        for o in DEBRIS:
            o.hide_render = False
            o.location = (C[0] + math.cos(o["a"]) * o["r"] * ease(t), C[1] + math.sin(o["a"]) * o["r"] * ease(t),
                          max(0.05, o["u"] * 4 * t * (1 - t)))
            o.rotation_euler = (t * 7, t * 5, 0)
    recoil(d1, (0.5, 0, 0), f, [(43, 1.0), (82, 2.2)])
    recoil(d2, (2.3, -1.5, 0), f, [(43, 0.8), (82, 2.2)])
    recoil(d3, (1.3, 2.0, 0), f, [(57, 1.0), (82, 2.2)])
    hit_light.location = (1.2, -0.8, 1.2)
    hit_light.data.energy = sum(max(0, 1 - (f - h) / 8) * p for h, p in ((43, 300), (57, 300), (82, 850)) if f >= h)
    sum_light.location = (3.0, -1.0, 2.5 + z)
    sum_light.data.energy = 300 * show
    shake = sum(max(0, 1 - (f - h) / 8) * p for h, p in ((43, 0.1), (57, 0.1), (82, 0.32)) if f >= h)
    look((-1.6, -20.0, 9.6), (0.3, 0.3, 3.0), shake, f)
    rot(spell_book, (35, math.sin(f * 0.18) * 5, -20))
    spell_book.location = (CX + 0.75, -0.55, 1.55 + 0.08 * math.sin(f * 0.2) + keys(f, [(0, 0.0), (8, 0.35), (80, 0.3), (120, 0.0)]))


def pose(frame):
    hide_all()
    if frame < CLIP1:
        clip1(frame)
    else:
        clip2(frame - CLIP1)


def render_range(a, b):
    for i in range(a, b):
        pose(i)
        SC.render.filepath = os.path.join(FRAMES, f"f{i:04d}.png")
        bpy.ops.render.render(write_still=True, scene=SC.name)
    return f"rendered {a}..{b - 1}"
