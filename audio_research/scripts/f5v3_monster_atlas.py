"""Pack output/f5_monsters_v3/<Monster>/*.wav into ONE file; the game plays a PlaybackRegion of it.
-> ../Assets/Audio/Monsters/F5v3_Monsters.wav + regions_f5v3.json {key: [start_s, length_s]}   (run f4_monster_sounds_v1.py first)"""
import json
import os

import numpy as np

from dsp import OUTPUT, SR, load, n_of, save

SRC = os.path.join(OUTPUT, "f5_monsters_v3")
DST = os.path.normpath(os.path.join(SRC, "..", "..", "..", "Assets", "Audio", "Monsters"))
os.makedirs(DST, exist_ok=True)
regions, parts, at = {}, [np.zeros(n_of(0.1))], 0.1
for monster in sorted(d for d in os.listdir(SRC) if os.path.isdir(os.path.join(SRC, d))):
    for f in sorted(os.listdir(os.path.join(SRC, monster))):
        if f.endswith(".wav"):
            x = load(os.path.join(SRC, monster, f))
            regions["F5" + f[2:-4]] = [round(at, 4), round(len(x) / SR, 4)]
            parts += [x, np.zeros(n_of(0.5))]
            at += len(x) / SR + 0.5
save(os.path.join(DST, "F5v3_Monsters.wav"), np.concatenate(parts))
json.dump(regions, open(os.path.join(DST, "regions_f5v3.json"), "w", encoding="utf-8"), indent=1)
print(len(regions), "regions", round(at, 1), "s")
for k, v in regions.items():
    print(k, v)
