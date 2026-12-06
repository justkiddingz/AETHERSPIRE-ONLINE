"""
Aetherspire Online - REAL SPEAR + REAL ARROW VFX meshes (user 2026-12-05: "the spear's VFX mesh looks like an arrow, the bow's skill VFX does not look
like arrows - use the spear's for the bow, and fix the spear's").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/spear_arrow_fx_kit.py", encoding="utf-8").read())
Exports  Assets/Blender/SpearSkillFX/SpearHeadFX.glb  (FX_SpSpear, FX_SpSpearFlat)
         Assets/Blender/BowFX/ArrowFX.glb             (FX_Arrow, FX_ArrowFlat, FX_ArrowHead)
Authored in STUDS, long axis +Z (-> Roblox +Y, use alongY), tip +Z. Flat silhouettes lie in the XZ plane (normal Y).

Why the old ones read wrong: the spear's FX_SpLance was a thin needle shaft with a small leaf head and THREE TAIL FINS = an arrow with fletching;
the bow's skill FX were feathers / quills / barbs = no arrow anywhere. Now each weapon owns its own silhouette:
  SPEAR  (heavy, 10 long):  chunky round shaft (r 0.13) with a grip wrap, a COLLAR with two side lugs, a big willow-LEAF head 2.9 long (widest 1.56),
                            a butt cap with a short spike. NO fins, no feathers.
  ARROW  (light, 9 long):   hair-thin shaft (r 0.06), a small barbed BROADHEAD (diamond with swept-back barbs, 1.5 long, 0.84 wide), a nock,
                            THREE swept FLETCHING vanes at the tail.
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT_SPEAR = os.path.join(REPO, "Assets", "Blender", "SpearSkillFX", "SpearHeadFX.glb")
OUT_ARROW = os.path.join(REPO, "Assets", "Blender", "BowFX", "ArrowFX.glb")
SC = "SpearArrowFX"

scn = bpy.data.scenes.get(SC) or bpy.data.scenes.new(SC)
bpy.context.window.scene = scn
for cn in ("SpearArrow_New", "SpearArrow_Old"):
    old = bpy.data.collections.get(cn)
    if old:
        for ob in list(old.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(old)
coll = bpy.data.collections.new("SpearArrow_New")
scn.collection.children.link(coll)


def mat(name, rgb, emit=1.4):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
            break
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


M_SPEAR = mat("SA_SpearGreen", (0.43, 0.92, 0.59))
M_ARROW = mat("SA_ArrowBlue", (0.45, 0.75, 1.0))

_slot = [0.0]


def place(name, bm, m, width):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (_slot[0], 0, 0)
    _slot[0] += width
    return ob


def loft(bm, rings):
    """rings = [(z, [(x, y), ...])]; a ring with ONE point is an apex; all other rings must have the same vertex count; capped"""
    vs = []
    for z, pts in rings:
        vs.append([bm.verts.new((p[0], p[1], z)) for p in pts])
    for i in range(len(vs) - 1):
        a, b = vs[i], vs[i + 1]
        n = max(len(a), len(b))
        for k in range(n):
            k2 = (k + 1) % n
            if len(a) == 1:
                bm.faces.new((a[0], b[k2], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[k2], b[0]))
            else:
                bm.faces.new((a[k], a[k2], b[k2], b[k]))
    if len(vs[0]) > 1:
        bm.faces.new(list(reversed(vs[0])))
    if len(vs[-1]) > 1:
        bm.faces.new(vs[-1])


def ring8(rx, ry, n=8):
    return [(rx * math.cos(2 * math.pi * k / n), ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def prism_xz(bm, pts, t, y0=0.0, tx=0.0):
    """closed prism of a polygon in the XZ plane (x, z), thickness t centred on y0; tx shifts x (for fins on a rotated frame)"""
    lo = [bm.verts.new((x + tx, y0 - t / 2, z)) for x, z in pts]
    hi = [bm.verts.new((x + tx, y0 + t / 2, z)) for x, z in pts]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    n = len(pts)
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((lo[k], lo[k2], hi[k2], hi[k]))


# ======================================================================================= SPEAR
SP = 0.13  # shaft radius
rings = [
    (0.0, [(0.0, 0.0)]),                       # butt spike tip
    (0.35, ring8(0.07, 0.07)),
    (0.65, ring8(0.19, 0.19)),                 # butt cap
    (1.0, ring8(SP, SP)),
    (3.5, ring8(SP, SP)),
    (3.62, ring8(0.19, 0.19)),                 # grip wrap
    (4.4, ring8(0.19, 0.19)),
    (4.52, ring8(SP, SP)),
    (6.3, ring8(SP, SP)),
    (6.45, ring8(0.26, 0.26)),                 # collar
    (6.95, ring8(0.26, 0.26)),
    (7.05, ring8(0.16, 0.16)),                 # neck
    (7.2, ring8(0.22, 0.10)),                  # leaf head: socket -> shoulder -> widest -> point
    (7.7, ring8(0.62, 0.17)),
    (8.15, ring8(0.78, 0.20)),                 # widest
    (8.95, ring8(0.50, 0.14)),
    (9.6, ring8(0.20, 0.07)),
    (10.0, [(0.0, 0.0)]),                      # tip
]
bm = bmesh.new()
loft(bm, rings)
# two small side lugs at the collar (a spear, not an arrow)
prism_xz(bm, [(0.2, 6.55), (0.78, 6.95), (0.2, 7.05)], 0.07)
prism_xz(bm, [(-0.2, 6.55), (-0.2, 7.05), (-0.78, 6.95)], 0.07)
place("FX_SpSpear", bm, M_SPEAR, 4)

# flat silhouette (afterimages)
bm = bmesh.new()
outline = [(0.0, 0.0), (0.19, 0.65), (0.13, 1.0), (0.13, 6.3), (0.26, 6.45), (0.26, 6.55), (0.78, 6.95), (0.26, 7.05), (0.26, 7.15),
           (0.62, 7.7), (0.78, 8.15), (0.50, 8.95), (0.0, 10.0), (-0.50, 8.95), (-0.78, 8.15), (-0.62, 7.7), (-0.26, 7.15), (-0.26, 7.05),
           (-0.78, 6.95), (-0.26, 6.55), (-0.26, 6.45), (-0.13, 6.3), (-0.13, 1.0), (-0.19, 0.65)]
prism_xz(bm, outline, 0.05)
place("FX_SpSpearFlat", bm, M_SPEAR, 4)

# ======================================================================================= ARROW
AR = 0.06
bm = bmesh.new()
loft(bm, [
    (0.0, ring8(0.10, 0.10, 6)),               # nock
    (0.18, ring8(0.10, 0.10, 6)),
    (0.30, ring8(AR, AR, 6)),
    (7.45, ring8(AR, AR, 6)),
    (7.55, ring8(0.10, 0.07, 6)),              # socket into the head
    (7.70, ring8(0.10, 0.05, 6)),
    (7.78, ring8(0.42, 0.045, 6)),             # broadhead: barbs swept back, widest right behind the point
    (8.0, ring8(0.36, 0.05, 6)),
    (8.5, ring8(0.20, 0.035, 6)),
    (9.0, [(0.0, 0.0)]),                       # tip
])
# three fletching vanes, 120 deg apart, swept (cut-away) trailing edge
for ang in (90, 210, 330):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    tx, ty = -sa * 0.02, ca * 0.02
    prof = [(0.05, 0.42), (0.40, 0.58), (0.58, 1.2), (0.56, 1.9), (0.34, 2.45), (0.05, 2.15)]
    lo = [bm.verts.new((ca * r - tx, sa * r - ty, z)) for r, z in prof]
    hi = [bm.verts.new((ca * r + tx, sa * r + ty, z)) for r, z in prof]
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    n = len(prof)
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((lo[k], lo[k2], hi[k2], hi[k]))
place("FX_Arrow", bm, M_ARROW, 3)

# flat silhouette
bm = bmesh.new()
outline = [(0.0, 0.0), (0.10, 0.18), (0.40, 0.58), (0.58, 1.2), (0.56, 1.9), (0.34, 2.45), (0.06, 2.15), (0.06, 7.55), (0.10, 7.7),
           (0.42, 7.78), (0.36, 8.0), (0.20, 8.5), (0.0, 9.0), (-0.20, 8.5), (-0.36, 8.0), (-0.42, 7.78), (-0.10, 7.7), (-0.06, 7.55),
           (-0.06, 2.15), (-0.34, 2.45), (-0.56, 1.9), (-0.58, 1.2), (-0.40, 0.58), (-0.10, 0.18)]
prism_xz(bm, outline, 0.04)
place("FX_ArrowFlat", bm, M_ARROW, 3)

# the broadhead alone (impact pins / stuck arrows), 1.6 long, tip +Z
bm = bmesh.new()
loft(bm, [
    (0.0, ring8(0.09, 0.09, 6)),
    (0.15, ring8(0.10, 0.05, 6)),
    (0.30, ring8(0.42, 0.045, 6)),
    (0.55, ring8(0.36, 0.05, 6)),
    (1.05, ring8(0.20, 0.035, 6)),
    (1.55, [(0.0, 0.0)]),
])
place("FX_ArrowHead", bm, M_ARROW, 2)

# ======================================================================================= export, then old ones for comparison
os.makedirs(os.path.dirname(OUT_SPEAR), exist_ok=True)
os.makedirs(os.path.dirname(OUT_ARROW), exist_ok=True)


def export(names, path):
    for o in list(bpy.context.view_layer.objects):
        try:
            o.select_set(False)
        except Exception:
            pass
    objs = [coll.objects[n] for n in names]
    saved = {o.name: o.location.copy() for o in objs}
    for o in objs:
        o.location = (0, 0, 0)
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_cameras=False, export_lights=False, use_active_scene=True)
    for o in objs:
        o.location = saved[o.name]
        o.select_set(False)


export(["FX_SpSpear", "FX_SpSpearFlat"], OUT_SPEAR)
export(["FX_Arrow", "FX_ArrowFlat", "FX_ArrowHead"], OUT_ARROW)
print("[SPEAR/ARROW FX]", [(o.name, len(o.data.polygons)) for o in coll.objects])

old = bpy.data.collections.new("SpearArrow_Old")
scn.collection.children.link(old)
x0 = -10.0
for sn, names in (("SpearSkillFX", ("FX_SpLance",)), ("BowFX2", ("FX_Feather", "FX_Quill", "FX_BarbHook"))):
    s = bpy.data.scenes.get(sn)
    if not s:
        continue
    for nm in names:
        src = s.objects.get(nm)
        if src is None:
            continue
        o = src.copy()
        o.data = src.data.copy()
        o.name = "OLD_" + nm
        o.location = (x0, 3.0, 0)
        old.objects.link(o)
        x0 += 2.5

