"""
Colours the SimpleCat (+ transplanted parts) for one colour VARIANT, based on the winged TG cat's three variants (colours sampled from the
TG_LP2 / TG_LP2_White / TG_LP2_Orange vertex colours + the game Config.RobuxShop.Cat colour slots).
Globals (optional): SC_VARIANT = "grey" | "white" | "orange" (default grey);  SC_COLNAME = collection to colour (default "SimpleCat").
Run after build -> transplant -> rig.  Per-variant things: body/head/ear/tail/leg vertex-colour ramps (world z), inner-ear triangle texture,
brow colour. Eyes, nose, mouth, whiskers, collar, wings, halo are the same on every variant (as on the TG cats).
Gradient = "Col" corner colour attribute through one shared material (Color Attribute -> Base Color); Roblox ignores vertex colours.
"""
import bpy
import numpy as np

VARIANT = globals().get("SC_VARIANT", "grey")
COLNAME = globals().get("SC_COLNAME", "SimpleCat")
CX = globals().get("SC_CX", 21.0)
DX = globals().get("SC_DX", 0.0)          # how far this copy sits from the original (rig moved by DX) -> world x of the ears / wings

def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def srgb(r, g, b): return (lin(r), lin(g), lin(b))
def to_s(v): return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055

def mat(name, rgb, emit=None, strength=0.0, rough=0.85, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    else:
        b.inputs["Emission Strength"].default_value = 0.0
    m.diffuse_color = (to_s(rgb[0]), to_s(rgb[1]), to_s(rgb[2]), 1)
    return m

# ---------------------------------------------------------------- variants: world-z ramps (low -> high), sRGB bytes
V = {
 "grey": dict(
    ramps={
      "SC_Head": [(0.44, (56, 58, 68)), (0.62, (86, 89, 100)), (0.77, (118, 122, 136))],
      "SC_Body": [(0.22, (40, 42, 50)), (0.36, (78, 81, 92)), (0.49, (108, 112, 126))],
      "SC_Ear":  [(0.75, (40, 40, 52)), (0.95, (12, 12, 17))],
      "SC_Tail": [(0.36, (50, 52, 60)), (0.60, (20, 20, 27)), (0.79, (8, 8, 11))],
      "SC_Leg":  [(0.00, (8, 8, 11)), (0.064, (12, 12, 16)), (0.10, (30, 31, 37)), (0.23, (62, 64, 74))]},
    inner=[(0.75, (104, 106, 118)), (0.95, (58, 60, 72))], ear_bg=(14, 14, 18), brow=(0.012, 0.012, 0.018)),
 "white": dict(
    ramps={
      "SC_Head": [(0.44, (160, 160, 170)), (0.62, (196, 196, 204)), (0.77, (228, 228, 235))],
      "SC_Body": [(0.22, (150, 150, 160)), (0.36, (206, 206, 213)), (0.49, (230, 230, 235))],
      "SC_Ear":  [(0.75, (62, 62, 66)), (0.95, (22, 22, 26))],
      "SC_Tail": [(0.36, (66, 66, 72)), (0.60, (22, 22, 27)), (0.79, (8, 8, 10))],
      "SC_Leg":  [(0.00, (8, 8, 11)), (0.064, (10, 10, 14)), (0.10, (40, 40, 46)), (0.23, (150, 150, 158))]},
    inner=[(0.75, (150, 150, 160)), (0.95, (84, 84, 94))], ear_bg=(30, 30, 34), brow=(0.012, 0.012, 0.018)),
 "orange": dict(
    ramps={
      "SC_Head": [(0.44, (214, 140, 84)), (0.62, (236, 174, 120)), (0.77, (246, 198, 146))],
      "SC_Body": [(0.22, (224, 142, 72)), (0.36, (238, 168, 102)), (0.49, (247, 192, 130))],
      "SC_Ear":  [(0.75, (214, 212, 212)), (0.95, (170, 168, 172))],
      "SC_Tail": [(0.36, (216, 214, 214)), (0.60, (200, 200, 203)), (0.79, (180, 180, 184))],
      "SC_Leg":  [(0.00, (170, 150, 140)), (0.064, (172, 152, 142)), (0.10, (218, 150, 96)), (0.23, (228, 146, 78))]},
    inner=[(0.75, (238, 176, 160)), (0.95, (206, 138, 126))], ear_bg=(190, 188, 190), brow=(0.97, 0.97, 0.98)),
}
cfg = V[VARIANT]
RAMPS = dict(cfg["ramps"])
RAMPS["SCX_Collar"] = [(0.355, (176, 122, 38)), (0.432, (240, 196, 96))]
TAG = "" if VARIANT == "grey" else "_" + VARIANT

C = {
    "nose":  mat("SCC_Nose",  (0.93, 0.50, 0.55)),
    "sclera": mat("SCC_Sclera", (0.05, 0.19, 0.58)),
    "iris":  mat("SCC_Iris",  (0.28, 0.68, 1.0), (0.2, 0.55, 1.0), 0.35),
    "pupil": mat("SCC_Pupil", (0.015, 0.02, 0.05)),
    "brow":  mat("SCC_Brow" + TAG, cfg["brow"]),
    "shine": mat("SCC_Shine", (1, 1, 1), (1, 1, 1), 2.0),
    "mouth": mat("SCC_Mouth", (0.16, 0.02, 0.05)),
    "gold":  mat("SCC_Gold",  (0.95, 0.66, 0.16), rough=0.35, metal=0.6),
    "gem":   mat("SCC_Gem",   (0.35, 0.92, 0.97), (0.35, 0.95, 1.0), 1.4, rough=0.2),
    "wing":  mat("SCC_Wing",  (1, 1, 1)),
    "whisker": mat("SCC_Whisker", (0.95, 0.95, 0.97)),
    "halo":  mat("SCC_Halo",  (1.0, 0.8, 0.3), (1.0, 0.75, 0.2), 1.2),
}
_w = C["wing"]                      # wings keep the TG feather gradient from the copied "Col" attribute
if not any(n.type == "VERTEX_COLOR" for n in _w.node_tree.nodes):
    _vc = _w.node_tree.nodes.new("ShaderNodeVertexColor"); _vc.layer_name = "Col"
    _bs = next(n for n in _w.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    _w.node_tree.links.new(_vc.outputs["Color"], _bs.inputs["Base Color"])

def vc_mat():
    m = bpy.data.materials.get("SCC_VCol") or bpy.data.materials.new("SCC_VCol")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if not any(n.type == "VERTEX_COLOR" for n in m.node_tree.nodes):
        vc = m.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
        m.node_tree.links.new(vc.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    m.diffuse_color = (0.35, 0.36, 0.40, 1)
    return m
VC = vc_mat()

def setmat(ob, key):
    ob.data.materials.clear(); ob.data.materials.append(C[key])

def ramp_color(stops, z):
    if z <= stops[0][0]: c = stops[0][1]
    elif z >= stops[-1][0]: c = stops[-1][1]
    else:
        for (z0, c0), (z1, c1) in zip(stops, stops[1:]):
            if z0 <= z <= z1:
                f = (z - z0) / (z1 - z0)
                c = tuple(c0[i] + (c1[i] - c0[i]) * f for i in range(3)); break
    return (lin(c[0]), lin(c[1]), lin(c[2]), 1.0)

def paint_ear(ob, me, zs):
    """narrow inner-ear TRIANGLE painted with a generated image on the front face (no extra geometry), uv by world (x, z)."""
    sx = 1 if "EarL" in ob.name else -1
    fr = [pl for pl in me.polygons if pl.normal.y < -0.95]
    wp = [(ob.matrix_world @ me.vertices[vi].co) for pl in fr for vi in pl.vertices]
    xmin, xmax = min(p_.x for p_ in wp), max(p_.x for p_ in wp)
    zmin, zmax = min(p_.z for p_ in wp), max(p_.z for p_ in wp)
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for pl in me.polygons:
        for li in pl.loop_indices:
            w_ = ob.matrix_world @ me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = ((w_.x - xmin) / (xmax - xmin), (w_.z - zmin) / (zmax - zmin))
    tipv = max((me.vertices[vi].co for pl in fr for vi in pl.vertices), key=lambda c: c.z)
    tipu = ((ob.matrix_world @ tipv).x - xmin) / (xmax - xmin)
    cu = (0.5 + tipu) / 2
    INNER_W, INNER_H, INNER_B = 0.30, 0.86, -0.06      # half-width at the base, height, base position (uv); base < 0 = grey reaches the bottom edge
    A = (cu - INNER_W, INNER_B); B_ = (cu + INNER_W, INNER_B); T = (cu + (tipu - 0.5) * 0.35, INNER_B + INNER_H)
    N = 128
    us, vs = np.meshgrid((np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N)
    def edge(P, Q, x, y): return (Q[0] - P[0]) * (y - P[1]) - (Q[1] - P[1]) * (x - P[0])
    d = np.minimum.reduce([edge(A, B_, us, vs), edge(B_, T, us, vs), edge(T, A, us, vs)])
    d = d * (1 if edge(A, B_, T[0], T[1]) > 0 else -1)
    m = np.clip(d / 0.03, 0.0, 1.0)
    lo = np.array(cfg["inner"][0][1]) / 255.0; hi = np.array(cfg["inner"][1][1]) / 255.0
    bg = np.array(cfg["ear_bg"]) / 255.0
    t = ((vs - INNER_B) / INNER_H).clip(0, 1)[..., None]
    gcol = lo[None, None, :] * (1 - t) + hi[None, None, :] * t
    px = bg[None, None, :] * (1 - m[..., None]) + gcol * m[..., None]
    iname = "SCC_EarInner_%s_%s%s" % (COLNAME, "L" if sx == 1 else "R", TAG)
    img = bpy.data.images.get(iname)
    if img: bpy.data.images.remove(img)
    img = bpy.data.images.new(iname, N, N, alpha=False)
    rgba = np.ones((N, N, 4)); rgba[..., :3] = px
    img.pixels = rgba.flatten().tolist()
    img.pack()
    em = bpy.data.materials.get(iname) or bpy.data.materials.new(iname)
    em.use_nodes = True
    nt = em.node_tree
    for n_ in [n_ for n_ in nt.nodes if n_.type == "TEX_IMAGE"]: nt.nodes.remove(n_)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = "Linear"
    bs = next(n_ for n_ in nt.nodes if n_.type == "BSDF_PRINCIPLED")
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.85
    em.diffuse_color = (0.35, 0.36, 0.4, 1)
    me.materials.clear(); me.materials.append(VC); me.materials.append(em)
    for pl in me.polygons:
        pl.material_index = 1 if pl.normal.y < -0.95 else 0

col = bpy.data.collections[COLNAME]
n = 0
for ob in col.objects:
    if ob.type != "MESH":
        continue
    nm = ob.name
    key = None
    # flat-material parts
    if nm.startswith("SC_Nose"):               key = "nose"
    elif nm.startswith("SCX_Sclera"):          key = "sclera"
    elif nm.startswith("SCX_Iris"):            key = "iris"
    elif nm.startswith("SCX_Pupil"):           key = "pupil"
    elif nm.startswith("SCX_Shine"):           key = "shine"
    elif nm.startswith("SCX_Brow"):            key = "brow"
    elif nm.startswith("SCX_Whisker"):         key = "whisker"
    elif nm.startswith("SCX_MouthLine"):       key = "mouth"
    elif nm.startswith("SCX_GemBezel") or nm.startswith("SCX_WingStrut"): key = "gold"
    elif nm.startswith("SCX_Gem") or nm.startswith("SCX_WingCrystal"):   key = "gem"
    elif nm.startswith("SCX_Wing"):            key = "wing"
    elif nm.startswith("SCX_Halo"):            key = "halo"
    if key:
        setmat(ob, key); n += 1
        continue
    # gradient parts (vertex-colour ramps over world z)
    stops = next((v for k, v in RAMPS.items() if nm.startswith(k)), None)
    if not stops:
        continue
    me = ob.data
    for a_ in [a_ for a_ in me.color_attributes if a_.name == "Col"]:
        me.color_attributes.remove(a_)
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    zs = [(ob.matrix_world @ v.co).z for v in me.vertices]
    for li, lp in enumerate(me.loops):
        ca.data[li].color = ramp_color(stops, zs[lp.vertex_index])
    if nm.startswith("SC_Ear"):
        paint_ear(ob, me, zs)
    else:
        me.materials.clear(); me.materials.append(VC)
        for p in me.polygons: p.material_index = 0
    n += 1
print("[SimpleCatColour] variant", VARIANT, "->", n, "parts coloured in", COLNAME)
