"""
Grovewarden (Thornlord): the real ATTACK (basic swipe, 100-136, hit at 118) and DEATH (150-200, holds at 200) clips (user 2026-12-04).
Run in Blender after the boss scene exists:  exec(open(r"<repo>/Assets/Blender/scripts/grovewarden_attack_death.py").read())
It rebuilds every clip via grovewarden_all_clips.py first, then keys these two on top (frames 100-136 / 150-200 are free there).
Then: EXPORT_SCENE = "GwThorn"; exec(export_monster.py)  ->  py pack_clips_rle.py gwthorn_clips.lua gwthorn_clips_rle.lua
"""
import bpy, math
exec(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\grovewarden_all_clips.py", encoding="utf-8").read())

rest = ((0, 0, 0), (0, 0, 0))
# ---- ATTACK: no wind-up the player can read - a quick snap: the right foreleg flicks back, rakes down and across (hit at +18 = frame 118)
clip(100, [
    (0, rest, {}),
    (9, ((0, 0.03, 0.02), (-2, 0, 0)), M(
        {"Chest": (-5, 0, 3)}, neck(-7, -6, -4, -3, 8), legs_front(-42, 66, 20, side="R", spread=16),
        legs_front(6, -5, 0, side="L"), tail(7, 5, 3), antlers(-3))),
    (18, ((0, -0.20, -0.04), (3, 0, 0)), M(
        {"Chest": (10, 0, -6)}, neck(10, 8, 6, 6, 20), legs_front(18, -10, -12, side="R", spread=-30),
        legs_front(-4, 4, 0, side="L"), tail(-6, -4, -2), antlers(4))),
    (24, ((0, -0.15, -0.03), (2, 0, 0)), M(
        {"Chest": (6, 0, -4)}, neck(6, 5, 4, 3, 10), legs_front(10, -6, -6, side="R", spread=-16), tail(-3, -2, -1))),
    (36, rest, {}),
])

# ---- DEATH: staggers back, forelegs buckle, antlers droop, topples onto its side, settles (holds at 200)
clip(150, [
    (1, rest, {}),
    (6, ((0, 0.10, 0.02), (-5, 0, 0)), M(                      # hit-recoil: head flung up and back
        {"Chest": (-8, 0, 0)}, neck(-16, -12, -8, -6, 30), legs_front(10, 0, 0, side="R"), legs_front(10, 0, 0, side="L"),
        tail(10, 8, 6), antlers(-6, 3))),
    (15, ((0, 0.14, -0.05), (-3, 0, 2)), M(                    # stagger: weight rocks back on the hind legs
        {"Chest": (-4, 0, 3)}, neck(-6, -5, -3, -2, 24), legs_front(26, 20, 6, side="R"), legs_front(20, 14, 4, side="L"),
        legs_hind(-8, 6, 0, side="R"), legs_hind(-8, 6, 0, side="L"), tail(8, 6, 4), antlers(-3, 2))),
    (26, ((0, 0.04, -0.22), (6, 0, 4)), M(                     # forelegs buckle, chest drops
        {"Chest": (8, 0, 0)}, neck(14, 12, 8, 6, 20), legs_front(-24, 78, 40, side="R", spread=6),
        legs_front(-20, 72, 36, side="L", spread=-6), legs_hind(6, -4, 0, side="R"), legs_hind(6, -4, 0, side="L"),
        tail(0, 0, 0), antlers(3, -2))),
    (36, ((0, 0.0, -0.40), (10, -22, 6)), M(                   # starts to tip sideways
        {"Chest": (10, 0, 0)}, neck(18, 14, 10, 8, 14), legs_front(-30, 84, 44, side="R", spread=8),
        legs_front(-26, 78, 40, side="L", spread=-8), legs_hind(12, -10, 4, side="R"), legs_hind(10, -8, 2, side="L"),
        tail(-6, -4, -2), antlers(5, -4))),
    (44, ((0, 0.0, -0.52), (6, -70, 4)), M(                    # topples
        {"Chest": (6, 0, 0)}, neck(14, 10, 8, 6, 8), legs_front(-18, 70, 36, side="R", spread=10),
        legs_front(-34, 86, 46, side="L", spread=-10), legs_hind(16, -14, 6, side="R"), legs_hind(14, -12, 4, side="L"),
        tail(-8, -6, -4), antlers(6, -5))),
    (49, ((0, 0.0, -0.56), (4, -82, 3)), M(                    # thud + small bounce
        {"Chest": (4, 0, 0)}, neck(10, 8, 6, 4, 6), legs_front(-14, 64, 34, side="R", spread=12),
        legs_front(-36, 88, 48, side="L", spread=-12), legs_hind(18, -16, 6, side="R"), legs_hind(16, -14, 4, side="L"),
        tail(-8, -6, -4), antlers(6, -6))),
    (50, ((0, 0.0, -0.56), (3, -80, 3)), M(
        {"Chest": (3, 0, 0)}, neck(8, 6, 5, 3, 4), legs_front(-12, 60, 30, side="R", spread=12),
        legs_front(-36, 88, 48, side="L", spread=-12), legs_hind(18, -16, 6, side="R"), legs_hind(16, -14, 4, side="L"),
        tail(-8, -6, -4), antlers(6, -6))),
])

sc.timeline_markers.clear()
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
print("[grovewarden_attack_death] Attack 100-136 (hit 118), Death 150-200 keyed")
