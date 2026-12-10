import json,re,sys
from PIL import Image
name=sys.argv[1]
d=json.load(open('cat_parts.json'))
def lua_col(c): return "{%s}"%",".join(str(x) for x in c)
P=[]
for n,m in d['parts'].items():
    s='%s={"%s","%s"'%(n,m['g'],m['slot'])
    if 'col' in m: s+=',%s,%s'%(lua_col(m['col']),"true" if m.get('glow') else "false")
    P.append(s+"}")
clips=[]
for c in ["Idle","IdleB","IdleC","Walk","Pickup"]:
    s=open(f'cat_clips_{c}.lua').read()
    s=re.sub(r'^--.*\n','',s).replace("return {","{",1).rstrip()
    s=s.replace("\n\t","").replace("\n","").replace("\t","")
    clips.append(f"{c}={s},")
src=("-- PetClips.Cat (pet_simple_cat_export.py, 2026-12-10). Kind bones: Parts[name]={bone,slot,[sRGB colour,glow]}; clip keys = 12 base64 chars (x,y,z -2..2 m, qx,qy,qz -1..1, 12 bit), Times in frames @24fps\n"
f"return {{Kind=\"bones\",Height={d['height']},\nParts={{\n"+",\n".join(P)+"},\nClips={\n"+"\n".join(clips)+"}}\n")
open('PetClipsCat.lua','w',encoding='utf-8').write(src)
b=src.encode(); n=len(b); W=256
data=n.to_bytes(4,'big')+b; data+=b'\0'*((-len(data))%(W*3))
Image.frombytes('RGB',(W,len(data)//(W*3)),data).save(name)
print(len(src),len(d['parts']))
