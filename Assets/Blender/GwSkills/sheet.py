import sys
from PIL import Image, ImageDraw, ImageFont
name = sys.argv[1]; labels = sys.argv[2].split("|")
ims = [Image.open(f"{name}_{i}.png").convert("RGB").resize((640, 360)) for i in range(len(labels))]
try: font = ImageFont.truetype("C:/Windows/Fonts/LeelawUI.ttf", 20)
except Exception: font = ImageFont.load_default()
sheet = Image.new("RGB", (640*3, 360*2), (0,0,0))
d = ImageDraw.Draw(sheet)
for i, im in enumerate(ims):
    x, y = (i % 3) * 640, (i // 3) * 360
    sheet.paste(im, (x, y))
    d.rectangle((x, y, x+640, y+30), fill=(0,0,0))
    d.text((x+8, y+3), f"{i+1}. {labels[i]}", fill=(255,255,255), font=font)
sheet.save(f"{name}_sheet.png")
