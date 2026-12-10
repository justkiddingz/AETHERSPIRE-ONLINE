"""Builds PetClipsDragon.lua (the ReplicatedStorage.PetClips.Dragon ModuleScript source) from dragon_parts.json + dragon_clips_*.lua (pet_dragon_export.py)."""
import json, re
d = json.load(open('dragon_parts.json'))
def lua_col(c): return "{%s}" % ",".join(str(x) for x in c)
P = []
for n, m in d['parts'].items():
    s = '%s={"%s","%s"' % (n, m['g'], m['slot'])
    if 'col' in m: s += ',%s,%s' % (lua_col(m['col']), "true" if m.get('glow') else "false")
    P.append(s + "}")
clips = []
for c in ["Idle", "IdleB", "Walk", "Pickup"]:
    s = open(f'dragon_clips_{c}.lua').read()
    s = re.sub(r'^--.*\n', '', s).replace("return {", "{", 1).rstrip()
    s = s.replace("\n\t", "").replace("\n", "").replace("\t", "")
    clips.append(f"{c}={s},")
src = ("-- PetClips.Dragon (pet_dragon_export.py, 2026-12-10). Kind bones: Parts[name]={bone,slot,[sRGB colour,glow]}; clip keys = 12 base64 chars (x,y,z -2..2 m, qx,qy,qz -1..1, 12 bit), Times in frames @24fps. The dragon always flies: Idle = hover, IdleB = circle flight, Walk = fly forward.\n"
       f"return {{Kind=\"bones\",Height={d['height']},IdleSeq={{\"Idle\",\"IdleB\"}},\nParts={{\n" + ",\n".join(P) + "},\nClips={\n" + "\n".join(clips) + "}}\n")
open('PetClipsDragon.lua', 'w', encoding='utf-8').write(src)
print(len(src), len(d['parts']))
# --- transport blob: Studio cannot read local files, so the module source travels as an RGB PNG (3 bytes per pixel, first 4 bytes = length big endian), uploaded with Open Cloud and decoded with an EditableImage
from PIL import Image
b = src.encode(); n = len(b); W = 256
data = n.to_bytes(4, 'big') + b; data += b'\0' * ((-len(data)) % (W * 3))
Image.frombytes('RGB', (W, len(data) // (W * 3)), data).save('dragon_clips_blob.png')
print('blob', n, 'bytes, byte-sum mod 1000003 =', sum(b) % 1000003)
