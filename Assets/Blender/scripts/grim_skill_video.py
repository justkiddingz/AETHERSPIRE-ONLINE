"""Post step for grim_skill_preview.py (run with system Python + OpenCV): bloom on every frame -> GrimShadows/grim_skills.mp4.
python grim_skill_video.py sheet 30 56 171 189   -> sheet.png with those frames;   python grim_skill_video.py video"""
import cv2, glob, os, sys
import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "GrimShadows")


CLIPS = [(105, "1) Shadow Swap  -  damage"), (135, "2) Giant's Fist  -  area damage"), (110, "3) Gnawing Shade  -  damage over time"),
         (115, "4) Shadow Bind  -  stun 4s"), (135, "5) Devouring Mire  -  area damage over time"), (125, "6) Night Clap  -  area stun 3s")]


def bloom(img):
    f = img.astype(np.float32)
    bright = f * np.clip((f.max(axis=2, keepdims=True) - 150) / 80, 0, 1)
    out = f + cv2.GaussianBlur(bright, (0, 0), 5) * 0.55 + cv2.GaussianBlur(bright, (0, 0), 18) * 0.55
    return np.clip(out, 0, 255).astype(np.uint8)


def label(img, i):
    start = 0
    for length, text in CLIPS:
        if i < start + length:
            break
        start += length
    cv2.putText(img, text, (18, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 235, 250), 2, cv2.LINE_AA)
    return img


def frame(path):
    return label(bloom(cv2.imread(path)), int(os.path.basename(path)[1:5]))


if sys.argv[1] == "sheet":
    tiles = [frame(os.path.join(HERE, "frames", f"f{int(a):04d}.png")) for a in sys.argv[2:]]
    rows = [np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]
    cv2.imwrite(os.path.join(HERE, "sheet.png"), np.vstack(rows))
else:
    paths = sorted(glob.glob(os.path.join(HERE, "frames", "f*.png")))
    h, w = cv2.imread(paths[0]).shape[:2]
    out = cv2.VideoWriter(os.path.join(HERE, "grim_skills.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 30, (w, h))
    for p in paths:
        out.write(frame(p))
    out.release()
    print(len(paths), "frames")
    start = 0
    for n, (length, text) in enumerate(CLIPS, 1):  # one file per skill
        clip = [p for p in paths if start <= int(os.path.basename(p)[1:5]) < start + length]
        start += length
        if len(clip) < length:
            continue
        name = text.split(")")[1].split("-")[0].strip().replace("'", "").replace(" ", "_")
        one = cv2.VideoWriter(os.path.join(HERE, f"{n}_{name}.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 30, (w, h))
        for p in clip:
            one.write(frame(p))
        one.release()
