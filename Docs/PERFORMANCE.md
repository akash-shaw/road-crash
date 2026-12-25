# Rendering and performance

Unreal's desktop template settings were replaced with a setup for phones. The frame rates are targets. The presets have been [measured](#measurements) on one phone, so they are still provisional for every other phone.

## Renderer

The game uses Unreal's **mobile forward renderer**, with one movable sun, a fixed sky cubemap for ambient light, and no baked lighting. Forward rendering behaves the same on Vulkan and OpenGL ES, and allows MSAA. Road segments will be spawned while playing, so baked lighting does not suit them.

These settings are in `[/Script/Engine.RendererSettings]` in `Config/DefaultEngine.ini`. Changing most of them needs an editor restart and recompiles shaders.

| Turned off | Why |
|---|---|
| Lumen, hardware ray tracing, path tracing, MegaLights translucency | Desktop features; the mobile renderer does not need them |
| Virtual shadow maps | Mobile uses cascaded shadow maps |
| Nanite | Meshes use ordinary LODs, which every target phone supports |
| Mesh distance fields | They cost memory and build time, and nothing uses them |
| Substrate | More shader cost than simple stylized materials need |
| Virtual textures, including mesh paint | Ordinary texture streaming is enough |
| Volumetric fog light functions, heterogeneous volumes, local fog volumes | Too expensive. Use height fog |
| Sky atmosphere | Replaced by a simple unlit sky dome |
| DBuffer decals, skin cache shaders, whole-scene point light shadows | Not needed yet, and each adds shaders or memory |
| Stationary skylight, low-quality lightmaps, static lighting | No baked lighting |
| Occlusion queries | With 4× MSAA they hid distant objects that should be visible, in both Android previews. An open road also has little to hide |
| Auto exposure, motion blur, lens flare, ambient occlusion | Cost or readability; these were already off |

| Kept on | Why |
|---|---|
| Mobile HDR | Needed for bloom and tone mapping |
| Local lights | Available for a few small effects; use sparingly |
| Custom depth | Available for outlines or highlights |
| Texture streaming | Limits memory use |
| All material quality levels (`r.DiscardUnusedQuality=False`) | Lets a phone switch preset while running |

Some engine controls, such as `r.Nanite` and `r.VolumetricFog`, still read `1`. They have no effect while the project setting is off or nothing in the scene uses them.

## Quality presets

| | Low | Medium | High |
|---|---|---|---|
| Quality level | 0 | 1 | 2 (3 is identical) |
| Target frame rate | 30 | 60 where possible | 60 |
| Largest output size on a 20:9 phone | 720×1600 | 864×1920 | 1080×2400 |
| 3D render scale | 70% | 70% | 100% |
| Anti-aliasing | None | FXAA | 4× MSAA |
| Sun shadows | None | 1024, one cascade | 2048, two cascades |
| View distance | 60% | 80% | 100% |
| Mesh LOD switching | 1.5× earlier | 1.2× earlier | Normal |
| Material quality | Low | Medium | High |
| Particles (Niagara level) | 0 | 1 | 1 |
| Texture detail | One mip lower | Full | Full |
| Texture memory pool | 200 MB | 400 MB | 700 MB |
| Bloom quality | Off | Off | 3 |
| Shadows of scenery beside the road | None | None | Yes |
| Depth of field, light shafts, refraction | Off | Off | Allowed, only if a scene uses them |

Level 3 repeats High because Unreal gives the newest GPUs level 3.

Output never exceeds the phone's own resolution. In portrait, `r.MobileContentScaleFactor` sets the **height** (1280 × the value) and the width follows the screen shape. In landscape it sets the shorter side, so landscape values from guides or other projects look too soft here.

**Low has no real-time shadows**, so `ARoadView` draws a cheap blob shadow under the machine and everything on the road.

### Where the values live

- `Config/Android/AndroidScalability.ini`: what each level means.
- `Config/DefaultDeviceProfiles.ini`: resolution for each GPU tier, and the Low tier's 30 FPS pacing.
- Unreal's `BaseDeviceProfiles.ini`: which GPU gets which tier. The engine would give High to unrecognized GPUs with Vulkan on Android 10 or later. The project's `Android_Unknown_Vulkan` profile gives them Medium instead, because they include many mid-range and budget phones.

Do not add `r.Mobile.AntiAliasing` or other preset values to `DefaultEngine.ini`. They would override every preset.

### For later work

- **Settings menu:** `URoadCrashSettings` sets the quality levels and the frame rate limit itself, and saves the choice in the game's own save file. Output size comes from the device profile and does not change with it.
- **Instances cost triangles even when hidden.** `ARoadView` hides unused ones with zero scale, and all of them are still sent to the GPU, twice with shadows. Things on the road are therefore split into a near group with the full model and a far group with the simplest LOD and, below High, no shadow. For the production models this counts about 91,000 triangles on Medium instead of 232,000. Keep `ARoadView::MaxShown` close to what is really needed; a test prints the numbers.
- **Moving instances:** pass `bMarkRenderStateDirty = false` to the instance update functions. With `true` the engine rebuilds the whole component each time.
- **Materials:** use a Quality Switch node where a cheaper Low version is worthwhile.
- **Meshes:** give every repeated mesh LODs.
- **Particles:** set Niagara scalability for levels 0 and 1. The engine cooks only those levels for Android (`fx.Niagara.QualityLevel.Max=1`). With a higher level, every particle effect disappears without an error.

## Budgets

**Provisional.** These are starting points for a stylized game with one main character or vehicle and a repeating road. They are not hardware limits. Replace them with evidence once phones have been measured.

| Per frame, in the busiest normal scene | Low | Medium | High |
|---|---|---|---|
| Target | 30 FPS | 60 FPS where possible | 60 FPS |
| Frame time limit | 33.3 ms | 16.7 ms | 16.7 ms |
| Working goal, leaving room for heat | 26 ms | 13 ms | 13 ms |
| GPU time of the almost empty test scene, [at full speed](#why-gpu-time-misleads) | 8 ms | 10 ms | 12.5 ms |
| Draw calls | 150 | 250 | 350 |
| Visible triangles | 100,000 | 200,000 | 350,000 |
| Animated characters on screen | 3 | 5 | 8 |
| Live particles | 100 | 300 | 600 |
| Layers of translucency over most of the screen | 1 | 2 | 2 |

The frame time goal applies to the game thread, the draw thread and the GPU separately, because they run at the same time.

| For all presets | Budget |
|---|---|
| Material textures | Up to 3 for props and scenery, 4 for the main character |
| Material shader | About 100 pixel instructions for common materials, 200 for the main character |
| Main character | 17,000 triangles in all its parts, 1 material. Raised from 12,000 for the production machines. If it ever has a skeleton: 60 bones, 4 bone influences for each vertex |
| Other animated objects | 4,000 triangles, 30 bones, 1 material |
| Animation | 1 ms of game thread. Off-screen characters do not update |
| Memory used by the app on the phone | 1.0 GB on Low, 1.5 GB on Medium, 2.0 GB on High |
| Texture memory | The pool sizes in the preset table |
| APK | 200 MB |
| Cold start to a usable screen | 10 seconds on a Medium phone |
| Restarting a run | 1 second, with no loading screen |

A feature that uses more than about 1 ms, 25 MB of memory or 10 MB of APK needs a short note on what players gain from it. Going over a budget is allowed if the whole frame still meets its target and the reason is recorded here.

## Measurements

### Release candidate

Nothing Phone (2a), 2026-12-25, commit `551a15d`, Vulkan, on USB power. The phone was warm all evening: its skin has 40.5 °C with only the home screen on. Raw recordings are in `Saved/Benchmarks/rc2-*` on the development computer.

| | Accepted build | Release candidate |
|---|---|---|
| Low. Before: normal play. Now: one level in each of five environments | 30.0 FPS, 1% low 28–30, 695 MB | 30.0 FPS, 1% low 29.4–29.8, 685 MB |
| Medium, one long journey of 150 s with two tunnels | A frame of 49 ms every 61 s, 741–780 MB | 59.8 FPS, 1% low 48–51, **worst frame 28 ms**, 691–710 MB |
| Medium, first five levels right after installing | 59.6–59.9 FPS | 59.8–60.0 FPS, 1% low 51–57; the same levels a second time 58.8–59.4 and 30–45 |
| Medium, menu, garage, level list, collisions | Not measured | 59.9 FPS, 1% low 53–57 |
| Medium, repair by a toolbox | Not measured | 59.9 FPS, 1% low 54, started at 41.7 °C |
| Medium, finish and finale, phone at 43 °C | Not measured | 58.8–59.0 FPS, 1% low 33–38 |
| **Shipping**, Medium, played by touch | None | 60 FPS, 4 of 1,807 frames later than 25 ms, **604–624 MB** |

- **Memory:** Shipping meets the target of 700 MB on Medium. Development misses it by up to 10 MB, because its program is larger. The gain of about 50 MB comes from the smaller ambient light picture and from clearing in time.
- **Shipping frame times** come from Android's display statistics, because Shipping has no recorder. The other rows are the game's own recordings, so 1% lows cannot be compared between them.
- **Heat costs evenness, not the average.** The repair by a toolbox fell to 55.6 FPS and a 1% low of 18 when the phone had reached 44.8 °C. From a cooler start the same scene is even.
- **A lower render scale does not cool the phone.** Two parts of 107 s from 42.0 °C in the same level: +0.9 °C at the normal 70%, +0.8 at 50%. So the game does not lower its quality when the phone is hot. Low does help: five levels in a row went from 41.8 to 41.4 °C.
- **High at full output (1072×2400) on a warm phone:** 53.0–53.5 FPS. A render scale of 85% gives 55.1 and 75% gives 55.9, so most of the cost comes from the size of the output, not from the 3D picture. High therefore keeps its scale of 100%. This phone never gets that output by itself: a player who chooses High in the settings keeps 856×1920.
- **High as a player of this phone gets it**, 856×1920 and chosen in the settings: 55.9–57.6 FPS, 1% low 31–33, 750 MB, and severe heat after about 90 s from 41.5 °C. **It does not hold 60 FPS**, although it did before the scenery and effects of the final content. Tried one by one: no bloom 58.9 FPS, FXAA instead of 4× MSAA 56.1, shadows of Medium 56.1. Only bloom counts, and not enough, so the accepted look stays. The phone gets Medium by default.
- **Final APK of commit `88336c3`:** 60.0 FPS in a journey on Medium, 1% low 58.5, on a phone at 44.2 °C.
- **Shaders cause no late frames.** None of the late frames in any recording had shader work in it.

### Final content, before the release work

The accepted build of commit `81c138b`, a Development APK, measured on 2026-12-25 on the Nothing Phone (2a) with Vulkan, on USB power, steering itself. Short recordings of 6 to 10 seconds unless noted. The next section has the build after it.

| Preset | Output | Case | FPS | 1% low | 95th percentile frame | GPU ms | Memory (PSS) |
|---|---|---|---|---|---|---|---|
| Low | 712×1600 | Normal play | 30.0 | 28–30 | 33.4–33.5 ms | | 695 MB |
| Medium | 856×1920 | The night level of all seven environments | 59.7–59.9 | 51–55 | 16.7–17.2 ms | 7.5–8.5 | 741–780 MB |
| Medium | 856×1920 | Full dust in four environments | 59.7–59.9 | 54–56 | | | |
| Medium | 856×1920 | Journey through a tunnel | 59.6 | 39 | | | |
| High | 1072×2400 | Short recordings | 59.7–60.0 | 53–58 | | 14.3–15.4 | 848 MB |
| High | 1072×2400 | **Seven minutes, started on a warm phone** | **55.6–58.4** | 30–40 | 20.1–23.3 ms | 17.1–17.7 | 831–874 MB |

- **High does not hold 60 FPS when the phone is hot.** The skin went from 43.4 to 46.6 °C, and Android reported severe heat throughout. A test copy of the game had been left open in the background, so repeat this from a cool phone.
- **Memory misses its targets:** below 600 MB on Low and 700 MB on Medium.
- **First start after installing:** 4.0 s to start, then 58.4 FPS in the menu and 59.6–59.9 in five levels. The old stutter of 39 FPS did not come back in this one attempt.
- **A later start:** the first level had a 1% low of 37, without any shader work. So shaders do not cause those uneven seconds. The cause is not proven.
- **The stutter every 61 s** was Unreal clearing unused objects: 34.6 ms on the game thread and one frame of 49 ms. See [how it is handled now](ARCHITECTURE.md#when-unused-objects-are-cleared).
- **Shipping APK:** 135.2 million bytes, against 174.0 for Development. That one build could not save progress and is replaced by the next.

### Full campaign

The APK of commit `df171e1`, measured on 2026-12-25 on the same phone, with Vulkan, steering itself at the speed of the last third of each level. The phone was on USB power, at 39 to 45 °C of skin temperature and heat status 1 to 3. Recordings of about 8 seconds.

| Preset | Output | Case | FPS | 1% low | 95th percentile frame | Game / Draw / GPU ms |
|---|---|---|---|---|---|---|
| Medium | 856×1920 | Beachside, level 11, twice | 59.8–59.9 | 50–54 | 16.8–16.9 ms | 6.3 / 6.5 / 11.9 |
| | | Beachside, level 15, night | 59.8 | 51 | 17.1 ms | 6.3 / 6.4 / 12.1 |
| | | Modern City, level 21 | 59.8 | 50 | 16.9 ms | 6.3 / 6.4 / 12.1 |
| | | Snow, level 7 | 59.8 | 50 | 16.9 ms | 6.5 / 6.4 / 12.0 |
| | | Desert, level 28 | 59.8 | 54 | 16.8 ms | 6.4 / 6.5 / 11.9 |
| | | Village, level 20 | 59.9 | 54 | 16.9 ms | 6.4 / 6.4 / 11.8 |
| | | Mountains, level 35 | 59.8 | 53 | 17.1 ms | 6.3 / 7.0 / 11.6 |
| | | Journey, while the next environment loads | 59.8 | 50 | 16.8 ms | 6.3 / 6.5 / 11.9 |
| | | Journey, through the tunnel | 59.7 | 48 | 17.0 ms | 6.2 / 6.5 / 12.0 |
| | | Journey, after nine environments | 59.7 | 45 | 16.9 ms | 6.4 / 6.4 / 12.0 |
| Low | 712×1600 | Levels 11, 21 and 35 | 29.9–30.0 | 27–28 | 33.6–33.8 ms | 10.6 / 10.6 / 14.3 |
| | | Journey | 29.4 | 18 | 36.9 ms | 10.4 / 11.3 / 12.4 |
| High | 1072×2400 | Level 21 | 53.8 | 31 | 24.8 ms | 7.7 / 7.9 / 18.5 |
| | | Level 11 | 55.6 | 31 | 24.2 ms | 7.2 / 7.2 / 17.8 |
| | | Level 35 | 56.6 | 36 | 23.4 ms | 6.6 / 6.9 / 17.7 |

- **The six new environments run like the countryside on Medium and Low.** High still misses 60 FPS at full output.
- **The first three minutes after installing were uneven on Medium:** level 11 ran at 38.8 FPS with a 1% low of 11, level 21 at 53.5 and level 7 at 57.8. Every thread was slower. The same levels ran normally in the repeat four minutes later, which is in the table. This has happened after installing before. The likely causes, new shaders being prepared or the phone's own work on a new app, are not proven. It means that a player's first minutes can stutter.
- **Loading:** 22 to 120 ms for an environment. The start took 5 seconds on Medium and 11 on Low and High.
- **Memory on Medium:** 680 MB total PSS after eight cases, and 765 to 781 MB after another start, steady through nine stages of the journey (12 km). 584 MB on Low, 825 MB on High. Actors stayed at 20 to 21.
- No crash and no engine error in about nine minutes.

The size of the scene, on the development computer: the triangles that the game submits for the scene were counted from its instances and their LODs, on High, in the first and last level of each environment, with Badger. The countryside is the reference, because it was measured on the phone, below.

| Environment | Triangles submitted | Of them in things that cast shadows | Mesh components |
|---|---|---|---|
| Countryside | 178,000 to 190,000 | 112,000 to 117,000 | 110 to 117 |
| Snow | 156,000 to 159,000 | 96,000 | 86 to 88 |
| Beachside | 172,000 to 191,000 | 101,000 to 110,000 | 92 to 97 |
| Village | 168,000 to 172,000 | 101,000 to 105,000 | 100 to 105 |
| Modern City | 159,000 to 163,000 | 92,000 to 94,000 | 90 to 93 |
| Desert | 166,000 to 169,000 | 100,000 to 105,000 | 88 to 89 |
| Mountains | 178,000 to 181,000 | 98,000 to 99,000 | 89 to 90 |

These are all instances around the machine, also those outside the picture. They cannot be compared with the 78,000 to 83,000 triangles in view of the earlier table. No environment is heavier than the countryside in this respect, but fill rate can differ, for example with tall buildings or the sea. The phone results above show no such difference on Medium and Low.

**Long journey:** all seven environments twice, 14 changes and 19.6 km, in the editor at six times the speed. Actors stayed at 22 to 23, objects between 77,109 and 77,367, memory between 3,940 and 3,992 MB of the whole editor. Nothing climbed from the first lap to the second.

### Overnight content

The APK of commit `9862cdb`, measured on 2026-12-25 on the same phone, with Vulkan, steering itself at the speed of the last third of each level. The phone was on USB power: 41.7 °C at the start, 43 to 44.4 °C later, heat status 1 to 3. Recordings of 8 seconds.

| Preset | Output | Case | FPS | 1% low | 95th percentile frame | Game / Draw / GPU ms |
|---|---|---|---|---|---|---|
| Medium | 856×1920 | Level 2, cloudy | 59.0 | 34 | 18.1 ms | 7.2 / 6.7 / 11.9 |
| | | Level 3, rain | 59.1 | 27 | 17.5 ms | 6.6 / 6.5 / 12.0 |
| | | Level 4, sunset | 59.8 | 48 | 16.8 ms | 6.2 / 6.4 / 12.0 |
| | | Level 5, night | 59.8 | 52 | 17.0 ms | 6.1 / 6.4 / 11.9 |
| | | Empty tank and all three power-ups | 59.7 | 46 | 16.9 ms | 6.2 / 6.4 / 12.3 |
| Low | 712×1600 | Level 3, rain, right after the start of the app | 28.7 | 14 | 41.8 ms | 13.3 / 10.1 / 12.2 |
| | | Level 5, night | 29.9 | 27 | 34.4 ms | 8.7 / 9.9 / 12.9 |
| | | Endless, twice | 29.8–29.9 | 16–25 | 33.7–33.8 ms | 10.8 / 9.4 / 13.6 |
| High | 1072×2400 | Level 3, rain | 57.3 | 39 | 23.1 ms | 6.6 / 6.7 / 17.5 |
| | | Level 5, night | 56.5 | 28 | 23.1 ms | 7.7 / 7.2 / 17.5 |

- **Three minutes of level 5 on Medium, again and again:** 59.6 to 59.9 FPS in fourteen of sixteen recordings, 59.0 and 57.2 in the other two. The skin cooled from 44.3 to 43.6 °C, and the memory stayed at 759 to 767 MB (RSS).
- **Compared with the production assets:** level, on every preset. Rain, night, headlights and more scenery cost nothing that shows.
- **The uneven frames of Low were the first seconds of the app.** The first recording after a start was uneven on Medium too (level 1: 37.1 FPS, 1% low of 10). Later recordings of Low have a 95th percentile of 33.7 to 34.4 ms. Pacing at 120 Hz instead (29.9 FPS, 34.0 ms) or without the game's own limit (30.0 FPS, 37.5 ms) is not better, so the setting stays.
- Total PSS: 702 MB on Medium, 602 MB on Low, 818 MB on High. The phone's driver reports no draw calls.

The size of the scene, on the development computer:

High, commit `9862cdb`.

| | Budget Low / Medium / High | Measured |
|---|---|---|
| Triangles in view, five levels | 100,000 / 200,000 / 350,000 | 78,000 to 83,000 |
| Draw calls of the scene, night level | 150 / 250 / 350 | 153 to 165, with the passes of the desktop renderer |

A minute of endless changed neither the number of actors nor the memory.

### Production assets

Commit `25f6702`, measured on 2026-12-25 on the same phone, with Vulkan, at top speed in endless mode, steering itself and driving with Badger unless noted. The phone was on USB power and warm throughout: 43 to 46 °C, heat status 1 to 3. Recordings of 10 seconds, at least 20 seconds after the start of a run.

| Preset | Output | Case | FPS | 1% low | 95th percentile frame | Game / Draw / GPU ms |
|---|---|---|---|---|---|---|
| Medium | 856×1920 | Normal | 59.7–59.8 | 47–50 | 17.0 ms | 6.3 / 6.3 / 12.2 |
| | | Dust | 59.9 | 55 | 16.8 ms | 6.3 / 6.2 / 12.3 |
| | | Jackrabbit | 59.8–59.9 | 53–54 | 16.8–16.9 ms | 6.3 / 6.2 / 12.2 |
| Low | 712×1600 | Normal | 28.6–30.1 | 8–19 | 37.9–48.7 ms | 14.1 / 11.6 / 12.5 |
| | | Dust | 30.1 | 25 | 37.4 ms | 12.0 / 10.2 / 13.9 |
| High, chosen in the settings | 856×1920 | Normal | 59.7 | 48–52 | 17.1–17.3 ms | 6.1 / 6.3 / 13.9 |
| | | Dust | 59.1 | 38 | 17.8 ms | 6.6 / 6.8 / 14.3 |
| | | Mammoth | 59.8 | 52 | 16.9 ms | 6.2 / 6.6 / 13.4 |
| High, full output | 1072×2400 | Normal | 55.2–58.9 | 37–40 | 18.7–24.9 ms | 6.7 / 6.6 / 17.5 |
| | | Dust | 54.6 | 30 | 24.7 ms | 7.1 / 6.9 / 18.2 |

- **Compared with the prototype assets:** Medium and both kinds of High are level with the results [below](#gameplay). The old build, recorded again half an hour earlier on High at 856×1920, gave 58.9 FPS in normal play and 59.3 in dust, at 14.0–14.2 ms of GPU time.
- **Low is a little less even than before.** It averages 30 FPS, but its 95th percentile rose from about 34 to 38 ms, and one recording had a short stall. Its GPU has plenty of room; the game and draw threads were slower. The cause is not known: the phone was warmer than in the earlier test, and its processor runs slowly at 30 FPS.
- **Ten minutes on High at 856×1920:** 59.7 to 59.9 FPS in all eleven recordings, with 1% lows of 46 to 54. The skin went from 43.4 to 45.6 °C and the phone reported severe heat (status 3) from the second minute, without slowing the game. Memory (RSS) rose from 776 to 804 MB.
- **Ten minutes on Medium were not measured:** the screen locked itself first. High draws more at the same output size.
- **The first 10 seconds after starting a run from a cooled, idle phone are uneven,** 45 to 59 FPS on every preset. The old build did the same (49.8).
- Memory (total PSS): 633 MB on Medium, and 753 MB on High after ten minutes. The APK is 141.9 MB, 1.6 MB more than before.

### Gameplay

The first playable version, measured on 2026-12-24 in endless mode at top speed, on the phone described [below](#test-scenes), with Vulkan. It steered itself. "Dust" is an empty water tank. "Collisions" is driving straight through every obstacle.

| Preset | Output | Case | FPS | 1% low | 95th percentile frame | Game / Draw / GPU ms |
|---|---|---|---|---|---|---|
| Medium, this phone's default | 856×1920 | Normal | 59.8–59.9 | 50–55 | 16.8–17.0 ms | 6.5 / 5.7 / 12.6 |
| | | Dust | 59.7–59.9 | 49–55 | 16.9–17.1 ms | 6.4 / 5.8 / 12.7 |
| | | Collisions | 59.8 | 50 | 16.9 ms | 6.3 / 5.8 / 12.7 |
| Low | 712×1600 | Normal | 29.9 | 24 | 34.0 ms | 9.1 / 9.5 / 13.7 |
| | | Dust | 30.0 | 27 | 33.5 ms | 10.2 / 9.3 / 13.8 |
| High, chosen in the settings | 856×1920 | Normal and dust | 59.7–59.8 | 49–53 | 16.9–17.1 ms | 6.0 / 6.4 / 13.6 |
| High, full output | 1072×2400 | Normal | 54.3–59.7 | 19–49 | 17.1–25.1 ms | 8.1 / 7.6 / 17.8 |
| | | Dust | 56.6 | 33 | 23.1 ms | 6.8 / 6.5 / 17.6 |

A recording made right after installing Low ran at 28.4 FPS and is left out, for the reason given under [Ten minutes](#ten-minutes). High was measured with the phone already at 45 °C.

**Ten minutes on Medium:** 59.7 to 59.9 FPS in all eleven recordings, with 1% lows of 45 to 56. The run covered 13 km. Actors stayed at 21, and the game's own memory rose from 698 to 706 MB. The skin went from 42.4 to 44.0 °C, and the phone reported severe heat (status 3) in the last minute. It was charging, had been under test for over half an hour, and did not slow the game down. See [Heat and battery](#heat-and-battery).

Medium uses 623 MB (total PSS) after ten minutes. A normal view takes about 50 draw calls.

**What it took.** The first gameplay build ran at 53–58 FPS on Medium, and 53 in dust:

| Change | Effect |
|---|---|
| Hidden instances reduced: 24 places for each obstacle became 4 to 16, and stars 64 became 48. Scenery casts no shadows below High. By mesh counts, about 430,000 triangles became about 250,000 | Together with the next row, dust went from 53–54 to about 59 FPS |
| Medium: no bloom, 70% render scale instead of 75% | Each alone gave 59.5–59.8 FPS in normal play |
| Frames paced for 120 Hz, with the game limited to 60 | The last late frames went away. GPU time fell from 16.5 to about 12.5 ms, because the GPU keeps a higher clock |
| Low: the game itself limited to 30 FPS, besides the pacer | 95th percentile frame from 38–39 to 33.5–34 ms |

OpenGL ES at 60 Hz also held 59.8–59.9 FPS in dust, using 60 MB less memory. Vulkan stays the default until more phones are tested.

### Heat and battery

Medium on Vulkan, 2026-12-24, self-steering endless mode at top speed. Four parts of about four minutes compared frames paced for 120 Hz, the game's setting, with 60 Hz. The phone was **plugged into USB** at 95% charge, and still took power from its battery.

| Part | Pacing | Power taken from the battery | Mean skin temperature | Recordings, FPS | 1% low |
|---|---|---|---|---|---|
| 1 | 120 Hz | 1.2 W | 42.1 °C | 59.8, 59.8 | 54, 47 |
| 2 | 60 Hz | 0.3 W | 41.7 °C | 59.8, 59.9 | 52, 55 |
| 3 | 60 Hz | 0.3 W | 41.8 °C | 59.9, 57.8 | 54, 26 |
| 4 | 120 Hz | 1.4 W | 42.4 °C | 59.8, 59.8 | 52, 50 |

Power and temperature leave out the first minute of each part.

- **60 Hz saves about 0.9 W and half a degree.** The power figure assumes that the cable supplied the same amount throughout.
- **60 Hz leaves less spare time.** GPU time was 14.5–15.3 ms instead of 12.2–12.4, because the phone lowers the GPU clock. One of its four recordings had 5.5% late frames, against at most 0.3% at 120 Hz.
- **The severe heat warning did not come back** in these 15 minutes. The phone stayed at light heat, and reached moderate at 43.5 °C in the last half minute.

120 Hz stays, because steady frames matter more than half a degree. The saving is worth another look if battery use becomes a complaint. **Not measured:** battery life and heat with the cable unplugged, and 60 Hz by feel.

`Scripts/phone_heat_test.sh` runs on the phone by itself, so that the cable can be unplugged. Unlock the phone, start the script and unplug within an hour. It then takes 16 minutes and slows the game to 5 FPS when it is done. Write `plugged` instead of `battery` to start at once, on the cable.

```powershell
adb push Scripts/phone_heat_test.sh /data/local/tmp/
adb shell "setsid nohup sh /data/local/tmp/phone_heat_test.sh 4 battery >/dev/null 2>&1 &"
adb pull /data/local/tmp/roadcrash_heat.csv Saved/
```

The runs count for the best scores, so copy the game's `Saved/SaveGames` folder first and put it back afterwards.

### Test scenes

These older results are from the test maps, before there was a game. Medium then had bloom and no 120 Hz pacing.

All results are from one phone on 2026-12-24: a Nothing Phone (2a) with a MediaTek MT6886, Mali-G610 MC4 GPU, 8 GB of memory, a 1084×2412 screen at 120 Hz, and Android 16. The Development build ran with a 60 FPS limit, VSync and frame pacing on, charging over USB, with the battery at 38–41 °C. The camera stood still.

"1% low" is the average of the slowest 1% of frames. A 60 FPS frame takes 16.7 ms.

### Test scenes: presets at the normal frame rate limit

These are 12-second recordings, started within half a minute of launch. Medium had an 85% render scale here; it is now 75%, for the reason [below](#ten-minutes).

| Scene | Preset, API | Output | FPS | 1% low | 95th percentile frame | Game / Draw / GPU ms | Memory (RSS) |
|---|---|---|---|---|---|---|---|
| `L_DevRender` | Low, Vulkan | 712×1600 | 30.0 (its limit) | 24 | 37.3 ms | 8.2 / 6.0 / 7.4 | 667–691 MB |
| `L_DevRender` | Medium, Vulkan | 856×1920 | 59.7 | 43 | 16.8 ms | 6.3 / 6.6 / 13.8 | 713–730 MB |
| `L_DevRender` | High, Vulkan | 1072×2400 | 54.3 | 28 | 31.3 ms | 5.4 / 5.9 / 17.0 | 740 MB |
| `L_DevRender` | Medium, OpenGL ES | 856×1920 | 59.8 | 53 | 16.9 ms | 4.9 / 6.6 / 8.4 | 632 MB |
| `L_DevRender` | High, OpenGL ES | 1072×2400 | 57.7–59.9 | 35–53 | 16.8–19.8 ms | 5.4 / 6.3 / 14.4 | 690 MB |
| `L_DevBenchmark` | Low, Vulkan | 712×1600 | 30.0 (its limit) | 24 | 36.1 ms | 12.1 / 6.5 / 10.6 | 711 MB |
| `L_DevBenchmark` | Medium, Vulkan | 856×1920 | 59.9 | 53 | 16.8 ms | 6.6 / 8.2 / 16.6 | 739 MB |
| `L_DevBenchmark` | High, Vulkan | 1072×2400 | 55.0 | 26 | 30.1 ms | 7.6 / 6.7 / 17.1 | 776 MB |
| `L_DevBenchmark` | Medium, OpenGL ES | 856×1920 | 59.8 | 48 | 16.8 ms | 7.4 / 6.8 / 10.4 | 673 MB |

The game starts in 4 to 7 seconds on every preset. Low averages exactly 30 FPS, but some frames arrive a few milliseconds late, although its GPU has plenty of room.

The final Medium, with a 75% render scale, recorded right after starting:

| Scene | FPS | 1% low | 95th percentile frame | GPU ms |
|---|---|---|---|---|
| `L_DevRender` | 59.9 | 56 | 16.9 ms | 11.0 |
| `L_DevBenchmark`, twice | 59.7, 60.0 | 45, 56 | 16.7 ms | 15.4 |

### Ten minutes

Medium in `L_DevBenchmark`, with 8 seconds recorded each minute. Minutes 1 to 10:

| Render scale | Average FPS | Lowest minute | Typical 1% low | Typical 95th percentile frame | Skin temperature |
|---|---|---|---|---|---|
| 85% (before) | 55.6 | 51.1 | 28 | 28 ms | 42.6 to 43.5 °C |
| 75% (now) | 59.1 | 55.8 | 41 | 17 ms | 43.3 to 41.2 °C |

At 85%, the first minute ran at 59.7 FPS and then frames started arriving late, with no clear rise in temperature. By then the phone had lowered its screen from 120 to 60 Hz, as it does when nobody touches it, and Medium had no time to spare. Turning off anti-aliasing, bloom or shadows also cured it. A lower render scale was chosen because it keeps all three, and in screenshots edges are only slightly softer. A smaller shadow map, a different frame limit and turning Swappy off did not help. OpenGL ES at 85% held 59.9 FPS.

At 75%, two of the ten minutes still dipped, to 55.8 and 58.6 FPS. The CPU threads were slower in the first of them, which suggests other work on the phone. The very first recording after installing the APK ran at 37 FPS and is left out; two repeats ran normally, so do not measure right after installing.

The phone reported light to moderate heat, and there was no crash. It was charging, which adds heat.

**Conclusion:** Medium suits this phone, which now gets it by default. It got High before, at 52–55 FPS. High misses 60 FPS here even in the almost empty scene, and stays for faster phones. Lowering one High setting at a time did not bring it to 60, and raising one Medium setting at a time did not break 60 in the first half minute. Only the combination is too heavy.

OpenGL ES used less GPU time and memory than Vulkan here. Vulkan stays the default, because one phone is too little evidence to change the API for all of them. Compare both on the next phones.

### Why GPU time misleads

With a 60 FPS limit, the phone slows its GPU down to save power until the work just fits. "GPU 16.6 ms" at a steady 60 FPS therefore does **not** mean the GPU is full. To compare costs, remove the limit so the GPU runs at full speed:

| At full speed, Vulkan | FPS | GPU ms |
|---|---|---|
| Medium, `L_DevRender` | 94 | 10.0 |
| Medium, `L_DevBenchmark` | 91 | 10.2 |
| Medium at 75% render scale, `L_DevBenchmark` | 94 | 10.0 |
| High, `L_DevRender` | 76–82 | 12.0–12.5 |
| High, `L_DevBenchmark`, without particles | 70 | 14.2 |

Most of the GPU cost comes from filling the screen, not from the objects in the scene. Game, draw and RHI threads each took 3 to 9 ms, so the CPU is not the limit.

### Cost of each feature

GPU time saved on High at full speed, changing one thing at a time. Differences under about 0.3 ms are within the variation between runs.

| Change | `L_DevRender` | `L_DevBenchmark` |
|---|---|---|
| All post-processing off | 2.4 ms | Not measured |
| Anti-aliasing off | 1.8 ms | Not measured |
| 2× MSAA instead of 4× | 1.7 ms | Not measured |
| FXAA instead of 4× MSAA | 1.4 ms | 1.6 ms |
| Bloom off | 1.5 ms | Not measured |
| Bloom quality 1 or 2 instead of 3 | 0.7–0.8 ms | Not measured |
| Render scale 85% | 1.4 ms | Not measured |
| Shadows off | 0.3 ms | 0.5 ms |
| One 1024 cascade | 0.2 ms | About 0.1 ms, one cascade only |
| Fog, tone mapper quality, low material quality | None | Not measured |

On Medium at full speed, turning off anti-aliasing, bloom, shadows, particles, characters or better materials made no difference larger than the variation.

Not tested: Mobile HDR and local light shader variants, which need a new cook. HDR can cost at most about what post-processing does. Custom depth and local lights are not used by any scene, and occlusion queries stay off because they hid visible objects. The phone's driver reports no draw calls and no GPU time per pass.

### The benchmark scene

`L_DevBenchmark` stands in for a busy moment until real assets exist. It is `L_DevRender` plus 228 simple meshes (85,000 triangles) as trees, buildings, cones and barriers, 12 of them moving, 5 walking template characters of about 3,900 vertices each, and 2 small particle fountains. Its material uses three textures. It has no gameplay, interface, sound or spawning, and the still camera hides the cost of streaming. Expect the real game to cost more.

### Memory

Medium used 666 MB (total PSS) in the test scene: 276 MB graphics, 170 MB Unreal's own allocations, 159 MB the game library, and the rest Java, native and system memory. Almost none of it is game content. A Shipping build should need less, but none has been measured.

### Measuring on a phone

1. Install a Development build that contains the map. For the benchmark map, see [building an APK](ANDROID_BUILD.md#building-an-apk).
2. Unlock the phone and leave it alone. The script stops if another app comes to the front. Add `--touch` if the screen would switch itself off.
   **A graphics preset saved in the game wins over `--profile`.** The log line `Quality preset 2 applied` shows it. Copy the save file to the computer, rename it on the phone for the test, and put it back afterwards.
3. Run the script from the project root. Results, frame data and screenshots go to `Saved/Benchmarks/<name>/`. Keep them out of Git, because the frame data contains device identifiers.

```powershell
# The preset the phone gets by default
python Scripts/phone_benchmark.py --map /Game/Dev/Maps/L_DevBenchmark --seconds 12 --screenshots --name medium
# Another preset. Forcing a profile also selects OpenGL ES unless Vulkan is allowed
python Scripts/phone_benchmark.py --profile Android_High --cvar r.Android.DisableVulkanSupport=0 --name high
# Compare features at full GPU speed
python Scripts/phone_benchmark.py --console "t.MaxFPS 0" --console "r.SetFramePace 120" --case "no bloom: r.BloomQuality=0|1" --name bloom
# Real play: steers itself at top speed, with maximum dust as a case. Add RoadCrash.Invulnerable 1 for collisions
python Scripts/phone_benchmark.py --warmup 40 --console "RoadCrash.Autoplay 1" --console "RoadCrash.Start Endless 3000" --case "dust: RoadCrash.Water=0|-1" --name play
# Ten minutes, for heat
python Scripts/phone_benchmark.py --map /Game/Dev/Maps/L_DevBenchmark --minutes 10 --name sustained
```

The first seconds of a run are uneven, so add a case that changes nothing, with `--settle 12`, and use its numbers. Short runs also flatter the phone: for a decision, add `--warmup 70` to measure after the first minute.

Look at the screenshots too. They showed that High had no particles, which no number revealed.

- Use a Development build for finding costs and a Test build for final numbers. Development builds are slower.
- `stat unit` gives frame times, `stat scenerendering` gives draw calls, and Unreal Insights gives detail.
- Memory: `adb shell dumpsys meminfo com.akashshaw.roadcrash`, total PSS.
- Repeat a run when a decision depends on a small difference. Also run once for ten minutes, because phones slow down as they heat up.

## Checking a preset in the editor

In the level viewport toolbar, open **Preview Platform > Android** and choose Android Vulkan or Android OpenGL at Low, Mid or High. Test at a portrait size: new Play In Editor windows open at 432×960, unless your own editor settings already hold another size. Preview shows the look and most settings. It does not apply the output size, frame pacing or texture pool, and it says nothing about speed on a phone.

In preview, the log warns that some `Engine/Content/BufferVisualization` materials failed to compile. They are engine debug views that forward rendering does not support, so these warnings are safe to ignore.

`/Game/Dev/Maps/L_DevRender` is the test scene: a road, sun, sky and fog, with objects of known size. `/Game/Dev/Maps/L_DevBenchmark` is the [busy scene](#the-benchmark-scene).
