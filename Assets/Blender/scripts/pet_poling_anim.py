"""
Aetherspire Online - Peach Poling pet: IDLE / WALK (hop) / PICKUP (loot) animations (user 2026-12-10).
Rig = a few named nodes (all later become code-driven transforms in Roblox, same idea as the slime / monsters):
  Poling_Root     translation + pitch/roll/yaw (pitch pivots on the front-bottom / back-bottom edge so the jelly never sinks into the floor)
  Poling_Squash   scale (sz, sx = sy = 1/sqrt(sz), pivot = ground centre) : body, face, strap, blush
  Eyes            blink / happy squint = scale Z of every Eye* part
  Leaf_Node       sprout wobble (rot X / Y)
  BagFrame>BagSwing   satchel swings only AWAY from the skin (never into it) + a width/height pulse (never into the skin)
  CharmSwing      the coin charm on its chain
  PickupCoin      preview prop only (in game the real loot flies to the bag)
Clips on one timeline: Idle 1-48 (loop) | Walk 60-92 (2 hops, loop) | Pickup 110-142 | IdleB 150-206 (happy wiggle, alternates with Idle).
  Hearts (user 2026-12-10): 4 small hearts that rise and fade around the pet, a loose 48-frame loop (code-driven in game, not part of the clips).
Panel: 3D view > N > tab "Poling": one Play button per move + Play all, camera view, solid shading.
Run in Blender: exec(open(path).read()). Also writes Assets/Blender/Pet/poling_clips.json (the key data).
"""
import bpy, bmesh, math, os, json
from mathutils import Vector, Quaternion, Euler

_src = open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\pet_poling_A.py", encoding="utf-8").read()
exec(_src.split("build_A(-2.2")[0])  # helpers + palette + build_A (this also clears the scene)

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Pet"
FPS = 24
scene = bpy.context.scene
scene.name = "Poling_Anim"
scene.render.fps = FPS

# ------------------------------------------------------------------ build the pet and split it into rig nodes
R = build_A(0.0, 0.0, "Poling_Root")
R.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
T = Vector(R["bagT"])
BQ = Quaternion(R["bagQ"])
CP = Vector(R["charmP"])
kids = [o for o in R.children]


def empty(name, parent, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type, e.empty_display_size = "PLAIN_AXES", 0.08
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent
    e.location = loc
    return e


def adopt(ob, parent):
    bpy.context.view_layer.update()
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()


squash = empty("Poling_Squash", R)
leaf_node = empty("Leaf_Node", squash, (0.0, 0.05, 0.93))
bag_frame = empty("BagFrame", squash, tuple(T))
bag_frame.rotation_mode = "QUATERNION"
bag_frame.rotation_quaternion = BQ
bag_swing = empty("BagSwing", bag_frame)
charm_swing = empty("CharmSwing", bag_swing, tuple(BQ.inverted() @ (CP - T)))
bpy.context.view_layer.update()

eyes = []
for o in kids:
    n = o.name
    if n.startswith(("Stem", "LeafL", "LeafR")):
        adopt(o, leaf_node)
    elif n.startswith(("ChainLink", "Charm")):
        adopt(o, charm_swing)
    elif n.startswith(("Satchel", "Clasp")) or n == "Stitch" or n.startswith("Stitch."):
        adopt(o, bag_swing)
    else:
        adopt(o, squash)
        if n.startswith("Eye"):
            eyes.append((o, o.scale.z))
print("rig:", len(kids), "parts, eyes", len(eyes))

# preview-only loot coin
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=36, radius1=0.10, radius2=0.10, depth=0.022)
coin = from_bm(bm, "PickupCoin")
bpy.context.scene.collection.objects.link(coin)
coin.data.materials.append(mat(P["gold"], 0.3, 0.7))
for p_ in coin.data.polygons:
    p_.use_smooth = True
coin.location, coin.scale = (0, -0.84, 0.10), (0, 0, 0)

# ------------------------------------------------------------------ clip data (sparse keys; t in frames)
REST = dict(z=0, y=0, pitch=0, roll=0, yaw=0, sz=1, lx=0, ly=0, bo=0, bx=0, ps=0, cx=0, cy=0, eye=1)
GROUPS = {
    "root": ("z", "y", "pitch", "roll", "yaw"), "sq": ("sz",), "leaf": ("lx", "ly"), "bag": ("bo", "bx", "ps"),
    "chm": ("cx", "cy"), "eye": ("eye",),
}
IDLE = [
    (0, {}), (14, dict(sz=1.04, ly=7, lx=3, bo=0.6, cx=-8, roll=1.2)), (24, dict(sz=1.0, ly=0, lx=0, bo=0, cx=0, roll=0)),
    (30, dict(eye=1)), (32, dict(eye=0.1)), (35, dict(eye=1)),
    (38, dict(sz=0.96, ly=-6, lx=-3, bo=0.2, cx=10, roll=-1.2)), (48, {}),
]
IDLE_B = [  # the second idle: a happy wiggle (two little bounces, squinty ^ ^ eyes, head tilt left / right, leaf + satchel + charm swing)
    (0, {}),
    (5, dict(sz=0.80, lx=8, bo=1.0)),
    (10, dict(sz=1.15, z=0.20, roll=6, yaw=10, eye=0.22, lx=-18, ly=10, bo=5, cx=-20)),
    (15, dict(sz=0.86, z=0.0, roll=6, yaw=10, eye=0.22, lx=12, ly=0, bo=0.5, cx=10)),
    (19, dict(sz=0.80, roll=0, yaw=0, lx=6, bo=1.0)),
    (24, dict(sz=1.18, z=0.24, roll=-6, yaw=-10, eye=0.22, lx=18, ly=-10, bo=5, cx=20)),
    (29, dict(sz=0.86, z=0.0, roll=-6, yaw=-10, eye=0.22, lx=-10, ly=0, bo=0.5, cx=-10)),
    (36, dict(sz=1.04, z=0.02, roll=0, yaw=0, eye=1, lx=6, bo=1.5, cx=-6)),
    (44, dict(sz=0.98, lx=-3, bo=0.4, cx=4)),
    (52, {}),
]
HOP = [  # 2026-12-10: higher hops (peak 0.30 -> 0.52), a deeper squat before the jump and a longer stretch in the air
    (0, dict(sz=0.92)),
    (3, dict(sz=0.72, lx=12, bo=1.0)),
    (5, dict(sz=1.28, z=0.10, pitch=9, lx=20, bo=7, cx=24)),
    (8, dict(sz=1.12, z=0.52, pitch=3, lx=-6, bo=3, cx=6, ly="S")),
    (11, dict(sz=1.16, z=0.20, pitch=-5, lx=-24, bo=10, cx=-28)),
    (13, dict(sz=0.70, z=0.0, pitch=0, lx=26, bo=0, cx=26)),
]
WALK = []
for hop in range(2):
    sign = 1 if hop == 0 else -1
    for t, d in HOP:
        d = dict(d)
        if d.get("ly") == "S":
            d["ly"] = 6 * sign
        WALK.append((hop * 16 + t, d))
WALK.append((32, dict(sz=0.92)))
PICK = [
    (0, {}),
    (4, dict(sz=0.80, pitch=-6, lx=10, bo=1.5)),
    (8, dict(sz=1.15, pitch=20, y=-0.06, lx=-20, bo=4)),
    (11, dict(sz=0.86, pitch=26, y=-0.08, eye=0.45, lx=-8, bo=2)),
    (15, dict(sz=1.10, pitch=6, y=-0.02, eye=1, lx=5, bo=1)),
    (21, dict(sz=0.90, pitch=0, y=0, ps=0.15, bo=14, bx=4, cx=30, eye=0.9, lx=0)),
    (24, dict(sz=1.10, z=0.16, eye=0.18, lx=-12, bo=3, ps=0, bx=0, cx=-25)),
    (28, dict(sz=0.86, z=0, eye=0.18, lx=14, bo=6, cx=18)),
    (32, {}),
]
CLIPS = {"Idle": (1, IDLE), "Walk": (60, WALK), "Pickup": (110, PICK), "IdleB": (150, IDLE_B)}
SPAN = {"Idle": (1, 48), "Walk": (60, 92), "Pickup": (110, 142), "IdleB": (150, 202)}


def root_loc(z, y, pitch):
    th = math.radians(pitch)
    fy = -0.5 if pitch >= 0 else 0.5  # pivot on the front-bottom (nose down) or back-bottom (lean back) edge
    return (0.0, y + fy - fy * math.cos(th), z - fy * math.sin(th))


def key_all(ob, path, frame, idx=-1):
    ob.keyframe_insert(path, index=idx, frame=frame)


for name, (f0, keys) in CLIPS.items():
    for i, (t, d) in enumerate(keys):
        f = f0 + t
        full = (i == 0 or i == len(keys) - 1)
        use = {g: full or any(k in d for k in fs) for g, fs in GROUPS.items()}
        v = dict(REST)
        v.update(d)
        if use["root"]:
            R.location = root_loc(v["z"], v["y"], v["pitch"])
            R.rotation_euler = (math.radians(v["pitch"]), math.radians(v["roll"]), math.radians(v["yaw"]))
            key_all(R, "location", f)
            key_all(R, "rotation_euler", f)
        if use["sq"]:
            s = 1.0 / math.sqrt(v["sz"])
            squash.scale = (s, s, v["sz"])
            key_all(squash, "scale", f)
        if use["leaf"]:
            leaf_node.rotation_euler = (math.radians(v["lx"]), math.radians(v["ly"]), 0)
            key_all(leaf_node, "rotation_euler", f)
        if use["bag"]:
            bag_swing.rotation_euler = (math.radians(v["bx"]), math.radians(-max(v["bo"], -1.0)), 0)
            bag_swing.scale = (1.0, 1.0 + v["ps"], 1.0 + v["ps"])
            key_all(bag_swing, "rotation_euler", f)
            key_all(bag_swing, "scale", f)
        if use["chm"]:
            charm_swing.rotation_euler = (math.radians(v["cx"]), math.radians(v["cy"]), 0)
            key_all(charm_swing, "rotation_euler", f)
        if use["eye"]:
            for o, bz in eyes:
                o.scale.z = bz * v["eye"]
                key_all(o, "scale", f, 2)

# loot coin (preview prop): hidden outside Pickup, flies to the satchel top
scene.frame_set(110 + 21)
bpy.context.view_layer.update()
bag_world = bag_frame.matrix_world.translation.copy()
CK = [
    (1, (0, -0.84, 0.10), 0.0, 0), (109, (0, -0.84, 0.10), 0.0, 0), (110, (0, -0.84, 0.10), 1.0, 0), (121, (0, -0.84, 0.10), 1.0, 0),
    (124, (0.05, -0.70, 0.60), 1.0, 360), (128, (0.42, -0.40, 1.00), 0.9, 540), (131, tuple(bag_world), 0.25, 720),
    (132, tuple(bag_world), 0.0, 720), (143, tuple(bag_world), 0.0, 720),
]
for f, loc, sc_, rx in CK:
    coin.location = loc
    coin.scale = (sc_ * 1.5, sc_ * 1.5, sc_ * 1.5)  # a bigger prop so the pickup reads in the viewer
    coin.rotation_euler = (math.radians(rx), 0, 0)
    key_all(coin, "location", f)
    key_all(coin, "scale", f)
    key_all(coin, "rotation_euler", f)

scene.frame_set(1)

# ------------------------------------------------------------------ floating hearts (few, small, soft): 4 hearts in a 48-frame loop
HEART_CYCLE, HEART_PHASES, HEART_ANGLES = 48, (0, 12, 24, 36), (35, 150, 215, 320)


def heart_mesh():
    bm = bmesh.new()
    pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append(bm.verts.new((x / 34.0, 0, (y + 2.0) / 34.0)))
    bm.faces.new(pts)
    bmesh.ops.solidify(bm, geom=bm.faces[:] + bm.edges[:] + bm.verts[:], thickness=0.30)
    me = bpy.data.meshes.new("HeartMesh")
    bm.to_mesh(me)
    bm.free()
    return me


heart_mat = mat((1.0, 0.36, 0.58), 0.25, 0.0)
try:
    _b = next(n for n in heart_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for _k in ("Emission Color", "Emission"):
        if _k in _b.inputs:
            _b.inputs[_k].default_value = (*lin((1.0, 0.36, 0.58)), 1)
            break
    if "Emission Strength" in _b.inputs:
        _b.inputs["Emission Strength"].default_value = 0.9
except Exception:
    pass
for hi, (ph, ang0) in enumerate(zip(HEART_PHASES, HEART_ANGLES)):
    h = bpy.data.objects.new(f"Heart{hi}", heart_mesh())
    bpy.context.scene.collection.objects.link(h)
    h.data.materials.append(heart_mat)
    for pl in h.data.polygons:
        pl.use_smooth = True
    bev = h.modifiers.new("Bev", "BEVEL")
    bev.width, bev.segments = 0.012, 3
    h.rotation_euler = (0, 0, math.radians(22))  # faces the viewer camera
    for f in range(1, 206, 2):
        u = ((f - 1 + ph) % HEART_CYCLE) / HEART_CYCLE
        ang = math.radians(ang0 + 28 * u)
        r = 0.80 + 0.06 * math.sin(2 * math.pi * u)
        h.location = (r * math.cos(ang), r * math.sin(ang) * 0.55 - 0.1, 0.45 + 1.0 * u)
        s = 0.17 * (math.sin(math.pi * u) ** 1.5)
        h.scale = (s, s, s)
        key_all(h, "location", f)
        key_all(h, "scale", f)

# key data for the later Roblox port
with open(os.path.join(OUT, "poling_clips.json"), "w") as fh:
    json.dump({"fps": FPS, "rest": REST, "groups": {k: list(v) for k, v in GROUPS.items()},
               "clips": {n: {"length": SPAN[n][1] - SPAN[n][0], "loop": n != "Pickup", "keys": [[t, d] for t, d in ks]} for n, (_, ks) in CLIPS.items()},
               "hearts": {"cycle": HEART_CYCLE, "phases": list(HEART_PHASES), "angles": list(HEART_ANGLES), "radius": 0.80, "rise": 1.0, "base": 0.45, "size": 0.17}},
              fh, indent=1)

# ------------------------------------------------------------------ stage (viewer + check renders)
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=3.2, fill_type="NGON", location=(0, 0, -0.002))
floor = bpy.context.object
floor.name = "Floor"
floor.data.materials.append(mat((0.55, 0.62, 0.82), 0.9))
w = scene.world or bpy.data.worlds.new("World")
scene.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (*lin((0.70, 0.76, 0.92)), 1)
bg.inputs["Strength"].default_value = 0.6


def area(name, loc, energy, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, col
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0.5)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


area("Key", (-6.0, -6.0, 8.0), 650, 5.0, (1.0, 0.96, 0.9))
area("Fill", (6.0, -6.0, 3.5), 150, 6.0, (0.85, 0.92, 1.0))
area("Rim", (2.0, 7.0, 4.5), 500, 3.0, (0.8, 0.9, 1.0))
cd = bpy.data.cameras.new("Cam")
cd.type = "ORTHO"
cd.ortho_scale = 3.3
cam = bpy.data.objects.new("Cam", cd)
bpy.context.scene.collection.objects.link(cam)
az = math.radians(22)  # the camera orbits to the pet's right-front so the satchel shows (same view as the concept)
cam.location = (10.0 * math.sin(az), -10.0 * math.cos(az), 4.2)
cam.rotation_euler = (Vector((0, 0, 0.62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.view_settings.view_transform = "Standard"
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass

# ------------------------------------------------------------------ viewing panel (N > "Poling"): one button per move
LABELS = [("Idle", "Idle 1 (calm)"), ("IdleB", "Idle 2 (happy wiggle)"), ("Walk", "Walk (higher hops)"), ("Pickup", "Pick up loot")]


class POLING_OT_play(bpy.types.Operator):
    bl_idname = "poling.play"
    bl_label = "Play move"
    move: bpy.props.StringProperty(default="Idle")

    def execute(self, context):
        sc = bpy.data.scenes["Poling_Anim"]
        context.window.scene = sc
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        a, b = (1, 202) if self.move == "All" else SPAN[self.move]
        sc.frame_start, sc.frame_end = a, b
        sc.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class POLING_PT_panel(bpy.types.Panel):
    bl_label = "Poling: pet moves"
    bl_idname = "POLING_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Poling"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.4
        for key, label in LABELS:
            col.operator("poling.play", text=label, icon="PLAY").move = key
        col.separator()
        col.operator("poling.play", text="Play all", icon="PLAY").move = "All"
        self.layout.label(text="Space = pause")


for old_name in ("POLING_PT_panel", "POLING_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (POLING_OT_play, POLING_PT_panel):
    bpy.utils.register_class(cls)

scene.sync_mode = "FRAME_DROP"
scene.frame_start, scene.frame_end = SPAN["Idle"]
for area_ in bpy.context.window_manager.windows[0].screen.areas:
    if area_.type == "VIEW_3D":
        space = area_.spaces.active
        space.region_3d.view_perspective = "CAMERA"
        space.shading.type = "SOLID"
        space.shading.color_type = "MATERIAL"
        space.overlay.show_overlays = False
        space.show_region_ui = True
        for region in area_.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Poling"
                except Exception:
                    pass
print("Poling animations ready")


# ------------------------------------------------------------------ contact sheets (Eevee, small) rendered one frame per timer tick
CHECK = {"idle": [1, 15, 25, 39], "idleb": [155, 160, 164, 169, 174, 179, 186], "walk": [60, 63, 65, 68, 71, 73], "pickup": [110, 118, 125, 131, 138]}
CHECK_DIR = os.path.join(OUT, "anim_check")
os.makedirs(CHECK_DIR, exist_ok=True)
for fn in os.listdir(CHECK_DIR):
    os.remove(os.path.join(CHECK_DIR, fn))
_queue = [(k, f) for k, fs in CHECK.items() for f in fs]
scene.render.resolution_x, scene.render.resolution_y = 360, 330


def _tick():
    if not _queue:
        open(os.path.join(CHECK_DIR, "DONE"), "w").write("ok")
        return None
    k, f = _queue.pop(0)
    scene.frame_set(f)
    scene.render.filepath = os.path.join(CHECK_DIR, f"{k}_{f:03d}.png")
    bpy.ops.render.render(write_still=True)
    return 0.3


bpy.app.timers.register(_tick, first_interval=1.0)
