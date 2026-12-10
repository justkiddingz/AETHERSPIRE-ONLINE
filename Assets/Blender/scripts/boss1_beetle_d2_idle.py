"""
Aetherspire Online - Floor 1 boss beetle (D2 Ancient Mossback): IDLE animation, 48 frames @ 24 fps, seamless loop (frame 49 == frame 1).
Keys the parts of the CLOSED beetle built by boss1_beetle_d2.py (scene "Boss1BeetleD2", objects D2closed_*):
  whole body: slow heavy breathing bob + tiny pitch   | abdomen: breathing (pitch) | head: slow look left / right + a nod
  (the antler horns are part of the head and move with it)  | wing cases: lift a hair with each breath
  front right leg: taps the ground twice per loop     | other legs: slight weight shift
Run AFTER boss1_beetle_d2.py in the same Blender session:
  exec(open(r"<repo>/Assets/Blender/scripts/boss1_beetle_d2_idle.py", encoding="utf-8").read(), {})
Optional: IDLE_VIDEO = r"<path>.mp4" renders a preview video.
"""
import bpy, math, os

scn = bpy.data.scenes["Boss1BeetleD2"]
bpy.context.window.scene = scn
PRE = "D2closed_"
TAU = math.tau
FR0, N = 1, 48


def ob(name):
    return bpy.data.objects[PRE + name]


def key(o, prop, idx, f, val):
    v = list(getattr(o, prop))
    v[idx] = val
    setattr(o, prop, v)
    o.keyframe_insert(data_path=prop, index=idx, frame=f)


# clear old animation on this beetle
for o in bpy.data.objects:
    if o.name.startswith(PRE) and o.animation_data:
        o.animation_data_clear()

base = {o.name: (tuple(o.location), tuple(o.rotation_euler)) for o in bpy.data.objects if o.name.startswith(PRE)}
frames = list(range(FR0, FR0 + N + 1, 3))      # every 3 frames, last == first
for f in frames:
    ph = (f - FR0) / N
    s1, s2 = math.sin(TAU * ph), math.sin(TAU * ph * 2)
    root = ob("Root")
    key(root, "location", 2, f, 0.07 * s1)
    key(root, "rotation_euler", 0, f, 0.012 * math.sin(TAU * ph + 0.8))
    ab = ob("Abdomen")
    key(ab, "rotation_euler", 0, f, 0.04 * math.sin(TAU * ph - 0.6))
    hd = ob("Head")
    key(hd, "rotation_euler", 2, f, 0.11 * s1)
    key(hd, "rotation_euler", 0, f, 0.035 * s2)
    for sx, s in ((-1, "L"), (1, "R")):
        e = ob("Elytra" + s)
        key(e, "rotation_euler", 1, f, sx * 0.03 * (0.5 + 0.5 * math.sin(TAU * ph - 0.6)))
        for k, key_ in enumerate("FMR"):
            up = ob(f"Leg{key_}{s}_Up")
            low = ob(f"Leg{key_}{s}_Low")
            key(up, "rotation_euler", 1, f, sx * 0.025 * math.sin(TAU * ph + k * 1.3))
            tap = 0.0
            if key_ == "F" and s == "R":                  # the front right leg taps the ground twice per loop
                tap = max(0.0, math.sin(TAU * ph * 2 - 0.4)) ** 2 * 0.22
            key(low, "rotation_euler", 1, f, sx * (tap - 0.02 * math.sin(TAU * ph + k)))

scn.frame_start, scn.frame_end, scn.render.fps = FR0, FR0 + N - 1, 24
scn.frame_set(FR0)

vid = globals().get("IDLE_VIDEO")
if vid:
    from mathutils import Vector as V
    cam = bpy.data.objects["D2_Cam"]
    target = V((0, 0.8, 3.4))
    cam.data.lens = 50
    cam.location = target + V((-7.5, -20.0, 5.0))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.render.resolution_x, scn.render.resolution_y = 720, 640
    try:
        scn.render.image_settings.file_format = "FFMPEG"
        scn.render.ffmpeg.format = "MPEG4"
        scn.render.ffmpeg.codec = "H264"
    except Exception as ex:
        print("ffmpeg setup failed", ex)
    scn.render.filepath = vid
    bpy.ops.render.render(animation=True)
print("idle keyed:", len(frames), "keys per channel; frames", scn.frame_start, "-", scn.frame_end)
