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

## Input

- Unreal's on-screen joysticks are off, because the game will use its own touch controls.
- The mouse acts as a finger, so touch controls can be tested in the editor.

## AI-assisted development

Decided on 2026-12-24. How it works is in [AI_WORKFLOW.md](AI_WORKFLOW.md).

- **A few broad agents instead of one for every job title.** Each agent's description is loaded into every session, and overlapping agents compete for the same files. Design, documentation, Git and integration stay with the main conversation, because they need the whole picture.
- **Subagents, not agent teams.** Agent teams are experimental and cost more, and there is only one Unreal Editor and one Blender to share.
- **Standards for binary assets are in skills.** Path rules load when Claude opens a file directly, but assets are changed through the editor, so a rule for `Content/` would never load.
- **Exact checks are scripts.** They cost nothing to run and give the same answer each time.
- **No extra MCP servers.** Unreal, Blender, Git, `gh`, ADB and web search cover the current needs.
