# Worked example: the voxel bear (6 studs tall, head toward -Y). The box numbers were read off ortho_*_grid.png.
# Copy this file, change SK / NAME / IMAGE / PARTS / OUT for your model, and run it in Blender
# after blender_cleanup.py with TRIS = 0.
SK = r"<skill>\scripts"
NAME = "Bear"; IMAGE = r"<out>\Bear_raw_nobg.png"; VIEW = None
PARTS = [
    {"name": "Body",   "hex": "A84A2A"},                                                           # base part
    {"name": "Cream",  "hex": "F7D08A", "mode": "color", "box": {"y": [-3.05, -0.6], "z": [0.9, 3.0], "ax": [0, 1.6]}},  # chest bib
    {"name": "Cream",  "hex": "F7D08A", "mode": "box", "box": {"y": [-9, -3.0], "z": [3.92, 4.62], "ax": [0, 0.72]}},    # snout
    {"name": "Cream",  "hex": "F7D08A", "mode": "box", "box": {"y": [-9, -2.95], "z": [2.7, 3.22], "ax": [0, 0.72]}},    # lower jaw
    {"name": "Tongue", "hex": "D8283A", "mode": "box", "box": {"ax": [0, 0.66], "z": [3.12, 3.93], "y": [-3.66, -2.85]}},
    {"name": "Teeth",  "hex": "FFFFFF", "mode": "box", "box": {"ax": [0.2, 0.62], "z": [3.5, 3.9], "y": [-9, -3.45]}},   # upper fangs
    {"name": "Teeth",  "hex": "FFFFFF", "mode": "box", "box": {"ax": [0.2, 0.58], "z": [3.2, 3.5], "y": [-9, -3.3]}},    # lower fangs
    {"name": "Nose",   "hex": "3A1A10", "mode": "box", "box": {"ax": [0, 0.43], "z": [4.08, 4.55], "y": [-9, -3.72]}},
    {"name": "Eyes",   "hex": "7CFF3A", "mode": "box", "box": {"ax": [0.3, 0.85], "z": [4.55, 4.95], "y": [-9, -2.85], "ny": [-1, -0.3], "nz": [-1, 0.6]}},
    {"name": "Claws",  "hex": "FFFBD8", "mode": "box", "box": {"y": [-2.75, -2.05], "z": [0, 0.62], "ax": [1.1, 3.1]}},  # front toes
    {"name": "Claws",  "hex": "FFFBD8", "mode": "box", "box": {"y": [1.1, 1.75], "z": [0, 0.62], "ax": [1.2, 3.1]}},     # back toes
]
exec(open(SK + r"\project_parts.py", encoding="utf-8").read())
NAME = "Bear"; MODE = "planar"; TRIS = 4500; ANGLE = 12
exec(open(SK + r"\clean_topology.py", encoding="utf-8").read())
NAME = "Bear"; OUT = r"<out>\export"
exec(open(SK + r"\export_parts_fbx.py", encoding="utf-8").read())
NAME = "Bear"; OUT = r"<out>\renders"; TAG = "parts"; WIRE = True; SHOW = None
exec(open(SK + r"\render_check.py", encoding="utf-8").read())
# Result: 7 parts, 1,803 faces (3,558 tris). See voxel_bear_result.png.
