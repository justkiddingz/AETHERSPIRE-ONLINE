"""
Aetherspire Online - the REAL in-game player character as a Blender mannequin (user 2026-12-02: gear must be sized on
the actual character, no guessed proportions).
Source: ReplicatedStorage.Assets.Character.StandardRig (R15, built from CharacterLook.Description()). The body part
MeshIds were downloaded from Roblox asset delivery (Roblox mesh format v2.00) into Assets/Blender/Character/rbx_mesh/
and every part is scaled to its MeshPart.Size and placed at its CFrame relative to HumanoidRootPart, exactly as in game.
UNITS: 1 Blender unit = 1 stud (gear authored on this mannequin is in studs). Axes: Roblox (X, Y, Z) -> Blender
(-X, Z, Y): front = -Y, up = +Z, feet on Z = 0.
The head mesh (123480233606534) can't be downloaded without a login (HTTP 401) -> until it is exported from Studio,
the head is a box of the exact head size (1.196 x 1.203 x 1.198) named Head_SIZE_ONLY.
make_mannequin(name, location) -> parent empty; parts are named <name>_<Part>.
"""
import os, struct, bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
MESH_DIR = os.path.join(REPO, "Assets", "Blender", "Character", "rbx_mesh")
# Part: (size X, Y, Z in studs, offset from HumanoidRootPart X, Y, Z) - read from Studio 2026-12-02
RIG = {
    "HumanoidRootPart": ((1.4, 1.8, 0.85), (0, 0, 0)),
    "Head": ((1.196, 1.203, 1.198), (0, 1.586, 0)),
    "UpperTorso": ((1.4, 1.44, 0.85), (0, 0.2, 0)),
    "LowerTorso": ((1.4, 0.36, 0.85), (0, -0.8, 0)),
    "LeftUpperArm": ((0.7, 1.052, 0.85), (-1.5, 0.369, 0)), "RightUpperArm": ((0.7, 1.052, 0.85), (1.5, 0.369, 0)),
    "LeftLowerArm": ((0.7, 0.947, 0.85), (-1.5, -0.224, 0)), "RightLowerArm": ((0.7, 0.947, 0.85), (1.5, -0.224, 0)),
    "LeftHand": ((0.7, 0.27, 0.85), (-1.5, -0.85, 0)), "RightHand": ((0.7, 0.27, 0.85), (1.5, -0.85, 0)),
    "LeftUpperLeg": ((0.7, 1.095, 0.85), (-0.5, -1.421, 0)), "RightUpperLeg": ((0.7, 1.095, 0.85), (0.5, -1.421, 0)),
    "LeftLowerLeg": ((0.7, 1.074, 0.85), (-0.5, -2.201, 0)), "RightLowerLeg": ((0.7, 1.074, 0.85), (0.5, -2.201, 0)),
    "LeftFoot": ((0.7, 0.27, 0.85), (-0.5, -2.85, 0)), "RightFoot": ((0.7, 0.27, 0.85), (0.5, -2.85, 0)),
}
ROOT_Z = 2.985  # HumanoidRootPart height above the ground (foot bottom = -2.85 - 0.135)
SKIN = (0.83, 0.62, 0.46)


def rbx_to_bl(v):
    return Vector((-v[0], v[2], v[1]))


def read_mesh_v2(path):
    d = open(path, "rb").read()
    nl = d.index(b"\n")
    assert d[:nl].startswith(b"version 2"), d[:nl]
    o = nl + 1
    hsize, vsize, fsize, nv, nf = struct.unpack_from("<HBBII", d, o)
    o += hsize
    verts = []
    for i in range(nv):
        x, y, z = struct.unpack_from("<3f", d, o + i * vsize)
        verts.append((x, y, z))
    o += nv * vsize
    faces = [struct.unpack_from("<3I", d, o + i * fsize) for i in range(nf)]
    return verts, faces


def part_object(name, part, coll, mat):
    size, off = RIG[part]
    path = os.path.join(MESH_DIR, part + ".mesh")
    me = bpy.data.meshes.new(f"{name}_{part}")
    if os.path.exists(path):
        verts, faces = read_mesh_v2(path)
        lo = [min(v[k] for v in verts) for k in range(3)]
        hi = [max(v[k] for v in verts) for k in range(3)]
        c = [(lo[k] + hi[k]) / 2 for k in range(3)]
        sc_ = [size[k] / max(1e-6, hi[k] - lo[k]) for k in range(3)]   # MeshPart.Size scales the mesh bounds
        bv = [rbx_to_bl(((v[0] - c[0]) * sc_[0], (v[1] - c[1]) * sc_[1], (v[2] - c[2]) * sc_[2])) for v in verts]
        me.from_pydata([tuple(v) for v in bv], [], [tuple(reversed(f)) for f in faces])   # mirrored axis -> flip winding
        label = part
    else:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[2], v.co.z * size[1]))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.12, segments=2, affect="EDGES")
        bm.to_mesh(me)
        bm.free()
        label = part + "_SIZE_ONLY"
    me.update()
    ob = bpy.data.objects.new(f"{name}_{label}", me)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    ob.location = rbx_to_bl(off) + Vector((0, 0, ROOT_Z))
    for p in me.polygons:
        p.use_smooth = False
    return ob


def make_mannequin(name, scene, location=(0, 0, 0), skin=SKIN):
    mat = bpy.data.materials.get("Mannequin_Skin") or bpy.data.materials.new("Mannequin_Skin")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = tuple(((x + 0.055) / 1.055) ** 2.4 for x in skin)
    bsdf.inputs["Base Color"].default_value = (*lin, 1)
    bsdf.inputs["Roughness"].default_value = 0.7
    mat.diffuse_color = (*lin, 1)
    root = bpy.data.objects.new(f"{name}_Mannequin", None)
    root.empty_display_size = 0.5
    scene.collection.objects.link(root)
    for part in RIG:
        if part == "HumanoidRootPart":
            continue
        ob = part_object(name, part, scene.collection, mat)
        ob.parent = root
    root.location = location
    return root
