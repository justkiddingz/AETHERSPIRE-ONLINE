"""Showcase video helpers (2026-12-11): turn a Studio video_capture mp4 (landscape) into a 9:16 1080x1920 frame list, add crossfades + title, write mp4.
Studio's window is landscape (~1904x768), so the 9:16 picture is a centre crop (432x768) scaled up. Uses cv2 + PIL only."""
import cv2, numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont

OUTW, OUTH = 1080, 1920

def read_clip(path, skip=0.1, length=None, fps=30):
    v = cv2.VideoCapture(path)
    W, H, src_fps = int(v.get(3)), int(v.get(4)), v.get(5) or 30
    cw = int(H * 9 / 16); x0 = (W - cw) // 2
    frames = []
    while True:
        ok, f = v.read()
        if not ok: break
        frames.append(f[:, x0:x0 + cw])
    # resample to `fps` by nearest source frame (source can be ~28 fps)
    dur = len(frames) / src_fps
    t0 = skip; t1 = dur if length is None else min(dur, skip + length)
    n = int((t1 - t0) * fps)
    out = []
    for i in range(n):
        s = min(len(frames) - 1, int((t0 + i / fps) * src_fps))
        out.append(cv2.resize(frames[s], (OUTW, OUTH), interpolation=cv2.INTER_LANCZOS4))
    return out

def crossfade(a, b, n):
    """a, b = frame lists; last n frames of a blend into the first n of b"""
    out = a[:-n]
    for i in range(n):
        k = (i + 1) / (n + 1)
        out.append(cv2.addWeighted(a[len(a) - n + i], 1 - k, b[i], k, 0))
    return out + b[n:]

def title_overlay(frames, start, text="AETHERSPIRE ONLINE", sub=None, fade=0.6, fps=30, font_path=None):
    """fade the title in from frame index `start`"""
    font_path = font_path or next((p for p in (r"C:\Windows\Fonts\georgiab.ttf", r"C:\Windows\Fonts\timesbd.ttf", r"C:\Windows\Fonts\arialbd.ttf") if os.path.exists(p)), None)
    big = ImageFont.truetype(font_path, 118) if font_path else ImageFont.load_default()
    small = ImageFont.truetype(font_path, 46) if font_path else ImageFont.load_default()
    out = []
    for i, f in enumerate(frames):
        if i < start:
            out.append(f); continue
        k = min(1.0, (i - start) / (fade * fps))
        img = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA")
        # soft dark band behind the text so it reads on any scene
        band = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(band)
        d.rectangle([0, OUTH // 2 - 230, OUTW, OUTH // 2 + 230], fill=(8, 12, 28, int(120 * k)))
        img = Image.alpha_composite(img, band)
        d = ImageDraw.Draw(img)
        words = text.split(" ")
        lines = [words[0], words[1]] if len(words) == 2 else [text]
        y = OUTH // 2 - 120
        for ln in lines:
            w = d.textlength(ln, font=big)
            d.text(((OUTW - w) / 2, y), ln, font=big, fill=(255, 236, 190, int(255 * k)), stroke_width=4, stroke_fill=(20, 28, 60, int(255 * k)))
            y += 140
        if sub:
            w = d.textlength(sub, font=small)
            d.text(((OUTW - w) / 2, y + 10), sub, font=small, fill=(220, 230, 255, int(230 * k)))
        out.append(cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR))
    return out

def write(frames, path, fps=30):
    w = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (OUTW, OUTH))
    for f in frames: w.write(f)
    w.release()


def fade_join(a, b, n=12):
    """dip-to-black join: last n frames of a fade out, first n frames of b fade in (total length unchanged except nothing added)"""
    import numpy as np
    out = list(a[:-n])
    for i in range(n):
        k = 1 - (i + 1) / n
        out.append((a[len(a) - n + i].astype(np.float32) * k).astype(np.uint8))
    for i in range(n):
        k = (i + 1) / n
        out.append((b[i].astype(np.float32) * k).astype(np.uint8))
    return out + list(b[n:])
