# Overnight work, from 2026-12-25

The working checklist of the branch `feat/overnight-content`. It exists so that a new session can continue. Delete this page when the branch is merged; lasting facts belong in the other documents.

- Start point: tag `checkpoint/production-assets` (local). Baseline APKs: `Saved/Builds/baseline/`, `Saved/Builds/production-assets/`. Copy of the editor's save: `Saved/SaveBackups/2026-12-25/`.
- Rules: no push, no merge, no phone, one heavy job at a time.

## Design of the work

| Part | Where |
|---|---|
| Level, campaign, missions as data | `Source/RoadCrash/Progress/Campaign.*`; assets in `Content/Core/Campaign` |
| Progress, crowns, purchases as a ledger that cannot pay twice | `Progress/PlayerProgress.*` |
| Save file with a checksum and a second copy | `Progress/SaveStore.*`, owned by `Game/RoadCrashSettings` |
| Patterns, power-ups, toolbox | `Run/TrackGenerator`, `Run/RunSimulation` |
| Environment and weather as data | `Road/EnvironmentDefinition.*`, `Road/WeatherDefinition.*` |
| Screens on a shared style | `UI/` |
| Meshes | `Scripts/blender`, imported by `Scripts/unreal/build_assets.py` |

## Phases

- [ ] A Stabilize production assets
- [ ] B Progression and saving
- [ ] C Garage
- [ ] D Screens and navigation
- [ ] E Level structure
- [ ] F Countryside
- [ ] G Five levels
- [ ] H Weather and night
- [ ] I Missions
- [ ] J Power-ups and toolbox
- [ ] K Endless
- [ ] L Performance
- [ ] M Tests and independent QA
- [ ] N Android package and phone checklist

## State on 2026-12-25, 02:40

Written, nothing committed: C++ for all phases, tests in `Tests/ProgressTest.cpp`, the meshes, icons, sounds, fonts and materials (imported), and the data in `Scripts/unreal/countryside.py`. It compiles as the game target. **Not run yet:** the editor module is not linked, no test has run, nobody has seen the new screens or the new countryside in the game. The editor on this computer still has the old C++ and must not play until step 1 is done.

## Next action

1. Close every Unreal Editor (Live Coding blocks the build), then build `RoadCrashEditor`.
2. Open the editor and run the steps `meshes:SM_Star,SM_Bottle machines environment campaign blueprints map` of `build_assets.py`. Then delete unused old assets, if any.
3. Run the tests, then `capture_play` with `SCREENS`, `LEVELS` and `TOUR`. Look at every picture.
4. Fix, commit phase by phase, update the other documents, QA, performance, package.

## Code review, 2026-12-25

All eight code findings are fixed, not yet run. Prices were lowered to skin 2, Jackrabbit 5, Mammoth 8 (21 crowns of the 28 that can be earned), so that nobody needs every last reward. Leaving an endless run from the pause screen now records it (provisional). Still to do: `ARCHITECTURE.md` and `GAME_DESIGN.md`, after the features have run.
