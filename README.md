# ROAD CRASH

ROAD CRASH is a 3D road-drilling runner for Android phones, played in portrait and fully offline. It is built with Unreal Engine.

**Status:** the content is complete: seven environments with 35 levels, endless mode, five machines with fifteen skins, all screens, music and sound. A release candidate is being tested on the branch `perf/release-candidate`. It is not ready for release: other phones, permanent signing and wide testing come next. See [Docs/PROGRESS.md](Docs/PROGRESS.md).

## Prerequisites

| Tool | Version |
|---|---|
| Unreal Engine | 5.9.0, with Android platform support |
| Blender | 5.3.1 |
| Git and Git LFS | Git LFS is required; assets do not load without it |
| Python | 3.9 or later, available as `python`, for the commit checks |

For Android builds:

- Android SDK Platform 36 and Build-Tools 36.0.0
- Android NDK 27.2.12479018 (r27c)
- CMake 3.22.1
- Java 21 (the JBR bundled with Android Studio)

For C++ work on Windows:

- Visual Studio or Build Tools 2026 with MSVC v14.50
- Windows 11 SDK 10.0.26100
- .NET Framework 4.8 SDK and Targeting Pack

## Get the project

You need access to this private repository and an SSH key registered with GitHub.

```sh
git lfs install
git clone git@github.com:akash-shaw/road-crash.git
cd road-crash
git config core.longpaths true
cp Scripts/git-hooks/pre-commit .git/hooks/pre-commit
```

Run these in Git Bash. Then do the one-time [local settings](Docs/GIT_WORKFLOW.md#local-settings) step before opening the project.

## Open the project

The project has C++ code, so build it before the first launch, with the Unreal Editor closed. In PowerShell, from the project root:

```powershell
.\Scripts\Set-BuildEnv.ps1
& "$env:UE_ROOT\Engine\Build\BatchFiles\Build.bat" RoadCrashEditor Win64 Development "-Project=$PWD\RoadCrash.uproject"
```

`Set-BuildEnv.ps1` also checks the Android tools, and stops if they are missing.

Then open `RoadCrash.uproject` with Unreal Engine 5.9. The first launch is slow because Unreal rebuilds its local caches.

For Android, set the SDK, NDK and Java paths in **Project Settings > Platforms > Android SDK**. Unreal stores them per user, outside this repository.

Android builds started from a terminal do not read those paths. Run `.\Scripts\Set-BuildEnv.ps1` in that terminal first; see [Docs/ANDROID_BUILD.md](Docs/ANDROID_BUILD.md).

## Working on the project

Read [Docs/GIT_WORKFLOW.md](Docs/GIT_WORKFLOW.md) before making changes. It covers asset locking, branches and what must stay out of Git.

[Docs/PROJECT_MAP.md](Docs/PROJECT_MAP.md) lists every document, folder and script. Start with [PROGRESS.md](Docs/PROGRESS.md) and [GAME_DESIGN.md](Docs/GAME_DESIGN.md).

The project is set up for Claude Code. [AI_WORKFLOW.md](Docs/AI_WORKFLOW.md) explains the agents, skills and automatic checks. Open the project folder itself in VS Code, so that Claude Code finds them.
