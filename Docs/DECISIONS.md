# Decisions

Why the project is set up the way it is. Rendering choices are explained in [PERFORMANCE.md](PERFORMANCE.md) and Android settings in [ANDROID_BUILD.md](ANDROID_BUILD.md).

## Open

| Decision | Current state | Needed by |
|---|---|---|
| Camera field of view | Unreal's default keeps the vertical angle, so portrait shows a narrow strip of road (a 90° camera shows about 28° across on a 20:9 phone). Choose the angle and the `AspectRatioAxisConstraint` together | With the gameplay camera |
| Minimum Android version | API 26 | Before device testing |

## Product

- Android comes first, and the game is fully playable offline.
- No ads, purchases, accounts or tracking.
- Portrait only, on 2026-12-24. This replaced the landscape placeholder.
- The Android package name is `com.akashshaw.roadcrash`, confirmed on 2026-12-24.

## Plugins

Unreal enables many plugins by default. `RoadCrash.uproject` keeps the editor tools but stops most of them from reaching the game. For Android this cuts enabled plugins from 289 to 132. Many of those left are editor tools that add nothing to a game build.

| Group | Plugins | State |
|---|---|---|
| Used by the game | Niagara, Enhanced Input, ACL animation compression, Android device profiles and media | On by default |
| Development on a phone | Android File Server | On, USB only |
| Editor tools | Unreal MCP and its toolsets, Modeling Tools, Control Rig, IK Rig, Interchange, PCG, Chaos editors, Alembic and glTF, and others | Editor only |
| Not needed | Online subsystems, MetaHuman, Bridge, Paper2D, Resonance Audio, Datasmith content, Google Cloud Messaging, location services, Apple-only plugins, and others | Off |

Consequences:

- Packaging has to compile a game program for this project; see [the first APK build](ANDROID_BUILD.md#the-first-apk-build).
- **To use an editor-only plugin in the game**, for example Control Rig, PCG or Gameplay Cameras at runtime, remove its `TargetAllowList` in `RoadCrash.uproject`. Otherwise it works in the editor and is missing on the phone.
- Google Play Asset Delivery stays available but unused.

## Content folders

Create a folder when its first asset arrives.

| Folder in `Content/` | Contents |
|---|---|
| `Core/` | Game mode, shared data and settings |
| `Characters/`, `Vehicles/` | Meshes, animations and Blueprints, one subfolder each |
| `Road/` | Road segments and markings |
| `Obstacles/`, `Collectibles/` | Things the player hits or picks up |
| `Environments/` | Scenery, one subfolder for each theme |
| `Materials/` | Master materials and textures shared across folders |
| `UI/`, `Audio/`, `VFX/` | Interface, sound and particles |
| `Maps/` | Playable levels |
| `Dev/` | Test maps and placeholders. The game must never depend on it |

Keep an asset's own textures, materials and animations beside it. Blender sources go in `SourceArt/`, using the same folder names.

Name assets with a type prefix: `SM_` static mesh, `SK_` skeletal mesh, `M_` material, `MI_` material instance, `T_` texture, `BP_` Blueprint, `L_` level, `NS_` Niagara system, `WBP_` widget.

## Input

- Unreal's on-screen joysticks are off, because the game will use its own touch controls.
- The mouse acts as a finger, so touch controls can be tested in the editor.
