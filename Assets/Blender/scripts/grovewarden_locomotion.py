"""
Grovewarden (Thornlord) LOCOMOTION clips (user 2026-12-04: "add walk and run animation"). Run in Blender after the boss scene exists:
    exec(open(r"<repo>/Assets/Blender/scripts/grovewarden_locomotion.py").read())
Uses the pose helpers of grovewarden_skills.py (exec'ed first). Clips (24 fps, each ONE seamless loop of 24 frames; keys on the export's 1+3k frames):
    Walk 60-84  : slow diagonal walk (right-front + left-hind together), nodding head, swaying antlers
    Run  210-234: gallop-bound - fronts together, hinds together, body pitches and leaves the ground, antlers stream, tail up
Everything after frame 200 that the skill previews keyed is removed first (the skill clips can be rebuilt with grovewarden_skills.build_all()).
Then run export_monster.py (EXPORT_SCENE = "GwThorn") to bake gwthorn_clips.lua.
"""
import bpy, math
exec(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\grovewarden_skills.py", encoding="utf-8").read())

# ---- drop the skill-preview keys beyond the standard clips
def _fcurves(act):
    if hasattr(act, "fcurves"):          # Blender < 5
        return list(act.fcurves)
    out = []                             # Blender 5: layered actions
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


for o in OBJ.values():
    ad = o.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            kps = fc.keyframe_points
            for i in range(len(kps) - 1, -1, -1):
                if kps[i].co.x > 200:
                    kps.remove(kps[i])
            fc.update()


def tri(p):
    """0..1 phase -> triangle wave -1..1 (p=0 -> -1, p=.5 -> +1)"""
    p %= 1.0
    return -1 + 4 * p if p < 0.5 else 3 - 4 * p


def leg_pose(p, front, A, lift, side):
    """stance (p<.5): the leg sweeps from forward (-A) to back (+A); swing (p>=.5): lifted, folds the knee, swings forward."""
    p %= 1.0
    if p < 0.5:
        s = -A + 2 * A * (p / 0.5)
        fold = 0.0
    else:
        q = (p - 0.5) / 0.5
        s = A - 2 * A * q
        fold = math.sin(math.pi * q)
    if front:
        return legs_front(s, lift * fold - 0.15 * s * (1 - fold), -0.25 * lift * fold, 0.2 * lift * fold, side=side)
    return legs_hind(s * 0.9, lift * fold * 0.9 + 0.12 * s * (1 - fold), -0.3 * lift * fold, 0.2 * lift * fold, side=side)


def walk_pose(ph):
    br = math.sin(math.tau * ph * 2)
    parts = M(
        leg_pose(ph, True, 20, 38, "R"), leg_pose(ph + 0.5, True, 20, 38, "L"),
        leg_pose(ph + 0.5, False, 20, 38, "R"), leg_pose(ph, False, 20, 38, "L"),
        neck(5 * br - 3, 4 * br - 2, 3 * br - 1, 2 * br, 2),
        {"Chest": (1.5 * br, 0, 3 * math.sin(math.tau * ph)), "Barrel": (0, 0, -2 * math.sin(math.tau * ph))},
        tail(6 * math.sin(math.tau * (ph - 0.1)), 8 * math.sin(math.tau * (ph - 0.2)), 8 * math.sin(math.tau * (ph - 0.3))),
        antlers(2.5 * math.sin(math.tau * (ph * 2 - 0.2)), 2.5 * math.sin(math.tau * (ph - 0.1))),
    )
    body = ((0.0, 0.0, 0.02 * abs(math.sin(math.tau * ph * 2)) - 0.008), (1.2 * math.sin(math.tau * (ph * 2 + 0.25)), 0, 2.5 * math.sin(math.tau * ph)))
    return body, parts


def run_pose(ph):
    # front pair at phase ph, hind pair 0.38 later (gather / extend gallop)
    pf, pb = ph, ph + 0.38
    air = max(0.0, math.sin(math.tau * (ph - 0.1))) ** 1.5
    pitch = -9 * math.sin(math.tau * (ph + 0.05))
    parts = M(
        leg_pose(pf, True, 46, 78, "R"), leg_pose(pf + 0.04, True, 46, 78, "L"),
        leg_pose(pb, False, 44, 70, "R"), leg_pose(pb + 0.04, False, 44, 70, "L"),
        neck(-10 * math.sin(math.tau * (ph + 0.1)) - 6, -8 * math.sin(math.tau * (ph + 0.1)) - 4, -6 * math.sin(math.tau * (ph + 0.1)) - 3, -3, 6),
        {"Chest": (-6 * math.sin(math.tau * (ph + 0.05)), 0, 0), "Barrel": (5 * math.sin(math.tau * (ph + 0.2)), 0, 0)},
        tail(-18 + 8 * math.sin(math.tau * ph), -14 + 8 * math.sin(math.tau * (ph - 0.1)), -10 + 8 * math.sin(math.tau * (ph - 0.2))),
        antlers(-7 + 3 * math.sin(math.tau * (ph - 0.2)), 3 * math.sin(math.tau * ph)),
    )
    body = ((0.0, 0.0, 0.16 * air), (pitch, 0, 3 * math.sin(math.tau * ph)))
    return body, parts


def key_loop(f0, fn):
    for f in range(f0 - 2, f0 + 28, 3):          # 1+3k frames: f0-2 ... f0+25  (phase continues past the loop ends)
        body, parts = fn((f - f0) / 24.0)
        pose(f, body, parts)


key_loop(60, walk_pose)
key_loop(210, run_pose)
sc.timeline_markers.clear()
sc.render.fps = 24
for nm, fr in (("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100), ("Attack_hit", 118), ("Attack_end", 136),
               ("Death", 150), ("Death_end", 200), ("Run", 210), ("Run_end", 234)):
    sc.timeline_markers.new(nm, frame=fr)
sc.frame_start, sc.frame_end = 1, 240
sc.frame_set(1)
print("[grovewarden_locomotion] Walk 60-84, Run 210-234 keyed; markers set; frame_end 240")
