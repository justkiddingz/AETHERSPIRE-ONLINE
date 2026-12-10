"""Aetherspire logo scene helpers: separate scene 'LOGO_KeyArt', materials, studio world, camera. Original assets are never touched."""
import bpy, math

SCENE = "LOGO_KeyArt"


def get_scene():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    bpy.context.window.scene = sc
    return sc


def coll(name, parent=None):
    sc = get_scene()
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or sc.collection).children.link(c)
    return c


def clear_collection(c):
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def _pb(nt):
    return next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")


def make_mats():
    mats = {}
    # --- gold: vertical gradient (bright top -> deep bottom), metallic
    m = bpy.data.materials.get("MAT_Gold") or bpy.data.materials.new("MAT_Gold")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    cr = nt.nodes.new("ShaderNodeValToRGB")
    mp.inputs["Scale"].default_value = (1, 1, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    # object Y in BU (cap height 10): remap 0..13 -> 0..1
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 12.5
    nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.45, 0.22, 0.04, 1)
    cr.color_ramp.elements[1].position = 1.0
    cr.color_ramp.elements[1].color = (1.0, 0.86, 0.5, 1)
    e = cr.color_ramp.elements.new(0.5)
    e.color = (0.95, 0.62, 0.16, 1)
    nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Metallic"].default_value = 1.0
    bs.inputs["Roughness"].default_value = 0.26
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    mats["gold"] = m

    def simple(name, col, metal, rough):
        mm = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mm.use_nodes = True
        p = _pb(mm.node_tree)
        p.inputs["Base Color"].default_value = col
        p.inputs["Metallic"].default_value = metal
        p.inputs["Roughness"].default_value = rough
        return mm

    mats["navy"] = simple("MAT_Navy", (0.006, 0.016, 0.07, 1), 0.35, 0.55)
    mats["silver"] = simple("MAT_Silver", (0.86, 0.9, 0.98, 1), 1.0, 0.24)
    mats["deepblue"] = simple("MAT_DeepBlue", (0.02, 0.07, 0.28, 1), 0.3, 0.45)
    mats["gem"] = simple("MAT_Gem", (0.25, 0.65, 1.0, 1), 0.0, 0.05)
    g = mats["gem"].node_tree.nodes
    p = _pb(mats["gem"].node_tree)
    p.inputs["Emission Color"].default_value = (0.25, 0.65, 1.0, 1)
    p.inputs["Emission Strength"].default_value = 1.6
    return mats


def world(sc, bg=(0.004, 0.011, 0.034)):
    w = bpy.data.worlds.get("LOGO_World") or bpy.data.worlds.new("LOGO_World")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bgn = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    cr = nt.nodes.new("ShaderNodeValToRGB")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.02, 0.05, 0.14, 1)
    cr.color_ramp.elements[1].position = 1.0
    cr.color_ramp.elements[1].color = (0.9, 0.95, 1.0, 1)
    e = cr.color_ramp.elements.new(0.62)
    e.color = (0.35, 0.5, 0.8, 1)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    bgd = nt.nodes.new("ShaderNodeBackground")
    bgd.inputs["Color"].default_value = (bg[0], bg[1], bg[2], 1)
    bgd.inputs["Strength"].default_value = 1.0
    nt.links.new(cr.outputs["Color"], bgn.inputs["Color"])
    bgn.inputs["Strength"].default_value = 1.1
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bgn.outputs["Background"], mix.inputs[1])
    nt.links.new(bgd.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    sc.world = w
    return w


def lights_cam(sc, center=(0, 0, 0), width=40, aspect=(16, 9), engine="CYCLES", samples=48, res_x=1280, tilt=24, persp=True):
    for o in list(sc.objects):
        if o.type in ("LIGHT", "CAMERA") and o.name.startswith("LG_"):
            bpy.data.objects.remove(o, do_unlink=True)
    c = coll("LOGO_Rig")
    def area(name, loc, size, power, color):
        l = bpy.data.lights.new(name, "AREA")
        l.shape = "RECTANGLE"
        l.size = size
        l.size_y = size * 0.6
        l.energy = power
        l.color = color
        o = bpy.data.objects.new("LG_" + name, l)
        o.location = loc
        c.objects.link(o)
        d = (loc[0] - center[0], loc[1] - center[1], loc[2] - center[2])
        import mathutils
        o.rotation_euler = mathutils.Vector((-d[0], -d[1], -d[2])).to_track_quat("-Z", "Y").to_euler()
        return o
    cx, cy, cz = center
    area("key", (cx - width * 0.5, cy + width * 0.28, 22), width * 0.7, 14000, (1.0, 0.9, 0.75))
    area("fill", (cx + width * 0.55, cy - width * 0.2, 16), width * 0.8, 2600, (0.55, 0.7, 1.0))
    area("rim", (cx, cy + width * 0.55, 10), width * 0.9, 7000, (0.8, 0.88, 1.0))
    cam = bpy.data.cameras.new("LG_cam")
    if persp:
        cam.type = "PERSP"
        cam.lens = 70
        cam.sensor_width = 36
        dist = width * 1.94  # fits the width
        t = math.radians(tilt)
        co = bpy.data.objects.new("LG_cam", cam)
        co.location = (cx, cy - dist * math.sin(t), cz + dist * math.cos(t))
        co.rotation_euler = (t, 0, 0)
    else:
        cam.type = "ORTHO"
        cam.ortho_scale = width
        co = bpy.data.objects.new("LG_cam", cam)
        co.location = (cx, cy, 40)
        co.rotation_euler = (0, 0, 0)
    c.objects.link(co)
    sc.camera = co
    sc.render.engine = engine
    if engine == "CYCLES":
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        try:
            sc.cycles.device = "CPU"
        except Exception:
            pass
    sc.render.resolution_x = res_x
    sc.render.resolution_y = int(res_x * aspect[1] / aspect[0])
    sc.render.resolution_percentage = 100
    return co
