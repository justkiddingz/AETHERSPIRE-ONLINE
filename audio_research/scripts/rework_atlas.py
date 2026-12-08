"""Pack output/rework_v2/<Weapon>/*.wav into ONE file per weapon (7 uploads instead of 78); the game plays a PlaybackRegion of it.
-> ../Assets/Audio/Rework/<Weapon>_Rework.wav + regions.json {key: [weapon, start_s, length_s]}"""
import json
import os

import numpy as np

from dsp import OUTPUT, SR, load, n_of, save

SRC = os.path.join(OUTPUT, "rework_v2")   # run rework_sounds_v2.py then rework_listen_v2.py first
DST = os.path.normpath(os.path.join(SRC, "..", "..", "..", "Assets", "Audio", "Rework"))
GAP = 0.5
os.makedirs(DST, exist_ok=True)
WEAPONS = ("SwordShield", "Spear", "Daggers", "Bow", "Greatsword", "Staff", "Grimoire")
items = [{"weapon": w, "key": f[:-4]} for w in WEAPONS for f in sorted(os.listdir(os.path.join(SRC, w))) if f.endswith(".wav")]
regions = {}
for weapon in dict.fromkeys(i["weapon"] for i in items):
    parts, at = [np.zeros(n_of(0.1))], 0.1
    for it in (i for i in items if i["weapon"] == weapon):
        x = load(os.path.join(SRC, weapon, it["key"] + ".wav"))
        regions[it["key"]] = [weapon, round(at, 4), round(len(x) / SR, 4)]
        parts += [x, np.zeros(n_of(GAP))]
        at += len(x) / SR + n_of(GAP) / SR
    save(os.path.join(DST, weapon + "_Rework.wav"), np.concatenate(parts))
    print(weapon, round(at, 1), "s")
json.dump(regions, open(os.path.join(DST, "regions.json"), "w", encoding="utf-8"), indent=1)
print(len(regions), "regions")
