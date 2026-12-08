"""
Aetherspire Online - IDLES of the five capital shopkeepers WITH their hand props (capital_people_props.py), user
2026-12-07: "props are fine, where is the idle". Same method as town_npc_idles.py (pose = function of the loop phase ->
IK on the R15 rig), 6 s loops. Every loop starts / ends on the HOLD pose the props were drawn in.

  Smith    : lays the hot ingot in front of him and strikes it twice with the hammer (body dips on each hit).
  Shop     : raises the potion and shakes it "fresh today!" with a bounce -> offers the basket and nods.
  Vault    : lifts the big key and turns it, studying it -> presents the little chest with a formal bow.
  Boutique : snips the air three times -> holds the dress out, sways it and tilts her head to admire it.
  Market   : raises the scale and lets it rock while watching the pans -> tosses the sack of gold twice.

Run inside Blender (builds the animated scene CapitalPeople and writes Assets/Blender/NPCIdles/idle_npc_cap_*.lua).
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
A_ = {}
exec(open(os.path.join(SCR, "class_idle_common.py"), encoding="utf-8").read(), A_)
_t = open(os.path.join(SCR, "town_npc_idles.py"), encoding="utf-8").read()
exec(_t[:_t.index("# ------------------------------------------------------------------ Smith")], A_)
Vector, IdleSpec, build_idle, export_idle = (A_[n] for n in ("Vector", "IdleSpec", "build_idle", "export_idle"))
sm, win, frame, blend, Matrix, L = (A_[n] for n in ("sm", "win", "frame", "blend", "Matrix", "L"))
S, TAU = math.sin, 2 * math.pi


_p = open(os.path.join(SCR, "capital_people_props.py"), encoding="utf-8").read()
H_ = {}
exec(_p[:_p.index("def held(tag, side):")], H_)
HOLD = H_["HOLD"]


def Rx(a):
    return Matrix.Rotation(math.radians(a), 3, "X")          # negative: top of the item tips forward


def Ry(a):
    return Matrix.Rotation(math.radians(a), 3, "Y")          # turn about the upright axis


def Rz(a):
    return Matrix.Rotation(math.radians(a), 3, "Z")          # negative: top tips towards the character's right (+X)


def hand(tag, sd, at=None, d=(0, 0, 0), rot=None):
    """(hand centre, hand axes): the HOLD pose, optionally at another wrist position / turned by `rot`"""
    wrist, finger, up = HOLD[tag][sd]
    y = -Vector(finger).normalized()
    z = Vector(up)
    z = (z - y * z.dot(y)).normalized()
    R = Matrix((y.cross(z), y, z)).transposed()
    if rot is not None:
        R = rot @ R
    w = Vector(at if at is not None else wrist) + Vector(d)
    return w - R.col[1] * 0.113, R


def mix(a, b, w):
    return blend(a[0], a[1], b[0], b[1], w)


def pose(root, waist, neck, rh, lh, rpole=(1, -0.7, 0.4), lpole=(-1, -0.7, 0.4), rf=(0.4, 0.0, -8, 0), lf=(-0.42, -0.06, 8, 0)):
    return {"root": root, "waist": waist, "neck": neck, "rf": rf, "lf": lf,
            "Rfree": frame(*rh), "Lfree": frame(*lh), "rpole": rpole, "lpole": lpole}


def bump(t, a, b):
    """0 -> 1 -> 0 between a and b"""
    return S((t - a) / (b - a) * math.pi) if a <= t <= b else 0.0


# ------------------------------------------------------------------ blacksmith
def smith(ph):
    t, b, sway = ph * L, S(ph * TAU * 2), S(ph * TAU)
    work = win(t, 1.0, 1.7, 4.2, 4.9)
    # hammer: k = 0 raised, 1 on the ingot (two strikes, fast down, slower up)
    k = 0.0
    for hit in (2.3, 3.4):
        if hit - 0.24 <= t <= hit:
            k = ((t - hit + 0.24) / 0.24) ** 2
        elif hit < t <= hit + 0.55:
            k = 1 - sm(t, hit + 0.06, hit + 0.55)
    jolt = max(bump(t, 2.3, 2.5), bump(t, 3.4, 3.6))
    idle_r = hand("Smith", "R", d=(0, 0.025 * b, 0), rot=Rz(2.5 * sway))
    up_r = hand("Smith", "R", at=(1.5, 0.44, -0.74), rot=Rz(-10) @ Rx(6))
    down_r = hand("Smith", "R", at=(0.52, 0.02, -0.76), rot=Ry(40) @ Rx(-85))
    rh = mix(idle_r, mix(up_r, down_r, k), work)
    anvil = hand("Smith", "L", at=(-0.7, -0.4 - 0.05 * jolt, -0.88), rot=Ry(-35) @ Rx(-80))
    lh = mix(hand("Smith", "L", d=(0, 0.02 * b, 0)), anvil, work)
    return pose(((0.02 * sway, -0.08 + 0.018 * b - 0.05 * jolt, 0.0), (1.2 * b - 3 * work, 3 * sway * (1 - work), 0)),
                (-b - 7 * work - 5 * k * work, 7 * work - 12 * k * work + 3 * sway * (1 - work), 0),
                (2 - 16 * work - 4 * jolt, 15 * S(ph * TAU * 1.5) * (1 - work), 0),
                rh, lh, (1, -0.4, 0.5), (-1, -0.7, 0.4), (0.46, 0.0, -14, 0), (-0.46, -0.1, 14, 0))


# ------------------------------------------------------------------ general store
def shop(ph):
    t, b, sway = ph * L, S(ph * TAU * 2), S(ph * TAU * 1.5)
    show = win(t, 1.0, 1.55, 2.9, 3.4)
    offer = win(t, 3.5, 4.1, 5.2, 5.8)
    shake = S((t - 1.7) * TAU * 2.2) * win(t, 1.6, 1.9, 2.5, 2.8)
    hop = bump(t, 1.2, 1.75)
    nod = bump(t, 4.3, 4.7) + bump(t, 4.75, 5.15)
    rh = mix(hand("Shop", "R", d=(0, 0.02 * b, 0)),
             hand("Shop", "R", at=(1.6, 0.62, -0.72), d=(0.08 * shake, 0.03 * abs(shake), 0), rot=Rz(-13 * shake)), show)
    lh = mix(hand("Shop", "L", rot=Rz(3 * sway) @ Rx(2 * b)),
             hand("Shop", "L", at=(-1.42, -0.12, -0.78), rot=Rz(-6) @ Rx(10)), offer)
    return pose(((0.04 * sway * (1 - show), -0.09 + 0.015 * b + 0.06 * hop, 0.0), (b, 5 * sway * (1 - offer) + 6 * show, 2 * sway - 3 * show)),
                (-b - 4 * offer, 6 * sway * (1 - show - offer) + 10 * offer, -4 * show),
                (3 - 15 * offer - 6 * nod, 12 * sway * (1 - offer) + 18 * offer - 8 * show, -9 * show),
                rh, lh, (1, -0.7, 0.4), (-1, -0.6, 0.4), (0.34, 0.0, -4, 0), (-0.36, -0.05, 5, 0))


# ------------------------------------------------------------------ vault
def vault(ph):
    t, b, sway = ph * L, S(ph * TAU * 2), S(ph * TAU)
    look = win(t, 0.9, 1.6, 2.9, 3.5)
    bow = win(t, 3.7, 4.4, 5.0, 5.7)
    turn = S((t - 1.6) * TAU * 0.55) * look
    rh = mix(hand("Vault", "R", d=(0, 0.02 * b, 0)),
             hand("Vault", "R", at=(1.58, 0.18, -0.94), rot=Rz(10) @ Ry(70 * turn)), look)
    lh = mix(hand("Vault", "L", d=(0, 0.015 * b, 0)), hand("Vault", "L", at=(-1.0, -0.02, -1.02), rot=Ry(-14)), bow)
    return pose(((0.02 * sway, -0.07 + 0.015 * b - 0.03 * bow, 0.0), (b - 6 * bow, 3 * sway * (1 - look - bow), 0)),
                (-b - 17 * bow, 3 * sway - 9 * look, 0),
                (1 - 9 * bow + 4 * look, 14 * S(ph * TAU * 1.5 + 0.4) * (1 - look - bow) - 24 * look, -5 * look),
                rh, lh, rf=(0.32, 0.0, -10, 0), lf=(-0.32, 0.0, 10, 0))


# ------------------------------------------------------------------ clothier
def boutique(ph):
    t, b, sway = ph * L, S(ph * TAU * 2), S(ph * TAU)
    snip = win(t, 0.6, 1.1, 2.3, 2.8)
    show = win(t, 3.0, 3.6, 5.0, 5.6)
    cut = sum(bump(t, a, a + 0.32) for a in (1.15, 1.55, 1.95))
    swing = S((t - 3.4) * TAU * 0.9) * win(t, 3.3, 3.8, 4.8, 5.4)
    rh = mix(hand("Boutique", "R", d=(0, 0.02 * b, 0), rot=Rz(2 * sway)),
             hand("Boutique", "R", at=(1.68, 0.06, -0.84), d=(-0.08 * cut, 0.08 * cut, -0.1 * cut), rot=Rz(-8 + 14 * cut) @ Rx(-16)), snip)
    lh = mix(hand("Boutique", "L", rot=Rz(2.5 * sway)),
             hand("Boutique", "L", at=(-1.62, 0.66, -0.7), rot=Ry(-12) @ Rz(9 * swing)), show)
    return pose(((0.08 * sway, -0.09 + 0.012 * b, 0.0), (b, -6 + 5 * sway + 8 * show, 4 + 2 * sway)),
                (-b, 6 * sway - 9 * snip + 10 * show, -5 - 2 * sway),
                (3 - 4 * snip - 4 * show, -16 * snip + 26 * show + 7 * sway * (1 - snip - show), 6 * snip + 10 * show),
                rh, lh, (1, -0.7, 0.3), (-1, -0.6, 0.4), (0.3, 0.06, -8, 0), (-0.46, -0.2, 18, 0))


# ------------------------------------------------------------------ world market
def market(ph):
    t, b, sway = ph * L, S(ph * TAU * 2), S(ph * TAU)
    weigh = win(t, 0.8, 1.5, 3.0, 3.6)
    toss = win(t, 3.6, 4.0, 5.3, 5.8)
    rock = S((t - 1.4) * TAU * 0.9) * win(t, 1.4, 1.7, 2.7, 3.3)
    up = bump(t, 4.1, 4.55) + bump(t, 4.7, 5.15)
    lh = mix(hand("Market", "L", d=(0, 0.02 * b, 0), rot=Rz(2.5 * sway)),
             hand("Market", "L", at=(-1.68, 0.34, -0.86), rot=Ry(-8) @ Rz(12 * rock)), weigh)
    rh = mix(hand("Market", "R", d=(0, 0.015 * b, 0)),
             hand("Market", "R", at=(1.42, -0.1, -0.85), d=(0, 0.42 * up, 0), rot=Rz(5 * up)), toss)
    return pose(((0.03 * sway, -0.08 + 0.02 * b + 0.02 * up, 0.0), (1.2 * b, 4 * sway * (1 - weigh - toss), 0)),
                (-b, 7 * sway * (1 - weigh - toss) + 9 * weigh - 6 * toss, 0),
                (2 - 2 * weigh - 8 * toss + 10 * up, 24 * weigh - 20 * toss + 12 * S(ph * TAU * 1.5) * (1 - weigh - toss), -6 * rock),
                rh, lh, (1, -0.6, 0.35), (-1, -0.6, 0.35), (0.44, 0.0, -12, 0), (-0.44, -0.08, 12, 0))


# ------------------------------------------------------------------ build + export + preview
FN = {"Smith": smith, "Shop": shop, "Vault": vault, "Boutique": boutique, "Market": market}
OUT = os.path.join(REPO, "Assets", "Blender", "NPCIdles")
MOVES = {}
for tag, fn in FN.items():
    spec = IdleSpec("NpcCap" + tag, "capital NPC " + tag.lower() + " idle", L, 60, fn)
    mv = build_idle(spec)
    print("[CAP IDLE %s] warnings:" % tag, A_["warnings"][:4] or "none", len(A_["warnings"]))
    MOVES[tag] = (mv, spec.length)
    with open(os.path.join(OUT, "idle_npc_cap_%s.lua" % tag.lower()), "w", encoding="utf-8") as fh:
        fh.write(export_idle(spec, mv).replace("class_idles.py", "capital_people_idles.py"))

P = {"__name__": "capital_people", "NPC_MOVES": MOVES, "AN": A_}
exec(open(os.path.join(SCR, "capital_people.py"), encoding="utf-8").read(), P)
SC = P["SC"]
SC.render.fps = A_["FPS"]
SC.frame_start, SC.frame_end = 0, int(round(L * A_["FPS"]))
SC.frame_set(0)


# ------------------------------------------------------------------ game data: ReplicatedStorage.Shared.NpcIdlesCapital
def _num(v, d):
    s = f"{v:.{d}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def write_module():
    out = ["-- NpcIdlesCapital: idle loops of the five capital shopkeepers, merged into Shared.NpcIdles",
           "-- (generated by Assets/Blender/scripts/capital_people_idles.py; same key format as NpcIdles).", "return {"]
    for tag, (mv, length) in MOVES.items():
        out.append("\tNpcCap%s = {\n\t\tlength = %s,\n\t\tkeys = [[" % (tag, length))
        for k in mv["Keys"]:
            parts = []
            for j in A_["IDLE_JOINTS"]:
                m = k["pose"].get(j, A_["I4"])
                s = ",".join(_num(v, 1) for v in A_["to_angles"](m))
                if j == "Root":
                    t = m.translation
                    s = ",".join(_num(v, 3) for v in (t.x, t.y, t.z)) + "," + s
                parts.append(s)
            out.append("|".join(parts))
        out.append("]],\n\t},")
    out.append("}")
    path = os.path.join(OUT, "NpcIdlesCapital.lua")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print("module", path, os.path.getsize(path), "bytes")


write_module()
