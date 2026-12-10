"""Key art: import COPIES of the real game monster GLBs into the LOGO_KeyArt scene (originals are never touched).
Each monster = one empty 'MON_<id>' at its base centre with all its parts parented; collection 'KEYART_MONSTERS'."""
import bpy, os, logging, collections, io, contextlib
from mathutils import Vector

BASE = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender"
SOURCES = [
    "Floor1Rework/F1Monsters.glb", "Floor2Rework/F2Monsters.glb", "Floor3Rework/F3Monsters.glb",
    "Floor4Rework/F4MonstersV8.glb", "Floor5Rework/F5MonstersV3.glb", "Floor6Rework/F6Monsters.glb",
    "Floor7Rework/F7Monsters.glb", "Boss1Rework/Export/AncientMossback.glb",
]


def _active_collection(name):
    def find(l):
        if l.collection.name == name:
            return l
        for ch in l.children:
            r = find(ch)
            if r:
                return r
    bpy.context.view_layer.active_layer_collection = find(bpy.context.view_layer.layer_collection)


_MATS = {}


def _srgb(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _paint(o):
    """part name 'F1Bear__Body_9E734C' / 'F1Bear__Head_9EFF73_N': suffix = sRGB hex colour, _N = neon (emissive)"""
    base = o.name.split(".")[0]
    toks = base.split("_")
    neon = toks[-1] == "N"
    hx = toks[-2] if neon else toks[-1]
    try:
        r, g, b = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    except Exception:
        r, g, b = 0.6, 0.6, 0.6
    key = (hx, neon)
    m = _MATS.get(key)
    if m is None:
        m = bpy.data.materials.new(f"KA_{hx}{'_N' if neon else ''}")
        m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        col = (_srgb(r), _srgb(g), _srgb(b), 1)
        p.inputs["Base Color"].default_value = col
        p.inputs["Roughness"].default_value = 0.62
        if neon:
            p.inputs["Emission Color"].default_value = col
            p.inputs["Emission Strength"].default_value = 2.2
        _MATS[key] = m
    if o.type == "MESH":
        o.data.materials.clear()
        o.data.materials.append(m)


def import_all(coll_name="KEYART_MONSTERS", skip_existing=True):
    logging.disable(logging.CRITICAL)
    c = bpy.data.collections.get(coll_name)
    done = set(o.name for o in c.objects if o.name.startswith("MON_")) if c else set()
    out = {}
    for rel in SOURCES:
        _active_collection(coll_name)
        before = set(bpy.data.objects.keys())
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, rel))
        new = [bpy.data.objects[n] for n in bpy.data.objects.keys() if n not in before]
        groups = collections.defaultdict(list)
        for o in new:
            groups[o.name.split("__")[0]].append(o)
        for mid, parts in groups.items():
            pts = [o.matrix_world @ Vector(b) for o in parts for b in o.bound_box]
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            e = bpy.data.objects.new("MON_" + mid, None)
            e.empty_display_type = "PLAIN_AXES"
            e.location = ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)
            e["height"] = mx.z - mn.z
            e["width"] = max(mx.x - mn.x, mx.y - mn.y)
            bpy.data.collections[coll_name].objects.link(e)
            from mathutils import Matrix
            inv = Matrix.Translation(-e.location)
            for o in parts:
                o.parent = e
                o.matrix_parent_inverse = inv
                _paint(o)
            out[mid] = (len(parts), round(mx.z - mn.z, 2))
    logging.disable(logging.NOTSET)
    return out
