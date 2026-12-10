"""
Flat per-face colours for the cleaned-up TripoSG cat TG_LowPoly (15k triangles, flat shading) - low-poly look, colours from the cream tabby turnaround
(blue eyes, pink inner ears, tan forehead stripes / ear backs / tail tip, gold collar + blue gem, pink nose).
Needs TG_LowPoly with scale applied (local frame: floor Z = z - zmin, cat faces -Y, +X = the cat's right side as seen from the front camera's left).
Colours are written as a face-corner colour attribute "Col" (Vertex Color material LP_Mat), so Roblox export later = bake / vertex colours.
"""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

o = bpy.data.objects["TG_LowPoly"]
me = o.data
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
zmin = co[:, 2].min()
Z = lambda z: z - zmin


def srgb(c):
    return [(x / 255.0) ** 2.2 for x in c]


C = dict(cream=(240, 226, 192), cream2=(232, 214, 176), tan=(222, 176, 96), tan2=(206, 156, 78), pink=(238, 156, 156), eye=(52, 122, 214), eyeDark=(18, 38, 104),
         eyeHi=(255, 255, 255), nose=(222, 138, 140), gold=(208, 158, 62), gem=(70, 170, 232), pad=(222, 196, 160))

bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm)
cen = np.array([f.calc_center_median()[:] for f in bm.faces]); nor = np.array([f.normal[:] for f in bm.faces])
cz = cen[:, 2] - zmin

# ---- landmarks measured on the mesh
head_pts = co[(co[:, 2] - zmin > 0.55) & (co[:, 1] < 0.15)]
face_y = head_pts[:, 1].min()
hx = float(np.median(head_pts[:, 0]))
tail_m = (cz > 0.42) & (cen[:, 1] > 0.25)
tail_z = cz[tail_m]
tail_top = tail_z.max() if tail_m.any() else 1.0
print("face front y", round(face_y, 3), "head centre x", round(hx, 3), "tail faces", int(tail_m.sum()), "tail top", round(tail_top, 3))


def front_point(x, zrel):
    hit = bvh.ray_cast(Vector((x, -2.0, zrel + zmin)), Vector((0, 1, 0)))
    return hit[0] if hit[0] is not None else Vector((x, face_y, zrel + zmin))


rnd = random.Random(5)
col = np.tile(np.array(C["cream"], float), (len(cen), 1))
# soft vertical shading: slightly warmer / darker toward the floor
t = np.clip(cz / 1.0, 0, 1)[:, None]
col = col * (0.90 + 0.10 * t)

# tan: forehead band, ear backs, back stripe, tail upper part, cheek tufts, paw backs
head_f = (cz > 0.56) & (cen[:, 1] < 0.2) & (~tail_m)
fore = head_f & (cz > 0.80) & (cz < 0.93) & (np.abs(cen[:, 0] - hx) < 0.17) & (nor[:, 1] < 0.4)
col[fore] = C["tan"]
ears = (cz > 0.82) & (np.abs(cen[:, 0] - hx) > 0.14) & (cen[:, 1] < 0.2) & (~tail_m)
inner = ears & (nor[:, 1] < -0.02)
outer = ears & (nor[:, 1] >= -0.02)
col[outer] = C["tan"]
col[inner] = C["pink"]
back = (cz > 0.42) & (cz < 0.62) & (cen[:, 1] > 0.0) & (cen[:, 1] < 0.4) & (nor[:, 2] > 0.35) & (~tail_m)
col[back & (np.abs(cen[:, 0] - hx) < 0.12)] = C["tan"]
col[tail_m & (cz > tail_top - 0.22)] = C["tan"]
col[tail_m & (cz > tail_top - 0.08)] = C["cream"]                       # white tail tip like the ref
# feet: slightly darker cream, toes read
col[(cz < 0.07)] = C["pad"]

# ---- face parts conformed on the front surface
def region(mask_fn, color, extra=None):
    m = mask_fn
    if extra is not None:
        m = m & extra
    col[m] = color
    return int(m.sum())


front = (nor[:, 1] < -0.1)


def on_front(x, zrel, depth=0.07):
    fy = front_point(x, zrel).y
    return front & (cen[:, 1] < fy + depth)

for sx in (-1, 1):
    ex, ez = hx + sx * 0.102, 0.73
    p = front_point(ex, ez)
    d = np.sqrt(((cen[:, 0] - ex) / 0.068) ** 2 + ((cz - ez) / 0.078) ** 2)
    fr = on_front(ex, ez)
    ne = region(d < 1.0, C["eye"], fr)
    region(d < 0.5, C["eyeDark"], fr)
    # highlight: faces near the upper-left of each eye
    dh = np.sqrt(((cen[:, 0] - (ex - 0.022)) / 0.017) ** 2 + ((cz - (ez + 0.03)) / 0.017) ** 2)
    region(dh < 1.0, C["eyeHi"], fr)
    print("eye faces", sx, ne)
# nose + mouth line
nd = np.sqrt(((cen[:, 0] - hx) / 0.034) ** 2 + ((cz - 0.62) / 0.028) ** 2)
print("nose faces", region(nd < 1.0, C["nose"], on_front(hx, 0.62)))
# collar band + gem
band = (cz > 0.475) & (cz < 0.525) & (cen[:, 1] < 0.12) & (np.abs(cen[:, 0] - hx) < 0.3) & (~tail_m)
print("collar faces", region(band, C["gold"]))
gd = np.sqrt(((cen[:, 0] - hx) / 0.04) ** 2 + ((cz - 0.38) / 0.05) ** 2)
print("gem faces", region(gd < 1.0, C["gem"], on_front(hx, 0.38, 0.06)))

# ---- per-face lightness jitter (faceted look) + write the face-corner colour attribute
jit = np.array([1.0 + (rnd.random() - 0.5) * 0.10 for _ in range(len(cen))])[:, None]
colf = np.clip(col * jit, 0, 255)
if "Col" in me.color_attributes:
    me.color_attributes.remove(me.color_attributes["Col"])
ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
for p in me.polygons:
    c = srgb(colf[p.index]); rgba = (c[0], c[1], c[2], 1.0)
    for li in p.loop_indices:
        ca.data[li].color = rgba
mat = bpy.data.materials.get("LP_Mat")
if not mat:
    mat = bpy.data.materials.new("LP_Mat"); mat.use_nodes = True
    b = next(nn for nn in mat.node_tree.nodes if nn.type == "BSDF_PRINCIPLED")
    vc = mat.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    mat.node_tree.links.new(vc.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.55
me.materials.clear(); me.materials.append(mat)
bm.free()
print("painted", len(cen), "faces")
