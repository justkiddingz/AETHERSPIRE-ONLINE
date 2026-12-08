"""Hand-drawn (procedural) FIRE FLIPBOOKS for the Greatsword aura (user 2026-12-08: Roblox's stock particle fire looks too smooth).
3 styles, each a 1024x1024 sheet of 4x4 looping frames (Roblox ParticleEmitter FlipbookLayout Grid4x4):
  A  anime    sharp tongues, hard colour bands (white core, yellow, orange, red)
  B  rolling  turbulent realistic fire, torn holes, fine detail
  C  rage     berserker fire: black-crimson body with bright cracked veins
  exec(open(r"<repo>/Assets/Blender/scripts/gs_fire_flipbook.py", encoding="utf-8").read())
Output: Assets/Blender/GreatswordRework/fire/fire_<A|B|C>.png + preview scene "GsFirePreview" (panel "Fire").
"""
import bpy, math, os, random
import numpy as np
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "GreatswordRework", "fire")
os.makedirs(OUT, exist_ok=True)
CELL, GRID = 256, 4
FRAMES = GRID * GRID


def lattice(seed, nx=64, ny=64):
    return np.random.default_rng(seed).random((ny, nx)).astype(np.float32)


def noise(lat, x, y):  # smooth value noise, wraps on both axes
    ny, nx = lat.shape
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    xf, yf = x - xi, y - yi
    xf, yf = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf)
    a, b = lat[yi % ny, xi % nx], lat[yi % ny, (xi + 1) % nx]
    c, d = lat[(yi + 1) % ny, xi % nx], lat[(yi + 1) % ny, (xi + 1) % nx]
    return (a + (b - a) * xf) * (1 - yf) + (c + (d - c) * xf) * yf


def fbm(seed, x, y, tau, fx, fy, octaves, rise):
    """x, y in frame units; the pattern travels UP `rise` whole periods per loop, so frame 16 == frame 0"""
    out, amp, total = 0.0, 1.0, 0.0
    for o in range(octaves):
        k = 2 ** o
        period = max(2, int(round(fy * k)))
        lat = lattice(seed + 31 * o, 64, period)
        out = out + amp * noise(lat, x * fx * k + 7.3 * o, y * period - tau * period * rise)
        total += amp
        amp *= 0.55
    return out / total


def step(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ramp_colour(d, stops):
    d = np.clip(d, 0, 1)
    xs = [s[0] for s in stops]
    return np.stack([np.interp(d, xs, [s[1][i] / 255 for s in stops]) for i in range(3)], axis=-1)


def flame_field(style, tau):
    v, u = np.mgrid[0:CELL, 0:CELL].astype(np.float32) / (CELL - 1)
    v = 1 - v  # row 0 is the top of the frame
    x = u * 2 - 1
    wx = fbm(11, u, v, tau, 3.0, 3, 3, 1) - 0.5
    wy = fbm(23, u, v, tau, 3.0, 3, 3, 1) - 0.5
    bend = {"A": 0.95, "B": 0.75, "C": 1.05}[style]
    px = x + wx * bend * (0.25 + v)
    py = v + wy * 0.34
    width = 0.74 * np.clip(1 - py, 0, 1) ** 0.62 * step(-0.02, 0.24, py)
    body = 1 - np.abs(px) / np.maximum(width, 1e-3)
    body = np.where(width > 0.01, body, -1.0)
    tongues = fbm(41, u * 1.0 + wx * 0.3, v * 0.75 + wy * 0.3, tau, 5.0, 3, 4, 2) - 0.5
    fine = fbm(57, u + wx * 0.2, v + wy * 0.2, tau, 11.0, 7, 3, 1) - 0.5
    frame_edge = step(0.0, 0.1, u) * step(0.0, 0.1, 1 - u) * step(0.0, 0.07, v) * step(0.0, 0.09, 1 - v)
    return u, v, wx, wy, body, tongues, fine, frame_edge


def frame(style, i):
    tau = i / FRAMES
    u, v, wx, wy, body, tongues, fine, edge = flame_field(style, tau)
    if style == "A":
        d = body * 0.85 + tongues * (0.9 + 2.2 * v) + fine * 0.28
        alpha = step(0.04, 0.09, d)
        heat = d * (1.18 - 0.55 * v)
        col = np.zeros(d.shape + (3,), np.float32)
        for lo, c in ((-9, (120, 8, 4)), (0.15, (226, 40, 4)), (0.33, (255, 112, 6)), (0.55, (255, 190, 36)), (0.76, (255, 244, 190))):
            m = step(lo, lo + 0.035, heat)[..., None]
            col = col * (1 - m) + np.array(c, np.float32) / 255 * m
    elif style == "B":
        holes = fbm(71, u + wx * 0.5, v + wy * 0.5, tau, 7.0, 4, 3, 2)
        d = body * 0.8 + tongues * (0.7 + 2.0 * v) + fine * 0.75 - step(0.56, 0.78, holes) * (0.15 + 0.7 * v)
        heat = d * (1.15 - 0.5 * v) + fine * 0.35
        col = ramp_colour(heat, ((0.0, (46, 6, 2)), (0.16, (150, 20, 3)), (0.34, (232, 66, 4)), (0.55, (255, 138, 14)), (0.75, (255, 205, 70)),
                                 (0.95, (255, 248, 214))))
        alpha = step(0.0, 0.3, d)
    else:
        d = body * 0.9 + tongues * (0.95 + 2.4 * v) + fine * 0.4
        ridge = 1 - np.abs(fbm(83, u + wx * 0.7, v * 0.8 + wy * 0.7, tau, 6.0, 4, 3, 2) - 0.5) * 2
        vein = step(0.82, 0.95, ridge) * step(0.1, 0.4, d)
        heat = d * (1.1 - 0.5 * v)
        col = ramp_colour(heat, ((0.0, (14, 0, 2)), (0.2, (64, 0, 4)), (0.45, (158, 4, 6)), (0.7, (232, 28, 6)), (0.95, (255, 110, 20))))
        hot = ramp_colour(vein * (1.1 - 0.4 * v), ((0.0, (232, 40, 4)), (0.55, (255, 126, 10)), (1.0, (255, 232, 140))))
        col = col * (1 - vein[..., None]) + hot * vein[..., None]
        alpha = step(0.02, 0.16, d)
    # loose sparks torn off the top
    r = random.Random(5)
    for _ in range(9):
        sx, s0, sp = r.uniform(0.2, 0.8), r.random(), r.uniform(0.35, 0.6)
        p = (s0 + tau) % 1
        cy = 0.38 + p * sp
        cx = sx + 0.05 * math.sin(p * 9 + sx * 20)
        dist = np.sqrt(((u - cx) * 2.4) ** 2 + (v - cy) ** 2)
        spark = step(0.022 * (1 - p * 0.6), 0.004, dist) * (1 - p)
        col = col * (1 - spark[..., None]) + np.array((1.0, 0.72, 0.22), np.float32) * spark[..., None]
        alpha = np.maximum(alpha, spark)
    return np.dstack([col, alpha * edge]).astype(np.float32)


def sheet(style):
    atlas = np.zeros((CELL * GRID, CELL * GRID, 4), np.float32)
    for i in range(FRAMES):
        row, c = divmod(i, GRID)
        atlas[row * CELL:(row + 1) * CELL, c * CELL:(c + 1) * CELL] = frame(style, i)
    name = f"fire_{style}"
    img = bpy.data.images.get(name)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(name, CELL * GRID, CELL * GRID, alpha=True)
    img.pixels.foreach_set(atlas[::-1].ravel())
    img.filepath_raw = os.path.join(OUT, name + ".png")
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


STYLES = (("A", "A  Anime tongues"), ("B", "B  Rolling fire"), ("C", "C  Berserker rage"))
IMAGES = {s: sheet(s) for s, _ in STYLES}

# ------------------------------------------------------------------ preview: aura round a body + one big flame, as particles would move
scn = bpy.data.scenes.get("GsFirePreview")
if scn:
    for o in list(scn.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.scenes.remove(scn)
scn = bpy.data.scenes.new("GsFirePreview")
bpy.context.window.scene = scn
scn.view_settings.view_transform = "Standard"
FPS, LOOP = 20, 48
scn.render.fps = FPS
scn.frame_start, scn.frame_end = 0, LOOP - 1


def flat_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    nt.links.new(em.outputs[0], out.inputs[0])
    m.diffuse_color = (*rgb, 1)
    return m


def fire_mat(img, phase):
    m = bpy.data.materials.new("FireM")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    tx = nt.nodes.new("ShaderNodeTexImage")
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tx.image = img
    mp.inputs["Scale"].default_value = (1 / GRID, 1 / GRID, 1)
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(tx.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    loc = mp.inputs["Location"]
    for f in range(LOOP):
        i = (f + phase) % FRAMES
        row, c = divmod(i, GRID)
        loc.default_value = (c / GRID, 1 - (row + 1) / GRID, 0)
        loc.keyframe_insert("default_value", frame=f)
    return m


def plane(name, w, h, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = p
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    scn.collection.objects.link(o)
    return o


def box(name, size, loc, m):
    sx, sy, sz = (s / 2 for s in size)
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.location = loc
    scn.collection.objects.link(o)
    return o


skin, cloth, steel = flat_mat("pSkin", (0.35, 0.18, 0.1)), flat_mat("pCloth", (0.02, 0.09, 0.12)), flat_mat("pSteel", (0.12, 0.13, 0.16))
ground = flat_mat("pGround", (0.07, 0.065, 0.085))
box("floor", (40, 14, 0.2), (0, 1, -0.12), ground)
box("backdrop", (60, 0.2, 30), (0, 6, 12), flat_mat("pSky", (0.012, 0.011, 0.018)))
rng = random.Random(3)
XS = (-9.5, 0.0, 9.5)
for k, (s, label) in enumerate(STYLES):
    x0 = XS[k]
    for nm, size, loc, m in (("legL", (0.85, 0.9, 2), (-0.5, 0, 1), cloth), ("legR", (0.85, 0.9, 2), (0.5, 0, 1), cloth),
                             ("torso", (2, 1, 2), (0, 0, 3), cloth), ("armL", (0.8, 0.9, 1.9), (-1.45, 0, 3), skin),
                             ("armR", (0.8, 0.9, 1.9), (1.45, 0, 3), skin), ("head", (1.2, 1.2, 1.2), (0, 0, 4.65), skin),
                             ("blade", (0.55, 0.2, 4.4), (2.1, -0.4, 3.6), steel)):
        box(f"{s}_{nm}", size, (x0 + loc[0], loc[1], loc[2]), m)
    img = IMAGES[s]
    particles = []
    for i in range(26):  # body aura: born round the feet / waist, rising, growing then thinning
        a = rng.random() * math.tau
        particles.append((x0 + math.cos(a) * rng.uniform(0.5, 1.7), math.sin(a) * 1.1 + 0.15, rng.uniform(0.1, 2.4), rng.uniform(1.5, 2.6),
                          rng.uniform(1.8, 3.4), rng.randrange(24), 24))
    for i in range(9):  # along the blade
        particles.append((x0 + 2.1 + rng.uniform(-0.15, 0.15), -0.62, 1.8 + i * 0.42, rng.uniform(0.8, 1.3), 1.1, rng.randrange(16), 16))
    for j, (px, py, pz, size, rise, off, life) in enumerate(particles):
        o = plane(f"{s}_p{j}", size, size * 1.3, fire_mat(img, rng.randrange(FRAMES)))
        for f in range(LOOP):
            p = ((f + off) % life) / life
            o.location = (px + 0.18 * math.sin(p * 6 + j), py, pz + rise * p)
            sc = min(1.0, p * 5 + 0.35) * (1 - max(0.0, p - 0.55) / 0.45)
            o.scale = (sc, 1, sc * (1 + 0.35 * p))
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
    big = plane(f"{s}_big", 3.4, 4.4, fire_mat(img, 0))  # one flame, large, to judge the drawing itself
    big.location = (x0 - 3.4, 0.4, 2.2)
    cur = bpy.data.curves.new(f"{s}_label", "FONT")
    cur.body, cur.size, cur.align_x = label, 0.7, "CENTER"
    cur.materials.append(flat_mat(f"{s}_txt", (0.8, 0.8, 0.8)))
    t = bpy.data.objects.new(f"{s}_label", cur)
    scn.collection.objects.link(t)
    t.location, t.rotation_euler = (x0 - 1.0, -2.6, 0.1), (math.pi / 2, 0, 0)


def camera(name, x, dist, z, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    scn.collection.objects.link(cam)
    cam.location = (x, -dist, z + dist * 0.16)
    cam.rotation_euler = (Vector((x, 0, z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


CAMS = [camera("FireAll", -1.0, 36, 3.0, 45)] + [camera(f"Fire{s}", XS[k] - 1.2, 16, 3.0, 45) for k, (s, _) in enumerate(STYLES)]
scn.camera = CAMS[0]
scn.sync_mode = "FRAME_DROP"


class GSFIRE_OT_view(bpy.types.Operator):
    bl_idname = "gsfire.view"
    bl_label = "View"
    cam: bpy.props.StringProperty()

    def execute(self, context):
        s = bpy.data.scenes["GsFirePreview"]
        context.window.scene = s
        s.camera = bpy.data.objects[self.cam]
        if not context.screen.is_animation_playing:
            bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GSFIRE_PT_panel(bpy.types.Panel):
    bl_label = "Fire styles"
    bl_idname = "GSFIRE_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Fire"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.5
        col.operator("gsfire.view", text="All three", icon="PLAY").cam = "FireAll"
        for s, label in STYLES:
            col.operator("gsfire.view", text=label, icon="PLAY").cam = f"Fire{s}"
        self.layout.label(text="Space = pause")


for cls in (GSFIRE_OT_view, GSFIRE_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "MATERIAL"
        sp.shading.use_scene_world = False
        sp.shading.use_scene_lights = False
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.region_3d.view_camera_zoom = 28
        sp.region_3d.view_camera_offset = (0.0, 0.0)
        sp.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Fire"
                except (AttributeError, TypeError):
                    pass
scn.frame_set(5)
print("[FIRE] sheets ->", OUT)
