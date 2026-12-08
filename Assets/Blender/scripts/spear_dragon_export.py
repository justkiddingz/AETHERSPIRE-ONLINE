"""Exports the approved thunder-dragon spear moves (spear_dragon_all.py, user 2026-12-08 "ไม่ต้องแก้แล้ว") for the game:
  Assets/Blender/SpearDragon/stance.lua        = SPEAR_STANCE (new guard)
  Assets/Blender/SpearDragon/basic_moves.lua   = SpearThrust1..3      (-> Shared.WeaponMoves)
  Assets/Blender/SpearDragon/skill_moves.lua   = SpearLunge..SpearWall (-> Shared.SpearSkillMoves)
    exec(open(r"<repo>/Assets/Blender/scripts/spear_dragon_export.py", encoding="utf-8").read())
"""
import os, math

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "spear_dragon_all.py"), encoding="utf-8").read()
_src = _src.split('G["idle_world_at"] = preview_world')[0]
_src = _src[_src.index("import bpy, bmesh"):]
_src = _src[:_src.index("_old = bpy.data.scenes.get")] + _src[_src.index("# ============================================================================================ rig + real spear"):]
E = {"__name__": "speardragonexport"}
exec(_src, E)
G, BUILT, SPEC, MOVES_SRC, T, Matrix = E["G"], E["BUILT"], E["SPEC"], E["MOVES_SRC"], E["T"], E["Matrix"]
lua_cf, lua_curve, curve_at = G["lua_cf"], G["lua_curve"], G["curve_at"]
OUT = os.path.join(REPO, "Assets", "Blender", "SpearDragon")
os.makedirs(OUT, exist_ok=True)
JOINTS = ["Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow", "LeftWrist",
          "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"]


def body(pose, yaw=0.0):
    out = []
    for j in JOINTS:
        m = pose.get(j)
        if m is None:
            continue
        if j == "Root" and yaw:
            m = G["Ry"](yaw) @ m
        out.append(f"{j} = {lua_cf(m)}")
    return ", ".join(out)


def move_lua(game_name, src):
    spec, mv, d = SPEC[src], BUILT[src], MOVES_SRC[src]
    keys = mv["Keys"]
    keep = {0, len(keys) - 1}
    marks = {round(k["t"], 3) for k in d["keys"]} | {round(s, 3) for s in d["strikes"]}
    for i, k in enumerate(keys):
        if i % 2 == 0 or round(k["t"], 3) in marks:
            keep.add(i)
    lines = [f"\t{game_name} = {{", f"\t\tStrike = {d['strikes'][0]},"]
    if len(d["strikes"]) > 1:
        lines.append("\t\tStrikes = { " + ", ".join(str(s) for s in d["strikes"]) + " },")
    if spec.lift and not spec.travel:  # jumps in place are drawn on the body; dashes get their curves in WeaponMoves
        lines.append(f"\t\tLift = {lua_curve(spec.lift)}, -- studs up")
    lines.append("\t\tKeys = {")
    for i in sorted(keep):
        k = keys[i]
        head = f"\t\t\t{{ t = {round(k['t'], 3)}" + (', ease = "linear"' if i else "") + ", twoHand = 0, pose = "
        yaw = curve_at(spec.yaw, k["t"]) % 360 if spec.yaw else 0.0
        if i in (0, len(keys) - 1) and not yaw:
            lines.append(head + "SPEAR_STANCE_LEGS },")
        else:
            lines.append(head + "{ " + body(k["pose"], yaw) + " } },")
    lines += ["\t\t},", "\t},"]
    return "\n".join(lines) + "\n"


stance = BUILT["B1"]["Keys"][0]["pose"]
open(os.path.join(OUT, "stance.lua"), "w", encoding="utf-8").write("local SPEAR_STANCE_FULL = { " + body(stance) + " }\n")
basic = "".join(move_lua("SpearThrust%d" % i, "B%d" % i) for i in (1, 2, 3))
open(os.path.join(OUT, "basic_moves.lua"), "w", encoding="utf-8").write(basic)
NAMES = {"Lunge": "SpearLunge", "Circle": "SpearCyclone", "Nail": "SpearPin", "Fangs": "SpearGale", "Coil": "SpearFlurry", "Dive": "SpearSkyfall",
         "Mark": "SpearKeen", "Banner": "SpearTailwind", "Ascend": "SpearStorm", "Step": "SpearVault", "Guard": "SpearWall"}
skills = "".join(move_lua(NAMES[s], s) for s in E["ORDER"])
open(os.path.join(OUT, "skill_moves.lua"), "w", encoding="utf-8").write(skills)
print("[SPEAR DRAGON EXPORT] basic", len(basic), "skills", len(skills), "IK warnings:", E["WARN"] or "none")
