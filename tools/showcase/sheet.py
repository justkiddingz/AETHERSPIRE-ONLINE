import sys, cv2
sys.path.insert(0, "tools/showcase")
import clip_tools as C
src, out = sys.argv[1], sys.argv[2]
v = cv2.VideoCapture(src); n = int(v.get(7)); fps = v.get(5); print("frames", n, "fps", fps, "dur", n / fps)
W, H = int(v.get(3)), int(v.get(4)); cw = int(H * 9 / 16); x0 = (W - cw) // 2
fr = []
for t in [float(a) for a in sys.argv[3:]]:
    v.set(1, min(n - 1, int(t * fps))); ok, f = v.read()
    if ok: fr.append(cv2.resize(f[:, x0:x0 + cw], (216, 384)))
cv2.imwrite(out, cv2.hconcat(fr))
