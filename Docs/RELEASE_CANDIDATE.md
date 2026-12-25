# Release candidate

Working checklist and results of the branch `perf/release-candidate`, started on 2026-12-25 from the tag `checkpoint/final-content`. Anyone can go on from here: do the first open line. Measurements belong in [PERFORMANCE.md](PERFORMANCE.md), and facts about builds in [ANDROID_BUILD.md](ANDROID_BUILD.md). This file goes away when the branch is merged.

## Checklist

- [x] Baseline on the phone with the build of `81c138b`: Low, Medium, High, first and later starts, memory
- [x] Cause of the stutter that returned every 61 s, and a fix
- [x] Shipping can be packaged
- [x] Saved games are written on current Android versions with the file server plugin off
- [x] No internet permission
- [x] Tips for new players
- [x] A sky of its own for every level
- [x] Sound comes back after muting, measured from the game's own output
- [x] Four simulated players go through the campaign
- [x] Independent code and privacy review, nine findings
- [x] Development and Shipping test copies
- [x] The same measurements with the new build, and memory before and after
- [x] Shipping: speed, memory, start, saving, network
- [x] Interruptions: Home and back, 90 s in the background, quick switches, a stopped app, a call in the menu
- [ ] By hand: a call and the screen turned off in the middle of a run
- [x] Update over the accepted build keeps the saved game: same file, read as 36 stars and 14 crowns
- [x] Independent test in the editor, five faults, all fixed
- [x] Final APKs of commit `88336c3`, in `Saved/Builds/`: `release-candidate` (Development, 169.7 million bytes) and `release-candidate-shipping` (130.9). The Shipping APK was packaged and inspected; the Shipping test copy of `551a15d` was the one that ran on the phone
- [ ] Owner: prices, heat and battery without the cable, listening, other phones

## Bugs found and fixed

| Fault | Effect | How it was found |
|---|---|---|
| Unreal cleared unused objects every 61 s, also in the middle of a run | A frame of 49 ms about once a minute | Frame recordings on the phone |
| Unreal called example.com, google.com and samsung.com at every start | The game was not free of network requests, against its requirement. **The accepted builds do this too** | Android's log |
| The setting for the folder of saved games came only from a development plugin | With the plugin off, nothing could be saved. Never in a build that was handed over | First start of a test copy |
| A Shipping build could not be packaged | The same plugin, and two names that clashed when files are compiled together | First attempt |
| The picture for the ambient light took 17 MB | Memory for detail that is never used | List of the largest resources on the phone |
| Clouds, sun and moon stood in the same place in every level | Repetition | Creative review of the last milestone |
| Settings and the longest result card were cut off on 3:4 screens | The lowest buttons were hard to read on tablets | Independent tester |
| Tips went on for a while after they were switched off, and the one about damage came late | Confusing for new players | Independent tester |
| A paused journey was called Endless | Wrong name | Independent tester |

## Prices: a proposal

The first machine is free, and the rest costs 61 crowns. The game gives 136. Four simulated players played with the real rules and tracks. Their skill is an assumption, not a measurement of people.

| Player | Runs | Broke down | Most tries at one level | Stars of 105 | Crowns without endless mode | All machines owned after |
|---|---|---|---|---|---|---|
| Beginner: overlooks 12% of the rows, plays on as soon as possible | 61 | 26 | 6 (level 5) | 86 | 74 | City, level 21 |
| Casual: overlooks 5%, one more try for goals | 60 | 2 | 2 | 103 | 101 | Beachside, level 14 |
| Regular: overlooks 2%, four more tries | 67 | 0 | 1 | 105 | 124 | Beachside, level 12 |
| Expert: overlooks almost nothing | 50 | 0 | 1 | 105 | 125 | Beachside, level 12 |

So nobody gets stuck, but everything is bought before half of the campaign is over, and a casual player ends with 40 crowns that buy nothing.

**Proposed, not applied:** Jackrabbit 5, Mammoth 10, Camel 16, Rhino 24, skins 3. Everything then costs 85. By the same count a beginner can buy all machines (55) and six of the ten skins, and a casual player everything, near the end. The first price stays, so the first reward comes as early as now. Machines and skins that were bought stay owned, but crowns are what was earned minus what was paid, and the save keeps the price that was paid. So nobody loses anything.

## Star missions and missions without damage

A level never asks for both in one run by accident: each mission is paid by itself and once, also in different runs. Tests play all 35 levels with all five machines and do both missions on the safe route without a hit, so every one is possible with every machine. The star missions of the late levels ask for no more than the safe route gives.

## Phones to test on

Only one phone has ever run the game: Nothing Phone (2a), Mali-G610, Android 16. Everything below is a plan, not a result.

**Provisional minimum:** Android 8, a 64-bit processor, OpenGL ES 3.2, 3 GB of memory. The engine sets the first three. The memory is an estimate: the game needs about 700 MB on Low, and Android closes large apps early on phones with less.

| Group | Example | Graphics chip | Memory | Preset to expect | Look for |
|---|---|---|---|---|---|
| Oldest that can install it | Android 8 or 9 phone from 2017 | Adreno 506 or Mali-T830 | 3 GB | Low, OpenGL ES | Start, black screen, memory, 30 FPS |
| Cheap, common in India | Redmi A or 12C, Realme C, Galaxy A0x | PowerVR GE8320, Mali-G52 | 3 to 4 GB | Low | 30 FPS, textures without ASTC, loading times |
| Middle | Redmi Note, Galaxy A3x, Moto G | Adreno 610 to 619, Mali-G57 | 4 to 6 GB | Low or Medium | Which preset it gets, 60 FPS on Medium |
| Upper middle | Galaxy A5x, Pixel 7a | Adreno 6xx and 7xx, Mali-G7x | 6 to 8 GB | Medium | Heat after 15 minutes |
| Fast | Galaxy S, OnePlus, Pixel 9 | Adreno 7xx and 8xx, Xclipse, Mali-G715 | 8 GB or more | High | 60 FPS and heat on High |
| Unusual shapes | Tablet, foldable, a 16 KB page device | Any | Any | Any | Portrait with bars, camera cutouts, start |

**What each tester does:** install, note the preset in the settings, play levels 1 to 3, one level at night, one endless journey through two tunnels, press Home and come back during a run, take a call, plug in headphones, mute and unmute, close the app and start it again. Then report the phone, Android version, preset, anything uneven, the heat by hand, and whether the progress was still there.

## Before anything can be published

From Google's pages, read on 2026-12-25. Rules change, so check them again.

- [ ] A permanent signing key. **Not created, because that needs the owner's word.** Without it a Shipping build is marked as debuggable, which Google Play refuses
- [ ] An app bundle (AAB) instead of an APK, with Play App Signing. One setting in Unreal, not tried yet
- [ ] A version name and number for the release
- [ ] A developer account. Personal accounts made after November 2023 need a closed test with 12 testers over 14 days. Android also begins to require verified developers for apps from outside the store
- [ ] A privacy policy at a public address, linked in the store **and in the app**, although nothing is collected
- [ ] The data safety form, content rating, target audience, and ads: none
- [ ] Store texts and pictures, a feature graphic and the icon
- [ ] The Unreal licence, read by the owner. For orientation, not confirmed at the source: no payment below one million US dollars of revenue, and the notice that the credits already show
- [ ] A decision about Google's backup of the saved game. Android copies it to the player's own Google account by default, if the player uses that. It can be turned off, but then progress is lost with the phone

Already right: target API 36, 64 bit only, libraries that fit 16 KB memory pages, no advertising, billing or network permission, and the mark as a game that keeps it in portrait on tablets.
