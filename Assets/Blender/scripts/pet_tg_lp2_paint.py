"""
(2026-12-10 v2: dimmer grey-black spotted coat; v1 was light blue.)
Light-blue gradient fur for TG_LP2 (user 2026-12-10: "light blue, graded nicely following the shadows").
Per-face colour from a fake key light (top / front / left) + a height term (feet and belly a bit deeper), 3-stop gradient deep -> mid -> light blue,
shadow side leans slightly violet. Written to the "Col" CORNER FLOAT_COLOR attribute, shown by a Vertex Color material (flat-shaded faces keep the facets).
"""
import bpy
import numpy as np
from mathutils import Vector

ob = bpy.data.objects[globals().get("HOSTNAME", "TG_LP2")]
me = ob.data
ZF = -0.505
L = Vector((-0.35, -0.45, 0.82)).normalized()
# palettes for the main-tone variants (user 2026-12-10: 2 more colours, only the grey main tone changes; black ears/legs/tail stay): GREY / WHITE / PINK
PALETTES = {
    "GREY":  ((0.24, 0.25, 0.29), (0.46, 0.475, 0.52), (0.68, 0.70, 0.74), 0.72),
    "WHITE": ((0.74, 0.74, 0.80), (0.93, 0.93, 0.96), (1.00, 1.00, 1.00), 0.90),
    "PINK":  ((0.80, 0.42, 0.55), (1.00, 0.66, 0.78), (1.00, 0.86, 0.92), 0.95),   # replaced by ORANGE (user 2026-12-10)
    "ORANGE": ((0.86, 0.46, 0.20), (1.00, 0.70, 0.40), (1.00, 0.88, 0.68), 0.95),    # light orange; ears/legs/tail stay black (dark-orange try 2026-12-10 was reverted; add (r,g,b), k as items 5/6 to change them)
}
_pal = PALETTES[globals().get("PALETTE", "GREY")]
DEEP = np.array(_pal[0])      # shadow side
MID = np.array(_pal[1])       # mid tone
LIGHT = np.array(_pal[2])     # lit side
SPOT = np.array(_pal[4] if len(_pal) > 4 else (0.012, 0.012, 0.018))   # the "black" parts colour (ears / legs / tail)
ALL_BODY = globals().get("PALETTE", "GREY") == "ORANGE"   # orange cat (user 2026-12-10): orange EVERYWHERE incl. ears/legs/tail, only the paws are grey-white
PAW = np.array((0.80, 0.81, 0.84))
WHITE = np.array((0.97, 0.97, 0.98))
SPOT_K = _pal[5] if len(_pal) > 5 else 4.0                             # how much lighter the lit facets get


BRIGHT = globals().get("BRIGHT", _pal[3])   # overall albedo multiplier; the viewport (Material Preview HDRI + 3 strong area lights) blows greys out


def ramp(t):
    t = float(np.clip(t, 0, 1))
    return DEEP + (MID - DEEP) * (t / 0.5) if t < 0.5 else MID + (LIGHT - MID) * ((t - 0.5) / 0.5)


rng = np.random.default_rng(11)
# ---- v3 (user 2026-12-10): NO spots. Grey body; BLACK ears, four legs and tail (by bone weights / ear region, soft blend at the borders)
vg_names = {g.index: g.name for g in ob.vertex_groups}
LEG = ("FrontUpper", "FrontLower", "FrontPaw", "Thigh", "Shin", "HindPaw")
def vert_blackness(v):
    w = 0.0
    for g in v.groups:
        n = vg_names[g.group]
        base = n.split(".")[0]
        if base in LEG or base.startswith("Tail"):
            w += g.weight
    return w
vb = [vert_blackness(v) for v in me.vertices]
def vert_paw(v):
    return sum(g.weight for g in v.groups if vg_names[g.group].split(".")[0] in ("FrontPaw", "HindPaw"))
vp = [vert_paw(v) for v in me.vertices]
def vert_tail(v):
    return sum(g.weight for g in v.groups if vg_names[g.group].startswith("Tail"))
vt = [vert_tail(v) for v in me.vertices]
def ear_k(c):
    zr = c[2] - ZF
    if zr < 0.80 or abs(c[0]) < 0.105:
        return 0.0
    return float(np.clip((zr - 0.80) / 0.05, 0, 1) * np.clip((abs(c[0]) - 0.105) / 0.03, 0, 1))
if "Col" in me.color_attributes:
    me.color_attributes.remove(me.color_attributes["Col"])
ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
n_black = 0
for p in me.polygons:
    d = p.normal.dot(L)
    t = np.clip((d + 0.35) / 1.35, 0, 1)
    h = np.clip((p.center.z - ZF) / 1.0, 0, 1)
    t = 0.72 * t + 0.28 * (0.30 + 0.70 * h)
    t = float(np.clip(t + rng.normal(0, 0.02), 0, 1))
    grey = ramp(t)
    black = SPOT * (1.0 + SPOT_K * t)                                     # near-black, a little lighter on the lit facets so the low-poly shape still reads
    w = sum(vb[vi] for vi in p.vertices) / len(p.vertices)
    k = max(float(np.clip((w - 0.35) / 0.35, 0, 1)), ear_k(p.center))
    if k > 0.5:
        n_black += 1
    if ALL_BODY:
        kp = float(np.clip((sum(vp[vi] for vi in p.vertices) / len(p.vertices) - 0.30) / 0.35, 0, 1))
        col = grey * (1 - kp) + (PAW * (0.62 + 0.38 * t)) * kp
        # ears + tail: white (same regions the black used to cover; user 2026-12-10 "เอาสีขาวใส่ตรงหูกับหางแบบเดิม")
        kw = max(float(np.clip((sum(vt[vi] for vi in p.vertices) / len(p.vertices) - 0.35) / 0.35, 0, 1)), ear_k(p.center))
        col = col * (1 - kw) + (WHITE * (0.70 + 0.30 * t)) * kw
    else:
        col = grey * (1 - k) + black * k
    c = tuple((float(x) * BRIGHT) ** 2.2 for x in col)
    for li in p.loop_indices:
        ca.data[li].color = (*c, 1.0)
print("black faces", n_black, "of", len(me.polygons))

_mname = globals().get("MATNAME", "LP_BlueFur")
m = bpy.data.materials.get(_mname) or bpy.data.materials.new(_mname)
m.use_nodes = True
nt = m.node_tree
for n in list(nt.nodes):
    if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
        nt.nodes.remove(n)
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
nt.links.new(vc.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.7
me.materials.clear(); me.materials.append(m)
print("painted", len(me.polygons), "faces")
