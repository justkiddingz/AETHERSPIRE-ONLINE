---
name: feedback-ui-text-and-frames
description: UI text-size standard (UiTextClient 14/16/18/22) and the rejected bronze stats_01-style frames; keep the gold+blue WindowFrame
metadata:
  node_type: memory
  type: feedback
  originSessionId: 583987f5-4663-462b-ab02-37eec91a0386
  modified: 2026-12-02T09:53:17.001Z
---

- Text: user wants bigger text everywhere with ONE standard (2026-12-02). `UiTextClient` maps every ScreenGui text to
  Small 14 / Body 16 / Header 18 / Title 22 and steps down only if it no longer fits. New UI: use these sizes directly.
- Bag Status panel: stat list scrolls; STR / DEX / INT block is pinned and must always stay visible.
- Bronze 9-slice frames in the style of ref/stats_01 (windows, skill slots, buttons) were REJECTED ("ไม่สวย").
  Keep `Shared.WindowFrame` gold edge + blue band. Rejected code parked in `ServerStorage.AssetPreview.Rejected_*`.
- Stat icons: all removed for now (3D set, painted set, and the ref crops all rejected); panel is text-only until the
  user decides a new direction.

**Why:** the user rejected three icon directions and the bronze frames in one session; they prefer to decide art direction themselves.
**How to apply:** don't restyle frames or re-add stat icons unprompted; show samples before any UI art change. Related: [[feedback-ui-gold-buttons]], [[feedback-asset-art-direction]]
