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

| | Badger | Jackrabbit | Mammoth | Camel | Rhino |
|---|---|---|---|---|---|
| Idea | Sturdy worker with a hard hat for a roof | Light buggy with two jackhammers for ears | Heavy crawler with tusks and a spiked drum | Long water carrier with two humps, a neck and a head | Low armoured bruiser with one huge drill for a horn |
| Outline from behind | Wide fenders, a dome, two drill motors | Narrow body, two tall ears | Broad and square, on tracks | Two round tanks behind each other, three wheel arches on each side, a head on top | Two funnel ears, very wide arches, a coil in front |
| Breaks the road with | Two turning augers | Two hammers, one after the other | One rolling drum | Four saw blades | One giant auger |
| Moves | Firm springs, small bounce | Lively: leans, hops, shakes | Slow, heavy, hardly leans | Smooth, a little lazy | Heavy but quick |
| Water tank | One large glass cylinder | Two bottles on the back | A wide window in the rear | Both humps | One small cylinder |

All show the water level at the back, where the camera sees it. Skins repaint the same model: they may change every colour, but keep the lamps red, the water blue and the outline clear on the road. Each of the fifteen skins also has **a painted pattern with an idea of its own** on its largest surfaces, such as sunbursts, ice cracks, lava or reef waves. A pattern has two tones, is large enough to read from behind, and never covers lamps, glass or drills.

In the garage the machine stands on a turntable in a workshop: warm lamps, tools on the wall, a calm floor. The room is darker than the machine.

## Obstacles and rewards

- Each obstacle has its own outline: a low broken ring with two posts, a tall striped board, a long low stack, a big box.
- The model is as wide and as long as the area that does damage, to within 15 cm. A test checks this.
- Rewards float, swing and are outlined by contrast. Obstacles stand on the ground and never glow, except for small warning lamps.
- Vans have three paints, all friendly and none like the player's machine.

## Effects

- Made of small solid shapes with the same painted look: chunks, slabs, drops, stars. Only dust and smoke are soft: puffs that are eaten away from their edge as they age, never white and never solid.
- Fast start, slow end. A burst is largest within the first tenth of a second.
- Rewards pop as an even ring; impacts throw uneven chunks. The two never look alike.
- Debris leaves to the sides and stays low. It must not cover the road ahead.
- Chunks fly when a drill strikes, not at a steady rate.
- The road breaks unevenly: bays and tongues along the edge, tilted slabs, two furrows with a ridge between them. No two metres beside each other look alike.
- An active power-up shows on the machine itself: badges that circle it for the Bumper, a purple magnet above it, blue arcs of water at its sides.
- A finished level gets a banner arch with pennants, balloons and confetti. Only the last level gets fireworks.
- Lightning lights the sky and the land for about half a second. It never turns the screen white.
- Sand, snow and repairs on the asphalt are pale and thin, so that nobody takes them for an obstacle.

## Light

Every environment has four or five looks, and one of them is night. In all of them the road, obstacles and rewards stay the brightest and clearest things. Night is blue and never black: obstacles keep more light than the scenery, windows and lamps glow warm, and the machine has headlights. Rain is thin streaks and a darker road, without a curtain. Smoke and dust take the light of the scene, so they are dark at night. The storm is the one dark day. The sun hangs on the side from which its shadows come, and only when it is low in front of the player.

A tunnel is dark with a row of lamps, and its far end is a bright opening in which the next land appears.

## The environments

Each must be recognised from one glance at a small screen. The outline on the horizon, the line where road meets land, the ground colour and the broken road all differ, not only the props.

| | Horizon | Edge of the road | Ground and soil | Light |
|---|---|---|---|---|
| Countryside | Soft hills | Grass and fences | Fresh green, orange earth | Sun, cloud, light rain, sunset, night |
| Snow | One sharp white peak among lower ones | Banks of ploughed snow with tall orange poles | Blue-white, brown frozen earth. **Snow is never pure white, and stars, bottles and boards keep a dark edge** | Crisp, snowfall, pale dawn, alpenglow, moon |
| Beachside | Sea and a headland | White and teal rail, sand on the asphalt | Warm sand, yellow soil | Breeze, tide, shower, coral sunset, moon |
| Village | Flat fields, palms, chimneys | No kerb, tyre tracks, dusty grey-brown asphalt | Red earth, warm greens | Gold, noon, monsoon, dusk, lamps |
| Modern City | Stepped towers in haze | Kerb, pavement, parked cars | Grey, dark soil with pipes | Rush hour, noon, wet, violet hour, lit windows |
| Desert | Flat-topped mesas and needles | Sand drifts, thin posts | Yellow sand, deep red soil | Rose morning, noon, sandstorm, red sunset, stars |
| Mountains | Huge near peaks | Guardrail and valley on the left, rock and walls on the right | Grey-violet granite, deep firs, dark soil | Clear air, golden larches, cloud, storm, last light |

- Buildings turn to the camera, and nothing tall stands so near that it covers a lane.
- Blown sand is thin, light and moves sideways. **Low water is a thick warm cloud in front of the machine.** The two must stay easy to tell apart.
- Local styles are shown with respect and from everyday life: lime wash, clay tiles, verandas, wells. No jokes about people, and no religious symbols as decoration.
- No real brands, signs, flags or landmark buildings.

## Screens

Road works, not a dashboard: dark blue plates, yellow main buttons with a thick lower edge, a stripe of warning tape on top of a panel, and cream text. Yellow is the main action, teal is what is chosen, blue-grey is everything else. Titles are in Bungee, text in Barlow Condensed. No glass, no gradients. A locked thing shows a lock and what it needs.

- Levels stand as numbered plates along a piece of road, under a postcard of their environment. Postcards are real pictures from the game.
- On the result screen the stars are stamped one after the other, then the score counts, then rewards and news arrive.
- Text on a picture has a dark outline or stands on a dark plate.

## Name and icon

The wordmark is two rows of lettering like cut asphalt: ROAD stands firm in cream, CRASH is orange and cracked through its A. It keeps its dark outline and is never recoloured or stretched. The icon is the Badger from the front, breaking through a road, on warm rays. Store pictures are captures of the running game with a caption, and one line-up rendered from the machines' own models. They show nothing that is not in the game.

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

Of these, only search summaries were read, not the full pages. Read the Riot guide itself before a larger effects pass.

For the environments, these pages were read, through a tool that summarises them:

| Source | What it was used for |
|---|---|
| [Edelweiss hut, Sketchfab](https://sketchfab.com/blogs/community/art-spotlight-edelweis-hut) | Snow: warm wood against blue shadows, little detail on simple forms |
| [Snow poles, Norwegian road administration](https://www.vegvesen.no/om-oss/presse/aktuelt/2024/01/rode-fluorescerende-broytestikker-vises-best/) | Red poles are seen best in heavy snow, yellow ones get lost |
| [Modular buildings, 80 Level](https://80.lv/articles/modular-buildings-tips-and-tricks) | City: few parts, varied by colour, windows and props |
| [Simple stylized environments, 80 Level](https://80.lv/articles/simple-stylized-approach-to-environments/) | Desert: tapered outlines, blue and green accents in one-coloured land |
| [Readability of Sable, Game Developer](https://www.gamedeveloper.com/marketing/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability) | Shadows place objects on plain ground; haze for depth, tuned for each land |
| [Mud houses of Rajasthan, Down To Earth](https://www.downtoearth.org.in/environment/earthen-embrace-rajasthans-thatched-mud-houses-provide-cool-comfort-from-scorching-heat) | Village: earth colours, thatch, few small windows |

Only search summaries were read of [traditional architecture in Madhya Pradesh](https://www.outlookindia.com/traveller/mp/visual-escape/photo-gallery/traditional-architecture-madhya-pradesh/), a [waterfront promenade](https://www.archello.com/project/182waterfront-promenade-vlora), and two pages of the US road administration on [stone walls and timber guardrails](https://www.fhwa.dot.gov/publications/focus/14apr/14apr02.cfm) and [rockfall nets](https://www.fhwa.dot.gov/clas/ctip/context_sensitive_rock_slope_design/ch_6_2.aspx), which could not be opened.
