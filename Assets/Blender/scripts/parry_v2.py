"""Parry v2 (Ember Greatsword defensive): low ready stance with the blade held diagonally across the body.

Run inside Blender:
    import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
    exec(open(r"<repo>/Assets/Blender/scripts/parry_v2.py").read())

User 2026-12-01: the old ParryGuard (sword raised up) didn't look cool. New pose: crouch into a wide, low stance
and hold the greatsword at an angle across the front of the body (hilt low at the right hip, tip up to the
upper left, edge facing the enemy) - "ready to receive". The guard is held for the parry window
(Config Parry.Window = 2 s; the game loops Hold.From..Hold.To), then eases back to the stance.
The counter cuts after a successful parry keep using the existing moves.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "skill_anim_common.py"), encoding="utf-8").read())

WINDOW = 2.0
GUARD = {"root": ((0, -0.7, 0.1), (-4, -20, 0)), "waist": (-6, -15, 0),
         "rf": (0.6, 0.5, -30, 0), "lf": (-0.55, -0.5, 15, 0),
         # hilt in front of the right hip, blade rising diagonally to the upper left, edge toward the enemy
         "grip": (0.4, -0.35, -0.85), "tip": (-0.55, 0.75, -0.35), "edge": (0.25, 0.15, -0.95)}
PARRY = MoveSpec("ParryStance", "ParryV2", [
    {"t": 0.0, "fk": STANCE_KEY},
    {"t": 0.12, "ease": "out", **GUARD},
    # tiny breathing motion while waiting
    {"t": 0.12 + WINDOW / 2, "ease": "inout", **dict(GUARD, root=((0, -0.74, 0.1), (-5, -20, 0)))},
    {"t": 0.12 + WINDOW, "ease": "inout", **GUARD},
    {"t": WINDOW + 0.4, "ease": "inout", "fk": STANCE_KEY},
], end=WINDOW + 0.4, title="parry_v2.py: low diagonal guard (parry window)",
    camera=((6.5, -9.0, 4.5), (0.0, 0.0, 2.0), 32), markers=(("GUARD_UP", 0.12), ("WINDOW_END", 0.12 + WINDOW)),
    extra_lua=(f"Hold = {{ From = 0.12, To = {0.12 + WINDOW} }}, -- guard pose held for the parry window",))
run_move(PARRY)
