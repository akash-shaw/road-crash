---
name: performance-audit
description: Measures frame time, draw calls, memory, loading and APK size against the project budgets, and finds the biggest cost. Use when something is slow, before accepting an expensive feature, or for a performance check.
---

# Performance audit

Budgets, presets and how to measure are in `Docs/PERFORMANCE.md`.

1. **Fix the conditions.** Same map, camera, preset, build and device for every run. Write them down. Phone numbers count; editor numbers only compare one version with another.
2. **Find the limit.** Compare Game, Draw, RHI and GPU time with `stat unit`. The largest one is the limit, so work on that. On a phone, use `Scripts/phone_benchmark.py`, and compare GPU costs with the frame limit removed, because a phone slows its GPU down when there is time to spare. A phone at exactly 33.3 or 16.7 ms may be waiting for the screen, not slow.
3. **Look closer.**
   - Game thread: `stat game`, then Unreal Insights. Suspect Tick, spawning, collision, garbage collection and widgets.
   - Draw thread: `stat scenerendering`. Suspect too many meshes, materials or shadow casters.
   - GPU: lower the render scale. If it gets faster, pixels are the cost (translucency, materials, resolution); if not, suspect geometry.
   - Memory: `stat memory`, `stat streaming`, and `adb shell dumpsys meminfo com.akashshaw.roadcrash` on the phone.
   - Size: the cooked size report, and the engine's `unreal-trim-measure` skill in `Engine/Extras/AgentTools/Skills/`.
4. **Change one thing** and measure again. Keep it only if the gain is larger than the variation between repeated runs.
5. **Weigh the benefit.** For an expensive feature, compare screenshots with and without it at gameplay distance. If players would not notice, remove it or limit it to High.
6. **Test long enough.** Run for at least ten minutes on a phone; heat lowers the speed.

Report the conditions, before and after numbers, the budget, and what was not measured. Update the measurements table in `Docs/PERFORMANCE.md`, and correct a budget when evidence shows it is wrong. A helper agent returns this to the lead instead.
