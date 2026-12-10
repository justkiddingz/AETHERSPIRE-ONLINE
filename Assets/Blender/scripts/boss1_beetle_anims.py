"""
Aetherspire Online - Floor 1 boss ANCIENT MOSSBACK BEETLE: ALL animation clips on the one separate-parts rig (user 2026-12-11: "do every animation").
Clips (24 fps, all keyed every frame on the same objects D2_*; deltas on top of the closed rest pose):
  Idle        1 -  49  loop   folded wings, breathing, head look, front-right leg taps
  Walk       62 -  86  loop   tripod gait (3 legs at a time), body bob, head + abdomen sway
  Attack    100 - 126         ANTLER SWIPE: basic hit, head rears and the antlers sweep across, front legs stomp          impact 111
  SporeGust 140 - 200         cone 90 deg: leans back, cases up, wings out, 3 big flaps, abdomen pumps spores               impacts 161, 171, 181
  AntlerSlam214 - 270         circle burst r20: rears up on hind legs, front legs high, slams antlers + legs into the ground impact 236
  Charge    284 - 348         lines: paws, lowers the horns, cases half open, charges forward ~6 m, skids, shuffles back     hit 296-314
  BloomStorm362 - 474         arena wipe: crouch, takes off, wings full open and beating fast, hovers 3 m, dives and slams   rain 392-438, impact 448
  Death     488 - 560         flinch, legs buckle, wings flare, rolls onto its back, legs curl up, settles (holds the last pose)
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss1_beetle_anims.py", encoding="utf-8").read(), {})
Writes Assets/Blender/Boss1Rework/beetle_clips.json (clip table for the later game export). Renders are done by the caller (see the chat log).
"""
import bpy, math, os, json
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss1_beetle_final.py"), encoding="utf-8").read(), _ns)
TAU, rad = math.tau, math.radians
scn = bpy.data.scenes["Boss1BeetleFinal"]
bpy.context.window.scene = scn
PRE = "D2_"
LEGS = [(k, s) for s in "LR" for k in "FMR"]


def sm(t, a, b):
    x = max(0.0, min(1.0, (t - a) / float(b - a)))
    return x * x * (3 - 2 * x)


def add(d, k, v):
    d[k] = d.get(k, 0.0) + v


def wings(d, e=0.0, w=0.0, beat=0.0, ab=0.0):
    """cases up (e 0..1), thin wings out (w 0..1), wing-beat (-1..1), extra abdomen lift"""
    for sx, s in ((-1, "L"), (1, "R")):
        add(d, ("Elytra" + s, "rotation_euler", 0), rad(14) * e)
        add(d, ("Elytra" + s, "rotation_euler", 1), sx * rad(46) * e)
        add(d, ("Elytra" + s, "rotation_euler", 2), -sx * rad(6) * e)
        add(d, ("HindWing" + s + "_Inner", "rotation_euler", 2), sx * rad(-50) * w)
        add(d, ("HindWing" + s + "_Inner", "rotation_euler", 1), -sx * (rad(16) * w + 0.16 * beat))
        add(d, ("HindWing" + s + "_Inner", "scale", 1), 0.6 * sm(w, 0.0, 1.0))
        add(d, ("HindWing" + s + "_Outer", "rotation_euler", 2), -sx * rad(172) * w)
        add(d, ("HindWing" + s + "_Outer", "rotation_euler", 1), -sx * 0.22 * beat)
    add(d, ("Abdomen", "rotation_euler", 0), rad(18) * w + 0.05 * beat + ab)


def gait(d, phase, k=1.0, swing=0.30, lift=0.5, bob=0.07):
    for kk in "FMR":
        for sx, s in ((-1, "L"), (1, "R")):
            grp_a = (kk != "M") == (s == "L")
            p = phase + (0.0 if grp_a else math.pi)
            L = max(0.0, -math.cos(p))
            add(d, (f"Leg{kk}{s}_Up", "rotation_euler", 2), sx * swing * math.sin(p) * k)
            add(d, (f"Leg{kk}{s}_Up", "rotation_euler", 1), -sx * 0.3 * L * k)
            add(d, (f"Leg{kk}{s}_Low", "rotation_euler", 1), -sx * lift * L * k)
    add(d, ("Root", "location", 2), bob * math.sin(2 * phase) * k)
    add(d, ("Root", "rotation_euler", 2), 0.03 * math.sin(phase) * k)
    add(d, ("Abdomen", "rotation_euler", 2), 0.06 * math.sin(phase) * k)
    add(d, ("Head", "rotation_euler", 2), 0.06 * math.sin(phase + 1.0) * k)


def front_legs(d, up=0.0, fwd=0.0, low=0.0, hit=0.0):
    for sx, s in ((-1, "L"), (1, "R")):
        add(d, (f"LegF{s}_Up", "rotation_euler", 1), -sx * up + sx * 0.25 * hit)
        add(d, (f"LegF{s}_Up", "rotation_euler", 2), -sx * fwd)
        add(d, (f"LegF{s}_Low", "rotation_euler", 1), -sx * low)


# ------------------------------------------------------------------ clips: f(t) -> {channel: delta}
def c_idle(t):
    ph, d = t / 48.0, {}
    add(d, ("Root", "location", 2), 0.07 * math.sin(TAU * ph))
    add(d, ("Root", "rotation_euler", 0), 0.012 * math.sin(TAU * ph + 0.8))
    add(d, ("Abdomen", "rotation_euler", 0), 0.04 * math.sin(TAU * ph - 0.6))
    add(d, ("Head", "rotation_euler", 2), 0.11 * math.sin(TAU * ph))
    add(d, ("Head", "rotation_euler", 0), 0.035 * math.sin(2 * TAU * ph))
    for sx, s in ((-1, "L"), (1, "R")):
        add(d, ("Elytra" + s, "rotation_euler", 1), sx * 0.03 * (0.5 + 0.5 * math.sin(TAU * ph - 0.6)))
        for k, kk in enumerate("FMR"):
            add(d, (f"Leg{kk}{s}_Up", "rotation_euler", 1), sx * 0.025 * math.sin(TAU * ph + k * 1.3))
            tap = max(0.0, math.sin(TAU * ph * 2 - 0.4)) ** 2 * 0.22 if (kk == "F" and s == "R") else 0.0
            add(d, (f"Leg{kk}{s}_Low", "rotation_euler", 1), sx * (tap - 0.02 * math.sin(TAU * ph + k)))
    return d


def c_walk(t):
    d = {}
    gait(d, TAU * t / 24.0)
    return d


def c_run(t):
    d = {}
    gait(d, TAU * t / 12.0, k=1.0, swing=0.42, lift=0.65, bob=0.1)
    add(d, ("Root", "rotation_euler", 0), 0.05)
    add(d, ("Head", "rotation_euler", 0), 0.12)
    return d


def c_attack(t):
    d = {}
    wind = sm(t, 0, 8) * (1 - sm(t, 8, 11))
    hit = sm(t, 8, 11) * (1 - sm(t, 13, 26))
    add(d, ("Head", "rotation_euler", 2), 0.5 * wind - 0.62 * hit)
    add(d, ("Head", "rotation_euler", 0), -0.3 * wind + 0.4 * hit)
    add(d, ("Root", "rotation_euler", 0), -0.08 * wind + 0.07 * hit)
    add(d, ("Root", "location", 2), 0.1 * wind - 0.12 * hit)
    front_legs(d, up=0.6 * wind, fwd=0.25 * wind, low=0.3 * wind, hit=hit)
    return d


def c_gust(t):
    d = {}
    lean = sm(t, 0, 10) * (1 - sm(t, 46, 58))
    e = sm(t, 4, 14) * (1 - sm(t, 46, 56))
    w = sm(t, 8, 18) * (1 - sm(t, 44, 54))
    win = sm(t, 18, 22) * (1 - sm(t, 42, 46))
    beat = math.sin((t - 18) / 10.0 * TAU) * win
    wings(d, e, w, beat, ab=0.12 * math.sin((t - 18) / 10.0 * TAU + 1.2) * win)
    add(d, ("Root", "rotation_euler", 0), -0.14 * lean)
    add(d, ("Head", "rotation_euler", 0), -0.15 * lean)
    add(d, ("Root", "location", 2), 0.1 * beat + 0.12 * lean)
    front_legs(d, up=0.25 * lean, low=0.25 * lean)
    return d


def c_slam(t):
    d = {}
    rear = sm(t, 0, 14) * (1 - sm(t, 18, 23))
    slam = sm(t, 18, 23) * (1 - sm(t, 40, 56))
    shake = 0.05 * math.sin(t * 1.8) * sm(t, 23, 26) * (1 - sm(t, 36, 44))
    add(d, ("Root", "rotation_euler", 0), -0.5 * rear + 0.1 * slam)
    add(d, ("Root", "location", 2), 0.2 * rear - 0.22 * slam + shake)
    add(d, ("Head", "rotation_euler", 0), -0.35 * rear + 0.6 * slam)
    front_legs(d, up=0.9 * rear, fwd=0.5 * rear, low=0.5 * rear, hit=slam)
    wings(d, e=0.25 * rear * (1 - sm(t, 20, 24)))
    return d


def c_charge(t):
    d = {}
    ant = sm(t, 0, 12) * (1 - sm(t, 12, 14))
    run = sm(t, 12, 14) * (1 - sm(t, 30, 36))
    skid = sm(t, 30, 33) * (1 - sm(t, 36, 46))
    ypos = -6.0 * sm(t, 12, 30) - 1.2 * sm(t, 30, 38) + 7.2 * sm(t, 42, 64)
    add(d, ("Root", "location", 1), ypos)
    add(d, ("Root", "location", 2), -0.2 * ant + 0.06 * math.sin(t * 1.6) * run)
    add(d, ("Root", "rotation_euler", 0), 0.06 * ant + 0.08 * run - 0.12 * skid)
    add(d, ("Head", "rotation_euler", 0), 0.25 * (sm(t, 4, 12) * (1 - sm(t, 40, 54))))
    gait(d, t * TAU / 8.0, k=run, swing=0.4, lift=0.6, bob=0.06)
    for sx, s in ((-1, "L"), (1, "R")):
        add(d, (f"LegF{s}_Up", "rotation_euler", 1), sx * 0.25 * math.sin(t * 1.3) * ant)
        add(d, (f"LegF{s}_Up", "rotation_euler", 2), -sx * 0.35 * skid)
        add(d, (f"LegM{s}_Up", "rotation_euler", 2), -sx * 0.25 * skid)
    wings(d, e=0.45 * sm(t, 6, 14) * (1 - sm(t, 44, 58)))
    return d


def c_storm(t):
    d = {}
    crouch = sm(t, 0, 12) * (1 - sm(t, 12, 16))
    up = sm(t, 14, 32) * (1 - sm(t, 76, 88))
    land = sm(t, 76, 86) * (1 - sm(t, 86, 94))
    e = sm(t, 10, 22) * (1 - sm(t, 94, 106))
    w = sm(t, 14, 28) * (1 - sm(t, 92, 102))
    win = sm(t, 24, 30) * (1 - sm(t, 78, 84))
    beat = math.sin((t - 24) / 8.0 * TAU) * win
    wings(d, e, w, beat, ab=0.3 * up)
    add(d, ("Root", "location", 2), -0.25 * crouch + 3.2 * up + 0.15 * math.sin(t / 6.0) * up)
    add(d, ("Root", "rotation_euler", 0), -0.12 * up + 0.25 * land)
    add(d, ("Head", "rotation_euler", 0), -0.15 * up + 0.3 * land)
    for sx, s in ((-1, "L"), (1, "R")):
        for kk in "FMR":
            add(d, (f"Leg{kk}{s}_Up", "rotation_euler", 1), -sx * 0.4 * up + sx * 0.3 * crouch)
            add(d, (f"Leg{kk}{s}_Low", "rotation_euler", 1), -sx * 0.7 * up)
    return d


def c_death(t):
    d = {}
    flinch = sm(t, 0, 4) * (1 - sm(t, 4, 12))
    phi = math.pi * sm(t, 26, 50)
    if t > 50:
        phi += 0.09 * math.sin((t - 50) * 0.8) * math.exp(-(t - 50) * 0.18)
    h = 2.0
    add(d, ("Root", "rotation_euler", 1), phi)
    add(d, ("Root", "location", 0), -h * math.sin(phi))
    add(d, ("Root", "location", 2), h * (1 - math.cos(phi)) - 0.4 * sm(t, 6, 24) * (1 - sm(t, 30, 50)))
    add(d, ("Root", "rotation_euler", 0), -0.12 * flinch)
    add(d, ("Head", "rotation_euler", 0), -0.3 * flinch + 0.4 * sm(t, 30, 56))
    curl = sm(t, 44, 64)
    for k, kk in enumerate("FMR"):
        for sx, s in ((-1, "L"), (1, "R")):
            add(d, (f"Leg{kk}{s}_Up", "rotation_euler", 1), sx * 0.25 * sm(t, 8 + k * 3, 20 + k * 3) * (1 - curl) - sx * 0.5 * curl)
            add(d, (f"Leg{kk}{s}_Low", "rotation_euler", 1), -sx * 1.2 * curl + sx * 0.2 * sm(t, 10 + k * 3, 22 + k * 3) * (1 - curl))
    e = 0.55 * sm(t, 10, 24) * (1 - 0.5 * sm(t, 40, 60))
    w = 0.5 * sm(t, 12, 26) * (1 - 0.7 * sm(t, 44, 60))
    beat = 0.5 * math.sin(t * 0.9) * sm(t, 12, 26) * (1 - sm(t, 36, 48))
    wings(d, e, w, beat, ab=-0.1 * sm(t, 40, 60))
    return d


CLIPS = [("Idle", 1, 48, c_idle, True, []), ("Walk", 62, 24, c_walk, True, []), ("Attack", 100, 26, c_attack, False, [111]),
         ("SporeGust", 140, 60, c_gust, False, [161, 171, 181]), ("AntlerSlam", 214, 56, c_slam, False, [236]),
         ("Charge", 284, 64, c_charge, False, [296, 314]), ("BloomStorm", 362, 112, c_storm, False, [392, 438, 448]),
         ("Death", 488, 72, c_death, False, []), ("Run", 580, 24, c_run, True, [])]

# ------------------------------------------------------------------ key everything
CH = []
for n in ("Root",):
    CH += [(n, "location", i) for i in range(3)] + [(n, "rotation_euler", i) for i in range(3)]
CH += [("Head", "rotation_euler", i) for i in range(3)] + [("Abdomen", "rotation_euler", i) for i in range(3)]
for s in "LR":
    CH += [("Elytra" + s, "rotation_euler", i) for i in range(3)]
    CH += [("HindWing" + s + "_Inner", "rotation_euler", 1), ("HindWing" + s + "_Inner", "rotation_euler", 2), ("HindWing" + s + "_Inner", "scale", 1)]
    CH += [("HindWing" + s + "_Outer", "rotation_euler", 1), ("HindWing" + s + "_Outer", "rotation_euler", 2)]
    for kk in "FMR":
        CH += [(f"Leg{kk}{s}_Up", "rotation_euler", 1), (f"Leg{kk}{s}_Up", "rotation_euler", 2), (f"Leg{kk}{s}_Low", "rotation_euler", 1)]

for o in bpy.data.objects:
    if o.name.startswith(PRE) and o.animation_data:
        o.animation_data_clear()
# rest values: reset to the closed pose first
for s, sx in (("L", -1), ("R", 1)):
    for n in ("Elytra" + s,):
        bpy.data.objects[PRE + n].rotation_euler = (0, 0, 0)
    wi, wo = bpy.data.objects[PRE + "HindWing" + s + "_Inner"], bpy.data.objects[PRE + "HindWing" + s + "_Outer"]
    wi.rotation_euler = (0, 0, sx * rad(90))
    wi.scale = (1, 0.4, 1)
    wo.rotation_euler = (0, 0, sx * rad(172))
for o in bpy.data.objects:
    if o.name.startswith(PRE) and o.name[len(PRE):] in ("Root", "Head", "Abdomen") or (o.name.startswith(PRE + "Leg")):
        o.rotation_euler = (0, 0, 0)
bpy.data.objects[PRE + "Root"].location = (0, 0, 0)
REST = {}
for (n, prop, idx) in CH:
    REST[(n, prop, idx)] = getattr(bpy.data.objects[PRE + n], prop)[idx]

table = {}
for (name, f0, N, fn, loop, impacts) in CLIPS:
    for t in range(0, N + 1):
        f = f0 + t
        d = fn(t)
        for ch in CH:
            o = bpy.data.objects[PRE + ch[0]]
            v = list(getattr(o, ch[1]))
            v[ch[2]] = REST[ch] + d.get(ch, 0.0)
            setattr(o, ch[1], v)
            o.keyframe_insert(data_path=ch[1], index=ch[2], frame=f)
    table[name] = {"start": f0, "end": f0 + N, "loop": loop, "impacts": impacts, "fps": 24}
    scn.timeline_markers.new(name, frame=f0)
scn.frame_start, scn.frame_end = 1, 604
scn.frame_set(1)
with open(os.path.join(REPO, "Assets", "Blender", "Boss1Rework", "beetle_clips.json"), "w") as fh:
    json.dump(table, fh, indent=1)
print("keyed clips:", {k: (v["start"], v["end"]) for k, v in table.items()})
