---
name: feedback-ui-text-uniform-columns
description: "UI text rule (user 2026-12-09) - one font size per kind of text, long text wraps to a new line (never shrinks), fixed equal columns, bright headers, thin white line between stats"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T06:18:54.082Z
---

Every window / popup (user 2026-12-09, after the blacksmith window looked crowded):
- One text size per kind of text inside a section; if text is too long, add a line (TextWrapped + AutomaticSize Y). Never let UiTextClient shrink labels row by row: give new labels `UiTextKeep` + `UiPadKeep` and set final sizes yourself.
- Stats in fixed columns (name | range | value), the columns lining up on every row, with a thin white line under each stat (white, transparency ~0.88).
- Headers bright and readable, never pale grey. Section colours: BASE gold, PREFIX sky blue, SUFFIX teal (not purple). Stat names stay white. In the craft odds list, the text is plain white + "(prefix)" / "(suffix)".
- Text inside a card / button: 1-3 lines as one block centred vertically (UIListLayout VerticalAlignment Center), icon centred too; title only slightly bigger than its second line (e.g. 17 / 14, not 20 / 13). Mark TextButtons used as cards with UiPadKeep: UiTextClient's automatic UIPadding on a button shifts ALL its children right / down.
- Item popups all use `Shared.ItemTooltip.Fill` (bag, storage, blacksmith); the bag STATUS column follows the same rule.

**Why:** the user found mixed sizes and coloured / grey text tiring to read ("ตาลาย").
**How to apply:** build new UI with these rules and reuse ItemTooltip for anything that shows an item. Related: [[feedback-ui-padding-centered]], [[project-affix-crafting-redesign-plan]]
