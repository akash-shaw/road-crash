# Architecture

## What exists

One map, a campaign of 35 levels in seven environments, endless mode in each of them and through all of them, and everything from the menu to the result screen. All rules are in C++; Blueprints choose meshes, sounds, icons and numbers.

- The game runs in one map, `/Game/Maps/L_Game`. It holds only `BP_Road`, `BP_Weather`, `BP_RunFeedback` and the screen effects. No level is reopened between runs. Only the environment that is played is loaded, on a journey also the next one.
- Two test maps in `/Game/Dev/Maps`, `L_DevRender` and the busier `L_DevBenchmark`, with placeholder materials in `/Game/Dev/Materials`. They are not in the APK.
- Settings for rendering ([PERFORMANCE.md](PERFORMANCE.md)), Android ([ANDROID_BUILD.md](ANDROID_BUILD.md)) and input ([DECISIONS.md](DECISIONS.md#input)).

### Systems

| System | Lives in | Owns | Announces | Depends on |
|---|---|---|---|---|
| Rules of a run | `Run/RunSimulation`, a plain class | Position, speed, health, water, dust, stars, score, run state | A list of `FRunEvent` | Balance, track |
| Track | `Run/TrackGenerator`, a plain class | Obstacles and collectibles on the road, and the safe lane of each row | A revision number | Balance |
| Balance | `Run/RunBalance`, asset `Core/DA_RunBalance` | Every gameplay number | | |
| Run control | `Game/RoadCrashGameMode`, `Core/BP_GameMode` | The list of machines and the chosen one. The current run. Moves it each frame; start, pause, restart, menu | `OnRunEvent`, `OnRunStateChanged` | Rules, options |
| Levels and missions | `Progress/Campaign`, assets in `Core/Campaign` | What a level, mission and environment are, and what a run is worth | | |
| Progress | `Progress/PlayerProgress`, a plain struct | Stars, crowns, purchases, choices, best results | | Campaign |
| Options and saving | `Game/RoadCrashSettings`, `Progress/SaveStore` | The save file with progress, graphics preset, volume, vibration | `OnChanged` | Progress |
| Input | `Player/RoadCrashPlayerController`, `Player/SwipeDetector` | Swipes and keys. Also puts the screens on the display | | Run control |
| Machines | `Player/MachineDefinition`, assets `DA_Machine_*` | What a machine is: stats, parts, skins | | |
| Machine on screen, camera | `Player/DrillMachine`, `Vehicles/Drill/BP_DrillMachine` | Moving parts, camera | `OnDrillStrike` | Run control (reads), machines |
| Road | `Road/RoadView`, `Road/BP_Road`, `Road/EnvironmentDefinition` | Road, scenery, broken track, items on the road, finish | | Run control (reads) |
| Weather | `Road/WeatherView`, `Environments/BP_Weather`, `Road/WeatherDefinition` | Sun, sky, clouds, rain, and the values in `MPC_Weather` | | Run control (reads) |
| Feedback | `Feedback/RunFeedback`, `Feedback/Haptics`, `VFX/BP_RunFeedback` | Flying bits, dust in the air, fireworks, sound of hits and rewards, vibration | | Run control (reads) |
| Music and air | `Feedback/RunSoundscape`, a component of the feedback actor | Music, the air of the place and the sound of its weather, and when lightning strikes | `OnLightning` of the game mode | Run control (reads), environment, weather |
| Screens | `UI/RunScreens` (which screen is open), `UI/GameScreens`, `UI/PlayScreen`, `UI/GarageScreen`, `UI/ResultScreen`, `UI/RunDisplay`, `UI/ScreenStyle`, `UI/WBP_RunScreens` | All widgets | | Run control, options |

C++ paths are inside `Source/RoadCrash/`, asset paths inside `Content/`.

### How a frame works

1. The game mode moves the run forward in steps of at most 1/60 s, so slow phones play by the same rules.
2. It sends the events of that frame, and the new state if it changed.
3. The machine, road and feedback actors tick after it and read the run. The screens update text only when a number changes.

A pause stops step 1. The engine itself is not paused.

### How machines work

A `UMachineDefinition` asset holds four separate things: **stats**, as factors on `DA_RunBalance`; **parts**, a list of meshes with a place and a kind of motion; **skins**, each a name and one material; and how lively it moves.

- `MakeBalance` applies the factors to a copy of the balance. The rules and the track generator read that copy, so a slower machine also gets more room. A factor of 1 changes nothing.
- `ADrillMachine` builds itself from the parts and animates them by kind: wheel, drill, hammer, drum or water level. Tracks are one link repeated along a closed path. There are no skeletons.
- When a drill strikes, it announces the place, and `ARunFeedback` throws rubble from there.
- The game mode uses the machine and skin saved in the progress. A machine that is only looked at in the garage is shown, but never used for a run.

**A new skin:** paint a row in `Scripts/blender/palette.py`, add it to `PALETTE` and `MACHINES` in `Scripts/unreal/build_assets.py`, and run the steps `palette`, `skins` and `machines`. A [pattern](ASSET_PIPELINE.md#skins-with-a-pattern) is one more small texture. No model or draw call is added.

**A new machine:** model its parts in `Scripts/blender/machines.py`, add its stats and skins to `MACHINES`, and add it to the list in that script. The tests then check its fairness, water supply, size and skins by themselves.

### How the road works

- The machine really drives along +X, with lanes along Y. Positions are 64-bit, and the picture was still exact 1,500 km into a run, so the origin is never shifted.
- `ARoadView` keeps 8 segments of 30 m. Each kind of mesh is one instanced component with a fixed number of instances. When the machine leaves a segment, its instances move to the front. A run creates no actors, components or instances, except while a [journey](#how-a-journey-works) changes its environment.
- Items on the road are two groups of each kind: the nearest few use the full model and cast shadows, and the rest use the simplest LOD. Colour variants are a number for each instance, which moves the material to another row of the palette.
- Collisions are arithmetic in `FRunSimulation`: lanes and lengths against the distance covered in the step. No physics, and no collision shapes on meshes.
- The broken track is a ring of 32 pieces, one for each metre of road. The material `MI_Broken` bends each piece along the path that the drills really took, from two numbers per instance, so that neighbours meet in a curve.
- A `UEnvironmentDefinition` holds everything that belongs to one environment: road, broken road, rubble, dust colours, horizon, looks of the obstacles, ground heights, light for endless mode, and scenery in sections of 30 m. A level gives the order of its sections. A lower preset leaves out small objects. What an environment leaves empty is taken from the countryside.
- Looks never change the rules: an obstacle of an environment must be as large as its collision, and a test checks it.
- The campaign refers to environments softly, so that not all seven are in memory. The menu and the level list load the environment that is chosen in the background.

### How levels and weather work

- `DA_Campaign` lists the environments, and each lists its `ULevelDefinition` assets: track number, length, difficulty, sections with a pattern (mixed, slalom, corridor, crossing, weave, breather) and a favourite obstacle, missions, weather, and order of scenery. An environment without levels is shown as coming later and can never open.
- `ULevelDefinition::ApplyTo` writes a level into the machine's copy of the balance, so the rules need no special cases.
- `AWeatherView` sets the sun, the sky and the parameter collection `MPC_Weather` when a run starts, and blends them for 1.2 s in the tunnel of a journey. Materials read the collection, so any number of objects costs nothing more. Clouds, rain, snow, sand and leaves are instanced meshes, moved by their materials. The amount of dust is the same in every weather.

**A new level:** add it to `LEVELS` in the file of its environment in `Scripts/unreal/layouts/` and run the step `campaign` of `build_assets.py`. The test `RoadCrash.Levels.FairAndSolvable` then checks it with every machine.

**A new environment:** add its ground to `Scripts/blender/terrain.py`, its models to a script of its own beside it, and its sections, light and levels to a file in `Scripts/unreal/layouts/`. Then follow [ASSET_PIPELINE.md](ASSET_PIPELINE.md#rebuilding-the-assets).

### How a journey works

`FJourney` cuts the endless road into stages of 1500 m, each in the next open environment.

1. 700 m before a change, the game mode starts loading the next environment in the background.
2. `ARoadView` has two sets of scenery. It makes the second one while driving, two meshes in each frame. Road segments beyond the change use it as soon as they come into view.
3. The two segments at a change are a tunnel. The track generator keeps rows of obstacles 40 m away from it. When the machine and its camera are inside, the rest changes at once: horizon, obstacles, broken road, rubble and weather.
4. When no segment uses the old set any more, it is taken apart in the same small steps, and the old environment leaves the memory.

The run itself knows nothing of this, so health, water, score, power-ups and difficulty simply go on.

### How progress is saved

- `FPlayerProgress` keeps a list of rewards that were paid. Crowns are what was earned minus what was bought, so nothing can be paid twice.
- `SaveStore` puts a mark and a checksum at the end of the file, and keeps a second copy, which is written first. A damaged file is replaced from the copy and kept as `_Damaged`. If neither can be read, the game says so in the log and starts new, and still keeps the damaged file.
- The save has a version. Files of the first version, with best scores and settings only, are upgraded. Impossible values are corrected while loading.
- It is saved after a run, a purchase or a changed option, never during a run, and written out at once when the app goes to the background. An endless run that is hidden is written as if it had ended, and nothing changes in the game itself, so the run counts if Android closes the app, and is not paid twice if it goes on.

### How the screens work

`URunScreens` keeps a stack of open screens, and Android's back action takes the top one away. Each screen is a class declared in `UI/GameScreens.h`, built in C++ from the parts of `FScreenBuilder` with the fonts, colours and icons of the asset `DA_ScreenStyle`. Screens change only when something happens, and only send wishes to the game mode or the options. The result screen ticks for the few seconds in which its stars, score and rewards arrive.

### How tips work

`FTip` holds the texts and says which run event each explains. `URunDisplay` queues them and shows one at a time. The save remembers which were seen; it is written when the run stops, not in the middle.

### When unused objects are cleared

Unreal does this about once a minute, which took two or three frames on the phone. While a run is going, the game mode asks for a delay each frame, so it happens in a pause or after the run. The road view asks for it during a run when it has cleared away the scenery of an environment: at the start of a run somewhere else, and shortly after a tunnel, where there are no obstacles. After ten minutes without it, it happens in any case. Once begun it may finish, a little in each frame.

### How music follows the game

`URunSoundscape` holds three layers: music, air and weather. The environment asset names its music and air, the weather asset its sound and its thunder. A layer fades from one sound to the next. Music goes on at the next of its four parts after a restart, is quieter in a pause, and is silent while the ending of a run plays.

### The C++ module

`RoadCrash` is the only module. `RoadCrash.Build.cs` lists its dependencies. Each feature has a folder with `.h` and `.cpp` together, and tests are in `Tests/`. Include project headers by their path from the module folder, for example `"Run/RunBalance.h"`. There is no editor module; add one when an editor tool needs it.

### Console commands for testing

Not in Shipping builds. They work in the editor's console, and on a phone through [ADB](PERFORMANCE.md#measuring-on-a-phone).

| Command | Effect |
|---|---|
| `RoadCrash.Start Level`, `Endless`, `Journey`, the id of a level such as `Snow3`, or of an environment such as `ModernCity` for endless mode there, with an optional distance in metres | Starts a run, further along if wanted |
| `RoadCrash.Do Pause`, `Resume`, `Restart`, `Menu`, `Left`, `Right`, `Hide` | The same as the buttons and swipes. `Hide` is what happens when the player leaves the app |
| `RoadCrash.Volume 0 3` | Sets sound and music, from 0 to 3, like the buttons of the settings |
| `RoadCrash.Machine 0` to `4`, with an optional skin number | Changes the machine, for the next run |
| `RoadCrash.Open Play`, `Endless`, `Garage`, `Settings`, `Credits`, `Leave` | Opens a screen |
| `RoadCrash.Give WaterJet`, `Bumper`, `Magnet`, `Toolbox`, `Crowns 12`, `Levels` | Gives a power-up, crowns, or all levels |
| `RoadCrash.Unlocked 1` | Shows the Unlocked edition; set it before play starts |
| `RoadCrash.SaveSlot Test` | Uses another saved game from the next start. Use it for every test, so that the player's own is not touched |
| `RoadCrash.Autoplay 1` | Drives along the safe route, and logs counts and memory each minute |
| `RoadCrash.Invulnerable 1` | Obstacles break without damage |
| `RoadCrash.Water 0` to `100`, `-1` to stop | Holds the water at a value. 0 gives full dust |
| `RoadCrash.Seed 7`, `0` to stop | The same track every time |

## Principles

These apply to everything built from now on.

| Use | For |
|---|---|
| C++ | Game rules, movement, spawning, saving, and anything that runs often |
| Blueprint | Visual presentation, wiring, effects, and classes that set asset references on a C++ parent |
| Data assets | Values that designers tune, and lists of content |
| Widgets | Showing state and sending player actions. No game rules. Layout is built in C++, look is set in the Blueprint |

- **Rules do not depend on presentation.** Game code announces what happened; visuals, sound and UI listen.
- **One owner for each piece of state.** Others read it or ask for a change.
- **Events before Tick.** Where many objects must move every frame, one manager updates them.
- **Reuse actors that repeat during a run**, such as road pieces, instead of spawning and destroying them. Add a pool when something real needs it.
- **Load before the run starts.** Nothing large loads while the player is moving.
- **Build the simple version first.** Add a module, base class, interface or plugin when a second real use appears.
- **No networking layer.** The game is offline.

Dependencies go one way: `Dev` content may use game content, but the game never uses `Dev`. UI and effects may use game code, but game code never uses UI or effects.

## When a system is added

Add a row to [Systems](#systems) in the same task. Places where planned features would connect are in [GAME_DESIGN.md](GAME_DESIGN.md#future-features).
