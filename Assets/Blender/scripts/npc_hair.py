"""
Village NPC hair rebuilt with the new lock technique (user 2026-12-07). Preview only: scene "NPCHair" shows, for each
NPC, OLD (left) next to NEW (right) in one row. Smith = spiky hair pressed under the goggle strap, Merchant = low
ponytail tucked into the hat, Vault Keeper = side swept. Run inside Blender; render() writes Assets/Blender/Hair/npc_*.png
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
HSET = {"HSET_NO_RUN": True, "__name__": "hair_set"}
exec(open(os.path.join(SCR, "hair_set.py"), encoding="utf-8").read(), HSET)


def smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(y, lo, hi, fade=0.09):
    """1 inside [lo, hi], fading to 0 over `fade` outside"""
    return smooth01(1 - max(lo - y, y - hi, 0.0) / fade)


def clamp_to(p, xmax, zmin, zmax, w):
    if w <= 0:
        return
    p.x += (max(-xmax, min(xmax, p.x)) - p.x) * w
    p.z += (max(zmin, min(zmax, p.z)) - p.z) * w


def smith_hair():
    J, m = HSET["rng"](31), HSET["spiky"]()
    side, spike, lk = HSET["side"], HSET["spike"], HSET["lk"]
    for phi in (-150, -112, -78, 78, 112, 150, 180):                              # thicker crown behind the strap
        a = math.radians(phi)
        d = Vector((math.sin(a) * 0.7, 0.75, -math.cos(a) * 0.7 + 0.35))
        spike(m, phi + J(6), 0.58, d, 0.50 + J(0.07), 0.17, bend=(0, 0.05, 0.08))
    for phi, dx, h in ((-34, -0.30, 0.50), (-6, -0.06, 0.58), (22, 0.20, 0.52), (46, 0.40, 0.44)):   # quiff over the goggles
        spike(m, phi, 0.64, (dx, 0.85, -0.30), h, 0.19, bend=(dx * 0.1, -0.02, 0.22))
    for sx in (-1, 1):                                                            # temples + sideburns below the strap
        side(m, sx, 34, 0.66, 66, 0.46, 74, 0.10, 76, -0.30, 0.13, flick=0.14)
        side(m, sx, 60, 0.62, 92, 0.40, 108, 0.08, 120, -0.28, 0.14, flick=0.16)
    for p in m.v:
        clamp_to(p, 0.70, -0.69, 0.75, inside(p.y, 0.29, 0.43))                  # the strap presses the hair down
        if abs(p.x) < 0.50 and p.z < -0.69:                                       # fringe passes UNDER the goggles
            p.z += (-0.69 - p.z) * inside(p.y, 0.17, 0.55, 0.12)
    for p0, p1, y1, w in ((-4, 3, 0.04, 0.075), (-48, -62, 0.00, 0.10), (46, 58, 0.04, 0.10)):
        lk(m, [(p0, 0.20, -0.02), ((p0 + p1) / 2, 0.16, 0.09), (p1, y1, 0.12)], w, n=9, root=0.8)   # locks poking out under the goggles
    return m


def merchant_hair():
    J, m = HSET["rng"](21), HSET["Mesh"]()
    HSET["HS"]["skull_cap"](m, back=-0.34)
    HSET["_pulled_back"](m, J, 180, 0.12)
    HSET["roots"](m, 0.0, reach=30, drop=0.45, w=0.14)
    HSET["fringe"](m, J, ((-54, 0.12, 0.12), (-34, 0.26, 0.12), (-12, 0.30, 0.10), (6, 0.16, 0.08), (26, 0.27, 0.12),
                          (50, 0.18, 0.12)))
    HSET["_frame_locks"](m, -0.85, wave=4)
    HSET["tail"](m, J, HSET["surf"](180, 0.12, 0.10), (0, 0.12, 1), 1.75, n_locks=13, spread=0.20, w=0.18, curl=0.16)
    for p in m.v:                                                                 # everything above the brim stays in the crown
        clamp_to(p, 0.62, -0.60, 0.66, smooth01((p.y - 0.44) / 0.13))
    return m


def vault_hair():
    m = HSET["side_swept"]()
    side = HSET["side"]
    side(m, 1, 36, 0.665, 60, 0.52, 74, 0.18, 80, -0.28, 0.13, flick=0.10)        # the thin (parting) side gets body
    side(m, 1, 52, 0.66, 88, 0.46, 104, 0.10, 118, -0.30, 0.15, flick=0.12)
    side(m, -1, 30, 0.665, 74, 0.52, 96, 0.14, 112, -0.30, 0.14, flick=0.12)
    return m


NEW = {"Smith": smith_hair, "Merchant": merchant_hair, "Vault": vault_hair}

# ---------------------------------------------------------------- the NPCs (their own scripts, built into scene NPCHair)
NS = {}
src = open(os.path.join(SCR, "town_npcs.py"), encoding="utf-8").read().replace('"GT1_SCENE": "TownNPC"', '"GT1_SCENE": "NPCHair"')
exec(src[:src.index("# ================================================================ build")], NS)
vs = open(os.path.join(SCR, "town_npc_vault.py"), encoding="utf-8").read()
a = vs.index("VAULT_OFF = globals()")                       # skip its header (it would reload town_npcs.py)
b = vs.index("# ================================================================ build (own scene objects")
exec("import math\nfrom mathutils import Matrix\n" + vs[a:b], NS)
bpy.context.window.scene = NS["sc"]
old_hair = NS["hair"]


def hair_mesh_split(m):
    """consistent normals on the whole mesh, then (points, faces) per material"""
    me = bpy.data.meshes.new("nh_tmp")
    me.from_pydata([Vector(p) for p in m.v], [], m.f)
    for poly, k in zip(me.polygons, m.m):
        poly.material_index = k
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    out = []
    for k in (0, 1):
        used, pts, faces = {}, [], []
        for f in bm.faces:
            if f.material_index != k:
                continue
            idx = []
            for v in f.verts:
                if v.index not in used:
                    used[v.index] = len(pts)
                    pts.append(v.co.copy())
                idx.append(used[v.index])
            faces.append(idx)
        out.append((pts, faces))
    bm.free()
    bpy.data.meshes.remove(me)
    return out


def new_hair(tag, style, tint, off):
    head = NS["HEAD"]
    for k, (pts, faces) in enumerate(hair_mesh_split(NEW[tag]())):
        if not faces:
            continue
        col = tuple(c / 255 * (1.0 if k == 0 else 0.8) for c in tint)
        mm = NS["mat"]("%s_NHair%d" % (tag, k), col, rough=0.42)
        NS["NPCB"].setdefault((tag, "Head", mm.name), [mm, [], False])[1].append(
            ([p + head for p in pts], faces, None))


GROUP, PAIR = 10.0, 4.4
FIGS = (("Smith", "smith"), ("Merchant", "merchant"), ("Vault", "vault_keeper"))
for i, (tag, fn) in enumerate(FIGS):
    for j, (label, hf) in enumerate((("old", old_hair), ("new", new_hair))):
        off = (i * GROUP + j * PAIR, 0.0, 0.0)
        before = set(NS["COLL"].objects)
        NS["hair"] = hf
        NS["NPCB"].clear()
        NS[fn](off)
        NS["npc_flush"](tag, off)
        made = set(NS["COLL"].objects) - before
        for o in made:
            o["fig"] = i * 2 + j
            o["pivot"] = off[0]
            if "NHair" in o.name:                      # ridges stay crisp, the rest smooth
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.normal_update()
                for f in bm.faces:
                    f.smooth = True
                for e in bm.edges:
                    e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(22))
                bm.to_mesh(o.data)
                bm.free()
        NS["label"]("%s %s" % (tag, label.upper()), (off[0], 0, 6.4), 0.42,
                    NS["mat"]("nh_lbl_" + label, (0.9, 0.9, 0.95) if label == "old" else (1.0, 0.78, 0.25), glow=1.0))
NS["K"]["setup_world"]()
_scn = NS["sc"]
if _scn.camera is None:
    _cam = bpy.data.objects.new("NH_cam", bpy.data.cameras.new("NH_cam"))
    _scn.collection.objects.link(_cam)
    _scn.camera = _cam
if not any(o.type == "LIGHT" for o in _scn.collection.all_objects):
    for _nm, _rot, _e in (("key", (50, 0, -35), 3.2), ("fill", (70, 0, 55), 1.2), ("rim", (60, 0, 165), 2.0)):
        _l = bpy.data.objects.new("NH_" + _nm, bpy.data.lights.new("NH_" + _nm, "SUN"))
        _l.data.energy = _e
        _l.rotation_euler = tuple(math.radians(v) for v in _rot)
        _scn.collection.objects.link(_l)


def render(name="npc_front", yaw=0, head_only=True):
    scn = NS["sc"]
    bpy.context.window.scene = scn
    objs = [o for o in scn.collection.all_objects if "fig" in o]
    R = Matrix.Rotation(math.radians(yaw), 4, "Z")
    base = {o: o.matrix_world.copy() for o in objs}
    for o in objs:
        c = Vector((o["pivot"], 0, 0))
        o.matrix_world = Matrix.Translation(c) @ R @ Matrix.Translation(-c) @ base[o]
    cam = scn.camera
    cam.data.type = "ORTHO"
    head_z = NS["HEAD"].y + NS["GROUND"]
    cam.data.ortho_scale = GROUP * len(FIGS)
    cam.location = ((len(FIGS) - 1) * GROUP / 2 + PAIR / 2, -40, head_z - (0.5 if head_only else 1.6))
    cam.rotation_euler = (math.radians(90), 0, 0)
    scn.render.resolution_x, scn.render.resolution_y = (2400, 480) if head_only else (2400, 800)
    scn.render.filepath = os.path.join(HSET["OUT"], name + ".png")
    bpy.ops.render.render(write_still=True)
    for o in objs:
        o.matrix_world = base[o]
    return scn.render.filepath


def export():
    """the 3 new NPC hair meshes -> Assets/Blender/Hair/NPCHair.glb (head-local, 'main' + 'dark', like hair_export.py)"""
    import json
    scn = bpy.data.scenes.new("NPCHairExport")
    plain = HSET["HS"]["mat"]("HX_grey", (200, 200, 200))
    info = {}
    for tag, fn in NEW.items():
        info[tag] = {}
        for k, (pts, faces) in enumerate(hair_mesh_split(fn())):
            if not faces:
                continue
            part = "main" if k == 0 else "dark"
            lo = Vector([min(p[i] for p in pts) for i in range(3)])
            hi = Vector([max(p[i] for p in pts) for i in range(3)])
            c = (lo + hi) / 2
            me = bpy.data.meshes.new("N__%s__%s" % (tag, part))
            me.from_pydata([(-(p.x - c.x), p.z - c.z, p.y - c.y) for p in pts], [], faces)   # det +1: winding kept
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.normal_update()
            for f in bm.faces:
                f.smooth = True
            for e in bm.edges:
                e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(22))
            bmesh.ops.triangulate(bm, faces=list(bm.faces))
            tris = len(bm.faces)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(plain)
            ob = bpy.data.objects.new(me.name, me)
            ob.location = (-c.x, c.z, c.y)
            scn.collection.objects.link(ob)
            info[tag][part] = {"c": [round(c.x, 4), round(c.y, 4), round(c.z, 4)], "tris": tris}
    glb = os.path.join(HSET["OUT"], "NPCHair.glb")
    with bpy.context.temp_override(scene=scn, view_layer=scn.view_layers[0]):
        bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_scene=True, use_selection=False,
                                  export_apply=True, export_animations=False, export_cameras=False, export_lights=False)
    json.dump(info, open(os.path.join(HSET["OUT"], "NPCHair_parts.json"), "w"), separators=(",", ":"))
    for ob in list(scn.collection.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.scenes.remove(scn)
    return info
