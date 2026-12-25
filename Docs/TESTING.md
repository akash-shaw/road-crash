# Testing

Run the smallest set of checks that could show the change is wrong. Do not build an APK for every change.

## What to run

| Change | Checks |
|---|---|
| Documents, scripts, agent files | `python Scripts/check_project.py --all`. Run a changed script once, including a case that should fail |
| Config | The same check, an editor restart with no new errors, and the value read back in the editor |
| C++ logic | Compile, then its automation tests |
| C++ or Blueprint gameplay | The above, then a Play In Editor smoke test |
| Blueprint | Compiles with no warnings, then a smoke test |
| Model, texture, animation | The list in [ASSET_PIPELINE.md](ASSET_PIPELINE.md#before-an-asset-is-finished) |
| Material, lighting, effect | Android preview at Low and High, with screenshots |
| UI or input | Screenshots at three portrait shapes, and every control used |
| Plugins, modules, packaging, permissions, renderer | Android build, install and phone test |
| Anything that could cost a lot | A before and after measurement; see [PERFORMANCE.md](PERFORMANCE.md#measurements) |

A **milestone** needs all automation tests, a smoke test, and a phone run on Low and on the best preset the phone supports.

## The checks

- **Automation tests:** in `Source/RoadCrash/Tests/`, named `RoadCrash.<Area>.<Case>`. Use them for rules that can be tested without a level. In an open editor, use the Automation tab or its MCP toolset. Without one, in PowerShell:

  ```powershell
  .\Scripts\Set-BuildEnv.ps1
  & "$env:UE_ROOT\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\RoadCrash.uproject" -AgentMode -nullrhi -ExitTimeout=600 "-ExecCmds=Automation RunTests RoadCrash; Quit"
  ```

  The exit code alone is not proof. Confirm in `Saved/Logs/RoadCrash.log` that `Found N automation tests` shows the expected number and each has `Result={Success}`; zero tests is not a pass.
- **What the gameplay tests cover:** movement, swipes, health, water, score, track fairness on many seeds, recycling, the states of a run, every machine: its fairness, water supply, parts, skins and size, every level with every machine, half an hour of endless and journey, the tunnels of a journey, every environment: complete, different, and its obstacles as large as their collision, unlocking, rewards, missions, purchases, power-ups, and saving with damaged, old and half-written files. All run without a level. They play whole runs, so a change to the balance can fail them on purpose: read the message before changing a test. They read `DA_RunBalance` through `BP_GameMode`, so they check the values the game ships with. **Validate Assets** on that asset is a quicker check of its speed, sight and lane rules.
- **Pictures:** `Scripts/unreal/capture_play.py` plays fixed moments by itself and saves them, so a change can be compared with the state before it. It has a saved game of its own, `Capture`. `SCREENS` with `window=(450, 1000)` shows every screen in portrait; the top of the script says how to start it.
- **Tests that never start:** an editor behind another window runs at about 3 FPS. Switch off **Use Less CPU when in Background** for the session.
- **Sound:** scripts check loudness, seams and spectrum only. A person has to listen.
- **Functional tests:** Functional Test actors in maps under `Content/Dev/Maps/`, for behaviour that needs a world.
- **Long session:** `RoadCrash.Autoplay 1`, `RoadCrash.Invulnerable 1`, `RoadCrash.Start Journey` and `slomo 6` pass all seven environments twice in about two and a half minutes. The log then has the actors, objects and memory for each minute of the game. They must not climb from lap to lap.
- **Size of a scene:** Unreal's counters leave out instances that the GPU culls. Count the instances times the triangles of their LOD instead, and compare with an environment that was measured on a phone.
- **Smoke test:** start Play In Editor in a portrait window, play the affected part for a minute (the [test commands](ARCHITECTURE.md#console-commands-for-testing) help), restart it, stop, and read the log for new errors and warnings.
- **Regression test:** when a bug is fixed, add an automation or functional test that fails without the fix, if it can be automated.
- **Android preview** shows appearance only. It says nothing about speed.
- **Phone test:** the steps are in the `android-build` skill in `.claude/skills/`.
- **Phone performance:** use `Scripts/phone_benchmark.py`; see [PERFORMANCE.md](PERFORMANCE.md#measuring-on-a-phone).
- **Interruptions on a phone:** in the middle of a run, press Home and come back after a few seconds and after 90, switch quickly eight times, let Android end the app (`adb shell am kill`), and start again. The run must be paused at the same metre, use no processor time in the background, and lose no saved progress. A call during a run is a test by hand.
- **Shipping builds** have no console and no recorder. Play them by touch, and read frame times from `dumpsys SurfaceFlinger --timestats` and memory from `dumpsys meminfo`.
- **Wide screens:** look at every card in a 720×960 window. Settings and the result of a level with three rewards are the longest.
- **Offline start:** with the owner's agreement, turn on airplane mode, start the game, confirm that it draws and that the log has no errors, then turn airplane mode off again at once:

  ```powershell
  adb shell cmd connectivity airplane-mode enable
  adb shell cmd connectivity airplane-mode disable
  ```

## Definition of done

A task is finished when:

1. The requested scope works, with nothing extra added.
2. The checks above ran, and their real results are reported.
3. Regressions it caused are fixed.
4. Its cost on a phone was considered, and measured if it could be large.
5. No secrets, unapproved dependencies or unlicensed material were added.
6. The documents match the project.
7. The Git changes were reviewed.
8. Limits and untested parts are stated plainly.

Never write that a test passed unless it ran and passed.
