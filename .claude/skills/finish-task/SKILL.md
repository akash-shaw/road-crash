---
name: finish-task
description: Completes a change properly. Runs the checks, updates project documents, reviews the diff and prepares a safe commit. Use before reporting any project change as done, or when asked to commit or update the documentation.
---

# Finish a task

For the main conversation. A helper agent runs its checks and reports; it does not edit `Docs/` or commit.

1. **Validate.** Run the checks chosen at the start; `Docs/TESTING.md` lists them by type of change. Read the new log errors and warnings.
2. **Review.** Read your own diff. For a substantial change, save it with `git diff > Saved/review.diff` (new files are not in it, so list them) and give it to the `reviewer` agent. Fix what is real and run the affected checks again.
3. **Update knowledge.** Did the change affect any of these? Update that document now. If none applies, change nothing.

   | Changed | Document |
   |---|---|
   | Systems, interfaces, module boundaries, data ownership | `Docs/ARCHITECTURE.md` |
   | Approved game behaviour or requirements | `Docs/GAME_DESIGN.md` |
   | Folders, scripts, where things live | `Docs/PROJECT_MAP.md` |
   | How assets are made, named or imported | `Docs/ASSET_PIPELINE.md` |
   | Rendering, presets, budgets, measurements | `Docs/PERFORMANCE.md` |
   | Build steps or Android settings | `Docs/ANDROID_BUILD.md` |
   | How to test | `Docs/TESTING.md` |
   | A decision, plugin or dependency | `Docs/DECISIONS.md` |
   | Third-party material | `Docs/THIRD_PARTY.md` |
   | Milestone state, known issues, untested items | `Docs/PROGRESS.md` |
   | A mistake agents will repeat | the matching skill or rule |

4. **Check.** Run `python Scripts/check_project.py --all`.
5. **Commit**, if the owner asked for one or approved the work.
   - Stage files by name, then read `git status -sb` and `git diff --cached --stat`. Assets must also appear in `git lfs status` as LFS.
   - Commit assets with the code that needs them. Use the `type: summary` format from `Docs/GIT_WORKFLOW.md`.
   - Do not push. Ask.
6. **Report** what changed, which checks ran and their results, what was not tested, and any decision the owner has to make.
