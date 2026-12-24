# Progress

## Done

- Development environment, Git and Git LFS.
- Mobile-first foundation: renderer, quality presets, Android settings, plugin cleanup, terminal build script and test map.
- Portrait orientation and the final package name.
- Setup for AI-assisted development: instructions, agents, skills, automatic checks, standards and budgets.

## Checked on 2026-12-24

| Check | Result |
|---|---|
| Editor opens the project and `L_DevRender`, with no errors | Pass |
| Play In Editor | Pass |
| Unreal MCP after the plugin changes | Pass |
| Unreal loads portrait, the package name and the portrait resolution of each tier | Pass |
| Android preview: Vulkan Low, Medium and High, OpenGL High | Pass; each preset applies different settings |
| Plugin list resolves for the Android game and the Windows editor | Pass |
| `Set-BuildEnv.ps1`, including wrong Java and missing paths | Pass |
| Turnkey SDK check for Android and Win64, using that script | Valid |
| New Claude Code sessions find the project state, load the right rules and choose suitable skills | Pass |
| `finish-task` skill updates the documents; `reviewer` and `qa-tester` agents, the latter in the live editor | Pass |
| Git guard, edit check, permission rules and pre-commit hook, with good and bad input | Pass |

## Not checked

- Cooking, packaging or running on a phone.
- Frame rate, memory use, heat and battery on any phone.
- Which preset real phones receive.
- Display behind camera cutouts, and frame pacing.
- Export settings in [ASSET_PIPELINE.md](ASSET_PIPELINE.md), until the first real asset uses them.
- The performance budgets, which are estimates.
- Agents and skills that need C++ code, an APK, a phone or Blender. Blender was closed during the check.
- The Unreal EULA terms for AI tools; see [AI_WORKFLOW.md](AI_WORKFLOW.md#epics-terms-for-ai-tools).

## Next

1. Owner: answer the core questions in [GAME_DESIGN.md](GAME_DESIGN.md#open-questions).
2. Create the first C++ module, with the `unreal-cpp` skill.
3. Build a Development APK, run `L_DevRender` on a phone, and record the results in [PERFORMANCE.md](PERFORMANCE.md).
