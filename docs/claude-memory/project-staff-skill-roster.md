---
name: project-staff-skill-roster
description: "Staff (Mage) 11-skill roster, 2026-12-05: arcane/frost cyan, dash skill is an AoE ground-slam ice wave + stun; AoE targets / party buff still defaults"
metadata:
  node_type: memory
  type: project
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T10:50:05.331Z
---

Staff roster proposed + adjusted by the user 2026-12-05 (build ONE skill at a time, Blender preview first - see [[feedback-skill-build-method]]). Colour = arcane / frost cyan, white core ([[feedback-ask-colour-family]]). Range 30, Cast Speed applies (magic). Mage passive theme: magic power, elemental damage, cooldown reduction ([[design-class-skill-structure]]).

Attack (3 single + 3 AoE; exactly ONE dash skill):
1 **Glacial Slam** (AoE r15, THE dash skill, USER CHANGE): dash/blink to the target, staff slams the ground -> ice shockwave, stun 3.5 s (user 2026-12-05, was 2 s).
2 Rime Needle (single, DoT 6 s Frostbite) | 3 Ice Shackle (single, long stun 4 s) | 4 (slot 'single 1') **Aether Orb** (single, plain damage, USER 2026-12-05: charge the spell then fire ONE big energy orb in the class theme; name is my proposal) |
5 Arcane Comet (AoE r15, plain damage) | 6 Blizzard (AoE r15, DoT 6 s).
Buff (pick 1): 7 Arcane Intellect (magic power) | 8 Quickcast (Cast Speed + cooldown reduction) | 9 Mana Surge (MP regen).
Defense (pick 1): 10 Frost Barrier (shield = % max HP, like S&S) | 11 Blink Away (hop back 15 studs + temporary dodge value).

**MAGE RULES (user 2026-12-05, apply to Staff AND Grimoire):** (a) NO dash - mages WARP (teleport/blink) to the target, so Glacial Slam = warp, not dash; (b) EVERY skill has a cast time with a CAST BAR so the Cast Speed stat shortens it; (c) AoE 4 Arcane Comet + 5 Blizzard = placed ground circle like the bow (max 30), AoE 6 Glacial Slam = around the caster after the warp; single slot 1 = charge + one big arcane orb (decided).

**Casting rule (user 2026-12-05):** once a cast starts the player CANNOT MOVE AT ALL until it finishes (movement is locked, not 'cancel on move'). Casting while walking is too strong, so it becomes a CLASS PASSIVE later (Passive Tree, mage line). A stun CANCELS the cast (confirmed by user 2026-12-05) and a cancelled cast does NOT start the cooldown - the cooldown starts only when the cast SUCCEEDS (no MP lost either: decided).

**Mage balance (user 2026-12-05):** mage skills hit HARDER than other classes but pay for it - LONGER cast time and HIGHER MP cost. Draft factors vs the other classes (to tune later): damage x1.3, cast time x1.3 (on top of the cast times in the table), MP cost x1.5.

**Cast animation (user 2026-12-05):** every cast uses the SAME cast-loop animation (staff raised and waved, plays while the cast bar fills; it speeds up with Cast Speed) and ends with a short RELEASE animation when the cast succeeds (e.g. staff thrust forward). Single-target attacks and buffs get only SMALL variations of the release (I design them). Cast Speed must matter a lot for mages.

**Cast times (user 2026-12-05, supersedes my draft):** AoE skills 2.5-3.5 s (draft: Glacial Slam 2.5 / Arcane Comet 3.0 / Blizzard 3.5); single-target a bit faster (Rime Needle 1.0, Ice Shackle 1.8); skill 1 Aether Orb stays 1.3 (user: 'กำลังดี'); buffs ~1.0 and defense (0.8 / 0.4) approved as they are. All before Cast Speed.
**Central stats rule (user 2026-12-05):** every mage number references the CENTRAL stat system (Shared.Items StatOrder / ItemSystem): damage = ATK + MagicDmg % (the % stat Staff/Grimoire use, `Items` line ~373), CastSpeed, CDR, MP. Buffs must feed those stats via temporary multipliers (like Buff_Reduction), never a parallel 'spell power' stat.

**Stun (user 2026-12-05):** Glacial Slam stun is 3.5 s, not 2 s. **Skill theme is NOT the central element system:** see [[feedback-skill-theme-not-element]].

**Decisions 2026-12-05 (answers):** cast-loop animation comes in 3 STYLES (CONFIRMED by user: attack / buff / defense) | skill 8 is named **Temporal Flow** | it KEEPS Cast Speed together with cooldown reduction but the Cast Speed part must stay small (draft +15%, CDR 20%) | a cancelled cast costs NO MP and starts NO cooldown.

**Frost Barrier (user 2026-12-05):** shield value = a % of the caster's MAX MP (the maximum, not the current MP; draft 150%, tune later), via the central `PlayerService.AddShield`; does not drain MP when it absorbs. Draft durations: Frost Barrier shield 8 s, Blink Away dodge 80% for 3 s, buffs 15-20 s (Arcane Intellect 20, Temporal Flow 15, Mana Surge 15).

**AoE size (user 2026-12-05):** every mage AoE (Comet, Blizzard, Glacial Slam; Grimoire too) = radius 15, a bit wider than other classes (their standard is ~10-11).

**Still defaults (user did not answer):** AoE 4/6 land on the target spot (ranged class), Glacial Slam is around the landing point; 
**Party buff (user 2026-12-05):** the Staff party buff = the COOLDOWN REDUCTION buff (my table row 8 Quickcast, whose cooldown-reduction half is the party part; whether Cast Speed stays in it is open). Same numbers as the owner, no stacking ([[project-party-buff-plan]]).
**Why:** user's reply 2026-12-05: "เอาสกิลพุ่งเป็นสกิลหมู่ดีกว่า พุ่งไปแล้วคทากระแทกพื้น เป็นคลื่นน้ำแข็ง แล้วสตั๊น".
**How to apply:** start with skill 1 (Glacial Slam) in Blender; follow [[project-swordshield-skill-roster]] file layout (Config swsSkill-style helper, Shared moves module, server Modules, client FX script).

**Rework 2026-12-08:** look = stacked spell rings + prisms, in game v988 (`StaffReworkClient`, `staff_rework_all.py`), multi-beat attacks; old `StaffSkillClient` disabled. Waiting for the user's test.
