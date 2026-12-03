---
name: feedback-npc-standard
description: "Town NPC standard - player's round head (never a sharp cube), hologram name, click/E talk at sword range"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d2f2cf05-1628-44ba-b931-18c3138d0499
  modified: 2026-12-03T03:04:20.311Z
---

Every NPC uses the PLAYER character's head: the bevelled RoundHead (Assets.Character.RoundHead, mesh
rbxassetid://111432958579224, Blender Assets/Blender/Character/RoundHead.glb) + the game's face_gen faces. Never a sharp cube.
User 2026-12-03: "หน้า npc มันเหลี่ยม ทำให้มันเหมือนหน้าตัวละครเรา ใช้เป็นมาตรฐานเลย".

**Why:** NPCs must look like the same species as the player; the sharp BlockHead cube looked off.
**How to apply:**
- Blender: `town_npcs.py` `round_head_vf()` builds the head from RoundHead.glb.
- In Roblox: swap the exported head piece for a clone of Assets.Character.RoundHead, keeping its attributes.
- Every NPC also gets:
  - a name hologram above the head (Root.NameHologram: name + "< role >", in the NPC's colour, StudsOffset y 4.7, 170×52),
  - talk by clicking the hologram (walks into range) or pressing E (ProximityPrompt NpcTalk, Config.Npc.InteractRange 6 ≈ sword reach),
  - its menu, which starts as an empty window (NpcInteractClient).
- Idle animation runs client-side via Shared.NpcIdles + NpcIdleClient.

Related: [[feedback-gear-design]], [[feedback-ui-click-through]]
