"""DASH ROLL (user 2026-12-04: "เปลี่ยนการ dash เป็นกลิ้ง ... กลิ้งแล้วฝุ่นตลบ", animation must be authored in Blender).
The Q dash becomes ONE forward tuck-roll (about 10 studs) for every weapon; the dust is game-side VFX (SkillFXClient.dashFX).

DESIGN BRIEF (anim-vfx-standard)
  Verb     : EVADE - duck under and tumble away along the movement direction.
  Shape    : a tight ball turning over FORWARD once (head leads), knees to the chest, weapon hugged to the chest.
  Timeline : 0.00-0.06 crouch (anticipation) | 0.06-0.12 dive in (feet leave the ground) | 0.12-0.30 the roll (one full turn)
             | 0.30-0.38 land in a low crouch | 0.38-0.62 rise to the idle.  Velocity burst in game = 0.25 s (Config.Dash).
  Rig sign : root X + = lean BACK, so a FORWARD roll is root X 0 -> -360 (keys step < 120 deg so the CFrame lerp never flips).
  Game side: Travel along the dash direction 10 studs (PREVIEW_MOTION below) + a small hop; the keys carry only the pose.
Run inside Blender (class_weapons.py + bow meshes first, like bow_skills.py):
    exec(open(r"<repo>/Assets/Blender/scripts/dash_roll.py", encoding="utf-8").read())
Output: scene "Idle_BowCombo" (preview), Assets/Blender/DashRoll/dash_roll_moves.lua
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_combo.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "DashRoll")
INTERVAL = 1.2

# ------------------------------------------------------------------ feet that follow the body (same helper as bow_skills.py)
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
    """K with the held item (left hand) and the free hand given in UpperTorso space; feet = body-relative feet while airborne."""
    U = _ut(root, waist)
    k = K(t, ease, root, waist, rf, lf, (_pt(U, Lh[0]), _dir(U, Lh[1]), _dir(U, Lh[2])),
          (_pt(U, Rf[0]), _dir(U, Rf[1]), _dir(U, Rf[2])), neck=neck,
          rpole=_dir(U, (1, -0.7, 0.4)), lpole=_dir(U, (-1, -0.6, 0.2)))
    if feet:
        k["bodyfeet"] = feet
    return k


HUG_L = ((-0.45, 0.05, -0.70), (0.1, 1.0, -0.1), (1, 0, 0))     # the held weapon hugged against the chest, left hand
HUG_R = ((0.40, 0.00, -0.65), (-1.0, 0.0, -0.2), (0, 1, 0))     # right hand over it, holding it in
TUCK = ((0.40, -0.85, -0.60, 70), (-0.40, -0.80, -0.65, 65))   # knees to the chest (LowerTorso space)
TUCK2 = ((0.42, -1.00, -0.45, 55), (-0.42, -0.95, -0.50, 50))  # slightly looser as the roll comes round

MOVES_SRC = {
    "DashRoll": {"Strike": 0.0, "Keys": [
        {"t": 0.0, "idle": True},
        # anticipation: duck, weapon pulled in, chin down, weight forward
        UTK(0.06, "out", ((0.0, -0.95, 0.05), (-14, 0, 0)), (-8, 0, 0), (0.45, 0.15, 0, 0), (-0.45, -0.15, 0, 0),
            HUG_L, HUG_R, neck=(-12, 0, 0)),
        # dive in: head leads, hips lift, feet leave the ground
        UTK(0.12, "in", ((0.0, -1.15, -0.25), (-70, 0, 0)), (-18, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0),
            HUG_L, HUG_R, neck=(-28, 0, 0), feet=((0.42, -1.25, -0.20, 35), (-0.42, -1.20, -0.25, 30))),
        # the roll: tight ball turning over forward
        UTK(0.18, "linear", ((0.0, -1.10, -0.05), (-150, 0, 0)), (-20, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0),
            HUG_L, HUG_R, neck=(-30, 0, 0), feet=TUCK),
        UTK(0.24, "linear", ((0.0, -1.10, 0.0), (-235, 0, 0)), (-20, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0),
            HUG_L, HUG_R, neck=(-30, 0, 0), feet=TUCK),
        UTK(0.30, "linear", ((0.0, -1.05, 0.05), (-315, 0, 0)), (-14, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0),
            HUG_L, HUG_R, neck=(-24, 0, 0), feet=TUCK2),
        # land in a low crouch (still turning the last few degrees), weapon still hugged
        UTK(0.38, "out", ((0.0, -1.00, 0.10), (-366, 0, 0)), (-10, 0, 0), (0.45, 0.25, 0, 0), (-0.45, -0.20, 0, 0),
            HUG_L, HUG_R, neck=(-8, 0, 0)),
        {"t": 0.62, "ease": "inout", "idle": True},
    ]},
}
COMBO = ["DashRoll"]

# ------------------------------------------------------------------ preview only: the game-side Travel / hop (t, forward studs, height)
PREVIEW_MOTION = {"DashRoll": [(0.0, 0, 0), (0.08, 0, 0), (0.12, 0.6, 0), (0.18, 3.5, 0.9), (0.24, 7.0, 1.1), (0.30, 10, 0.5), (0.38, 10, 0), (5.0, 10, 0)]}


def _motion(t):
    pts = PREVIEW_MOTION["DashRoll"]
    for (t0, f0, h0), (t1, f1, h1) in zip(pts, pts[1:]):
        if t <= t1:
            a = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return f0 + (f1 - f0) * a, h0 + (h1 - h0) * a, 0
    return pts[-1][1], pts[-1][2], 0


_idle_world_at_plain = idle_world_at


def idle_world_at(spec, move, t):
    W = _idle_world_at_plain(spec, move, t)
    if not globals().get("PREVIEW_ON"):
        return W
    f, h, sd = _motion(t)
    off = T(sd, h, -f)
    return {k: off @ v for k, v in W.items()}


def _export_roll():
    global PREVIEW_ON
    PREVIEW_ON = not globals().get("ROLL_PREVIEW_STILL")
    spec, seq, moves = run()
    PREVIEW_ON = False
    src = os.path.join(OUT_DIR, "bow_combo_moves.lua")
    dst = os.path.join(OUT_DIR, "dash_roll_moves.lua")
    txt = open(src, encoding="utf-8").read().replace("bow_combo.py (Stormcaller Bow 3-shot combo", "dash_roll.py (Q dash = forward tuck-roll")
    open(dst, "w", encoding="utf-8").write(txt)
    os.remove(src)
    scn = bpy.context.window.scene
    cam = scn.camera
    cam.location = (-15.0, -5.0, 3.0)
    cam.rotation_euler = (Vector((0, -5.0, 1.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28
    return spec, seq, moves


spec, seq, moves = _export_roll()
print("[dash_roll] warnings:", warnings)
