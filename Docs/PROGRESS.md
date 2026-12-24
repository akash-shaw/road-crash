# Progress

## Done

- Development environment, Git and Git LFS.
- Mobile-first foundation: renderer, quality presets, Android settings, plugin cleanup, terminal build script and test map.
- Portrait orientation and the final package name.
- Setup for AI-assisted development: instructions, agents, skills, automatic checks, standards and budgets.
- C++ foundation: one runtime module, a default game mode without rules, and two automation tests.
- First Development APK, inspected and run on one phone.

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
| C++ editor build and link, with MSVC 14.50.35741 and Windows SDK 10.0.26100 | Pass |
| Automation tests: 2 found, 2 passed | Pass |
| C++ game mode loads in the editor, over MCP and in Play In Editor | Pass |
| Android build, cook and package for ARM64 | Pass |
| APK integrity, package name, portrait, API levels, permissions, debug signing, 16 KB alignment | Pass |
| Nothing Phone (2a), Android 16: install, start, portrait and full screen, rendering, C++ game mode, home and resume, no crash or engine error | Pass |
| 60 FPS on that phone with the High preset, in the test scene | **Missed**, about 52–55 FPS; see [PERFORMANCE.md](PERFORMANCE.md#measurements) |
| Git guard, edit check, permission rules and pre-commit hook, with good and bad input | Pass |

## Not checked

- Touch input, turning the screen off during play, and running with no network. Nothing in the test map reacts to touch.
- Any other phone, a low-end phone, OpenGL ES, and the Low and Medium presets on a phone.
- A Shipping build.
- Heat, battery and frame rate over a long run.
- Which preset other phones receive.
- Display behind camera cutouts, and frame pacing.
- Export settings in [ASSET_PIPELINE.md](ASSET_PIPELINE.md), until the first real asset uses them.
- The performance budgets, which are estimates.
- Agents and skills that need Blender. Blender was closed during the check.
- The Unreal EULA terms for AI tools; see [AI_WORKFLOW.md](AI_WORKFLOW.md#epics-terms-for-ai-tools).

## Known issues

- High is too heavy for the Nothing Phone (2a), which receives it by default.
- The APK contains unused Google Play Games and sign-in libraries that Unreal adds; see [ANDROID_BUILD.md](ANDROID_BUILD.md#google-libraries).
- The Development APK is 141 MB of the 200 MB budget, with almost no game content.
- C++ builds come close to the memory limit of a 16 GB computer. Close other programs first.

## Next

1. Owner: answer the core questions in [GAME_DESIGN.md](GAME_DESIGN.md#open-questions).
2. Compare the Medium preset on the Nothing Phone (2a), then tune High or the preset choice.
3. Test a low-end phone and one that uses OpenGL ES.
