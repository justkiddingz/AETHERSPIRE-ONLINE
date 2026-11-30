---
name: progress-log-on-command
description: "Only update the progress .md when the user types \"จดความคืบหน้า\"; user clears chat often to save tokens"
metadata:
  node_type: memory
  type: feedback
  originSessionId: df67483f-9fec-40cd-ae6b-a4dd40b42e57
  modified: 2026-11-30T14:13:41.034Z
---

Update [[progress]] (memory/progress.md: what's done + what's in progress + next steps) ONLY when the user types "จดความคืบหน้า" — write what they tell me to note, plus current state. Don't rewrite it after every task otherwise.

**Why:** User (2026-11-30) clears chat frequently to save tokens and relies on that file to resume.
**How to apply:** On "จดความคืบหน้า": rewrite progress.md so a fresh session can resume exactly (files/instances touched, solved numbers, remaining steps). On a fresh session, read progress.md first.
