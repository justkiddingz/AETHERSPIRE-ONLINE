"""Angel Cat face decal (plain python + PIL): 1024x820 RGBA, 2048 px per metre. Eyes at +-235 px from the centre, nose + w-mouth below, blush.
Output: Assets/Blender/AngelCat/angelcat_face.png"""
from PIL import Image, ImageDraw, ImageFilter
import math
W, H, S = 1024, 820, 4          # supersample
img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
cx, cy = W * S // 2, H * S // 2


def eye(ex, ey, mirror):
    rw, rh = 135 * S, 165 * S
    # gradient iris (dark navy top -> light blue bottom)
    g = Image.new("RGBA", (2 * rw, 2 * rh))
    gd = ImageDraw.Draw(g)
    for y in range(2 * rh):
        t = y / (2 * rh)
        c = (int(34 + 70 * t), int(40 + 110 * t), int(130 + 110 * t), 255)
        gd.line([(0, y), (2 * rw, y)], fill=c)
    m = Image.new("L", (2 * rw, 2 * rh), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * rw - 1, 2 * rh - 1], fill=255)
    img.paste(g, (ex - rw, ey - rh), m)
    d.ellipse([ex - rw, ey - rh, ex + rw, ey + rh], outline=(30, 30, 80, 255), width=7 * S)
    # pupil
    d.ellipse([ex - 54 * S, ey - 46 * S, ex + 54 * S, ey + 84 * S], fill=(20, 22, 70, 255))
    # highlights
    d.ellipse([ex - 76 * S, ey - 108 * S, ex - 10 * S, ey - 42 * S], fill=(255, 255, 255, 255))
    d.ellipse([ex + 34 * S, ey + 50 * S, ex + 76 * S, ey + 92 * S], fill=(255, 255, 255, 230))
    # upper lid
    d.arc([ex - rw - 6 * S, ey - rh - 6 * S, ex + rw + 6 * S, ey + rh + 6 * S], 195, 345, fill=(25, 25, 70, 255), width=14 * S)
    sgn = 1 if mirror else -1
    d.line([(ex + sgn * (rw - 6 * S), ey - rh * 0.55), (ex + sgn * (rw + 36 * S), ey - rh * 0.78)], fill=(25, 25, 70, 255), width=10 * S)


eye(cx - 250 * S, cy - 40 * S, False)
eye(cx + 250 * S, cy - 40 * S, True)
# blush
bl = Image.new("RGBA", img.size, (0, 0, 0, 0))
bd = ImageDraw.Draw(bl)
for sx in (-1, 1):
    bd.ellipse([cx + sx * 330 * S - 70 * S, cy + 110 * S - 38 * S, cx + sx * 330 * S + 70 * S, cy + 110 * S + 38 * S], fill=(255, 140, 160, 120))
bl = bl.filter(ImageFilter.GaussianBlur(14 * S))
img = Image.alpha_composite(img, bl)
d = ImageDraw.Draw(img)
# nose
d.polygon([(cx - 26 * S, cy + 95 * S), (cx + 26 * S, cy + 95 * S), (cx, cy + 128 * S)], fill=(255, 128, 150, 255))
# w mouth
pts = []
for i in range(0, 41):
    t = i / 40
    x = (t - 0.5) * 120 * S
    y = 20 * S * abs(math.sin(t * 2 * math.pi)) ** 0.9
    pts.append((cx + x, cy + 135 * S + y))
d.line(pts, fill=(120, 70, 90, 255), width=5 * S, joint="curve")
d.line([(cx, cy + 128 * S), (cx, cy + 140 * S)], fill=(120, 70, 90, 255), width=5 * S)
img = img.resize((W, H), Image.LANCZOS)
img.save(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat\angelcat_face.png")
print("face ok")
