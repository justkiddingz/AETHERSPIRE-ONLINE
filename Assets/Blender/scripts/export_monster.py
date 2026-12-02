"""
Export a monster built with monster_lib.py for Roblox (user 2026-12-02: Floor 1 monsters "import all at once").
  * <Scene>.glb       : the FIRST variant at rest (hidden expression / prop parts at full scale), one object per part,
                        origin at its bounding-box centre, named "<Scene>__<Part>" (Studio strips the prefix)
  * <scene>_parts.json: per part centre/size (Blender metres, relative to the variant root) + colour key, and the
                        sRGB palette of every variant -> Studio builds the 3 coloured variant templates
  * <scene>_clips.lua : BAKED ANIMATION - every frame of the Blender clips, sampled per motion group (an object with its
                        own keys; children ride with it) as a delta transform already in ROBLOX axes
                        (Blender (x, y, z) -> Roblox (-x, z, y), metres; the client multiplies positions by StudsPerMetre).
                        Plus stepped visibility for parts keyed to scale 0/1 (X eyes, the thrown rock...).
The client (MonsterVisualClient "Baked" visuals) plays the same frames as Blender - no hand-ported pose tables.
Usage:  EXPORT_SCENE = "Sproutling"; exec(open(r"<repo>/Assets/Blender/scripts/export_monster.py", encoding="utf-8").read())
"""
import bpy, json, os
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SC = EXPORT_SCENE
OUT = os.path.join(REPO, "Assets", "Blender", "Monsters", SC)
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes[SC]
bpy.context.window.scene = sc
variants = [c.name[len(SC) + 1:] for c in sc.collection.children if c.name.startswith(SC + "_")]
FIRST = variants[0]
col = bpy.data.collections[f"{SC}_{FIRST}"]
root = bpy.data.objects[f"{FIRST}_Root"]
meshes = [o for o in col.objects if o.type == "MESH"]
STEP = 3  # matches the in-game MonsterClips modules (compact format below)
END = max(200, sc.frame_end)  # 200 = the 4 standard clips; later frames = extra clips (e.g. Rotboar Charge)
FRAMES = list(range(1, END + 1, STEP))
for _f in (200, END):  # Death_end must be an exact key (death holds there), and the last frame
    if _f not in FRAMES:
        FRAMES.append(_f)
FRAMES.sort()


def local_basis(o):
    q = o.rotation_euler.to_quaternion() if o.rotation_mode != "QUATERNION" else o.rotation_quaternion
    return Matrix.LocRotScale(o.location, q, Vector((1, 1, 1)))


def world_noscale(o):
    """world matrix with every scale forced to 1 (parts keyed to scale 0 for hiding)"""
    if o.parent is None:
        return local_basis(o)
    return world_noscale(o.parent) @ o.matrix_parent_inverse @ local_basis(o)


R_INV = None


def rel(o):
    return R_INV @ world_noscale(o)


# ---------- which objects move on their own (have location / rotation animation)
sc.frame_set(1)
R_INV = world_noscale(root).inverted()
snap = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in col.objects}
animated, scaled = set(), set()
for f in range(1, END + 1, 3):
    sc.frame_set(f)
    for o in col.objects:
        l0, r0, s0 = snap[o.name]
        if (o.location - l0).length > 1e-5 or (Vector(o.rotation_euler) - Vector(r0)).length > 1e-5:
            animated.add(o.name)
        if abs(o.scale.x - s0.x) > 1e-4:
            scaled.add(o.name)


def group_of(o):
    while o is not None and o.name != root.name:
        if o.name in animated:
            return o
        o = o.parent
    return None


part = lambda o: o.name.split("_", 1)[1]
groups = {}
for o in meshes:
    g = group_of(o)
    if g is not None:
        groups[part(g)] = g

# ---------- rest template (frame 1 = rest for every clip)
sc.frame_set(1)
tmp = bpy.data.collections.new(f"{SC}_Export")
sc.collection.children.link(tmp)
meta, objs = {}, []
rest_g = {name: rel(g) for name, g in groups.items()}
for o in meshes:
    name = part(o)
    me = o.data.copy()
    me.transform(rel(o))
    vs = [v.co for v in me.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c = (lo + hi) / 2
    me.transform(Matrix.Translation(-c))
    me.name = f"{SC}__{name}"
    ob = bpy.data.objects.new(f"{SC}__{name}", me)
    ob.location = c
    tmp.objects.link(ob)
    objs.append(ob)
    g = group_of(o)
    meta[name] = {"c": [round(x, 4) for x in c], "s": [round(x, 4) for x in (hi - lo)], "col": o.get("col"),
                  "g": part(g) if g else None, "tris": sum(len(p.vertices) - 2 for p in me.polygons)}

cols = {}
for V in variants:
    cols[V] = {}
    for m in bpy.data.materials:
        if m.name.startswith(f"{SC}_{V}_"):
            key = m.name[len(f"{SC}_{V}_"):]
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            lin = bsdf.inputs["Base Color"].default_value
            cols[V][key] = [round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4) for x in lin[:3]]
            cols[V][key + "@glow"] = bsdf.inputs["Emission Strength"].default_value > 0.5

for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    o.select_set(True)
glb = os.path.join(OUT, f"{SC}.glb")
_gl = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, use_active_scene=True,
           export_animations=False, export_yup=True)
try:  # no vertex colours: Roblox renders COLOR_0 wrongly (black / missing faces on the facet_lib monsters, 2026-12-02)
    bpy.ops.export_scene.gltf(**_gl, export_vertex_color="NONE")
except TypeError:
    bpy.ops.export_scene.gltf(**_gl, export_colors=False)
with open(os.path.join(OUT, f"{SC.lower()}_parts.json"), "w") as f:
    json.dump({"parts": meta, "colors": cols, "variants": variants}, f, indent=1)
for o in objs:
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)

# ---------- bake the clips (delta of each motion group vs rest, Roblox axes)
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # Blender -> Roblox axes (proper rotation, det +1)


def to_rbx(D):
    t = D.to_translation()
    R = C @ D.to_3x3().normalized() @ C.transposed()
    q = R.to_quaternion()
    tr = C @ t
    return [round(tr.x, 4), round(tr.y, 4), round(tr.z, 4), round(q.x, 4), round(q.y, 4), round(q.z, 4), round(q.w, 4)]


keys = {name: [] for name in groups}
for f in FRAMES:
    sc.frame_set(f)
    for name, g in groups.items():
        keys[name].append(to_rbx(rel(g) @ rest_g[name].inverted()))
vis = {}
for o in meshes:
    if o.name in scaled:
        track, last = [], None
        for f in range(1, END + 1):
            sc.frame_set(f)
            v = o.scale.x > 0.5
            if v != last:
                track.append((f, v))
                last = v
        vis[part(o)] = track
sc.frame_set(1)

marks = {m.name: m.frame for m in sc.timeline_markers}
L = [f"-- generated (export_monster.py, compact): key = x,y,z,qx,qy,qz (qw = +sqrt(1-...)), Roblox axes, metres; frames 1+{STEP}k (+{END})",
     "return {", f"\tName = \"{SC}\", Step = {STEP}, Frames = {{ {', '.join(str(f) for f in FRAMES)} }},",
     "\tMarkers = { " + ", ".join(f"{k} = {v}" for k, v in sorted(marks.items(), key=lambda kv: kv[1])) + " },",
     "\tParts = { " + ", ".join(f"[\"{n}\"] = \"{m['g']}\"" for n, m in meta.items() if m["g"]) + " },",
     "\tVisibility = {"]
for n, tr in vis.items():
    L.append(f"\t\t[\"{n}\"] = {{ " + ", ".join(f"{{ {f_}, {'true' if v else 'false'} }}" for f_, v in tr) + " },")
L.append("\t},")
L.append("\tGroups = {")
def compact(k):
    x, y, z, qx, qy, qz, qw = k
    if qw < 0:  # same rotation, qw >= 0 so the client can rebuild it as +sqrt(1 - ...)
        qx, qy, qz = -qx, -qy, -qz
    return ",".join(f"{round(v, 3) + 0:g}" for v in (x, y, z, qx, qy, qz))


for name, ks in keys.items():
    L.append(f"\t\t[\"{name}\"] = \"" + "|".join(compact(k) for k in ks) + "\",")
L.append("\t},")
L.append("}")
with open(os.path.join(OUT, f"{SC.lower()}_clips.lua"), "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print(f"[EXPORT {SC}]", glb, len(meta), "parts", sum(m["tris"] for m in meta.values()), "tris | groups", list(groups),
      "| hidden-keyed", list(vis), "| variants", variants)
