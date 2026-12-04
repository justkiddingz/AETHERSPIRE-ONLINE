"""Stormcaller BOW skill moves - new set (user 2026-12-04: "มาเริ่มที่ธนูก่อน", board draft roster, dagger METHOD only).
Design source of truth = the Excalidraw board topic 11 (tools/design/skills_data.py, Bow section).
Timing standard: prep 50 % / release 10 % / recovery 40 % of the cast time; Strike = the shot.
Every move STARTS and ENDS on the Bow idle key 0 (class_idles.py bow_pose(0)). Reuses the rig / IK / export of bow_combo.py.

S1 (user 2026-12-04: "พุ่งเข้าไปหาแล้วกระโดดตีลังกายิงกลับหลัง") = THE bow's one dash-to-target skill:
  sprint at the target (cartoon run, bow trailing), plant, spring into a BACKFLIP away from it and, head-down in the
  air, loose one point-blank piercing arrow back at the target, land in a crouch and settle to the idle.
  Rig sign: root X + = lean BACK, so the backflip is root X 0 -> 360. Feet in the air follow the body ("bodyfeet").
  Game-side motion (not in the keys): Travel forward during the run, then Backward + Lift during the flip (PREVIEW_MOTION).

Run inside Blender (class_weapons.py + bow_lowpoly.py first):
    exec(open(r"<repo>/Assets/Blender/scripts/bow_skills.py", encoding="utf-8").read())
Output: scene "Idle_BowCombo" (preview), Assets/Blender/BowSkills/bow_skills_moves.lua
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
BOW_SKILLS_MODE = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_combo.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "BowSkills")
INTERVAL = 1.6

# ------------------------------------------------------------------ feet that follow the body (for flips)
# The root joint pivots near the LowerTorso, so body-relative feet / hands are given in LowerTorso / UpperTorso space.
_solve_legs_ground = solve_legs


def solve_legs(tr, W, k, label):
    if "bodyfeet" not in k:
        return _solve_legs_ground(tr, W, k, label)
    LT = W["LowerTorso"]
    for side, sx, (lx, ly, lz, pitch) in (("Right", 1, k["bodyfeet"][0]), ("Left", -1, k["bodyfeet"][1])):
        foot = LT @ T(lx, ly, lz) @ A(pitch, 0, 0)
        target = (foot @ T(0, 0.092, 0)).translation
        pole = LT.to_3x3() @ Vector((0, 0, -1))
        S_, K_, ok, d = solve_chain(W["LowerTorso"], (sx * 0.35, -0.18, 0), (0, 0.379, 0), (0, -0.361, 0),
                                    (0, 0.341, 0), (0, -0.492, 0), target, pole, -1)
        if not ok:
            warnings.append(f"{label}: {side} foot out of reach ({d:.2f})")
        tr[side + "Hip"], tr[side + "Knee"] = S_, K_
        W = fk(tr)
        tr[side + "Ankle"] = rot_only((W[side + "LowerLeg"] @ T(0, -0.492, 0)).inverted() @ foot @ T(0, 0.092, 0))
    return W


def _ut(root, waist):
    return fk({"Root": T(*root[0]) @ A(*root[1]), "Waist": A(*waist)})["UpperTorso"]


def _pt(M, p):
    return tuple(round(v, 4) for v in (M @ Vector(p)))


def _dir(M, d):
    return tuple(round(v, 4) for v in (M.to_3x3() @ Vector(d)).normalized())


def UTK(t, ease, root, waist, rf, lf, Lh, Rf, neck=(0, 0, 0), feet=None):
    """Like K, but the bow frame (grip, head, edge) and the string hand (wrist, finger, up) are given in UpperTorso space."""
    U = _ut(root, waist)
    k = K(t, ease, root, waist, rf, lf, (_pt(U, Lh[0]), _dir(U, Lh[1]), _dir(U, Lh[2])),
          (_pt(U, Rf[0]), _dir(U, Rf[1]), _dir(U, Rf[2])), neck=neck,
          rpole=_dir(U, (1, -0.7, 0.4)), lpole=_dir(U, (-1, -0.6, 0.2)))
    if feet:
        k["bodyfeet"] = feet
    return k


TUCK = ((0.42, -1.10, 0.55, 40), (-0.42, -1.00, 0.45, 35))   # knees pulled up, heels under the hips (LowerTorso space)


def AIM(t, ease, flip, D, draw, yaw=70, y=-0.2, waist=(0, 0, 0), release=False, feet=TUCK, ground=None, neck=(0, -40, 0), line=False):
    """Body flipped backward by `flip` degrees and turned `yaw` (left shoulder leads the arrow); the bow points along D
    (character space = at the target). draw 0..1 = string hand from the bow to the chin; release = hand snapped open past it."""
    D = Vector(D).normalized()
    root = ((0, y, 0), (flip, yaw, 0))
    U = _ut(root, waist)
    shL = U @ Vector((-1.05, 0.5, 0))
    shR = U @ Vector((1.05, 0.5, 0))
    up = Vector(U.col[1][:3]).normalized()
    head = up - D * up.dot(D)
    head = head.normalized() if head.length > 1e-3 else Vector((0, 1, 0))
    edge = D.cross(head).normalized()
    grip = shL + D * 1.1
    chin = shR + D * 0.35 + head * 0.1
    wrist = grip.lerp(chin, draw) if not release else shR - D * 0.15 + head * 0.3
    if line:   # (sky shots) real archer line: string hand anchors at the RIGHT cheek, the bow arm reaches along D from there
        anchor = U @ Vector((0.35, 0.95, -0.6))   # right jaw, in front of the face (UpperTorso space)
        grip = shL + D * 1.2                      # bow arm straight out of the left shoulder along the shot
        back = (anchor - grip).normalized()
        wrist = grip.lerp(anchor, draw) if not release else anchor + back * 0.35 + head * 0.2
    rf, lf = ground if ground else ((0, 0, 0, 0), (0, 0, 0, 0))
    k = K(t, ease, root, waist, rf, lf,
          (tuple(grip), tuple(head), tuple(edge)), (tuple(wrist), tuple(D), tuple(head)),
          neck=neck, rpole=tuple(-up * 0.5 - edge), lpole=tuple(-up - edge * 0.3))
    if not ground:   # ground=(rf, lf): feet planted on the ground like the other moves
        k["bodyfeet"] = feet
    return k


# bow + string hand while sprinting (UpperTorso space): bow trailing low behind in the left hand, right arm swung back
RUN_BOW = ((-1.10, -0.45, 0.42), (0.15, 0.55, 0.8), (1, 0, 0))
RUN_RH = ((1.15, -0.60, 0.50), (0.1, -0.3, 1.0), (0, 1, 0))
D_SHOT = (0, -0.54, -0.84)   # at the shot the archer is ~4.5 studs up and ~7 studs back from the target

MOVES_SRC = {
    # S1 Somersault Volley (dash) - 0.8 s, shots at 0.38 / 0.44 / 0.50 while flipping (Strike = the first)
    "BowFlipShot": {"Strike": 0.38, "Keys": [
        {"t": 0.0, "idle": True},
        # burst start: sink and lean into the run
        UTK(0.06, "out", ((0.0, -0.75, 0.10), (-18, 0, 0)), (-6, 0, 0), (0.50, 0.45, 0, 0), (-0.50, -0.35, 0, 0),
            RUN_BOW, RUN_RH, neck=(-8, 0, 0)),
        # cartoon run A / B: torso thrown forward, bow trailing
        UTK(0.12, "linear", ((0.0, -0.80, -0.40), (-42, 0, 0)), (-10, 0, 0), (0.30, -1.00, 0, 0.0), (-0.30, 0.85, 0, 0.45),
            RUN_BOW, RUN_RH, neck=(-25, 0, 0)),
        UTK(0.19, "linear", ((0.0, -0.80, -0.45), (-42, 0, 0)), (-10, 0, 0), (0.30, 0.85, 0, 0.45), (-0.30, -1.00, 0, 0.0),
            RUN_BOW, RUN_RH, neck=(-25, 0, 0)),
        # plant: both feet together, deep crouch, arms swing forward to throw the flip
        UTK(0.25, "in", ((0.0, -1.05, 0.05), (-14, 20, 0)), (-8, 0, 0), (0.45, -0.15, 0, 0), (-0.45, -0.05, 0, 0),
            ((-0.85, -0.35, -0.80), (0.1, 1.0, 0.1), (1, 0, 0)), ((0.80, -0.35, -0.80), (0, -0.2, -1.0), (0, 1, 0))),
        # take-off -> flip: nock and draw while turning over
        AIM(0.31, "out", 60, (0, -0.1, -1.0), 0.3, yaw=50, feet=((0.42, -1.35, 0.35, 20), (-0.42, -1.30, 0.30, 15))),
        # three quick shots while turning over (user 2026-12-04 "ยิงสามนัด"): draw -> loose at 0.38 / 0.44 / 0.50
        AIM(0.35, "linear", 120, (0, -0.4, -0.9), 1.0),
        AIM(0.38, "in", 155, D_SHOT, 1.0, release=True),
        AIM(0.41, "out", 190, D_SHOT, 1.0),
        AIM(0.44, "in", 220, D_SHOT, 1.0, release=True),
        AIM(0.47, "out", 248, D_SHOT, 1.0),
        AIM(0.50, "in", 275, D_SHOT, 1.0, release=True),
        AIM(0.56, "linear", 325, (0, -0.2, -1.0), 0.5, yaw=40, y=-0.4, feet=((0.42, -1.45, 0.20, 10), (-0.42, -1.40, 0.15, 5))),
        # land in a crouch facing the target, bow still raised
        UTK(0.62, "in", ((0.0, -1.05, 0.10), (6, -30, 0)), (-6, -14, 0), (0.55, 0.40, -40, 0), (-0.45, -0.40, 15, 0),
            ((-0.60, 0.10, -1.00), (0.1, 1.0, 0.0), (1, 0, 0)), ((0.40, 0.30, -0.60), (0.2, 0.0, -1.0), (0, 1, 0)), neck=(2, 30, 0)),
        {"t": 0.80, "ease": "inout", "idle": True},
    ]},
}
# A1 Arrow Rain - AoE circle at the target, 1.2 s: sink and draw at the sky (prep), loose ONE arrow straight up at 0.50,
# the rain lands at 0.60 (= Strike, damage), hold the recoil, lower the bow back onto the target, idle at 1.2
SKY_D = (0, 0.87, -0.5)
STANCE = ((0.60, 0.45, -40, 0), (-0.50, -0.45, 15, 0))
MOVES_SRC["BowRain"] = {"Strike": 0.60, "Keys": [
    {"t": 0.0, "idle": True},
    AIM(0.20, "out", 10, (0, 0.5, -0.87), 1.0, yaw=-66, y=-0.45, ground=STANCE, neck=(-10, 25, 0), line=True),
    AIM(0.42, "inout", 24, SKY_D, 1.0, yaw=-68, y=-0.55, ground=STANCE, neck=(-25, 30, 0), line=True),
    AIM(0.50, "in", 27, SKY_D, 1.0, yaw=-68, y=-0.55, release=True, ground=STANCE, neck=(-28, 30, 0), line=True),
    AIM(0.64, "out", 20, (0, 0.8, -0.6), 1.0, yaw=-64, y=-0.5, release=True, ground=STANCE, neck=(-20, 30, 0), line=True),
    AIM(0.88, "inout", 6, (0, 0.05, -1.0), 1.0, yaw=-55, y=-0.38, ground=STANCE, neck=(0, 25, 0), line=True),
    {"t": 1.2, "ease": "inout", "idle": True},
]}
# D1 Evasive Roll (defense, user 2026-12-04 "ทำ blender ที่วางแผนมา"): board plan = crouch, ONE backward roll, invulnerable
# (IFrames 1.5 s, no buff - same as the dagger evades), land side-on, back to idle. Kept LOW and QUICK so it never reads
# like S1's high flip: no shot, bow hugged to the chest, body tucked tight. 0.75 s; Strike 0.14 = the push-off (iframes start).
HUG_BOW = ((-0.45, 0.05, -0.70), (0.1, 1.0, -0.1), (1, 0, 0))     # bow upright against the chest, left hand
HUG_RH = ((0.40, 0.00, -0.65), (-1.0, 0.0, -0.2), (0, 1, 0))      # right hand over it, holding it in
ROLL_TUCK = ((0.40, -0.85, -0.60, 70), (-0.40, -0.80, -0.65, 65))  # knees to the chest
MOVES_SRC["BowRoll"] = {"Strike": 0.14, "Keys": [
    {"t": 0.0, "idle": True},
    # crouch: sink, bow pulled in, lean a touch forward (the anticipation)
    UTK(0.08, "out", ((0.0, -1.05, 0.05), (-10, 0, 0)), (-6, 0, 0), (0.45, 0.10, 0, 0), (-0.45, -0.10, 0, 0),
        HUG_BOW, HUG_RH, neck=(-10, 0, 0)),
    # push off: sit back, chin down, legs start to tuck
    UTK(0.14, "in", ((0.0, -1.20, 0.20), (35, 0, 0)), (10, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0),
        HUG_BOW, HUG_RH, neck=(25, 0, 0), feet=((0.42, -1.25, -0.20, 30), (-0.42, -1.20, -0.25, 25))),
    # the roll: tight ball turning over backwards
    UTK(0.24, "linear", ((0.0, -1.10, 0.0), (120, 0, 0)), (20, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0),
        HUG_BOW, HUG_RH, neck=(30, 0, 0), feet=ROLL_TUCK),
    UTK(0.33, "linear", ((0.0, -1.10, 0.0), (210, 0, 0)), (20, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0),
        HUG_BOW, HUG_RH, neck=(30, 0, 0), feet=ROLL_TUCK),
    UTK(0.42, "linear", ((0.0, -1.10, 0.0), (295, 0, 0)), (15, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0),
        HUG_BOW, HUG_RH, neck=(25, 0, 0), feet=((0.42, -1.30, -0.10, 30), (-0.42, -1.25, -0.15, 25))),
    # land in a low side-on crouch, bow already coming up at the target
    AIM(0.52, "out", 8, (0, -0.05, -1.0), 0.8, yaw=-50, y=-1.0, ground=STANCE, neck=(0, 30, 0), line=True),
    {"t": 0.75, "ease": "inout", "idle": True},
]}
# B1 Hawk Eye (buff, user 2026-12-04, corrected: "ชูธนูขึ้นเหนือหัว แล้วก็มีวงกลมขึ้นที่หัว ในวงกลมเป็นรูปเงานกกางปีกแล้วมีแสง"):
# coil low with the bow at the side, then thrust the bow HIGH OVER THE HEAD (left arm straight up, bow level) - a HAWK EMBLEM
# (circle + spread-wing hawk silhouette + light rays, hawk_emblem.py) blazes above the bow; hold, lower back to the idle.
# 1.15 s; Strike 0.50 = the emblem lights (the buff starts). Buffs never use attack slashes.
LOW_BOW = ((-1.05, -0.75, -0.30), (0.25, 1.0, -0.35), (1, 0, 0))    # bow hanging low in the left hand, tip forward-up
LOW_RH = ((0.95, -0.55, -0.20), (0.0, -1.0, -0.2), (0, 0, -1))      # right hand relaxed at the side
UP_BOW = ((-0.95, 0.85, -0.30), (0.15, 1.0, 0.05), (0, 0, -1))      # bow raised UPRIGHT, hand just above the head (user: lower, twice)
UP_RH = ((0.70, -0.20, -0.55), (-0.3, 0.2, -1.0), (0, 1, 0))         # right fist clenched in front of the chest
MOVES_SRC["BowHawk"] = {"Strike": 0.50, "Keys": [
    {"t": 0.0, "idle": True},
    # coil: sink, lean in, bow drops low, chin down (anticipation)
    UTK(0.24, "out", ((0.0, -0.50, 0.05), (-8, -10, 0)), (-6, -6, 0), (0.50, 0.40, -25, 0), (-0.50, -0.40, 10, 0),
        LOW_BOW, LOW_RH, neck=(10, 8, 0)),
    # thrust: rise onto the legs, bow driven straight up over the head
    UTK(0.42, "in", ((0.0, -0.10, 0.0), (6, -6, 0)), (6, -4, -12), (0.50, 0.40, -25, 0), (-0.50, -0.40, 10, 0),
        UP_BOW, UP_RH, neck=(-18, 4, 0)),
    # emblem lights: chest proud, head up at the bow
    UTK(0.50, "out", ((0.0, -0.06, 0.0), (8, -6, 0)), (8, -4, -14), (0.50, 0.40, -25, 0), (-0.50, -0.40, 10, 0),
        UP_BOW, UP_RH, neck=(-24, 4, 0)),
    # hold it high
    UTK(0.85, "inout", ((0.0, -0.12, 0.0), (5, -8, 0)), (5, -5, -12), (0.50, 0.40, -25, 0), (-0.50, -0.40, 10, 0),
        UP_BOW, UP_RH, neck=(-16, 6, 0)),
    {"t": 1.15, "ease": "inout", "idle": True},
]}
# S2 Pinning Shot (single + stun, user 2026-12-04 "กระสุนที่พุ่งออกไป เยอะๆ 4-5 ลูก"): ONE release that looses a FAN of 5 arrows
# low at the target's feet; they curve in and stake the ground all round it (= pinned, stun 1.5 s). Pose: drop into a deep
# wide crouch, cant the bow (torso rolled) and aim DOWN at the feet, full draw with a held breath, a hard snap release with
# the shoulders kicked back, hold the follow-through, rise to idle. 1.0 s; Strike 0.40 = the release.
PIN_D = (0, -0.28, -0.96)                                  # at the target's feet ~19 studs ahead
PIN_GROUND = ((0.75, 0.55, -45, 0), (-0.70, -0.55, 20, 0))  # wide low stance
# v2 (user 2026-12-04 "เปลี่ยนจากยิงครั้งเดียว เป็น animation ยิงหลายๆครั้งไวๆ"): FIVE rapid shots (draw-loose every 0.08 s,
# HitTimes 0.30 .. 0.62), the aim sweeps a little left/right so each arrow stakes a different spot round the feet; the stun
# lands with the last arrow. Damage split over the 5 arrows.
PIN_SHOTS = [0.30, 0.38, 0.46, 0.54, 0.62]
PIN_SWEEP = [-0.10, 0.08, -0.04, 0.10, 0.0]


def _pin_keys():
    keys = [{"t": 0.0, "idle": True},
            AIM(0.16, "out", -4, PIN_D, 0.6, yaw=-62, y=-0.85, waist=(0, 0, -22), ground=PIN_GROUND, neck=(12, 28, 0), line=True),
            AIM(0.26, "inout", -6, (PIN_SWEEP[0], -0.28, -0.96), 1.0, yaw=-64, y=-0.95, waist=(0, 0, -26), ground=PIN_GROUND,
                neck=(14, 30, 0), line=True)]
    for i, t in enumerate(PIN_SHOTS):
        d = (PIN_SWEEP[i], -0.28, -0.96)
        keys.append(AIM(t, "in", 2, d, 1.0, yaw=-61, y=-0.9, waist=(0, 0, -25), release=True, ground=PIN_GROUND, neck=(12, 30, 0), line=True))
        if i + 1 < len(PIN_SHOTS):
            nd = (PIN_SWEEP[i + 1], -0.28, -0.96)
            keys.append(AIM(t + 0.045, "out", -4, nd, 1.0, yaw=-63, y=-0.94, waist=(0, 0, -26), ground=PIN_GROUND, neck=(14, 30, 0), line=True))
    keys += [AIM(0.74, "out", 8, (0, -0.18, -0.98), 1.0, yaw=-58, y=-0.8, waist=(0, 0, -20), release=True, ground=PIN_GROUND, neck=(8, 30, 0), line=True),
             AIM(0.86, "inout", 4, (0, -0.1, -1.0), 0.85, yaw=-55, y=-0.6, waist=(0, 0, -10), ground=STANCE, neck=(4, 28, 0), line=True),
             {"t": 1.1, "ease": "inout", "idle": True}]
    return keys


MOVES_SRC["BowPin"] = {"Strike": 0.30, "Keys": _pin_keys()}

# A2 Barbed Volley (AoE + bleed DoT, user 2026-12-04 "กลับไปทำสกิลต่อ"; plan: one sweeping fan, not Pinning's aim at the feet):
# settle into a mid-low wide stance, cant the bow FLAT (torso rolled hard), coil the aim far to the LEFT at full draw, then the
# whole upper body SWEEPS left -> right (~110 deg) looseing 7 arrows on the way (one every 0.04 s) - a fan of barbed arrows across
# everything in front; follow-through on the right, swing back to centre, idle. 1.1 s; Strike 0.34 = the first arrow.
# v2 (user 2026-12-04 "ให้วนยิง 3 รอบนะเพื่อความเท่"): THREE sweeps across the 120 deg fan - left->right, right->left,
# left->right - 7 arrows each (one every 0.04 s, 21 in all), a quick snap re-draw between sweeps. 1.75 s; Strike 0.30.
# Damage = 3 volleys (one per sweep, at the sweep's middle arrow); the bleed is applied by the first.
BARB_N = 7
BARB_SWEEPS = [0.30, 0.64, 0.98]                                # first arrow of each sweep
BARB_SHOTS = [t0 + 0.04 * i for t0 in BARB_SWEEPS for i in range(BARB_N)]
BARB_HITS = [t0 + 0.04 * 3 for t0 in BARB_SWEEPS]              # middle arrow of each sweep = damage
BARB_GROUND = ((0.80, 0.45, -50, 0), (-0.75, -0.50, 25, 0))     # wide, a bit lower than the idle


def _barb_d(a_deg):
    a = math.radians(a_deg)
    return (math.sin(a), -0.10, -math.cos(a))                   # level fan (slightly down); + = to the archer's right


def _barb_aim(t, a, draw, release, ease="linear"):
    return AIM(t, ease, 0, _barb_d(a), draw, yaw=-20 - a * 0.8, y=-0.65, waist=(0, 0, -38), release=release,
               ground=BARB_GROUND, neck=(4, 16 + a * 0.15, 0), line=True)


def _barb_keys():
    keys = [{"t": 0.0, "idle": True},
            AIM(0.14, "out", -2, _barb_d(-30), 0.8, yaw=-40, y=-0.55, waist=(0, 0, -25), ground=BARB_GROUND, neck=(4, 20, 0), line=True),
            _barb_aim(0.26, -60, 1.0, False, "inout")]
    for k, t0 in enumerate(BARB_SWEEPS):
        sgn = 1 if k % 2 == 0 else -1                           # sweep direction
        for i in range(BARB_N):
            a = sgn * (-55 + 110 * i / (BARB_N - 1))
            keys.append(_barb_aim(t0 + 0.04 * i, a, 1.0, True))
            if i + 1 < BARB_N:
                keys.append(_barb_aim(t0 + 0.04 * i + 0.02, sgn * (-55 + 110 * (i + 0.5) / (BARB_N - 1)), 0.85, False))
        if k + 1 < len(BARB_SWEEPS):                            # overshoot + snap re-draw at the far edge
            keys.append(_barb_aim(t0 + 0.04 * (BARB_N - 1) + 0.04, sgn * 64, 1.0, True, "out"))
            keys.append(_barb_aim(BARB_SWEEPS[k + 1] - 0.03, sgn * 60, 1.0, False, "inout"))
    tl = BARB_SWEEPS[-1] + 0.04 * (BARB_N - 1)
    keys += [AIM(tl + 0.10, "out", 4, _barb_d(68), 1.0, yaw=-78, y=-0.6, waist=(0, 0, -30), release=True, ground=BARB_GROUND, neck=(2, 26, 0), line=True),
             AIM(tl + 0.20, "inout", 3, _barb_d(36), 0.9, yaw=-66, y=-0.52, waist=(0, 0, -20), ground=BARB_GROUND, neck=(1, 26, 0), line=True),
             AIM(tl + 0.34, "inout", 2, _barb_d(0), 0.8, yaw=-52, y=-0.45, waist=(0, 0, -10), ground=STANCE, neck=(0, 26, 0), line=True),
             {"t": 1.75, "ease": "inout", "idle": True}]
    return keys


MOVES_SRC["BowBarbed"] = {"Strike": 0.30, "Keys": _barb_keys()}

# B2 Rapid Nock (buff: attack speed, board plan): the right hand reaches OVER THE RIGHT SHOULDER to the back (where a quiver
# sits - no quiver model on the character now, so two LIGHT ARROWS form in the hand there), whips them up and over, and snaps
# BOTH onto the string in front of the chest; a quick ready-bounce, back to the idle. 1.0 s; Strike 0.52 = the arrows touch
# the string (the buff starts). Buffs never use attack slashes.
NOCK_BOW = ((-0.75, 0.25, -1.05), (-0.6, 0.8, -0.1), (0.8, 0.6, 0))   # v2: bow pushed FORWARD at chest height, canted ~35 deg left
REACH_RH = ((0.80, 1.35, 0.50), (-0.1, 1.0, 0.35), (0, 0, -1))   # v2: elbow HIGH and out, hand behind the right shoulder (readable)
PULL_RH = ((0.90, 1.78, 0.15), (0.05, 1.0, -0.1), (0, 0, -1))    # v2: arm straight UP - the two arrows held high
WHIP_RH = ((0.50, 1.20, -0.85), (-0.4, 0.2, -1.0), (0, 1, 0))     # whipped over and forward
NOCK_RH = ((-0.30, 0.40, -0.80), (-0.6, -0.1, -1.0), (0, 1, 0))   # v2: fingers set the arrows on the string at the bow's middle
RAPID_FEET = ((0.50, 0.40, -25, 0), (-0.50, -0.40, 10, 0))
MOVES_SRC["BowRapid"] = {"Strike": 0.52, "Keys": [
    {"t": 0.0, "idle": True},
    # reach: shoulders turn right, chin toward the right shoulder, elbow up (anticipation)
    UTK(0.18, "out", ((0.0, -0.20, 0.0), (-4, -16, 0)), (-2, -18, 4), *RAPID_FEET, NOCK_BOW, REACH_RH, neck=(-4, -30, 0)),
    # pull: rise onto the legs, arm straight up with the arrows
    UTK(0.32, "in", ((0.0, -0.12, 0.0), (4, -10, 0)), (6, -10, 6), *RAPID_FEET, NOCK_BOW, PULL_RH, neck=(-18, -16, 0)),
    # whip over and forward
    UTK(0.42, "linear", ((0.0, -0.16, 0.0), (-4, 2, 0)), (-2, 6, 0), *RAPID_FEET, NOCK_BOW, WHIP_RH, neck=(2, 8, 0)),
    # snap onto the string: dip, torso turned a touch left over the bow, eyes on the nock
    UTK(0.52, "in", ((0.0, -0.32, 0.0), (-8, 10, 0)), (-6, 12, 0), *RAPID_FEET, NOCK_BOW, NOCK_RH, neck=(14, 10, 0)),
    # ready bounce
    UTK(0.72, "out", ((0.0, -0.18, 0.0), (-3, 6, 0)), (-3, 8, 0), *RAPID_FEET, NOCK_BOW, NOCK_RH, neck=(6, 8, 0)),
    {"t": 1.0, "ease": "inout", "idle": True},
]}
# D2 Mirage Step (defense: decoy, user 2026-12-04 "เอาแบบก้าวเฉียงข้าง"): must NOT repeat D1 (low backward roll, far, iframes).
# A short quick SIDESTEP to the LEFT (~4 studs), no roll / no flip, the bow stays up on the target the whole time (eyes on it)
# - the job is to FOOL the enemy: a mirage of the archer stays in the idle spot and draws the attacks. Weight onto the right
# leg (anticipation), push off low and glide left (Strike 0.16 = the push-off = the mirage appears), land wide in a low aim.
# 0.7 s.
MIRAGE_LEAN = 1   # +1/-1: which waist-roll sign leans toward the step (checked in the preview)
MIRAGE_LOAD = ((0.80, 0.40, -40, 0), (-0.30, -0.40, 15, 0))    # weight sunk on the right leg, left foot light
MIRAGE_PUSH = ((1.05, 0.35, -40, 0), (-0.95, -0.40, 15, 0.25))   # right leg drives, left foot already reaching out sideways
MIRAGE_AIR = ((1.30, 0.30, -40, 0.35), (-0.70, -0.40, 15, 0.30))  # low glide: right leg trailing, left leading
MIRAGE_LAND = ((0.85, 0.45, -40, 0), (-0.80, -0.50, 15, 0))      # wide low landing, sliding to a stop
MIRAGE_D = (0, -0.05, -1.0)
MOVES_SRC["BowMirage"] = {"Strike": 0.16, "Keys": [
    {"t": 0.0, "idle": True},
    AIM(0.08, "out", 4, MIRAGE_D, 0.85, yaw=-55, y=-0.60, waist=(0, 0, MIRAGE_LEAN * -8), ground=MIRAGE_LOAD, neck=(0, 25, 0), line=True),
    AIM(0.16, "in", 2, MIRAGE_D, 0.9, yaw=-60, y=-0.80, waist=(0, 0, MIRAGE_LEAN * 16), ground=MIRAGE_PUSH, neck=(0, 28, 0), line=True),
    AIM(0.28, "linear", 4, MIRAGE_D, 0.95, yaw=-62, y=-0.55, waist=(0, 0, MIRAGE_LEAN * 12), ground=MIRAGE_AIR, neck=(0, 30, 0), line=True),
    AIM(0.40, "out", 6, MIRAGE_D, 1.0, yaw=-60, y=-1.00, waist=(0, 0, MIRAGE_LEAN * -4), ground=MIRAGE_LAND, neck=(0, 30, 0), line=True),
    {"t": 0.70, "ease": "inout", "idle": True},
]}
# S3 Serrated Arrow (single + bleed DoT 5 s, user 2026-12-04 "ลูกศรดูมี impact แบบให้มันดูรุนแรง", colours = bow navy/sky):
# ONE heavy shot - the deepest draw of the set. Sink into a wide low stance and draw to the cheek, HOLD it (a small tremble =
# the bow fighting back), then a hard release: the recoil throws the shoulders back and the archer skids back a little,
# hold the follow-through, settle, idle. 1.25 s; Strike 0.52 = the release.
SERR_D = (0, -0.05, -1.0)
SERR_GROUND = ((0.85, 0.55, -45, 0), (-0.80, -0.55, 20, 0))    # wide and low, right foot braced behind
SERR_SKID = ((0.85, 0.55, -45, 0), (-0.75, -0.45, 20, 0.15))   # front toe lifts as the recoil pushes back
MOVES_SRC["BowSerrated"] = {"Strike": 0.52, "Keys": [
    {"t": 0.0, "idle": True},
    AIM(0.14, "out", -2, SERR_D, 0.85, yaw=-58, y=-0.70, waist=(-4, 0, -6), ground=SERR_GROUND, neck=(4, 26, 0), line=True),
    AIM(0.32, "inout", -6, SERR_D, 1.0, yaw=-66, y=-1.00, waist=(-8, -4, -10), ground=SERR_GROUND, neck=(6, 32, 0), line=True),
    AIM(0.40, "linear", -5, SERR_D, 1.0, yaw=-65, y=-0.98, waist=(-7, -3, -8), ground=SERR_GROUND, neck=(6, 31, 0), line=True),
    AIM(0.46, "linear", -7, SERR_D, 1.0, yaw=-67, y=-1.02, waist=(-9, -5, -11), ground=SERR_GROUND, neck=(7, 32, 0), line=True),
    AIM(0.52, "in", 6, SERR_D, 1.0, yaw=-60, y=-0.90, waist=(6, 4, -4), release=True, ground=SERR_GROUND, neck=(0, 30, 0), line=True),
    AIM(0.60, "out", 22, (0, 0.12, -1.0), 1.0, yaw=-50, y=-0.75, waist=(14, 10, 2), release=True, ground=SERR_SKID, neck=(-4, 28, 0), line=True),
    AIM(0.84, "out", 9, SERR_D, 1.0, yaw=-57, y=-0.85, waist=(5, 4, -2), release=True, ground=SERR_GROUND, neck=(0, 30, 0), line=True),
    AIM(1.00, "inout", 4, SERR_D, 0.85, yaw=-55, y=-0.60, waist=(0, 0, -4), ground=STANCE, neck=(2, 28, 0), line=True),
    {"t": 1.25, "ease": "inout", "idle": True},
]}
# A3 Shockwave Arrow (AoE + stun 5 s, user 2026-12-04 "ได้ไหนลองดู"; replaces the board's lightning plan - bow = archery, no magic):
# ONE heavy LOBBED arrow: lean back and aim HIGH (~35 deg up) at full draw, hold, release -> the arrow arcs over and spears into
# the ground in the middle of the pack; a shockwave ring blasts out (stun). Different from S2 (aims down at the feet, 5 quick shots)
# and S3 (one straight shot). 1.2 s; Strike 0.50 = the release (the landing / damage comes later with the flight).
SHOCK_D = (0, 0.57, -0.82)
SHOCK_GROUND = ((0.80, 0.55, -40, 0), (-0.70, -0.60, 20, 0))   # wide, back foot braced (leaning back)
MOVES_SRC["BowShock"] = {"Strike": 0.50, "Keys": [
    {"t": 0.0, "idle": True},
    AIM(0.14, "out", 8, SHOCK_D, 0.8, yaw=-60, y=-0.55, waist=(10, 0, -6), ground=SHOCK_GROUND, neck=(-14, 26, 0), line=True),
    AIM(0.32, "inout", 14, SHOCK_D, 1.0, yaw=-66, y=-0.75, waist=(16, -4, -10), ground=SHOCK_GROUND, neck=(-20, 30, 0), line=True),
    AIM(0.44, "linear", 15, SHOCK_D, 1.0, yaw=-67, y=-0.78, waist=(17, -5, -11), ground=SHOCK_GROUND, neck=(-20, 31, 0), line=True),
    AIM(0.50, "in", 18, SHOCK_D, 1.0, yaw=-60, y=-0.70, waist=(18, 4, -4), release=True, ground=SHOCK_GROUND, neck=(-22, 30, 0), line=True),
    AIM(0.60, "out", 26, (0, 0.66, -0.75), 1.0, yaw=-52, y=-0.60, waist=(22, 10, 2), release=True, ground=SHOCK_GROUND, neck=(-24, 28, 0), line=True),
    AIM(0.84, "out", 14, SHOCK_D, 1.0, yaw=-57, y=-0.65, waist=(12, 4, -2), release=True, ground=SHOCK_GROUND, neck=(-14, 30, 0), line=True),
    AIM(1.00, "inout", 4, (0, 0.1, -1.0), 0.85, yaw=-55, y=-0.55, waist=(2, 0, -4), ground=STANCE, neck=(0, 28, 0), line=True),
    {"t": 1.2, "ease": "inout", "idle": True},
]}
# B3 Sniper's Focus (buff, user 2026-12-04 "ลองดู" = my option 1 "sniper stance": while standing STILL crit damage up a lot +
# basic shots pierce; moving weakens it - Hawk Eye = see far / crit often, this = plant and shoot). Board pose: drop onto the
# RIGHT knee, bow set low, then raise it to a level aim and HOLD one steady breath (no arrow loosed), rise back to the idle.
# 1.3 s; Strike 0.56 = focus locks (buff applied, emblem pops).
SNIPE_D = (0, 0.02, -1.0)
SNIPE_KNEEL = ((0.45, 1.00, -20, 0), (-0.45, -0.55, 15, 0))   # right knee down behind, left foot planted in front
SNIPE_MID = ((0.50, 0.60, -30, 0), (-0.45, -0.45, 12, 0))
MOVES_SRC["BowSniper"] = {"Strike": 0.56, "Keys": [
    {"t": 0.0, "idle": True},
    # drop to the knee, bow set low across the thigh, eyes down the line
    AIM(0.24, "out", -4, (0, -0.40, -0.92), 0.55, yaw=-58, y=-0.92, waist=(-8, 0, -4), ground=SNIPE_KNEEL, neck=(8, 28, 0)),
    # raise to a level aim, full draw to the cheek
    AIM(0.46, "inout", 0, SNIPE_D, 1.0, yaw=-66, y=-0.95, waist=(-2, -4, -6), ground=SNIPE_KNEEL, neck=(2, 32, 0), line=True),
    # focus locks: settle a hair lower, perfectly still
    AIM(0.56, "out", 0, SNIPE_D, 1.0, yaw=-67, y=-1.00, waist=(-3, -5, -6), ground=SNIPE_KNEEL, neck=(2, 33, 0), line=True),
    # hold the breath (tiny rise = the exhale)
    AIM(0.86, "inout", 0, SNIPE_D, 1.0, yaw=-67, y=-0.96, waist=(-2, -5, -6), ground=SNIPE_KNEEL, neck=(2, 33, 0), line=True),
    # rise, string eased off
    AIM(1.06, "inout", 0, (0, -0.05, -1.0), 0.7, yaw=-58, y=-0.50, waist=(0, 0, -4), ground=SNIPE_MID, neck=(2, 28, 0)),
    {"t": 1.3, "ease": "inout", "idle": True},
]}
COMBO = ["BowFlipShot", "BowRain", "BowRoll", "BowHawk", "BowPin", "BowBarbed", "BowRapid", "BowMirage", "BowSerrated", "BowShock",
         "BowSniper"]

# ------------------------------------------------------------------ preview only: the game-side Travel / Lift
# (t, forward studs, height studs). Run 0.04..0.25 = +15 forward; flip 0.27..0.62 = back to +9 with a 4.5 stud arc.
PREVIEW_MOTION = {"BowFlipShot": [(0.0, 0, 0), (0.04, 0, 0), (0.25, 15, 0), (0.27, 15, 0), (0.44, 12, 4.5), (0.62, 9, 0), (5.0, 9, 0)],
                  # D1 (user 2026-12-04: "ระยะถอยหลังให้ไกลครึ่งนึงของระยะโจมตี"): bow Range 26 -> roll 13 studs back,
                  # a small hop so the tucked ball clears the ground
                  "BowRoll": [(0.0, 0, 0), (0.12, 0, 0), (0.30, -6.5, 1.6), (0.50, -13, 0), (5.0, -13, 0)],
                  # (preview only) Hawk Eye stands still where the roll ended - otherwise the strip blends back 13 studs = a slide
                  "BowHawk": [(0.0, -13, 0), (5.0, -13, 0)],
                  "BowPin": [(0.0, -13, 0), (5.0, -13, 0)],
                  "BowBarbed": [(0.0, -13, 0), (5.0, -13, 0)],
                  "BowRapid": [(0.0, -13, 0), (5.0, -13, 0)],
                  # D2: (t, fwd, height, SIDE) - glide 4 studs to the LEFT (-X) between the push-off and the landing
                  "BowMirage": [(0.0, -13, 0, 0), (0.14, -13, 0, 0), (0.42, -13, 0, -4), (5.0, -13, 0, -4)],
                  # S3: (preview) back in line with the dummy; the recoil skids the archer ~1.2 studs back right after the release
                  "BowSerrated": [(0.0, -13, 0, 0), (0.52, -13, 0, 0), (0.66, -14.2, 0, 0), (5.0, -14.2, 0, 0)],
                  "BowShock": [(0.0, -1.5, 0, 0), (5.0, -1.5, 0, 0)],
                  "BowSniper": [(0.0, -1.5, 0, 0), (5.0, -1.5, 0, 0)]}
TARGET_FWD = 19.5


def _motion(t):
    i = min(int(t // INTERVAL), len(COMBO) - 1)
    pts = PREVIEW_MOTION.get(COMBO[i])
    if not pts:
        return 0, 0, 0
    pts = [p if len(p) == 4 else (*p, 0) for p in pts]
    t = t - i * INTERVAL
    for (t0, f0, h0, s0), (t1, f1, h1, s1) in zip(pts, pts[1:]):
        if t <= t1:
            a = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            if h1 > h0:      # rising: ease out
                ah = 1 - (1 - a) ** 2
            elif h1 < h0:    # falling: ease in
                ah = a * a
            else:
                ah = a
            sm = a * a * (3 - 2 * a)
            return f0 + (f1 - f0) * sm, h0 + (h1 - h0) * ah, s0 + (s1 - s0) * sm
    return pts[-1][1], pts[-1][2], pts[-1][3]


_idle_world_at_plain = idle_world_at


def idle_world_at(spec, move, t):
    W = _idle_world_at_plain(spec, move, t)
    if not globals().get("PREVIEW_ON"):
        return W
    f, h, sd = _motion(t)
    off = T(sd, h, -f)
    return {k: off @ v for k, v in W.items()}


def _export_skills():
    global PREVIEW_ON
    PREVIEW_ON = not globals().get("BOW_PREVIEW_STILL")  # still = pose check (no game-side travel / lift)
    spec, seq, moves = run()
    PREVIEW_ON = False
    src = os.path.join(OUT_DIR, "bow_combo_moves.lua")
    dst = os.path.join(OUT_DIR, "bow_skills_moves.lua")
    txt = open(src, encoding="utf-8").read().replace("bow_combo.py (Stormcaller Bow 3-shot combo",
                                                      "bow_skills.py (Stormcaller Bow SKILLS")
    open(dst, "w", encoding="utf-8").write(txt)
    os.remove(src)
    # target dummy + a side camera that sees the whole dash and flip
    scn = bpy.context.window.scene
    me = bpy.data.meshes.new("BowC_Target")
    import bmesh as _bm
    bm = _bm.new()
    _bm.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.9, radius2=0.9, depth=5.4)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(make_mat("SC_Dummy", (0.75, 0.6, 0.35)))
    dummy = bpy.data.objects.new("BowC_Target", me)
    dummy.location = (0, -TARGET_FWD, 2.7)
    scn.collection.objects.link(dummy)
    cam = scn.camera
    cam.location = (-17.0, -10.0, 5.0)
    cam.rotation_euler = (Vector((0, -10.0, 3.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 26
    return spec, seq, moves


spec, seq, moves = _export_skills()
