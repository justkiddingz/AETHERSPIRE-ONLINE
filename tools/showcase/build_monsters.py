"""Monster tour (night): 7 floors x 2 monsters, dip-to-black fades, Aurelion gate ending + title."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import clip_tools as C
raw = "Assets/Showcase/raw_monsters"
SEG = 2.3
# (file, A skip, B skip)
FLOORS = [("F1.mp4", 0.5, 4.0), ("F2.mp4", 0.5, 4.0), ("F3b.mp4", 0.5, 4.0), ("F4b.mp4", 0.5, 4.0), ("F5.mp4", 0.5, 4.0), ("F6.mp4", 0.5, 4.0), ("F7.mp4", 0.5, 4.0)]
segs = []
for f, a, b in FLOORS:
    segs.append(C.read_clip(os.path.join(raw, f), skip=a, length=SEG))
    segs.append(C.read_clip(os.path.join(raw, f), skip=b, length=SEG))
town = C.read_clip(os.path.join(raw, "T_town.mp4"), skip=0.5, length=5.6)
segs.append(town)
cut = segs[0]
for s in segs[1:]:
    cut = C.fade_join(cut, s, 9)
total = len(cut)
cut = C.title_overlay(cut, start=total - 75, text="AETHERSPIRE ONLINE", sub="A Fantasy MMORPG")
C.write(cut, "Assets/Showcase/_tmp_monsters_silent.mp4")
print(total, "frames", round(total / 30, 2), "s")
