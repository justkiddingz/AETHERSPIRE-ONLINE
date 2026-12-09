---
name: feedback-ui-padding-centered
description: Every menu - text never hugs a border line; checkboxes / small controls centred (box + label as a centred group)
metadata:
  node_type: memory
  type: feedback
  originSessionId: d2f2cf05-1628-44ba-b931-18c3138d0499
  modified: 2026-12-03T09:54:22.070Z
---

User 2026-12-03 (stressed "every menu"): text in UI must never sit tight against a border / box edge, and checkboxes and
similar small controls must be visually CENTRED (content centred in its frame, not pinned to the bottom / left edge).

**Why:** cramped, edge-hugging text and off-centre tick boxes look cheap; the user has complained about overlaps and
edge-hugging labels repeatedly (see [[feedback-ui-text-and-frames]], wardrobe slot names overlapping the swatch).

**How to apply:** every new or changed panel - give bordered text a UIPadding (>= 6 px sides), centre labels in slot
boxes, build tick boxes as a centred horizontal group (UIListLayout HorizontalAlignment Center + VerticalAlignment
Center), lay out relative to the real (UIScale'd) box size, and check a screenshot before showing the user.
Related: [[feedback-ui-gold-buttons]].

**2026-12-09 (user annoyed: "สั่งไปหลายรอบแล้ว"):** text inside a CARD / box is ONE block centred BOTH ways (horizontal + vertical) by default, every line centred. Never pin card text to the top-left with fixed offsets. Build it as a full-size body Frame + UIListLayout (Vertical, HorizontalAlignment Center, VerticalAlignment Center) with centred labels (example: character-select slot cards in `CharacterMenuClient.refreshSelect`). Check this on every new card before showing the user.
