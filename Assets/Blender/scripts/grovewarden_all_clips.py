"""
Grovewarden (Thornlord): ALL game clips in one scene, ready for export_monster.py (user 2026-12-04: "put every animation in the game").
Run in Blender (after the boss scene exists):  exec(open(r"<repo>/Assets/Blender/scripts/grovewarden_all_clips.py").read())
Layout (24 fps, keys on 1+3k frames where possible):
  Idle 1-48 | Walk 60-84 | Run 210-234 (grovewarden_locomotion.py)
  RootSwipe 301-343 (go 323) | SporeBreath 361-511 (go 447) | BloomBurst 523-639 (go 607) | ThornLines 652-796 (go 750) | Overgrowth 802-1002 (go 948)
  <Skill> = start, <Skill>_go = the strike pose (the client stretches start..go over the server's warning time), <Skill>_end = recovered.
Then:  EXPORT_SCENE = "GwThorn"; exec(export_monster.py)  and  py Assets/Blender/scripts/pack_clips_rle.py  (quantise + run-length pack).
"""
import re, bpy
exec(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\grovewarden_locomotion.py", encoding="utf-8").read())
_src = open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\grovewarden_skills.py", encoding="utf-8").read()
for old, new in ((210, 301), (260, 361), (420, 523), (580, 652), (740, 802)):
    _src = _src.replace(f"clip({old},", f"clip({new},")
_src = _src.replace("sc.frame_start, sc.frame_end = 1, 960", "sc.frame_start, sc.frame_end = 1, 1002")
exec(_src)
_rest = ((0, 0, 0), (0, 0, 0))
pose(238, _rest, {})
pose(298, _rest, {})
build_anims()
sc.timeline_markers.clear()
sc.render.fps = 24
for nm, fr in (("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100), ("Attack_hit", 118), ("Attack_end", 136),
               ("Death", 150), ("Death_end", 200), ("Run", 210), ("Run_end", 234),
               ("RootSwipe", 301), ("RootSwipe_go", 323), ("RootSwipe_end", 343),
               ("SporeBreath", 361), ("SporeBreath_go", 447), ("SporeBreath_end", 511),
               ("BloomBurst", 523), ("BloomBurst_go", 607), ("BloomBurst_end", 639),
               ("ThornLines", 652), ("ThornLines_go", 750), ("ThornLines_end", 796),
               ("Overgrowth", 802), ("Overgrowth_go", 948), ("Overgrowth_end", 1002)):
    sc.timeline_markers.new(nm, frame=fr)
sc.frame_start, sc.frame_end = 1, 1002
sc.frame_set(1)
print("[grovewarden_all_clips] all clips keyed, markers set, frame_end 1002")
