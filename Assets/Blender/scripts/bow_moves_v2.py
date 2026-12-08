# BOW moves v2 (user 2026-12-09: "same theme, cooler moves"). Injected into bow_skills.py by bow_v2_preview.py (uses its K / UTK /
# AIM helpers). Strike times and move lengths are the SAME as the moves in game, only the body does something new.
SPLIT = ((0.50, -1.05, -0.60, 10), (-0.50, -0.95, 0.60, 40))     # air: one leg forward, one back (LowerTorso space)
LAYOUT = ((0.30, -1.50, 0.15, 25), (-0.30, -1.50, 0.15, 25))     # air: body straight
SCISSOR = ((0.45, -1.35, -0.45, 10), (-0.45, -0.85, 0.50, 45))
KNEEL_B = ((0.45, 1.00, -20, 0), (-0.45, -0.75, 10, 0))          # right knee down behind, left foot far forward

_solve_legs_v1 = solve_legs


def solve_legs(tr, W, k, label):
    """+ k["kick"] = (side, (x, y, z, pitch)): ONE foot follows the body (a kick / brace), the other stays on the ground"""
    W = _solve_legs_v1(tr, W, k, label)
    if "kick" not in k:
        return W
    side, (lx, ly, lz, pitch) = k["kick"]
    sx = 1 if side == "Right" else -1
    LT = W["LowerTorso"]
    foot = LT @ T(lx, ly, lz) @ A(pitch, 0, 0)
    target = (foot @ T(0, 0.092, 0)).translation
    S_, K_, ok, d = solve_chain(W["LowerTorso"], (sx * 0.35, -0.18, 0), (0, 0.379, 0), (0, -0.361, 0),
                                (0, 0.341, 0), (0, -0.492, 0), target, LT.to_3x3() @ Vector((0, 1, -1)), -1)
    tr[side + "Hip"], tr[side + "Knee"] = S_, K_
    W = fk(tr)
    tr[side + "Ankle"] = rot_only((W[side + "LowerLeg"] @ T(0, -0.492, 0)).inverted() @ foot @ T(0, 0.092, 0))
    return W


def solve_arm(tr, W, side, hand, pole, label):
    """same as class_idle_common.solve_arm, but a target beyond the arm's length is pulled in toward the shoulder"""
    sx = 1 if side == "Right" else -1
    shoulder = (W["UpperTorso"] @ T(sx * 0.7, 0.507, 0)).translation
    for _ in range(40):
        target = (hand @ T(0, 0.113, 0)).translation
        S_, E_, ok, d = solve_chain(W["UpperTorso"], (sx * 0.7, 0.507, 0), (-sx * 0.35, 0.355, 0), (0, -0.301, 0),
                                    (0, 0.233, 0), (0, -0.451, 0), target, pole, 1)
        if ok:
            break
        hand = Matrix.Translation((shoulder - target).normalized() * 0.06) @ hand
    if not ok:
        warnings.append(f"{label}: {side} hand out of reach ({d:.2f})")
    tr[side + "Shoulder"], tr[side + "Elbow"] = S_, E_
    W = fk(tr)
    tr[side + "Wrist"] = rot_only((W[side + "LowerArm"] @ T(0, -0.451, 0)).inverted() @ hand @ T(0, 0.113, 0))
    return W


def V(t, ease, flip, D, draw, yaw=-60, y=-0.4, waist=(0, 0, 0), release=False, feet=None, ground=None, neck=(0, 28, 0),
      cant=0.0, rollz=0.0, hand=None, kick=None):
    """AIM with: cant = bow turned round the shot line (90 = flat), rollz = barrel roll, hand = free string hand (UpperTorso)."""
    D = Vector(D).normalized()
    root = ((0, y, 0), (flip, yaw, rollz))
    U = _ut(root, waist)
    shL = U @ Vector((-1.05, 0.5, 0))
    up = Vector(U.col[1][:3]).normalized()
    head = up - D * up.dot(D)
    head = head.normalized() if head.length > 1e-3 else Vector((0, 1, 0))
    anchor = U @ Vector((0.35, 0.90, -0.60))
    grip = shL + D * 1.2
    if cant:
        head = (Matrix.Rotation(math.radians(cant), 3, D) @ head).normalized()
    edge = D.cross(head).normalized()
    back = (anchor - grip).normalized()
    wrist = grip.lerp(anchor, draw) if not release else anchor + back * 0.45 + up * 0.15
    if hand:
        wrist = U @ Vector(hand)
    rf, lf = ground if ground else ((0, 0, 0, 0), (0, 0, 0, 0))
    k = K(t, ease, root, waist, rf, lf, (tuple(grip), tuple(head), tuple(edge)), (tuple(wrist), tuple(D), tuple(head)),
          neck=neck, rpole=tuple(-up * 0.5 - edge), lpole=tuple(-up - edge * 0.3))
    if not ground:
        k["bodyfeet"] = feet or TUCK
    if kick:
        k["kick"] = kick
    return k


def ring_d(a, dy=-0.05):  # a + = to the archer's right
    r = math.radians(a)
    return (math.sin(r), dy, -math.cos(r))


I0 = {"t": 0.0, "idle": True}


def END(t):
    return {"t": t, "ease": "inout", "idle": True}


FWD = (0, -0.02, -1.0)
M = {}

# ---------------------------------------------------------------- basics
# 1 lunge shot: step through with a long front leg, the string hand flies wide behind
M["BowShot1"] = {"Strike": 0.22, "Keys": [
    I0,
    V(0.12, "out", -4, FWD, 0.8, y=-0.55, ground=((0.55, 0.55, -40, 0), (-0.45, -0.75, 10, 0))),
    V(0.22, "in", -12, FWD, 1.0, yaw=-64, y=-0.80, release=True, ground=((0.55, 0.80, -40, 0.15), (-0.45, -1.00, 5, 0))),
    V(0.34, "out", -10, FWD, 1.0, yaw=-72, y=-0.80, release=True, ground=((0.55, 0.80, -40, 0.15), (-0.45, -1.00, 5, 0)),
      hand=(1.75, 0.85, 0.55)),
    END(0.62),
]}
# 2 hip shot: drop low and loose with the bow FLAT
M["BowShot2"] = {"Strike": 0.20, "Keys": [
    I0,
    V(0.12, "out", -6, (0, -0.05, -1), 0.9, yaw=-45, y=-1.10, cant=85, waist=(-6, 0, -14), ground=((0.95, 0.45, -50, 0), (-0.90, -0.50, 25, 0))),
    V(0.20, "in", -8, (0, -0.02, -1), 1.0, yaw=-40, y=-1.20, cant=90, waist=(-8, 0, -16), release=True, ground=((0.95, 0.45, -50, 0), (-0.90, -0.50, 25, 0))),
    V(0.34, "out", -4, (0, 0.08, -1), 1.0, yaw=-30, y=-1.05, cant=95, release=True, ground=((0.95, 0.45, -50, 0), (-0.90, -0.50, 25, 0)), hand=(1.60, 0.00, 0.20)),
    END(0.60),
]}
# 3 heavy shot (user 2026-12-09: no turning): sink wide and deep, long draw, hold, release - the recoil throws the archer back
DEEP3 = ((0.90, 0.55, -45, 0), (-0.85, -0.65, 20, 0))
M["BowShot3"] = {"Strike": 0.50, "Keys": [
    I0,
    V(0.14, "out", -14, (0, -0.35, -0.94), 0.35, yaw=-45, y=-0.95, ground=DEEP3, neck=(8, 28, 0)),
    V(0.30, "inout", -4, FWD, 1.0, yaw=-64, y=-1.15, waist=(-6, -4, -10), ground=DEEP3),
    V(0.44, "linear", -7, FWD, 1.0, yaw=-68, y=-1.22, waist=(-9, -6, -12), ground=DEEP3, neck=(6, 32, 0)),
    V(0.50, "in", 10, FWD, 1.0, yaw=-60, y=-1.00, waist=(8, 4, -4), release=True, ground=DEEP3),
    V(0.64, "out", 26, (0, 0.18, -1), 1.0, yaw=-48, y=-0.60, waist=(16, 10, 2), release=True,
      ground=((0.90, 0.55, -45, 0), (-0.75, -0.40, 20, 0.35)), hand=(1.8, 1.1, 0.6), neck=(-6, 26, 0)),
    V(0.80, "inout", 4, FWD, 0.5, yaw=-55, y=-0.85, ground=DEEP3),
    END(0.98),
]}

# ---------------------------------------------------------------- 1 Serrated Arrow: the LEFT FOOT braces the bow, draw with the back
BRACE_G = ((0.75, 0.55, -35, 0), (-0.60, -0.30, 15, 0))
FOOT = ("Left", (-1.20, -0.20, -0.30, 75))
M["BowSerrated"] = {"Strike": 0.52, "Keys": [
    I0,
    V(0.14, "out", 8, FWD, 0.6, yaw=-40, y=-0.75, ground=BRACE_G, kick=("Left", (-0.95, -0.85, -0.35, 30))),
    V(0.30, "inout", 24, FWD, 1.0, yaw=-48, y=-0.85, waist=(8, -4, -6), ground=BRACE_G, kick=FOOT, neck=(-16, 30, 0)),
    V(0.46, "linear", 32, FWD, 1.0, yaw=-52, y=-0.95, waist=(12, -6, -8), ground=BRACE_G, kick=FOOT, neck=(-22, 32, 0)),
    V(0.52, "in", 26, FWD, 1.0, yaw=-50, y=-0.90, waist=(10, 0, -4), release=True, ground=BRACE_G, kick=FOOT, neck=(-18, 30, 0)),
    V(0.64, "out", 38, (0, 0.2, -1), 1.0, yaw=-30, y=-0.30, waist=(14, 8, 0), release=True, feet=SPLIT, hand=(1.8, 1.0, 0.5), neck=(-24, 22, 0)),
    V(0.84, "in", -14, FWD, 0.2, yaw=-45, y=-1.20, waist=(-8, 0, -6), release=True, ground=KNEEL_B, hand=(0.9, -0.5, -0.6)),
    V(1.02, "inout", -8, FWD, 0.3, yaw=-50, y=-1.00, ground=KNEEL_B),
    END(1.25),
]}
# ---------------------------------------------------------------- 2 Arrow Rain: leap, arch back at the top, shoot the sky, drop to a knee
SKYD = (0, 0.92, -0.38)
M["BowRain"] = {"Strike": 0.60, "Keys": [
    I0,
    V(0.12, "out", -16, (0, -0.2, -1), 0.3, yaw=-30, y=-1.15, ground=((0.55, 0.30, -30, 0), (-0.55, -0.30, 15, 0))),
    V(0.22, "in", 6, (0, 0.4, -0.9), 0.5, yaw=-110, y=-0.15, feet=SPLIT),
    V(0.32, "linear", 20, SKYD, 0.8, yaw=-220, y=-0.20, feet=SPLIT, neck=(-18, 10, 0)),
    V(0.44, "out", 34, SKYD, 1.0, yaw=-422, y=-0.20, waist=(12, 0, 0), feet=((0.45, -0.95, 0.75, 55), (-0.45, -1.20, 0.45, 40)), neck=(-32, 28, 0)),
    V(0.50, "in", 38, SKYD, 1.0, yaw=-420, y=-0.20, waist=(14, 0, 0), release=True, feet=((0.45, -0.95, 0.75, 55), (-0.45, -1.20, 0.45, 40)), neck=(-36, 28, 0)),
    V(0.66, "out", 20, (0, 0.75, -0.65), 1.0, yaw=-414, y=-0.25, release=True, feet=SCISSOR, hand=(1.7, 1.3, 0.4), neck=(-24, 28, 0)),
    V(0.84, "in", -20, (0, -0.5, -0.87), 0.1, yaw=-400, y=-1.25, release=True, ground=KNEEL_B, hand=(1.1, -0.4, -0.3), neck=(8, 28, 0)),
    V(1.00, "inout", -10, (0, -0.2, -1), 0.2, yaw=-405, y=-1.05, ground=KNEEL_B),
    END(1.20),
]}
# ---------------------------------------------------------------- 3 Shockwave: jump high and drive the arrow DOWN
DOWND = (0, -0.38, -0.92)
M["BowShock"] = {"Strike": 0.50, "Keys": [
    I0,
    V(0.12, "out", -18, (0, 0.1, -1), 0.3, yaw=-40, y=-1.15, ground=((0.55, 0.35, -30, 0), (-0.55, -0.35, 15, 0))),
    V(0.24, "in", 28, (0, 0.5, -0.86), 0.6, yaw=-50, y=-0.20, waist=(14, 0, 0), feet=LAYOUT),
    V(0.40, "out", 16, (0, 0.1, -1), 1.0, yaw=-66, y=-0.20, waist=(12, -4, -6), feet=TUCK),
    V(0.50, "in", -18, DOWND, 1.0, yaw=-60, y=-0.20, waist=(-10, 4, -4), release=True, feet=TUCK, neck=(10, 30, 0)),
    V(0.62, "out", -4, (0, -0.2, -1), 1.0, yaw=-46, y=-0.20, release=True, feet=SPLIT, hand=(1.75, 0.9, 0.5)),
    V(0.84, "in", -16, DOWND, 0.1, yaw=-40, y=-1.20, release=True, ground=((0.90, 0.45, -50, 0), (-0.85, -0.55, 25, 0)), hand=(1.2, -0.3, -0.2)),
    END(1.20),
]}
# ---------------------------------------------------------------- 4 Somersault Volley: knee slide in, corkscrew flip, 3 shots upside down
SHOTD = (0, -0.54, -0.84)
SLIDE = ((0.45, -0.75, 0.75, 55), (-0.40, -0.55, -1.05, 20))
M["BowFlipShot"] = {"Strike": 0.38, "Keys": [
    I0,
    UTK(0.07, "out", ((0.0, -0.80, -0.20), (-30, 0, 0)), (-8, 0, 0), (0.30, -0.90, 0, 0.0), (-0.30, 0.80, 0, 0.45), RUN_BOW, RUN_RH, neck=(-20, 0, 0)),
    UTK(0.13, "linear", ((0.0, -1.35, 0.20), (28, -25, 0)), (6, -10, 0), (0, 0, 0, 0), (0, 0, 0, 0), RUN_BOW,
        ((1.45, -0.90, 0.35), (0.2, -1.0, 0.2), (0, 0, -1)), neck=(-22, 20, 0), feet=SLIDE),
    UTK(0.22, "linear", ((0.0, -1.38, 0.25), (34, -35, 0)), (8, -14, 0), (0, 0, 0, 0), (0, 0, 0, 0), RUN_BOW,
        ((1.45, -0.95, 0.40), (0.2, -1.0, 0.2), (0, 0, -1)), neck=(-26, 25, 0), feet=SLIDE),
    UTK(0.26, "in", ((0.0, -1.05, 0.0), (-20, 10, 0)), (-10, 0, 0), (0.45, -0.1, 0, 0), (-0.45, -0.05, 0, 0),
        ((-0.85, -0.35, -0.80), (0.1, 1.0, 0.1), (1, 0, 0)), ((0.80, -0.35, -0.80), (0, -0.2, -1.0), (0, 1, 0))),
    V(0.32, "out", 90, (0, -0.2, -1), 0.6, yaw=60, y=-0.20, feet=LAYOUT),
    V(0.38, "in", 160, SHOTD, 1.0, yaw=55, y=-0.20, release=True, feet=SPLIT, neck=(0, -30, 0)),
    V(0.41, "linear", 170, SHOTD, 1.0, yaw=20, y=-0.20, feet=SPLIT, neck=(0, -20, 0)),
    V(0.44, "in", 180, SHOTD, 1.0, yaw=-10, y=-0.20, release=True, feet=SPLIT, neck=(0, 0, 0)),
    V(0.47, "linear", 190, SHOTD, 1.0, yaw=-40, y=-0.20, feet=SPLIT),
    V(0.50, "in", 200, SHOTD, 1.0, yaw=-65, y=-0.20, release=True, feet=SPLIT, neck=(0, 20, 0)),
    V(0.57, "linear", 300, (0, -0.2, -1), 0.4, yaw=-40, y=-0.45, feet=TUCK),
    V(0.64, "in", 354, FWD, 0.5, yaw=-50, y=-1.25, ground=KNEEL_B, neck=(0, 30, 0)),
    END(0.80),
]}
# ---------------------------------------------------------------- 5 Pinning Shot: slide forward on one knee, bow flat, five at the legs
PIND = [(-0.12, -0.30, -0.95), (0.10, -0.30, -0.95), (-0.05, -0.34, -0.94), (0.12, -0.26, -0.95), (0.0, -0.30, -0.95)]
PSL = ((0.45, 1.00, -20, 0), (-0.55, -0.95, 15, 0))


def _pin():
    keys = [I0, V(0.14, "out", -6, (0, -0.2, -1), 0.6, yaw=-40, y=-0.9, cant=55, ground=((0.6, 0.6, -35, 0), (-0.5, -0.8, 12, 0))),
            V(0.25, "inout", 14, PIND[0], 1.0, yaw=-46, y=-1.30, cant=78, waist=(-14, 0, -10), ground=PSL, neck=(10, 28, 0))]
    for i, t in enumerate((0.30, 0.38, 0.46, 0.54, 0.62)):
        keys.append(V(t, "in", 17, PIND[i], 1.0, yaw=-44, y=-1.32, cant=82, waist=(-14, 0, -10), release=True, ground=PSL,
                      neck=(10, 28, 0), hand=(1.35, 0.25 + 0.15 * (i % 2), -0.05)))
        if i < 4:
            keys.append(V(t + 0.045, "out", 14, PIND[i + 1], 0.9, yaw=-46, y=-1.30, cant=78, waist=(-14, 0, -10), ground=PSL, neck=(10, 28, 0)))
    keys += [V(0.78, "out", 6, (0, -0.1, -1), 0.2, yaw=-30, y=-1.15, cant=60, release=True, ground=PSL, hand=(1.75, 0.7, 0.5)), END(1.10)]
    return keys


M["BowPin"] = {"Strike": 0.30, "Keys": _pin()}


# ---------------------------------------------------------------- 6 Barbed Volley (user 2026-12-09: no turning). Always facing the
# enemy, bow flat: sweep 1 standing wide, sweep 2 dropped to one knee, sweep 3 from a hop, land on the knee.
BWIDE = ((0.85, 0.45, -50, 0), (-0.80, -0.50, 25, 0))
BARB_STANCE = [dict(y=-0.70, ground=BWIDE, flip=-4), dict(y=-1.25, ground=KNEEL_B, flip=-8), dict(y=-0.20, feet=SPLIT, flip=10)]


def _barb():
    keys = [I0, V(0.16, "out", -2, ring_d(-40), 0.7, yaw=-30, y=-0.75, cant=60, waist=(0, 0, -10), ground=BWIDE)]
    for k, t0 in enumerate((0.30, 0.64, 0.98)):
        st = dict(BARB_STANCE[k])
        flip = st.pop("flip")
        sgn = 1 if k % 2 == 0 else -1

        def aim(t, a, release, draw=1.0, ease="linear", **extra):
            return V(t, ease, flip, ring_d(a), draw, yaw=-35 - a * 0.65, cant=82, waist=(0, 0, -16), release=release,
                     neck=(4, 18 + a * 0.15, 0), **st, **extra)

        keys.append(aim(t0 - 0.05, sgn * -62, False, ease="out"))
        for i in range(7):
            keys.append(aim(t0 + 0.04 * i, sgn * (-55 + 110 * i / 6), True))
        keys.append(aim(t0 + 0.28, sgn * 68, True, ease="out", hand=(1.75, 0.55, 0.25)))
    keys += [V(1.40, "in", -12, ring_d(20), 0.4, yaw=-45, y=-1.20, cant=55, release=True, ground=KNEEL_B, hand=(1.5, 0.1, 0.2)),
             V(1.56, "inout", -6, FWD, 0.6, yaw=-52, y=-0.9, cant=20, ground=KNEEL_B),
             END(1.75)]
    return keys


M["BowBarbed"] = {"Strike": 0.30, "Keys": _barb()}

# ---------------------------------------------------------------- 7 Hawk Eye: bow thrust to the sky, then draw the EMPTY string down to the eye
HF = ((0.55, 0.45, -30, 0), (-0.55, -0.45, 12, 0))
M["BowHawk"] = {"Strike": 0.50, "Keys": [
    I0,
    V(0.16, "out", -12, (0.2, -0.6, -0.8), 0.2, yaw=-20, y=-0.80, ground=HF, neck=(14, 10, 0)),
    V(0.32, "in", 14, (0, 0.98, -0.2), 0.35, yaw=-35, y=-0.20, waist=(10, 0, 0), ground=HF, neck=(-30, 15, 0)),
    V(0.50, "out", 6, (0, 0.32, -0.95), 1.0, yaw=-70, y=-0.55, waist=(2, -4, -4), ground=HF, neck=(-8, 36, 0)),
    V(0.86, "inout", 8, (0, 0.34, -0.94), 1.0, yaw=-72, y=-0.50, waist=(3, -4, -4), ground=HF, neck=(-10, 36, 0)),
    END(1.15),
]}
# ---------------------------------------------------------------- 8 Rapid Nock: twirl the bow, then a fan of arrows between the fingers
RF = ((0.50, 0.40, -25, 0), (-0.50, -0.40, 10, 0))


def _spin_bow(a):  # the bow turning like a wheel in front of the left hand (UpperTorso space)
    r = math.radians(a)
    return ((-0.80, 0.20, -1.10), (0, math.cos(r), math.sin(r)), (1, 0, 0))


def _rapid():
    keys = [I0]
    for i, a in enumerate((0, 90, 180, 270, 360, 450, 540)):
        keys.append(UTK(0.06 + i * 0.045, "linear", ((0.0, -0.30, 0.0), (-4, -8 + i * 3, 0)), (-3, -6, 0), *RF, _spin_bow(a),
                        ((0.95, -0.50, -0.30), (0.0, -1.0, -0.2), (0, 0, -1)), neck=(6, 0, 0)))
    fan = ((-0.80, 0.15, -1.05), (-0.7, 0.7, -0.1), (0.7, 0.7, 0))
    keys += [UTK(0.42, "out", ((0.0, -0.15, 0.0), (6, -14, 0)), (6, -12, 0), *RF, fan, ((1.55, 1.15, -0.25), (0.2, 1.0, -0.1), (0, 0, -1)), neck=(-8, -18, 0)),
             UTK(0.52, "in", ((0.0, -0.50, 0.0), (-8, 14, 0)), (-6, 12, 0), *RF, fan, ((0.25, 0.85, -1.15), (-0.2, 1.0, -0.2), (0, 0, -1)), neck=(8, 4, 0)),
             UTK(0.76, "out", ((0.0, -0.35, 0.0), (-4, 10, 0)), (-4, 10, 0), *RF, fan, ((0.30, 0.80, -1.10), (-0.2, 1.0, -0.2), (0, 0, -1)), neck=(6, 6, 0)),
             END(1.0)]
    return keys


M["BowRapid"] = {"Strike": 0.52, "Keys": _rapid()}
# ---------------------------------------------------------------- 9 Sniper's Focus: plant the bow, kneel behind it, breathe, rise into a level draw
M["BowSniper"] = {"Strike": 0.56, "Keys": [
    I0,
    UTK(0.16, "out", ((0.0, -0.45, 0.0), (6, -10, 0)), (6, -6, 0), *RF, ((-0.55, 1.05, -0.95), (0, 1, 0), (1, 0, 0)),
        ((0.55, 1.05, -0.80), (-0.7, 0.2, -0.7), (0, 1, 0)), neck=(-12, 6, 0)),
    UTK(0.32, "in", ((0.0, -1.30, 0.05), (-10, -6, 0)), (-10, 0, 0), KNEEL_B[0], KNEEL_B[1], ((-0.30, 0.25, -1.15), (0, 1, 0), (1, 0, 0)),
        ((0.10, 0.80, -1.00), (-0.5, 0.1, -0.8), (0, 1, 0)), neck=(24, 4, 0)),
    V(0.56, "out", -2, FWD, 1.0, yaw=-68, y=-1.15, waist=(-3, -5, -6), ground=KNEEL_B, neck=(2, 34, 0)),
    V(0.90, "inout", 0, FWD, 1.0, yaw=-69, y=-1.10, waist=(-2, -5, -6), ground=KNEEL_B, neck=(2, 34, 0)),
    V(1.08, "inout", 0, FWD, 0.6, yaw=-55, y=-0.55, ground=((0.50, 0.60, -30, 0), (-0.45, -0.45, 12, 0))),
    END(1.3),
]}
# ---------------------------------------------------------------- 10 Evasive Roll: a flat BARREL ROLL in the air going back, land aiming
ROLLH = (0.9, -0.1, -0.7)


def _roll():
    keys = [I0, V(0.09, "out", -16, FWD, 0.5, yaw=-30, y=-1.10, ground=((0.55, 0.2, -20, 0), (-0.55, -0.2, 10, 0)))]
    for t, rz, fl, yy in ((0.15, 40, 35, -0.45), (0.20, 110, 62, -0.25), (0.25, 180, 70, -0.20), (0.30, 250, 70, -0.20),
                          (0.35, 320, 55, -0.30), (0.41, 360, 25, -0.55)):
        keys.append(V(t, "linear", fl, (0, -0.15, -1), 0.8, yaw=-30, y=yy, rollz=rz, feet=LAYOUT, neck=(0, 20, 0)))
    keys += [V(0.52, "out", -6, FWD, 1.0, yaw=-55, y=-1.20, rollz=360, ground=KNEEL_B), END(0.75)]
    return keys


M["BowRoll"] = {"Strike": 0.14, "Keys": _roll()}


# ---------------------------------------------------------------- 11 Mirage Step: spin away sideways, come out of the turn low with the bow up
def _mirage():
    keys = [I0, V(0.08, "out", 0, FWD, 0.7, yaw=-30, y=-0.8, ground=((0.80, 0.40, -40, 0), (-0.30, -0.40, 15, 0)))]
    for t, yw, yy in ((0.16, 40, -0.55), (0.21, 130, -0.35), (0.26, 220, -0.30), (0.31, 300, -0.45)):
        keys.append(V(t, "linear", 4, FWD, 0.5, yaw=yw, y=yy, feet=SCISSOR, hand=(1.5, 0.3, 0.1)))
    keys += [V(0.40, "out", 2, FWD, 1.0, yaw=302, y=-1.20, ground=((0.95, 0.45, -40, 0), (-0.90, -0.55, 18, 0))), END(0.70)]
    return keys


M["BowMirage"] = {"Strike": 0.16, "Keys": _mirage()}

MOVES_SRC.update(M)
