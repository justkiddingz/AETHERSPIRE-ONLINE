"""
Aetherspire Online - FLOOR 1 MONSTER REWORK: Idle / Walk / Attack preview of the 10 concepts (user 2026-12-09).
Builds the concepts (f1_rework_concepts.py), gives every moving part a pivot and keys three clips on one timeline.
Side panel: N > "F1 Monsters" - one button per monster per clip. Preview only: no export, nothing goes in game yet.
Axes: front = -Y. +rx = lean / nod forward, jaw open, tail up; a hanging leg swings FORWARD with -rx.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f1_rework_anim.py", encoding="utf-8").read())
"""
import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read())

sc = bpy.data.scenes["F1Rework"]
bpy.context.window.scene = sc
S = math.sin

CLIPS = {"idle": (1, 48), "walk": (61, 156), "attack": (171, 230)}
WALK_CYCLE = 24
WALK_FRAMES = {"Mossguard": 48, "ThornbackBear": 32, "Capshroom": 32}      # heavy walkers are slower
FPS = 24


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
    """0 -> 1 -> 0 between a and b."""
    return S(math.pi * (t - a) / (b - a)) if a < t < b else 0.0


def T(l=(0, 0, 0), r=(0, 0, 0), s=1.0):
    return (l, r, (s, s, s) if isinstance(s, (int, float)) else s)


def sq(v):
    """Volume-keeping squash: v > 0 stretches tall."""
    w = 1.0 / math.sqrt(max(1 + v, 0.2))
    return (w, w, 1 + v)


def wings(pose, angle, sweep=0.0):
    """angle > 0 lifts the tips, sweep > 0 pushes them forward."""
    for side, n in ((-1, "L"), (1, "R")):
        pose["Wing" + n] = T(r=(0, -side * angle, -side * sweep))


# ------------------------------------------------------------------ rigs : part -> (pivot, parent part)
def pair(name, x, y, z, parent):
    return {name + "L": ((-x, y, z), parent), name + "R": ((x, y, z), parent)}


SLIME = {"Body": ((0, 0, 0), None), "Puddle": ((0, 0, 0), None)}
RIGS = {
    "SlimeA_Wing": {**SLIME, **pair("Wing", 0.44, 0.2, 0.52, "Body"), "Crown": ((0, 0, 1.07), None),
                    "Drops": ((0, 0, 0.9), None)},
    "SlimeB_Knight": {**SLIME, **pair("Wing", 0.46, 0.05, 0.66, "Body"), "Sword": ((0.9, -0.22, 0.36), None)},
    "SlimeC_Dragon": {**SLIME, **pair("Wing", 0.40, 0.26, 0.54, "Body"), **pair("Foot", 0.30, -0.4, 0.06, None),
                      "Tail": ((0.05, 0.45, 0.14), "Body")},
    "Hornhare": {"Body": ((0, 0.2, 0.45), None), "Head": ((0, -0.25, 0.68), "Body"),
                 **pair("Ear", 0.12, -0.32, 0.95, "Head"), "Tail": ((0, 0.52, 0.5), "Body"),
                 **pair("LegF", 0.17, -0.20, 0.46, "Body"), **pair("LegB", 0.25, 0.34, 0.38, None),
                 "Swirl": ((0, 0, 0.2), None)},
    "Sproutling": {"Body": ((0, 0, 0.35), None), "Hair": ((0, 0, 0.92), "Body"),
                   **pair("Wing", 0.16, 0.25, 0.63, "Body"), **pair("Arm", 0.27, -0.03, 0.64, "Body"),
                   **pair("Leg", 0.12, 0, 0.30, None), "Motes": ((0, 0, 1.0), None)},
    "ThornbackBear": {"Body": ((0, 0.55, 0.95), None), "Head": ((0, -0.68, 1.16), "Body"),
                      "Jaw": ((0, -1.0, 0.98), "Head"), **pair("LegF", 0.45, -0.36, 1.10, "Body"),
                      **pair("LegB", 0.40, 0.58, 0.96, None)},
    "Capshroom": {"Body": ((0, 0, 0.15), None), "Head": ((0, 0, 0.9), "Body"), "Cap": ((0, 0, 1.15), "Head"),
                  **pair("Arm", 0.30, -0.02, 0.78, "Body"), **pair("Foot", 0.17, -0.05, 0.10, None),
                  "Orbs": ((0, 0, 1.0), None)},
    "Rotboar": {"Body": ((0, 0.2, 0.75), None), "Head": ((0, -0.55, 0.85), "Body"), "Breath": ((0, -1.2, 0.7), "Head"),
                "Tail": ((0, 0.8, 0.8), "Body"), **pair("LegF", 0.36, -0.35, 0.65, "Body"),
                **pair("LegB", 0.36, 0.5, 0.65, None)},
    "Mossguard": {"Base": ((0, 0, 0.5), None), "Body": ((0, 0, 1.45), None), "Head": ((0, -0.05, 2.2), "Body"),
                  **pair("Shoulder", 0.85, 0.02, 2.0, "Body"), **pair("Fist", 1.05, -0.1, 1.36, None),
                  "Ring": ((0, 0.2, 1.95), "Body"), "Rock": ((0, -0.35, 3.05), None)},
    "Thornwolf": {"Body": ((0, 0.4, 0.95), None), "Head": ((0, -0.55, 1.18), "Body"), "Jaw": ((0, -0.95, 1.27), "Head"),
                  **pair("LegF", 0.25, -0.40, 0.98, "Body"), **pair("LegB", 0.22, 0.46, 0.95, None),
                  **pair("Tail", 0.05, 0.70, 1.0, "Body")},
}


def build_rig(name):
    root = sc.objects[name]
    meshes = [o for o in root.children if "part" in o]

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
    return nodes, rest, meshes


# ------------------------------------------------------------------ slimes
def slime_hop(t, height, p):
    """One hop cycle: squash, spring, air, land."""
    up = arc(t, 0.22, 0.78)
    p["Move"] = T(l=(0, 0, up * height))
    p["Body"] = T(s=sq(k(t, (0, 0), (0.18, -0.24), (0.30, 0.22), (0.55, 0.04), (0.74, 0.12), (0.82, -0.26), (1, 0))),
                  r=(k(t, (0, 0), (0.18, -6), (0.35, 12), (0.65, -4), (0.85, 0)), 0, 0))
    p["Puddle"] = T(l=(0, 0, -up * height * 0.9), s=1 - up * 0.5)
    return up


def slime_a(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Move"] = T(l=(0, 0, 0.06 + 0.05 * S(w)))
        p["Body"] = T(s=sq(0.05 * S(w * 2)))
        p["Puddle"] = T(l=(0, 0, -0.06 - 0.05 * S(w)))
        wings(p, 10 + 18 * S(w * 2))
        p["Crown"] = T(l=(0, 0, 0.04 * S(w + 1.2)), r=(0, 0, 360 * t))
        p["Drops"] = T(r=(0, 0, 360 * t), l=(0, 0, 0.05 * S(w * 2)))
    elif clip == "walk":
        up = slime_hop(t, 0.42, p)
        wings(p, k(t, (0, -5), (0.2, 42), (0.42, -34), (0.62, 38), (0.8, -22), (1, -5)))
        p["Crown"] = T(l=(0, 0.05, -0.05 * up), r=(0, 0, 360 * t))
        p["Drops"] = T(l=(0, 0.12 * up, -0.1 * up))
    else:   # rise high with wings up, then a diving body slam
        z = k(t, (0, 0), (0.12, 0), (0.35, 0.85), (0.45, 0.8), (0.55, 0), (0.78, 0), (0.88, 0.3), (1, 0))
        p["Move"] = T(l=(0, k(t, (0, 0), (0.35, 0.25), (0.55, -1.15), (0.72, -1.15), (1, 0)), z))
        p["Body"] = T(s=sq(k(t, (0, 0), (0.12, -0.28), (0.25, 0.2), (0.42, 0.06), (0.52, 0.28), (0.58, -0.42),
                             (0.72, 0.08), (1, 0))),
                      r=(k(t, (0, 0), (0.35, -22), (0.52, 38), (0.60, 0), (1, 0)), 0, 0))
        wings(p, k(t, (0, 0), (0.12, -20), (0.35, 62), (0.45, 55), (0.57, -38), (0.75, 10), (1, 0)),
              k(t, (0, 0), (0.35, -20), (0.57, 35), (1, 0)))
        p["Crown"] = T(l=(0, 0, k(t, (0, 0), (0.35, 0.18), (0.58, -0.28), (0.7, 0.12), (1, 0))), r=(0, 0, 720 * t))
        p["Puddle"] = T(s=1 + 1.1 * arc(t, 0.55, 0.85), l=(0, 0, -z))
        p["Drops"] = T(s=1 + 0.8 * arc(t, 0.55, 0.8), r=(0, 0, 360 * t))
    return p


def slime_b(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Body"] = T(s=sq(0.055 * S(w * 2)), r=(0, 0, 4 * S(w)))
        wings(p, 4 + 8 * S(w * 2))
        p["Sword"] = T(l=(0, 0, 0.09 * S(w)), r=(0, 4 * S(w + 1), 0))
    elif clip == "walk":
        up = slime_hop(t, 0.30, p)
        wings(p, 4 + 24 * up)
        p["Sword"] = T(l=(0, 0.1 * up, 0.14 * S(w - 0.9) + 0.06), r=(10 * up, 6 * S(w), 0))
    else:   # sword cleave: rises behind, sweeps down across the front
        p["Move"] = T(l=(0, k(t, (0, 0), (0.35, 0.18), (0.55, -0.55), (0.75, -0.5), (1, 0)), 0.16 * arc(t, 0.4, 0.6)))
        p["Body"] = T(s=sq(k(t, (0, 0), (0.3, -0.18), (0.48, 0.16), (0.58, -0.2), (0.75, 0.04), (1, 0))),
                      r=(k(t, (0, 0), (0.35, -12), (0.55, 20), (0.75, 12), (1, 0)), 0,
                         k(t, (0, 0), (0.35, -28), (0.58, 26), (0.78, 18), (1, 0))))
        p["Sword"] = T(l=(k(t, (0, 0), (0.38, 0.05), (0.55, -0.85), (0.72, -1.0), (1, 0)),
                          k(t, (0, 0), (0.38, 0.35), (0.55, -0.75), (0.72, -0.5), (1, 0)),
                          k(t, (0, 0), (0.38, 0.85), (0.55, 0.12), (0.72, 0.08), (1, 0))),
                       r=(k(t, (0, 0), (0.38, -55), (0.55, 105), (0.72, 112), (1, 0)),
                          k(t, (0, 0), (0.38, 25), (0.55, -45), (0.72, -60), (1, 0)), 0))
        wings(p, k(t, (0, 4), (0.38, 38), (0.55, -22), (1, 4)))
    return p


def slime_c(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Body"] = T(s=sq(0.05 * S(w * 2)))
        wings(p, 4 + 14 * S(w), 6 * S(w))
        p["Tail"] = T(r=(0, 0, 14 * S(w)))
    elif clip == "walk":
        s = S(w)
        p["Move"] = T(l=(0, 0, 0.07 * abs(s)))
        p["Body"] = T(s=sq(0.08 * math.cos(2 * w)), r=(5, 7 * s, 5 * s))
        wings(p, 12 + 18 * S(w * 2))
        p["Tail"] = T(r=(6 * S(w * 2), 0, -22 * s))
        for n, ph in (("L", 0.0), ("R", math.pi)):
            p["Foot" + n] = T(l=(0, -0.16 * S(w + ph), 0.13 * max(0, math.cos(w + ph))))
    else:   # rear up with wings wide, then a lunging bite
        p["Move"] = T(l=(0, k(t, (0, 0), (0.38, 0.22), (0.52, -0.7), (0.72, -0.62), (1, 0)), 0.2 * arc(t, 0.42, 0.62)))
        p["Body"] = T(s=sq(k(t, (0, 0), (0.30, -0.1), (0.42, 0.24), (0.55, -0.16), (0.7, 0.04), (1, 0))),
                      r=(k(t, (0, 0), (0.38, -24), (0.53, 26), (0.72, 16), (1, 0)), 0, 0))
        wings(p, k(t, (0, 0), (0.40, 38), (0.54, -26), (0.75, 8), (1, 0)), k(t, (0, 0), (0.4, -22), (0.55, 32), (1, 0)))
        p["Tail"] = T(r=(k(t, (0, 0), (0.4, 30), (0.56, -8), (1, 0)), 0, k(t, (0, 0), (0.4, -35), (0.56, 30), (1, 0))))
        for n in "LR":
            p["Foot" + n] = T(l=(0, k(t, (0, 0), (0.42, 0), (0.54, -0.55), (0.75, -0.55), (1, 0)),
                                 0.1 * arc(t, 0.42, 0.55)))
    return p


# ------------------------------------------------------------------ Hornhare
def hornhare(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Body"] = T(s=(1, 1, 1 + 0.025 * S(w * 2)))
        p["Head"] = T(r=(5 * S(w), 0, 10 * S(w)), l=(0, 0, 0.01 * S(w * 2)))
        tw = arc(t, 0.30, 0.40) + arc(t, 0.42, 0.52)
        p["EarL"] = T(r=(-6 * S(w) - 28 * tw, -4 * S(w), 0))
        p["EarR"] = T(r=(-6 * S(w + 1.1), 4 * S(w), 0))
        p["Tail"] = T(r=(0, 14 * S(w * 3), 0))
        p["Swirl"] = T(r=(0, 0, 360 * t), s=1 + 0.05 * S(w * 2))
    elif clip == "walk":   # bounding gallop
        up = arc(t, 0.25, 0.85)
        p["Move"] = T(l=(0, 0, 0.36 * up))
        p["Body"] = T(r=(k(t, (0, 0), (0.2, -8), (0.38, -20), (0.6, 4), (0.82, 20), (1, 0)), 0, 0))
        p["Head"] = T(r=(k(t, (0, 0), (0.38, 12), (0.82, -14), (1, 0)), 0, 0))
        for n in "LR":
            p["LegB" + n] = T(r=(k(t, (0, 0), (0.18, -18), (0.40, 55), (0.65, 20), (0.9, -22), (1, 0)), 0, 0))
            p["LegF" + n] = T(r=(k(t, (0, 0), (0.22, 20), (0.45, -55), (0.7, -30), (0.86, 18), (1, 0)), 0, 0))
            p["Ear" + n] = T(r=(k(t, (0, 0), (0.35, -34), (0.7, 6), (0.9, 18), (1, 0)), 0, 0))
        p["Swirl"] = T(r=(0, 0, 360 * t), l=(0, 0, -0.30 * up), s=1 - 0.35 * up)
        p["Tail"] = T(r=(20 * up, 0, 0))
    else:   # crouch, then a horn-first dash
        p["Move"] = T(l=(0, k(t, (0, 0), (0.34, 0.28), (0.52, -1.5), (0.70, -1.55), (0.85, -0.5), (1, 0)),
                         0.22 * arc(t, 0.38, 0.56) + 0.24 * arc(t, 0.72, 0.95)))
        p["Body"] = T(r=(k(t, (0, 0), (0.34, 14), (0.46, 20), (0.60, 10), (0.72, -8), (1, 0)), 0, 0),
                      s=(1, k(t, (0, 1), (0.34, 0.9), (0.50, 1.18), (0.7, 1), (1, 1)),
                         k(t, (0, 1), (0.34, 0.82), (0.50, 0.94), (0.7, 1), (1, 1))))
        p["Head"] = T(r=(k(t, (0, 0), (0.30, 18), (0.50, 28), (0.62, 20), (0.72, -34), (0.9, 0)), 0, 0))
        for n in "LR":
            p["LegB" + n] = T(r=(k(t, (0, 0), (0.34, -26), (0.50, 62), (0.66, 10), (0.8, -20), (1, 0)), 0, 0))
            p["LegF" + n] = T(r=(k(t, (0, 0), (0.34, 16), (0.50, -62), (0.64, 8), (0.82, -30), (1, 0)), 0, 0))
            p["Ear" + n] = T(r=(k(t, (0, 0), (0.34, 22), (0.50, -48), (0.7, -20), (1, 0)), 0, 0))
        p["Swirl"] = T(r=(0, 0, 1080 * t), s=1 + 0.7 * arc(t, 0.30, 0.65))
    return p


# ------------------------------------------------------------------ Sproutling
def sproutling(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Move"] = T(l=(0, 0, 0.02 + 0.02 * S(w * 2)))
        p["Body"] = T(r=(0, 4 * S(w), 5 * S(w)))
        for n in "LR":
            p["Leg" + n] = T(l=(0, 0, -0.02 - 0.02 * S(w * 2)))
        p["Hair"] = T(r=(4 * S(w * 2), -5 * S(w), 0))
        wings(p, 12 * S(w * 4), 5 * S(w * 4))
        p["ArmL"] = T(r=(8 * S(w), 0, 0))
        p["ArmR"] = T(r=(-4 * S(w), 0, 0))
        p["Motes"] = T(r=(0, 0, 360 * t), l=(0, 0, 0.06 * S(w)))
    elif clip == "walk":
        s = S(w)
        p["Move"] = T(l=(0, 0, 0.07 * abs(math.cos(w))))
        p["Body"] = T(r=(9, 9 * s, -7 * s))
        for n, ph in (("L", 0.0), ("R", math.pi)):
            p["Leg" + n] = T(r=(-34 * S(w + ph), 0, 0), l=(0, 0, 0.09 * max(0, math.cos(w + ph))))
        p["ArmL"] = T(r=(32 * s, 0, 0))
        p["ArmR"] = T(r=(-14 * s, 0, 0))
        p["Hair"] = T(r=(-8 + 7 * S(w * 2), 0, 0))
        wings(p, 20 * S(w * 4))
        p["Motes"] = T(r=(0, 0, 360 * t), l=(0, 0.15, 0))
    else:   # hop back-swing, then a spear thrust
        p["Move"] = T(l=(0, k(t, (0, 0), (0.36, 0.22), (0.50, -0.55), (0.70, -0.5), (1, 0)), 0.18 * arc(t, 0.38, 0.55)))
        p["Body"] = T(r=(k(t, (0, 0), (0.36, -10), (0.50, 22), (0.70, 18), (1, 0)), 0,
                         k(t, (0, 0), (0.36, -34), (0.50, 22), (0.70, 18), (1, 0))))
        p["ArmR"] = T(r=(k(t, (0, 0), (0.36, 55), (0.50, 82), (0.70, 80), (1, 0)), 0,
                         k(t, (0, 0), (0.36, 22), (0.50, -14), (0.70, -10), (1, 0))),
                      l=(0, k(t, (0, 0), (0.36, 0.25), (0.50, -0.42), (0.70, -0.36), (1, 0)),
                         k(t, (0, 0), (0.36, 0.12), (0.50, 0.0), (1, 0))))
        p["ArmL"] = T(r=(k(t, (0, 0), (0.36, -45), (0.52, 40), (1, 0)), 0, 0))
        p["Hair"] = T(r=(k(t, (0, 0), (0.36, 14), (0.52, -26), (0.75, 8), (1, 0)), 0, 0))
        wings(p, k(t, (0, 0), (0.36, 35), (0.52, -30), (1, 0)))
        for n, a in (("L", -28), ("R", 30)):
            p["Leg" + n] = T(r=(k(t, (0, 0), (0.50, a), (0.72, a), (1, 0)), 0, 0))
        p["Motes"] = T(r=(0, 0, 720 * t), s=1 - 0.5 * arc(t, 0.3, 0.55) + 0.6 * arc(t, 0.52, 0.75))
    return p


# ------------------------------------------------------------------ four-leg monsters
def gait(p, w, swing, lift):
    for n, ph in (("LegFL", 0.0), ("LegBR", 0.0), ("LegFR", math.pi), ("LegBL", math.pi)):
        p[n] = T(r=(-swing * S(w + ph), 0, 0), l=(0, 0, lift * max(0, math.cos(w + ph))))


def bear(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        b = S(w * 2)
        p["Body"] = T(s=(1 + 0.018 * b, 1, 1 + 0.022 * b))
        p["Head"] = T(r=(7 * S(w) + 2 * b, 0, 16 * S(w)))
        p["Jaw"] = T(r=(4 + 16 * arc(t, 0.55, 0.85), 0, 0))
    elif clip == "walk":
        gait(p, w, 26, 0.17)
        p["Body"] = T(r=(2 * S(w * 2), 3 * S(w), 3 * S(w)), l=(0, 0, 0.05 * abs(math.cos(w))))
        p["Head"] = T(r=(6 + 5 * S(w * 2), 0, -8 * S(w)))
        p["Jaw"] = T(r=(5, 0, 0))
    else:   # rear up on the hind legs, roar, crash both claws down
        p["Move"] = T(l=(0, k(t, (0, 0), (0.45, 0.1), (0.60, -0.55), (0.82, -0.5), (1, 0)), 0))
        p["Body"] = T(r=(k(t, (0, 0), (0.12, 4), (0.40, -34), (0.50, -36), (0.60, 7), (0.78, 4), (1, 0)), 0, 0),
                      s=(1, 1, k(t, (0, 1), (0.58, 1), (0.64, 0.9), (0.8, 1), (1, 1))))
        p["Head"] = T(r=(k(t, (0, 0), (0.40, 6), (0.50, -14), (0.60, 22), (0.8, 8), (1, 0)), 0, 0))
        p["Jaw"] = T(r=(k(t, (0, 0), (0.30, 12), (0.48, 46), (0.58, 40), (0.66, 4), (1, 0)), 0, 0))
        for side, n in ((-1, "L"), (1, "R")):
            p["LegF" + n] = T(r=(k(t, (0, 0), (0.40, -52), (0.50, -78), (0.60, -2), (0.78, 0), (1, 0)),
                                 side * k(t, (0, 0), (0.48, -20), (0.60, 0)), 0))
            p["LegB" + n] = T(r=(k(t, (0, 0), (0.40, 6), (0.60, -8), (1, 0)), 0, 0))
    return p


def rotboar(clip, t):
    p = {}
    w = t * TAU
    puff = (t * 2) % 1.0
    if clip == "idle":
        b = S(w * 2)
        p["Body"] = T(s=(1 + 0.02 * b, 1, 1 + 0.025 * b))
        p["Head"] = T(r=(6 * S(w * 2) + 8 * arc(t, 0.55, 0.9), 0, 8 * S(w)))
        p["Tail"] = T(r=(0, 20 * S(w * 3), 18 * S(w * 3)))
        p["Breath"] = T(s=0.35 + 0.75 * puff, l=(0, -0.22 * puff, 0.08 * puff))
    elif clip == "walk":
        gait(p, w, 30, 0.13)
        p["Body"] = T(r=(3 * S(w * 2), 4 * S(w), 0), l=(0, 0, 0.045 * abs(math.cos(w))))
        p["Head"] = T(r=(8 + 6 * S(w * 2), 0, -6 * S(w)))
        p["Tail"] = T(r=(0, 25 * S(w * 2), 0))
        p["Breath"] = T(s=0.4 + 0.5 * puff, l=(0, 0.1 * puff, 0))
    else:   # paw the ground, charge, tusk uppercut
        paw = arc(t, 0.06, 0.18) + arc(t, 0.19, 0.31)
        p["Move"] = T(l=(0, k(t, (0, 0), (0.36, 0.3), (0.56, -1.5), (0.72, -1.55), (1, 0)), 0.1 * arc(t, 0.4, 0.55)))
        p["Body"] = T(r=(k(t, (0, 0), (0.34, 9), (0.52, 12), (0.62, -15), (0.78, -4), (1, 0)), 0, 0))
        p["Head"] = T(r=(k(t, (0, 0), (0.34, 30), (0.52, 34), (0.63, -44), (0.78, -22), (1, 0)), 0, 0))
        run = S(t * TAU * 6) if 0.36 < t < 0.56 else 0.0
        p["LegFL"] = T(r=(-38 * paw - 40 * run, 0, 0), l=(0, 0, 0.14 * paw))
        p["LegFR"] = T(r=(40 * run, 0, 0))
        p["LegBL"] = T(r=(40 * run, 0, 0))
        p["LegBR"] = T(r=(-40 * run, 0, 0))
        p["Tail"] = T(r=(30 * arc(t, 0.1, 0.8), 25 * S(t * TAU * 5), 0))
        p["Breath"] = T(s=0.5 + 1.8 * arc(t, 0.22, 0.52) + 1.2 * arc(t, 0.56, 0.8), l=(0, -0.35 * arc(t, 0.56, 0.8), 0))
    return p


def thornwolf(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        b = S(w * 2)
        p["Body"] = T(s=(1 + 0.015 * b, 1, 1 + 0.02 * b), r=(2 * S(w), 0, 0))
        p["Head"] = T(r=(6 + 4 * S(w), 0, 18 * S(w)))
        p["Jaw"] = T(r=(8 + 5 * b, 0, 0))
        p["TailL"] = T(r=(10 * S(w), 0, 16 * S(w)))
        p["TailR"] = T(r=(10 * S(w + 1.4), 0, 16 * S(w + 1.4)))
    elif clip == "walk":
        gait(p, w, 34, 0.17)
        p["Body"] = T(r=(4 + 3 * S(w * 2), 3 * S(w), 4 * S(w)), l=(0, 0, 0.05 * abs(math.cos(w))))
        p["Head"] = T(r=(12 + 4 * S(w * 2), 0, -5 * S(w)))
        p["Jaw"] = T(r=(9, 0, 0))
        p["TailL"] = T(r=(6 * S(w * 2), 0, 22 * S(w)))
        p["TailR"] = T(r=(6 * S(w * 2 + 1), 0, 22 * S(w + 1.2)))
    else:   # crouch, leap, double bite
        p["Move"] = T(l=(0, k(t, (0, 0), (0.34, 0.25), (0.56, -1.45), (0.76, -1.45), (1, 0)),
                         0.7 * arc(t, 0.36, 0.60) + 0.2 * arc(t, 0.78, 0.96)))
        p["Body"] = T(r=(k(t, (0, 0), (0.30, 12), (0.42, -22), (0.55, 18), (0.72, 8), (1, 0)), 0, 0),
                      s=(1, 1, k(t, (0, 1), (0.30, 0.86), (0.45, 1.04), (0.62, 0.9), (0.8, 1), (1, 1))))
        p["Head"] = T(r=(k(t, (0, 0), (0.30, 16), (0.45, -26), (0.58, 20), (0.66, -8), (0.72, 18), (1, 0)), 0,
                         k(t, (0, 0), (0.62, 0), (0.70, -18), (0.78, 14), (0.9, 0))))
        p["Jaw"] = T(r=(k(t, (0, 8), (0.46, 50), (0.56, 2), (0.65, 40), (0.72, 2), (1, 8)), 0, 0))
        for n in "LR":
            p["LegF" + n] = T(r=(k(t, (0, 0), (0.30, 14), (0.45, -66), (0.58, -6), (0.76, 0), (1, 0)), 0, 0))
            p["LegB" + n] = T(r=(k(t, (0, 0), (0.30, -22), (0.45, 55), (0.60, -14), (0.76, 0), (1, 0)), 0, 0))
        lash = k(t, (0, 0), (0.30, 35), (0.55, -30), (0.75, 20), (1, 0))
        p["TailL"] = T(r=(lash, 0, -lash * 0.6))
        p["TailR"] = T(r=(lash, 0, lash * 0.6))
    return p


# ------------------------------------------------------------------ Capshroom (ranged: spore orbs)
def capshroom(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        p["Body"] = T(s=sq(0.03 * S(w * 2)), r=(0, 3 * S(w), 0))
        p["Head"] = T(r=(4 * S(w), 0, 12 * S(w)))
        p["Cap"] = T(r=(0, -4 * S(w + 0.8), 0), l=(0, 0, 0.025 * S(w * 2 + 0.6)))
        p["ArmL"] = T(r=(-10 - 8 * S(w * 2), 0, 0))
        p["ArmR"] = T(r=(4 * S(w), 0, 0))
        p["Orbs"] = T(r=(0, 0, 360 * t), l=(0, 0, 0.1 * S(w * 2)))
    elif clip == "walk":   # waddle
        s = S(w)
        p["Move"] = T(l=(0, 0, 0.07 * abs(math.cos(w))))
        p["Body"] = T(r=(7, 11 * s, 6 * s), s=sq(0.05 * math.cos(2 * w)))
        p["Head"] = T(r=(0, -7 * s, -4 * s))
        p["Cap"] = T(r=(7 * S(w * 2 - 0.9), 0, 0), l=(0, 0, 0.05 * S(w * 2 - 1.1)))
        for n, ph in (("L", 0.0), ("R", math.pi)):
            p["Foot" + n] = T(l=(0, -0.17 * S(w + ph), 0.12 * max(0, math.cos(w + ph))))
        p["ArmL"] = T(r=(28 * s, 0, 0))
        p["ArmR"] = T(r=(-12 * s, 0, 0))
        p["Orbs"] = T(r=(0, 0, 360 * t), l=(0, 0.2, 0))
    else:   # raise the staff, gather the orbs overhead, fling them forward
        p["Body"] = T(r=(k(t, (0, 0), (0.40, -16), (0.55, 24), (0.75, 16), (1, 0)), 0, 0),
                      s=sq(k(t, (0, 0), (0.40, 0.1), (0.55, -0.14), (0.75, 0), (1, 0))))
        p["Head"] = T(r=(k(t, (0, 0), (0.40, -12), (0.55, 18), (1, 0)), 0, 0))
        p["Cap"] = T(r=(k(t, (0, 0), (0.42, 10), (0.58, -18), (0.72, 10), (1, 0)), 0, 0), s=1 + 0.18 * arc(t, 0.45, 0.68))
        p["ArmR"] = T(r=(k(t, (0, 0), (0.40, -62), (0.55, 55), (0.75, 40), (1, 0)), 0, 0),
                      l=(0, 0, k(t, (0, 0), (0.40, 0.22), (0.55, 0), (1, 0))))
        p["ArmL"] = T(r=(k(t, (0, 0), (0.40, -120), (0.55, -55), (0.75, -50), (1, 0)), 0, 0))
        p["Orbs"] = T(r=(0, 0, k(t, (0, 0), (0.45, 720), (1, 720))),
                      s=k(t, (0, 1), (0.42, 0.45), (0.50, 0.5), (0.66, 1.15), (0.72, 0.05), (0.86, 0.05), (1, 1)),
                      l=(0, k(t, (0, 0), (0.50, 0), (0.70, -3.2), (0.72, -3.2), (0.86, 0), (1, 0)),
                         k(t, (0, 0), (0.42, 0.85), (0.50, 0.9), (0.70, -0.3), (0.86, 0), (1, 0))))
    return p


# ------------------------------------------------------------------ Mossguard (ranged: boulder throw)
def mossguard(clip, t):
    p = {}
    w = t * TAU
    if clip == "idle":
        h = S(w)
        p["Body"] = T(l=(0, 0, 0.09 * h))
        p["Head"] = T(r=(3 * h, 0, 13 * S(w)), l=(0, 0, 0.03 * S(w + 0.9)))
        p["FistL"] = T(l=(0, 0, 0.14 * S(w - 1.0)), r=(0, 0, 8 * h))
        p["FistR"] = T(l=(0, 0, 0.14 * S(w - 1.8)), r=(0, 0, -8 * h))
        p["Ring"] = T(r=(0, 45 * t, 0))
        p["Base"] = T(r=(0, 0, 14 * S(w)), l=(0, 0, 0.04 * S(w + 2)))
        p["Rock"] = T(s=0.001)
    elif clip == "walk":   # heavy glide
        s = S(w)
        p["Move"] = T(l=(0, 0, 0.08 + 0.09 * abs(math.cos(w))))
        p["Body"] = T(r=(12, 5 * s, 6 * s))
        p["Head"] = T(r=(-7, 0, -4 * s))
        p["FistL"] = T(l=(0, 0.48 * s, 0.12 * math.cos(w)), r=(-22 * s, 0, 0))
        p["FistR"] = T(l=(0, -0.48 * s, -0.12 * math.cos(w)), r=(22 * s, 0, 0))
        p["Ring"] = T(r=(0, 45 * t, 0))
        p["Base"] = T(r=(0, 0, 60 * s), l=(0, 0.18, 0.06 * S(w * 2)))
        p["Rock"] = T(s=0.001)
    else:   # lift both fists, conjure a boulder, hurl it
        p["Body"] = T(r=(k(t, (0, 0), (0.42, -18), (0.56, 26), (0.76, 18), (1, 0)), 0, 0),
                      l=(0, 0, k(t, (0, 0), (0.42, 0.2), (0.58, -0.18), (1, 0))))
        p["Head"] = T(r=(k(t, (0, 0), (0.42, -14), (0.56, 8), (1, 0)), 0, 0))
        for side, n in ((-1, "L"), (1, "R")):
            p["Fist" + n] = T(l=(-side * k(t, (0, 0), (0.36, 0.52), (0.48, 0.52), (0.58, 0.2), (1, 0)),
                                 k(t, (0, 0), (0.36, 0.0), (0.48, 0.25), (0.58, -0.95), (0.76, -0.8), (1, 0)),
                                 k(t, (0, 0), (0.36, 1.45), (0.48, 1.65), (0.58, 0.55), (0.76, 0.2), (1, 0))),
                              r=(k(t, (0, 0), (0.36, -140), (0.48, -165), (0.60, -50), (1, 0)), 0, 0))
            p["Shoulder" + n] = T(r=(0, -side * k(t, (0, 0), (0.45, 28), (0.58, -8), (1, 0)), 0))
        p["Ring"] = T(r=(0, k(t, (0, 0), (0.52, 540), (1, 720)), 0), s=1 + 0.2 * arc(t, 0.2, 0.6))
        p["Base"] = T(r=(0, 0, 360 * t))
        p["Rock"] = T(s=k(t, (0, 0.001), (0.18, 0.001), (0.46, 1.0), (0.80, 1.0), (0.82, 0.001), (1, 0.001)),
                      l=(0, k(t, (0, 0), (0.48, 0.2), (0.56, -0.8), (0.80, -5.2), (0.84, 0), (1, 0)),
                         k(t, (0, -0.3), (0.46, 0.35), (0.56, 0.2), (0.68, -0.4), (0.80, -2.55), (0.84, 0), (1, 0))),
                      r=(k(t, (0, 0), (0.50, 0), (0.80, 400), (1, 400)), 0, 0))
    return p


POSES = {
    "SlimeA_Wing": slime_a, "SlimeB_Knight": slime_b, "SlimeC_Dragon": slime_c, "Hornhare": hornhare,
    "Sproutling": sproutling, "ThornbackBear": bear, "Capshroom": capshroom, "Rotboar": rotboar,
    "Mossguard": mossguard, "Thornwolf": thornwolf,
}


def key_monster(name):
    nodes, rest, meshes = build_rig(name)
    for m in meshes:
        if m["part"] == "Rock":
            m.hide_viewport = m.hide_render = False         # the clips scale it away when not throwing
    for clip, (a, b) in CLIPS.items():
        n = b - a + 1
        for f in range(a, b + 1):
            if clip == "walk":
                cyc = WALK_FRAMES.get(name, WALK_CYCLE)
                t = ((f - a) % cyc) / cyc
            elif clip == "idle":
                t = (f - a) / n
            else:
                t = min(1.0, (f - a) / (n - 1) * 1.12)      # a short rest on the last pose
            p = POSES[name](clip, t)
            for pn, node in nodes.items():
                l, r, s = p.get(pn, ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
                node.location = rest[pn] + Vector(l)
                node.rotation_euler = [math.radians(v) for v in r]
                node.scale = s
                for path in ("location", "rotation_euler", "scale"):
                    node.keyframe_insert(path, frame=f)


for name in POSES:
    key_monster(name)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = CLIPS["idle"]
sc.frame_set(1)

# ------------------------------------------------------------------ cameras per monster + side panel
LABELS = {name: lab.title() for _, name, _x, _y, _yaw, lab, _s in LINE}
HEIGHT = {"SlimeA_Wing": 1.4, "SlimeB_Knight": 1.4, "SlimeC_Dragon": 1.4, "Hornhare": 1.5, "Sproutling": 1.5,
          "ThornbackBear": 2.2, "Capshroom": 2.2, "Rotboar": 1.8, "Mossguard": 3.4, "Thornwolf": 2.0}
for _, name, x, y, yaw, _l, _s in LINE:
    h = HEIGHT[name]
    cam = camera("STAGE_solo_" + name, (0, 0, 0), 1, 0, 50)
    a = math.radians(yaw - 40)                              # three-quarter side view so the lunges read
    fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    target = Vector((x, y, h * 0.46)) + fwd * 0.45
    cam.location = target + Vector((math.sin(a), -math.cos(a), 0.30)).normalized() * (3.6 + h * 2.2)
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
CAM_ALL.location = Vector((2.1, 0.7, 0.55)) + Vector((0, -math.cos(math.radians(23)), math.sin(math.radians(23)))) * 31


def show(only):
    for o in sc.objects:
        if o.name.startswith("STAGE_solo_"):
            continue
        top = o
        while top.parent:
            top = top.parent
        owner = next((n for n in POSES if top.name == n or o.name.endswith("_" + n)), None)
        o.hide_set(bool(only and owner and owner != only))


class F1M_OT_play(bpy.types.Operator):
    bl_idname = "f1m.play"
    bl_label = "Play"
    who: bpy.props.StringProperty(default="")
    clip: bpy.props.StringProperty(default="idle")

    def execute(self, context):
        scene = bpy.data.scenes["F1Rework"]
        context.window.scene = scene
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        show(self.who)
        scene.camera = scene.objects["STAGE_solo_" + self.who if self.who else "STAGE_cam"]
        for area in context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        scene.frame_start, scene.frame_end = CLIPS[self.clip]
        scene.frame_set(CLIPS[self.clip][0])
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class F1M_PT_panel(bpy.types.Panel):
    bl_label = "Floor 1 monsters"
    bl_idname = "F1M_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "F1 Monsters"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.label(text="All monsters")
        row = col.row(align=True)
        row.scale_y = 1.4
        for clip in ("idle", "walk", "attack"):
            op = row.operator("f1m.play", text=clip.title(), icon="PLAY")
            op.who, op.clip = "", clip
        for name in POSES:
            col.separator()
            col.label(text=LABELS[name])
            row = col.row(align=True)
            for clip in ("idle", "walk", "attack"):
                op = row.operator("f1m.play", text=clip.title())
                op.who, op.clip = name, clip
        self.layout.label(text="Space = pause")


for old_name in ("F1M_PT_panel", "F1M_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (F1M_OT_play, F1M_PT_panel):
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
print("F1 anim ready")
