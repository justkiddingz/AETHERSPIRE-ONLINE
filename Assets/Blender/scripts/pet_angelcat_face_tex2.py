"""Angel Cat face decal (plain python + PIL): 1024x820 RGBA, 1000 px per metre (for the TripoSG-2 cat, big eyes). Eyes at +-224 px from the centre, nose + w-mouth below, blush.
Output: Assets/Blender/AngelCat/angelcat_face2.png"""
from PIL import Image, ImageDraw, ImageFilter
import math, sys
STATE = sys.argv[1] if len(sys.argv) > 1 else "open"      # open | closed (blink) | happy (^ ^ squint)
W, H, S = 1024, 820, 4          # supersample
img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
cx, cy = W * S // 2, H * S // 2


def eye(ex, ey, mirror):
    ink = (25, 25, 70, 255)
    sgn = 1 if mirror else -1
    if STATE == "closed":      # blink: a soft down-curved lid line + one lash flick
        rw_ = 88 * S
        d.arc([ex - rw_, ey - 40 * S, ex + rw_, ey + 40 * S], 15, 165, fill=ink, width=11 * S)
        d.line([(ex + sgn * (rw_ - 8 * S), ey + 30 * S), (ex + sgn * (rw_ + 30 * S), ey + 52 * S)], fill=ink, width=7 * S)
        return
    if STATE == "happy":       # happy squint ^ ^
        rw_ = 84 * S
        d.arc([ex - rw_, ey - 62 * S, ex + rw_, ey + 62 * S], 205, 335, fill=ink, width=13 * S)
        d.line([(ex + sgn * (rw_ - 6 * S), ey - 22 * S), (ex + sgn * (rw_ + 30 * S), ey - 38 * S)], fill=ink, width=7 * S)
        return
    rw, rh = 88 * S, 104 * S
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
    d.ellipse([ex - rw, ey - rh, ex + rw, ey + rh], outline=(30, 30, 80, 255), width=5 * S)
    # pupil
    d.ellipse([ex - 36 * S, ey - 30 * S, ex + 36 * S, ey + 54 * S], fill=(20, 22, 70, 255))
    # highlights
    d.ellipse([ex - 50 * S, ey - 70 * S, ex - 6 * S, ey - 26 * S], fill=(255, 255, 255, 255))
    d.ellipse([ex + 22 * S, ey + 32 * S, ex + 50 * S, ey + 60 * S], fill=(255, 255, 255, 230))
    # upper lid
    d.arc([ex - rw - 6 * S, ey - rh - 6 * S, ex + rw + 6 * S, ey + rh + 6 * S], 195, 345, fill=(25, 25, 70, 255), width=9 * S)
    sgn = 1 if mirror else -1
    d.line([(ex + sgn * (rw - 6 * S), ey - rh * 0.55), (ex + sgn * (rw + 36 * S), ey - rh * 0.78)], fill=(25, 25, 70, 255), width=6 * S)


eye(cx - 224 * S, cy - 40 * S, False)
eye(cx + 224 * S, cy - 40 * S, True)
# blush
bl = Image.new("RGBA", img.size, (0, 0, 0, 0))
bd = ImageDraw.Draw(bl)
for sx in (-1, 1):
    bd.ellipse([cx + sx * 300 * S - 60 * S, cy + 90 * S - 32 * S, cx + sx * 300 * S + 60 * S, cy + 90 * S + 32 * S], fill=(255, 140, 160, 175 if STATE == "happy" else 120))
bl = bl.filter(ImageFilter.GaussianBlur(14 * S))
img = Image.alpha_composite(img, bl)
d = ImageDraw.Draw(img)
# nose
d.polygon([(cx - 28 * S, cy + 62 * S), (cx + 28 * S, cy + 62 * S), (cx, cy + 98 * S)], fill=(255, 128, 150, 255))
# w mouth
pts = []
for i in range(0, 41):
    t = i / 40
    x = (t - 0.5) * 124 * S
    y = 19 * S * abs(math.sin(t * 2 * math.pi)) ** 0.9
    pts.append((cx + x, cy + 120 * S + y))
d.line(pts, fill=(120, 70, 90, 255), width=7 * S, joint="curve")
d.line([(cx, cy + 98 * S), (cx, cy + 120 * S)], fill=(120, 70, 90, 255), width=5 * S)
img = img.resize((W, H), Image.LANCZOS)
img.save(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat\angelcat_face2" + ("" if STATE == "open" else "_" + STATE) + ".png")
print("face ok")
