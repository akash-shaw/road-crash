# Architecture

## What exists

- One C++ runtime module, `RoadCrash`. There is **no gameplay code, Blueprint or UI**.
- Two test maps in `/Game/Dev/Maps`, `L_DevRender` and the busier `L_DevBenchmark`, with placeholder materials in `/Game/Dev/Materials`.
- Settings for rendering ([PERFORMANCE.md](PERFORMANCE.md)), Android ([ANDROID_BUILD.md](ANDROID_BUILD.md)) and input ([DECISIONS.md](DECISIONS.md#input)).

### The C++ module

| Path in `Source/` | Contents |
|---|---|
| `RoadCrash.Target.cs`, `RoadCrashEditor.Target.cs` | Build targets for the game and for the editor |
| `RoadCrash/RoadCrash.Build.cs` | Module dependencies: `Core`, `CoreUObject` and `Engine`. Add others when code uses them |
| `RoadCrash/RoadCrash.h`, `.cpp` | Module start and the `LogRoadCrash` log category |
| `RoadCrash/Game/` | `ARoadCrashGameMode`, the default game mode. It holds no rules yet; Blueprints can extend it |
| `RoadCrash/Tests/` | Automation tests |

Add a folder beside `Game/` for each feature, with `.h` and `.cpp` together. Include project headers by their path from the module folder, for example `"Game/RoadCrashGameMode.h"`. There is no editor module; add one when an editor tool needs it.

## Principles

These apply to everything built from now on.

| Use | For |
|---|---|
| C++ | Game rules, movement, spawning, saving, and anything that runs often |
| Blueprint | Visual presentation, wiring, effects, and classes that set asset references on a C++ parent |
| Data assets | Values that designers tune, and lists of content |
| Widgets | Showing state and sending player actions. No game rules |

- **Rules do not depend on presentation.** Game code announces what happened; visuals, sound and UI listen.
- **One owner for each piece of state.** Others read it or ask for a change.
- **Events before Tick.** Where many objects must move every frame, one manager updates them.
- **Reuse actors that repeat during a run**, such as road pieces, instead of spawning and destroying them. Add a pool when something real needs it.
- **Load before the run starts.** Nothing large loads while the player is moving.
- **Build the simple version first.** Add a module, base class, interface or plugin when a second real use appears.
- **No networking layer.** The game is offline.

Dependencies go one way: `Dev` content may use game content, but the game never uses `Dev`. UI and effects may use game code, but game code never uses UI or effects.

## Proposed

Not built and not approved. Confirm each part when its task starts.

- Built-in Unreal framework classes and subsystems for game flow and saving, instead of a custom framework.

Gameplay systems are not listed, because the [game design](GAME_DESIGN.md#open-questions) is still open.

## When a system is added

Add a row here in the same task:

| System | Lives in | Owns | Announces | Depends on |
|---|---|---|---|---|
