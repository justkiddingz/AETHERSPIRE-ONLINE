"""MOLTEN TWIST sound v4. History: v2 wood-creak+rub = 'strange'; v3 lava bubbles = 'soap' (user 2026-12-06). A blade TWISTED inside a target is
tight stick-slip FRICTION: thick dull grinding / squeezing (rough pulsing band noise, pitch following the turn), a low pressure groan under it,
no bubbles, no creak, no metal ring. Lava only as a faint ember crackle. Timeline as before (impact 0.30, twists 0.46/0.62/0.78/0.94, out 1.06).
    .venv/Scripts/python.exe scripts/greatsword_molten_twist_v4.py
    .venv/Scripts/python.exe scripts/preview.py output/greatsword_molten_v6 --open
"""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "greatsword_skill_sounds_v2.py"), encoding="utf-8").read()
src = src[:src.index("# ---------------------------------------------------------------- POWER SLASH")]
exec(src)
from dsp import moving_bp
OUT = os.path.join(OUTPUT, "greatsword_molten_v6")
os.makedirs(OUT, exist_ok=True)
RECIPES.clear()


def twist_grind(seed, up, dur=0.15, rough=50, hi=1500):
    """blade turning in a wound: stick-slip friction. rough = stick-slip rate (Hz). up = the pitch rises (else falls)."""
    n = n_of(dur)
    t = t_axis(dur)
    r = rng(seed)
    f0, f1 = (420, hi) if up else (hi, 420)
    x = moving_bp(r.standard_normal(n), np.linspace(f0, f1, n), 2.2)
    ph = r.uniform(0, 6.28)
    gate = 0.45 + 0.55 * np.clip(np.sin(2 * np.pi * rough * t + ph + 2.5 * np.sin(2 * np.pi * 9 * t)), -0.3, 1) ** 2
    env = env_ar(n, dur * 0.35, dur * 0.65, 1.3)
    sq = lp(r.standard_normal(n), 220) * env_ar(n, dur * 0.3, dur * 0.7, 1.5)      # pressure groan under it
    return F.nrm(F.nrm(x * gate * env) + 0.55 * F.nrm(sq))


def twist_round(seed, dur=0.3, rough=50, hi=1500):
    """ONE wrist-twist round (turn out and back) = one continuous stick-slip grind, pitch up then down."""
    n = n_of(dur)
    t = t_axis(dur)
    r = rng(seed)
    half = n // 2
    cf = np.concatenate([np.linspace(420, hi, half), np.linspace(hi, 420, n - half)])
    x = moving_bp(r.standard_normal(n), cf, 2.2)
    gate = 0.45 + 0.55 * np.clip(np.sin(2 * np.pi * rough * t + r.uniform(0, 6.28) + 2.5 * np.sin(2 * np.pi * 9 * t)), -0.3, 1) ** 2
    env = env_ar(n, dur * 0.3, dur * 0.7, 1.3)
    sq = lp(r.standard_normal(n), 220) * env_ar(n, dur * 0.3, dur * 0.7, 1.5)
    return F.nrm(F.nrm(x * gate * env) + 0.55 * F.nrm(sq))


def molten(tag, s, deep):
    ev = [(F.swish(0.14, 200, 900, s + 1, peak=0.5, width=0.3), 0.0, 0.22),
          (big_cut(s + 2, 0.2, 180, 1900, 0.88), pk(0.2, 0.88, 0.30), 0.8),
          (blade_body(s + 3, 1.2), 0.30, 0.85), (F.dark_whoomp(s + 4, 0.4), 0.30, 0.3),
          (ember(s + 5, 0.4), 0.32, 0.12)]
    for i, at in enumerate((0.45, 0.77)):      # TWO beats only (user 2026-12-06): one per twist round
        ev.append((twist_round(s + 10 + i, 0.3, 48 + 6 * i, 1500 if not deep else 1100), at, 0.22))
        if deep:
            ev.append((lp(F.stab(s + 20 + i, 0.08), 900), at, 0.08))
    ev.append((ember(s + 30, 0.7), 0.5, 0.04))
    ev.append((F.nrm(lp(F.slice_tex(s + 41, 0.1), 3500)) * 0.5, 1.07, 0.12))
    ev.append((F.swish(0.2, 200, 800, s + 42, peak=0.4, width=0.3), 1.05, 0.08))
    render("MT6_" + tag, ev, 1.55,
           "cut, dull stab, then four stick-slip friction grinds with a pressure groan as the blade twists" + (" (deeper, lower)" if deep else ""),
           ["0.30 impact", "0.44-0.94 twists", "1.07 pull out"], 0.14, 0.08)


molten("A_Friction", 700, False)
molten("B_FrictionDeep", 800, True)
import json
with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
