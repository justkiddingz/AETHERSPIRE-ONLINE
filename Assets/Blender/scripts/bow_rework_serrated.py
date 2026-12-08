"""BOW REWORK prototype - Serrated Arrow only (user 2026-12-07: "ต้องไม่ดูเป็น summoner แค่อยากให้มันดูมีอะไรมากกว่าเดิม").
The "actor" is the bow itself, MAGNIFIED: a giant light bow grows out of the one in the archer's hand, its string runs to the
archer's REAL drawing hand (so it draws when they draw, limbs flexing), aim rings line up, release = string snaps, recoil blast,
a giant saw-toothed arrow tears a scar along the ground, sticks in the target (red bleed), and the great bow shatters back into
the real one.  Character animation = the existing BowSerrated move (bow_skills.py), unchanged.
Preview only (nothing exported to the game):  exec(open(r"<repo>/Assets/Blender/scripts/bow_rework_serrated.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
TMP = os.path.join(os.environ.get("TEMP", "."), "bow_rework_proto")

# the held bow's source meshes live in their own scene: rebuilding the preview scene deletes every object in it
_c = bpy.data.collections.get("Bow")
if _c is None or not _c.objects:
    if _c:
        bpy.data.collections.remove(_c)
    bpy.context.window.scene = bpy.data.scenes.get("BowSource") or bpy.data.scenes.new("BowSource")
    with contextlib.redirect_stdout(io.StringIO()):
        exec(open(os.path.join(SCR, "bow_lowpoly.py"), encoding="utf-8").read(), {"__name__": "bl"})

src = open(os.path.join(SCR, "bow_skills.py"), encoding="utf-8").read()
src = src.replace('OUT_DIR = os.path.join(REPO, "Assets", "Blender", "BowSkills")', 'OUT_DIR = r"%s"' % TMP)  # never overwrite the game moves
src = src.replace("\nspec, seq, moves = _export_skills()", '\nCOMBO = ["BowSerrated"]\nspec, seq, moves = _export_skills()')
G = {"__name__": "bowproto"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)

scn = bpy.context.window.scene
coll = scn.collection
FPS = G["FPS"]
RELEASE = 0.52
END = 2.1
HIT = RELEASE + 0.13
NF = int(round(END * FPS))
scn.frame_end = NF
TARGET = Vector((0, 3.0, -19.5))  # roblox space (same spot as the dummy)
GROUND_RY = -2.7


def bl(v):  # roblox point -> blender (the preview lifts everything 2.7)
    return Vector((-v.x, v.z, v.y + 2.7))


def loc3(x, y, z):  # a roblox-local vertex -> blender-local vertex
    return (-x, z, y)


def bl_matrix(M, scale=1.0):  # roblox CFrame -> blender object matrix
    c = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    m = c @ M @ c.inverted()
    m.translation = bl(M.translation)
    return m @ Matrix.Scale(scale, 4) if scale != 1.0 else m


def mat(name, rgb, glow, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, alpha)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = glow
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


NAVY = mat("BR_Navy", (0.015, 0.035, 0.16), 0.6)
BLUE = mat("BR_Blue", (0.03, 0.22, 0.9), 1.5)
SKY = mat("BR_Sky", (0.18, 0.62, 1.0), 2.5)
WHITE = mat("BR_White", (0.85, 0.95, 1.0), 4.0)
RED = mat("BR_Red", (1.0, 0.07, 0.12), 2.0)


def obj(name, bm, m):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.rotation_mode = "QUATERNION"
    return o


def poly(bm, pts, thick):
    """flat extruded outline; pts = roblox-local (y, z) pairs, thickness along x"""
    a = [bm.verts.new(loc3(-thick / 2, y, z)) for y, z in pts]
    b = [bm.verts.new(loc3(thick / 2, y, z)) for y, z in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([a[i], a[j], b[j], b[i]])


# ------------------------------------------------------------------ the great bow: two limbs with a "drawn" shape key
def limb_points(side, bend, layer):
    """outline of one limb in (y, z): spine curves back toward the archer; saw teeth on the front. layer = body / edge"""
    n = 9
    L = 6.4 if side > 0 else 4.3
    front, back = [], []
    for i in range(n + 1):
        u = i / n
        y = side * (0.55 + (L - 0.6 * bend * L / 6.4) * u)
        z = (1.0 + 2.3 * bend) * u ** 2 - 1.5 * max(0.0, u - 0.8) ** 2 / 0.04 * 0.5
        w = 1.15 * (1 - u) + 0.28
        if layer == "body":
            front.append((y, z - w * 0.5))
            if i < n:  # a saw tooth before the next point
                um = (i + 0.35) / n
                ym = side * (0.55 + (L - 0.6 * bend * L / 6.4) * um)
                zm = (1.0 + 2.3 * bend) * um ** 2
                front.append((ym, zm - w * 0.5 - 0.62 * (1 - um * 0.6)))
            back.append((y, z + w * 0.5))
        elif layer == "edge":
            front.append((y, z + w * 0.5 - 0.02))
            back.append((y, z + w * 0.5 + 0.2))
        else:  # core line down the middle
            front.append((y, z - 0.07))
            back.append((y, z + 0.07))
    return front + back[::-1]


def limb(name, side, layer, thick, m):
    bm = bmesh.new()
    poly(bm, limb_points(side, 0.0, layer), thick)
    o = obj(name, bm, m)
    o.shape_key_add(name="Basis")
    key = o.shape_key_add(name="Drawn")
    pts = limb_points(side, 1.0, layer)
    n = len(pts)
    for i, (y, z) in enumerate(pts):
        key.data[i].co = loc3(-thick / 2, y, z)
        key.data[i + n].co = loc3(thick / 2, y, z)
    # sweep the limbs sideways too (an S seen from behind), so the great bow still reads from the in-game camera
    L = (6.4 if side > 0 else 4.3) + 0.55
    for kb in o.data.shape_keys.key_blocks:
        for v in kb.data:
            v.co.x += side * 1.5 * math.sin(math.pi * min(1.0, abs(v.co.z) / L))
    return o


LIMBS = [limb(f"BR_Limb{s}_{layer}", s, layer, th, m)
         for s in (1, -1) for layer, th, m in (("body", 0.6, NAVY), ("edge", 0.72, SKY), ("core", 0.84, BLUE))]


def tip(side, bend):  # roblox-local tip of a limb
    L = 6.4 if side > 0 else 4.3
    return Vector((0, side * (0.55 + L - 0.6 * bend * L / 6.4), (1.0 + 2.3 * bend) - 0.5))


def diamond(name, rx, ry, rz, m):
    bm = bmesh.new()
    v = [bm.verts.new(loc3(*p)) for p in ((rx, 0, 0), (-rx, 0, 0), (0, ry, 0), (0, -ry, 0), (0, 0, rz), (0, 0, -rz))]
    for a in (0, 1):
        for b in (2, 3):
            for c in (4, 5):
                bm.faces.new([v[a], v[b], v[c]])
    return obj(name, bm, m)


EYE = diamond("BR_Eye", 0.45, 1.15, 0.55, SKY)
EYE_IN = diamond("BR_EyeCore", 0.55, 0.55, 0.3, WHITE)
TIPS = [diamond(f"BR_Tip{s}", 0.35, 0.9, 0.35, WHITE) for s in (1, -1)]


def rod(name, r, m, sides=6):  # unit rod along roblox +Y from 0 to 1
    bm = bmesh.new()
    a = [bm.verts.new(loc3(math.cos(k / sides * math.tau) * r, 0, math.sin(k / sides * math.tau) * r)) for k in range(sides)]
    b = [bm.verts.new(loc3(math.cos(k / sides * math.tau) * r, 1, math.sin(k / sides * math.tau) * r)) for k in range(sides)]
    for k in range(sides):
        bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    return obj(name, bm, m)


STRINGS = [rod("BR_StringTop", 0.075, WHITE), rod("BR_StringBot", 0.075, WHITE)]


def ring(name, radius, width, m, teeth=0):
    """ring in the plane across the aim (roblox XY)"""
    bm = bmesh.new()
    n = 48
    verts = []
    for i in range(n):
        a = i / n * math.tau
        ro = radius + (width * 2.2 if teeth and i % (n // teeth) == 0 else width)
        verts.append((bm.verts.new(loc3(math.cos(a) * radius, math.sin(a) * radius, 0)),
                      bm.verts.new(loc3(math.cos(a) * ro, math.sin(a) * ro, 0))))
    for i in range(n):
        if i % 12 in (10, 11):
            continue  # four gaps = reads as spinning
        j = (i + 1) % n
        bm.faces.new([verts[i][0], verts[j][0], verts[j][1], verts[i][1]])
    return obj(name, bm, m)


AIM_RINGS = [ring("BR_Aim0", 2.0, 0.22, SKY, 8), ring("BR_Aim1", 1.35, 0.18, BLUE), ring("BR_Aim2", 0.8, 0.14, WHITE, 4)]


# ------------------------------------------------------------------ the giant saw-toothed arrow (tail at 0, tip toward -Z)
def arrow_head():
    bm = bmesh.new()
    for roll in (0, 1):
        pts = [(0.0, -13.2), (0.5, -11.4), (1.7, -9.7), (0.55, -10.35), (1.55, -8.4), (0.42, -9.3), (1.25, -7.4), (0.18, -8.7),
               (-0.18, -8.7), (-1.25, -7.4), (-0.42, -9.3), (-1.55, -8.4), (-0.55, -10.35), (-1.7, -9.7), (-0.5, -11.4)]
        a = [bm.verts.new(loc3(-0.09, y, z) if roll == 0 else loc3(y, -0.09, z)) for y, z in pts]
        b = [bm.verts.new(loc3(0.09, y, z) if roll == 0 else loc3(y, 0.09, z)) for y, z in pts]
        bm.faces.new(a)
        bm.faces.new(b[::-1])
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new([a[i], a[j], b[j], b[i]])
    return obj("BR_ArrowHead", bm, WHITE)


def arrow_shaft():
    bm = bmesh.new()
    for r, z0, z1 in ((0.17, 0.0, -9.0),):
        a = [bm.verts.new(loc3(math.cos(k / 6 * math.tau) * r, math.sin(k / 6 * math.tau) * r, z0)) for k in range(6)]
        b = [bm.verts.new(loc3(math.cos(k / 6 * math.tau) * r, math.sin(k / 6 * math.tau) * r, z1)) for k in range(6)]
        for k in range(6):
            bm.faces.new([a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]])
    return obj("BR_ArrowShaft", bm, SKY)


def arrow_fins():
    bm = bmesh.new()
    for k in range(3):
        a = k / 3 * math.tau
        c, s = math.cos(a), math.sin(a)
        pts = [(0.15, -1.9), (1.15, -0.2), (1.0, 0.55), (0.62, -0.1), (0.15, 0.1)]
        vs = [bm.verts.new(loc3(c * r, s * r, z)) for r, z in pts]
        bm.faces.new(vs)
    return obj("BR_ArrowFins", bm, BLUE)


def arrow_core():
    o = diamond("BR_ArrowCore", 0.2, 0.42, 1.0, BLUE)
    for v in o.data.vertices:
        v.co = Vector((v.co.x, v.co.y * 2.0 - 10.6 * 1.0, v.co.z))
    return o


ARROW = [arrow_head(), arrow_shaft(), arrow_fins(), arrow_core()]


def swirl(name, m, r, w, phase):  # spiral ribbon wrapped round the arrow
    bm = bmesh.new()
    n = 40
    prev = None
    for i in range(n + 1):
        u = i / n
        a = phase + u * math.tau * 2.2
        rr = r * (0.35 + 0.65 * u)
        z = -11.5 + 11.5 * u
        p = (bm.verts.new(loc3(math.cos(a) * rr, math.sin(a) * rr, z)),
             bm.verts.new(loc3(math.cos(a) * (rr + w * math.sin(math.pi * u)), math.sin(a) * (rr + w * math.sin(math.pi * u)), z + 0.35)))
        if prev:
            bm.faces.new([prev[0], prev[1], p[1], p[0]])
        prev = p
    return obj(name, bm, m)


SWIRLS = [swirl("BR_Swirl0", SKY, 1.25, 0.4, 0), swirl("BR_Swirl1", BLUE, 1.6, 0.55, math.pi)]


# ------------------------------------------------------------------ recoil blast, ground scar, impact, bleed, shards
def wing(name, side, m):  # side blast thrown out at the release
    bm = bmesh.new()
    pts = [(0.6, 0.0), (3.0, 0.7), (5.4, 2.6), (3.2, 1.9), (4.0, 3.6), (2.0, 2.2), (0.8, 1.2)]
    vs = [bm.verts.new(loc3(side * x, x * 0.18, z)) for x, z in pts]
    bm.faces.new(vs)
    return obj(name, bm, m)


BLAST = [wing("BR_BlastL", -1, SKY), wing("BR_BlastR", 1, SKY)]
BLAST_RING = ring("BR_BlastRing", 1.0, 0.16, WHITE)

rng = random.Random(7)
SCAR = []
for i in range(14):
    bm = bmesh.new()
    L = rng.uniform(1.6, 2.6)
    w = rng.uniform(0.35, 0.75) * (1 - i / 30)
    pts = [(0, 0), (w, L * 0.35), (w * 0.2, L), (-w * 0.55, L * 0.55)]
    vs = [bm.verts.new(loc3(x, 0, -z)) for x, z in pts]
    bm.faces.new(vs)
    o = obj(f"BR_Scar{i}", bm, SKY if i % 3 else WHITE)
    SCAR.append((o, rng.uniform(-0.45, 0.45), rng.uniform(-14, 14)))
SPIKES = []
for i in range(18):
    bm = bmesh.new()
    h = rng.choice((0.6, 0.9, 1.4, 2.2, 3.0))
    base = [bm.verts.new(loc3(math.cos(k / 4 * math.tau) * 0.22, 0, math.sin(k / 4 * math.tau) * 0.22)) for k in range(4)]
    top = bm.verts.new(loc3(0, h, 0))
    for k in range(4):
        bm.faces.new([base[k], base[(k + 1) % 4], top])
    o = obj(f"BR_Spike{i}", bm, NAVY if i % 2 else BLUE)
    SPIKES.append((o, (1 if i % 2 else -1) * rng.uniform(0.4, 2.4), min(1.0, max(0.0, i / 18 + rng.uniform(-0.05, 0.05))), rng.uniform(20, 65)))


def burst(name, m, n, r0, r1):
    bm = bmesh.new()
    for i in range(n):
        a = i / n * math.tau + (0.2 if i % 2 else 0)
        rr = r1 if i % 2 == 0 else r1 * 0.55
        vs = [bm.verts.new(loc3(math.cos(a - 0.12) * r0, math.sin(a - 0.12) * r0, 0)), bm.verts.new(loc3(math.cos(a) * rr, math.sin(a) * rr, 0)),
              bm.verts.new(loc3(math.cos(a + 0.12) * r0, math.sin(a + 0.12) * r0, 0))]
        bm.faces.new(vs)
    return obj(name, bm, m)


FLASH = [burst("BR_Hit0", WHITE, 12, 0.8, 4.2), burst("BR_Hit1", SKY, 16, 1.3, 5.6), burst("BR_Hit2", RED, 8, 0.5, 3.4)]
HIT_RING = ring("BR_HitRing", 1.0, 0.18, SKY, 8)
SIDE_FLASH = [burst("BR_Side0", WHITE, 10, 0.5, 4.8), burst("BR_Side1", RED, 7, 0.9, 3.6)]
DROPS = [(diamond(f"BR_Drop{i}", 0.13, 0.3, 0.13, RED), rng.uniform(-1.1, 1.1), rng.uniform(-0.2, 1.4), rng.uniform(-0.6, 0.8), i * 0.09)
         for i in range(12)]
SHARDS = [(diamond(f"BR_Shard{i}", 0.12, 0.55, 0.12, SKY if i % 3 else WHITE), (-1) ** i * (0.1 + 0.9 * rng.random()),
           Vector((rng.uniform(-1.6, 1.6), rng.uniform(-1.2, 1.2), rng.uniform(-1.0, 1.4)))) for i in range(34)]

ALL = LIMBS + [EYE, EYE_IN] + TIPS + STRINGS + AIM_RINGS + ARROW + SWIRLS + BLAST + [BLAST_RING] + [s[0] for s in SCAR] \
    + [s[0] for s in SPIKES] + FLASH + SIDE_FLASH + [HIT_RING] + [d[0] for d in DROPS] + [s[0] for s in SHARDS]


# ------------------------------------------------------------------ timeline
def sm(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def ramp(t, a, b):
    return sm((t - a) / (b - a))


def put(o, frame, M, sx=1.0, sy=1.0, sz=1.0):
    """M = roblox CFrame; scales are in roblox-local axes; zero scale = hidden"""
    hide = max(sx, sy, sz) < 0.02
    o.hide_viewport = o.hide_render = hide
    o.keyframe_insert("hide_viewport", frame=frame)
    o.keyframe_insert("hide_render", frame=frame)
    if hide:
        return
    m = bl_matrix(M)
    o.location = m.to_translation()
    o.rotation_quaternion = m.to_quaternion()
    o.scale = (sx, sz, sy)
    for path in ("location", "rotation_quaternion", "scale"):
        o.keyframe_insert(path, frame=frame)


def frame_of(z_dir, up):  # CFrame rotation whose -Z looks along z_dir
    z = -z_dir.normalized()
    y = up - z * up.dot(z)
    y.normalize()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_4x4()


def at(p, rot):
    m = rot.copy()
    m.translation = p
    return m


def pose(t):
    G["PREVIEW_ON"] = True
    W = G["idle_world_at"](G["spec"], G["seq"], min(t, 1.25))
    G["PREVIEW_ON"] = False
    return W


REL = pose(RELEASE)
for f in range(NF + 1):
    t = f / FPS
    W = pose(t)
    P = W["MountL"].translation
    aim = -(W["MountL"].to_3x3().col[2])
    up = W["MountL"].to_3x3().col[1]
    hand = W["RightHand"].translation
    nock = hand if t <= RELEASE else REL["RightHand"].translation
    ref = W if t <= RELEASE else REL
    P_ref = ref["MountL"].translation
    d_aim = -(ref["MountL"].to_3x3().col[2])
    direction = (P_ref + d_aim * 22 - nock).normalized()
    center = nock + direction * 5.2
    live_dir = (P + aim * 22 - hand).normalized()
    if t > RELEASE:  # after the shot the great bow rides the recoil with the archer's bow hand
        center = center + (P - REL["MountL"].translation) * 0.8
        direction = direction.lerp(live_dir, 0.5 * ramp(t, RELEASE, 0.64)).normalized()
    rot = frame_of(direction, up) @ Matrix.Rotation(math.radians(-38), 4, "Z")
    center = center + Vector((0, 0.7, 0))

    grow = ramp(t, 0.08, 0.26)
    gone = ramp(t, 0.98, 1.22)
    draw = ramp(t, 0.12, 0.36)
    if t > RELEASE:
        k = t - RELEASE
        draw = max(0.0, 1 - k / 0.035) + 0.28 * math.exp(-k * 9) * math.sin(k * 70)
    tremble = 0.06 * math.sin(t * 150) if 0.36 < t < RELEASE else 0.0
    center = center + Vector((tremble, tremble * 0.6, 0))
    size = grow * (1 - gone)
    center = P.lerp(center, ramp(t, 0.07, 0.26))  # it grows OUT OF the bow in the hand
    for o in LIMBS:
        key = o.data.shape_keys.key_blocks["Drawn"]
        key.value = max(0.0, min(1.0, draw))
        key.keyframe_insert("value", frame=f)
        side = 1 if "Limb1_" in o.name else -1
        # the limbs unfold from the grip outward
        wide = ramp(t, 0.07, 0.14) * (1 - gone)
        put(o, f, at(center, rot), wide, max(0.0, ramp(t, 0.08 + 0.02 * (side < 0), 0.3)) * (1 - gone), wide)
    pulse = 1 + 0.5 * math.exp(-((t - RELEASE) / 0.05) ** 2)
    put(EYE, f, at(center, rot), size * pulse, size * pulse, size * pulse)
    put(EYE_IN, f, at(center, rot), size * pulse * draw, size * pulse * draw, size * pulse)
    bend = max(0.0, min(1.0, draw))
    for side, tipo, strn in zip((1, -1), TIPS, STRINGS):
        tp = at(center, rot) @ (tip(side, bend) * 1.0)
        ts = size * ramp(t, 0.27, 0.31)
        put(tipo, f, at(tp, rot), ts, ts, ts)
        end = nock if t <= RELEASE else at(center, rot) @ Vector((0, 0, tip(side, bend).z - 0.1))
        v = end - tp
        y = v.normalized()
        x = y.orthogonal().normalized()
        z = x.cross(y)
        m = Matrix((x, y, z)).transposed().to_4x4()
        m.translation = tp
        on = size * ramp(t, 0.22, 0.3)
        put(strn, f, m, on, v.length if on > 0.02 else 0.0, on)

    # aim rings snap into line one after another, tighten, then blow forward at the release
    for i, o in enumerate(AIM_RINGS):
        born = 0.22 + i * 0.07
        a = ramp(t, born, born + 0.1)
        dist = 3.0 + i * 2.6
        s = a * (1.5 - 0.5 * a)
        if t > RELEASE:
            k = ramp(t, RELEASE, RELEASE + 0.2)
            dist += 7 * k
            s = (1 + 1.4 * k) * (1 - ramp(t, RELEASE + 0.06, RELEASE + 0.22))
        spin = Matrix.Rotation((t * (3 + i) * (-1) ** i), 4, "Z")
        put(o, f, at(center + direction * dist, rot) @ spin, s, s, s)

    # the arrow: forms along the string while drawing, flies, sticks
    form = ramp(t, 0.16, 0.34)
    origin = nock
    s_len = s_w = form
    if t > RELEASE:
        k = max(0.0, min(1.0, (t - RELEASE) / (HIT - RELEASE)))
        stuck = TARGET - direction * 10.2
        origin = nock.lerp(stuck, k)
        s_len = 1 + 0.55 * math.sin(math.pi * k)  # speed stretch
        s_w = 1.0
        if t > HIT:
            origin = stuck + direction * 0.5 * math.exp(-(t - HIT) * 14) * math.sin((t - HIT) * 80)
            fade = 1 - ramp(t, 1.75, 2.05)
            s_len, s_w = fade, fade
    arot = frame_of(direction, up) @ Matrix.Rotation(t * (9 if t > RELEASE and t < HIT else 1.2), 4, "Z")
    for o in ARROW:
        put(o, f, at(origin, arot), s_w, s_w, s_len)
    for i, o in enumerate(SWIRLS):
        s = ramp(t, RELEASE - 0.01, RELEASE + 0.04) * (1 - ramp(t, HIT, HIT + 0.12))  # only in flight: keep the draw clean
        spin = Matrix.Rotation(t * (14 if i else -18), 4, "Z")
        put(o, f, at(origin, frame_of(direction, up)) @ spin, s, s, s * (s_len if t > RELEASE else 1))

    # recoil blast at the bow
    k = ramp(t, RELEASE, RELEASE + 0.18)
    bs = (0.4 + 1.0 * k) * (1 - ramp(t, RELEASE + 0.08, RELEASE + 0.24)) if t >= RELEASE else 0.0
    for o in BLAST:
        put(o, f, at(center, rot), bs, bs, bs)
    rs = (1 + 7 * k) * (1 - ramp(t, RELEASE + 0.1, RELEASE + 0.2)) if t >= RELEASE else 0.0
    put(BLAST_RING, f, at(center, rot), rs, rs, 1 if rs > 0.02 else 0.0)

    # ground scar + thorns torn up along the flight path
    flat = Vector((direction.x, 0, direction.z)).normalized()
    start = Vector((nock.x, GROUND_RY + 0.06, nock.z)) + flat * 5
    length = Vector((TARGET.x - start.x, 0, TARGET.z - start.z)).length
    side_v = flat.cross(Vector((0, 1, 0)))
    for i, (o, off, yaw) in enumerate(SCAR):
        u = i / len(SCAR)
        born = RELEASE + (HIT - RELEASE) * u
        s = ramp(t, born, born + 0.05) * (1 - ramp(t, 1.45 + 0.3 * u, 1.9 + 0.2 * u))
        p = start + flat * (length * u) + side_v * off
        put(o, f, at(p, frame_of(flat, Vector((0, 1, 0))) @ Matrix.Rotation(math.radians(yaw), 4, "Y")), s, s, s)
    for o, off, u, tilt in SPIKES:
        born = RELEASE + (HIT - RELEASE) * u + 0.02
        s = ramp(t, born, born + 0.07) * (1 - ramp(t, 1.05 + 0.3 * u, 1.45 + 0.3 * u))
        p = start + flat * (length * u) + side_v * off
        lean = Matrix.Rotation(math.radians(tilt) * (1 if off < 0 else -1), 4, frame_of(flat, Vector((0, 1, 0))).to_3x3().col[2])
        put(o, f, at(p, lean), s, s * 1.2, s)

    # impact on the target, then the wound bleeds
    face = frame_of(direction, Vector((0, 1, 0)))
    k = ramp(t, HIT, HIT + 0.14)
    for i, o in enumerate(FLASH):
        s = (0.35 + 0.65 * k) * (1 - ramp(t, HIT + 0.07 + 0.02 * i, HIT + 0.2 + 0.02 * i)) if t >= HIT else 0.0
        put(o, f, at(TARGET - direction * (1.2 + 0.1 * i), face) @ Matrix.Rotation(i * 0.4 + t * 2, 4, "Z"), s, s, 1 if s > 0.02 else 0.0)
    for i, o in enumerate(SIDE_FLASH):
        s = (0.4 + 0.8 * k) * (1 - ramp(t, HIT + 0.1 + 0.05 * i, HIT + 0.3 + 0.05 * i)) if t >= HIT else 0.0
        put(o, f, at(TARGET, face @ Matrix.Rotation(math.radians(90), 4, "Y")) @ Matrix.Rotation(i * 0.5 - t * 3, 4, "Z"), s, s, 1 if s > 0.02 else 0.0)
    rs = (1 + 5.5 * ramp(t, HIT, HIT + 0.3)) * (1 - ramp(t, HIT + 0.18, HIT + 0.34)) if t >= HIT else 0.0
    put(HIT_RING, f, at(Vector((TARGET.x, GROUND_RY + 0.1, TARGET.z)), Matrix.Rotation(math.radians(-90), 4, "X")), rs, rs, 1 if rs > 0.02 else 0.0)
    for o, dx, dy, dz, delay in DROPS:
        k = (t - HIT - delay) / 0.5
        s = 1 - ramp(k, 0.7, 1.0) if 0 <= k <= 1 else 0.0
        p = TARGET + Vector((dx, dy - 3.2 * max(0.0, k) ** 2, dz))
        put(o, f, at(p, Matrix.Identity(4)), s, s, s)

    # the great bow shatters and the light streams back into the real bow
    for o, along, jitter in SHARDS:
        k = ramp(t, 0.98 + 0.05 * abs(along), 1.34 + 0.06 * abs(along))
        if t < 0.98 or k >= 1:
            put(o, f, Matrix.Identity(4), 0.0, 0.0, 0.0)
            continue
        side = 1 if along > 0 else -1
        a = abs(along)
        start_p = at(center, rot) @ Vector((0, side * (0.55 + (6.2 if side > 0 else 4.1) * a), 1.0 * a * a))
        p = start_p.lerp(P, k * k) + (rot.to_3x3() @ jitter) * math.sin(math.pi * k)
        v = (P - p).normalized() if (P - p).length > 0.1 else Vector((0, 1, 0))
        x = v.orthogonal().normalized()
        m = Matrix((x, v, x.cross(v))).transposed().to_4x4()
        m.translation = p
        s = 1 - 0.7 * k
        put(o, f, m, s, s, s)

# ------------------------------------------------------------------ stage: dark view, big floor, two cameras, buttons
for o in list(coll.objects):
    if o.name.endswith("Ground"):
        bpy.data.objects.remove(o, do_unlink=True)
me = bpy.data.meshes.new("BR_Floor")
me.from_pydata([(-20, -30, 0), (20, -30, 0), (20, 24, 0), (-20, 24, 0)], [], [(0, 1, 2, 3)])
me.materials.append(mat("BR_Floor", (0.045, 0.06, 0.07), 1.0))
coll.objects.link(bpy.data.objects.new("BR_Floor", me))


def camera(name, loc, look, lens):
    cam = bpy.data.objects.get(name)
    if cam is None or cam.name not in coll.objects:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


CAM_WIDE = camera("BR_CamWide", (-43.0, 2.0, 15.0), (0.0, -3.5, 4.0), 36)
CAM_NEAR = camera("BR_CamNear", (-19.0, -3.0, 9.0), (0.0, 9.0, 5.0), 32)
CAM_GAME = camera("BR_CamGame", (-17.0, 33.0, 20.0), (0.0, 2.0, 3.5), 40)  # behind and above, like playing
scn.camera = CAM_WIDE
scn.frame_set(int(0.46 * FPS))
if not scn.world:
    scn.world = bpy.data.worlds.new("BR_World")
scn.world.color = (0.02, 0.028, 0.05)


def setup_view():
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "SOLID"
            sp.shading.color_type = "MATERIAL"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (0.02, 0.028, 0.05)
            sp.overlay.show_overlays = False
            sp.region_3d.view_perspective = "CAMERA"
            sp.show_region_ui = True


setup_view()


class BR_OT_play(bpy.types.Operator):
    bl_idname = "bowrw.play"
    bl_label = "Play"
    speed: bpy.props.FloatProperty(default=1.0)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = context.scene
        if self.cam:
            s.camera = bpy.data.objects[self.cam]
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        # slow motion = fewer frames per second
        s.render.fps = max(1, int(round(FPS * self.speed)))
        s.frame_set(0)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class BR_PT_panel(bpy.types.Panel):
    bl_label = "Bow rework"
    bl_idname = "BR_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "BowRework"

    def draw(self, context):
        col = self.layout.column()
        col.label(text="Serrated Arrow")
        for text, speed in (("Play (real speed)", 1.0), ("Play slow 1/3", 0.33)):
            op = col.operator("bowrw.play", text=text, icon="PLAY")
            op.speed, op.cam = speed, ""
        col.separator()
        col.label(text="Camera")
        for text, cam in (("Side (wide)", "BR_CamWide"), ("Close on archer", "BR_CamNear"), ("Like in game", "BR_CamGame")):
            op = col.operator("bowrw.play", text=text, icon="CAMERA_DATA")
            op.speed, op.cam = 0.33, cam


for cls in (BR_OT_play, BR_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
print("[BOW REWORK] objects", len(ALL), "frames", NF)
