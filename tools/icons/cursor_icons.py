"""Mouse cursors in the game's UI theme (user 2026-12-02): gold-framed navy, like the windows / buttons.
  cursor_normal : gold arrow with a navy core and a small Aether crystal at the base
  cursor_hover  : same arrow, brighter, crystal lit + soft gold halo   (over anything clickable in the UI)
Roblox draws UserInputService.MouseIcon CENTRED on the mouse position -> the arrow TIP is at the image centre
(64x64 final, tip at (32, 32)); the arrow occupies the lower-right quarter. Drawn at 4x and downscaled (smooth).
Output: Assets/Icons/Cursor/*.png

    python tools/icons/cursor_icons.py
"""
import os

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Icons", "Cursor")
K = 4                      # supersampling
S = 64 * K
TIP = (S // 2, S // 2)
GOLD = (236, 196, 112)
GOLD_DK = (150, 108, 48)
NAVY = (18, 26, 52)
NAVY_HI = (40, 58, 110)
AETHER = (110, 215, 255)


def arrow_pts(scale=1.0):
    x0, y0 = TIP
    u = 1.12 * K * scale
    # classic pointer: tip, down the left edge, notch, tail, back up to the right wing
    return [(x0, y0), (x0, y0 + 26 * u), (x0 + 7 * u, y0 + 20 * u), (x0 + 12 * u, y0 + 29 * u),
            (x0 + 16.5 * u, y0 + 27 * u), (x0 + 12 * u, y0 + 18.5 * u), (x0 + 21 * u, y0 + 18.5 * u)]


def cursor(hover: bool):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # drop shadow (readable on bright grass / snow)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x + 2 * K, y + 3 * K) for x, y in arrow_pts()], fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2.2 * K)))
    if hover:   # soft gold halo
        halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(halo).polygon(arrow_pts(1.08), fill=GOLD + (170,))
        img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(3.5 * K)))
    d = ImageDraw.Draw(img)
    pts = arrow_pts()
    mx = sum(x for x, _ in pts) / len(pts)
    my = sum(y for _, y in pts) / len(pts)

    def inset(k, dx=0.0, dy=0.0):   # shrink toward the centroid (keeps the frame even all round)
        return [(mx + (x - mx) * k + dx, my + (y - my) * k + dy) for x, y in pts]
    d.polygon(pts, fill=GOLD_DK)                                          # outer dark rim
    gold = inset(0.9)
    d.polygon(gold, fill=GOLD if hover else (226, 184, 100))              # gold frame
    d.polygon(inset(0.62), fill=NAVY_HI if hover else NAVY)               # navy core
    d.line([gold[0], gold[1]], fill=(255, 238, 190), width=int(1.2 * K))  # highlight on the left edge
    # Aether crystal (diamond) near the base of the arrow
    gx, gy, r = TIP[0] + 6.2 * 1.12 * K, TIP[1] + 13.0 * 1.12 * K, 2.5 * K
    gem = [(gx, gy - r * 1.3), (gx + r, gy), (gx, gy + r * 1.3), (gx - r, gy)]
    if hover:
        glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((gx - r * 2.4, gy - r * 2.4, gx + r * 2.4, gy + r * 2.4), fill=AETHER + (150,))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(2.0 * K)))
        d = ImageDraw.Draw(img)
    d.polygon(gem, fill=AETHER if hover else (80, 160, 210))
    d.polygon([(gx, gy - r * 1.3), (gx + r, gy), (gx, gy)], fill=(225, 248, 255) if hover else (170, 220, 245))
    return img.resize((64, 64), Image.LANCZOS)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    sheet = Image.new("RGBA", (64 * 2 * 3 + 30, 64 * 3 + 20), (70, 110, 70, 255))
    for i, (name, hv) in enumerate((("cursor_normal", False), ("cursor_hover", True))):
        im = cursor(hv)
        im.save(os.path.join(OUT, name + ".png"))
        sheet.alpha_composite(im.resize((192, 192), Image.NEAREST), (10 + i * 202, 10))
        print("wrote", name)
    sheet.save(os.path.join(OUT, "_sheet_cursor.png"))
