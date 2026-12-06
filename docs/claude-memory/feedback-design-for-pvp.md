---
name: feedback-design-for-pvp
description: "Every combat system (stealth, damage, targeting, aggro, status effects) must be designed for PvP too, not only monsters"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6b342acd-bd0c-47be-a698-f5cd6362b219
  modified: 2026-12-04T16:58:18.101Z
---

User 2026-12-04 (while building Smoke Veil / stealth): "อย่าคำนวนแค่มุม monster นะ คำนวนและทำระบบให้รองรับการ PVP ด้วย".

**Why:** the game will have player-vs-player; a system that only handles monsters (e.g. stealth = monsters drop aggro) becomes an exploit or simply does nothing against players.

**How to apply:** when writing combat code (stealth/vanish, invulnerability, damage, status, targeting, lock-on, hitboxes, AoE), treat "other players" as valid targets and sources: target filters must go through a shared "can X hit/see Y" check (not Enemies-only), stealth must hide from players too (nameplates, lock-on, AoE/target selection), damage-source checks must accept a Player as source, and reveal rules (hit / attack / skill) must apply to PvP hits. Re-check existing code that assumes the attacker or target is a monster.
Related: [[design-class-skill-structure]], [[design-range-standards]].
