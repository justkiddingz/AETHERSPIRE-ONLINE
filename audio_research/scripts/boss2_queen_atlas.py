"""Pack output/boss2_queen/*.wav into ONE file (Assets/Audio/Monsters/Boss2_Queen.wav) + regions_boss2.json {key: [start, length]}."""
import json
import os

import numpy as np

from dsp import OUTPUT, SR, load, n_of, save, stats

SRC = os.path.join(OUTPUT, "boss2_queen")
DST = os.path.normpath(os.path.join(SRC, "..", "..", "..", "Assets", "Audio", "Monsters"))
os.makedirs(DST, exist_ok=True)
regions, parts, at = {}, [np.zeros(n_of(0.1))], 0.1
for f in sorted(os.listdir(SRC)):
    if f.endswith(".wav"):
        x = load(os.path.join(SRC, f))
        regions[f[:-4]] = [round(at, 4), round(len(x) / SR, 4)]
        print(f, "peak", round(float(np.max(np.abs(x))), 3), "rms", round(float(np.sqrt(np.mean(x ** 2))), 3), "len", round(len(x) / SR, 2))
        parts += [x, np.zeros(n_of(0.5))]
        at += len(x) / SR + 0.5
save(os.path.join(DST, "Boss2_Queen.wav"), np.concatenate(parts))
json.dump(regions, open(os.path.join(DST, "regions_boss2.json"), "w", encoding="utf-8"), indent=1)
print(json.dumps(regions))
