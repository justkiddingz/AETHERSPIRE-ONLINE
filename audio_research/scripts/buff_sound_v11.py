"""BUFF SOUND v11 = v9 #4 "เรือง + ฟองลอยขึ้น" (the liked one) with the first-moment KNOCK removed.
User 2026-12-04: "ต้นแบบ v9 ดีแล้ว แต่จังหวะแรกมันจะมีเสียงเหมือนเคาะอะไรสักอย่าง เอาออกได้ปะ".
The knock = the cloth "fwomp" head (cloth swish pitched -10 st, cut at its peak) + the glow starting at full level in 20 ms.
  A NO_KNOCK : fwomp removed, everything else identical to v9 #4
  B SOFT_IN  : fwomp removed + glow / bubbles fade in over 45 ms (no hard edge at all, slightly softer start)
-> output/buff_sound_v11/  (+ v9 #4 copied in as reference)

    .venv/Scripts/python.exe scripts/buff_sound_v11.py
"""
import json
import os
import shutil

import numpy as np

import buff_sound_v10 as v  # reuses the exact v9 #4 layers (glow / bubbles / tail / master); also rebuilds v10, harmless

from dsp import OUTPUT, env_ar, n_of, place, save

OUT = os.path.join(OUTPUT, "buff_sound_v11")
D = v.D
RECIPES = []


def make(key, title, att, note):
    x = np.zeros(n_of(D))
    place(x, v.nrm(v.glow(D, 250, 1.5, 0.14, 350, 2400, 3.5, 40) * env_ar(n_of(D), att, D - att, 2.0)), 0.0, 0.7)
    b = v.bubbles()
    if att > 0.02:
        b = b * np.clip(np.arange(len(b)) / n_of(att), 0, 1)
    place(x, v.nrm(b), 0.05, 0.35)
    x = v.finish(v.fx(v.TAIL, x), D, lpf=4000, shelf=-4)                # v9 master settings
    save(os.path.join(OUT, key + ".wav"), x)
    RECIPES.append({"id": key, "title": title, "approach": note,
                    "sources": ["6 inharmonic partials 250 Hz x1.5 (glow)", "water_bubbles -7 st, speed ramp x1 -> x2.4"],
                    "processing": [f"glow attack {int(att * 1000)} ms", "resonant LP 0.35 -> 2.4 kHz", "chorus", "delay 60 ms",
                                   "room 12 %", "master LPF 4k, shelf -4 dB, RMS -14"]})
    print("wrote", key)


os.makedirs(OUT, exist_ok=True)
shutil.copy(os.path.join(OUTPUT, "buff_sound_v9", "BUFF9_4_bubble_lift.wav"), os.path.join(OUT, "BUFF11_0_ref_v9.wav"))
RECIPES.append({"id": "BUFF11_0_ref_v9", "title": "ต้นแบบ v9 (มีเสียงเคาะตอนต้น)", "approach": "reference", "sources": [], "processing": []})
make("BUFF11_A_no_knock", "เอาเสียงเคาะออก", 0.02, "v9 #4 minus the cloth fwomp head")
make("BUFF11_B_soft_in", "เอาเสียงเคาะออก + เข้านุ่ม", 0.045, "v9 #4 minus fwomp, glow + bubbles fade in over 45 ms")


# user: "ลองเหลือแค่เสียงฟองลอยขึ้นหน่อย" -> bubbles only (no glow)
def bubbles_only(key, title, dense):
    b = v.bubbles()
    if dense:                                    # a second, offset pass of the same source = twice the bubbles, a bit higher
        b2 = v.stretch_pitch(v.resample_pitch(v.S("water_bubbles")[v.n_of(0.35):], -5), np.linspace(1.1, 2.7, v.n_of(0.9)))
        b = v.nrm(b) + 0.8 * v.nrm(v.lp(v.fit(b2, D), 2500) * env_ar(n_of(D), 0.05, 0.35, 1.6))
    x = np.zeros(n_of(D))
    place(x, v.nrm(b), 0.0, 0.8)
    x = v.finish(v.fx(v.TAIL, x), D, lpf=4000, shelf=-4)
    save(os.path.join(OUT, key + ".wav"), x)
    RECIPES.append({"id": key, "title": title, "approach": "bubbles layer alone" + (" x2 (denser)" if dense else ""),
                    "sources": ["water_bubbles -7 st, speed ramp x1 -> x2.4"] + (["water_bubbles (later slice) -5 st, ramp x1.1 -> x2.7"] if dense else []),
                    "processing": ["LP 2.5 kHz", "chorus", "delay 60 ms", "room 12 %", "master LPF 4k, shelf -4 dB, RMS -14"]})
    print("wrote", key)


bubbles_only("BUFF11_C_bubbles_only", "ฟองลอยขึ้นอย่างเดียว", False)
bubbles_only("BUFF11_D_bubbles_dense", "ฟองลอยขึ้นอย่างเดียว (ฟองแน่นขึ้น)", True)
with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
