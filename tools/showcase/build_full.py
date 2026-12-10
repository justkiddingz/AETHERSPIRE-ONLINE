"""Full night tour: village fountain -> per floor (terrain sweep + 2 monsters) -> Aurelion gate + title. Dip-to-black fades, floor music."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import clip_tools as C
raw = "Assets/Showcase/raw_monsters"
FFMPEG = os.path.abspath("audio_research/.venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe")
MON = 2.0
SCENIC = {1: (0.6, 2.2), 2: (0.6, 2.3), 3: (0.6, 3.0), 4: (0.6, 3.2), 5: (0.6, 3.0), 6: (0.6, 2.8), 7: (0.6, 3.0)}
MONFILES = {1: "F1.mp4", 2: "F2.mp4", 3: "F3b.mp4", 4: "F4b.mp4", 5: "F5.mp4", 6: "F6.mp4", 7: "F7.mp4"}
parts, starts = [], {}
t = 0.0
def add(frames, label=None):
    global t
    if label: starts[label] = t
    parts.append(frames); t += len(frames) / 30 - 0  # fades happen in place, no overlap
add(C.read_clip(f"{raw}/V_fountain.mp4", skip=0.4, length=4.2), "V")
for f in range(1, 8):
    s, l = SCENIC[f]
    add(C.read_clip(f"{raw}/S{f}.mp4", skip=s, length=l), f"F{f}")
    add(C.read_clip(f"{raw}/{MONFILES[f]}", skip=0.5, length=MON))
    add(C.read_clip(f"{raw}/{MONFILES[f]}", skip=4.0, length=MON))
add(C.read_clip(f"{raw}/T_town.mp4", skip=0.5, length=5.6), "T")
cut = parts[0]
for p in parts[1:]:
    cut = C.fade_join(cut, p, 9)
total = len(cut); dur = total / 30
cut = C.title_overlay(cut, start=total - 75, text="AETHERSPIRE ONLINE", sub="A Fantasy MMORPG")
C.write(cut, "Assets/Showcase/_tmp_full_silent.mp4")
print("frames", total, "dur", round(dur, 2), {k: round(v, 1) for k, v in starts.items()})
# music: (file, start, length)
B = "Assets/Audio/BGM"
tr = [(f"{B}/floor_0_dawnhollow.wav", 0, 6.0), (f"{B}/floors_v1/floor1.ogg", starts["F1"] - 1, starts["F3"] - starts["F1"] + 2),
      (f"{B}/floors_v1/floor3.ogg", starts["F3"] - 1, starts["F5"] - starts["F3"] + 2), (f"{B}/floors_v1/floor5.ogg", starts["F5"] - 1, starts["F7"] - starts["F5"] + 2),
      (f"{B}/floors_v1/floor7.ogg", starts["F7"] - 1, starts["T"] - starts["F7"] + 3), (f"{B}/capital_aurelion.ogg", starts["T"] - 1.5, dur - starts["T"] + 1.5)]
inp = ["-i", "Assets/Showcase/_tmp_full_silent.mp4"]; fl = []
for i, (f, st, ln) in enumerate(tr, 1):
    inp += ["-i", f]
    ms = int(st * 1000)
    fl.append(f"[{i}:a]atrim=0:{ln:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=1.2,afade=t=out:st={max(0, ln - 1.5):.2f}:d=1.5,adelay={ms}|{ms}[a{i}]")
fl.append("".join(f"[a{i}]" for i in range(1, len(tr) + 1)) + f"amix=inputs={len(tr)}:normalize=0,atrim=0:{dur:.2f},afade=t=out:st={dur - 1.2:.2f}:d=1.2[a]")
out = "Assets/Showcase/aetherspire_tour_night_v2.mp4"
subprocess.run([FFMPEG, "-y", "-loglevel", "error"] + inp + ["-filter_complex", ";".join(fl), "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
os.remove("Assets/Showcase/_tmp_full_silent.mp4")
print(out)
