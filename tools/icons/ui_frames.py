"""UI frames in the hand-painted style of ref/stats_01.jpg (user 2026-12-02): worn hammered bronze borders, dark iron
inner line, spiky corner plates with rivets. Made as 9-SLICE images (corners fixed, edges stretch) so one image fits
every window / slot / button size in Roblox (ImageLabel.ScaleType = Slice).
  ui_window_frame.png 512x512  - windows      SliceCenter 128..384 (corner block 128 px)
  ui_slot_frame.png   256x256  - skill slots, square buttons   SliceCenter 64..192
  ui_button_frame.png 256x128  - wide text buttons            SliceCenter 48..208 x 40..88
Transparent centre: the window / slot keeps its own dark background. Output: Assets/Icons/UI/
    python tools/icons/ui_frames.py
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Icons", "UI")
rng = random.Random(3)
OUTLINE = (22, 14, 10)


def grad(w, h, c0, c1, ang=45):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(ang)
    t = np.clip(((xx - w / 2) * math.cos(a) + (yy - h / 2) * math.sin(a)) / (max(w, h) * 0.75) + 0.5, 0, 1)[..., None]
    rgb = np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t
    return Image.fromarray(np.dstack([rgb, np.full((h, w, 1), 255, np.float32)]).astype(np.uint8), "RGBA")


def bevel_paint(img, mask, c0, c1, ow=6, rim=(255, 226, 165), rim_a=170, shade_a=150, off=5):
    w, h = img.size
    if ow:
        img.paste(Image.new("RGBA", (w, h), OUTLINE + (255,)), (0, 0), mask.filter(ImageFilter.MaxFilter(ow * 2 + 1)))
    img.paste(grad(w, h, c0, c1), (0, 0), mask)
    lit = ImageChops.multiply(ImageChops.subtract(mask, ImageChops.offset(mask, off, off)), mask).filter(ImageFilter.GaussianBlur(1.5))
    hl = Image.new("RGBA", (w, h), rim + (0,))
    hl.putalpha(lit.point(lambda v: v * rim_a // 255))
    img.alpha_composite(hl)
    dk = ImageChops.multiply(ImageChops.subtract(mask, ImageChops.offset(mask, -off, -off)), mask).filter(ImageFilter.GaussianBlur(2))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh.putalpha(dk.point(lambda v: v * shade_a // 255))
    img.alpha_composite(sh)


def wear(img, mask, n=0, amount=26):
    w, h = img.size
    noise = Image.effect_noise((max(1, w // 2), max(1, h // 2)), 60).resize((w, h), Image.BILINEAR)
    dark = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dark.putalpha(ImageChops.multiply(noise.point(lambda v: max(0, 128 - v) * amount // 64), mask))
    img.alpha_composite(dark)
    lite = Image.new("RGBA", (w, h), (255, 236, 200, 0))
    lite.putalpha(ImageChops.multiply(noise.point(lambda v: max(0, v - 150) * amount // 80), mask))
    img.alpha_composite(lite)
    sc = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sc)
    for _ in range(n):
        x, y = rng.randint(0, w), rng.randint(0, h)
        a = rng.uniform(0, math.pi)
        L = rng.randint(6, 22)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=(255, 225, 170, 90), width=2)
    sc.putalpha(ImageChops.multiply(sc.split()[3], mask))
    img.alpha_composite(sc)


def rivet(img, x, y, r, gold=True):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse((x - r, y - r, x + r, y + r), fill=255)
    if gold:
        bevel_paint(img, m, (255, 232, 160), (120, 80, 28), ow=max(2, r // 4), rim_a=220, off=max(2, r // 3))
    else:
        bevel_paint(img, m, (225, 228, 236), (60, 62, 70), ow=max(2, r // 4), rim_a=220, off=max(2, r // 3))


def frame(w, h, band, corner, spike, rivet_r, inner_line=True, n_scratch=120):
    """rectangular bronze frame: band = border thickness, corner = size of the corner plates, spike = how far the
    corner spike sticks out diagonally. The whole drawing stays inside the image (spikes inside the corner block)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pad = spike  # room for the spikes
    # border band (outer rect minus inner rect)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((pad, pad, w - 1 - pad, h - 1 - pad), radius=band // 3, fill=255)
    d.rounded_rectangle((pad + band, pad + band, w - 1 - pad - band, h - 1 - pad - band), radius=band // 4, fill=0)
    # drop shadow
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh.putalpha(ImageChops.offset(m, 3, 5).filter(ImageFilter.GaussianBlur(4)).point(lambda v: v * 150 // 255))
    img.alpha_composite(sh)
    bevel_paint(img, m, (176, 124, 70), (52, 32, 20), ow=max(3, band // 8), rim_a=200)
    wear(img, m, n_scratch, 40)
    # inner dark-iron line
    if inner_line:
        t = max(3, band // 5)
        il = Image.new("L", (w, h), 0)
        di = ImageDraw.Draw(il)
        di.rounded_rectangle((pad + band - t, pad + band - t, w - 1 - pad - band + t, h - 1 - pad - band + t), radius=band // 4, fill=255)
        di.rounded_rectangle((pad + band, pad + band, w - 1 - pad - band, h - 1 - pad - band), radius=band // 4, fill=0)
        bevel_paint(img, il, (150, 152, 160), (38, 38, 44), ow=2, rim_a=200, off=2)
    # corner plates: a square bronze plate + a spike pointing out diagonally + a rivet
    for cx, cy, sx, sy in ((pad, pad, -1, -1), (w - 1 - pad, pad, 1, -1), (pad, h - 1 - pad, -1, 1), (w - 1 - pad, h - 1 - pad, 1, 1)):
        c = corner
        px, py = cx + (-sx) * (c * 0.35), cy + (-sy) * (c * 0.35)
        sq = [(px - c / 2, py - c / 2), (px + c / 2, py - c / 2), (px + c / 2, py + c / 2), (px - c / 2, py + c / 2)]
        sq = [(px + (x - px) * 0.9 - (y - py) * 0.0, py + (y - py) * 0.9) for x, y in sq]
        tip = (cx + sx * spike * 0.95, cy + sy * spike * 0.95)
        diamond = [(px, py - c * 0.62), (px + c * 0.62, py), (px, py + c * 0.62), (px - c * 0.62, py)]
        pm = Image.new("L", (w, h), 0)
        dp = ImageDraw.Draw(pm)
        dp.polygon(diamond, fill=255)
        dp.polygon([(px + sx * c * 0.1 - sy * c * 0.22, py + sy * c * 0.1 + sx * c * 0.22), tip,
                    (px + sx * c * 0.1 + sy * c * 0.22, py + sy * c * 0.1 - sx * c * 0.22)], fill=255)
        bevel_paint(img, pm, (196, 146, 86), (60, 36, 20), ow=max(3, band // 8), rim_a=200, off=max(3, band // 8))
        wear(img, pm, 10)
        # side spikes along both edges (small)
        for ex, ey in ((sx, 0), (0, sy)):
            bx, by = px + (ex * c * 0.55 if ex else 0), py + (ey * c * 0.55 if ey else 0)
            sp = Image.new("L", (w, h), 0)
            if ex:
                ImageDraw.Draw(sp).polygon([(px + ex * c * 0.35, py - c * 0.12), (px + ex * (c * 0.35 + spike * 0.55), py), (px + ex * c * 0.35, py + c * 0.12)], fill=255)
            else:
                ImageDraw.Draw(sp).polygon([(px - c * 0.12, py + ey * c * 0.35), (px, py + ey * (c * 0.35 + spike * 0.55)), (px + c * 0.12, py + ey * c * 0.35)], fill=255)
            bevel_paint(img, sp, (200, 200, 210), (60, 60, 70), ow=max(2, band // 10), rim_a=220, off=2)
        rivet(img, px, py, rivet_r, gold=True)
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    win = frame(512, 512, band=46, corner=92, spike=40, rivet_r=14)
    win.save(os.path.join(OUT, "ui_window_frame.png"))
    slot = frame(256, 256, band=24, corner=50, spike=22, rivet_r=8, n_scratch=50)
    slot.save(os.path.join(OUT, "ui_slot_frame.png"))
    btn = frame(256, 128, band=16, corner=30, spike=12, rivet_r=5, n_scratch=30)
    btn.save(os.path.join(OUT, "ui_button_frame.png"))
    # preview: the frames stretched as 9-slice over dark panels
    prev = Image.new("RGBA", (1100, 520), (40, 46, 60, 255))

    def nine(src, ws, hs, c, scale):
        w, h = src.size
        cs = int(c * scale)
        out = Image.new("RGBA", (ws, hs), (0, 0, 0, 0))
        boxes = [(0, c), (c, w - c), (w - c, w)]
        boxesy = [(0, c), (c, h - c), (h - c, h)]
        tx = [(0, cs), (cs, ws - cs), (ws - cs, ws)]
        ty = [(0, cs), (cs, hs - cs), (hs - cs, hs)]
        for i in range(3):
            for j in range(3):
                piece = src.crop((boxes[i][0], boxesy[j][0], boxes[i][1], boxesy[j][1]))
                tw, th = tx[i][1] - tx[i][0], ty[j][1] - ty[j][0]
                if tw > 0 and th > 0:
                    out.alpha_composite(piece.resize((tw, th), Image.LANCZOS), (tx[i][0], ty[j][0]))
        return out
    panel = Image.new("RGBA", (560, 380), (16, 22, 40, 255))
    prev.alpha_composite(panel, (40, 60))
    prev.alpha_composite(nine(win, 600, 420, 128, 0.42), (20, 40))
    x = 680
    for k in range(5):
        sq = Image.new("RGBA", (70, 70), (20, 27, 48, 255))
        prev.alpha_composite(sq, (x + k * 82 + 8, 90))
        prev.alpha_composite(nine(slot, 86, 86, 64, 0.36), (x + k * 82, 82))
    for k in range(2):
        b = Image.new("RGBA", (150, 40), (26, 34, 58, 255))
        prev.alpha_composite(b, (690 + k * 180, 230))
        prev.alpha_composite(nine(btn, 166, 56, 48, 0.3), (682 + k * 180, 222))
    prev.save(os.path.join(OUT, "_preview_frames.png"))
    print("wrote frames")
