# Art direction

The authority for how ROAD CRASH looks. It applies to every new asset. How to make and import assets is in [ASSET_PIPELINE.md](ASSET_PIPELINE.md); what the game contains is in [GAME_DESIGN.md](GAME_DESIGN.md).

**In one sentence:** a box of well-loved toy machines let loose on a sunny road.

## Principles

1. **Readable in half a second.** At top speed the player sees a new row for under two seconds. Outline first, then light against dark, then colour, then detail.
2. **Chunky and rounded.** Big simple volumes with thick, soft edges. Avoid parts thinner than about 3 cm on a machine, except cables.
3. **Machines with a face.** The camera sees them from behind and above, so the back is the face: two round lamps as eyes, a grille as a mouth, a bumper as a chin. The roof carries the identity.
4. **Tough, but friendly.** Things break into clean chunks. No fire, blood, rust or grime.
5. **Quiet stage, loud actors.** The road and scenery are calm. The strongest colours belong to the player, obstacles and rewards.

## Colour

| Use | Colours |
|---|---|
| Road | Cool blue-grey, light enough that dark holes and shadows stand out |
| Broken road | Warm orange-brown earth, a light edge of gravel, blue-grey slabs |
| Danger | Red with white, or black with yellow stripes. Used only on obstacles, and on small parts of machines |
| Reward | Gold star with a cream middle; bright blue bottle; gold crown; red toolbox with a light wrench mark |
| Scenery | Greens and cream, less saturated and lower in contrast than anything on the road |
| Dust | Warm sand, never grey. Smoke of a broken machine is the only dark cloud |

- Shading is painted: darker in corners and near the ground, a lighter line on worn edges, lighter tops. No photographs and no noise textures.
- Avoid pure black and pure white over large areas.
- A new environment changes scenery, sky, light and earth. It never changes the colours of danger and reward.

## The machines

Every machine needs its own outline from behind, its own way of breaking the road, and its own way of moving.

| | Badger | Jackrabbit | Mammoth |
|---|---|---|---|
| Idea | Sturdy worker with a hard hat for a roof | Light buggy with two jackhammers for ears | Heavy crawler with tusks and a spiked drum |
| Outline from behind | Wide fenders, a dome, two drill motors | Narrow body, two tall ears | Broad and square, on tracks |
| Breaks the road with | Two turning augers | Two hammers, one after the other | One rolling drum |
| Moves | Firm springs, small bounce | Lively: leans, hops, shakes | Slow, heavy, hardly leans |
| Water tank | One large glass cylinder | Two bottles on the back | A wide window in the rear |

All show the water level at the back, where the camera sees it. Skins repaint the same model: they may change every colour, but keep the lamps red, the water blue and the outline clear on the road.

## Obstacles and rewards

- Each obstacle has its own outline: a low broken ring with two posts, a tall striped board, a long low stack, a big box.
- The model is as wide and as long as the area that does damage, to within 15 cm. A test checks this.
- Rewards float, swing and are outlined by contrast. Obstacles stand on the ground and never glow, except for small warning lamps.
- Vans have three paints, all friendly and none like the player's machine.

## Effects

- Made of small solid shapes with the same painted look: chunks, slabs, drops, stars. Only dust is soft: thin clouds beside the track that fade, never white and never solid.
- Fast start, slow end. A burst is largest within the first tenth of a second.
- Rewards pop as an even ring; impacts throw uneven chunks. The two never look alike.
- Debris leaves to the sides and stays low. It must not cover the road ahead.
- Chunks fly when a drill strikes, not at a steady rate.

## Light

Five looks: clear, cloudy, light rain, sunset and night. In all of them the road, obstacles and rewards stay the brightest and clearest things. Night is blue and never black: obstacles keep more light than the scenery, windows and lamps glow warm, and the machine has headlights. Rain is thin streaks and a darker road, without a curtain.

## Screens

Road works, not a dashboard: dark blue plates, yellow main buttons with a thick lower edge, a stripe of warning tape on top of a panel, and cream text. Yellow is the main action, teal is what is chosen, blue-grey is everything else. Titles are in Bungee, text in Barlow Condensed. No glass, no gradients. A locked thing shows a lock and what it needs.

## Do not

Realism, heavy bloom, texture noise, clutter near the lanes, danger colours in scenery, thin detail that shimmers, or anything recognisable from another game or a real brand.

## References

Used for principles only. Nothing was copied, downloaded or traced.

| Source | What it was used for |
|---|---|
| Search results on [Riot's VFX style guide](https://nexus.leagueoflegends.com/en-us/2017/10/dev-leagues-vfx-style-guide/) | Effects serve clarity first; avoid pure black and white; uneven timing |
| Search results on [Team Fortress 2 and Overwatch readability](https://medium.com/@xavierck/character-readability-in-team-fortress-2-and-overwatch-68c41d454465) | Outline first, then light against dark |
| Search results on [stylized foliage readability](https://gamineai.com/blog/stylized-foliage-readability-top-down-games-color-script-rules-hold-up-motion-2026) | Scenery stays a step quieter than gameplay objects |
| Search results on [Unity's Subway Surfers case study](https://unity.com/resources/subway-surfers) | The quality bar: a cartoon feel with squash and stretch |
| Search results on [drum cutters](https://yugongmachine.en.made-in-china.com/product/cTkriYWdgLhp/China-Hydraulic-Drum-Cutter-Excavator-Attachment-for-Road-Milling-Rock-Excavation-Pipeline-Excavation.html) and breakers | How real machines break roads: augers, breakers, drums |

Only search summaries were read, not the full pages. Read the Riot guide itself before a larger effects pass.
