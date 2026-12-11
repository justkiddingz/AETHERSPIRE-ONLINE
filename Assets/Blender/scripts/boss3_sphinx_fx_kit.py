"""
Aetherspire Online - Floor 3 boss ECLIPSE SPHINX: the effect MESH KIT for the game (user 2026-12-11 approved the Blender preview
boss3_sphinx_fx.py and asked to put it in the game). Same shapes as the preview, authored in STUDS (1 Blender unit = 1 stud on import),
mostly at unit size so SphinxFXClient scales them per use (MeshPart.Size). Front = -Y (Roblox -Z), up = +Z (Roblox +Y).
Exports Boss3Rework/Export/SphinxFX.glb + sphinx_fx_kit.json {name: {size: [x,y,z] Roblox, c: [x,y,z] bbox centre in Roblox origin space}}.
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss3_sphinx_fx_kit.py", encoding="utf-8").read(), {})
"""
import bpy, math, os, random, json
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
V = Vector
rad = math.radians
src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_sphinx_fx.py"), encoding="utf-8").read()
a = src.index("# ---------------------------------------------------------------- mesh builders")
b = src.index("# ---------------------------------------------------------------- object + material")
exec(src[a:b], globals())
OUT = os.path.join(REPO, "Assets", "Blender", "Boss3Rework", "Export")
SCN = "Boss3SphinxFXKit"


def rune2(name, r, th, ticks, l1, l2, w):
    n = 64
    out = [V((math.cos(i * math.tau / n) * (r + th / 2), math.sin(i * math.tau / n) * (r + th / 2), 0)) for i in range(n + 1)]
    inn = [V((math.cos(i * math.tau / n) * (r - th / 2), math.sin(i * math.tau / n) * (r - th / 2), 0)) for i in range(n + 1)]
    me = strip(name + "_r", out, inn, V((0, 0, th * 0.5)))
    vs = [v.co.copy() for v in me.vertices]
    fs = [list(p.vertices) for p in me.polygons]
    bpy.data.meshes.remove(me)
    for k in range(ticks):
        t = k * math.tau / ticks
        d, s = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0))
        L = l1 if k % 2 == 0 else l2
        base = len(vs)
        for z in (th * 0.25, -th * 0.25):
            vs += [d * (r - th / 2) + s * w + V((0, 0, z)), d * (r - th / 2 - L) + s * w + V((0, 0, z)),
                   d * (r - th / 2 - L) - s * w + V((0, 0, z)), d * (r - th / 2) - s * w + V((0, 0, z))]
        fs += [[base, base + 1, base + 2, base + 3], [base + 7, base + 6, base + 5, base + 4]]
        for i in range(4):
            j = (i + 1) % 4
            fs.append([base + i, base + 4 + i, base + 4 + j, base + j])
    return me_from(name, vs, fs)


def curtain2(name, waves=3, amp=0.06, lean=0.22, nx=30, nz=6, thick=0.012):
    """unit sand curtain: width 1 (X), height 1 (Z), bulge along -Y; two skins so it is visible from both sides"""
    vs, fs = [], []
    for side in (0, 1):
        for j in range(nz + 1):
            v = j / nz
            for i in range(nx + 1):
                u = i / nx
                y = -amp * math.sin(u * math.tau * waves) * (0.4 + 0.6 * v) - lean * v * v + (thick if side else 0)
                vs.append(V((-0.5 + u, y, v)))
    per = (nx + 1) * (nz + 1)
    for side in (0, 1):
        o = side * per
        for j in range(nz):
            for i in range(nx):
                q = o + j * (nx + 1) + i
                f = [q, q + 1, q + nx + 2, q + nx + 1]
                fs.append(f if side == 0 else f[::-1])
    return me_from(name, vs, fs)


def helix2(name, n=70):
    """unit sand vortex ribbon with thickness (two skins)"""
    vs, fs = [], []
    for side in (0, 1):
        for i in range(n + 1):
            u = i / n
            t = u * 2.5 * math.tau
            r = 1.0 + (0.21 - 1.0) * u + (0.03 if side else 0)
            c = V((math.cos(t) * r, math.sin(t) * r, 2.5 * u))
            vs += [c, c + V((0, 0, 0.25 * (0.4 + u)))]
    o = 2 * (n + 1)
    for i in range(n):
        fs.append([2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1])
        fs.append([o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2, o + 2 * i])
    return me_from(name, vs, fs)


def kit():
    return {
        "Crescent": crescent("Crescent", 0.74, 1.0, 100, 0.02),
        "CrescentIn": crescent("CrescentIn", 0.6, 0.76, 85, 0.015),
        "Blade28": blade("Blade28", 1, 1, 1, 0, 0.28),
        "Blade20": blade("Blade20", 1, 1, 1, 0, 0.2),
        "Blade12": blade("Blade12", 1, 1, 1, 0, 0.12),
        "Blade08": blade("Blade08", 1, 1, 1, 0, 0.08),
        "Blade50": blade("Blade50", 1, 1, 1, 0, 0.5),
        "Arc": arc_band("Arc", 1.0, 0.03, 18.2, 0.002),
        "Corona14": corona("Corona14", 1.0, 0.1, 14, 0.86, 0.05, seed=3),
        "Corona9": corona("Corona9", 1.0, 0.1, 9, 0.9, 0.07, seed=1),
        "Corona22": corona("Corona22", 1.0, 0.067, 22, 0.96, 0.025, seed=5),
        "Star8": corona("Star8", 0.25, 0.12, 8, 0.75, 0.03, seed=7),
        "Orb": orb("Orb", 1.0, seed=3),
        "Shard": shard("Shard", 1.0, 0.33),
        "CrackA": crack("CrackA", 1.0, 7, 50, 0.045, 0.0),
        "CrackB": crack("CrackB", 1.0, 7, 71, 0.045, 0.0),
        "CrackS": crack("CrackS", 1.0, 4, 43, 0.045, 0.0),
        "Rune": rune2("Rune", 1.0, 0.012, 16, 0.07, 0.04, 0.008),
        "Rune12": rune2("Rune12", 1.0, 0.012, 12, 0.07, 0.04, 0.008),
        "Ring": rune2("Ring", 1.0, 0.02, 0, 0, 0, 0),
        "Curtain": curtain2("Curtain"),
        "Feather": feather("Feather", 1.0, 0.32, 0.02),
        "FeatherE": feather("FeatherE", 1.03, 0.15, 0.025),
        "Helix": helix2("Helix"),
    }


def build():
    scn = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    meta = {}
    obs = []
    for i, (name, me) in enumerate(kit().items()):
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
    path = os.path.join(OUT, "SphinxFX.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, use_active_scene=True,
                              export_materials="NONE")
    json.dump(meta, open(os.path.join(OUT, "sphinx_fx_kit.json"), "w"), indent=1)
    return path, meta


if not globals().get("KIT_HELPERS_ONLY"):
    p, m = build()
    print(p, len(m), "pieces")
