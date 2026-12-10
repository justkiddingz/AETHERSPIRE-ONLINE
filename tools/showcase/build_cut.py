"""Build a 15 s showcase cut from raw shot mp4s. usage: python build_cut.py <raw_dir> <out.mp4>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import clip_tools as C

raw, out = sys.argv[1], sys.argv[2]
# (file, seconds kept, skip)
PLAN = [("A_village.mp4", 4.7, 0.15), ("B_floor1.mp4", 3.7, 0.15), ("C_slime.mp4", 2.2, 0.15), ("D_bear.mp4", 2.2, 0.15), ("E_boss.mp4", 3.5, 0.15)]
XF = 9
shots = [C.read_clip(os.path.join(raw, f), skip=s, length=l) for f, l, s in PLAN]
cut = shots[0]
for s in shots[1:]:
    cut = C.crossfade(cut, s, XF)
total = len(cut)
cut = C.title_overlay(cut, start=total - 66, text="AETHERSPIRE ONLINE", sub="A Fantasy MMORPG")
C.write(cut, out)
print(out, total, "frames", round(total / 30, 2), "s")
