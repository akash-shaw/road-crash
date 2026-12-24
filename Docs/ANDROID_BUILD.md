# Android builds

No APK has been built from this project yet. The settings below have been checked with Unreal's SDK verification, not on a phone.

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
| AdMob, Google Play services | Off | Not used |
| Default configuration | Development | Choose Shipping when making a release |

On tablets and unfolded phones with Android 16, Unreal asks Android to respect the portrait lock. Android 17 ignores that request for apps targeting API 37, so raising the target API will need a layout that copes with wide screens.

Signing is not configured. Development builds use a debug key.

### Permissions

The project adds no permissions. Unreal's own manifest includes `INTERNET`, `ACCESS_NETWORK_STATE`, `ACCESS_WIFI_STATE`, `WAKE_LOCK`, `MODIFY_AUDIO_SETTINGS`, `VIBRATE` and `CHECK_LICENSE`. No project setting removes them.

The Android File Server plugin, a development tool, also adds foreground service and notification permissions. Before the first release, check the merged manifest of a Shipping build and remove what the game does not need.

### Frame pacing

Unreal's Android frame pacer (Swappy) is on by default. The Low tier presents every second screen refresh, which is 30 FPS on a 60 Hz screen. `Config/DefaultGameUserSettings.ini` caps every tier at 60 FPS.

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

## The first APK build

Expect it to be slow. The project turns off some default plugins, so Unreal cannot use its prebuilt game program and will compile one for this project. That needs the NDK and the C++ tools listed in the [README](../README.md#prerequisites), even though the project has no C++ code.
