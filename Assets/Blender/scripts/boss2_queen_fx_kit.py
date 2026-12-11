"""
Aetherspire Online - Floor 2 boss MIST WING QUEEN: the effect MESH KIT for the game (user 2026-12-11 approved the Blender preview
boss2_queen_fx.py: "ผ่าน"). Same shapes as the preview, authored at UNIT size in studs so QueenFXClient scales them per use
(MeshPart.Size). Front = -Y (Roblox -Z), up = +Z (Roblox +Y). Open shapes get two skins / thickness (Roblox meshes are one-sided).
Exports Boss2Rework/Export/QueenFX.glb + queen_fx_kit.json {name: {size: [x,y,z] Roblox, c: [x,y,z] bbox centre, Roblox origin space}}.
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss2_queen_fx_kit.py", encoding="utf-8").read(), {})
"""
import bpy, math, os, json, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
V = Vector
rad = math.radians
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_sphinx_fx.py"), encoding="utf-8").read()
exec(_src[_src.index("# ---------------------------------------------------------------- mesh builders"):
          _src.index("# ---------------------------------------------------------------- object + material")], globals())
_k = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_sphinx_fx_kit.py"), encoding="utf-8").read()
exec(_k[_k.index("def rune2"):_k.index("def curtain2")], globals())
_q = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_queen_fx.py"), encoding="utf-8").read()
exec(_q[_q.index("def petal"):_q.index("def arc_wall")], globals())
OUT = os.path.join(REPO, "Assets", "Blender", "Boss2Rework", "Export")
SCN = "Boss2QueenFXKit"


def wall2(name, ang, n=28, rows=4, thick=0.012):
    """unit standing wind wall: radius 1, height 1, lower at both ends; two skins"""
    vs, fs = [], []
    for side in (0, 1):
        for j in range(rows + 1):
            v = j / rows
            for i in range(n + 1):
                u = i / n
                t = rad(-ang / 2 + ang * u)
                r = 1.0 + (thick if side else 0)
                env = math.sin(math.pi * u) ** 0.5
                vs.append(V((math.sin(t) * r, -math.cos(t) * r, v * (0.35 + 0.65 * env))))
    per = (n + 1) * (rows + 1)
    for side in (0, 1):
        o = side * per
        for j in range(rows):
            for i in range(n):
                q = o + j * (n + 1) + i
                f = [q, q + 1, q + n + 2, q + n + 1]
                fs.append(f[::-1] if side == 0 else f)
    return me_from(name, vs, fs)


def kit():
    return {
        "Silk": arc_band("Silk", 1.0, 0.012, 100, 0.006, n=28),
        "SilkIn": arc_band("SilkIn", 1.0, 0.009, 80, 0.006, n=24),
        "SilkGlow": arc_band("SilkGlow", 1.0, 0.05, 90, 0.002, n=24),
        "Wall": wall2("Wall", 83),
        "WallEdge": arc_band("WallEdge", 1.0, 0.012, 81, 0.004, n=28),
        "Petal": petal("Petal", 1.0, 0.55, 0.03, cup=0.1),
        "Orb": orb("Orb", 1.0, seed=3),
        "Shard": shard("Shard", 1.0, 0.25),
        "Star6": corona("Star6", 0.22, 0.1, 6, 0.78, 0.03, seed=11),
        "Ring": rune2("Ring", 1.0, 0.02, 0, 0, 0, 0),
        "Halo": rune2("Halo", 1.0, 0.025, 16, 0.12, 0.07, 0.012),
        "Spear": blade("Spear", 1, 1, 1, 0, 0.2),
        "Moon": crescent("Moon", 0.58, 1.0, 200, 0.05, n=30),
    }


def build():
    scn = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    meta, obs = {}, []
    for name, me in kit().items():
        ob = bpy.data.objects.new(name, me)
        scn.collection.objects.link(ob)
        obs.append(ob)
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        mn, mx = V((min(xs), min(ys), min(zs))), V((max(xs), max(ys), max(zs)))
        c, s = (mn + mx) / 2, mx - mn
        meta[name] = {"size": [round(s.x, 5), round(s.z, 5), round(s.y, 5)], "c": [round(-c.x, 5), round(c.z, 5), round(c.y, 5)]}
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "QueenFX.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, use_active_scene=True,
                              export_materials="NONE")
    json.dump(meta, open(os.path.join(OUT, "queen_fx_kit.json"), "w"), indent=1)
    return path, meta


if not globals().get("KIT_HELPERS_ONLY"):
    p, m = build()
    print(p, len(m), "pieces")
