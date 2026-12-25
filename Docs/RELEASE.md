# Releases

How the two editions are built, signed, checked and published.

## Editions

| | Standard | Unlocked |
|---|---|---|
| Package | `com.akashshaw.roadcrash` | `com.akashshaw.roadcrash.unlocked` |
| Name | ROAD CRASH | ROAD CRASH Unlocked |
| Compiler definition | None | `ROADCRASH_UNLOCKED=1` |
| Icon background | `Build/Android/res/` | `Build/Editions/Unlocked/res/` |

The source is the same, and always describes the Standard edition. `Edition::IsUnlocked()` in `Source/RoadCrash/Progress/Edition.h` is fixed when the game is compiled. `FPlayerProgress` asks it whether a level, machine or skin is open. The Unlocked edition writes no invented results, stars or crowns into the save, and the rules of a run never ask for the edition. In the editor, `RoadCrash.Unlocked 1` shows it, if set before play starts.

## Version

`VersionDisplayName` and `StoreVersion` in `Config/DefaultEngine.ini`. Raise `StoreVersion` for every build that is given to anybody.

## The signing key

`Scripts/New-SigningKey.ps1` makes it once, in `RoadCrash-Signing` in the user folder of Windows, outside the repository. Only that Windows user can open the folder. The password is stored encrypted for that user and computer. The folder `Backup` inside holds the key and a recovery note with the password; **copy it to a safe place that is not the same computer.**

**If the key or its password is lost, no later version can be installed over an earlier one,** and players would have to uninstall and lose their progress. Never put either into the repository, a message or a release.

**On another computer:** follow the note in `Backup`.

Unreal can only make a non-debuggable build if it signs it itself, with a password in `DefaultEngine.ini`. The scripts therefore give it a key that is made for that build and deleted afterwards, and sign the APK again with the real key outside the project.

## Building

Commit everything, close the Unreal Editor and Blender, and run in PowerShell from the project root:

```powershell
.\Scripts\Build-Release.ps1                     # both editions
.\Scripts\Build-Release.ps1 -Edition Unlocked   # one of them
.\Scripts\Build-Release.ps1 -CheckOnly          # check the APKs that are there
```

The result is in `Saved/Builds/FinalRelease/v<version>/`: the APKs, `SHA256SUMS.txt`, and the commit they were built from. The script never replaces an APK. If it was stopped, run it again: an edition that is packaged already is not packaged again.

`Scripts/check_apk.py` then reads the finished files: package, name, version, processor, permissions, backup, not debuggable, signature, ZIP alignment and 16 KB pages, and which edition was really compiled in. If one check fails, do not publish.

Then start both on a phone, or on an Android emulator with a Google Play image of Android 11 or later. Such an image runs the ARM program slowly on a PC, which is enough to see that the game starts and plays.

## Publishing

1. Merge into `main`, and make an annotated tag `v<version>` on the commit in `source-commit.txt`. Never move a published tag.
2. Create the release with both APKs and `SHA256SUMS.txt`.
3. Download the files again and compare their checksums.

## Phones to test on

Only the Nothing Phone (2a) with Android 16 has run the game so far. The rest is a plan.

| Group | Example | Graphics chip | Memory | Preset to expect | Look for |
|---|---|---|---|---|---|
| Oldest that can install it | Android 8 or 9 phone from 2017 | Adreno 506 or Mali-T830 | 3 GB | Low, OpenGL ES | Start, black screen, memory, 30 FPS |
| Cheap | Redmi A or 12C, Realme C, Galaxy A0x | PowerVR GE8320, Mali-G52 | 3 to 4 GB | Low | 30 FPS, textures without ASTC, loading times |
| Middle | Redmi Note, Galaxy A3x, Moto G | Adreno 610 to 619, Mali-G57 | 4 to 6 GB | Low or Medium | Which preset it gets, 60 FPS on Medium |
| Upper middle | Galaxy A5x, Pixel 7a | Adreno 6xx and 7xx, Mali-G7x | 6 to 8 GB | Medium | Heat after 15 minutes |
| Fast | Galaxy S, OnePlus, Pixel 9 | Adreno 7xx and 8xx, Xclipse, Mali-G715 | 8 GB or more | High | 60 FPS and heat on High |
| Unusual shapes | Tablet, foldable, a 16 KB page device | Any | Any | Any | Portrait with bars, camera cutouts, start |

## Not covered

The releases are APKs for direct installation. Google Play has further requirements, such as an app bundle, a developer account and its own forms, and none of that is set up. Android also begins to require verified developers for apps from outside the store, so check the current rules before giving the game to a wider circle.

The Unreal Engine licence has to be read at [unrealengine.com/eula](https://www.unrealengine.com/eula) by the person who publishes. Its terms were not confirmed for this page, because the site refuses automated reading. The credits carry a trademark notice for Unreal.
