# Android builds

A Development APK builds, and runs on one phone. Results are in [PROGRESS.md](PROGRESS.md) and [PERFORMANCE.md](PERFORMANCE.md#measurements).

## Settings

These live in `Config/DefaultEngine.ini` and `Config/DefaultGame.ini`.

| Setting | Value | Why |
|---|---|---|
| Package name | `com.akashshaw.roadcrash` | Confirmed. Google Play never allows it to change after the first upload |
| Minimum API | 26 (Android 8.0) | Provisional, and the engine default |
| Target API | 36 | [Required by Google Play](https://developer.android.com/google/play/requirements/target-sdk) for new apps |
| CPU | ARM64 only | Google Play requires 64-bit; x86 would only help emulators |
| Graphics | Vulkan and OpenGL ES 3.1 | Unreal's device profiles use Vulkan only on GPUs they trust. Other phones need OpenGL ES |
| Vulkan SM5 (desktop renderer) | Off | Meant for high-end phones only |
| Textures | ASTC and ETC2 | ASTC suits most devices; ETC2 covers older OpenGL ES phones |
| Orientation | Portrait, fixed | Confirmed. The screen does not rotate, not even upside down |
| Screen shape | Up to 2.4:1 | The engine default. Android adds bars on longer screens |
| Display | Fullscreen, drawing behind the camera cutout | In portrait the cutout is at the top and the gesture bar at the bottom, so UI must stay inside a Safe Zone widget |
| Data inside the APK | On | One file to install, with no separate OBB |
| AdMob, Google Play support, in-app purchases | Off | Not used. See [Google libraries](#google-libraries) |
| Default configuration | Development | Releases are Shipping, made by `Build-Release.ps1` |

On tablets and unfolded phones with Android 16, Unreal asks Android to respect the portrait lock. Android 17 ignores that request for apps targeting API 37, so raising the target API will need a layout that copes with wide screens.

Test builds use a debug key. Releases have a permanent key; see [RELEASE.md](RELEASE.md).

Cloud backup and transfer to another phone are off, in `Source/RoadCrash/RoadCrash_Android.xml` and `Build/Android/res/xml/data_extraction_rules.xml`.

### Permissions

What remains: `ACCESS_NETWORK_STATE`, `WAKE_LOCK`, `MODIFY_AUDIO_SETTINGS` and `VIBRATE`. The first stays because Unreal asks for the state of the connection when it starts, and would crash without it.

`Source/RoadCrash/RoadCrash_Android.xml` changes the manifest. It removes `INTERNET`, `ACCESS_WIFI_STATE` and `CHECK_LICENSE`, which Unreal always adds, and marks the app as a game, so that Android 16 keeps it in portrait on tablets. The Android File Server plugin is off in the project, because it added foreground service and notification permissions.

### Where the game saves

`bUseExternalFilesDir=True` is needed. Without it Unreal writes to a shared folder that current Android versions refuse. A Development build then saves in `Android/data/<package>/files`, and a **Shipping build in the private folder of the app**. So progress does not move from a Development build to a Shipping build.

### Google libraries

- **Billing:** the engine asks for the Google Play billing permission by default, even with its Google Play plugin off. `bSupportsInAppPurchasing=False` in `Config/DefaultEngine.ini` removes it, and the project check keeps it that way.
- **Play Games and Google sign-in:** the APK contains these libraries although Google Play support is off. Unreal's Android startup code imports them, so they cannot be removed without changing the engine. The project does not use them.
- **Ads and tracking:** the APK contains no ad, analytics or attribution SDK. A few references to Firebase names come with Google's libraries; Firebase itself is not included.

### Frame pacing

Unreal's Android frame pacer (Swappy) is on by default. `URoadCrashSettings` limits Low to 30 FPS and the others to 60, and paces the others for 120 Hz on screens that support it; the reason is in [DECISIONS.md](DECISIONS.md#gameplay).

## Building from a terminal

Unreal's editor finds the Android tools through its own settings, but terminal builds do not. Run this first, in PowerShell from the project root:

```powershell
.\Scripts\Set-BuildEnv.ps1
```

It finds Unreal, the Android SDK and NDK, and Android Studio's Java 21, and checks them against the versions this engine requires. It then sets the environment for that PowerShell window only. If something is missing, it lists every problem and changes nothing. Use `-CheckOnly` to check without setting anything.

It ignores an existing `JAVA_HOME`, because Unreal's Android build does not support newer versions such as Java 25.

If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope Process Bypass` in the same window.

If a tool is in an unusual place, create `Scripts/BuildEnv.local.json`. Git ignores it. All keys are optional:

```json
{
  "EngineRoot": "D:/UE_5.9",
  "AndroidSdk": "D:/Android/Sdk",
  "AndroidNdk": "D:/Android/Sdk/ndk/27.2.12479018",
  "JavaHome": "D:/Android Studio/jbr"
}
```

Then verify the SDKs:

```powershell
& "$env:UE_ROOT\Engine\Build\BatchFiles\RunUAT.bat" Turnkey -command=VerifySdk -platform=Android+Win64 "-project=$PWD\RoadCrash.uproject"
```

## Building an APK

Close the Unreal Editor and Blender. In PowerShell, from the project root:

```powershell
.\Scripts\Package-Android.ps1 -Name my-build              # Development
.\Scripts\Package-Android.ps1 -Name my-ship -Shipping     # what players would get, with the debug signature
.\Scripts\Package-Android.ps1 -Name my-test -TestCopy     # installed beside the game, as com.akashshaw.roadcrash.test
```

Releases are made with another script; see [RELEASE.md](RELEASE.md#building).

The script checks that the computer is ready, and never replaces an APK. The result is in `Saved/Builds/<name>/Android_Multi/`, and the log in `Saved/pack-<name>.log`. Git ignores both. The folder also holds install scripts, and the symbols for reading crash reports. Unreal builds its own game program for this project, because the project turns off some default plugins.

Use `-TestCopy` for measurements, so that a player's saved game is never touched. Set `ROADCRASH_PACKAGE=com.akashshaw.roadcrash.test` for `Scripts/phone_benchmark.py`. The script changes `Config/DefaultEngine.ini`, and for the Unlocked edition the icon, for the time of the build. If a build was stopped in the middle, the next build puts them back from `Saved/BeforePackaging/`.

On the development computer (8 cores, 16 GB RAM) the first build took 12.5 minutes: 45 seconds of C++, 8 minutes of cooking, mostly shaders, and 3 minutes of packaging. The cook used 3.4 GB of memory at its peak. Later builds take 1.5 to 3 minutes.

To include the benchmark map, add `"-map=/Game/Dev/Maps/L_DevRender+/Game/Dev/Maps/L_DevBenchmark"` before `-build` in the script. Leave it out of normal builds.

### What the APK contains

Checked in the Development APK of the first playable version on 2026-12-24:

| Item | Value |
|---|---|
| Size | 140 MB. The parts below were measured on the earlier build without a game: the library was 80 MB and the game data 53 MB. Vulkan validation layers, which are for development, add 8 MB |
| Version | 1.0, version code 1, both engine defaults |
| Signing | Android debug key. It cannot be uploaded to Google Play |
| Textures | ASTC and ETC2 |
| OpenGL ES | The manifest requires 3.2, although the setting is named ES 3.1 |

### Where the size comes from

This was measured before the game had content. The first playable version did not make the APK larger, because its test maps are left out. Nearly all of the APK is a fixed cost of the engine. These sizes use 1 MB = 1,000,000 bytes, which makes the 141 MB APK 148 MB:

| Part, compressed in the APK | Size | Notes |
|---|---|---|
| Game library, `libUnreal.so` | 80 MB | Mostly engine code. Smaller in a Shipping build |
| Shaders | About 20 MB | Two sets, for Vulkan and OpenGL ES |
| Vulkan validation layer | 8 MB | Development builds only |
| Fonts and text support | About 14 MB | Includes a 5.4 MB debug font, interface fonts, translations of engine text, and language data |
| Android and Google Java code | 4 MB | See [Google libraries](#google-libraries) |
| Everything else | About 21 MB | Engine content, configuration and the test maps |

No size cuts were made, because the APK is inside its 200 MB budget. The Shipping APK of 2026-12-25 has 124.8 MB, against 161.8 for Development. Measure a Shipping build first. After that, the safest savings are engine translations and debug fonts, then supporting only one graphics API if testing on more phones allows it.

## Installing on a phone

1. On the phone, turn on **Developer options** and **USB debugging**, connect it by USB and accept the prompt.
2. In PowerShell, from the project root:

```powershell
.\Scripts\Set-BuildEnv.ps1
adb devices -l
adb install -r Saved\Builds\Android_Multi\RoadCrash-arm64.apk
adb logcat -c
adb shell monkey -p com.akashshaw.roadcrash -c android.intent.category.LAUNCHER 1
```

`adb devices` must list the phone as `device`, not `unauthorized`. Keep the phone unlocked, because the game does not start drawing behind the lock screen. The game writes its log to a file on the phone; the `android-build` skill in `.claude/skills/` has the command to copy it, and what to check. The line `LogRoadCrash: BP_GameMode_C started on L_Game` shows that the project's C++ runs.
