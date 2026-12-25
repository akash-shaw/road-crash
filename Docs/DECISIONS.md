# Decisions

Why the project is set up the way it is. Rendering choices are explained in [PERFORMANCE.md](PERFORMANCE.md) and Android settings in [ANDROID_BUILD.md](ANDROID_BUILD.md).

## Open

| Decision | Current state | Needed by |
|---|---|---|
| Minimum Android version | API 26 | Before device testing |

## Product

- Android comes first, and the game is fully playable offline.
- No ads, purchases, accounts or tracking.
- Portrait only, on 2026-12-24. This replaced the landscape placeholder.
- The Android package name is `com.akashshaw.roadcrash`, confirmed on 2026-12-24.
- On 2026-12-24 the owner fixed the progression, the 35 levels and the visual direction, and dropped machine upgrades and tool collectibles. This replaced the tentative list of the original concept; see [GAME_DESIGN.md](GAME_DESIGN.md#progression-approved-built).

## Plugins

Unreal enables many plugins by default. `RoadCrash.uproject` keeps the editor tools but stops most of them from reaching the game. For Android this cuts enabled plugins from 289 to 132. Many of those left are editor tools that add nothing to a game build.

| Group | Plugins | State |
|---|---|---|
| Used by the game | Niagara, Enhanced Input, ACL animation compression, Android device profiles and media | On by default |
| Development on a phone | Android File Server | On, USB only |
| Editor tools | Unreal MCP and its toolsets, Modeling Tools, Control Rig, IK Rig, Interchange, PCG, Chaos editors, Alembic and glTF, and others | Editor only |
| Not needed | Online subsystems, MetaHuman, Bridge, Paper2D, Resonance Audio, Datasmith content, Google Cloud Messaging, location services, Apple-only plugins, and others | Off |

Consequences:

- Packaging has to compile a game program for this project; see [building an APK](ANDROID_BUILD.md#building-an-apk).
- **To use an editor-only plugin in the game**, for example Control Rig, PCG or Gameplay Cameras at runtime, remove its `TargetAllowList` in `RoadCrash.uproject`. Otherwise it works in the editor and is missing on the phone.
- Google Play Asset Delivery stays available but unused.

## Input

- Unreal's on-screen joysticks are off, because the game will use its own touch controls.
- The mouse acts as a finger, so touch controls can be tested in the editor.

- Swipes are read from raw touches in the player controller, because Enhanced Input has no swipe. Keys and Android's back action use Enhanced Input.
- The camera keeps its **horizontal** angle on every screen shape (`AspectRatio_MaintainXFOV`). Unreal's default keeps the vertical one, which would cut off the outer lanes on tall phones.

## Gameplay

Decided on 2026-12-24 with the first playable version. How it works is in [ARCHITECTURE.md](ARCHITECTURE.md).

- **Rules are plain C++ classes without a world.** Whole runs can be played in a test in milliseconds, which is how fairness is checked on hundreds of tracks.
- **Collisions are arithmetic, not physics.** The result is the same at every frame rate and on every preset, and costs almost nothing.
- **Instanced meshes with fixed counts instead of an actor pool.** Nothing is created during a run, and each kind of object is one draw call.
- **Broken road is laid as pieces of mesh.** Real-time fracture and changing the road mesh cost too much on phones, and decals are off in the renderer. Pieces give real edges, and the vertex shader bends them along the path. Turning straight pieces instead left steps at every lane change.
- **Rubble and sparks are small solid meshes moved by code, not Niagara.** They suit the toy-like style and avoid layers of transparency. Dust was solid too, but looked like popcorn. Since 2026-12-25 it is up to 52 small soft sprites, moved by the same code. Niagara stays on for later effects.
- **Low-water dust is height fog plus one screen layer.** Both are the same on every preset, because they decide how far the player can see.
- **Road and scenery take their colour from vertex colours and one shared material,** with one shared 512 surface mask for road and grass. Machines, obstacles and collectibles did too, until the production assets replaced that with the palette below.
- **Screens are laid out in C++.** The layout can be reviewed and merged as text. A Blueprint sets font, icons and colours.
- **On 120 Hz screens, frames are paced for 120 Hz while the game stays at 60 FPS.** Android would otherwise lower the screen to 60 Hz, where a slightly late frame waits for a whole frame. On the test phone this removed the last dips. It costs about 0.9 W and half a degree there; see [PERFORMANCE.md](PERFORMANCE.md#heat-and-battery).
- **Vibration goes straight to Android, marked as coming from a game.** Unreal's force feedback sends it without a purpose. Android then treats it as touch feedback, and ignores it on phones where touch feedback is switched off. A small native call in `Feedback/Haptics` replaced it, on the same day.
- **Vibrations differ by rhythm, not strength,** because many phones cannot change the strength.
- **A graphics preset chosen by the player is set above the device profile's priority.** Otherwise the profile's own values would win.

- **The reaction time stays as it is.** A player who passes a row outside its safe lane can have about 0.4 s for the next one at top speed, instead of 0.7 s. The row is in view for at least 1.8 s, even in full dust, and the owner accepted the balance after playing.

## Production assets

Decided on 2026-12-24.

- **One palette texture for machines, obstacles and collectibles.** A skin is one row of paint. Separate textures for each skin would cost memory and an import each, and vertex colours cannot be swapped.
- **A machine is a data asset, not a Blueprint class.** Stats, parts and skins stay apart, and tests can check every machine in one loop.
- **Stats are factors on the shared balance.** Tuning the game moves all machines together, and factors of 1 keep the accepted feel for the first one.
- **Motion is code, not animation files.** The machines are rigid parts, their motion follows speed and steering exactly, and there are no skeletons to update.
- **Near and far groups of items instead of LOD for each object.** Instances share one LOD, and hidden ones still cost triangles.
- **The models are generated by scripts.** They can be reviewed as text and rebuilt, and nothing outside the project is used.

## Levels, progress and screens

Decided on 2026-12-25, for the overnight work. The owner has played it and asked to keep it and build on it.

- **One map for all levels.** A level is data. Nothing is loaded between runs, and rules, tests and endless mode share one road.
- **Fixed track numbers instead of tracks laid by hand.** The generator already promises fairness, and tests prove it for each level and machine. Patterns and favourite obstacles give each level its character.
- **Crowns are a list of paid rewards, not a counter.** A counter can be paid twice after a crash; a list cannot.
- **Two save files with a checksum.** Unreal overwrites the file in place, so a phone that dies while saving could lose everything.
- **Weather through one material parameter collection.** One write for each run, instead of materials for each weather.
- **Two open fonts, Bungee and Barlow Condensed,** both under the SIL Open Font License; see [THIRD_PARTY.md](THIRD_PARTY.md).

## Full campaign

Decided on 2026-12-25. The owner has not played it yet.

- **An environment is data and meshes, never code.** All seven share the road, the broken track, the weather, the materials and the pools. Snow, sand and leaves are the rain with another mesh.
- **Soft references for environments, and two sets of scenery on a journey.** Seven environments in memory would not fit small phones, and making a whole set in one frame would stutter.
- **A tunnel hides the change.** A fade would interrupt play, and mixing two environments looks like a mistake.
- **The sea is a flat mesh with a moving material,** and waterfalls are painted. No transparency, simulation or extra pass.
- **No moving traffic and no slippery roads.** Both would be new rules, and moving obstacles need their own proof of fairness.
- **New environments start easier than the last one ended.** The scenery and obstacle looks are new, and levels are longer. Raising every single level over the one before would leave no room, because difficulty ends at 100%.
- **Old prices stay, new machines cost more.** See [GAME_DESIGN.md](GAME_DESIGN.md#provisional-defaults).

## Final content

Decided on 2026-12-25. The owner has not seen or heard it yet.

- **Music and sound are computed by scripts, not downloaded.** No licences to track, and every loop can be changed as text. The price is a simpler sound than recorded instruments.
- **One theme, five arrangements.** The game is recognised by ear, and changing environments does not feel like changing games.
- **Patterns on skins are projected in the material.** New UVs would have meant exporting every machine again, and a texture for each skin more memory.
- **Dust is a few flat sprites whose edge is eaten away,** not a particle system. The number is fixed, and one texture serves dust and smoke.
- **Lightning is a change of light, not a picture of a bolt.** It costs two numbers and never hides the road.
- **Sections of each level are written out by hand** as an opening, acts and an arrival. Random order gave variety without a journey.
- **The camera only moves in tools.** Store pictures use other angles of the real game; the camera in play stays as accepted.

## Release candidate

Decided on 2026-12-25.

- **The app has no internet permission.** Unreal checks for a connection by calling example.com, google.com and samsung.com whenever a network appears. No setting turns that off. Without the permission nothing in the app can reach a network. The game never needs one.
- **The folder of the saved game is set explicitly.** The Android File Server plugin had silently chosen a folder that the game may write to. It is off now, because it adds permissions and stops a Shipping build from packaging. Without `bUseExternalFilesDir`, the game could not save at all.
- **ETC2 textures stay,** although ASTC alone would make the APK smaller. Some cheap phones may lack ASTC, and the size target is met.
- **Tips never stop the game.** A tutorial level or a pause for each explanation would be in the way from the second run on.
- **The sky of a level is worked out from its number,** so no level needs data of its own, and pictures stay repeatable.

## Version 1.0.0

Decided on 2026-12-25.

- **Speed has a curve of its own,** apart from difficulty. Before, a level that started hard hardly got faster.
- **Protection runs out.** A bumper or toolbox kept for a whole run took away its tension. Toolboxes come more often instead, so a simulated beginner still finishes a level in 53% of the tries, against 66% before.
- **The edition is a compiler definition,** not a setting or a saved value, so Standard cannot be switched over on a phone.
- **The permanent key never enters the project.** See [RELEASE.md](RELEASE.md#the-signing-key).
- **No cloud backup.** Nothing leaves the phone, and the price is that progress is lost with it.

## AI-assisted development

Decided on 2026-12-24. How it works is in [AI_WORKFLOW.md](AI_WORKFLOW.md).

- **A few broad agents instead of one for every job title.** Each agent's description is loaded into every session, and overlapping agents compete for the same files. Design, documentation, Git and integration stay with the main conversation, because they need the whole picture.
- **Subagents, not agent teams.** Agent teams are experimental and cost more, and there is only one Unreal Editor and one Blender to share.
- **Standards for binary assets are in skills.** Path rules load when Claude opens a file directly, but assets are changed through the editor, so a rule for `Content/` would never load.
- **Exact checks are scripts.** They cost nothing to run and give the same answer each time.
- **No extra MCP servers.** Unreal, Blender, Git, `gh`, ADB and web search cover the current needs.
