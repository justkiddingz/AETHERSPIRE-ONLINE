"""
Aetherspire Online - Thornback Bear (Blender 5.x, headless)
  blender --background --factory-startup --python bear.py -- <out_dir>

Style matches the slime reference (monster_ref/slime.png): soft, rounded, chibi, clean colours,
glossy eyes with a white sparkle. Built from METABALLS so head / body / ears / tail blend into one
organic shape (no "balloons stuck together" seams), then converted to meshes.

Objects (each becomes a MeshPart in Roblox):
  Body (body+head+ears+tail, fur), Muzzle (cream), Belly (cream), Nose, EyeL/R, ShineL/R, EarInL/R,
  Moss (lumpy moss on the back), Thorns (leaf thorns), LegFL/FR/BL/BR (origin at the hip, swing there)
Units: metres, Z up, front = -Y, feet at Z=0.
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix, Quaternion

argv = sys.argv
out_dir = argv[argv.index("--") + 1] if "--" in argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(out_dir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

COL = {
    "fur": (0.56, 0.32, 0.16),
    "cream": (0.96, 0.80, 0.58),
    "dark": (0.13, 0.08, 0.07),
    "eye": (0.06, 0.06, 0.17),
    "white": (1.0, 1.0, 1.0),
    "pink": (0.93, 0.58, 0.52),
    "moss": (0.33, 0.58, 0.2),
    "thorn": (0.62, 0.82, 0.32),
}


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*lin(COL[name]), 1)
    bsdf.inputs["Roughness"].default_value = 0.25 if name in ("eye", "dark") else 0.7
    m.diffuse_color = (*lin(COL[name]), 1)
    return m


def link(ob):
    scene.collection.objects.link(ob)
    return ob


def smooth(ob, colname):
    ob.data.materials.clear()
    ob.data.materials.append(material(colname))
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def metaball_mesh(name, colname, elems, res=0.022, origin=None):
    """elems: list of dicts {co, r, size(x,y,z) or None, type, rot(quat), neg}. Returns a mesh object."""
    mb = bpy.data.metaballs.new(name + "_mb")
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    for e in elems:
        el = mb.elements.new()
        el.type = e.get("type", "ELLIPSOID")
        el.co = Vector(e["co"])
        el.radius = e["r"]
        sx, sy, sz = e.get("size", (1, 1, 1))
        el.size_x, el.size_y, el.size_z = sx, sy, sz
        el.stiffness = e.get("stiff", 2.0)
        if "rot" in e:
            el.rotation = e["rot"]
        el.use_negative = e.get("neg", False)
    mob = link(bpy.data.objects.new(name + "_mbobj", mb))
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mob.evaluated_get(deps))
    me.name = name
    bpy.data.objects.remove(mob)
    ob = link(bpy.data.objects.new(name, me))
    if origin is not None:
        o = Vector(origin)
        me.transform(Matrix.Translation(-o))
        ob.location = o
    return smooth(ob, colname)


def ellipsoid(name, colname, center, radii, rot=(0, 0, 0), segs=24, rings=16, subdiv=1):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = center
    ob.rotation_euler = rot
    if subdiv:
        mod = ob.modifiers.new("Sub", "SUBSURF")
        mod.levels = mod.render_levels = subdiv
    return smooth(ob, colname)


Q_VERT = Quaternion((0, 1, 0), math.radians(90))  # capsule axis X -> Z

# ---- main body: chunky round body, big chibi head, ears, cheek fluff, stubby tail
body_elems = [
    {"co": (0, 0.12, 0.66), "r": 0.5, "size": (0.95, 1.2, 0.86)},      # torso (rump bigger)
    {"co": (0, -0.22, 0.62), "r": 0.44, "size": (0.95, 0.9, 0.9)},     # chest
    {"co": (0, -0.62, 1.02), "r": 0.43, "size": (1.05, 0.95, 0.95)},   # head
    {"co": (-0.27, -0.72, 0.9), "r": 0.17},                            # cheek fluff L
    {"co": (0.27, -0.72, 0.9), "r": 0.17},                             # cheek fluff R
    {"co": (-0.31, -0.58, 1.39), "r": 0.14, "size": (1, 0.65, 1)},     # ear L
    {"co": (0.31, -0.58, 1.39), "r": 0.14, "size": (1, 0.65, 1)},      # ear R
    {"co": (0, 0.76, 0.8), "r": 0.12},                                 # tail
    {"co": (0, -0.66, 0.66), "r": 0.25, "size": (1.3, 0.8, 0.7)},      # neck / chin fill
]
body = metaball_mesh("Body", "fur", body_elems, res=0.02)
muzzle = ellipsoid("Muzzle", "cream", (0, -0.97, 0.9), (0.21, 0.13, 0.14))
belly = ellipsoid("Belly", "cream", (0, -0.5, 0.6), (0.3, 0.13, 0.27), rot=(math.radians(-12), 0, 0))
nose = ellipsoid("Nose", "dark", (0, -1.08, 0.97), (0.085, 0.05, 0.055))
for side, s in (("L", -1), ("R", 1)):
    ellipsoid("Eye" + side, "eye", (s * 0.17, -0.97, 1.09), (0.055, 0.03, 0.08), rot=(math.radians(-12), 0, math.radians(s * -22)))
    ellipsoid("Shine" + side, "white", (s * 0.16 - 0.018, -1.0, 1.125), (0.019, 0.012, 0.026), subdiv=0, segs=10, rings=8)
    ellipsoid("EarIn" + side, "pink", (s * 0.31, -0.665, 1.38), (0.075, 0.025, 0.075), subdiv=0)

# ---- moss: lumpy clumps covering the back
moss_elems = []
for (x, y, z, r) in [(0, 0.1, 1.04, 0.2), (-0.17, 0.25, 0.98, 0.15), (0.18, 0.22, 0.99, 0.15), (0, 0.4, 0.98, 0.16),
                     (-0.12, -0.08, 1.04, 0.15), (0.13, -0.06, 1.04, 0.14), (0.0, -0.22, 1.06, 0.13), (-0.25, 0.08, 0.93, 0.12),
                     (0.26, 0.06, 0.93, 0.12), (0.1, 0.55, 0.9, 0.12), (-0.1, 0.55, 0.9, 0.11)]:
    moss_elems.append({"co": (x, y, z), "r": r, "size": (1, 1, 0.55)})
moss = metaball_mesh("Moss", "moss", moss_elems, res=0.02)

# ---- leaf thorns: curved, leaf-like spikes growing out of the moss, leaning back
tb = bmesh.new()
thorns_spec = [  # x, y, base z, height, lean back (deg), splay out (deg)
    (0.0, -0.2, 1.1, 0.34, 25, 0), (0.0, 0.08, 1.12, 0.42, 30, 0), (0.0, 0.36, 1.04, 0.34, 38, 0),
    (-0.17, -0.05, 1.06, 0.26, 25, -28), (0.17, -0.05, 1.06, 0.26, 25, 28),
    (-0.2, 0.24, 1.0, 0.26, 32, -32), (0.2, 0.24, 1.0, 0.26, 32, 32),
]
for (x, y, z, h, back, out) in thorns_spec:
    g = bmesh.ops.create_cone(tb, cap_ends=True, cap_tris=True, segments=8, radius1=0.085, radius2=0.0, depth=h)
    rot = Matrix.Rotation(math.radians(out), 4, "Y") @ Matrix.Rotation(math.radians(back), 4, "X")
    for v in g["verts"]:
        co = v.co + Vector((0, 0, h / 2))
        t = co.z / h
        # flatten into a leaf blade and curl the tip backward
        co = Vector((co.x, co.y * 0.45, co.z))
        co.y += (t ** 2) * h * 0.35
        v.co = rot @ co + Vector((x, y, z - 0.04))
tme = bpy.data.meshes.new("Thorns")
tb.to_mesh(tme)
tb.free()
thorns = link(bpy.data.objects.new("Thorns", tme))
smooth(thorns, "thorn")
for p in thorns.data.polygons:
    p.use_smooth = False

# ---- legs: chunky capsules sinking into the body, flat round paws; origin at the hip
LEG_TOP = 0.62
for name, x, y in (("LegFL", -0.27, -0.36), ("LegFR", 0.27, -0.36), ("LegBL", -0.29, 0.42), ("LegBR", 0.29, 0.42)):
    elems = [
        {"type": "CAPSULE", "co": (x, y, 0.36), "r": 0.17, "size": (0.2, 1, 1), "rot": Q_VERT},   # leg
        {"co": (x, y - 0.03, 0.1), "r": 0.2, "size": (1.0, 1.15, 0.6)},                            # paw
    ]
    leg = metaball_mesh(name, "fur", elems, res=0.02, origin=(x, y, LEG_TOP))
    # flat sole: clamp anything below the ground
    for v in leg.data.vertices:
        if v.co.z + LEG_TOP < 0.0:
            v.co.z = -LEG_TOP

meshes = [o for o in scene.objects if o.type == "MESH"]
deps = bpy.context.evaluated_depsgraph_get()
info = {}
for ob in meshes:
    me = ob.evaluated_get(deps).to_mesh()
    me.calc_loop_triangles()
    info[ob.name] = {"tris": len(me.loop_triangles), "origin": list(ob.location), "colour": list(COL[ob.data.materials[0].name])}
    ob.evaluated_get(deps).to_mesh_clear()
print("[BEAR] parts", len(meshes), "tris total", sum(v["tris"] for v in info.values()),
      "max", max(v["tris"] for v in info.values()))
with open(os.path.join(out_dir, "bear_parts.json"), "w") as f:
    json.dump(info, f, indent=1)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "Bear.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "Bear.glb"), export_format="GLB", export_apply=True)

# ---- preview renders
scene.render.engine = "BLENDER_EEVEE"
world = bpy.data.worlds.new("W")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)
scene.world = world
for nm, en, rx, rz in (("Sun", 3.5, 50, -35), ("Fill", 1.3, 60, 150), ("Rim", 1.5, 120, 0)):
    l = link(bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN")))
    l.data.energy = en
    l.rotation_euler = (math.radians(rx), 0, math.radians(rz))
scene.render.resolution_x, scene.render.resolution_y = 900, 700
scene.view_settings.view_transform = "Standard"
cam = link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
scene.camera = cam
cam.data.lens = 50
for tag, loc in (("front34", (-2.6, -3.4, 1.9)), ("side", (4.2, -0.1, 1.0)), ("back34", (2.6, 3.0, 2.4))):
    cam.location = loc
    d = Vector((0, -0.15, 0.75)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out_dir, f"preview_bear_{tag}.png")
    bpy.ops.render.render(write_still=True)
print("[BEAR] done ->", out_dir)
