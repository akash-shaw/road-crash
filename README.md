# ROAD CRASH

ROAD CRASH is a mobile game built with Unreal Engine. It is developed for Android first and designed to be playable offline.

**Status:** the project is set up for mobile, with one test map. There is no gameplay or game content yet. See [Docs/PROGRESS.md](Docs/PROGRESS.md).

## Prerequisites

| Tool | Version |
|---|---|
| Unreal Engine | 5.9.0, with Android platform support |
| Blender | 5.3.1 |
| Git and Git LFS | Git LFS is required; assets do not load without it |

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

Open `RoadCrash.uproject` with Unreal Engine 5.9. The first launch is slow because Unreal rebuilds its local caches.

For Android, set the SDK, NDK and Java paths in **Project Settings > Platforms > Android SDK**. Unreal stores them per user, outside this repository.

Android builds started from a terminal do not read those paths. Run `.\Scripts\Set-BuildEnv.ps1` in that terminal first; see [Docs/ANDROID_BUILD.md](Docs/ANDROID_BUILD.md).

## Working on the project

Read [Docs/GIT_WORKFLOW.md](Docs/GIT_WORKFLOW.md) before making changes. It covers asset locking, branches and what must stay out of Git.

| Document | Covers |
|---|---|
| [PROGRESS.md](Docs/PROGRESS.md) | What is done, what is untested and what comes next |
| [DECISIONS.md](Docs/DECISIONS.md) | Open decisions, plugins, content folders and naming |
| [PERFORMANCE.md](Docs/PERFORMANCE.md) | Renderer and quality presets |
| [ANDROID_BUILD.md](Docs/ANDROID_BUILD.md) | Android settings and terminal builds |
