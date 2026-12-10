"""
Moves the EYES, MOUTH, COLLAR(+gem) and WINGS of the winged TG_LP2 cat (TG_Rig, parts TGP_*) onto the blocky SimpleCat. Grey only.
Run order: pet_simple_cat_build.py -> THIS -> pet_simple_cat_rig.py.   (optional globals: SC_CX)
Parts are copied (the TG cat is untouched) from the TG REST pose, baked into the new meshes (object at origin, verts in world coords),
named SCX_<TGP name>; the blocky cat's own eyes + mouth are deleted (nose is kept). Grey tones only.
"""
import bpy
from mathutils import Vector, Matrix

CX = globals().get("SC_CX", 21.0)
sc = bpy.data.scenes["Poling_Anim"]
col = bpy.data.collections["SimpleCat"]
tg = bpy.data.objects["TG_Rig"]
HB, HEAD_FRONT = 0.44, -0.39          # same as pet_simple_cat_build.py

# ---- remove previous transplant + the blocky cat's own eyes / mouth
for o in list(col.objects):
    if o.name.startswith("SCX_") or o.name in ("SC_EyeL", "SC_EyeR", "SC_EyeLShine", "SC_EyeRShine", "SC_Mouth"):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)

def grey(name, v):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (v, v, v * 1.03, 1)
    b.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (v, v, v * 1.03, 1)
    return m
M = {"body": grey("SC_Grey", 0.58), "light": grey("SC_GreyLight", 0.86), "mid": grey("SC_GreyMid", 0.40),
     "dark": grey("SC_GreyDark", 0.08), "white": grey("SC_GreyWhite", 0.97)}

# ---- read TG parts in REST pose
was = tg.data.pose_position
tg.data.pose_position = "REST"
bpy.context.view_layer.update()
org = tg.matrix_world.translation.copy()
src = {}
for o in tg.children:
    if o.name.startswith("TGP_"):
        src[o.name[4:]] = (o.data, o.matrix_world.copy())
tg.data.pose_position = was
bpy.context.view_layer.update()

def world_bbox(me, mw):
    pts = [mw @ v.co - org for v in me.vertices]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def place(name, xf, mat):
    """xf: function(Vector rel-to-TG-origin) -> Vector in SC world coords (without CX; CX added here)."""
    me0, mw = src[name]
    me = me0.copy()
    for v in me.vertices:
        p = xf(mw @ v.co - org)
        v.co = Vector((CX + p.x, p.y, p.z))
    me.update()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.clear()
    me.materials.append(M[mat])
    ob = bpy.data.objects.new("SCX_" + name, me)
    col.objects.link(ob)
    return ob

made = []
# ---- eyes: each eye group re-centred on the blocky face, scale 1.05, sclera front plane on the flat face
for side, sx in (("L", -1), ("R", 1)):
    a, b = world_bbox(*src["Sclera_" + side])
    c = (a + b) / 2
    target = Vector((sx * 0.145, HEAD_FRONT - 0.002, HB + 0.175))   # sx keeps the TG sign (L = -x)
    S = 1.05
    xf = lambda p, c=c, a=a, t=target, S=S: Vector((t.x + (p.x - c.x) * S, t.y + (p.y - a.y) * S, t.z + (p.z - c.z) * S))
    for n, m in (("Sclera_", "white"), ("Iris_", "mid"), ("Pupil_", "dark"), ("Shine_", "white"), ("Shine2_", "white"), ("Brow_", "dark")):
        made.append(place(n + side, xf, m))

# ---- mouth: the little mouth line, put on the flat face under the (kept) nose
a, b = world_bbox(*src["MouthLine"])
c = (a + b) / 2
xf = lambda p, c=c, a=a: Vector(((p.x - c.x) * 1.2, HEAD_FRONT - 0.002 + (p.y - a.y) * 1.2, HB + 0.045 + (p.z - c.z) * 1.2))   # whisker anchor (unchanged)
MOUTH_S = globals().get("SC_MOUTH_S", 3.2)     # mouth size (user: "a bit bigger")
xfm = lambda p, c=c, a=a: Vector(((p.x - c.x) * MOUTH_S, HEAD_FRONT - 0.002 + (p.y - a.y) * MOUTH_S, HB + 0.038 + (p.z - c.z) * MOUTH_S))
made.append(place("MouthLine", xfm, "dark"))
# whiskers: flatten onto the flat face and fan FORWARD as they go out, so none of them runs back into the cheeks (head box front y=-0.39)
def xf_whisker(p, base=xf):
    q = base(p)
    q.y = HEAD_FRONT - 0.008 - 0.15 * max(0.0, abs(q.x) - 0.04)
    return q
for n in list(src):
    if n.startswith("Whisker_"):
        made.append(place(n, xf_whisker, "white"))

# ---- collar: SQUARE band that follows the blocky body (user 2026-12-10: "not round, square like the cat's body").
# A horizontal rectangular loop hugging the front of the torso, just under the chin (head bottom z=0.44, torso x +-0.2, front y=-0.2).
import bmesh
def rect_loop(name, outer, inner, z0, z1, bevel=0.006):
    (ox0, ox1, oy0, oy1), (ix0, ix1, iy0, iy1) = outer, inner
    bm = bmesh.new()
    def ring(x0, x1, y0, y1, z):
        return [bm.verts.new((CX + x0, y0, z)), bm.verts.new((CX + x1, y0, z)), bm.verts.new((CX + x1, y1, z)), bm.verts.new((CX + x0, y1, z))]
    ob_, ot_ = ring(ox0, ox1, oy0, oy1, z0), ring(ox0, ox1, oy0, oy1, z1)
    ib_, it_ = ring(ix0, ix1, iy0, iy1, z0), ring(ix0, ix1, iy0, iy1, z1)
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new((ot_[k], ot_[k2], it_[k2], it_[k]))      # top
        bm.faces.new((ob_[k2], ob_[k], ib_[k], ib_[k2]))      # bottom
        bm.faces.new((ob_[k], ob_[k2], ot_[k2], ot_[k]))      # outer wall
        bm.faces.new((ib_[k2], ib_[k], it_[k], it_[k2]))      # inner wall
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(M["mid"])
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob
made.append(rect_loop("SCX_Collar", (-0.235, 0.235, -0.235, 0.075), (-0.205, 0.205, -0.205, 0.045), 0.355, 0.432))
# gem + bezel hang from the front bar of the collar (TG gem pieces, scale 1)
GT = lambda p: Vector((p.x, -0.246 + (p.y + 0.419), 0.375 + (p.z + 0.07)))
made.append(place("GemBezel", GT, "light"))
made.append(place("Gem", GT, "white"))

# ---- wings: roots on the shoulders (TG back line z~0 -> blocky back z 0.49), scale 0.95
WS = globals().get("SC_WING_S", 1.35)         # wing size (1.0 = same size as the winged cat's; user: "bigger still")
def xfw(p):                                   # scale about the wing ROOT so the roots stay on the shoulders, then put the root on the blocky back
    sg = 1 if p.x >= 0 else -1
    return Vector((sg * 0.10 + (p.x - sg * 0.09) * WS, 0.04 + (p.y - 0.117) * WS, 0.51 + (p.z + 0.01) * WS))
for n in list(src):
    if n.startswith("Wing"):
        made.append(place(n, xfw, "light" if "Crystal" not in n and "Strut" not in n else "mid"))

# ---- halo ("มง"): the TG halo ring floating over the head, bottom just above the ear tips (ears reach z 0.95)
HS = 0.95
xfh = lambda p: Vector((p.x * HS, -0.17 + (p.y + 0.17) * HS, 1.00 + (p.z - 0.588) * HS))
made.append(place("Halo", xfh, "light"))

print("[SimpleCatTransplant]", len(made), "parts,", sum(len(o.data.polygons) for o in made), "faces; TG pose_position restored to", tg.data.pose_position)
