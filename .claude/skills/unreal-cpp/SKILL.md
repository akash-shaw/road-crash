---
name: unreal-cpp
description: Creates and compiles Unreal C++ for this project, including new classes, module dependencies and automation tests. Use when adding or changing anything under Source.
---

# Unreal C++

Read `Docs/ARCHITECTURE.md` for structure. The coding rules load from `.claude/rules/unreal-cpp.md` when you open a file in `Source/`.

## Compile

Environment and variables do not survive between tool calls, so put the setup and the command in **one** PowerShell call, from the project root:

```powershell
.\Scripts\Set-BuildEnv.ps1
.\Scripts\Test-MachineReady.ps1 -For Compile
$ubt = "$env:UE_ROOT\Engine\Build\BatchFiles\Build.bat"
$common = 'Win64', 'Development', "-Project=$PWD\RoadCrash.uproject"
& $ubt RoadCrashEditor $common -Module=RoadCrash -NoLink   # or another command from the table
```

Use the first check that can prove the change:

| Changed | Command |
|---|---|
| `.Build.cs`, `.Target.cs`, `.uproject` | `& $ubt RoadCrashEditor $common -Mode=JsonExport "-OutputFile=$PWD\Saved\ubt-rules.json"` |
| One `.cpp` | `& $ubt RoadCrashEditor $common "-SingleFile=<full path>"` |
| One module | `& $ubt RoadCrashEditor $common -Module=RoadCrash -NoLink` |
| Before finishing | `& $ubt RoadCrashEditor $common` |

- Close the editor before linking, if you started it; otherwise ask. For changes inside `.cpp` files only, Live Coding works with the editor open: `LiveCodingToolset.LiveCodingToolset` over MCP.
- Run one UnrealBuildTool at a time. Clean only with a reason.
- After changing a class layout or adding a `UPROPERTY`, do a full build and restart the editor.
- If a build fails, use the `diagnose-failure` skill.

## Tests

Put automation tests in `Source/RoadCrash/Tests/`, inside `#if WITH_DEV_AUTOMATION_TESTS`, named `RoadCrash.<Area>.<Case>`. Run them as `Docs/TESTING.md` describes.
