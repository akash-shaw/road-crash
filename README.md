<p align="center"><img src="SourceArt/Branding/Logo.png" alt="ROAD CRASH" width="420"></p>

**ROAD CRASH** is a 3D road-drilling runner for Android phones, played in portrait and fully offline. Steer a drilling machine between three lanes, tear up the road behind you, dodge what stands in the way, collect stars and keep the dust down with water.

<p align="center">
<img src="SourceArt/Branding/Store_1_Drill.png" width="19%"> <img src="SourceArt/Branding/Store_2_Places.png" width="19%"> <img src="SourceArt/Branding/Store_3_Machines.png" width="19%"> <img src="SourceArt/Branding/Store_4_Storm.png" width="19%"> <img src="SourceArt/Branding/Store_5_Night.png" width="19%">
</p>

## Features

- 35 levels in seven environments: Countryside, Snow, Beachside, Village, Modern City, Desert and Mountains
- Endless mode in every environment, and a journey through all of them
- Five machines with their own strengths, and fifteen skins
- Runs that get steadily faster, from 45 to 94 km/h
- Three timed power-ups, and a toolbox that repairs the machine once in a run
- Star goals, optional missions, and crowns to spend in the garage
- Rain, snow, sandstorms, thunder, sunsets and nights
- Original sound and music
- Low, Medium and High graphics
- No ads, purchases, accounts or tracking

## Download and install

Both editions are on the [releases page](https://github.com/akash-shaw/road-crash/releases). The repository is private, so only GitHub users with access to it can open that page.

| | Standard | Unlocked |
|---|---|---|
| File | `ROAD-CRASH-v1.0.0-Standard-arm64.apk` | `ROAD-CRASH-v1.0.0-Unlocked-arm64.apk` |
| Name on the phone | ROAD CRASH | ROAD CRASH Unlocked, with a blue icon |
| Levels, machines, skins | Earned by playing | All open from the first start |
| Rules, speed, damage, times | The same | The same |
| Saved game | Its own | Its own |

Both can be installed side by side.

**You need** Android 8.0 or later, a 64-bit ARM processor and OpenGL ES 3.2. 4 GB of memory is recommended.

1. Download an APK to the phone and open it.
2. Android asks whether the app you opened it with may install apps. Allow it for that app only, and turn it off again afterwards.
3. Tap **Install**.

`SHA256SUMS.txt` beside the APKs lets you check the download. In PowerShell: `Get-FileHash <file>`.

**If an earlier test build is installed,** Android may refuse the new one, because test builds were signed with another key. Uninstall the old build first. That deletes its progress.

## How to play

- Swipe left or right to change lanes. The machine drives and drills by itself.
- Watch the two bars: health, and water. Below half a tank, dust starts to hide the road.
- Power-ups and the toolbox count down on the screen, and blink before they end. Taking the same one again starts its time anew.

| | Effect | Lasts |
|---|---|---|
| Water Jet | Clears the dust and stops water use | 6 s |
| Magnet | Pulls stars from all lanes | 8 s |
| Bumper | The next hit does no damage | 12 s, or until a hit |
| Toolbox | Repairs the machine if it breaks down. Works once in a run | 25 s |

**Graphics:** the game picks a preset for the phone, and the settings can change it. Low runs at 30 FPS, Medium and High aim for 60. If the phone gets hot, use Low.

## Known limitations

- Physical device coverage is limited to one phone model, the Nothing Phone (2a). Other phones, and low-end phones in particular, have not been verified.
- High did not hold 60 FPS all the time on that phone.
- Long sessions on Medium and High made it hot while it was charging over USB. Heat and battery use without a cable have not been measured.
- Uninstalling the game deletes the saved progress. There is no cloud backup.

## Privacy

The game collects nothing and has no permission to use the internet. See [PRIVACY.md](PRIVACY.md).

## Licences

The code and artwork are not under an open-source licence; all rights are reserved. The two fonts, Bungee and Barlow Condensed, are under the SIL Open Font License 1.1; see [THIRD_PARTY.md](Docs/THIRD_PARTY.md). ROAD CRASH uses Unreal Engine. Unreal is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere.

## For developers

### Tools

| Tool | Version |
|---|---|
| Unreal Engine | 5.9.0, with Android platform support |
| Blender | 5.3.1 |
| Git and Git LFS | Git LFS is required; assets do not load without it |
| Python | 3.11 or later, available as `python` |
| Android | SDK Platform 36, Build-Tools 36.0.0 or later, NDK 27.2.12479018 (r27c), CMake 3.22.1 |
| Java | 21, the one bundled with Android Studio |
| Windows C++ | Visual Studio or Build Tools 2026 with MSVC v14.50, Windows 11 SDK 10.0.26100, .NET Framework 4.8 SDK and Targeting Pack |

### Get the project

You need an SSH key registered with GitHub. In Git Bash:

```sh
git lfs install
git clone git@github.com:akash-shaw/road-crash.git
cd road-crash
git config core.longpaths true
cp Scripts/git-hooks/pre-commit .git/hooks/pre-commit
```

Then do the one-time [local settings](Docs/GIT_WORKFLOW.md#local-settings) step.

### Open and build it

Build the C++ code before the first launch, with the Unreal Editor closed. In PowerShell, from the project root:

```powershell
.\Scripts\Set-BuildEnv.ps1
& "$env:UE_ROOT\Engine\Build\BatchFiles\Build.bat" RoadCrashEditor Win64 Development "-Project=$PWD\RoadCrash.uproject"
```

Then open `RoadCrash.uproject`. The first launch is slow, because Unreal rebuilds its caches.

- APKs for testing: [ANDROID_BUILD.md](Docs/ANDROID_BUILD.md)
- Both release editions, signing and publishing: [RELEASE.md](Docs/RELEASE.md)
- Branches, assets and what stays out of Git: [GIT_WORKFLOW.md](Docs/GIT_WORKFLOW.md)
- Everything else: [PROJECT_MAP.md](Docs/PROJECT_MAP.md)
