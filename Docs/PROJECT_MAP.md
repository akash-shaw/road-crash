# Project map

Where things are, and which document to trust. Open only what the task needs.

## Documents

Each kind of fact has one home. Other files link to it.

| Document | Home for |
|---|---|
| [PROGRESS.md](PROGRESS.md) | What is done, checked, not checked and next |
| [GAME_DESIGN.md](GAME_DESIGN.md) | Approved game requirements, art direction and open design questions |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Systems, boundaries and engineering principles |
| [DECISIONS.md](DECISIONS.md) | Technical decisions, plugins, and decisions still open |
| [ASSET_PIPELINE.md](ASSET_PIPELINE.md) | Blender to Unreal standards, naming and asset checks |
| [PERFORMANCE.md](PERFORMANCE.md) | Renderer, presets, budgets and measurements |
| [ANDROID_BUILD.md](ANDROID_BUILD.md) | Android settings, terminal setup and APK builds |
| [TESTING.md](TESTING.md) | Which tests to run, and the definition of done |
| [GIT_WORKFLOW.md](GIT_WORKFLOW.md) | Git, LFS, locking, commits and secrets |
| [AI_WORKFLOW.md](AI_WORKFLOW.md) | Agents, skills, MCP, hooks and limits on heavy work |
| [README](../README.md) | Tools to install and how to get the project |

`Docs/THIRD_PARTY.md` will list outside assets and code with their licences. It is created with the first one.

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
| `SourceArt/` | Blender files, and the sound and image files made for the game |
| `Saved/` | Logs, builds and scratch output. Ignored by Git |
| `.claude/`, `CLAUDE.md`, `.mcp.json` | Setup for Claude Code |

## Scripts

| Script | Use |
|---|---|
| `Scripts/Set-BuildEnv.ps1` | Prepares one PowerShell window for Android and engine commands |
| `Scripts/Test-MachineReady.ps1` | Says whether there is enough memory and disk space for a heavy task |
| `Scripts/phone_benchmark.py` | Measures frame rate, frame times, memory and heat on a connected phone; see [PERFORMANCE.md](PERFORMANCE.md#measuring-on-a-phone) |
| `Scripts/phone_heat_test.sh` | Runs on the phone by itself, also without a cable, and compares power, heat and frame times at 120 and 60 Hz; see [PERFORMANCE.md](PERFORMANCE.md#heat-and-battery) |
| `Scripts/blender/` | Build the `.blend` files and `.fbx` exports; see [ASSET_PIPELINE.md](ASSET_PIPELINE.md#rebuilding-the-prototype-assets) |
| `Scripts/make_audio_and_icons.py` | Computes the sounds, icons and surface texture |
| `Scripts/unreal/build_slice_assets.py` | Imports all of these and builds materials, Blueprints and `L_Game`, inside the editor |
| `Scripts/check_project.py` | Checks secrets, generated files, LFS, JSON, `.ini` files and document links |
| `Scripts/git-hooks/pre-commit` | Runs the checks on each commit, once copied into `.git/hooks` |

## Content folders

| Folder in `Content/` | Contents |
|---|---|
| `Maps/` | `L_Game`, the only map of the game |
| `Core/` | `DA_RunBalance` (all gameplay numbers), `BP_GameMode`, `BP_PlayerController`, input actions in `Input/` |
| `Vehicles/Drill/` | The machine's parts and `BP_DrillMachine` |
| `Road/` | Road segment, broken pieces, finish arch, `BP_Road` |
| `Obstacles/`, `Collectibles/` | Things the player hits or picks up |
| `Environments/Countryside/` | Scenery. One subfolder for each theme |
| `Materials/` | `M_Stylized`, its instances, sky, blob shadow, the shared surface texture |
| `UI/`, `Audio/`, `VFX/` | Screens and icons, sounds, flying bits and `BP_RunFeedback` |
| `Dev/` | Test maps and placeholders. The game must never depend on it |

Keep an asset's own textures, materials and animations beside it. Create a folder when its first asset arrives.
