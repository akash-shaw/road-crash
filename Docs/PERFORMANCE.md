# Rendering and performance

Unreal's desktop template settings were replaced with a setup for phones. The frame rates are targets, and the preset values are starting points. Only one phone has been [measured](#measurements), briefly, on High.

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
| 3D render scale | 70% | 85% | 100% |
| Anti-aliasing | None | FXAA | 4× MSAA |
| Sun shadows | None | 1024, one cascade | 2048, two cascades |
| View distance | 60% | 80% | 100% |
| Mesh LOD switching | 1.5× earlier | 1.2× earlier | Normal |
| Material quality | Low | Medium | High |
| Particles (Niagara level) | 0 | 1 | 2 |
| Texture detail | One mip lower | Full | Full |
| Texture memory pool | 200 MB | 400 MB | 700 MB |
| Bloom quality | Off | 1 | 3 |
| Depth of field, light shafts, refraction | Off | Off | Allowed, only if a scene uses them |

Level 3 repeats High because Unreal gives the newest GPUs level 3.

Output never exceeds the phone's own resolution. In portrait, `r.MobileContentScaleFactor` sets the **height** (1280 × the value) and the width follows the screen shape. In landscape it sets the shorter side, so landscape values from guides or other projects look too soft here.

**Low has no real-time shadows**, so characters and obstacles will need a cheap blob shadow to look grounded.

### Where the values live

- `Config/Android/AndroidScalability.ini`: what each level means.
- `Config/DefaultDeviceProfiles.ini`: resolution for each GPU tier, and the Low tier's 30 FPS pacing.
- Unreal's `BaseDeviceProfiles.ini`: which GPU gets which tier. Unrecognized GPUs get Medium, except unrecognized Adreno and Mali GPUs with Vulkan on Android 10 or later, which get High.

Do not add `r.Mobile.AntiAliasing` or other preset values to `DefaultEngine.ini`. They would override every preset.

### For later work

- **Settings menu:** call `SetOverallScalabilityLevel` on Game User Settings with 0, 1 or 2, then apply and save. Output size and 30 FPS pacing come from the device profile and do not change with it, so a manual preset also needs to set the frame rate limit.
- **Materials:** use a Quality Switch node where a cheaper Low version is worthwhile.
- **Meshes:** give every repeated mesh LODs.
- **Particles:** set Niagara scalability for levels 0, 1 and 2.

## Budgets

**Provisional.** These are starting points for a stylized game with one main character or vehicle and a repeating road. They are not hardware limits. Replace them with evidence once phones have been measured.

| Per frame, in the busiest normal scene | Low | Medium | High |
|---|---|---|---|
| Target | 30 FPS | 60 FPS where possible | 60 FPS |
| Frame time limit | 33.3 ms | 16.7 ms | 16.7 ms |
| Working goal, leaving room for heat | 26 ms | 13 ms | 13 ms |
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
| Main character | 12,000 triangles, 60 bones, 4 bone influences for each vertex, 2 materials |
| Other animated objects | 4,000 triangles, 30 bones, 1 material |
| Animation | 1 ms of game thread. Off-screen characters do not update |
| Memory used by the app on the phone | 1.0 GB on Low, 1.5 GB on Medium, 2.0 GB on High |
| Texture memory | The pool sizes in the preset table |
| APK | 200 MB |
| Cold start to a usable screen | 10 seconds on a Medium phone |
| Restarting a run | 1 second, with no loading screen |

A feature that uses more than about 1 ms, 25 MB of memory or 10 MB of APK needs a short note on what players gain from it. Going over a budget is allowed if the whole frame still meets its target and the reason is recorded here.

## Measurements

Add one row for each run on a phone:

| Date | Commit | Phone, GPU, Android | Preset and API | Scene | Game / Draw / GPU ms | Memory | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-24 | `27b0e3c` | Nothing Phone (2a), Mali-G610 MC4, Android 16 | High, Vulkan, 1072×2400 | `L_DevRender`, still camera | 5.5–7.0 / 4.5–6.2 / 17.1–17.5 | 748 MB total PSS | Development build, three `stat unit` readings within about a minute. Whole frame 18.1–19.3 ms, about 52–55 FPS. Start to first scene about 4 seconds |

**High misses 60 FPS on this phone**, even in the almost empty test scene, and the GPU is the limit. Unreal does not know this GPU by name, so it uses the `Android_Unknown_Vulkan` profile, which selects High. Compare Medium on this phone before the first real scene, then decide whether to make High cheaper or give this phone Medium.

- Use a Development build for finding costs and a Test build for final numbers. Development builds are slower.
- `stat unit` gives frame times, `stat scenerendering` gives draw calls, and Unreal Insights gives detail.
- Memory: `adb shell dumpsys meminfo com.akashshaw.roadcrash`, total PSS.
- Repeat each run three times. Also run once for ten minutes, because phones slow down as they heat up.

## Checking a preset in the editor

In the level viewport toolbar, open **Preview Platform > Android** and choose Android Vulkan or Android OpenGL at Low, Mid or High. Test at a portrait size: new Play In Editor windows open at 432×960, unless your own editor settings already hold another size. Preview shows the look and most settings. It does not apply the output size, frame pacing or texture pool, and it says nothing about speed on a phone.

In preview, the log warns that some `Engine/Content/BufferVisualization` materials failed to compile. They are engine debug views that forward rendering does not support, so these warnings are safe to ignore.

`/Game/Dev/Maps/L_DevRender` is the test scene: a road, sun, sky and fog, with objects of known size.
