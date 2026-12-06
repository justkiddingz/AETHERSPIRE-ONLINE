"""MOLTEN TWIST (Greatsword, id SearingUppercut) sound v3 - user 2026-12-06 said the v2 sound felt strange (wood-creak + hand-rub twists).
New twists = lava: low bubbling 'blup' + soft pitched-down grit grind, NO creak / rub. Same timeline: cut peak + stab impact 0.30, twists 0.46/0.62/0.78/0.94, pull out 1.06-1.26, end 1.5.
    .venv/Scripts/python.exe scripts/greatsword_molten_twist_v3.py
    .venv/Scripts/python.exe scripts/preview.py output/greatsword_molten_v3 --open
"""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "greatsword_skill_sounds_v2.py"), encoding="utf-8").read()
src = src[:src.index("# ---------------------------------------------------------------- POWER SLASH")]
exec(src)
OUT = os.path.join(OUTPUT, "greatsword_molten_v3")
os.makedirs(OUT, exist_ok=True)
RECIPES.clear()


def lava_blup(seed, semis=-8, dur=0.16):
    """one thick lava bubble: low bubble pop, soft."""
    b = F.bubble_pops(seed, dur + 0.05, semis, (0.8, 1.0))
    return F.nrm(lp(fit(b, dur), 1800) * env_ar(int(dur * SR), 0.008, dur - 0.008, 2.0))


def grit(seed, dur=0.15, semis=-10):
    g = fit(resample_pitch(F.S("sand_pour")[n_of(0.2):n_of(0.7)], semis), dur)
    return F.nrm(lp(g, 1300) * env_ar(len(g), 0.015, dur - 0.015, 1.6))


def molten(tag, s, variant):
    ev = [(F.swish(0.14, 200, 900, s + 1, peak=0.5, width=0.3), 0.0, 0.22),
          (big_cut(s + 2, 0.2, 180, 1900, 0.88), pk(0.2, 0.88, 0.30), 0.8),
          (blade_body(s + 3, 1.2), 0.30, 0.85), (F.dark_whoomp(s + 4, 0.4), 0.30, 0.3),
          (ember(s + 5, 0.5), 0.32, 0.28)]
    for i, at in enumerate((0.46, 0.62, 0.78, 0.94)):
        semi = -9 + (2 if i % 2 else 0)
        ev.append((lava_blup(s + 10 + i, semi), at, 0.7))
        if variant == "A":
            ev.append((grit(s + 20 + i, 0.14, -10 + (1 if i % 2 else 0)), at - 0.03, 0.4))
        ev.append((ember(s + 30 + i, 0.22), at + 0.03, 0.16))
    ev.append((lava_hiss(s + 40, 0.9), 0.4, 0.3))
    ev.append((F.slice_tex(s + 41, 0.07) * 0.5, 1.08, 0.4))
    ev.append((F.swish(0.2, 200, 800, s + 42, peak=0.4, width=0.3), 1.05, 0.2))
    render("MT_" + tag, ev, 1.55,
           "diagonal heavy cut, dull stab, then four lava 'blup' bubbles as the blade twists" + (" with a soft grit grind under each" if variant == "A" else " (bubbles only, cleaner)"),
           ["0.30 impact", "0.46/0.62/0.78/0.94 twists", "1.06 pull out"], 0.16, 0.1)


molten("A_BubblesGrit", 500, "A")
molten("B_BubblesOnly", 600, "B")
import json
with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
