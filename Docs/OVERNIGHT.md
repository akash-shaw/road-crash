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

- [x] A Stabilize production assets
- [x] B Progression and saving
- [x] C Garage
- [x] D Screens and navigation
- [x] E Level structure
- [x] F Countryside
- [x] G Five levels
- [x] H Weather and night
- [x] I Missions
- [x] J Power-ups and toolbox
- [x] K Endless
- [ ] L Performance
- [x] M Tests and independent QA
- [ ] N Android package and phone checklist

L is done in the editor only. N: the APK is packaged, checked and installed; the checklist is still to be done.

## State on 2026-12-25, 11:00

Everything above is committed locally. Results are in [PROGRESS.md](PROGRESS.md#overnight-content-on-2026-12-25).

The APK is in `Saved/Builds/overnight-content/`, and installed on the phone over the old game. A copy of the phone's saved game is in `Saved/SaveBackups/phone-2026-12-25-1051/`.

**Next action:** measure the five levels on the phone when it is free, about ten minutes, then use the list below. Provisional choices for the owner: prices of 2, 5 and 8 crowns; leaving an endless run counts it; the toolbox works by itself; one kind of weather for each level.

## Phone checklist

Keep the old APKs in `Saved/Builds/baseline/` and `production-assets/`. Install over the old game, do not uninstall it, because that deletes the saved game.

1. Old best scores and settings are still there after the update.
2. All three machines and a skin: look, buy with crowns, choose, play.
3. The five levels from start to finish, by hand. Is each fair, and is the harder one harder?
4. Missions and stars are paid once. Close the game completely, open it: all is kept.
5. Water jet, bumper, magnet; break down with a toolbox and be repaired.
6. Night and rain, indoors and in daylight: are obstacles easy to see?
7. Swipes, Back on every screen, scrolling the level list, sound and vibration.
8. Home button in a run, a phone call, screen off: the run waits, nothing is lost.
9. Airplane mode: start and play.
10. Low, Medium and High; then ten minutes on Medium in level 5. Then unplugged, for battery and heat.
