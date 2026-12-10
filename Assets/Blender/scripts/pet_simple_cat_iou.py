"""IoU of SimpleCat front/side renders vs ref/pets/simple.png (bbox-normalised). Run from Assets/Blender/Pet/SimpleCat."""
from PIL import Image
import numpy as np
ref=np.array(Image.open(r"C:/Users/taego/Desktop/AETHERSPIRE ONLINE/ref/pets/simple.png").convert("RGB")).astype(int)
def refmask(box):
    from scipy.ndimage import binary_fill_holes
    x0,y0,x1,y1=box; return binary_fill_holes(ref[y0:y1,x0:x1].mean(axis=2)>110)
def mine(name):
    from scipy.ndimage import binary_fill_holes
    lum=np.array(Image.open(f"{name}.png").convert("RGB")).astype(int).mean(axis=2); return binary_fill_holes(lum>(lum[0,0]+25))
def crop(m):
    ys,xs=np.where(m); return m[ys.min():ys.max()+1,xs.min():xs.max()+1]
outs=[]
for name,box in (("front",(820,30,1045,405)),("side",(1130,30,1500,405))):
    r=crop(refmask(box)); m=crop(mine(name))
    mm=np.array(Image.fromarray((m*255).astype(np.uint8)).resize((r.shape[1],r.shape[0]),Image.NEAREST))>127
    print(name,"aspect ref",round(r.shape[1]/r.shape[0],3),"mine",round(m.shape[1]/m.shape[0],3),"IoU",round((r&mm).sum()/(r|mm).sum(),3))
    ov=np.zeros(r.shape+(3,),np.uint8); ov[r]=(255,80,80); ov[mm&~r]=(80,80,255); ov[mm&r]=(255,255,255)
    outs.append(Image.fromarray(ov).resize((r.shape[1]*2,r.shape[0]*2),Image.NEAREST))
h=max(o.height for o in outs); s=Image.new("RGB",(sum(o.width for o in outs)+10,h),(30,30,30)); x=0
for o in outs: s.paste(o,(x,0)); x+=o.width+10
s.save("overlay_both.png")
