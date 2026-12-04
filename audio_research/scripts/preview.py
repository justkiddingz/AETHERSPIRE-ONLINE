"""PREVIEW page for a folder of variations: waveform + spectrogram PNGs, duration / peak / RMS / spectral centroid,
play buttons (A/B by clicking, keys 1-8), WAV download links, and each variation's recipe (sources + processing).
Local file only, opens in the browser.

    .venv/Scripts/python.exe scripts/preview.py output/buff_activation_v6
"""
import html
import json
import os
import sys
import webbrowser

import numpy as np
from PIL import Image, ImageDraw
from scipy import signal

from dsp import SR, load, stats

W, H_WAVE, H_SPEC = 560, 110, 180
BG = (22, 24, 32)


def waveform_png(x, path):
    img = Image.new("RGB", (W, H_WAVE), BG)
    d = ImageDraw.Draw(img)
    mid = H_WAVE // 2
    d.line([(0, mid), (W, mid)], fill=(55, 60, 75))
    cols = np.array_split(x, W)
    for i, c in enumerate(cols):
        if len(c):
            lo, hi = float(c.min()), float(c.max())
            d.line([(i, mid - hi * (mid - 4)), (i, mid - lo * (mid - 4))], fill=(120, 200, 255))
    for k in range(1, int(len(x) / SR / 0.1) + 1):                         # 100 ms ticks
        xx = int(k * 0.1 * SR / len(x) * W)
        d.line([(xx, H_WAVE - 6), (xx, H_WAVE)], fill=(140, 140, 160))
    img.save(path)


def spectrogram_png(x, path):
    f, t, s = signal.spectrogram(x, fs=SR, nperseg=1024, noverlap=896, window="hann")
    s = 10 * np.log10(s + 1e-12)
    s = np.clip((s - (s.max() - 80)) / 80, 0, 1)                         # 80 dB range
    # log-frequency axis 60 Hz .. 16 kHz
    fy = np.geomspace(60, 16000, H_SPEC)[::-1]
    rows = np.array([np.interp(fy_, f, np.arange(len(f))) for fy_ in fy]).astype(int)
    img = s[rows][:, np.linspace(0, s.shape[1] - 1, W).astype(int)]
    img = img ** 2.2                                                      # quiet floor stays dark
    r = np.clip(img * 1.6, 0, 1)
    g = np.clip(img * 1.6 - 0.45, 0, 1)
    b = np.clip(0.35 * np.sin(np.pi * img) + np.clip(img * 2 - 1.4, 0, 1), 0, 1)
    rgb = (np.stack([r, g, b], -1) * 255).astype(np.uint8)
    im = Image.fromarray(rgb)
    d = ImageDraw.Draw(im)
    for hz in (100, 1000, 10000):
        y = int(np.argmin(np.abs(fy - hz)))
        d.line([(0, y), (12, y)], fill=(200, 200, 200))
        d.text((15, y - 6), f"{hz // 1000}k" if hz >= 1000 else str(hz), fill=(200, 200, 200))
    im.save(path)


def centroid(x):
    f, p = signal.welch(x, SR, nperseg=2048)
    return float((f * p).sum() / (p.sum() + 1e-12))


def main(folder):
    folder = os.path.abspath(folder)
    img_dir = os.path.join(folder, "_preview")
    os.makedirs(img_dir, exist_ok=True)
    recipes = {}
    rp = os.path.join(folder, "recipes.json")
    if os.path.exists(rp):
        recipes = {r["id"]: r for r in json.load(open(rp, encoding="utf-8"))}
    wavs = sorted(f for f in os.listdir(folder) if f.lower().endswith(".wav"))
    cards, table = [], []
    for k, name in enumerate(wavs, 1):
        stem = name[:-4]
        x = load(os.path.join(folder, name)).astype(np.float64)
        waveform_png(x, os.path.join(img_dir, stem + "_wave.png"))
        spectrogram_png(x, os.path.join(img_dir, stem + "_spec.png"))
        st = stats(x)
        st["centroid_hz"] = int(centroid(x))
        rc = recipes.get(stem, {})
        table.append((k, stem, rc.get("title", ""), st))
        src = "".join(f"<li>{html.escape(s)}</li>" for s in rc.get("sources", []))
        proc = " &rarr; ".join(html.escape(p) for p in rc.get("processing", []))
        cards.append(f"""
<div class="card" id="c{k}">
 <div class="head"><button onclick="play({k})">&#9654; {k}</button>
  <b>{html.escape(stem)}</b> <span class="t">{html.escape(rc.get('title', ''))}</span>
  <a href="{html.escape(name)}" download>Export WAV</a></div>
 <div class="stats">Duration {st['duration_s']} s &middot; Peak {st['peak_dbfs']} dBFS &middot; RMS {st['rms_dbfs']} dBFS
  &middot; ศูนย์กลางความถี่ {st['centroid_hz']} Hz</div>
 <img src="_preview/{stem}_wave.png"><img src="_preview/{stem}_spec.png">
 <div class="rc"><b>แนวทาง:</b> {html.escape(rc.get('approach', ''))}<br><b>วัตถุดิบ:</b><ul>{src}</ul><b>Processing:</b> {proc}</div>
 <audio id="a{k}" src="{html.escape(name)}" preload="auto"></audio>
</div>""")
    rows = "".join(f"<tr><td>{k}</td><td>{html.escape(s)}</td><td>{html.escape(t)}</td><td>{st['duration_s']}</td>"
                   f"<td>{st['peak_dbfs']}</td><td>{st['rms_dbfs']}</td><td>{st['centroid_hz']}</td></tr>" for k, s, t, st in table)
    page = f"""<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><title>Preview: {html.escape(os.path.basename(folder))}</title>
<style>body{{background:#111318;color:#dde;font-family:Segoe UI,Tahoma,sans-serif;margin:20px}}
.card{{background:#1b1e27;border:1px solid #333a4a;border-radius:8px;padding:12px;margin:12px 0;max-width:1180px}}
.vol{{position:sticky;top:0;background:#111318;padding:10px 0;font-size:16px;z-index:9}} #vol{{width:260px;vertical-align:middle}}
.card.on{{border-color:#7cc4ff}} .head{{display:flex;gap:12px;align-items:center}} .t{{color:#9ab}}
button{{background:#2d6cdf;color:#fff;border:0;border-radius:6px;padding:6px 14px;font-size:15px;cursor:pointer}}
a{{color:#7cc4ff;margin-left:auto}} img{{margin:8px 8px 0 0;border:1px solid #333a4a}} .stats{{color:#bcd;margin:6px 0}}
.rc{{font-size:13px;color:#aab}} ul{{margin:2px 0 4px 18px;padding:0}} table{{border-collapse:collapse}} td,th{{border:1px solid #333a4a;padding:4px 8px}}</style>
</head><body><h2>{html.escape(os.path.basename(folder))}: เปรียบเทียบ {len(wavs)} แบบ</h2>
<p>กดปุ่ม &#9654; หรือกดเลข 1-{len(wavs)} บนคีย์บอร์ดเพื่อฟัง (กดแบบอื่นจะหยุดอันเดิมทันที, A/B ได้เร็ว) ·
Spectrogram: แกนตั้ง log 60 Hz-16 kHz, ช่วง 80 dB · เส้นขีดใต้ waveform = ทุก 100 ms</p>
<div class="vol">&#128264; ระดับเสียง <input id="vol" type="range" min="0" max="100" value="20" oninput="setVol()"> <span id="vv">20%</span></div>
<table><tr><th>#</th><th>ไฟล์</th><th>แนว</th><th>Duration s</th><th>Peak dBFS</th><th>RMS dBFS</th><th>Centroid Hz</th></tr>{rows}</table>
{''.join(cards)}
<script>let cur=null;
function setVol(){{const v=document.getElementById('vol').value;document.getElementById('vv').textContent=v+'%';
localStorage.setItem('aeVol',v);document.querySelectorAll('audio').forEach(a=>a.volume=(v/100)**2)}}
(function(){{const v=localStorage.getItem('aeVol');if(v!==null)document.getElementById('vol').value=v;setVol()}})();function play(k){{if(cur){{cur.pause();cur.currentTime=0;document.getElementById('c'+cur.id.slice(1)).classList.remove('on')}}
cur=document.getElementById('a'+k);cur.currentTime=0;cur.play();document.getElementById('c'+k).classList.add('on')}}
document.addEventListener('keydown',e=>{{const k=parseInt(e.key);if(k>=1&&k<={len(wavs)})play(k)}});</script></body></html>"""
    out = os.path.join(folder, "preview.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    for k, s, t, st in table:
        print(k, s, st)
    print("preview", out)
    return out


if __name__ == "__main__":
    p = main(sys.argv[1] if len(sys.argv) > 1 else "output/buff_activation_v6")
    if "--open" in sys.argv:
        webbrowser.open("file:///" + p.replace("\\", "/"))
