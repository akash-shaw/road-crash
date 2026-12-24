---
name: unreal-editor
description: Works in the live Unreal Editor through MCP for Blueprints, materials, levels, imports, Play In Editor, screenshots and editor Python. Use for any task that inspects or changes Unreal assets.
---

# Unreal Editor over MCP

One agent at a time. The editor must be open with this project; the server is `http://127.0.0.1:8000/mcp`. If its tools are missing, search for `unreal-mcp`, or ask the owner to open the editor. Check `Test-MachineReady.ps1 -For Editor` before starting it yourself.

## Find the right tool

Do not call `list_toolsets`; the answer is about 10,000 tokens. Call `describe_toolsets` with one name from this table, then `call_tool`.

| Work | Toolset |
|---|---|
| Blueprint graphs | `BlueprintToolsets.BlueprintToolset`, `BlueprintToolsets.BlueprintDslToolset` |
| Find, move, validate assets | `EditorToolset.AssetToolset` |
| Actors, levels | `EditorToolset.ActorToolset`, `EditorToolset.LevelToolset` |
| Materials, instances | `EditorToolset.MaterialToolset`, `EditorToolset.MaterialInstanceToolset` |
| Meshes, LODs, collision | `EditorToolset.StaticMeshToolset`, `EditorToolset.SkeletalMeshToolset` |
| Textures, sound import | `EditorToolset.TextureToolset`, `EditorToolset.SoundWaveToolset` |
| Data assets, tables | `EditorToolset.DataAssetToolset`, `EditorToolset.DataTableToolset` |
| Widgets | `UMGEditor.WidgetBlueprintEditorSubsystem` |
| Particles | `NiagaraToolsets.NiagaraToolset_System` |
| Play In Editor, viewport, selection | `EditorToolset.EditorAppToolset` |
| Screenshots | `SceneCaptureToolset.SceneCaptureToolset` |
| Press keys in a running game | `InputToolset.InputToolset` |
| Log, console variables | `Engine.LogSubsystem`, `Engine.ConsoleSubsystem` |
| Automation tests | `AutomationTestToolset.AutomationTestToolset` |
| CPU, GPU, CSV profiles | `PerfToolset.StatsToolset`, `PerfToolset.GpuProfilerToolset`, `PerfToolset.CsvProfilerToolset` |
| Anything else | `editor_toolset.toolsets.python_scripting.PythonScriptingTools`, tool `execute_python` |

`execute_python` takes `{"script": {"language": "Python", "content": "..."}}`. `print` goes to the output log, not to the result: read `Saved/Logs/RoadCrash.log` (`LogPython` lines), or make the last line an expression to have it returned. It is not sandboxed, so use it only on this project's assets. Do not use the shell or file system toolsets.

### Smoke test recipe

These calls are known to work, so they need no lookup first:

1. `EditorToolset.EditorAppToolset`: `IsPIERunning`, then `StartPIE`.
2. `SceneCaptureToolset.SceneCaptureToolset`: `CaptureGameViewport` with `{"world": {"refPath": "/Game/Dev/Maps/UEDPIE_0_L_DevRender.L_DevRender"}, "maxResolution": 960}`. For another map, change the path and keep the `UEDPIE_0_` prefix.
3. `EditorToolset.EditorAppToolset`: `StopPIE`.
4. Search `Saved/Logs/RoadCrash.log` for `Error:` and `Warning:` lines added since step 1. The log is too large to read whole.

## Work safely

- Look before changing: does the asset exist, who uses it, are there unsaved packages?
- Stop Play In Editor before editing or saving. Saves fail while it runs.
- Save only the assets you own, by name. Do not use "save all".
- Tracked assets may be read-only until locked: run `git lfs lock <path>`. Never choose "Make Writable".
- Move or rename through the editor, then fix up redirectors.
- Results can arrive later as a background notification. Wait for it instead of calling again.
- Asking the editor to quit ends that call with "outcome unknown". That is expected; check that the process closed.

## Blueprints

Use Blueprints for presentation, configuration and wiring, and C++ for rules, repeated spawning and anything per frame. Keep graphs small, avoid Event Tick, and avoid hard references to heavy assets. Compile, and fix every warning.

## Materials

- Start from an existing master material and make an instance. A new master needs a reason.
- Opaque and unlit or simply lit by default. Masked costs more, and translucent costs most because of overdraw.
- Keep to the budgets in `Docs/PERFORMANCE.md`. Use a Quality Switch where a cheaper Low version helps.
- `SkyAtmosphere` nodes render black here, because the feature is off.

## Validate

1. Read the log for new errors and warnings.
2. Run Data Validation on the changed assets.
3. Play In Editor in a portrait window (432×960) and take a screenshot. Look at it.
4. If looks or cost changed, preview Android at Low and High: **Preview Platform > Android** in the viewport toolbar. In this mode, warnings about `BufferVisualization` materials are harmless.
