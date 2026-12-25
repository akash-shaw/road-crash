# Final content, from 2026-12-25

The checklist of the branch `feat/final-content-polish`, so that a new session can continue. It lists what is finished and what the next milestone has to do. Delete it when the branch is merged; lasting facts belong in the other documents.

- Start point: commit `8cfec17` of `feat/full-campaign`.
- Rules: no push and no merge without the owner. The game rules, controls, camera, balance and saved games are as before.
- Not proven: speed, memory and heat on a phone, and how the sound feels. Nobody has listened to it yet.

## Finished

| Part | What there is |
|---|---|
| Machines | 5, with 15 skins that each have a painted pattern, moving wheels, tracks, drills, hammers, drums, saws and water, lean, bounce, lights, breakdown and revival |
| Road | Uneven breaking with bays, tongues and slabs, in a version for each environment |
| Obstacles, rewards | 4 kinds of obstacle with the looks of each environment; stars, bottles, 3 power-ups, toolbox and crown; effects for every hit and pick-up |
| Environments | 7, with roads, ground, horizon, plants, buildings and light of their own |
| Levels | 35, each with its own opening, three or four stretches and arrival. Level 35 has a finale of its own |
| Weather and light | 35 looks and the workshop, with rain, snow, sand, leaves, thunder and lightning |
| Journey | Dark lit tunnels, with the next land in the bright exit |
| Effects | Dust, smoke, debris, drips, sparks, confetti, balloons, fireworks |
| Screens | Menu, Drive with a route map and postcards, garage with workshop, display during a run, pause, result, finale, settings, credits, leave |
| Music | 5 pieces with one theme, 3 endings |
| Sound | 5 machines, 10 kinds of air, hits, rewards, buttons, warnings, tunnel, thunder |
| Name | Logo, app icon with adaptive and themed layers, splash screen |
| Pictures for a store | Key art, feature graphic 1024 × 500, 5 portrait pictures. Not published |

Where the sources are: [PROJECT_MAP.md](PROJECT_MAP.md). How to rebuild them: [ASSET_PIPELINE.md](ASSET_PIPELINE.md#rebuilding-the-assets). Licences: [THIRD_PARTY.md](THIRD_PARTY.md); only the two fonts come from outside.

The build is `Saved/Builds/final-content/Android_Multi/RoadCrash-arm64.apk`. The local tag is `checkpoint/final-content`. Results of the checks are in [PROGRESS.md](PROGRESS.md#final-content-on-2026-12-25).

## Balance, for the owner to judge

Nothing was changed. While making pictures, these points stood out:

- The third star asks for 70% of the road stars. Together with "no damage" missions, late levels ask for much at once.
- Everything costs 61 of 136 crowns, so a careful player owns all machines around the middle of the campaign.
- Level 1 has no power-ups, so the first one appears in level 2 without an explanation.

## Next milestone

1. The phone measurements were made for the [release candidate](PERFORMANCE.md#release-candidate). Heat and battery without the cable are still open.
2. Test a low-end phone and an Adreno phone.
3. Long play tests by people, sound on real speakers included.
4. Shipping build, signing, store page.
