# Progress

## Done

- Development environment, Git and Git LFS.
- Mobile-first foundation: renderer, quality presets, Android settings, plugin cleanup, terminal build script and test map.

## Checked on 2026-12-24

| Check | Result |
|---|---|
| Editor opens the project and `L_DevRender`, with no errors | Pass |
| Play In Editor | Pass |
| Unreal MCP after the plugin changes | Pass |
| Android preview: Vulkan Low, Medium and High, OpenGL High | Pass; each preset applies different settings |
| Plugin list resolves for the Android game and the Windows editor | Pass |
| `Set-BuildEnv.ps1`, including wrong Java and missing paths | Pass |
| Turnkey SDK check for Android and Win64, using that script | Valid |

## Not checked

- Cooking, packaging or running on a phone.
- Frame rate, memory use, heat and battery on any phone.
- Which preset real phones receive.
- Display behind camera cutouts, and frame pacing.

## Next

1. Shared instructions for AI agents (`CLAUDE.md`, agents and skills).
2. Settle portrait or landscape; see [open decisions](DECISIONS.md#open).
3. Build a Development APK, run `L_DevRender` on a phone, and record the results in [PERFORMANCE.md](PERFORMANCE.md).
