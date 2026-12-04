---
name: feedback-buff-emblem-height
description: STANDARD - every buff's cast emblem copies the Hawk Eye FRAME (3 turning rings + mist/sparks, faces camera) at feet + 10.6 studs
metadata:
  type: feedback
---

User 2026-12-04 (B2 Rapid Nock): "ตำแหน่งความสูงให้เท่าบัฟอันก่อนหน้านี้นะ จดไว้เป็นมาตรฐาน", then, when I shipped the emblem
WITHOUT rings: "แล้ววงกลมหายไปไหน ฉันบอกละว่าให้อิงจากบัฟอันก่อนเป็นมาตรฐาน?? จำได้ไหม".
"The previous buff is the standard" means the WHOLE Hawk Eye emblem frame, not just its height:
- emblem centre at **feet + 10.6 studs** (above the HP nameplate), faces the camera (reads front + back)
- **3 turning rings** round it: outer full circle (SKY, r 1.75) + 2 half circles (WHITE r 1.52, BLUE r 1.32) turning opposite ways
- misty light + drifting sparks + deep-blue haze round it; pop with overshoot at the strike, hold, then break up / leave
- only the CENTRE SHAPE changes per buff and must say what the buff does (B1 hawk = sight, B2 twin arrows + speed lines = fast)

**Why:** buffs must read as one family; I forgot the rings once and the user was annoyed.
**How to apply:** every buff of every weapon. Code: BowSkillClient vArc/placeVArc/softEmitter (Hawk Eye block, copied in the
Rapid Nock block). Blender previews: BUFF_EMBLEM_Y = 10.6 (rapid_emblem.py). Still no PERMANENT overhead badges
([[feedback-no-overhead-buff-icons]]): the lasting buff shows in the HUD buff bar.

**HUD buff icon = render of the SAME emblem (user 2026-12-04 "เอาที่เป็นบนหัวมาทำเป็น icon เลย"):** centre shape + the 3 rings
+ deep-blue haze, near-frontal ortho Cycles render (`Assets/Blender/scripts/bow_buff_icons_3d.py` -> `tools/icons/buff_icons_crop.py`
-> `Assets/Icons/Buffs/Bow/game/`), ids in BuffBarClient DEFS `img` (HawkEye 109968386585676, RapidNock 103770229380989).
Every new buff (any weapon) gets its icon this way, no emoji.

**Frame is THEMED PER WEAPON (user 2026-12-04, dagger buffs: "วงกลมเปลี่ยนหน่อยให้เอาธีมของ dagger", approved "ได้"):** keep the
3-layer structure (outer r1.75 / middle r1.52 / inner r1.32, middle + inner turning opposite ways, mist, feet + 10.6) but cut the
layers from that weapon's shapes. Bow = plain sky/white/blue rings. Dagger = 8 slash slivers (outer) + 2 karambit blades (middle)
+ 3 claw rakes (inner), lilac / white / violet (`dagger_emblems.py` frame_outer/mid/inner). Next weapons: design their own frame.
Dagger buffs IN GAME 2026-12-04: Assets.FX.DaggerBuffEmblems.<SkillId> (asset 127138199978774, parts Core/Aura/Ring* + attr Off),
DaggerSkillClient.Skills `buffEmblem()` called from IMPACT.ShadowEdge/PhantomTempo/ShadowDance; THIN shadow smoke round it (user: smoke is
cool but "จางๆ" -> smoke(..., thin 0.8)); saturated violets (pale neon washed out to white on the sky). Emblem must face the camera with
CFrame.lookAt(c, c + fwd) (lookAt away showed the mesh MIRRORED). HUD icons: ShadowEdge 134445807586945, PhantomTempo 113791322843319,
ShadowDance 97667144238886 (dagger_buff_icons_3d.py -> tools/icons/buff_icons_crop.py Dagger).
