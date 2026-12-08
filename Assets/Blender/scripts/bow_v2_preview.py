"""BOW v2 preview: new character moves (bow_moves_v2.py) + the effects of bow_rework_all.py, 3 basics + 11 skills.
Preview only, nothing exported.   exec(open(r"<repo>/Assets/Blender/scripts/bow_v2_preview.py", encoding="utf-8").read())
Set LIMIT = ["BowPin", ...] before exec to build only those (quick check).
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
S = open(os.path.join(_SCR, "bow_rework_all.py"), encoding="utf-8").read()


def sub(a, b):
    global S
    assert S.count(a) == 1, "preview patch not found once: " + a[:60]
    S = S.replace(a, b)


BASIC_NAMES = ["BowShot1", "BowShot2", "BowShot3"]
MY_MOTION = {
    "BowShot1": [(0.0, 0, 0, 0), (0.12, 0, 0, 0), (0.22, 1.4, 0, 0), (0.40, 1.4, 0, 0), (0.62, 0, 0, 0), (9.0, 0, 0, 0)],
    "BowShot2": [(0.0, 0, 0, 0), (9.0, 0, 0, 0)],
    "BowShot3": [(0.0, 0, 0, 0), (0.50, 0, 0, 0), (0.68, -2.0, 0, 0), (0.98, -2.0, 0, 0), (9.0, -2.0, 0, 0)],
    "BowSerrated": [(0.0, 0, 0, 0), (0.52, 0, 0, 0), (0.66, -2.2, 1.8, 0), (0.84, -4.2, 0, 0), (9.0, -4.2, 0, 0)],
    "BowRain": [(0.0, 0, 0, 0), (0.14, 0, 0, 0), (0.46, 0, 6.0, 0), (0.58, 0, 6.2, 0), (0.84, 0, 0, 0), (9.0, 0, 0, 0)],
    "BowShock": [(0.0, 0, 0, 0), (0.14, 0, 0, 0), (0.44, 1.0, 6.2, 0), (0.54, 1.0, 6.2, 0), (0.84, -0.6, 0, 0), (9.0, -0.6, 0, 0)],
    "BowFlipShot": [(0.0, 0, 0, 0), (0.04, 0, 0, 0), (0.24, 13, 0, 0), (0.27, 13, 0, 0), (0.44, 10, 4.8, 0), (0.50, 9, 4.4, 0), (0.64, 7, 0, 0), (9.0, 7, 0, 0)],
    "BowPin": [(0.0, 0, 0, 0), (0.12, 0, 0, 0), (0.62, 5.0, 0, 0), (9.0, 5.0, 0, 0)],
    "BowBarbed": [(0.0, 0, 0, 0), (0.92, 0, 0, 0), (1.10, 0, 1.6, 0), (1.34, 0, 0, 0), (9.0, 0, 0, 0)],
    "BowRoll": [(0.0, 0, 0, 0), (0.09, 0, 0, 0), (0.28, -7.0, 3.2, 0), (0.52, -13, 0, 0), (9.0, -13, 0, 0)],
    "BowMirage": [(0.0, 0, 0, 0), (0.12, 0, 0, 0), (0.42, 0, 0, -8), (9.0, 0, 0, -8)],
}

sub('ORDER = ["BowSerrated",', 'ORDER = ["BowShot1", "BowShot2", "BowShot3", "BowSerrated",')
sub('TITLES = ["1 Serrated Arrow",', 'TITLES = ["Basic 1", "Basic 2", "Basic 3", "1 Serrated Arrow",')
sub('src = open(os.path.join(SCR, "bow_skills.py"), encoding="utf-8").read()\n',
    'MOTION.update(MY_MOTION)\nsrc = open(os.path.join(SCR, "bow_skills.py"), encoding="utf-8").read()\n'
    'src = src.replace(\'\\nCOMBO = ["BowFlipShot"\', "\\n" + open(os.path.join(SCR, "bow_moves_v2.py"), encoding="utf-8").read() + \'\\nCOMBO = ["BowFlipShot"\')\n')
# theme: stun / bind is blue now, not emerald
sub('EMER = mat("BR_Emerald", (0.05, 0.85, 0.42), 2.2)', 'EMER = mat("BR_Emerald", (0.06, 0.45, 1.0), 2.6)')
# Shockwave: shot DOWN from the air, straight
sub('d = Vector((0, 0.57, -0.82)).normalized()', 'd = Vector((0, -0.38, -0.92)).normalized()')
sub('arrow.fly(t, REL, LAND, R.hand, tip, hold=1.1, arc_h=7.0, spin=10)', 'arrow.fly(t, REL, LAND, R.hand, tip, hold=1.1, arc_h=0.0, spin=10)')
sub('p = R.hand.lerp(tip, max(0.0, k)) + Vector((0, 7.0 * math.sin(math.pi * max(0.0, k)), 0))', 'p = R.hand.lerp(tip, max(0.0, k))')
# Rapid Nock: four arrows fanned in the drawing hand
sub('held = [Arrow("mini", head=PALEG, shaft=GOLD, fin=GOLD, s=0.8) for _ in range(2)]', 'held = [Arrow("mini", head=PALEG, shaft=GOLD, fin=GOLD, s=0.8) for _ in range(4)]')
sub("""            d = Vector((0, 1, 0)) if t < 0.4 else Vector((0, 0, -1))
            o.put(P.hand + Vector(((i - 0.5) * 0.45, 0, 0)), d, window(t, 0.2, ON + 0.1, 0.08, 0.1))""",
    """            d = Vector(((i - 1.5) * 0.45, 1, -0.15)).normalized()
            o.put(P.hand + Vector(((i - 1.5) * 0.12, -0.4, 0)), d, window(t, 0.36, 2.4, 0.08, 0.2))""")

# Mirage: sample just AFTER the segment boundary (at exactly base the float maths reads the previous move's last spot)
sub('P0 = Pose(base + 0.0)', 'P0 = Pose(base + 0.02)')

BASIC_CODE = '''
def _basic(kind):
    def make(base):
        REL = (0.22, 0.20, 0.50)[kind]
        R = Pose(base + REL)
        target = mid(22, 0, 0.4)
        heavy = kind == 2
        arrow = Arrow("lance", s=0.8) if heavy else Arrow("mini", s=1.15)
        hit = Impact(size=1.0 if heavy else 0.5)
        rec = Recoil()
        bow = GreatBow(teeth=0.2)
        dum = dummy()

        def step(t, P):
            stand(dum, 22)
            d = (target - R.bow).normalized()
            arrow.fly(t, REL, REL + 0.12, R.bow, target, hold=0.45, spin=10)
            hit.play(t, REL + 0.12, target, d, ground=heavy)
            cant = (10, 90, 25)[kind]
            center = R.bow + d * 1.8
            rot = frame_of(d) @ roll(math.radians(cant))
            rec.play(t, REL, center, rot, 0.75 if heavy else 0.35)
            if heavy:
                live = window(t, 0.36, 0.66, 0.06, 0.14)
                bow.update(P.bow + d * 2.0, rot, draw_amount(t, 0.36, 0.44, REL), live, 0.75 * (1.0 if live > 0 else 0.0))
        return step
    return make


'''
sub('SKILLS = [serrated,', BASIC_CODE + 'SKILLS = [_basic(0), _basic(1), _basic(2), serrated,')
sub('text="Play all 11"', 'text="Play all"')
if globals().get("LIMIT"):
    sub('for i, make in enumerate(SKILLS):\n', 'for i, make in enumerate(SKILLS):\n    if ORDER[i] not in LIMIT:\n        continue\n')

G_BOW = {"__name__": "bow_v2", "MY_MOTION": MY_MOTION, "LIMIT": globals().get("LIMIT")}
exec(compile(S, "bow_v2_preview", "exec"), G_BOW)
print("[BOW V2] IK warnings:", sorted(set(w for w in G_BOW["G"]["warnings"]))[:20] or "none")
