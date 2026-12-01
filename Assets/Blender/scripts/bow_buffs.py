"""Stormcaller Bow buffs + defensive moves (mirror the greatsword's greatsword_buffs.py / parry_v2.py timings).

  StaticCharge  (<-> Blazing Blade, Cast 0.25, 0.95 s): bow held upright in front of the face, the string hand
                sweeps up along the limb from the bottom tip to the top tip charging it with lightning, flick out.
  RapidFire     (<-> Battle Focus, Cast 0.45, 1.0 s): reach back over the right shoulder to the quiver, pull a
                fan of arrows, snap them onto the string in a low ready crouch.
  RicochetShot  (<-> Ember Heart, Cast 0.4, 1.0 s): raise one arrow high, then strike it down across the bow
                grip (the "clang" that charges the ricochet), recover.
  ShadowGuard   (<-> Parry, Hold 0.12..2.12, 2.4 s): low crouch with the bow held FLAT across the body as a guard,
                string hand ready at the nock (Shadow Parry window, the game loops Hold).
  GaleStep      (<-> Bulwark slot, 0.8 s): back-flip ~10 studs backward (Travel is negative = backward,
                SkillFXClient.travelMove must move along -facing), invulnerable in the air.

Signs: root / waist X + = lean back; Hip X + = thigh forward/up, Knee X - = shin folds back.

Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/bow_buffs.py", encoding="utf-8").read())
Scenes: StaticCharge, RapidFire, RicochetShot, ShadowGuard, GaleStep; Lua in Assets/Blender/BowSkills/
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_anim_common.py"), encoding="utf-8").read())

UP = Vector((0, 1, 0))
FWD = Vector((0, 0, -1))
FEET = {"rf": (0.45, 0.25, -20, 0), "lf": (-0.45, -0.3, 5, 0)}
CAM = ((10.0, 9.0, 5.0), (0.0, -1.0, 2.2), 35)


def on_bow(grip, aim, up, local):
    """a point on the bow (bow local coords) for a bow placed at grip/aim/up"""
    return tuple((bow_frame(grip, aim, up) @ T(*local)).translation)


# ---------------------------------------------------------------- Static Charge
SC_GRIP = Vector((-0.15, 0.55, -1.05))
SC_BODY = dict(FEET, root=((0, -0.2, 0), (2, -15, 0)), waist=(2, -10, 0))
static_keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    # bow upright in front of the face, string hand at the bottom limb tip
    dict(SC_BODY, t=0.1, ease="out", bow=(tuple(SC_GRIP), tuple(FWD), tuple(UP)),
         draw=on_bow(SC_GRIP, FWD, UP, (0.15, -0.85, 0.45))),
    # sweep up along the limb (through the grip) to the top tip: CAST at the tip
    dict(SC_BODY, t=0.17, ease="linear", bow=(tuple(SC_GRIP), tuple(FWD), tuple(UP)),
         draw=on_bow(SC_GRIP, FWD, UP, (0.2, 0.0, 0.2))),
    dict(SC_BODY, t=0.25, ease="out", bow=(tuple(SC_GRIP), tuple(FWD), tuple(UP)),
         draw=on_bow(SC_GRIP, FWD, UP, (0.15, 0.75, 0.4))),
    # flick the crackling hand out to the side
    dict(SC_BODY, t=0.4, ease="out", root=((0, -0.25, 0), (4, -15, 0)),
         bow=(tuple(SC_GRIP + Vector((0, 0.05, 0))), tuple(FWD), tuple(UP)), draw=(1.15, 0.6, -0.45),
         rpole=(1, -1, 0.3)),
    dict(SC_BODY, t=0.6, ease="linear", root=((0, -0.25, 0), (4, -15, 0)),
         bow=(tuple(SC_GRIP), tuple(FWD), tuple(UP)), draw=(1.1, 0.55, -0.45), rpole=(1, -1, 0.3)),
    {"t": 0.95, "ease": "inout", "fk": BOW_STANCE_KEY},
]
static_spec = MoveSpec(name="StaticCharge", scene="StaticCharge", keys=static_keys, end=0.95, camera=CAM,
                       title="bow_buffs.py - Static Charge (sweep the limb, charge it)", preview_end=1.2,
                       markers=(("CHARGED", 0.25),), extra_lua=("Cast = 0.25, -- bow charged (buff applied)",))

# ---------------------------------------------------------------- Rapid Fire
RF_GRIP = Vector((-0.5, 0.15, -1.6))
RF_LOW = dict(rf=(0.5, 0.4, -30, 0), lf=(-0.45, -0.55, 5, 0), root=((0, -0.75, 0.05), (-4, -30, 0)),
              waist=(-2, -22, 0))
rapid_keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    # reach back over the right shoulder to the quiver
    dict(FEET, t=0.18, ease="out", root=((0, -0.15, 0), (4, -10, 0)), waist=(4, 20, 0),
         bow=((-0.6, -0.1, -1.1), (0, 0, -1), (0, 1, 0)), draw=(0.45, 1.25, 0.55), rpole=(1, 0.5, -0.3)),
    dict(FEET, t=0.28, ease="linear", root=((0, -0.15, 0), (4, -10, 0)), waist=(4, 18, 0),
         bow=((-0.6, -0.1, -1.1), (0, 0, -1), (0, 1, 0)), draw=(0.5, 1.4, 0.65), rpole=(1, 0.5, -0.3)),
    # snap the fan of arrows onto the string, dropping into a low ready crouch: CAST
    dict(RF_LOW, t=0.45, ease="out", bow=(tuple(RF_GRIP), tuple(FWD), tuple(Vector((-0.5, 1, 0)).normalized())),
         draw=tuple(RF_GRIP - FWD * (STRING_Z + 0.35)), rpole=(1, 0.3, 1)),
    dict(RF_LOW, t=0.7, ease="linear", bow=(tuple(RF_GRIP), tuple(FWD), tuple(Vector((-0.5, 1, 0)).normalized())),
         draw=tuple(RF_GRIP - FWD * (STRING_Z + 0.4)), rpole=(1, 0.3, 1)),
    {"t": 1.0, "ease": "inout", "fk": BOW_STANCE_KEY},
]
rapid_spec = MoveSpec(name="RapidFire", scene="RapidFire", keys=rapid_keys, end=1.0, camera=CAM,
                      title="bow_buffs.py - Rapid Fire (quiver grab, fan of arrows)", preview_end=1.25,
                      markers=(("READY", 0.45),), extra_lua=("Cast = 0.45, -- rapid fire buff applied",))

# ---------------------------------------------------------------- Ricochet Shot
RS_GRIP = Vector((-0.3, 0.3, -1.1))
RS_BODY = dict(FEET, root=((0, -0.25, 0), (0, -20, 0)), waist=(0, -12, 0))
ricochet_keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    # arrow raised high in the string hand
    dict(RS_BODY, t=0.2, ease="out", root=((0, -0.1, 0), (6, -20, 0)), waist=(6, -12, 0),
         bow=(tuple(RS_GRIP), tuple(FWD), tuple(UP)), draw=(0.6, 1.45, -0.2), rpole=(1, -0.5, 0.5)),
    dict(RS_BODY, t=0.3, ease="linear", root=((0, -0.1, 0), (6, -20, 0)), waist=(6, -12, 0),
         bow=(tuple(RS_GRIP), tuple(FWD), tuple(UP)), draw=(0.62, 1.52, -0.18), rpole=(1, -0.5, 0.5)),
    # strike it down across the bow grip: CAST (clang + sparks)
    dict(RS_BODY, t=0.4, ease="in", root=((0, -0.45, -0.05), (-8, -20, 0)), waist=(-6, -12, 0),
         bow=(tuple(RS_GRIP), tuple(FWD), tuple(UP)), draw=on_bow(RS_GRIP, FWD, UP, (0.35, 0.05, 0.1)),
         rpole=(1, -0.5, 0.5)),
    dict(RS_BODY, t=0.6, ease="out", root=((0, -0.4, 0), (-4, -20, 0)), waist=(-3, -12, 0),
         bow=(tuple(RS_GRIP), tuple(FWD), tuple(UP)), draw=on_bow(RS_GRIP, FWD, UP, (0.45, -0.25, 0.5))),
    {"t": 1.0, "ease": "inout", "fk": BOW_STANCE_KEY},
]
ricochet_spec = MoveSpec(name="RicochetShot", scene="RicochetShot", keys=ricochet_keys, end=1.0, camera=CAM,
                         title="bow_buffs.py - Ricochet Shot (strike the arrow on the bow)", preview_end=1.25,
                         markers=(("CLANG", 0.4),), extra_lua=("Cast = 0.4, -- ricochet buff applied",))

# ---------------------------------------------------------------- Shadow Parry guard
WINDOW = 2.0
SG_GRIP = Vector((-0.05, 0.1, -1.35))
SG_UP = Vector((1, 0.25, 0)).normalized()  # bow held FLAT across the body (upper limb to the right)
SG_BODY = dict(rf=(0.6, 0.35, -15, 0), lf=(-0.6, -0.35, 15, 0), root=((0, -0.9, 0.1), (-8, -10, 0)),
               waist=(-6, -5, 0))
guard_keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    dict(SG_BODY, t=0.12, ease="out", bow=(tuple(SG_GRIP), tuple(FWD), tuple(SG_UP)),
         draw=tuple(SG_GRIP - FWD * (STRING_Z + 0.25) + Vector((0.1, 0.05, 0))), rpole=(1, -0.5, 0.6)),
    dict(SG_BODY, t=0.12 + WINDOW, ease="linear", bow=(tuple(SG_GRIP), tuple(FWD), tuple(SG_UP)),
         draw=tuple(SG_GRIP - FWD * (STRING_Z + 0.25) + Vector((0.1, 0.05, 0))), rpole=(1, -0.5, 0.6)),
    {"t": 0.12 + WINDOW + 0.28, "ease": "inout", "fk": BOW_STANCE_KEY},
]
guard_spec = MoveSpec(name="ShadowGuard", scene="ShadowGuard", keys=guard_keys, end=0.12 + WINDOW + 0.28,
                      camera=CAM, title="bow_buffs.py - Shadow Parry guard (bow flat across the body)",
                      preview_end=2.7,
                      extra_lua=(f"Hold = {{ From = 0.12, To = {0.12 + WINDOW} }}, -- guard pose held for the parry window",))

# ---------------------------------------------------------------- Gale Step (back-flip)
TUCK = {"RightHip": A(105, 0, 0), "RightKnee": A(-125, 0, 0), "RightAnkle": A(20, 0, 0),
        "LeftHip": A(110, 0, 0), "LeftKnee": A(-130, 0, 0), "LeftAnkle": A(20, 0, 0)}
ARMS_IN = {"LeftShoulder": A(70, 0, -20), "LeftElbow": A(60, 0, 0), "RightShoulder": A(70, 0, 20),
           "RightElbow": A(80, 0, 0)}


def flip_key(t, ease, pitch, y=0.0):
    return {"t": t, "ease": ease, "root": ((0, y, 0), (pitch, 0, 0)), "waist": (0, 0, 0),
            "left": dict(TUCK, **ARMS_IN)}


gale_keys = [
    {"t": 0.0, "fk": BOW_STANCE_KEY},
    # crouch and throw the arms up, leaning back
    dict(t=0.08, ease="out", root=((0, -0.6, 0.15), (14, 0, 0)), waist=(10, 0, 0),
         rf=(0.4, 0.05, 0, 0), lf=(-0.4, 0.05, 0, 0),
         left={"LeftShoulder": A(150, 0, -10), "LeftElbow": A(10, 0, 0), "RightShoulder": A(150, 0, 10),
               "RightElbow": A(10, 0, 0)}),
    # back-flip: tucked, pitching backward through a full turn (90 deg keys so the rotation goes the right way)
    flip_key(0.18, "linear", 90),
    flip_key(0.28, "linear", 180),
    flip_key(0.38, "linear", 270),
    flip_key(0.47, "out", 355),
    # land in a crouch, bow ready
    dict(t=0.55, ease="out", root=((0, -0.75, -0.1), (-12, 0, 0)), waist=(-6, 0, 0),
         rf=(0.45, 0.2, -10, 0), lf=(-0.45, -0.25, 10, 0),
         bow=((-0.55, 0.0, -1.5), (0, 0.1, -1), (0, 1, 0)), draw=(0.15, 0.1, -0.5)),
    {"t": 0.8, "ease": "inout", "fk": BOW_STANCE_KEY},
]
# the flip keys use root pitch 360 -> write the last one as 355 so lerp_cf keeps going the same way; the landing
# key (-12) is only 7 degrees further round.
GALE_TRAVEL = [(0.0, 0), (0.08, 0), (0.18, -2.5), (0.38, -7.5), (0.5, -10), (0.8, -10)]
GALE_LIFT = [(0.0, 0), (0.08, 0), (0.2, 2.6), (0.28, 3.6), (0.38, 3.2), (0.5, 0.8), (0.55, 0), (0.8, 0)]
gale_spec = MoveSpec(name="GaleStep", scene="GaleStep", keys=gale_keys, end=0.8, camera=((14.0, 3.0, 5.5),
                     (0.0, 4.0, 2.5), 32), travel=GALE_TRAVEL, lift=GALE_LIFT,
                     title="bow_buffs.py - Gale Step (back-flip 10 studs)", preview_end=1.05,
                     markers=(("AIR", 0.18), ("LAND", 0.55)),
                     extra_lua=("Backward = true, -- Travel is negative: carry the character backward (away from facing)",
                                "Invulnerable = { From = 0.08, To = 0.55 }, -- i-frames while flipping"))

for sp in (static_spec, rapid_spec, ricochet_spec, guard_spec, gale_spec):
    print("=====", sp.name)
    run_bow_move(sp)
