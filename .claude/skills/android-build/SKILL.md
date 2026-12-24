---
name: android-build
description: Builds a Development APK and installs, runs and reads logs from the game on an Android phone over ADB. Use for packaging, installing or testing on a device.
---

# Android build and device test

Settings and reasons are in `Docs/ANDROID_BUILD.md`. Build only when the task needs a phone or changes packaging. Editor checks come first.

## Before building

1. `git status -sb`: know which commit you are building.
2. `.\Scripts\Set-BuildEnv.ps1 -CheckOnly`: Java must be 21, from Android Studio.
3. `.\Scripts\Test-MachineReady.ps1 -For Package`. If the editor or Blender uses the memory and you did not start it, ask the owner to close it.

## Build

Environment and variables do not survive between tool calls, so put the setup and the command in **one** PowerShell call:

```powershell
.\Scripts\Set-BuildEnv.ps1
& "$env:UE_ROOT\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$PWD\RoadCrash.uproject" `
  -platform=Android -cookflavor=Multi -clientconfig=Development `
  -build -cook -stage -pak -package -archive "-archivedirectory=$PWD\Saved\Builds" -unattended -nop4 -utf8output
```

The APK is `Saved/Builds/Android_Multi/RoadCrash-arm64.apk`. Run the command in the background; times are in `Docs/ANDROID_BUILD.md`. Judge it by the exit code and the APK, not by the last log line. On failure, use the `diagnose-failure` skill.

After a change to plugins, permissions or Android settings, read the manifest with `aapt2.exe dump badging <apk>` and compare it with `Docs/ANDROID_BUILD.md`. The engine adds permissions of its own.

Do not create signing keys or Shipping builds without the owner's request.

## Install and run

The owner connects the phone, accepts USB debugging and unlocks it. The game does not draw behind the lock screen.

```powershell
.\Scripts\Set-BuildEnv.ps1
Set-Alias adb "$env:ANDROID_HOME\platform-tools\adb.exe"
adb devices -l
adb install -r "<apk>"
adb logcat -c
adb shell monkey -p com.akashshaw.roadcrash -c android.intent.category.LAUNCHER 1
```

Wait for the game to start and do the test. Only then save the log, or later errors will be missing:

```powershell
.\Scripts\Set-BuildEnv.ps1
$adb = "$env:ANDROID_HOME\platform-tools\adb.exe"
& $adb pull /sdcard/Android/data/com.akashshaw.roadcrash/files/UnrealGame/RoadCrash/RoadCrash/Saved/Logs/RoadCrash.log Saved\device.log
& $adb logcat -d -b crash   # Java and native crashes; engine lines do not appear in logcat
& $adb shell screencap -p /sdcard/roadcrash.png
& $adb pull /sdcard/roadcrash.png Saved\device.png
& $adb shell rm /sdcard/roadcrash.png
```

For frame times, `adb shell "am broadcast -a android.intent.action.RUN -e cmd 'stat unit'"` shows them on screen; send it again to hide them.

Uninstalling deletes the game's saved data on the phone, so ask first. Do not touch other apps or phone settings.

## Check

Starts without a crash; portrait and fullscreen; drawing correct around the cutout; the chosen device profile and graphics API in the log; touch works; survives home, resume and screen off; and the requested permissions are expected. Then measure with the `performance-audit` skill.

Record the phone, Android version, GPU, preset, commit and results in `Docs/PERFORMANCE.md` or `Docs/PROGRESS.md`. A helper agent returns them to the lead instead.
