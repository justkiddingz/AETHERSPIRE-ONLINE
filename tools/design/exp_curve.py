"""
EXP curve (user 2026-12-03): Floor 1 takes ~2 h of play, every next floor takes x2 (FLOOR_MULT) the time of the one before.
Time per level grows smoothly (x FLOOR_MULT per 15 levels, never a jump at a floor edge); the first levels are quicker
(ONBOARD) so a new player levels up fast at the start. The level-up time is turned into EXP needed with the same kill model
as tools/design/level_chart_excalidraw.py: Floor 1 monster EXP/HP from Config.Monsters, EXP ~ 11.6 x level above Lv 15,
SwordShield basic attack +30% for skills, +8% damage per level, +8 s per kill to find / walk / respawn.
Output: the Luau table for Config.ExpTable (EXP needed for level L -> L+1, L = 1..99) + a summary per floor.
Run:  python tools/design/exp_curve.py            (prints)   |   --json  writes tools/design/exp_curve.json
"""
import json, os, sys

FLOOR1_HOURS = 2.0
FLOOR_MULT = 2.0          # each floor takes this many times longer than the one before (x1.7 = gentler end game)
LEVELS_PER_FLOOR = 15
ONBOARD = {1: 0.25, 2: 0.4, 3: 0.55, 4: 0.7, 5: 0.85}   # first levels quicker (share of the smooth curve)
FLOORS = [(1, 15), (16, 30), (31, 45), (46, 60), (61, 75), (76, 90), (91, 99)]   # levels gained on each floor

MONS = {"Hornhare": (1, 15, 8, 40, 12), "PuffSlime": (1, 12, 7, 32, 10), "Sproutling": (5, 45, 10, 70, 14),
        "Bear": (5, 60, 10, 100, 15), "Capshroom": (9, 80, 12, 80, 14), "Rotboar": (9, 95, 12, 150, 20),
        "Mossguard": (13, 150, 15, 260, 30), "Thornwolf": (13, 130, 14, 170, 20)}
OVERHEAD = 8.0


def exp_at(L):
    v = [e + p * (L - b) for b, e, p, h, hp in MONS.values() if b <= L <= b + 3]
    return sum(v) / len(v) if v else 11.6 * L


def hp_at(L):
    v = [h + hp * (L - b) for b, e, p, h, hp in MONS.values() if b <= L <= b + 3]
    return sum(v) / len(v) if v else 18 * L + 20


def kill_time(L):
    return hp_at(L) / (11 / 0.8 * (1 + 0.08 * (L - 1)) * 1.3) + OVERHEAD


def nice(n):
    """round to 2-3 significant digits so the numbers read well in the HUD / sheet"""
    if n < 100:
        return int(round(n))
    step = 10 ** (len(str(int(n))) - 3) if n >= 1000 else 5
    return int(round(n / step) * step)


g = FLOOR_MULT ** (1 / LEVELS_PER_FLOOR)
shape = {L: g ** (L - 1) * ONBOARD.get(L, 1.0) for L in range(1, 100)}
t1 = FLOOR1_HOURS * 3600 / sum(shape[L] for L in range(1, 16))
TIME = {L: t1 * shape[L] for L in range(1, 100)}                       # seconds to gain level L -> L+1
NEED = {L: nice(TIME[L] / kill_time(L) * exp_at(L)) for L in range(1, 100)}


def summary():
    rows, cum = [], 0
    for i, (a, b) in enumerate(FLOORS, 1):
        t = sum(TIME[L] for L in range(a, b + 1))
        cum += t
        rows.append((i, a, b, t / 3600, t / 60 / (b - a + 1), cum / 3600, sum(NEED[L] / exp_at(L) for L in range(a, b + 1))))
    return rows


if __name__ == "__main__":
    print("-- Config.ExpTable (FLOOR1_HOURS=%s, FLOOR_MULT=%s)" % (FLOOR1_HOURS, FLOOR_MULT))
    print("Config.ExpTable = {")
    for i in range(1, 100, 10):
        print("\t" + ", ".join(str(NEED[L]) for L in range(i, min(i + 10, 100))) + ",")
    print("}")
    for L in (1, 2, 5, 10, 15, 16, 30, 50, 75, 90, 99):
        print(f"Lv{L}: need {NEED[L]:,}  kills {NEED[L] / exp_at(L):.0f}  time {TIME[L] / 60:.1f} min")
    for f, a, b, h, per, cum, kills in summary():
        print(f"Floor {f} Lv{a}-{b}: {h:.1f} h  ({per:.0f} min/level, {kills:,.0f} kills)  total {cum:.1f} h")
    if "--json" in sys.argv:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exp_curve.json")
        json.dump({"FLOOR1_HOURS": FLOOR1_HOURS, "FLOOR_MULT": FLOOR_MULT, "need": NEED,
                   "minutes": {L: round(TIME[L] / 60, 1) for L in NEED}}, open(out, "w"), indent=1)
        print("wrote", out)
