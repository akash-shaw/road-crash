# Progress

## Done

- Development environment, Git and Git LFS.
- Mobile-first foundation: renderer, quality presets, Android settings, plugin cleanup, terminal build script and test map.
- Portrait orientation and the final package name.
- Setup for AI-assisted development: instructions, agents, skills, automatic checks, standards and budgets.
- C++ foundation: one runtime module, a default game mode, and automation tests.
- First Development APK, inspected and run on one phone.
- **First playable vertical slice: completed and accepted by the owner on 2026-12-24**, tagged `v0.1.0-vertical-slice`. One countryside level and endless mode, with the drill machine, three lanes, broken road, four obstacles, health, water, dust, stars, score, all screens, settings, sound and vibration. Measured and tuned on the phone. The owner played it on the phone and accepted the current gameplay, controls, balance, presentation and vibration.
- Performance baseline on that phone: all three presets, a benchmark scene and a measuring script. Unknown GPUs now get Medium.
- **Production assets. Part of the build that the owner played on 2026-12-25.** Game design completed with provisional defaults, and an [art direction](ART_DIRECTION.md). Three machines with seven skins and their own stats and motion; new pothole, barrier, pipes, van, star, bottle, broken road, finish, rubble, dust and smoke. Models only: crown and repair toolbox. The scenery keeps its prototype models. Machines can be changed only with a console command.
- **Overnight content. The owner played it on the phone on 2026-12-25 and reported that everything works well.** The provisional prices, automatic toolbox, endless rewards and fixed weather of the levels stay. Five countryside levels with new scenery, five kinds of weather and light, stars, crowns, missions, garage, three power-ups, toolbox revival, endless mode with rewards, protected saving, and all screens in a design of their own. Numbers are in [GAME_DESIGN.md](GAME_DESIGN.md).
- **Full campaign.** All seven environments and 35 levels, a tunnel journey as the second endless mode, five machines with three skins each, and an economy for 35 levels. Balance and prices are provisional. Numbers are in [GAME_DESIGN.md](GAME_DESIGN.md).
- **Final content. Accepted by the owner on 2026-12-25.** New screens, workshop garage, painted skins, uneven road breaking, new dust and smoke, a route of its own for every level, a finale, five pieces of music, all new sounds, logo, app icon, splash screen and store pictures. Rules and balance did not change.
- **Release candidate.** The stutter once a minute is gone, the game asks for no internet permission, tips for new players, and settings for Shipping builds.
- **Version 1.0.0.** Power-ups and the toolbox run out, every run gets clearly faster, the garage costs 85 crowns, and there are two editions; see [RELEASE.md](RELEASE.md).

## Checked on 2026-12-24

| Check | Result |
|---|---|
| Editor opens the project and `L_DevRender`, with no errors | Pass |
| Play In Editor | Pass |
| Unreal MCP after the plugin changes | Pass |
| Unreal loads portrait, the package name and the portrait resolution of each tier | Pass |
| Android preview: Vulkan Low, Medium and High, OpenGL High | Pass; each preset applies different settings |
| Plugin list resolves for the Android game and the Windows editor | Pass |
| `Set-BuildEnv.ps1`, including wrong Java and missing paths | Pass |
| Turnkey SDK check for Android and Win64, using that script | Valid |
| New Claude Code sessions find the project state, load the right rules and choose suitable skills | Pass |
| `finish-task` skill updates the documents; `reviewer` and `qa-tester` agents, the latter in the live editor | Pass |
| C++ editor build and link, with MSVC 14.50.35741 and Windows SDK 10.0.26100 | Pass |
| Automation tests: 2 found, 2 passed | Pass |
| C++ game mode loads in the editor, over MCP and in Play In Editor | Pass |
| Android build, cook and package for ARM64 | Pass |
| APK integrity, package name, portrait, API levels, permissions, debug signing, 16 KB alignment | Pass |
| Nothing Phone (2a), Android 16: install, start, portrait and full screen, rendering, C++ game mode, home and resume, no crash or engine error | Pass |
| Low, Medium and High on that phone, each with its own output size and settings | Pass |
| Low holds its 30 FPS limit | Pass on average; some frames arrive late |
| Medium, that phone's default, holds 60 FPS for ten minutes in the benchmark scene | Mostly: 59.1 FPS on average, with two short dips; see [PERFORMANCE.md](PERFORMANCE.md#ten-minutes) |
| High holds 60 FPS on that phone | **Missed**, about 55 FPS |
| Particles on High, which a wrong preset value had hidden | Fixed, seen on the phone |
| Start with no network, in airplane mode | Pass |
| Picture fills the screen, including behind the camera cutout | Pass |
| Android delivers touches to the game window | Pass |
| Git guard, edit check, permission rules and pre-commit hook, with good and bad input | Pass |

### First playable version, on 2026-12-24

| Check | Result |
|---|---|
| Automation tests: 21 found, 21 passed. They include a safe route on 300 tracks in both modes, and a late-reacting player on 60 | Pass |
| Asset validation: 88 assets, none invalid | Pass |
| Play In Editor: every screen, keys, Back, all presets, 9:20 and 9:16 windows, 20 quick restarts, a run at 1,500 km | Pass |
| APK: package name, portrait, ARM64, API 26 to 36, no ad or billing permission, 16 KB alignment, debug signature | Pass |
| Phone, with simulated touches: buttons, swipes both ways, two quick swipes, a flick, Back, Home and return (the run pauses), Play Again | Pass |
| Phone: finish, game over, damage, water, dust, settings, a preset kept after a restart, 30 quick starts in a row, no crash or engine error | Pass |
| Medium holds 60 FPS for ten minutes of play | Pass, 59.7–59.9 |
| Low holds 30 FPS | Pass |
| High at full output holds 60 FPS on that phone | **Missed**, 54–60 |
| `LogIoDispatcher` errors of the benchmark map | Do not happen in the game map |
| Vibration for a collision, breaking down, finishing and switching it on. None in ordinary driving or when switched off | Pass in Android's records. The owner felt it on the phone |
| Vibration on and off are both kept after a restart | Pass |
| Screen turned off and on during a run | Pass |
| Start and play in airplane mode | Pass, on the build before the vibration fix |
| Independent regression review in the editor | Pass, no gameplay defects |

### Production assets, on 2026-12-24 and 25

| Check | Result |
|---|---|
| Automation tests: 25 found, 25 passed. Fairness, water, drawing limits and size are tested for every machine | Pass |
| Every machine, skin, lane change, pause, restart, breaking down and finishing, by an independent tester in the editor | Pass; its findings are fixed or listed below |
| Independent code review | No fault in the rules; seven findings, all fixed |
| Pictures of the same moments before and after, on High and Low | Pass |
| Android build: package name, permissions and API level as before, 141.9 MB | Pass |
| Phone: installed over the old build, settings and best scores kept, all three machines draw correctly, no crash or engine error | Pass |
| Phone: Medium holds 60 FPS | Pass, 59.7–59.9 |
| Phone: ten minutes on High quality at Medium's output size | Pass, 59.7–59.9 |
| Phone: Low holds 30 FPS | Pass on average; slightly less even than before, see [PERFORMANCE.md](PERFORMANCE.md#production-assets) |
| Phone: High at full output holds 60 FPS | **Missed**, 55–59, as before |
| Temporary night, cloud and sunset light | Pass by eye. The sky stayed blue, because nothing for it is built |

### Overnight content, on 2026-12-25

| Check | Result |
|---|---|
| Automation tests: 38 found, 38 passed. Every level is driven with every machine: fair, enough water, every goal reachable, everything drawn | Pass |
| Asset validation: 219 assets, none invalid | Pass |
| Pictures of every screen at 9:20, and of most at 9:16; of all five levels, full dust and lane changes | Pass by eye |
| Independent tester in the editor: rapid start, pause and restart; garage and buying with real clicks; rewards paid once; damaged saves; power-ups; 15 pairs of level and machine; Low and High; a minute of endless | Pass. No crash. One medium and three minor visual faults, all fixed and seen again, except the colour of the locked button, which is fixed but was not looked at again |
| Independent code review | Eight findings, all fixed |
| Actors, objects and memory in a minute of endless and 17 restarts | Do not grow |
| APK: package name, portrait, ARM64, API 26 to 36, permissions as before, no billing, debug signature, 16 KB alignment, both font licences, no test maps, 150.6 MB (143.6 MB in the units of the budget) | Pass |
| Phone: installed over the old build, saved game file unchanged by the update, cold start to the menu in about 8 seconds, old saved game read, no engine error in the first half minute | Pass |
| Phone: played by the owner | "Everything works well" |
| Phone, by script, with a separate saved game: all five levels, dust and power-ups, breaking down at night, all presets, a finished level kept after closing the app, swipe, Back, Home and return, vibration in Android's records | Pass. Speed is in [PERFORMANCE.md](PERFORMANCE.md#overnight-content). High still misses 60 FPS at full output |

### Full campaign, on 2026-12-25

| Check | Result |
|---|---|
| Asset validation: 575 assets, none invalid | Pass |
| Automation tests: 42 found, 42 passed. Every one of the 35 levels is driven with each of the five machines: fair, enough water, every goal reachable, everything drawn. A long endless run and journey for each machine; no machine is better than another in everything | Pass |
| Pictures of all 35 levels, all kinds of weather and light, the journey, all screens and all machines | Pass by eye |
| Independent code review | Eight findings: six fixed, two accepted and watched, see below |
| Independent tester in the editor | Pass. No blocking or major fault. Three small visual faults, all fixed and seen again: the verge inside the tunnel, leaves of the village palm that seemed to float, and a grain of sand right in front of the camera |
| Last levels of Snow, Beachside and Mountains finished from near their end with Camel and Rhino, and their result screens |
| Journey of 14 stages and 19.6 km in the editor: actors, objects and memory | Do not grow |
| 36 quick restarts around the tunnel | Pass, no crash |
| An endless run that Android ends in the background: rewards saved once, not paid again | Pass, in the editor |
| APK: package name, portrait, ARM64, API 26 to 36, permissions as before, no billing, debug signature, 16 KB alignment, both font licences, all environments, no test maps, 159.7 MB (152.3 MB in the units of the budget) | Pass |
| Phone: installed over the old build, saved game file unchanged, no crash or engine error in about nine minutes | Pass |
| Phone: Medium holds 60 FPS in every environment and through the tunnel, Low holds 30 | Pass, after an uneven first three minutes on Medium; see [PERFORMANCE.md](PERFORMANCE.md#full-campaign) |
| Phone: High at full output holds 60 FPS | **Missed**, 54 to 57, as before |

### Final content, on 2026-12-25

| Check | Result |
|---|---|
| Asset validation: 646 assets, none invalid | Pass |
| Automation tests: 44 found, 44 passed | Pass |
| Pictures of all 35 levels, every screen, the tunnel, storm and lightning, hits, power-ups, breaking down, revival, finale | Pass by eye |
| Independent creative review from pictures, with a look at the code | Twelve points. All fixed. The silence after muting was measured in play, and clouds and moon got their own place in every level, on the branch of the release candidate |
| Loudness, seams and spectrum of all sounds, by script | Pass. Nobody has listened |
| APK of commit `81c138b`: package name, API level, ARM64, permissions as before, no billing, debug signature, 16 KB alignment, new icon and splash screen inside, cooked without errors or warnings, 174.0 MB (165.9 MB in the units of the budget) | Pass |

### Release candidate, on 2026-12-25

| Check | Result |
|---|---|
| Automation tests: 48 found, 48 passed, also after the last fixes | Pass |
| Independent code and privacy review | Nine findings, all in the code fixed |
| Independent tester in the editor | No crash. Five small faults, all fixed and seen again |
| Phone, Low, Medium and Shipping: speed and memory | Pass, with limits under heat; see [PERFORMANCE.md](PERFORMANCE.md#release-candidate) |
| Phone: the stutter every 61 s | Gone |
| Phone: Home for 5 and 90 s, eight quick switches, ended by Android, stopped by force | Pass. Paused at the same metre, no processor time in the background |
| Phone: a real call while the game stood in its menu | Pass, sound stopped and came back |
| Phone: Shipping keeps the best score and the tips already seen after a restart and an update | Pass |
| Phone: update over the accepted build, with a test save | Pass, nothing lost |
| Phone: High, chosen in the settings, holds 60 FPS | **Missed**, about 56, and severe heat after 90 s |
| Network: every attempt of the engine at the start is refused by Android, because the game has no permission for it | Pass |

### Version 1.0.0

| Check | Result |
|---|---|
| Automation tests: 56 found, 56 passed. They include the times of all power-ups, speed in every level and in endless, both editions, and four simulated players through the campaign | Pass |
| Every level is fair to a late player with every machine at the new speeds | Pass |
| Countdowns, messages, menu, garage and icon of the Unlocked edition, in the editor | Pass by eye |
| Independent review of rules, editions and tests | No fault in the rules; its points on tests and documents are done |
| Signed Shipping APKs of both editions, by `Scripts/check_apk.py` | Pass, 114 MB each |
| The same APKs on an Android 16 emulator: installed side by side, started, garage, a level played with swipes, no crash, no backup | Pass. It says nothing about speed |

These two ran on a first pair of APKs. The published pair was built again from the tagged commit, after a change to the check script and documents only.

## Not checked

- The release APKs of version 1.0.0 on a physical phone. All measurements on the phone are of earlier builds, in which runs were slower.

- Release candidate: a call during a run, headphones, turning the screen off during a run in this build, and the sound on real speakers.
- Full campaign: playing by hand on the phone, how hard the later levels feel, whether an old saved game with progress shows it all in the new build, closing the app during an endless run on the phone, ten minutes of heat, and Low and High in Snow, Village and Desert.
- Overnight content: night and rain outdoors in daylight. The sound on the phone by a script; the check found no answer in Android's records.

- Production assets: ten minutes on Medium itself, playing by hand on the phone, and sound and vibration after the change to the effects.
- Any other phone, including a low-end one. The presets are tuned on one phone only.
- Battery use and heat with the cable unplugged. All runs were on USB power; [the test is ready](PERFORMANCE.md#heat-and-battery).
- Which preset other phones receive.
- The Unreal EULA terms for AI tools; see [AI_WORKFLOW.md](AI_WORKFLOW.md#epics-terms-for-ai-tools).

## Known issues

- The first seconds after the app starts are uneven on every preset, down to 37 FPS on Medium. Later runs are even.
- **Unexplained drop:** one 10-second recording on Medium averaged 50 FPS, with every thread slower, while the phone was charging and its heat status rose to 2. It did not happen again in seven later recordings of that kind, three of them at the same heat status. Watch for it in later measurements.
- **The first minutes after installing** once stuttered down to 39 FPS on Medium. It did not come back in two later first starts, on the old and the new build.
- **On a warm phone some seconds are uneven** on Medium, with 1% lows near 30 while the average stays at 59 to 60 FPS.
- The engine still tries to look for the internet at every start and then every 13 s. Android refuses it. It cannot be switched off without changing the engine.
- The look of the road changes in one frame inside the tunnel, and obstacles near its exit change with it. Neither was visible as a fault in pictures. Accepted, to be watched.
- The Unreal Editor crashed once while closing, on 2026-12-25, in the engine's TcpMessaging plugin. Everything was saved. Other exits that day were clean.
- The benchmark map logs two `LogIoDispatcher` errors on the phone, because the engine cannot memory-map one file inside the APK. The scene still loads and animates. Check it again when real animations are added.
- The Nothing Phone (2a) lowers its screen to 60 Hz for a 60 FPS game, where frames have no time to spare. The game now asks for 120 Hz pacing; other phones may act differently.
- After more than half an hour of tests while charging, that phone reported severe heat at 44 °C. The frame rate held. A later 15-minute run reached moderate heat at most.
- Packaging needs 5.5 GB of free memory by the readiness check. It was 7 until 2026-12-25; the owner approved the change. With VS Code open, this computer has about 6.
- The APK contains unused Google Play Games and sign-in libraries that Unreal adds; see [ANDROID_BUILD.md](ANDROID_BUILD.md#google-libraries).
- The Development APK is 162 MB of the 200 MB budget, most of it a fixed cost of the engine.
- C++ builds come close to the memory limit of a 16 GB computer. Close other programs first.

## Next

Nothing is in work. What was never tested is under [Not checked](#not-checked).
