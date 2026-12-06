---
name: project-party-buff-plan
description: "Party buff plan (user 2026-12-05): one party-capable buff per class - SS Second Wind, Dagger Shadow Edge (crit), Bow Rapid Nock (attack speed); range 30, party only, party numbers = owner's numbers for now; build later"
metadata:
  node_type: memory
  type: project
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T10:42:48.744Z
---

User 2026-12-05: later, go back and make ONE buff skill per class a PARTY buff.
- Affects only people in the caster's party.
- Range = the bow's long attack range (30 studs, `Config.Weapons.Bow` / [[design-range-standards]]).
- **Chosen skills (user 2026-12-05):** Sword & Shield = Second Wind (heal + max HP) | Dagger = **Shadow Edge** (crit bonus) | Bow = **Rapid Nock** (attack speed) | Staff = the cooldown-reduction buff (Quickcast, user 2026-12-05).
- **Numbers:** party members get the SAME numbers as the buff owner for now; the user will tune the values later ("เดี๋ยวเรามาปรับตัวเลขกันอีกรอบ") - keep them in Config so it is easy.
- Build the effect so it can be applied to a list of players, not only the caster (S&S `targetsFor()` already returns {player}).
- **No stacking (user 2026-12-05):** the same party buff cannot stack. If two players of one class (e.g. two daggers) both cast their party buff, a member only has the LATEST cast; the old one is removed first, always (one slot per buff skill per receiver, newest caster's numbers win).

**Why:** party play; user wants group buffs but not now.
**How to apply:** keep buff application server-side with a target list (caster only today); when parties exist, add party members within 30 studs. See [[project-swordshield-skill-roster]].
