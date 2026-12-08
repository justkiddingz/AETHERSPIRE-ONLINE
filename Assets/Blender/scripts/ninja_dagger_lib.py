"""
Aetherspire - the Shinobi Tanto (blade B, user 2026-12-09), shared by the idle preview and the 7-floor builder.
Metres, +Z = blade, origin = middle of the grip; guard just above the fist, pointed cap just below it.
"""
from mathutils import Vector

T_ = 0.0105  # half thickness
# colour names used by the floor builder (weapon_floors.weapon_palette)
FLOOR_ROLES = {"flat": "navy", "edge": "steel", "spine": "o_dark", "fit": "gold", "wrap": "iron", "cross": "leather", "venom": "ember"}


def ninja_geometry(w, sgn, C, octa):
    """w = a class_weapons Weapon, sgn = which side the cutting edge faces, C = role -> colour name, octa = octa"""
    # user 2026-12-09: the handle was too short and sank into the hand (R15 hand = 0.85 studs along the grip = 0.30 m).
    # Origin = middle of the grip; guard clear above the fist, pommel clear below it.
    Z = lambda z: 0.222 + (z - 0.088) * 0.91  # blade / guard coordinates of the first model -> raised position
    #          z      spine    edge
    st = [(Z(0.088), -0.030, 0.036), (Z(0.30), -0.030, 0.035), (Z(0.47), -0.030, 0.034), (Z(0.545), -0.030, 0.032)]
    tip = (-0.030 * sgn, 0.0, Z(0.655))

    # CLOSED solids only: Roblox draws one side of a face, and loose quads came out inside-out (user 2026-12-09 "see-through")
    def strip(col, ring):
        w.loft(col, [(z, [(x * sgn, y) for x, y in ring(sx, ex)]) for z, sx, ex in st], tip=tip)

    mid = lambda sx, ex: sx * 0.3 + ex * 0.7
    strip(C["spine"], lambda sx, ex: [(sx, -T_), (sx + 0.004, -T_), (sx + 0.004, T_), (sx, T_)])
    strip(C["flat"], lambda sx, ex: [(sx + 0.004, -T_), (mid(sx, ex), -T_), (mid(sx, ex), T_), (sx + 0.004, T_)])
    strip(C["edge"], lambda sx, ex: [(mid(sx, ex), -T_), (ex, 0.0), (mid(sx, ex), T_)])

    def stripe(pa, pb, wd, y):
        pa, pb = (pa[0], Z(pa[1])), (pb[0], Z(pb[1]))
        d = Vector((pb[0] - pa[0], pb[1] - pa[1])).normalized()
        px, pz = -d.y * wd, d.x * wd
        outline = [((pa[0] + px) * sgn, pa[1] + pz), ((pb[0] + px) * sgn, pb[1] + pz), ((pb[0] - px) * sgn, pb[1] - pz), ((pa[0] - px) * sgn, pa[1] - pz)]
        w.prism(C["venom"], outline, y - 0.0012, y + 0.0012)

    for y in (-T_ - 0.001, T_ + 0.001):
        stripe((-0.019, 0.105), (-0.019, 0.50), 0.0035, y)
        stripe((-0.019, 0.50), (-0.028, 0.575), 0.003, y)
        for k in range(5):
            stripe((-0.006, 0.15 + k * 0.072), (0.008, 0.182 + k * 0.072), 0.0028, y)
    # square guard + collar
    w.box(C["fit"], (0.0, 0.0, Z(0.075)), (0.125, 0.088, 0.024), bevel=0.003)
    w.box(C["spine"], (0.0, 0.0, Z(0.075) - 0.018), (0.058, 0.05, 0.012))
    w.box(C["venom"], (0.0, 0.0, Z(0.075)), (0.127, 0.012, 0.005))
    # long handle: dark wrap, crossed cords, pointed cap
    w.loft(C["wrap"], [(-0.215, octa(0.0195)), (-0.02, octa(0.022)), (0.19, octa(0.0195))])
    for k in range(8):
        z = -0.205 + k * 0.049
        for y in (-0.0222, 0.0222):
            for a, b in (((-0.018, z), (0.018, z + 0.038)), ((0.018, z), (-0.018, z + 0.038))):
                w.prism(C["cross"], [(a[0], a[1]), (a[0], a[1] + 0.009), (b[0], b[1] + 0.009), (b[0], b[1])], y - 0.0016, y + 0.0016)
    w.loft(C["fit"], [(-0.215, octa(0.027)), (-0.245, octa(0.022))], tip=(0, 0, -0.292))
    return w.finish()
