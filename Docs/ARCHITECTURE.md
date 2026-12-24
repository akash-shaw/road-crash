# Architecture

## What exists

- A Blueprint-only Unreal project. There is **no C++ module, gameplay code, Blueprint or UI**.
- One test map, `/Game/Dev/Maps/L_DevRender`, with placeholder materials in `/Game/Dev/Materials`.
- Settings for rendering ([PERFORMANCE.md](PERFORMANCE.md)), Android ([ANDROID_BUILD.md](ANDROID_BUILD.md)) and input ([DECISIONS.md](DECISIONS.md#input)).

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

- One runtime module, `Source/RoadCrash`, with a folder for each feature and a `Tests` folder. No separate editor module until an editor tool is needed.
- Built-in Unreal framework classes and subsystems for game flow and saving, instead of a custom framework.

Gameplay systems are not listed, because the [game design](GAME_DESIGN.md#open-questions) is still open.

## When a system is added

Add a row here in the same task:

| System | Lives in | Owns | Announces | Depends on |
|---|---|---|---|---|
