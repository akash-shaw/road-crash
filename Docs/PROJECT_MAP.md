# Project map

Where things are, and which document to trust. Open only what the task needs.

## Documents

Each kind of fact has one home. Other files link to it.

| Document | Home for |
|---|---|
| [PROGRESS.md](PROGRESS.md) | What is done, checked, not checked and next |
| [GAME_DESIGN.md](GAME_DESIGN.md) | Approved game requirements, provisional defaults and open design questions |
| [ART_DIRECTION.md](ART_DIRECTION.md) | How everything looks: shapes, colours, machines, effects |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Systems, boundaries and engineering principles |
| [DECISIONS.md](DECISIONS.md) | Technical decisions, plugins, and decisions still open |
| [ASSET_PIPELINE.md](ASSET_PIPELINE.md) | Blender to Unreal standards, naming and asset checks |
| [PERFORMANCE.md](PERFORMANCE.md) | Renderer, presets, budgets and measurements |
| [ANDROID_BUILD.md](ANDROID_BUILD.md) | Android settings, terminal setup and APK builds |
| [RELEASE.md](RELEASE.md) | Editions, signing, release builds, publishing, phones to test |
| [TESTING.md](TESTING.md) | Which tests to run, and the definition of done |
| [GIT_WORKFLOW.md](GIT_WORKFLOW.md) | Git, LFS, locking, commits and secrets |
| [AI_WORKFLOW.md](AI_WORKFLOW.md) | Agents, skills, MCP, hooks and limits on heavy work |
| [THIRD_PARTY.md](THIRD_PARTY.md) | Outside assets and their licences |
| [README](../README.md) | For players and new developers: features, installing, limitations, tools |
| [PRIVACY](../PRIVACY.md) | What the game stores |

## Project files

| Path | Contents |
|---|---|
| `RoadCrash.uproject` | Plugins, and which are for the editor only |
| `Config/DefaultEngine.ini` | Renderer, startup map, Android settings |
| `Config/DefaultDeviceProfiles.ini` | Resolution and frame pacing for each phone tier |
| `Config/Android/AndroidScalability.ini` | What Low, Medium and High change |
| `Config/DefaultGame.ini` | Project name and packaging |
| `Config/DefaultInput.ini` | Input settings |
| `Config/UserEngine.ini` | Private to each computer. Never read, print or commit it |
| `Source/` | C++ code, described in [ARCHITECTURE.md](ARCHITECTURE.md#the-c-module). Tests in `Source/RoadCrash/Tests/` |
| `SourceArt/` | Blender files, and the sound and image files made for the game. Logo, icon, key art and store pictures are in `Branding/` |
| `Build/Android/res/` | App icon and splash screen, made by `make_pictures.py`, and the rules that keep saved games out of backups |
| `Build/Editions/` | What the Unlocked edition replaces while it is packaged |
| `Saved/` | Logs, builds and scratch output. Ignored by Git |
| `.claude/`, `CLAUDE.md`, `.mcp.json` | Setup for Claude Code |

## Scripts

| Script | Use |
|---|---|
| `Scripts/Set-BuildEnv.ps1` | Prepares one PowerShell window for Android and engine commands |
| `Scripts/Test-MachineReady.ps1` | Says whether there is enough memory and disk space for a heavy task |
| `Scripts/Package-Android.ps1` | Makes Development, Shipping and test APKs |
| `Scripts/Build-Release.ps1` | Builds, signs and checks both release editions; see [RELEASE.md](RELEASE.md) |
| `Scripts/New-SigningKey.ps1` | Makes the permanent signing key, once |
| `Scripts/check_apk.py` | Checks finished release APKs and writes their checksums |
| `Scripts/phone_benchmark.py` | Measures frame rate, frame times, memory and heat on a connected phone; see [PERFORMANCE.md](PERFORMANCE.md#measuring-on-a-phone) |
| `Scripts/phone_heat_test.sh` | Runs on the phone by itself, also without a cable, and compares power, heat and frame times at 120 and 60 Hz; see [PERFORMANCE.md](PERFORMANCE.md#heat-and-battery) |
| `Scripts/blender/` | Build the `.blend` files and `.fbx` exports; see [ASSET_PIPELINE.md](ASSET_PIPELINE.md#rebuilding-the-assets) |
| `Scripts/make_pictures.py` | Draws icons, logo, app icon, splash screen, skin patterns and surface textures, and puts captions on store pictures |
| `Scripts/audio/` | Computes all sounds and composes the music; see [ASSET_PIPELINE.md](ASSET_PIPELINE.md#sound-and-music) |
| `Scripts/unreal/store_pictures.py` | Takes the postcards, key art and store pictures from the running game |
| `Scripts/unreal/build_assets.py` | Imports all of these and builds materials, machines, Blueprints and `L_Game`, inside the editor |
| `Scripts/unreal/layouts/` | The data of the seven environments, one file for each: scenery, weather, levels and missions. `build_assets.py` reads them, and Blender uses them for its previews |
| `Scripts/unreal/capture_play.py` | Plays by itself inside the editor and saves pictures, for comparing before and after |
| `Scripts/check_project.py` | Checks secrets, generated files, LFS, JSON, `.ini` files and document links |
| `Scripts/git-hooks/pre-commit` | Runs the checks on each commit, once copied into `.git/hooks` |

## Content folders

| Folder in `Content/` | Contents |
|---|---|
| `Maps/` | `L_Game`, the only map of the game |
| `Core/` | `DA_RunBalance` (all gameplay numbers), `BP_GameMode`, `BP_PlayerController`, input actions in `Input/`, levels in `Campaign/` |
| `Vehicles/Badger/`, `Jackrabbit/`, `Mammoth/`, `Camel/`, `Rhino/` | Parts, skins and the `DA_Machine_*` asset of each machine |
| `Vehicles/Drill/` | `BP_DrillMachine`, which shows any of them |
| `Road/` | Road segment, broken pieces, finish arch, `BP_Road` |
| `Obstacles/`, `Collectibles/` | Things the player hits or picks up |
| `Environments/` | `BP_Weather`, the kinds of weather in `Weather/`, and one folder for each environment, with its `DA_` asset, road, scenery and obstacles |
| `Licences/` | Licence texts that go into the APK |
| `Materials/` | `M_Palette` with `T_Palette`, `M_Stylized`, shared instances, sky, blob shadow, the shared surface texture |
| `UI/`, `Audio/`, `VFX/` | Screens and icons, sounds, flying bits and `BP_RunFeedback` |
| `Dev/` | Test maps and placeholders. The game must never depend on it |

Keep an asset's own textures, materials and animations beside it. Create a folder when its first asset arrives.
