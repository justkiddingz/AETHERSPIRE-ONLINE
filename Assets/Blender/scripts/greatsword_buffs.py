"""Ember Greatsword: buff + block cast animations (Blazing Blade, Battle Focus, Ember Heart, Bulwark block).

Run inside Blender:
    import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
    exec(open(r"<repo>/Assets/Blender/scripts/greatsword_buffs.py").read())

Each move gets its own Blender scene and its own Assets/Blender/SwordCombo/<name>_move.lua.
  BlazingBlade  (buff)  sword raised vertical in front of the face (salute) - the blade ignites - flourish down
  BattleFocus   (buff)  drop to one knee, plant the sword tip in the ground, hands on the pommel, head bowed
  EmberHeart    (buff)  fist to the chest, then a roar with the arms thrown wide (lifesteal)
  BulwarkBlock  (block) blade held upright in front as a shield, left hand braced on the flat, wide stance;
                        held HOLD seconds (the game loops this pose), then a stomp + shove when the armor buff comes
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "skill_anim_common.py"), encoding="utf-8").read())

CAM = ((6.5, -9.0, 4.5), (0.0, 0.0, 2.0), 32)  # in front of the character (front = -Y)
SWORD_HANG = {"RightShoulder": A(-5, 0, 12), "RightElbow": A(25, 0, 0), "RightWrist": A(-30, 0, 0)}
DUMMY_SWORD = {"grip": (0.9, -0.9, 0.2), "tip": (0.25, -0.35, -0.9), "edge": (1.0, 0.0, 0.0)}

# ---------------------------------------------------------------- Blazing Blade
SALUTE = {"grip": (0.2, 0.35, -0.75), "tip": (0.0, 1.0, 0.05), "edge": (1.0, 0.0, 0.0)}
BLAZING = MoveSpec("BlazingBlade", "BlazingBlade", [
    {"t": 0.0, "fk": STANCE_KEY},
    {"t": 0.18, "ease": "out", "root": ((0, -0.15, 0.0), (0, -5, 0)), "waist": (4, -5, 0),
     "rf": (0.4, 0.15, -10, 0), "lf": (-0.4, -0.15, 10, 0), **SALUTE},
    {"t": 0.55, "ease": "linear", "root": ((0, -0.12, 0.0), (2, -5, 0)), "waist": (6, -5, 0),
     "rf": (0.4, 0.15, -10, 0), "lf": (-0.4, -0.15, 10, 0),
     "grip": (0.2, 0.42, -0.75), "tip": (0.0, 1.0, 0.05), "edge": (1.0, 0.0, 0.0)},
    # flourish: the burning blade is swept down to the right
    {"t": 0.70, "ease": "in", "root": ((0, -0.35, -0.15), (-8, -20, 0)), "waist": (-6, -20, 0),
     "rf": (0.45, 0.3, -15, 0), "lf": (-0.45, -0.35, 10, 0),
     "grip": (0.75, -0.35, -0.8), "tip": (0.45, -0.4, -0.8), "edge": (0.6, -0.7, 0.3)},
    {"t": 0.95, "ease": "inout", "fk": STANCE_KEY},
], end=0.95, title="greatsword_buffs.py: Blazing Blade (salute, ignite, flourish)", camera=CAM,
    markers=(("IGNITE", 0.25),), extra_lua=("Cast = 0.25, -- blade catches fire (buff applied)",))

# ---------------------------------------------------------------- Battle Focus
KNEEL = {"root": ((0, -0.9, 0.1), (-4, 0, 0)), "waist": (-14, 0, 0),
         "rf": (0.4, 0.95, 0, 0), "lf": (-0.4, -0.55, 0, 0)}
PLANT = {"grip": (0.1, -0.1, -0.8), "tip": (0.0, -1.0, -0.06), "edge": (1.0, 0.0, 0.0)}
FOCUS = MoveSpec("BattleFocus", "BattleFocus", [
    {"t": 0.0, "fk": STANCE_KEY},
    # sword flipped tip-down and driven into the ground while dropping to one knee
    {"t": 0.22, "ease": "out", **KNEEL, **PLANT},
    {"t": 0.62, "ease": "linear", **dict(KNEEL, waist=(-18, 0, 0)), **PLANT},
    # snap back up, pulling the sword out
    {"t": 0.78, "ease": "out", "root": ((0, -0.35, 0.0), (-4, -8, 0)), "waist": (-2, -8, 0),
     "rf": (0.42, 0.2, -10, 0), "lf": (-0.42, -0.3, 10, 0),
     "grip": (0.35, 0.3, -0.9), "tip": (0.05, 0.85, -0.5), "edge": (1.0, 0.0, 0.0)},
    {"t": 1.0, "ease": "inout", "fk": STANCE_KEY},
], end=1.0, title="greatsword_buffs.py: Battle Focus (kneel, plant, focus)", camera=CAM,
    markers=(("FOCUS", 0.45),), extra_lua=("Cast = 0.45, -- crit buff applied",))

# ---------------------------------------------------------------- Ember Heart
EMBER = MoveSpec("EmberHeart", "EmberHeart", [
    {"t": 0.0, "fk": STANCE_KEY},
    # left fist to the chest, head down, sword hanging at the side
    {"t": 0.16, "ease": "out", "root": ((0, -0.3, 0.0), (-6, 0, 0)), "waist": (-12, 0, 0),
     "rf": (0.42, 0.1, -10, 0), "lf": (-0.42, -0.1, 10, 0), "twoHand": 0, **DUMMY_SWORD,
     "right": SWORD_HANG, "left": {"LeftShoulder": A(65, 0, 70), "LeftElbow": A(120, 0, 0)}},
    # roar: chest out, arms thrown wide (sword held out to the side)
    {"t": 0.40, "ease": "out", "root": ((0, -0.2, 0.1), (8, 0, 0)), "waist": (16, 0, 0),
     "rf": (0.5, 0.15, -15, 0), "lf": (-0.5, -0.1, 15, 0), "twoHand": 0, **DUMMY_SWORD,
     "right": {"RightShoulder": A(25, 0, 95), "RightElbow": A(15, 0, 0), "RightWrist": A(-60, 0, 0)},
     "left": {"LeftShoulder": A(25, 0, -105), "LeftElbow": A(20, 0, 0)}},
    {"t": 0.72, "ease": "linear", "root": ((0, -0.2, 0.1), (9, 0, 0)), "waist": (18, 0, 0),
     "rf": (0.5, 0.15, -15, 0), "lf": (-0.5, -0.1, 15, 0), "twoHand": 0, **DUMMY_SWORD,
     "right": {"RightShoulder": A(28, 0, 98), "RightElbow": A(15, 0, 0), "RightWrist": A(-60, 0, 0)},
     "left": {"LeftShoulder": A(28, 0, -108), "LeftElbow": A(20, 0, 0)}},
    {"t": 1.0, "ease": "inout", "fk": STANCE_KEY},
], end=1.0, title="greatsword_buffs.py: Ember Heart (fist to chest, roar)", camera=CAM,
    markers=(("ROAR", 0.4),), extra_lua=("Cast = 0.4, -- lifesteal buff applied",))

# ---------------------------------------------------------------- Bulwark block (defensive)
HOLD = 3.0
GUARD = {"root": ((0, -0.55, 0.05), (-6, -5, 0)), "waist": (-6, -5, 0),
         "rf": (0.6, 0.35, -20, 0), "lf": (-0.55, -0.45, 15, 0),
         "grip": (0.25, -0.15, -0.95), "tip": (0.0, 1.0, -0.12), "edge": (1.0, 0.0, 0.0), "twoHand": 0,
         "left": {"LeftShoulder": A(80, 0, 45), "LeftElbow": A(55, 0, 0)}}
BULWARK = MoveSpec("BulwarkBlock", "BulwarkBlock", [
    {"t": 0.0, "fk": STANCE_KEY},
    {"t": 0.12, "ease": "out", **GUARD},
    {"t": 0.12 + HOLD, "ease": "linear", **dict(GUARD, root=((0, -0.58, 0.05), (-7, -5, 0)))},
    # armor gained: stomp + shove the blade forward
    {"t": HOLD + 0.25, "ease": "out", "root": ((0, -0.5, -0.35), (-10, 0, 0)), "waist": (-8, 0, 0),
     "rf": (0.5, 0.3, -15, 0), "lf": (-0.5, -0.8, 10, 0.0),
     "grip": (0.25, 0.0, -1.5), "tip": (0.0, 0.95, -0.3), "edge": (1.0, 0.0, 0.0), "twoHand": 0,
     "left": {"LeftShoulder": A(85, 0, 40), "LeftElbow": A(30, 0, 0)}},
    {"t": HOLD + 0.55, "ease": "inout", "fk": STANCE_KEY},
], end=HOLD + 0.55, title="greatsword_buffs.py: Bulwark block (3 s guard, then armor)", camera=CAM,
    markers=(("GUARD_UP", 0.12), ("ARMOR", 0.12 + HOLD)),
    extra_lua=(f"Hold = {{ From = 0.12, To = {0.12 + HOLD} }}, -- loop the guard pose while blocking",))

for _spec in (BLAZING, FOCUS, EMBER, BULWARK):
    run_move(_spec)
