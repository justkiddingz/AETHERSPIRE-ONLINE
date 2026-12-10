"""Key art composition (preview). Uses the COPIES of the 49 real monsters in KEYART_MONSTERS and a COPY of the wordmark (LOGO_V2_Wordmark).
Big monsters at the back/sides, small ones in front, logo stands in front of everything (nothing can cover the title)."""
import bpy, math, random
from mathutils import Vector, Euler

FLYERS = {"F4Gloomwing": 2.6, "F6Skyray": 1.8, "F2Mistwisp": 1.2, "F7Skyarcher": 0.8}


def arrange(seed=7):
    km = bpy.data.collections["KEYART_MONSTERS"]
    mons = [o for o in km.objects if o.name.startswith("MON_")]
    for o in mons:
        o.rotation_euler = (0, 0, 0)
        o.scale = (1, 1, 1)
    mons.sort(key=lambda o: -o["height"])
    rnd = random.Random(seed)
    big = [m for m in mons if m["height"] >= 3.4]
    mid = [m for m in mons if 2.3 <= m["height"] < 3.4]
    small = [m for m in mons if m["height"] < 2.3]
    rows = [(big, 34.0, 1.3, 40), (mid, 21.0, 1.1, 31), (small[: len(small) // 2], 11.0, 1.0, 24), (small[len(small) // 2:], 4.5, 1.0, 17)]
    for lst, y, sc, spread in rows:
        n = len(lst)
        # spread evenly; keep the very centre slightly freer for the moon glow
        xs = [(-spread + 2 * spread * (i + 0.5) / n) for i in range(n)]
        rnd.shuffle(lst)
        # sort by x so tall ones alternate sides
        for o, x in zip(lst, xs):
            jy = rnd.uniform(-3.0, 3.0)
            o.location = (x + rnd.uniform(-1.2, 1.2), y + jy, FLYERS.get(o.name[4:], 0.0))
            o.scale = (sc, sc, sc)
            o.rotation_euler = (0, 0, math.radians(-x * 0.55 + rnd.uniform(-8, 8)))
    # boss: big, behind-left of centre so it is seen between the logo and the ground
    boss = bpy.data.objects["MON_AncientMossback"]
    boss.location = (-8, 50, 0)
    boss.scale = (1.9, 1.9, 1.9)
    boss.rotation_euler = (0, 0, math.radians(12))
    return len(mons)


def logo_copy(coll):
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    src = bpy.data.collections["LOGO_V2_Wordmark"]
    root = bpy.data.objects.new("KA_LogoRoot", None)
    coll.objects.link(root)
    for o in src.objects:
        c = o.copy()
        c.data = o.data  # share mesh data (copies only reference it)
        coll.objects.link(c)
        c.parent = root
    root.rotation_euler = (math.radians(92), 0, 0)
    return root


def stage(sc, mats):
    """moon halo, far spires, ground, mist volume"""
    c = bpy.data.collections.get("KEYART_STAGE") or bpy.data.collections.new("KEYART_STAGE")
    if c.name not in [x.name for x in sc.collection.children]:
        sc.collection.children.link(c)
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    def mat(name, col, emit=0.0, rough=0.8, metal=0.0):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value = col
        p.inputs["Roughness"].default_value = rough
        p.inputs["Metallic"].default_value = metal
        if emit:
            p.inputs["Emission Color"].default_value = col
            p.inputs["Emission Strength"].default_value = emit
        return m

    # ground: huge dark navy plane
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 40, -0.02))
    g = bpy.context.active_object
    g.name = "KS_ground"
    g.data.materials.append(mat("KS_Ground", (0.012, 0.03, 0.08, 1), rough=0.55, metal=0.2))
    c.objects.link(g)
    bpy.context.scene.collection.objects.unlink(g) if g.name in bpy.context.scene.collection.objects else None
    # moon
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=17, fill_type="NGON", location=(0, 150, 50), rotation=(math.radians(90), 0, 0))
    mo = bpy.context.active_object
    mo.name = "KS_moon"
    mo.data.materials.append(mat("KS_Moon", (0.7, 0.82, 1.0, 1), emit=1.6))
    c.objects.link(mo)
    # distant spires (dark navy, glowing gold tips)
    import random as R
    r = R.Random(3)
    for i, (x, h) in enumerate([(-95, 90), (-62, 60), (-30, 38), (34, 44), (66, 70), (100, 100), (0, 26)]):
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=h * 0.11, radius2=0.0, depth=h, location=(x, 175 + r.uniform(-10, 10), h / 2 - 2), rotation=(0, 0, math.radians(45)))
        sp = bpy.context.active_object
        sp.name = f"KS_spire_{i}"
        sp.data.materials.append(mat("KS_Spire", (0.02, 0.05, 0.13, 1), rough=0.6))
        c.objects.link(sp)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=h * 0.018 + 0.5, location=(x, 175, h - 1))
        tip = bpy.context.active_object
        tip.name = f"KS_tip_{i}"
        tip.data.materials.append(mat("KS_Tip", (1.0, 0.8, 0.35, 1), emit=6.0))
        c.objects.link(tip)
    for o in list(c.objects):
        for uc in list(o.users_collection):
            if uc != c:
                uc.objects.unlink(o)
    # mist: volume box over the stage
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 40, 14))
    v = bpy.context.active_object
    v.name = "KS_mist"
    v.scale = (180, 140, 28)
    vm = bpy.data.materials.get("KS_MistVol") or bpy.data.materials.new("KS_MistVol")
    vm.use_nodes = True
    nt = vm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumeScatter")
    pv.inputs["Color"].default_value = (0.45, 0.6, 0.9, 1)
    pv.inputs["Density"].default_value = 0.0016
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    v.data.materials.append(vm)
    v.display_type = "WIRE"
    for uc in list(v.users_collection):
        uc.objects.unlink(v)
    c.objects.link(v)
    return c


def lights_camera(sc):
    c = bpy.data.collections.get("KEYART_RIG") or bpy.data.collections.new("KEYART_RIG")
    if c.name not in [x.name for x in sc.collection.children]:
        sc.collection.children.link(c)
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    def area(name, loc, target, size, power, color):
        l = bpy.data.lights.new(name, "AREA")
        l.size = size
        l.energy = power
        l.color = color
        o = bpy.data.objects.new("KR_" + name, l)
        o.location = loc
        c.objects.link(o)
        d = Vector(target) - Vector(loc)
        o.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return o

    area("key", (-30, -14, 26), (0, 20, 3), 30, 52000, (1.0, 0.82, 0.6))     # warm key from front-left
    area("fill", (34, -18, 14), (0, 20, 3), 40, 16000, (0.55, 0.7, 1.0))       # cool fill front-right
    area("rimL", (-40, 70, 24), (0, 30, 5), 40, 60000, (0.5, 0.75, 1.0))        # cool rim from behind
    area("rimR", (40, 70, 24), (0, 30, 5), 40, 60000, (0.6, 0.8, 1.0))
    area("logo", (0, -22, 22), (0, -6, 15), 50, 26000, (1.0, 0.95, 0.85))       # light for the logo
    cam = bpy.data.cameras.new("KR_cam")
    cam.lens = 32
    cam.sensor_width = 36
    co = bpy.data.objects.new("KR_cam", cam)
    co.location = (0, -22, 6.5)
    d = Vector((0, 22, 8.5)) - co.location
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    c.objects.link(co)
    sc.camera = co
    return co
