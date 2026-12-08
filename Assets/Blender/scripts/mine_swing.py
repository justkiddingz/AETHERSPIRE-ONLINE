"""
Mining swing (2026-12-07), preview for approval: two-handed overhead pickaxe strike, 1 swing = 1.0 s (10 swings per ore),
impact at phase HIT = 0.62 where the ore flashes red and shakes. Real R15 character (class_idle_common).
Run inside Blender (GUI): scene "Idle_MineSwing" (looping). Output: Assets/Blender/ClassIdles/idle_mineswing.lua
"""
import os, math

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
exec(open(os.path.join(SCR, "class_idle_common.py"), encoding="utf-8").read(), globals())

HIT = 0.62
ORE_DIST = 6.0      # studs from the character to the ore centre (the game stands the miner here)
RF, LF = (0.55, 0.35, -22, 0), (-0.55, -0.45, 10, 0)

# phase, root pos, root rot, waist, neck, right hand, handle direction, leading tip direction, ease into this key
KEYS = (
    (0.00, (0.0, -0.38, 0.0), (-4, 0, 0), (-8, 0, 0), (-6, 0, 0), (0.12, 0.55, -1.10), (0, 0.55, -0.83), (0, -0.83, -0.55), "smooth"),
    (0.28, (0.0, -0.32, 0.06), (3, -6, 0), (4, -8, 0), (-4, 6, 0), (0.22, 1.20, -0.95), (0, 0.98, -0.18), (0, 0.18, -0.98), "smooth"),
    (0.46, (0.0, -0.28, 0.14), (9, -10, 0), (12, -14, 0), (-12, 10, 0), (0.15, 1.52, -0.52), (0.05, 0.55, 0.83), (0, 0.83, -0.55), "out"),
    (0.52, (0.0, -0.28, 0.15), (10, -10, 0), (13, -14, 0), (-13, 10, 0), (0.15, 1.54, -0.50), (0.05, 0.50, 0.86), (0, 0.86, -0.50), "smooth"),
    (0.57, (0.0, -0.34, 0.02), (0, -5, 0), (-3, -6, 0), (-8, 4, 0), (0.18, 1.30, -1.00), (0, 0.86, -0.50), (0, -0.50, -0.86), "in"),
    (HIT, (0.0, -0.55, -0.12), (-12, 0, 0), (-20, 4, 0), (-4, -2, 0), (0.10, 0.35, -1.20), (0, 0.15, -0.99), (0, -0.99, -0.15), "in"),
    (0.72, (0.0, -0.51, -0.08), (-10, 0, 0), (-17, 3, 0), (-5, -2, 0), (0.11, 0.52, -1.15), (0, 0.30, -0.95), (0, -0.95, -0.30), "out"),
    (1.00, (0.0, -0.38, 0.0), (-4, 0, 0), (-8, 0, 0), (-6, 0, 0), (0.12, 0.55, -1.10), (0, 0.55, -0.83), (0, -0.83, -0.55), "smooth"),
)
EASE = {"smooth": lambda p: p * p * (3 - 2 * p), "in": lambda p: p * p, "out": lambda p: 1 - (1 - p) ** 2}
HOLD = dict(grip=(0, 1.15, 0), shaft=(0, 1, 0), forearm=(-1, 0, 0))


def swing_pose(ph):
    ph = ph % 1.0
    for a, b in zip(KEYS, KEYS[1:]):
        if ph <= b[0]:
            w = EASE[b[8]]((ph - a[0]) / (b[0] - a[0]))
            break
    mix = [tuple(x + (y - x) * w for x, y in zip(a[i], b[i])) for i in range(1, 8)]
    root, rrot, waist, neck, hand, head, edge = mix
    d = Vector(head).normalized()
    origin = Vector(hand) - d * HOLD["grip"][1]          # item origin = the butt of the handle
    return {"root": (root, rrot), "waist": waist, "neck": neck, "rf": RF, "lf": LF,
            "Rhold": (tuple(origin), tuple(d), edge), "Lon": -0.62, "rpole": (1, -0.7, 0.25), "lpole": (-1, -0.7, 0.1)}


# ---- pickaxe + ore props from mine_kit (built in a throwaway scene)
kit = {"__name__": "minekit_helpers"}
src = open(os.path.join(SCR, "mine_kit.py"), encoding="utf-8").read().split("# ---- row of ores")[0]
src = src.replace("""else 'NAME = "MineKit"'""", """else 'NAME = "MineSwingParts"'""")
exec(src, kit)
parts_scene = kit["scene"]


def baked(build, *args, **kw):
    """run a mine_kit builder and return its objects with their transforms baked into the mesh (metres, at the origin)"""
    before = set(parts_scene.collection.objects)
    build(*args, **kw)
    bpy.context.window.scene = parts_scene
    bpy.context.view_layer.update()
    out = [o for o in parts_scene.collection.objects if o not in before and o.type == "MESH"]
    for o in out:
        o.data.transform(o.matrix_world)
        o.modifiers.clear()
        o.matrix_world = Matrix.Identity(4)
    return out


old = bpy.data.collections.get("MinePick")
if old:
    bpy.data.collections.remove(old)
pick_coll = bpy.data.collections.new("MinePick")
for o in baked(kit["pickaxe"], (0, 0, 0), 0.0, 1.0):
    pick_coll.objects.link(o)
    parts_scene.collection.objects.unlink(o)
ORE = kit["ORES"]["sky"]
ores = {False: baked(kit["ore_node"], 0, 0, ORE[0], ORE[1], key="sky"),
        True: baked(kit["ore_node"], 0, 0, ORE[0], ORE[1], hit=True, key="sky")}

spec = IdleSpec("MineSwing", "Mining swing", 1.0, 50, swing_pose, holdR=HOLD, meshesR=("MinePick",),
                camera=((19.0, -4.2, 5.0), (0.0, -3.0, 2.8), 52))
move = run_idle(spec)
scn = bpy.context.window.scene

# ore in front of the character: shakes and flashes red on every impact
base = to_bl(T(0, GROUND_Y, -ORE_DIST)).translation
nframes = scn.frame_end
hit_f = round(HIT * spec.length * FPS)
for hit, objs in ores.items():
    for o in objs:
        me = o.data
        me.transform(Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(S_M, 4))
        o.name = "MineOre_" + ("hit" if hit else "ok")
        parts_scene.collection.objects.unlink(o)
        scn.collection.objects.link(o)
        for f in range(nframes + 1):
            since = (f - hit_f) % nframes
            flashing = since < 8
            shake = 0.22 * (1 - since / 16) * math.sin(since * 2.4) if since < 16 else 0.0
            o.location = base + Vector((shake, shake * 0.4, 0))
            o.keyframe_insert("location", frame=f)
            o.hide_viewport = o.hide_render = flashing != hit
            o.keyframe_insert("hide_viewport", frame=f)
            o.keyframe_insert("hide_render", frame=f)
scn.frame_end = nframes - 1
bpy.data.scenes.remove(parts_scene)
print("MINE SWING ready", scn.name, "frames", scn.frame_end + 1, "hit frame", hit_f)
