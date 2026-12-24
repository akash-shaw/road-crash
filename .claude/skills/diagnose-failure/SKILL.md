---
name: diagnose-failure
description: Finds the real cause of a failed compile, cook, package, APK install, editor start, crash or MCP connection without reading whole logs. Use when a build or run fails or behaves strangely.
---

# Diagnose a failure

Epic ships detailed guides with the engine. `.\Scripts\Set-BuildEnv.ps1 -CheckOnly` prints the Unreal folder. Read the guide that fits, in `Engine\Extras\AgentTools\Skills\` there:

| Problem | Guide |
|---|---|
| Compile, link, `.Build.cs`, UnrealBuildTool | `unreal-build-diagnosis\SKILL.md` |
| Cook, editor or game log, crash | `unreal-log-triage\SKILL.md` |
| Unattended run that hangs or does nothing | `unreal-headless-run\SKILL.md` |

The guides use `RunUBT.bat`. This installed engine does not have it; use `Engine\Build\BatchFiles\Build.bat` with the same arguments.

Start with the digest, not the log:

```powershell
.\Scripts\Set-BuildEnv.ps1   # in the same call; the environment does not survive between calls
python "$env:UE_ROOT\Engine\Extras\AgentTools\ue_log_digest.py" Saved\Logs\RoadCrash.log
```

## Method

1. Take the exit code and the **first** error. Later errors are often consequences.
2. Ask what changed since it last worked: `git log --oneline -5`, `git diff --stat`, plugins, settings.
3. Form one explanation, and test it with the cheapest check that could prove it wrong.
4. Fix the cause. Do not hide the error, delete caches at random or reinstall tools. Deleting `Intermediate/` or `DerivedDataCache/` needs a reason, and rebuilding them is slow.
5. Repeat the original failing step to confirm the fix.

## Known in this project

| Symptom | Cause |
|---|---|
| Gradle or Java version error | The terminal uses the machine's Java 25. Run `Set-BuildEnv.ps1` in that window |
| Works in the editor, missing on the phone | The plugin is Editor-only in `RoadCrash.uproject`, or the asset is only reached by a path string |
| A quality setting has no effect | `DefaultEngine.ini` overrides it, or the variable cannot be set by a scalability file |
| Asset will not save | Play In Editor is running, or the file is not locked |
| Assets are tiny text files | Git LFS content is missing: `git lfs pull` |
| UBT export fails with a file in use | The output name matches UBT's own log name; choose another |
| Unreal MCP tools missing | The editor is closed, still starting, or the project server is not approved in Claude Code |
| Blender tools fail to connect | Blender is closed, or its MCP add-on is not connected |

Add a row when a problem is likely to come back.
