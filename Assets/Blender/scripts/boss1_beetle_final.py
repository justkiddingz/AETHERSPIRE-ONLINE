"""
Aetherspire Online - Floor 1 boss: ANCIENT MOSSBACK BEETLE, ONE rig, two states (user 2026-12-11):
  IDLE        = wings folded (the "left" beetle: cases shut, thin wings tucked under) + breathing animation      frames   1 -  48 (loop)
  WING SPREAD = used while casting a skill (the "right" beetle: cases lifted diagonally up and back, thin green wings swept out,
                abdomen raised, a few wing beats, then everything folds shut again)                               frames  60 - 132
The antler horns are part of the head. Same separate-parts hierarchy as boss1_beetle_d2.py (D2_Root > Body, Head, ElytraL/R, Abdomen, HindWingL/R inner > outer, legs up > low).
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss1_beetle_final.py", encoding="utf-8").read(), {})
Scene "Boss1BeetleFinal"; optional FINAL_FRAMES_DIR = folder for a PNG sequence of frames 1-132, FINAL_STILLS = True renders pose stills.
"""
import bpy, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["D2_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss1_beetle_d2.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau
rad = math.radians

# ------------------------------------------------------------------ scene
scn = bpy.data.scenes.get("Boss1BeetleFinal") or bpy.data.scenes.new("Boss1BeetleFinal")
bpy.context.window.scene = scn
for o in list(scn.objects):
    bpy.data.objects.remove(o, do_unlink=True)
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass
rng0 = random.Random(7)
acc0 = Acc("finaldais")
dais1(acc0, rng0)
hero(acc0, -3.9, -3.4)
mk(scn, "Dais", acc0, P(0, 0, 0), None, None, 0.0)
root = build_beetle(scn, "", 0.0, "closed")          # objects are named D2_<Part>
scn.world = bpy.data.worlds.get("B1_World")
for name, energy, colour, rot in (("key", 4.4, (1.0, 0.97, 0.88), (52, 0, -38)), ("rim", 4.2, (0.6, 1.0, 0.8), (68, 0, 145)),
                                  ("fill", 2.4, (0.85, 0.75, 1.0), (70, 0, 40))):
    sun = bpy.data.objects.new("F_" + name, bpy.data.lights.new("F_" + name, "SUN"))
    sun.data.energy, sun.data.color = energy, colour
    sun.rotation_euler = tuple(math.radians(a) for a in rot)
    scn.collection.objects.link(sun)
cam = bpy.data.objects.new("F_Cam", bpy.data.cameras.new("F_Cam"))
scn.collection.objects.link(cam)
scn.camera = cam

PRE = "D2_"


def ob(n):
    return bpy.data.objects[PRE + n]


def key(o, prop, idx, f, val):
    v = list(getattr(o, prop))
    v[idx] = val
    setattr(o, prop, v)
    o.keyframe_insert(data_path=prop, index=idx, frame=f)


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


for o in bpy.data.objects:
    if o.name.startswith(PRE) and o.animation_data:
        o.animation_data_clear()

# ------------------------------------------------------------------ IDLE (frames 1-48, loop)
for f in range(1, 50, 3):
    ph = (f - 1) / 48
    s1, s2 = math.sin(TAU * ph), math.sin(TAU * ph * 2)
    key(ob("Root"), "location", 2, f, 0.07 * s1)
    key(ob("Root"), "rotation_euler", 0, f, 0.012 * math.sin(TAU * ph + 0.8))
    key(ob("Abdomen"), "rotation_euler", 0, f, 0.04 * math.sin(TAU * ph - 0.6))
    key(ob("Head"), "rotation_euler", 2, f, 0.11 * s1)
    key(ob("Head"), "rotation_euler", 0, f, 0.035 * s2)
    for sx, s in ((-1, "L"), (1, "R")):
        key(ob("Elytra" + s), "rotation_euler", 1, f, sx * 0.03 * (0.5 + 0.5 * math.sin(TAU * ph - 0.6)))
        for k, kk in enumerate("FMR"):
            key(ob(f"Leg{kk}{s}_Up"), "rotation_euler", 1, f, sx * 0.025 * math.sin(TAU * ph + k * 1.3))
            tap = max(0.0, math.sin(TAU * ph * 2 - 0.4)) ** 2 * 0.22 if (kk == "F" and s == "R") else 0.0
            key(ob(f"Leg{kk}{s}_Low"), "rotation_euler", 1, f, sx * (tap - 0.02 * math.sin(TAU * ph + k)))
        key(ob("HindWing" + s + "_Inner"), "rotation_euler", 2, f, sx * rad(90))
        key(ob("HindWing" + s + "_Inner"), "rotation_euler", 1, f, 0.0)
        key(ob("HindWing" + s + "_Inner"), "scale", 1, f, 0.4)
        key(ob("HindWing" + s + "_Outer"), "rotation_euler", 2, f, sx * rad(172))

# ------------------------------------------------------------------ WING SPREAD (frames 60-132)
T0 = 60
OPEN = dict(ely=(rad(14), rad(46), rad(-6)), ab=rad(18), wi_y=rad(-16), wi_z=rad(40))
for f in range(48, 133, 2):
    t = f - T0                                        # 0 .. 72
    # openness curves: elytra open 60-72, wings unfold 64-78, hold, wings fold 108-118, elytra close 112-122
    e_open = smooth((f - 60) / 10.0) * (1 - smooth((f - 112) / 10.0))
    e_over = 0.10 * math.sin(math.pi * max(0.0, min(1.0, (f - 62) / 8.0))) * (1 if f < 90 else 0)   # little overshoot as the cases pop up
    w_open = smooth((f - 64) / 12.0) * (1 - smooth((f - 106) / 10.0))
    w_over = 0.12 * math.sin(math.pi * max(0.0, min(1.0, (f - 66) / 12.0))) * (1 if f < 90 else 0)
    beat = 0.0
    if 78 <= f <= 104:                                # wing beats while the skill is cast
        beat = math.sin((f - 78) / 8.0 * TAU) * min(1.0, (f - 78) / 4.0, (104 - f) / 4.0)
    if f >= 48 and f < 60:
        e_open = w_open = 0.0
    for sx, s in ((-1, "L"), (1, "R")):
        el = ob("Elytra" + s)
        a = e_open + e_over
        key(el, "rotation_euler", 0, f, OPEN["ely"][0] * a)
        key(el, "rotation_euler", 1, f, sx * OPEN["ely"][1] * a)
        key(el, "rotation_euler", 2, f, -sx * rad(6) * a)
        wi, wo = ob("HindWing" + s + "_Inner"), ob("HindWing" + s + "_Outer")
        w = w_open + w_over
        key(wi, "rotation_euler", 2, f, sx * lerp(rad(90), OPEN["wi_z"], w))
        key(wi, "rotation_euler", 1, f, -sx * (rad(16) * w) + (-sx * 0.16 * beat))
        key(wi, "scale", 1, f, lerp(0.4, 1.0, smooth(w)))
        key(wo, "rotation_euler", 2, f, sx * lerp(rad(172), 0.0, w) + (sx * 0.0))
        key(wo, "rotation_euler", 1, f, -sx * 0.22 * beat)
    key(ob("Abdomen"), "rotation_euler", 0, f, OPEN["ab"] * w_open + 0.05 * beat)
    crouch = -0.14 * math.sin(math.pi * max(0.0, min(1.0, (f - 54) / 10.0)))         # squats before the cases lift
    hover = 0.16 * smooth((f - 70) / 8.0) * (1 - smooth((f - 108) / 12.0)) + 0.07 * beat
    key(ob("Root"), "location", 2, f, crouch + hover)
    key(ob("Root"), "rotation_euler", 0, f, -0.05 * (smooth((f - 64) / 8.0) - smooth((f - 108) / 12.0)))
    key(ob("Head"), "rotation_euler", 0, f, 0.14 * (smooth((f - 62) / 8.0) - smooth((f - 110) / 10.0)))   # head rears up a little
    key(ob("Head"), "rotation_euler", 2, f, 0.0)

scn.frame_start, scn.frame_end, scn.render.fps = 1, 132, 24
for fr, nm in ((1, "IDLE start"), (48, "IDLE end"), (60, "WINGSPREAD start"), (132, "WINGSPREAD end")):
    m = scn.timeline_markers.new(nm, frame=fr)
scn.frame_set(1)

# ------------------------------------------------------------------ renders
target = V((0, 0.8, 3.6))
cam.data.lens = 46
cam.location = target + V((-9.0, -21.0, 6.0))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scn.render.resolution_x, scn.render.resolution_y = 720, 640
if globals().get("FINAL_STILLS"):
    for fr in (1, 62, 68, 76, 84, 112, 120):
        scn.frame_set(fr)
        scn.render.filepath = os.path.join(REPO, "Assets", "Blender", "Boss1Rework", f"Boss1_final_f{fr:03d}.png")
        bpy.ops.render.render(write_still=True)
d = globals().get("FINAL_FRAMES_DIR")
if d:
    os.makedirs(d, exist_ok=True)
    scn.render.filepath = os.path.join(d, "f_")
    bpy.ops.render.render(animation=True)
print("final beetle rig + idle + wing spread keyed")
