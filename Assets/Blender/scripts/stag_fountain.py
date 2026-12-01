"""
Aetherspire Online - fountain guardian STAG in the FOUNTAIN'S OWN STYLE (user 2026-12-02: the angular stag did not match
the fountain). Same chunky stylized low-poly kit + Dawnhollow palette as fountain_v2.py / inn_v2.py: bevelled chunky
blocks, square tapered limbs, 8-sided parts, faceted low-poly gems, marble + marbleShade + gold trims, aether glow.
  glowing (user): crystal antlers + the collar (aether band + pendant gem)
Builds scene "StagFountain": the real fountain (no figure) + the stag on its plinth, so they are judged together.
Collection "StagFountainV2" = the stag only (one object per colour, origin = plinth top, metres) for export.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/stag_fountain.py", encoding="utf-8").read())
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
scn = bpy.data.scenes.get("StagFountain") or bpy.data.scenes.new("StagFountain")
bpy.context.window.scene = scn
for _ob in list(scn.objects):
    bpy.data.objects.remove(_ob, do_unlink=True)
# the fountain itself (plinth only on top) as the judging context
FOUNTAIN_NO_FIGURE = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "fountain_v2.py"), encoding="utf-8").read())
PAL.update({"aetherGlow": hexc("73E5FF")})
GLOW.update({"aetherGlow"})
random.seed(11)
Z0 = 3.95  # plinth top (fountain_v2.statue z0)


def oriented_ring(k, col, c, axis, ro, ri, h, segs=8):
    """8-sided band around an arbitrary axis (collar on the sloped neck)"""
    t = bmesh.new()
    L = lambda r, z: [t.verts.new((r * math.cos(i * math.tau / segs + math.pi / 8), r * math.sin(i * math.tau / segs + math.pi / 8), z))
                      for i in range(segs)]
    ob, ot, ib, it = L(ro, -h / 2), L(ro, h / 2), L(ri, -h / 2), L(ri, h / 2)
    for i in range(segs):
        j = (i + 1) % segs
        t.faces.new((ob[i], ob[j], ot[j], ot[i]))
        t.faces.new((ib[j], ib[i], it[i], it[j]))
        t.faces.new((ot[i], ot[j], it[j], it[i]))
        t.faces.new((ob[j], ob[i], ib[i], ib[j]))
    z = Vector(axis).normalized()
    x = z.cross(Vector((1, 0, 0)))
    if x.length < 1e-4:
        x = z.cross(Vector((0, 1, 0)))
    x.normalize()
    y = z.cross(x)
    k.merge(col, t, basisM(x, y, z, Vector(c)))


def tilt(deg, axis="X"):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def stag(k, z0):
    M, MS, G, A = "marble", "marbleShade", "gold", "aetherGlow"
    P = lambda x, y, z: Vector((x, y, z0 + z))
    # body: chunky chest block + barrel + rump block (bevelled, slight jitter like the fountain stones)
    k.box(M, P(0, -0.2, 0.78), (0.4, 0.42, 0.44), tilt(-6), bevel=0.06, jitter=0.01)
    k.box(M, P(0, 0.06, 0.76), (0.34, 0.36, 0.36), bevel=0.06, jitter=0.01)
    k.box(M, P(0, 0.3, 0.78), (0.36, 0.34, 0.38), tilt(5), bevel=0.06, jitter=0.01)
    k.box(MS, P(0, -0.24, 0.6), (0.3, 0.3, 0.1), bevel=0.03)            # chest underside shade
    k.box(MS, P(0, 0.47, 0.86), (0.08, 0.1, 0.14), tilt(35), bevel=0.02)  # tail
    # neck + head
    limb(k, M, P(0, -0.3, 0.86), P(0, -0.44, 1.26), 0.26, 0.17)
    k.box(M, P(0, -0.5, 1.33), (0.22, 0.26, 0.2), tilt(-12), bevel=0.04)
    k.box(MS, P(0, -0.66, 1.28), (0.15, 0.18, 0.13), tilt(-18), bevel=0.03)   # muzzle
    k.box("stoneDark", P(0, -0.755, 1.29), (0.07, 0.03, 0.05), bevel=0.01)     # nose
    for s in (-1, 1):
        k.box(M, P(s * 0.15, -0.46, 1.43), (0.16, 0.05, 0.08), Matrix.Rotation(math.radians(-s * 25), 4, "Y"), bevel=0.02)  # ears
        k.gem(A, P(s * 0.11, -0.58, 1.37), (0.025, 0.02, 0.025), segs=6, rings=4)                                         # eyes
        # crystal antlers: square tapered beams + tines (chunky crystal), gold burr
        b0 = P(s * 0.07, -0.47, 1.43)
        beam = [b0, b0 + Vector((s * 0.1, 0.03, 0.16)), b0 + Vector((s * 0.18, 0.08, 0.36)), b0 + Vector((s * 0.2, 0.14, 0.56)),
                b0 + Vector((s * 0.16, 0.2, 0.72))]
        th = [0.075, 0.064, 0.054, 0.044, 0.034]
        for i in range(len(beam) - 1):
            limb(k, A, beam[i], beam[i + 1], th[i], th[i + 1])
        k.pyramid(A, beam[-1] - Vector((0, 0, 0.01)), 0.02, 0.09)
        for f, d in ((0.12, Vector((s * 0.02, -0.15, 0.1))), (0.4, Vector((s * 0.13, -0.08, 0.12))), (0.62, Vector((s * 0.03, -0.12, 0.14))),
                     (0.86, Vector((s * 0.11, 0.0, 0.13)))):
            seg = f * (len(beam) - 1)
            i0 = min(int(seg), len(beam) - 2)
            p = beam[i0].lerp(beam[i0 + 1], seg - i0)
            limb(k, A, p, p + d, 0.04, 0.02)
        k.cyl(G, b0 - Vector((0, 0, 0.02)), 0.06, 0.05, segs=8)
    # legs: square tapered limbs (like the old statue's), gold hooves; right foreleg raised
    def leg(x, pts, ts):
        for i in range(len(pts) - 1):
            limb(k, M, P(x, *pts[i]), P(x, *pts[i + 1]), ts[i], ts[i + 1])
        last = P(x, *pts[-1])
        k.box(G, last + Vector((0, -0.015, -0.01)), (0.1, 0.12, 0.07), bevel=0.015)
    leg(-0.12, [(-0.24, 0.66), (-0.27, 0.36), (-0.27, 0.06)], [0.15, 0.1, 0.08])
    leg(0.12, [(-0.24, 0.66), (-0.38, 0.44), (-0.52, 0.36)], [0.15, 0.1, 0.08])
    for x in (-0.12, 0.12):
        leg(x, [(0.3, 0.66), (0.24, 0.38), (0.36, 0.2), (0.32, 0.06)], [0.18, 0.12, 0.09, 0.08])
    # glowing collar (user): aether band around the neck base + gold edge rings + pendant gem
    axis = (P(0, -0.44, 1.26) - P(0, -0.3, 0.86)).normalized()
    cc = P(0, -0.35, 1.0)
    oriented_ring(k, A, cc, axis, 0.15, 0.1, 0.06)
    oriented_ring(k, G, cc - axis * 0.045, axis, 0.155, 0.1, 0.025)
    oriented_ring(k, G, cc + axis * 0.045, axis, 0.15, 0.1, 0.025)
    k.gem(A, P(0, -0.5, 0.92), (0.055, 0.035, 0.07), segs=6, rings=4)
    k.box(G, P(0, -0.48, 0.99), (0.04, 0.02, 0.05), bevel=0.01)
    # gold trim stripe along the back (ties to the fountain's gold bands)
    k.box(G, P(0, 0.04, 0.96), (0.08, 0.62, 0.03), bevel=0.01)


coll = reset_collection("StagFountainV2")
ks = Kit("Stag")
stag(ks, 0.0)
objs = ks.finish()
for ob in objs:
    ob.location.z = Z0  # sits on the plinth in the preview; exported with origin = plinth top
tris = 0
for ob in objs:
    ob.data.calc_loop_triangles()
    tris += len(ob.data.loop_triangles)
print("[STAG FOUNTAIN STYLE]", [o.name for o in objs], "tris", tris)

sun = bpy.data.objects.new("SF_Sun", bpy.data.lights.new("SF_Sun", "SUN"))
sun.data.energy = 3.2
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
scn.collection.objects.link(sun)
cam = bpy.data.objects.new("SF_Cam", bpy.data.cameras.new("SF_Cam"))
scn.collection.objects.link(cam)
cam.location = (5.2, -8.2, 6.0)
cam.rotation_euler = (Vector((0, 0, 3.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 40
scn.camera = cam
scn.render.resolution_x, scn.render.resolution_y = 1400, 1200
