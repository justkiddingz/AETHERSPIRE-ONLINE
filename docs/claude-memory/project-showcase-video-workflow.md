---
name: project-showcase-video-workflow
description: "How the TikTok showcase clips (day + night, 15 s, 9:16) were captured from Studio Play and assembled; files and known limits"
metadata:
  node_type: memory
  type: project
  originSessionId: 5c662b0a-72f5-4283-b16c-5507054cdb9c
  modified: 2026-12-10T18:20:52.977Z
---

2026-12-11: first showcase cuts `Assets/Showcase/aetherspire_showcase_day_v1.mp4` and `..._night_v1.mp4` (1080x1920, 30 fps, 15.1 s, no audio). Raw shots in `Assets/Showcase/raw_day|raw_night/` (A village, B Floor 1 trail, C slime, D bears, E Mossback boss + title).

**How:** Studio Play, server hides character + anchors it near the camera (streaming); client Scriptable camera via BindToRenderStep, HUD hidden (ScreenGuis off, Minimap/ShopBoostBuffs destroyed, billboards off, pet hidden). Day/night: server sets workspace attribute `DayCycleStart` via `DayNight.ElapsedForClock(h)` (13 = day, 22 = night). `video_capture` start/stop around the camera move, then `tools/showcase/clip_tools.py` (centre-crop 9:16 + upscale, crossfade, title) and `build_cut.py` (cv2 mp4v, no ffmpeg).

**Why / limits:** Studio window is landscape, so the 9:16 picture is a 432x768 crop upscaled (soft). No audio yet. Boss is small in frame (arena is wide).

**How to apply:** reuse these tools for new cuts; keep camera moves runtime-only, never edit the map.
