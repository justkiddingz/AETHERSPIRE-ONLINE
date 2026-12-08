"""
Aetherspire Online - FLOOR 2 MONSTERS: Idle / Walk / Attack (+ second attack) preview of the concepts (user 2026-12-09).
Builds the concepts (f2_rework_concepts.py), gives every moving part a pivot and keys the clips on one timeline.
Side panel: N > "F2 Monsters" - one button per monster per move. Preview only: no export, nothing goes in game yet.
Axes: front = -Y. +rx = lean / nod forward, jaw open, tail up; a hanging leg or arm swings FORWARD with -rx.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f2_rework_anim.py", encoding="utf-8").read())
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f2_rework_concepts.py"), encoding="utf-8").read())

sc = bpy.data.scenes["F2Rework"]
bpy.context.window.scene = sc
S, C = math.sin, math.cos
FPS = 24
CLIPS = {"idle": (1, 48), "walk": (61, 156), "attack": (171, 230), "attack2": (241, 300)}
WALK_FRAMES = {"BogGolem": 48, "SwampLurker": 32, "MarshStalker": 36, "Bogtoad": 32, "MireLeech": 32}
ZERO = 0.001


def k(t, *keys):
    """Piecewise smooth curve: keys = (time 0..1, value)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            return v0 + (v1 - v0) * u * u * (3 - 2 * u)
    return keys[-1][1]


def arc(t, a, b):
    return S(math.pi * (t - a) / (b - a)) if a < t < b else 0.0


def T(l=(0, 0, 0), r=(0, 0, 0), s=1.0):
    return (l, r, (s, s, s) if isinstance(s, (int, float)) else s)


def sq(v):
    w = 1.0 / math.sqrt(max(1 + v, 0.2))
    return (w, w, 1 + v)


def pair(name, x, y, z, parent):
    return {name + "L": ((-x, y, z), parent), name + "R": ((x, y, z), parent)}


# ------------------------------------------------------------------ attack effects (preview pieces, hidden until used)
def fx(name, part, build):
    CUR["root"] = sc.objects[name]
    CUR["part"] = part
    build()
    CUR["root"] = None


fx_mud = M("fxMud", (0.30, 0.21, 0.13), 0.6)
fx_mist = M("fxMist", (0.78, 0.94, 1.0), 0.3, 0, 0.8, 0.8)
fx_spore = M("fxSpore", (0.80, 1.0, 0.25), 0.5, 0, 0.5, 0.75)
fx_bolt = M("fxBolt", (1.0, 0.93, 0.35), 0.3, 0, 3.0)


def drops(mat, radius, n=14, size=0.1, y=0.0):
    def build():
        for i in range(n):
            t = TAU * i / n
            p = V(math.cos(t) * radius, y + math.sin(t) * radius, 0.08 + (i % 3) * 0.05)
            ball(p, size * (1 + 0.5 * (i % 2)), mat, 1, jit=size * 0.2)
            horn(p, (math.cos(t), math.sin(t), 0.9), size * 3, size * 0.6, mat)
        torus((0, y, 0.03), radius * 0.8, 0.035, mat, normal=(0, 0, 1), n=40)
    return build


def tongue_shot():
    tube([(0, -0.74, 0.58), (0.03, -1.6, 0.52), (-0.03, -2.6, 0.50), (0, -3.6, 0.52)],
         [(0.09, 0.04), (0.08, 0.035), (0.075, 0.035), (0.09, 0.04)], TONGUE, n=8)
    ball((0, -3.72, 0.52), (0.17, 0.20, 0.12), TONGUE, 2)


def mist_orb():
    ball((0, -0.52, 0.98), 0.20, fx_mist, 2, jit=0.02)
    for i in range(6):
        t = TAU * i / 6
        blade((math.cos(t) * 0.17, -0.52, 0.98 + math.sin(t) * 0.17), (math.cos(t) * 0.5, 1, math.sin(t) * 0.5),
              (math.sin(t), 0, -math.cos(t)), 0.36, 0.06, fx_mist, th=0.012)


def spore_burst():
    for i in range(26):
        t, u = TAU * i / 13 + (i // 13) * 0.24, 0.12 if i < 13 else 0.55
        d = V(math.cos(t), math.sin(t), u).normalized()
        ball(V(0, 0, 0.7) + d * 1.25, 0.10 + (i % 3) * 0.045, fx_spore, 1, jit=0.03)
    for r, z in ((1.15, 0.12), (0.9, 0.55)):
        torus((0, 0, z), r, 0.03, fx_spore, normal=(0, 0, 1), n=44)


def mud_clump():
    ball((1.12, -0.60, 0.45), (0.34, 0.32, 0.30), fx_mud, 2, jit=0.06)
    for p in ((1.30, -0.70, 0.60), (0.95, -0.50, 0.58), (1.14, -0.82, 0.34)):
        ball(p, 0.11, STONE_D, 1, jit=0.02)


def bolt():
    pts = [V(0, -1.0, 1.55)]
    for i in range(1, 12):
        pts.append(V(0.17 * (-1) ** i, -1.0 - i * 0.34, 1.55 - i * 0.075 + 0.1 * (-1) ** (i // 2)))
    tube(pts, [0.045] * len(pts), fx_bolt, n=5)
    for i in (3, 6, 9):
        tube([pts[i], pts[i] + V(0.34 * (-1) ** i, -0.22, 0.22)], [0.028, 0.006], fx_bolt, n=4)
    ball(pts[-1], 0.13, fx_bolt, 1, jit=0.05)


fx("Bogtoad", "TongueShot", tongue_shot)
fx("Bogtoad", "Splash", drops(fx_mud, 1.35))
fx("Mistwisp", "Orb", mist_orb)
fx("Bloatcap", "Burst", spore_burst)
fx("BogGolem", "Mud", mud_clump)
fx("BogGolem", "Splash", drops(fx_mud, 0.9, 16, 0.12, -1.35))
fx("VoltgillEel", "Bolt", bolt)

# ------------------------------------------------------------------ rigs : part -> (pivot, parent part)
HIDDEN = {"TongueShot", "Splash", "Orb", "Burst", "Mud", "Bolt"}

RIGS = {
    "Bogtoad": {"Body": ((0, 0.1, 0.30), None), "Head": ((0, -0.15, 0.72), "Body"), "Back": ((0, 0.3, 1.05), "Body"),
                "Tongue": ((0.06, -0.72, 0.55), "Head"), "TongueShot": ((0, -0.74, 0.58), "Head"),
                **pair("LegF", 0.46, -0.34, 0.50, None), **pair("LegB", 0.62, 0.35, 0.36, None), "Splash": ((0, 0, 0), None)},
    "MireLeech": {"Body": ((-0.22, 0.05, 0.28), None), "Tail": ((-0.35, 0.45, 0.20), "Body"), "N1": ((0.12, -0.02, 0.50), "Body"),
                  "N2": ((0.12, 0.08, 0.84), "N1"), "N3": ((0.02, -0.12, 1.15), "N2"), "Head": ((0, -0.40, 1.26), "N3"),
                  "Ground": ((0, 0, 0), None)},
    "Mistwisp": {"Body": ((0, 0, 0.90), None), "Head": ((0, 0, 1.36), "Body"), **pair("Arm", 0.24, 0, 1.18, "Body"),
                 "Lantern": ((0, -0.52, 1.10), "Body"), "Motes": ((0, 0, 1.0), None), "Orb": ((0, -0.52, 0.98), None)},
    "SwampLurker": {"Body": ((0, 0, 0.40), None), "Head": ((0, -0.55, 0.50), "Body"), "Jaw": ((0, -0.65, 0.38), "Head"),
                    "Tail": ((0, 0.74, 0.35), "Body"), "Back": ((0, 0.1, 0.65), "Body"),
                    **pair("LegF", 0.30, -0.38, 0.42, None), **pair("LegB", 0.30, 0.45, 0.42, None)},
    "Bloatcap": {"Body": ((0, 0, 0.28), None), "Head": ((0, -0.45, 0.80), "Body"), "Cap": ((0.06, 0.06, 1.25), "Body"),
                 **pair("Arm", 0.54, -0.20, 0.66, "Body"), **pair("Leg", 0.28, 0, 0.34, None), "Burst": ((0, 0, 0.7), None)},
    "MarshStalker": {"Body": ((0, 0.10, 1.18), None), "Neck": ((0, -0.14, 1.42), "Body"), "Head": ((0, -0.30, 2.22), "Neck"),
                     "Beak": ((0, -0.46, 2.24), "Head"), **pair("Wing", 0.22, -0.06, 1.42, "Body"),
                     **pair("Leg", 0.13, 0.08, 1.12, None), "Ground": ((0, 0, 0), None)},
    "BogGolem": {"Body": ((0, 0.10, 1.00), None), "Head": ((0, -0.30, 1.90), "Body"), "Heart": ((0, -0.40, 1.50), "Body"),
                 "Back": ((0, 0.40, 1.90), "Body"), **pair("Arm", 0.72, 0.06, 1.84, "Body"), **pair("Leg", 0.28, 0.08, 0.98, None),
                 "Mud": ((1.12, -0.60, 0.45), None), "Splash": ((0, -1.35, 0), None)},
    "VoltgillEel": {"Body": ((-0.55, 0.0, 0.24), None), "Tail": ((-0.40, 0.55, 0.18), "Body"), "N1": ((0.32, 0.0, 0.62), "Body"),
                    "N2": ((0.20, 0.30, 1.02), "N1"), "N3": ((-0.04, 0.16, 1.42), "N2"), "Head": ((0, -0.38, 1.60), "N3"),
                    "Jaw": ((0, -0.56, 1.50), "Head"), **pair("Gill", 0.15, -0.44, 1.60, "Head"),
                    "Bolt": ((0, -1.0, 1.55), "Head"), "Ground": ((0, 0, 0), None)},
}


def build_rig(name):
    root = sc.objects[name]
    meshes = [o for o in root.children if "part" in o]
    bpy.context.view_layer.update()

    def empty(n, parent, loc):
        e = bpy.data.objects.new(f"{name}__{n}", None)
        sc.collection.objects.link(e)
        e.empty_display_size = 0.05
        e.parent = parent
        e.location = loc
        return e

    nodes = {"Move": empty("Move", root, (0, 0, 0))}
    pivots = {"Move": Vector((0, 0, 0))}
    todo = dict(RIGS[name])
    while todo:
        for pn, (piv, par) in list(todo.items()):
            par = par or "Move"
            if par in nodes:
                nodes[pn] = empty(pn, nodes[par], Vector(piv) - pivots[par])
                pivots[pn] = Vector(piv)
                del todo[pn]
    for o in meshes:
        pn = o["part"] if o["part"] in nodes else "Body"
        o.parent = nodes[pn]
        o.matrix_parent_inverse.identity()
        o.location = o.location - pivots[pn]          # vertices are in monster space: shift back by the pivot
    rest = {pn: n.location.copy() for pn, n in nodes.items()}
    return nodes, rest


# ------------------------------------------------------------------ 1 Bogtoad : a2 = tongue pull
def bogtoad(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        throat = S(w * 4) * arc(t, 0.0, 0.5)
        p["Body"] = T(s=(1 + 0.025 * S(w * 2), 1, 1 + 0.03 * S(w * 2)))
        p["Head"] = T(r=(3 * S(w), 0, 6 * S(w)), l=(0, 0, 0.015 * throat))
        p["Back"] = T(r=(2 * S(w * 2 - 1), 3 * S(w), 0))
        p["Tongue"] = T(r=(10 * S(w * 2), 0, 8 * S(w * 3)), s=(1, 1 - 0.7 * arc(t, 0.62, 0.9), 1))
    elif clip == "walk":   # one heavy hop per cycle
        up = arc(t, 0.30, 0.80)
        p["Move"] = T(l=(0, 0, 0.52 * up))
        p["Body"] = T(r=(k(t, (0, 0), (0.28, 6), (0.45, -16), (0.70, 10), (0.82, 4), (1, 0)), 0, 0),
                      s=sq(k(t, (0, 0), (0.24, -0.16), (0.40, 0.14), (0.70, 0.03), (0.84, -0.18), (1, 0))))
        for n in "LR":
            p["LegB" + n] = T(r=(k(t, (0, 0), (0.24, -10), (0.45, 52), (0.68, 12), (0.82, -8), (1, 0)), 0, 0))
            p["LegF" + n] = T(r=(k(t, (0, 0), (0.30, 10), (0.50, -34), (0.72, -22), (0.86, 12), (1, 0)), 0, 0))
        p["Back"] = T(r=(k(t, (0, 0), (0.45, 10), (0.82, -14), (0.92, 6), (1, 0)), 0, 0))
        p["Tongue"] = T(r=(30 * up, 0, 0))
    elif clip == "attack":   # leap and belly-slam
        p["Move"] = T(l=(0, k(t, (0, 0), (0.26, 0.18), (0.55, -1.25), (0.78, -1.25), (1, 0)),
                         k(t, (0, 0), (0.26, 0), (0.43, 1.35), (0.49, 1.3), (0.57, 0), (0.82, 0), (0.90, 0.3), (1, 0))))
        p["Body"] = T(r=(k(t, (0, 0), (0.26, 8), (0.38, -26), (0.52, 18), (0.58, 0), (1, 0)), 0, 0),
                      s=sq(k(t, (0, 0), (0.25, -0.26), (0.34, 0.22), (0.50, 0.04), (0.60, -0.38), (0.74, 0.06), (1, 0))))
        for side, n in ((-1, "L"), (1, "R")):
            p["LegB" + n] = T(r=(k(t, (0, 0), (0.25, -14), (0.38, 60), (0.55, -6), (1, 0)), 0, 0))
            p["LegF" + n] = T(r=(k(t, (0, 0), (0.38, -55), (0.55, -10), (1, 0)), side * 14 * arc(t, 0.5, 0.75), 0))
        p["Back"] = T(r=(k(t, (0, 0), (0.45, 12), (0.60, -22), (0.72, 10), (1, 0)), 0, 0))
        p["Splash"] = T(s=k(t, (0, ZERO), (0.54, ZERO), (0.58, 0.4), (0.72, 1.15), (0.82, 1.25), (0.84, ZERO)))
    else:   # rear the head, shoot the tongue, reel in
        p["Body"] = T(r=(k(t, (0, 0), (0.30, -10), (0.42, 10), (0.68, -8), (1, 0)), 0, 0),
                      s=sq(k(t, (0, 0), (0.30, 0.12), (0.45, -0.08), (1, 0))))
        p["Head"] = T(r=(k(t, (0, 0), (0.30, -16), (0.42, 6), (0.68, -10), (1, 0)), 0, 0),
                      l=(0, k(t, (0, 0), (0.30, 0.12), (0.42, -0.14), (0.7, 0.06), (1, 0)), 0))
        out = k(t, (0, ZERO), (0.30, ZERO), (0.44, 1.0), (0.55, 1.0), (0.68, ZERO), (1, ZERO))
        p["TongueShot"] = T(s=(1 if out > 0.02 else ZERO, out, 1 if out > 0.02 else ZERO))
        p["Tongue"] = T(s=k(t, (0, 1), (0.28, ZERO), (0.70, ZERO), (0.82, 1), (1, 1)))
        for n in "LR":
            p["LegF" + n] = T(r=(k(t, (0, 0), (0.30, 8), (0.44, -12), (1, 0)), 0, 0))
    return p


# ------------------------------------------------------------------ 2 Mire Leech
def leech(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Body"] = T(s=(1 + 0.02 * S(w * 2), 1, 1 + 0.03 * S(w * 2)))
        for i, n in enumerate(("N1", "N2", "N3")):
            p[n] = T(r=(4 * S(w * 2 - i * 0.9), 8 * S(w - i * 0.8), 0))
        p["Head"] = T(r=(-4 * S(w * 2 - 2.4), 0, 14 * S(w - 2.2)), s=1 + 0.05 * S(w * 4))
        p["Tail"] = T(r=(0, 0, 16 * S(w)))
    elif clip == "walk":   # inch forward: stretch out low, then bunch up
        g = S(w)
        p["Move"] = T(l=(0, -0.10 * g, 0))
        p["Body"] = T(s=(1 - 0.06 * g, 1 + 0.16 * g, 1 - 0.07 * g))
        p["N1"] = T(r=(14 + 14 * g, 6 * S(w), 0))
        p["N2"] = T(r=(8 + 12 * S(w - 0.8), 0, 0))
        p["N3"] = T(r=(-6 + 10 * S(w - 1.6), 0, 0))
        p["Head"] = T(r=(-18 - 22 * S(w - 1.2), 0, 8 * S(w)))
        p["Tail"] = T(r=(12 * max(0, -g), 0, 20 * S(w - 1.5)))
    else:   # rear back, strike with the maw, drink (head pulses), let go
        p["Move"] = T(l=(0, k(t, (0, 0), (0.30, 0.10), (0.42, -0.85), (0.76, -0.85), (1, 0)), 0))
        p["N1"] = T(r=(k(t, (0, 0), (0.30, -22), (0.42, 16), (0.76, 14), (1, 0)), 0, 0))
        p["N2"] = T(r=(k(t, (0, 0), (0.30, -20), (0.42, 13), (0.76, 11), (1, 0)), 0, 0))
        p["N3"] = T(r=(k(t, (0, 0), (0.30, -14), (0.42, 9), (0.76, 6), (1, 0)), 0, 0))
        gulp = abs(S(t * TAU * 7)) if 0.44 < t < 0.76 else 0.0
        p["Head"] = T(r=(k(t, (0, 0), (0.30, 24), (0.42, -22), (0.76, -18), (1, 0)), 0, 0),
                      s=k(t, (0, 1), (0.30, 1.28), (0.42, 1.12), (0.76, 1.0), (1, 1)) + 0.16 * gulp)
        p["Body"] = T(s=(1 + 0.08 * gulp, 1 + k(t, (0, 0), (0.30, -0.12), (0.42, 0.18), (1, 0)), 1 + 0.08 * gulp))
        p["Tail"] = T(r=(k(t, (0, 0), (0.30, 22), (0.5, -6), (1, 0)), 0, 24 * S(t * TAU * 3) * arc(t, 0.42, 0.8)))
    return p


# ------------------------------------------------------------------ 3 Mistwisp (ranged mist ball)
def mistwisp(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Move"] = T(l=(0, 0, 0.09 * S(w)))
        p["Body"] = T(r=(2 * S(w), 3 * S(w + 1), 7 * S(w)))
        p["Head"] = T(r=(5 * S(w * 2), 0, -12 * S(w)))
        p["ArmL"] = T(l=(0, 0, 0.05 * S(w * 2)), r=(6 * S(w * 2), 0, 0))
        p["ArmR"] = T(l=(0, 0, 0.05 * S(w * 2 + 2)), r=(6 * S(w * 2 + 2), 0, 0))
        p["Lantern"] = T(r=(0, 10 * S(w * 2), 0), l=(0, 0, 0.03 * S(w * 2 - 1)))
        p["Motes"] = T(r=(0, 0, 360 * t))
    elif clip == "walk":   # glide
        p["Move"] = T(l=(0, 0, 0.08 + 0.07 * S(w)))
        p["Body"] = T(r=(18 + 3 * S(w), 5 * S(w), 0))
        p["Head"] = T(r=(-12, 0, 0))
        p["ArmL"] = T(r=(30 + 8 * S(w), 0, 0))
        p["ArmR"] = T(r=(30 - 8 * S(w), 0, 0))
        p["Lantern"] = T(r=(16 * S(w), 0, 0))
        p["Motes"] = T(r=(0, 0, 360 * t), l=(0, 0.22, -0.05))
    else:   # lift the lantern, wind gathers, throw the mist ball
        p["Move"] = T(l=(0, k(t, (0, 0), (0.42, 0.16), (0.55, -0.12), (1, 0)), k(t, (0, 0), (0.42, 0.3), (0.60, 0.05), (1, 0))))
        p["Body"] = T(r=(k(t, (0, 0), (0.42, -14), (0.55, 20), (0.75, 8), (1, 0)), 0, 0))
        p["Head"] = T(r=(k(t, (0, 0), (0.42, -10), (0.55, 12), (1, 0)), 0, 0))
        lift = k(t, (0, 0), (0.42, 0.55), (0.55, 0.08), (0.75, 0.05), (1, 0))
        p["Lantern"] = T(l=(0, k(t, (0, 0), (0.42, 0.05), (0.55, -0.22), (1, 0)), lift), s=1 + 0.3 * arc(t, 0.2, 0.55))
        for side, n in ((-1, "L"), (1, "R")):
            p["Arm" + n] = T(r=(k(t, (0, 0), (0.42, -70), (0.55, -30), (1, 0)), 0, side * -k(t, (0, 0), (0.42, 14), (1, 0))),
                             l=(0, 0, lift * 0.6))
        p["Motes"] = T(r=(0, 0, k(t, (0, 0), (0.55, 900), (1, 1080))), s=k(t, (0, 1), (0.42, 0.55), (0.58, 1.35), (1, 1)),
                       l=(0, 0, 0.25 * arc(t, 0.1, 0.6)))
        p["Orb"] = T(s=k(t, (0, ZERO), (0.14, ZERO), (0.46, 1.15), (0.86, 1.0), (0.88, ZERO), (1, ZERO)),
                     l=(0, k(t, (0, 0), (0.50, 0), (0.86, -4.4), (0.90, 0), (1, 0)),
                        k(t, (0, 0.2), (0.46, 0.95), (0.60, 0.55), (0.86, 0.0), (0.90, 0), (1, 0))),
                     r=(0, k(t, (0, 0), (0.86, 900), (1, 900)), 0))
    return p


# ------------------------------------------------------------------ 4 Swamp Lurker : a2 = tail sweep
def gait(p, w, swing, lift):
    for n, ph in (("LegFL", 0.0), ("LegBR", 0.0), ("LegFR", math.pi), ("LegBL", math.pi)):
        p[n] = T(r=(-swing * S(w + ph), 0, 0), l=(0, 0, lift * max(0, C(w + ph))))


def lurker(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Body"] = T(s=(1 + 0.018 * S(w * 2), 1, 1 + 0.025 * S(w * 2)))
        p["Head"] = T(r=(-3 * S(w), 0, 8 * S(w)))
        p["Jaw"] = T(r=(4 + 20 * arc(t, 0.45, 0.85), 0, 0))
        p["Tail"] = T(r=(0, 0, 12 * S(w)))
    elif clip == "walk":
        gait(p, w, 24, 0.11)
        p["Body"] = T(r=(0, 3 * S(w), 7 * S(w)), l=(0, 0, 0.025 * abs(C(w))))
        p["Head"] = T(r=(2 * S(w * 2), 0, -10 * S(w)))
        p["Jaw"] = T(r=(6, 0, 0))
        p["Tail"] = T(r=(0, 0, -24 * S(w - 0.6)))
    elif clip == "attack":   # gape and snap
        p["Move"] = T(l=(0, k(t, (0, 0), (0.34, 0.2), (0.48, -0.72), (0.72, -0.68), (1, 0)), 0.14 * arc(t, 0.36, 0.52)))
        p["Body"] = T(r=(k(t, (0, 0), (0.34, -7), (0.48, 4), (1, 0)), 0, 0))
        p["Head"] = T(r=(k(t, (0, 0), (0.34, -30), (0.46, -22), (0.52, 8), (0.72, 2), (1, 0)), 0,
                         9 * S(t * TAU * 8) * arc(t, 0.54, 0.74)))
        p["Jaw"] = T(r=(k(t, (0, 4), (0.34, 52), (0.45, 56), (0.51, 0), (0.80, 0), (1, 4)), 0, 0))
        for n in "LR":
            p["LegF" + n] = T(r=(k(t, (0, 0), (0.34, 14), (0.48, -22), (0.72, -8), (1, 0)), 0, 0))
            p["LegB" + n] = T(r=(k(t, (0, 0), (0.34, -12), (0.48, 28), (1, 0)), 0, 0))
        p["Tail"] = T(r=(k(t, (0, 0), (0.34, 14), (0.5, -4), (1, 0)), 0, 0))
    else:   # wind up one way, spin the whole body, tail lashes the circle
        spin = k(t, (0, 0), (0.28, -38), (0.62, 360), (0.74, 372), (1, 360))
        p["Move"] = T(r=(0, 0, spin), l=(0, 0, 0.18 * arc(t, 0.30, 0.64)))
        p["Body"] = T(r=(0, k(t, (0, 0), (0.45, -9), (0.7, 0), (1, 0)), 0),
                      s=(1, 1, k(t, (0, 1), (0.28, 0.84), (0.45, 1.05), (0.68, 0.92), (1, 1))))
        p["Tail"] = T(r=(k(t, (0, 0), (0.30, 6), (0.46, 20), (0.70, 0), (1, 0)), 0,
                         k(t, (0, 0), (0.28, 42), (0.46, -52), (0.64, -22), (0.80, 14), (1, 0))))
        p["Head"] = T(r=(0, 0, k(t, (0, 0), (0.28, 22), (0.48, -26), (0.72, 0), (1, 0))))
        p["Jaw"] = T(r=(k(t, (0, 4), (0.30, 24), (0.70, 20), (1, 4)), 0, 0))
        for n in "LR":
            p["LegF" + n] = T(r=(0, (-1 if n == "L" else 1) * -14 * arc(t, 0.3, 0.7), 0))
            p["LegB" + n] = T(r=(0, (-1 if n == "L" else 1) * -14 * arc(t, 0.3, 0.7), 0))
    return p


# ------------------------------------------------------------------ 5 Bloatcap (spore burst)
def bloatcap(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Body"] = T(s=(1 + 0.045 * S(w * 2), 1 + 0.045 * S(w * 2), 1 + 0.025 * S(w * 2 + 1)))
        p["Cap"] = T(r=(5 * S(w * 2 - 1), 6 * S(w), 0), l=(0, 0, 0.035 * max(0, S(w * 2))))
        p["Head"] = T(r=(0, 0, 4 * S(w)))
        p["ArmL"] = T(r=(8 * S(w), 0, 0))
        p["ArmR"] = T(r=(-8 * S(w), 0, 0))
    elif clip == "walk":   # waddle
        s = S(w)
        p["Move"] = T(l=(0, 0, 0.07 * abs(C(w))))
        p["Body"] = T(r=(5, 13 * s, 6 * s), s=sq(0.06 * C(2 * w)))
        p["Cap"] = T(r=(8 * S(w * 2 - 0.9), -8 * S(w - 0.7), 0), l=(0, 0, 0.05 * max(0, S(w * 2 - 1.2))))
        for n, ph in (("L", 0.0), ("R", math.pi)):
            p["Leg" + n] = T(l=(0, -0.17 * S(w + ph), 0.13 * max(0, C(w + ph))))
        p["ArmL"] = T(r=(30 * s, 0, 0))
        p["ArmR"] = T(r=(-30 * s, 0, 0))
    else:   # swell and tremble, burst spores all round, sag, refill
        swell = k(t, (0, 0), (0.18, 0.10), (0.46, 0.42), (0.52, 0.46), (0.57, -0.22), (0.74, -0.16), (1, 0))
        shake = S(t * TAU * 22) * k(t, (0, 0), (0.2, 0.2), (0.5, 1.0), (0.55, 0), (1, 0))
        p["Move"] = T(l=(0.035 * shake, 0, 0.18 * arc(t, 0.53, 0.66)))
        p["Body"] = T(s=(1 + swell, 1 + swell, 1 + swell * 0.75), r=(0, 3 * shake, 0))
        p["Cap"] = T(l=(0, 0, k(t, (0, 0), (0.50, 0.06), (0.60, 0.65), (0.74, 0.0), (0.82, 0.08), (0.9, 0))),
                     r=(0, k(t, (0, 0), (0.62, 28), (0.80, 0), (1, 0)) + 6 * shake, 0))
        for side, n in ((-1, "L"), (1, "R")):
            p["Arm" + n] = T(r=(0, side * -k(t, (0, 0), (0.46, 45), (0.57, 70), (1, 0)), 0))
        p["Burst"] = T(s=k(t, (0, ZERO), (0.52, ZERO), (0.55, 0.55), (0.72, 1.6), (0.84, 1.95), (0.86, ZERO), (1, ZERO)),
                       r=(0, 0, k(t, (0, 0), (0.55, 0), (0.86, 40), (1, 40))))
    return p


# ------------------------------------------------------------------ 6 Marsh Stalker (beak thrust)
def stalker(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        look = k(t, (0, 0), (0.18, 24), (0.45, 24), (0.62, -22), (0.85, -22), (1, 0))
        p["Body"] = T(r=(2 * S(w), 0, 0), l=(0, 0, 0.012 * S(w * 2)))
        p["Neck"] = T(r=(4 * S(w * 2), 0, look * 0.4))
        p["Head"] = T(r=(-4 * S(w * 2) + 6 * arc(t, 0.46, 0.56), 0, look * 0.6))
        flap = arc(t, 0.70, 0.92)
        for side, n in ((-1, "L"), (1, "R")):
            p["Wing" + n] = T(r=(0, -side * 22 * flap, 0))
    elif clip == "walk":   # high careful steps, head leading
        for n, ph in (("L", 0.0), ("R", math.pi)):
            p["Leg" + n] = T(r=(-26 * S(w + ph), 0, 0), l=(0, 0, 0.20 * max(0, C(w + ph))))
        p["Body"] = T(l=(0, 0, 0.05 * abs(C(w))), r=(4, 4 * S(w), 0))
        p["Neck"] = T(r=(12 * S(w * 2), 0, 0))
        p["Head"] = T(r=(-12 * S(w * 2), 0, 0))
        for side, n in ((-1, "L"), (1, "R")):
            p["Wing" + n] = T(r=(0, -side * (4 + 5 * S(w * 2)), 0))
    else:   # draw the neck back, spread the wings, stab down and forward
        p["Move"] = T(l=(0, k(t, (0, 0), (0.36, 0.14), (0.48, -0.72), (0.66, -0.68), (1, 0)), 0))
        p["Body"] = T(r=(k(t, (0, 0), (0.36, -14), (0.48, 34), (0.66, 28), (1, 0)), 0, 0),
                      l=(0, 0, k(t, (0, 0), (0.36, 0.05), (0.48, -0.18), (0.7, -0.14), (1, 0))))
        p["Neck"] = T(r=(k(t, (0, 0), (0.36, -46), (0.48, 62), (0.66, 56), (1, 0)), 0, 0))
        p["Head"] = T(r=(k(t, (0, 0), (0.36, 56), (0.48, -46), (0.66, -40), (1, 0)), 0, 0),
                      l=(0, k(t, (0, 0), (0.36, 0.08), (0.48, -0.16), (0.66, -0.1), (1, 0)), 0))
        for side, n in ((-1, "L"), (1, "R")):
            p["Wing" + n] = T(r=(0, -side * k(t, (0, 0), (0.36, 58), (0.50, 20), (0.66, 30), (1, 0)),
                                 -side * k(t, (0, 0), (0.36, 24), (0.50, -8), (1, 0))))
        p["LegL"] = T(r=(k(t, (0, 0), (0.48, -26), (0.66, -24), (1, 0)), 0, 0))
        p["LegR"] = T(r=(k(t, (0, 0), (0.48, 18), (0.66, 16), (1, 0)), 0, 0))
    return p


# ------------------------------------------------------------------ 7 Bog Golem : a2 = mud throw
def golem(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        b = S(w)
        p["Body"] = T(r=(2 * b, 0, 4 * S(w)), s=(1 + 0.012 * S(w * 2), 1, 1 + 0.018 * S(w * 2)))
        p["Head"] = T(r=(3 * S(w * 2), 0, 14 * S(w - 0.5)))
        p["ArmL"] = T(r=(5 * S(w - 0.8), -3 * b, 0))
        p["ArmR"] = T(r=(5 * S(w + 0.8), 3 * b, 0))
        p["Heart"] = T(s=1 + 0.06 * max(0, S(w * 4)))
    elif clip == "walk":
        s = S(w)
        for n, ph in (("L", 0.0), ("R", math.pi)):
            p["Leg" + n] = T(r=(-22 * S(w + ph), 0, 0), l=(0, 0, 0.16 * max(0, C(w + ph))))
        p["Body"] = T(r=(10 + 3 * S(w * 2), 6 * s, 8 * s), l=(0, 0, 0.07 * abs(C(w))))
        p["Head"] = T(r=(-6, 0, -6 * s))
        p["ArmL"] = T(r=(24 * s, -4, 0))
        p["ArmR"] = T(r=(-24 * s, 4, 0))
        p["Back"] = T(r=(3 * S(w * 2 - 1), 0, 0))
    elif clip == "attack":   # both fists up, crash them down
        p["Move"] = T(l=(0, k(t, (0, 0), (0.45, 0.06), (0.56, -0.45), (0.80, -0.45), (1, 0)), 0))
        p["Body"] = T(r=(k(t, (0, 0), (0.42, -20), (0.48, -22), (0.56, 32), (0.78, 28), (1, 0)), 0, 0),
                      l=(0, 0, k(t, (0, 0), (0.42, 0.14), (0.56, -0.26), (0.78, -0.2), (1, 0))))
        p["Head"] = T(r=(k(t, (0, 0), (0.42, -10), (0.56, -18), (1, 0)), 0, 0))
        for side, n in ((-1, "L"), (1, "R")):
            p["Arm" + n] = T(r=(k(t, (0, 0), (0.42, -158), (0.48, -166), (0.56, -52), (0.78, -48), (1, 0)),
                                side * k(t, (0, 0), (0.42, -18), (0.56, 8), (1, 0)), 0))
        for n in "LR":
            p["Leg" + n] = T(r=(k(t, (0, 0), (0.56, -10), (0.8, -10), (1, 0)), 0, 0))
        p["Splash"] = T(s=k(t, (0, ZERO), (0.54, ZERO), (0.58, 0.45), (0.72, 1.1), (0.82, 1.2), (0.84, ZERO), (1, ZERO)))
        p["Heart"] = T(s=1 + 0.25 * arc(t, 0.2, 0.6))
    else:   # scoop a clod with the right fist, wind back, hurl it
        p["Body"] = T(r=(k(t, (0, 0), (0.22, 28), (0.44, -14), (0.58, 22), (0.80, 12), (1, 0)), 0,
                         k(t, (0, 0), (0.22, -14), (0.44, 34), (0.58, -26), (0.80, -14), (1, 0))),
                      l=(0, 0, k(t, (0, 0), (0.22, -0.22), (0.44, 0.04), (1, 0))))
        p["Head"] = T(r=(0, 0, k(t, (0, 0), (0.22, 10), (0.44, -26), (0.58, 18), (1, 0))))
        p["ArmR"] = T(r=(k(t, (0, 0), (0.22, -38), (0.44, 62), (0.54, -105), (0.66, -122), (1, 0)),
                         k(t, (0, 0), (0.44, 22), (0.58, -6), (1, 0)), 0))
        p["ArmL"] = T(r=(k(t, (0, 0), (0.44, -48), (0.58, 26), (1, 0)), 0, 0))
        p["Mud"] = T(s=k(t, (0, ZERO), (0.14, ZERO), (0.24, 1.0), (0.84, 1.0), (0.86, ZERO), (1, ZERO)),
                     l=(k(t, (0, 0), (0.44, 0.15), (0.56, -0.55), (0.84, -1.12), (1, 0)),
                        k(t, (0, 0), (0.24, 0), (0.44, 1.25), (0.54, -0.2), (0.84, -4.6), (0.9, 0), (1, 0)),
                        k(t, (0, 0), (0.24, 0), (0.44, 1.15), (0.54, 2.5), (0.70, 2.1), (0.84, -0.2), (0.9, 0), (1, 0))),
                     r=(k(t, (0, 0), (0.54, 0), (0.84, 540), (1, 540)), 0, 0))
    return p


# ------------------------------------------------------------------ 8 Voltgill Eel (line shock)
def eel(clip, t):
    p = {}
    w = t * TAU

    def gills(spread, sweep=0.0):
        for side, n in ((-1, "L"), (1, "R")):
            p["Gill" + n] = T(r=(0, -side * spread, -side * sweep))

    if clip == "idle":
        p["N1"] = T(r=(3 * S(w * 2), 7 * S(w), 0))
        p["N2"] = T(r=(3 * S(w * 2 - 1), 7 * S(w - 0.9), 0))
        p["N3"] = T(r=(-4 * S(w * 2 - 2), -8 * S(w - 1.8), 0))
        p["Head"] = T(r=(-2 * S(w * 2 - 2.6), 6 * S(w - 2.4), 10 * S(w)))
        p["Jaw"] = T(r=(6 + 6 * S(w * 2), 0, 0))
        p["Tail"] = T(r=(0, 0, 14 * S(w + 1)))
        gills(5 + 10 * S(w * 3), 6 * S(w * 3 - 1))
    elif clip == "walk":   # slither: a side-to-side wave running from tail to head
        p["Move"] = T(l=(0.10 * S(w), 0, 0))
        p["Body"] = T(r=(0, 0, 11 * S(w)))
        p["Tail"] = T(r=(0, 0, 30 * S(w + 1.4)))
        p["N1"] = T(r=(6, 0, -16 * S(w - 0.8)))
        p["N2"] = T(r=(6, 7 * S(w - 1.6), -8 * S(w - 1.6)))
        p["N3"] = T(r=(4, 0, 10 * S(w - 2.4)))
        p["Head"] = T(r=(-10, 0, 3 * S(w - 3.0)))
        p["Jaw"] = T(r=(6, 0, 0))
        gills(-6 + 7 * S(w * 2), -18)
    else:   # rear up, gills wide and quivering, then loose a straight bolt
        shake = S(t * TAU * 20) * k(t, (0, 0), (0.2, 0.3), (0.44, 1.0), (0.5, 0), (1, 0))
        p["N1"] = T(r=(k(t, (0, 0), (0.42, -12), (0.52, 10), (0.76, 8), (1, 0)), 0, 0))
        p["N2"] = T(r=(k(t, (0, 0), (0.42, -14), (0.52, 14), (0.76, 12), (1, 0)), 0, 0))
        p["N3"] = T(r=(k(t, (0, 0), (0.42, -8), (0.52, 16), (0.76, 12), (1, 0)), 0, 0))
        p["Head"] = T(r=(k(t, (0, 0), (0.42, 18), (0.52, -28), (0.76, -24), (1, 0)) + 3 * shake, 0, 4 * shake),
                      l=(0.012 * shake, 0, 0))
        p["Jaw"] = T(r=(k(t, (0, 6), (0.42, 14), (0.50, 52), (0.76, 48), (1, 6)), 0, 0))
        gills(k(t, (0, 0), (0.40, 26), (0.52, -14), (0.76, -10), (1, 0)) + 7 * shake,
              k(t, (0, 0), (0.40, 28), (0.52, -14), (1, 0)))
        p["Tail"] = T(r=(k(t, (0, 0), (0.42, 16), (0.55, -4), (1, 0)), 0, 8 * shake))
        flick = 0.75 + 0.25 * (1 if int(t * 90) % 2 == 0 else 0)
        on = 0.51 < t < 0.76
        p["Bolt"] = T(s=(flick if on else ZERO, k(t, (0, ZERO), (0.51, 0.1), (0.57, 1.0), (1, 1.0)) if on else ZERO,
                         flick if on else ZERO))
    return p


POSES = {"Bogtoad": bogtoad, "MireLeech": leech, "Mistwisp": mistwisp, "SwampLurker": lurker, "Bloatcap": bloatcap,
         "MarshStalker": stalker, "BogGolem": golem, "VoltgillEel": eel}
# button text per move (only the moves a monster has)
MOVES = {
    "Bogtoad": {"attack": "Leap slam", "attack2": "Tongue pull"},
    "MireLeech": {"attack": "Blood suck"},
    "Mistwisp": {"attack": "Mist ball"},
    "SwampLurker": {"attack": "Bite", "attack2": "Tail sweep"},
    "Bloatcap": {"attack": "Spore burst"},
    "MarshStalker": {"attack": "Beak stab"},
    "BogGolem": {"attack": "Slam", "attack2": "Mud throw"},
    "VoltgillEel": {"attack": "Shock line"},
}


def key_monster(name):
    nodes, rest = build_rig(name)
    for clip, (a, b) in CLIPS.items():
        n = b - a + 1
        use = clip if clip != "attack2" or "attack2" in MOVES[name] else "attack"
        for f in range(a, b + 1):
            if clip == "walk":
                cyc = WALK_FRAMES.get(name, 24)
                t = ((f - a) % cyc) / cyc
            elif clip == "idle":
                t = (f - a) / n
            else:
                t = min(1.0, (f - a) / (n - 1) * 1.1)      # a short rest on the last pose
            p = POSES[name](use, t)
            for pn, node in nodes.items():
                if pn in p:
                    l, r, s = p[pn]
                else:
                    l, r, s = (0, 0, 0), (0, 0, 0), ((ZERO,) * 3 if pn in HIDDEN else (1, 1, 1))
                node.location = rest[pn] + Vector(l)
                node.rotation_euler = [math.radians(v) for v in r]
                node.scale = s
                for path in ("location", "rotation_euler", "scale"):
                    node.keyframe_insert(path, frame=f)


CAM_ALL_NAME = CAM_ALL.name
for name in POSES:
    key_monster(name)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = CLIPS["idle"]
sc.frame_set(1)

# ------------------------------------------------------------------ cameras per monster + side panel
LABELS = {name: lab.title() for _, name, _x, _y, _yaw, lab, _s in LINE}
HEIGHT = {"Bogtoad": 1.7, "MireLeech": 1.8, "Mistwisp": 2.3, "SwampLurker": 1.5, "Bloatcap": 1.9, "MarshStalker": 2.5,
          "BogGolem": 2.8, "VoltgillEel": 2.1}
for _, name, x, y, yaw, _l, _s in LINE:
    h = HEIGHT[name]
    cam = camera("STAGE_solo_" + name, (0, 0, 0), 1, 0, 45)
    a = math.radians(yaw - 52)                              # three-quarter side view so the lunges and shots read
    fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    target = Vector((x, y, h * 0.46)) + fwd * 1.0
    cam.location = target + Vector((math.sin(a), -math.cos(a), 0.34)).normalized() * (5.2 + h * 1.9)
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def show(only):
    for o in sc.objects:
        if o.name.startswith("STAGE_solo_"):
            continue
        top = o
        while top.parent:
            top = top.parent
        owner = next((n for n in POSES if top.name == n or o.name.endswith("_" + n)), None)
        o.hide_set(bool(only and owner and owner != only))


class F2M_OT_play(bpy.types.Operator):
    bl_idname = "f2m.play"
    bl_label = "Play"
    who: bpy.props.StringProperty(default="")
    clip: bpy.props.StringProperty(default="idle")

    def execute(self, context):
        scene = bpy.data.scenes["F2Rework"]
        context.window.scene = scene
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        show(self.who)
        scene.camera = scene.objects["STAGE_solo_" + self.who if self.who else CAM_ALL_NAME]
        for area in context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        scene.frame_start, scene.frame_end = CLIPS[self.clip]
        scene.frame_set(CLIPS[self.clip][0])
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class F2M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 2 monsters"
    bl_idname = "F2M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F2 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.label(text="All monsters")
        row = col.row(align=True)
        row.scale_y = 1.4
        for clip, text in (("idle", "Idle"), ("walk", "Walk"), ("attack", "Attack 1"), ("attack2", "Attack 2")):
            op = row.operator("f2m.play", text=text)
            op.who, op.clip = "", clip
        for name in POSES:
            col.separator()
            col.label(text=LABELS[name])
            row = col.row(align=True)
            for clip in ("idle", "walk"):
                op = row.operator("f2m.play", text=clip.title())
                op.who, op.clip = name, clip
            row = col.row(align=True)
            for clip, text in MOVES[name].items():
                op = row.operator("f2m.play", text=text, icon="PLAY")
                op.who, op.clip = name, clip
        self.layout.label(text="Space = pause")


for old_name in ("F2M_PT_panel", "F2M_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (F2M_OT_play, F2M_PT_panel):
    bpy.utils.register_class(cls)

sc.camera = CAM_ALL
for window in bpy.context.window_manager.windows:
    for area in window.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.show_region_ui = True
            space.region_3d.view_perspective = "CAMERA"
            space.shading.type = "SOLID"                    # rendered playback froze Blender before
            space.shading.color_type = "MATERIAL"
            space.shading.light = "STUDIO"
            space.overlay.show_overlays = False


def check_sheet(path_dir, name, clip, times):
    """small solid-shading stills of one move, to check the poses"""
    scn = sc
    show(name)
    scn.camera = scn.objects["STAGE_solo_" + name]
    for o in scn.objects:
        o.hide_render = o.hide_get()
    eng = scn.render.engine
    scn.render.engine = "BLENDER_WORKBENCH"
    scn.display.shading.light, scn.display.shading.color_type = "STUDIO", "MATERIAL"
    scn.render.resolution_x, scn.render.resolution_y = 420, 320
    a, b = CLIPS[clip]
    out = []
    for i, tm in enumerate(times):
        scn.frame_set(int(a + (b - a) * tm / 1.1))
        f = os.path.join(path_dir, "%s_%s_%d.png" % (name, clip, i))
        scn.render.filepath = f
        bpy.ops.render.render(write_still=True, scene=scn.name)
        out.append(f)
    scn.render.engine = eng
    for o in scn.objects:
        o.hide_render = False
    show("")
    return out


print("F2 anim ready")
