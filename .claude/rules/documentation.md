---
paths:
  - "Docs/**"
  - "README.md"
  - "CLAUDE.md"
  - ".claude/**"
---

# Documentation rules

- Each fact has one home, listed in `Docs/PROJECT_MAP.md`. Link to it; do not repeat it. A new document needs a line in the map.
- Describe what exists. Mark plans as **Proposed**, and unmeasured numbers as provisional.
- `GAME_DESIGN.md` holds only what the owner approved. Put gaps under its open questions.
- When a decision changes, say in `DECISIONS.md` what it replaces and when.
- Keep `PROGRESS.md` to current facts: done, checked, not checked, next. No diary, logs or reasoning.
- Write plainly for a developer who is new to the project. Delete stale text instead of adding to it.
- `CLAUDE.md` is loaded into every session and every subagent. Keep it under about 1,500 tokens. Agent and skill descriptions are always loaded too, so keep them short.
