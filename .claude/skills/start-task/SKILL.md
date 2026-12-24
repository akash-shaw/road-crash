---
name: start-task
description: Plans a change to the game or project before any editing. Finds existing work, defines done, splits work between agents and assigns ownership. Use at the start of every feature, fix, asset or refactor larger than a trivial edit.
---

# Start a task

1. **Outcome.** State in one or two sentences what will be true when this is done. If a game rule is missing from `Docs/GAME_DESIGN.md`, ask the owner now.
2. **State.** Read `Docs/PROGRESS.md`, run `git status -sb`, and open only the documents that `Docs/PROJECT_MAP.md` gives for this kind of task. Leave changes you did not make alone.
3. **Reuse.** Search `Source/`, `Content/` and `Docs/ARCHITECTURE.md` for something that already does part of it.
4. **Done.** Choose the checks from `Docs/TESTING.md` before building anything.
5. **Risks.** Note any new dependency, plugin, permission, paid service or design choice. These need the owner's approval first. Note the phone cost too.
6. **Branch.** Use a short-lived branch for work that may leave `main` unable to open.
7. **Split only if it helps.** Do it yourself unless parts are independent, or a fresh reviewer or a large search would help. The limits are in `Docs/AI_WORKFLOW.md`.

When handing work to an agent, send only this:

```text
Goal:       the result, in one sentence
Own:        exact files and asset folders you may change
Do not:     touch anything else; list known neighbours
Live tools: Unreal Editor yes/no, Blender yes/no
Read:       the two or three documents or files that matter
Check:      the tests to run
Return:     what the agent definition asks for
```

Then do the work, and finish with the `finish-task` skill.
