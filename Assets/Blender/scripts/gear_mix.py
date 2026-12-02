"""
Aetherspire Online - MIX & MATCH preview of the Tier 1 gear (user 2026-12-02: "can a player wear the helmet of one set
and the armor of another? show examples"). Every piece of every set is fitted to the same real game character
(gear_t1.py kit), so any combination works - one piece per slot, each piece keeps its own set's colours.
Scene "GearMix": 6 characters wearing mixed outfits, a label with the recipe above each.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/gear_mix.py", encoding="utf-8").read())
"""
import os, math, bpy

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
NS = {"GT1_SCENE": "GearMix", "GT1_NO_RUN": True}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "gear_t1.py"), encoding="utf-8").read(), NS)

SLOTS = ("Helmet", "Armor", "Gloves", "Boots", "Necklace", "Ring")
MIXES = [  # name, {slot: set}
    ("Crimson Battlemage", {"Helmet": "I3", "Armor": "S1", "Gloves": "I3", "Boots": "S1", "Necklace": "I3", "Ring": "S1"}),
    ("Silver Ranger", {"Helmet": "D2", "Armor": "S2", "Gloves": "D2", "Boots": "D2", "Necklace": "S2", "Ring": "D2"}),
    ("Shadow Knight", {"Helmet": "D1", "Armor": "S3", "Gloves": "S3", "Boots": "D1", "Necklace": "D1", "Ring": "S3"}),
    ("Azure Scholar", {"Helmet": "D3", "Armor": "I1", "Gloves": "D3", "Boots": "I1", "Necklace": "I1", "Ring": "D3"}),
    ("Star Duelist", {"Helmet": "I2", "Armor": "D3", "Gloves": "I2", "Boots": "D3", "Necklace": "I2", "Ring": "I2"}),
    ("Wind Vanguard", {"Helmet": "S2", "Armor": "D2", "Gloves": "S2", "Boots": "S2", "Necklace": "D2", "Ring": "S1"}),
]
for i, (name, mix) in enumerate(MIXES):
    tag = f"M{i + 1}"
    off = (i * 4.6, 0, 0)
    NS["mannequin"](tag, off)
    for slot in SLOTS:
        NS["wear"](tag, mix[slot], slot, off)
    NS["flush"]()
    tx = bpy.data.curves.new(f"lbl_{tag}", "FONT")
    tx.body = name + "\n" + "  ".join(f"{s[:4]}:{mix[s]}" for s in SLOTS[:4])
    tx.size = 0.26
    tx.align_x = "CENTER"
    to = bpy.data.objects.new(f"lbl_{tag}", tx)
    NS["COLL"].objects.link(to)
    to.location = (off[0], 0, 7.4)
    to.rotation_euler = (math.radians(90), 0, 0)
    to.data.materials.append(NS["mat"]("mixlbl", (0.95, 0.85, 0.6), glow=0.6))
print("[GearMix] built", len(MIXES), "mixed outfits")
