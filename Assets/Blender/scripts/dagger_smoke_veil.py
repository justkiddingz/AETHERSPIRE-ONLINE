"""SMOKE VEIL v2 (Nightfang dagger, defence) - user 2026-12-04: "กดแล้วระเบิดหมอกที่ตัว ... แล้วพุ่งไปทิศทางที่กด WASD ถ้าไม่กดจะพุ่งไปข้างหน้า".
Authored in Blender (real R15 character, IK, dagger_combo.py rig), preview first, then exported to Shared.DaggerSkillMoves / SwordMoves.

DESIGN BRIEF (anim-vfx-standard)
  Verb     : VANISH - throw a smoke bomb at your own feet, disappear in the cloud, burst away through it.
  Shape    : (1) bomb arm raised over the shoulder -> (2) slammed down at the feet in a deep crouch (the bomb bursts = STRIKE 0.20)
             -> (3) coil and burst into the same Naruto-style run as Shadow Stab (blades trailing) for ~15 studs -> (4) skid to a stop low,
             then rise to the idle.
  Colour   : black / violet fog (the dagger family).  Game side: fog bursts at the feet at 0.20, 5 s vanish starts there.
  Timeline : 0.00-0.10 raise | 0.10-0.20 slam (bomb bursts, Strike 0.20) | 0.20-0.28 coil | 0.28-0.70 dash (Travel 0.25-0.70, DEF_D studs)
             | 0.70-0.82 skid | 0.82-1.00 rise to the idle.
  Idle     : starts and ends on the Daggers idle key 0 (class_idles.py dag_pose(0)).
Run inside Blender (class_weapons.py first):
    exec(open(r"<repo>/Assets/Blender/scripts/dagger_smoke_veil.py", encoding="utf-8").read())
Output: scene "Idle_DaggerCombo" (preview), Assets/Blender/DaggerSkills/dagger_smoke_veil_moves.lua
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "dagger_combo.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "DaggerSkills")
INTERVAL = 1.4

RUN_R = ((0.45, 0.10, 0.85), (0.10, -0.15, 1.0), (-1, 0, 0.5))      # arms swept back, blades trailing (same as Shadow Stab's run)
RUN_L = ((-0.45, 0.10, 0.85), (-0.10, -0.15, 1.0), (1, 0, 0.5))

MOVES_SRC = {
    "DaggerSmoke": {"Strike": 0.20, "Keys": [
        {"t": 0.0, "idle": True},
        # raise: the right hand lifts the bomb over the shoulder, weight sinks a little
        K(0.10, "out", ((0.04, -0.70, 0.10), (8, -21, 0)), (-8, -11, 0), (0.55, 0.65, -50, 0), (-0.55, -0.55, 25, 0),
          ((0.85, 0.65, -0.35), (0.1, 0.9, -0.3), (-1, 0, 0)),
          ((-0.85, -0.20, -0.40), (-0.19, -0.95, -0.7), (1, 0, 0.3)), neck=(4, 24, 0)),
        # slam (0.20 = STRIKE): the bomb hits the ground at the feet - deep crouch, head down
        K(0.20, "in", ((0.0, -0.98, -0.10), (22, -10, 0)), (-14, -4, 0), (0.60, 0.50, -40, 0), (-0.60, -0.50, 20, 0),
          ((0.55, -0.80, -0.90), (0.1, -0.95, -0.4), (-1, 0, 0)),
          ((-0.90, -0.25, -0.50), (-0.19, -0.95, -0.7), (1, 0, 0.3)), neck=(10, 10, 0)),
        # coil: face the run direction, blades thrown back, ready to burst
        K(0.27, "out", ((0.08, -0.85, 0.10), (28, -8, 0)), (-8, -6, 0), (0.55, 0.60, -50, 0), (-0.55, -0.30, 22, 0),
          RUN_R, RUN_L, neck=(8, 10, 0)),
        # run A / B / A / B (strides swap)
        K(0.34, "linear", ((0.0, -0.95, -0.55), (58, 0, 0)), (-14, 0, 0), (0.30, -1.00, 0, 0.0), (-0.30, 0.85, 0, 0.45),
          RUN_R, RUN_L, neck=(-30, 0, 0)),
        K(0.43, "linear", ((0.0, -0.95, -0.60), (58, 0, 0)), (-14, 0, 0), (0.30, 0.85, 0, 0.45), (-0.30, -1.00, 0, 0.0),
          RUN_R, RUN_L, neck=(-30, 0, 0)),
        K(0.52, "linear", ((0.0, -0.95, -0.55), (58, 0, 0)), (-14, 0, 0), (0.30, -1.00, 0, 0.0), (-0.30, 0.85, 0, 0.45),
          RUN_R, RUN_L, neck=(-30, 0, 0)),
        K(0.61, "linear", ((0.0, -0.95, -0.60), (58, 0, 0)), (-14, 0, 0), (0.30, 0.85, 0, 0.45), (-0.30, -1.00, 0, 0.0),
          RUN_R, RUN_L, neck=(-30, 0, 0)),
        # skid: feet plant, torso swings upright, blades come forward (arrives low and ready)
        K(0.72, "out", ((0.0, -0.88, -0.30), (20, -6, 0)), (-10, -4, 0), (0.55, 0.25, -30, 0), (-0.55, -0.75, 18, 0),
          ((0.80, -0.10, -0.55), (0.1, -0.5, -1.0), (-1, 0, 0)),
          ((-0.80, -0.10, -0.55), (-0.1, -0.5, -1.0), (1, 0, 0)), neck=(8, 8, 0)),
        K(0.84, "inout", ((0.03, -0.62, 0.08), (6, -18, 0)), (-6, -9, 0), (0.55, 0.65, -50, 0), (-0.55, -0.55, 25, 0),
          ((0.95, 0.10, -0.35), (0.3, -0.9, -0.5), (-1, 0, -0.3)),
          ((-0.95, 0.00, -0.45), (-0.3, -0.9, -0.5), (1, 0, 0.3))),
        {"t": 1.0, "ease": "inout", "idle": True},
    ]},
}
COMBO = ["DaggerSmoke"]

# ------------------------------------------------------------------ preview only: the game-side Travel (t, forward studs)
PREVIEW_MOTION = [(0.0, 0), (0.25, 0), (0.70, 15), (5.0, 15)]


def _motion(t):
    for (t0, f0), (t1, f1) in zip(PREVIEW_MOTION, PREVIEW_MOTION[1:]):
        if t <= t1:
            a = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return f0 + (f1 - f0) * (a * a * (3 - 2 * a))
    return PREVIEW_MOTION[-1][1]


_idle_world_at_plain = idle_world_at
PREVIEW_ON = False


def idle_world_at(spec, move, t):
    W = _idle_world_at_plain(spec, move, t)
    if not PREVIEW_ON:
        return W
    off = T(0, 0, -_motion(t))
    return {k: off @ v for k, v in W.items()}


def _export_smoke():
    global PREVIEW_ON
    PREVIEW_ON = not globals().get("SMOKE_PREVIEW_STILL")
    spec, seq, moves = run()
    PREVIEW_ON = False
    src = os.path.join(OUT_DIR, "dagger_combo_moves.lua")
    dst = os.path.join(OUT_DIR, "dagger_smoke_veil_moves.lua")
    txt = open(src, encoding="utf-8").read().replace("dagger_combo.py (Nightfang dual dagger 3-hit combo",
                                                      "dagger_smoke_veil.py (Smoke Veil v2")
    open(dst, "w", encoding="utf-8").write(txt)
    os.remove(src)
    scn = bpy.context.window.scene
    cam = scn.camera
    cam.location = (-17.0, -7.5, 3.5)
    cam.rotation_euler = (Vector((0, -7.5, 1.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28
    return spec, seq, moves


spec, seq, moves = _export_smoke()
print("[dagger_smoke_veil] warnings:", warnings or "none")
