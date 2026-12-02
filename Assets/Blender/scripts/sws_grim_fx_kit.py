"""
Aetherspire Online - basic-attack VFX meshes for the SWORD & SHIELD (SILVER) and the GRIMOIRE (bright AMETHYST / orchid, user 2026-12-02).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sws_grim_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/SwsFX/SwsFX.glb and Assets/Blender/GrimFX/GrimFX.glb (one MeshPart per object, centred). Authored in STUDS.
Blender (x, y, z) -> Roblox (-x, z, y): flat meshes lie in Blender XY = Roblox XZ, thickness = Blender Z = Roblox Y.
alongY(pos, dir) in the game points the mesh's Y (= Blender Z) along dir; for a flat mesh seen "facing" dir, Blender +Y ends up pointing DOWN in the world.

SWORD & SHIELD design brief (verb: CUT, CUT, SMASH - a disciplined soldier; colour: polished silver / steel-white, pale blue only in the core)
  FX_SilverCut    - a straight, sharp air-cut: long tapered blade-line (6 studs, 0.5 wide at the middle, a slight bend), flat, lies along Z
  FX_ShieldGhost  - a heater-shield plate (2.3 x 3 studs, rim + cross), flat, point toward Blender +Y: the bash shockwave / ghost shield
  FX_SilverRing   - an octagonal ring (radius 1) with 8 teeth: a plate-armour shock ring
  FX_CrossFlare   - flat X-shaped flare: 4 long diagonal spikes, 4 short axis spikes (impact flash)
  FX_Chip         - flat triangular steel chip 0.7 long along Z (sparks / debris)
GRIMOIRE design brief (verb: SUMMON / COMMAND - spirits answer the book; colour: bright amethyst-orchid, white only for the soul core)
  FX_Spirit       - a faceted soul: ovoid body (2 long along Z, tip at +Z) with two swept flame-wings
  FX_SpiritTail   - three braided wavy ribbons, head at z=0 (width 0.5) waving to a needle at z=4.6
  FX_Sigil        - summoning circle radius 1: double ring with a hexagram between, flat XY
  FX_SoulEye      - flat "eye" flare: a lens 1.0 x 0.5 with a thin cross: the impact flash
  FX_Mote         - small flat teardrop 0.6 long along Z: wisps / debris
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")


def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    m.diffuse_color = (*rgb, 1)
    return m


def thicken(bm, t, axis="z"):
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        if axis == "z":
            v.co.z -= t
        else:
            v.co.y -= t


def ring_loft(bm, rings, sides=6, twist=0.0):
    vs = []
    for i, (z, r) in enumerate(rings):
        if r <= 1e-6:
            vs.append([bm.verts.new((0, 0, z))])
        else:
            vs.append([bm.verts.new((r * math.cos(k * 2 * math.pi / sides + twist * i), r * math.sin(k * 2 * math.pi / sides + twist * i), z)) for k in range(sides)])
    for i in range(len(vs) - 1):
        a, b = vs[i], vs[i + 1]
        for k in range(sides):
            k2 = (k + 1) % sides
            if len(a) == 1:
                bm.faces.new((a[0], b[k2], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[k2], b[0]))
            else:
                bm.faces.new((a[k], a[k2], b[k2], b[k]))


def build_set(setname, out_rel, color, makers):
    scn = bpy.data.scenes.get(setname) or bpy.data.scenes.new(setname)
    bpy.context.window.scene = scn
    old = bpy.data.collections.get(setname)
    if old:
        for ob in list(old.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(setname)
    scn.collection.children.link(coll)
    m = mat(setname + "_mat", color)
    for i, (name, fn) in enumerate(makers):
        bm = bmesh.new()
        fn(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        ob.data.materials.append(m)
        for p in ob.data.polygons:
            p.use_smooth = False
        ob.location = (i * 6.0, 0, 0)
    out = os.path.join(REPO, *out_rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for o in list(bpy.context.view_layer.objects):
        try:
            o.select_set(False)
        except Exception:
            pass
    bpy.context.view_layer.update()
    for o in coll.objects:
        o.select_set(True)
    saved = {o.name: o.location.copy() for o in coll.objects}
    for o in coll.objects:
        o.location = (0, 0, 0)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True,
                              export_cameras=False, export_lights=False, use_active_scene=True)
    for o in coll.objects:
        o.location = saved[o.name]
    print("[FX KIT]", setname, [o.name for o in coll.objects], "->", out)


# ============================================================ SWORD & SHIELD
def silver_cut(bm):
    N = 16
    left, right = [], []
    for i in range(N + 1):
        f = i / N
        z = -3.0 + 6.0 * f
        w = 0.26 * (math.sin(math.pi * f) ** 0.8) + 0.004
        bend = 0.25 * math.sin(math.pi * f)
        left.append(bm.verts.new((bend - w, 0, z)))
        right.append(bm.verts.new((bend + w, 0, z)))
    for i in range(N):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
    thicken(bm, 0.05, "y")


def shield_ghost(bm):
    k = 3.6
    # heater outline, point toward +Y (it ends up pointing DOWN in the game)
    o = [(-0.27, -0.32), (0.0, -0.35), (0.27, -0.32), (0.29, -0.10), (0.21, 0.15), (0.0, 0.40), (-0.21, 0.15), (-0.29, -0.10)]
    outer = [bm.verts.new((x * k, y * k, 0)) for x, y in o]
    inner = [bm.verts.new((x * k * 0.80, y * k * 0.80 + 0.02, 0)) for x, y in o]
    n = len(o)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((inner[i], inner[j], outer[j], outer[i]))
    # cross bars inside the plate
    def bar(x0, y0, x1, y1):
        vs = [bm.verts.new(p) for p in ((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0))]
        bm.faces.new(vs)
    bar(-0.10, -0.62, 0.10, 0.80)
    bar(-0.55, -0.34, 0.55, -0.14)
    thicken(bm, 0.05)


def silver_ring(bm):
    SEG = 8
    R0, R1 = 0.90, 1.04
    outer = [bm.verts.new((math.cos(i * 2 * math.pi / SEG + math.pi / SEG) * R1 / math.cos(math.pi / SEG), math.sin(i * 2 * math.pi / SEG + math.pi / SEG) * R1 / math.cos(math.pi / SEG), 0)) for i in range(SEG)]
    inner = [bm.verts.new((math.cos(i * 2 * math.pi / SEG + math.pi / SEG) * R0 / math.cos(math.pi / SEG), math.sin(i * 2 * math.pi / SEG + math.pi / SEG) * R0 / math.cos(math.pi / SEG), 0)) for i in range(SEG)]
    for i in range(SEG):
        j = (i + 1) % SEG
        bm.faces.new((inner[i], inner[j], outer[j], outer[i]))
    for i in range(SEG):  # outward teeth on every octagon corner
        a = i * 2 * math.pi / SEG + math.pi / SEG
        rr = R1 / math.cos(math.pi / SEG)
        t0 = bm.verts.new((math.cos(a - 0.12) * R1, math.sin(a - 0.12) * R1, 0))
        t1 = bm.verts.new((math.cos(a + 0.12) * R1, math.sin(a + 0.12) * R1, 0))
        t2 = bm.verts.new((math.cos(a) * (rr + 0.28), math.sin(a) * (rr + 0.28), 0))
        bm.faces.new((t0, t1, t2))
    thicken(bm, 0.04)


def cross_flare(bm):
    c = bm.verts.new((0, 0, 0))
    pts = []
    for i in range(16):
        a = i * math.pi / 8
        m = i % 4
        # i%4==2 -> diagonals (a = 45deg + k*90): long ; i%4==0 -> axes: short
        r = 1.0 if (i % 4 == 2) else (0.3 if i % 4 == 0 else 0.12)
        pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
    for i in range(16):
        bm.faces.new((c, pts[i], pts[(i + 1) % 16]))
    thicken(bm, 0.03)


def chip(bm):
    a = bm.verts.new((0, 0, -0.38))
    l = bm.verts.new((-0.16, 0, 0.18))
    r = bm.verts.new((0.12, 0, 0.30))
    t = bm.verts.new((0.02, 0, 0.40))
    bm.faces.new((a, r, t, l))
    thicken(bm, 0.04, "y")


# ============================================================ GRIMOIRE
def spirit(bm):
    ring_loft(bm, [(-0.9, 0.0), (-0.5, 0.28), (0.0, 0.55), (0.45, 0.50), (0.8, 0.28), (1.05, 0.0)], sides=6, twist=0.2)
    for s in (-1, 1):  # swept flame-wings (flat triangles) trailing behind the body
        w = [bm.verts.new((s * 0.30, 0.0, 0.25)), bm.verts.new((s * 0.95, 0.0, -0.55)), bm.verts.new((s * 0.45, 0.0, -0.20)), bm.verts.new((s * 0.80, 0.0, -1.15)),
             bm.verts.new((s * 0.22, 0.0, -0.55))]
        bm.faces.new((w[0], w[1], w[2]))
        bm.faces.new((w[2], w[3], w[4]))
    bm.normal_update()


def spirit_tail(bm):
    N = 14
    for r in range(3):
        base = r * 2 * math.pi / 3
        left, right = [], []
        for i in range(N + 1):
            f = i / N
            z = 4.6 * f
            w = 0.22 * (1 - f) ** 0.85 + 0.003
            wave = 0.28 * math.sin(f * 8 + r * 2.1) * f
            cx, cy = math.cos(base), math.sin(base)
            ox, oy = -cy, cx
            px, py = cx * (0.1 + wave), cy * (0.1 + wave)
            left.append(bm.verts.new((px - ox * w, py - oy * w, z)))
            right.append(bm.verts.new((px + ox * w, py + oy * w, z)))
        for i in range(N):
            bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))


def sigil(bm):
    SEG = 40

    def ring(r0, r1):
        o = [bm.verts.new((math.cos(i * 2 * math.pi / SEG) * r1, math.sin(i * 2 * math.pi / SEG) * r1, 0)) for i in range(SEG)]
        n = [bm.verts.new((math.cos(i * 2 * math.pi / SEG) * r0, math.sin(i * 2 * math.pi / SEG) * r0, 0)) for i in range(SEG)]
        for i in range(SEG):
            j = (i + 1) % SEG
            bm.faces.new((n[i], n[j], o[j], o[i]))

    ring(0.92, 1.0)
    ring(0.64, 0.69)
    # hexagram between the rings: two thin triangles' edges as quads
    for tri in (0, 1):
        pts = [(math.cos(tri * math.pi / 3 + k * 2 * math.pi / 3 + math.pi / 2) * 0.8, math.sin(tri * math.pi / 3 + k * 2 * math.pi / 3 + math.pi / 2) * 0.8) for k in range(3)]
        for k in range(3):
            (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % 3]
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy)
            nx, ny = -dy / ln * 0.025, dx / ln * 0.025
            q = [bm.verts.new((x0 + nx, y0 + ny, 0)), bm.verts.new((x1 + nx, y1 + ny, 0)), bm.verts.new((x1 - nx, y1 - ny, 0)), bm.verts.new((x0 - nx, y0 - ny, 0))]
            bm.faces.new(q)
    thicken(bm, 0.03)


def soul_eye(bm):
    N = 12
    top, bot = [], []
    for i in range(N + 1):
        f = i / N
        x = -1.0 + 2.0 * f
        h = 0.5 * math.sin(math.pi * f) ** 0.9
        top.append(bm.verts.new((x, h, 0)))
        bot.append(bm.verts.new((x, -h, 0)))
    for i in range(N):
        bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
    # thin vertical + horizontal cross through the eye
    for (x0, y0, x1, y1) in ((-0.02, -0.85, 0.02, 0.85), (-1.35, -0.015, 1.35, 0.015)):
        bm.faces.new([bm.verts.new((x0, y0, 0)), bm.verts.new((x1, y0, 0)), bm.verts.new((x1, y1, 0)), bm.verts.new((x0, y1, 0))])
    thicken(bm, 0.03)


def mote(bm):
    ring_loft(bm, [(-0.3, 0.0), (-0.05, 0.1), (0.15, 0.07), (0.3, 0.0)], sides=4)


build_set("SwsFX", ("Assets", "Blender", "SwsFX", "SwsFX.glb"), (0.85, 0.9, 1.0),
          [("FX_SilverCut", silver_cut), ("FX_ShieldGhost", shield_ghost), ("FX_SilverRing", silver_ring), ("FX_CrossFlare", cross_flare), ("FX_Chip", chip)])
build_set("GrimFX", ("Assets", "Blender", "GrimFX", "GrimFX.glb"), (0.85, 0.4, 1.0),
          [("FX_Spirit", spirit), ("FX_SpiritTail", spirit_tail), ("FX_Sigil", sigil), ("FX_SoulEye", soul_eye), ("FX_Mote", mote)])
