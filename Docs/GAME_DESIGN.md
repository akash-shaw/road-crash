# Game design

What the game is. **Approved** marks the owner's decisions of 2026-12-24. **Provisional** marks a default that was chosen to keep work moving: it is easy to change, and the owner has not confirmed it unless the text says so. **Built** marks what exists in the game; everything else is only planned. Agents must not fill gaps with guesses.

> The original concept document, `Road_Drill_Game_Project.pdf`, is not in the repository. This page uses the owner's written summary of it. Compare the two when the file is available.

## Approved foundations

- **Name:** ROAD CRASH. **Genre:** a 3D runner about drilling up roads.
- **Platform:** Android phones first, held in portrait. Everything works offline.
- **Business model:** none. No ads, purchases, paid currencies, accounts or tracking. The advertising and purchase ideas of the original concept are dropped.
- **Original identity:** other runners are references for responsiveness and readability only. No characters, art, screens or names are copied.
- **Speed:** 30 FPS on low-end phones, 60 FPS on capable ones.

## Core loop (approved)

Drive forward automatically → steer between three lanes → drill up the road → avoid obstacles, collect stars and water → keep the dust down → reach the finish, or go as far as possible → try to beat the best score.

## Mechanics

The rules are approved. The numbers are **provisional**, and all of them are in the data asset `/Game/Core/DA_RunBalance`, with the first values in `Source/RoadCrash/Run/RunBalance.h`. Change them in the asset.

| Mechanic | Rule | First values |
|---|---|---|
| Player | A stylized road-drilling machine, one of the [roster](#machines) | 2.5 to 2.9 m long. Every machine collides as 2.1 × 1.3 m, smaller than it looks, so near misses are forgiven |
| Movement | Always forward, in three lanes. No jumping, sliding or free steering | Lanes 2.5 m wide. 12.5 m/s, rising to 26 m/s. See [speed](#speed) |
| Lane change | A left or right swipe. It starts at once, also in the middle of another change | 0.2 s for one lane |
| Drilling | Never stops while moving. The broken track follows the machine's real path | |
| Health | A collision does damage. At zero the run fails | 100. Pothole 15, barrier 20, pipes 25, van 35 |
| After a hit | The obstacle breaks, so it cannot hurt twice. The machine slows, blinks and cannot be damaged for a moment. Anything it touches then breaks without damage | 1.2 s, from 45% speed |
| Water | Drilling uses it up. Bottles refill it. An empty tank does not end the run | 100, using 2.6 each second. A bottle gives 40 and comes about every 11 s |
| Dust | The less water, the less the player can see. It clears after a refill | Starts below 50% water. An empty tank leaves 42 m of sight. Builds in 3 s, clears in 0.9 s |
| Stars | Counted for the run, separately from score | |
| Score | Distance plus stars | 1 point for each metre, 10 for each star |

### Controls

- Swipe anywhere outside a button. The swipe counts as soon as the finger has moved 5.5% of the screen width, without waiting for it to lift.
- One gesture moves one lane. Turning the finger back moves back, and a very long swipe moves a second lane.
- For testing on a computer: A and D or the arrow keys, the mouse as a finger, and P to pause.
- Android's back action goes one screen back, pauses a run, or resumes a paused one. In the menu it asks before leaving the game (provisional).
- The run pauses by itself when the player leaves the app (provisional).

### Camera

Raised, behind the machine, tuned for portrait. The horizontal angle is fixed at 44°, and widens by 5° at top speed, so every screen shape shows the same width of road. The camera follows about half of the machine's sideways movement. It shakes briefly after a hit and never otherwise.

### Speed

Every run gets faster without a jump, and never faster than 26 m/s.

| | Start | End |
|---|---|---|
| Level | 12.5 to 18.3 m/s, by the difficulty at its start | 19.2 m/s in level 1, 26 m/s in the last level of every environment |
| Endless and journey | 12.5 m/s | 26 m/s after 4000 m, with most of the gain early |

Every level ends at least 1.35 times as fast as it starts. The camera widens, the tools turn faster and the engine sounds higher with speed.

### Obstacles and fairness

Four kinds: pothole, barrier with cone, a stack of pipes across two lanes, and a parked van.

Every row of obstacles leaves one safe lane. The gap before a row always gives the player, at the speed of that place, 0.7 s to react **plus** the time to change from the last safe lane to the new one. While difficulty is low, the gap is longer. Even in full dust the next row is visible in time. Automated tests check this on hundreds of tracks.

The same track number always gives the same track for the same machine, on every phone and quality preset. Machines that change lanes more slowly get longer gaps, so their tracks differ. Quality presets never change rules, tracks or how far the player can see.

## Machines

**Approved:** machines may differ in looks and in stats, as different ways to play and not as better and worse ones. Skins change looks only. There is no upgrade system. **Built:** the five below, seen and chosen in the garage. **Provisional:** the roster, the names and every number except Badger's, which are the accepted ones.

| | Badger | Jackrabbit | Mammoth | Camel | Rhino |
|---|---|---|---|---|---|
| For | The all-rounder, and the first machine | Quick hands: late dodges, little room for error | Steady driving: forgives hits, must plan ahead | Forgetting about water: rarely any dust, but fragile | Attack: tough and quick, but needs every bottle |
| Health | 100 | 75 | 150 | 80 | 125 |
| Changing one lane | 0.2 s | 0.16 s | 0.25 s | 0.22 s | 0.18 s |
| Water | 100, using 2.6 each second | 80, using 2.34 | 130, using 3.12 | 170, using 2.47 | 65, using 2.86 |
| Time on a full tank | 38 s | 34 s | 42 s | 69 s | 23 s |
| Price in crowns | Free | 5 | 10 | 16 | 24 |
| Skins, the first one included, others 3 crowns each | Sunflower, Polar, Night Shift | Mint, Bubblegum, Lemonade | Amethyst, Jungle, Glacier | Dune, Oasis, Caravan | Cobalt, Volcano, Savanna |

- Speed, damage, collision size, score and what a bottle gives are the same for all, so scores stay roughly comparable. Best scores are kept for each mode, not for each machine.
- The track leaves time for the chosen machine's own lane change. Tests play every machine on many tracks, and check that no machine is simply better than another.

## Levels and modes

| | Level | Endless |
|---|---|---|
| Goal | Reach the finish | Go as far as possible |
| **Built** | 35 levels in seven environments, below | One endless road in every environment that is open, with another weather for each run, and the journey through all of them |
| Difficulty | Set for each level | Rises to the maximum over 3000 m |
| Ends | At the finish or without health | Without health, or when the player leaves from the pause screen, which still counts (provisional) |

Both use the same rules and systems. A level keeps its best score, also from a failed run. The endless roads share one best score, and the journey has its own.

If Android closes the app during an endless run that was left, the run still counts.

### The 35 levels (built, provisional)

Seven environments of five levels. Inside an environment, each level is longer and harder than the one before. A new environment starts easier than the last one ended, but longer and harder than the last one started, so its scenery and obstacles can be learned.

| | Level | Length | Weather and light | Difficulty | Missions |
|---|---|---|---|---|---|
| 1 | **Countryside** First Shift | 1500 m | Clear | 0 to 50% | No damage. Water above 40% |
| 2 | Orchard Lane | 1700 m | Cloudy | 10 to 60% | No damage. 70 stars |
| 3 | Rainy Harvest | 1900 m | Light rain | 20 to 70% | Water above 35%. Finish with Jackrabbit |
| 4 | Golden Hour | 2100 m | Sunset | 30 to 85% | No damage. Finish with Mammoth |
| 5 | Night Shift | 2400 m | Night | 40 to 100% | No damage. 110 stars |
| 6 | **Snow** First Tracks | 1900 m | Crisp morning | 15 to 60% | No damage. Water above 35% |
| 7 | Snowplough Pass | 2050 m | Snowfall | 22 to 68% | 80 stars. Finish with Mammoth |
| 8 | Timber Run | 2250 m | Pale dawn | 28 to 76% | No damage. Health above 75% |
| 9 | Alpenglow | 2450 m | Alpenglow | 36 to 88% | 105 stars. Finish with Jackrabbit |
| 10 | Midnight Snow | 2650 m | Snowy night | 44 to 100% | No damage. 120 stars |
| 11 | **Beachside** Coast Road | 2000 m | Sea breeze | 18 to 64% | No damage. 75 stars |
| 12 | Boat Day | 2150 m | Morning tide | 24 to 70% | Health above 75%. Finish with Jackrabbit |
| 13 | Camper Jam | 2350 m | Summer shower | 30 to 79% | No damage. Water above 30% |
| 14 | Coral Sunset | 2550 m | Coral sunset | 38 to 90% | 110 stars. Finish with Mammoth |
| 15 | Lighthouse Night | 2800 m | Moonlit bay | 46 to 100% | No damage. 125 stars |
| 16 | **Village** Red Earth | 2200 m | Golden fields | 21 to 68% | No damage. Water above 35% |
| 17 | Market Morning | 2350 m | Bright noon | 27 to 74% | 95 stars. Finish with Mammoth |
| 18 | Monsoon Lane | 2550 m | Monsoon | 33 to 83% | No damage. Health above 75% |
| 19 | Cow-dust Hour | 2750 m | Cow-dust hour | 41 to 92% | 118 stars. Finish with Jackrabbit |
| 20 | Festival Night | 3000 m | Festival night | 48 to 100% | No damage. 135 stars |
| 21 | **Modern City** Rush Hour | 2400 m | Rush hour | 24 to 73% | No damage. 95 stars |
| 22 | Delivery Lane | 2550 m | Clear blocks | 30 to 78% | Health above 75%. Finish with Jackrabbit |
| 23 | Road Works | 2750 m | Wet streets | 36 to 86% | No damage. Water above 30% |
| 24 | Violet Hour | 2950 m | Violet hour | 43 to 94% | 128 stars. Finish with Mammoth |
| 25 | City Lights | 3200 m | City lights | 50 to 100% | No damage. 145 stars |
| 26 | **Desert** Dry Season | 2600 m | Rose morning | 27 to 78% | Water above 30%. 105 stars |
| 27 | Fallen Columns | 2750 m | High noon | 33 to 82% | No damage. Finish with Mammoth |
| 28 | Sand in the Wind | 2950 m | Sand in the wind | 39 to 89% | Health above 75%. 120 stars |
| 29 | Red Mesas | 3150 m | Red mesas | 45 to 96% | No damage. Finish with Jackrabbit |
| 30 | Caravan Night | 3400 m | Caravan night | 52 to 100% | No damage. 155 stars |
| 31 | **Mountains** The Climb | 2800 m | Mountain air | 30 to 84% | No damage. 115 stars |
| 32 | Timber Trucks | 3000 m | Golden larches | 36 to 88% | Health above 75%. Finish with Jackrabbit |
| 33 | Rockfall | 3250 m | Clouds in the pass | 42 to 93% | No damage. Water above 30% |
| 34 | Storm Pass | 3550 m | Mountain storm | 48 to 97% | 160 stars. Finish with Mammoth |
| 35 | The Last Road | 4000 m | Last light | 55 to 100% | No damage. 180 stars |

Level 1 is the accepted first level, unchanged. The last level puts every pattern and obstacle of the game together, on the longest road, at night, below the castle. It adds no rule.

Each level has its own track number, order of scenery, patterns and favourite obstacles. Tests drive every level with every machine and check that it is fair, that the water lasts, and that all its goals can be reached. The numbers are in `Scripts/unreal/layouts/`, one file for each environment, and in the assets in `Core/Campaign/`.

### Environments (built)

Every environment has its own road, broken road, soil, rubble, dust colour, horizon, scenery and light, and its own look for the van, the long obstacle and the barrier. **They are looks only.** Snow and rain are not slippery, the sea and cliffs cannot be reached, and nothing beside the road moves onto it.

| | Van | Long obstacle | Seen beside the road |
|---|---|---|---|
| Countryside | Van | Pipes | Farms, church, windmill |
| Snow | Snow plough | Snowy logs | Cabins, chapel, ski lift, tall snow poles |
| Beachside | Camper | Upturned boat | Sea on the left, palms, lifeguard, pier, lighthouse |
| Village | Tractor with a hay trailer | Bundles of bamboo | Lime-washed and mud houses, well, banyan, animals |
| Modern City | Delivery van | Road works | Blocks, clock tower, shops, parked cars. No moving traffic |
| Desert | Expedition car | Fallen column | Mesas, adobe houses, oasis, fuel station, camels |
| Mountains | Timber truck | Rockfall | Rock on the right, valley on the left, waterfall, viaduct, castle |

## Progression (approved, built)

- **Stars** unlock levels. **Crowns** unlock machines and skins. **Score** shows performance and personal bests, and buys nothing.
- Each level can have optional missions.
- Removed from the original concept: machine upgrades, and collecting tools such as hammers, screwdrivers, pliers and wrenches. The **repair toolbox** stays, for reviving.
- Power-ups: essential ones only.

### Provisional defaults

These answer the open questions of the prototype. All are built. All are single numbers or tables that can change without rework.

| Question | Default | Why |
|---|---|---|
| Stars of a level | Up to 3: finish; finish with at least half health; collect 70% of the road stars | Three clear goals that reward different skills |
| Unlocking levels | The next level opens when one is finished. Each new environment also needs 9 of the 15 stars of the one before | Nobody is stuck on one level, but a rush does not skip everything |
| Stars of a failed run | Not kept. A level keeps its best result | Easy to explain; replaying never loses anything |
| Earning crowns | 1 for finishing a level for the first time, 1 for each mission, 3 for all 15 stars of an environment, and 1 for each new 1000 m in endless, up to 10. Each is paid once | Every mode gives some, and the total is limited, so prices can be fair |
| Prices (approved) | Skin 3, Jackrabbit 5, Mammoth 10, Camel 16, Rhino 24 crowns | Everything costs 85 of the 136 crowns that 35 levels and endless give: 35 for finishing, 70 for missions, 21 for full environments, 10 in endless. A simulated beginner can buy every machine, and a casual player everything by the end. A test checks that it stays reachable |
| Roster at release | 5 machines with 3 skins each | Enough variety for seven environments, within the memory budget |
| Missions | 2 for each level. They count only when the level is finished | Uses what the game already counts |
| Power-ups | Three: **Water Jet** (clears the dust and stops water use for 6 s), **Bumper** (the next hit does no damage, for 12 s), **Magnet** (pulls stars from all lanes for 8 s). Taking the same one again starts its time anew; times never add up. Each shows its remaining seconds, and blinks for the last 2. About one every 24 s, on the safe lane. None in level 1 | One for each of the three pressures: dust, hits, collecting. No boost of speed or score |
| Reviving | Once in a run, by itself, with a repair toolbox that was picked up in the last 25 s. Toolboxes come about every 40 s until the repair is used. Back to half health and at least half water, with 2 s of protection. In endless and from level 3 on | A second chance that is earned, not bought |
| Weather and light | One fixed look for each level, and four or five for each environment: for example snowfall, monsoon, sandstorm and mountain storm. Night comes in every environment | Every level is recognised at once, and an environment ends on its most striking look |
| Endless journey | A new environment every 1500 m, through a tunnel of 60 m without obstacles, in the order of the levels, and only through environments that are open. After the last one it starts again. Health, water, score, power-ups, toolbox and difficulty go on | Hides the change of scenery, and gives a moment of rest |

**Tips for new players (provisional, built).** Nine short sentences, each shown once at the moment it matters, below the machine and without stopping the game: swiping and automatic drilling, health, stars, water and dust, each of the three power-ups, the toolbox, and crowns with the first result. The first one stays until the player has changed lanes, for at most 9 seconds. The settings can switch tips off, and switching them on shows all of them again. Someone who has already finished a level is not told the basics.

Every level has its own place for the clouds and for the sun or moon, always the same for that level. The sun stays on the right, because the shadows fall to the left.

**Editions (approved, built).** Standard is the game as described here. In Unlocked, every level, machine and skin is open from the first start; stars, crowns and results start at nothing, as in Standard. Rules, speed, times and damage are the same. See [RELEASE.md](RELEASE.md#editions).

Weather and light may change looks, never rules, grip or how far the player can see, unless the owner decides otherwise.

## Screens

Menu, level list and endless, garage, display during a run (health, water, power-ups, stars, score, distance or progress, missions, pause), pause, result with rewards, settings (graphics preset, sound, music, vibration, tips), credits, and a question before leaving.

## Vibration

Only for moments that matter, never during ordinary driving: one short pulse for a collision, two heavier ones for breaking down, three light ones for finishing a level. Switching vibration on in the settings gives one pulse as a sample.

## Art direction

**Approved:** polished, colourful, stylized 3D with an identity of its own. [ART_DIRECTION.md](ART_DIRECTION.md) is the authority for shapes, colours, materials and effects.

## Audio direction

Short, friendly, mechanical. A low diesel hum with soft hammering and crumbling stone under a run, and bright sounds for rewards. Stars in a line climb a scale. Warnings play once, not in a loop.

**Music (built, not yet heard by the owner):** a cheerful work song on marimba, plucked strings, brass and drums. One theme in five arrangements: the menu, sunny lands, high lands, the city and dry lands. Every environment has its own quiet air, such as birds, waves or crickets, and rain, wind and thunder come with the weather. Sound and music each have their own volume setting.

## Scope of what is built

Seven environments with 35 levels, each with an opening, three or four stretches of its own and an arrival, 35 kinds of weather and light, endless mode in every environment and the endless journey, five machines with fifteen skins, four kinds of obstacle, stars, bottles, three power-ups and the repair toolbox, missions, crowns, unlocking, saving, music, and all [screens](#screens). Finishing level 35 for any number of stars shows fireworks and an ending of its own.

**Tentative, not approved:** crossing animals, mud and traffic signals as obstacles; optional bridges; camera variations; lucky draws.

## Future features

Where they would connect:

| Feature | Connects to |
|---|---|
| New obstacles and collectibles | `ETrackItem` and `URunBalance`, with a mesh in `BP_Road`. Moving obstacles also need the generator to reserve their whole path |
| A level or environment | The assets in `Core/Campaign/`; see [ARCHITECTURE.md](ARCHITECTURE.md#how-levels-and-weather-work) |

## Open questions

- Should each machine have its own best scores?
- Does the owner agree with the [machines](#machines), the [levels](#the-35-levels-built-provisional) and the [provisional defaults](#provisional-defaults)?
- Should Android's back action resume a paused run, or leave to the menu?
- Does the owner like the music?
- Languages, age rating and accessibility needs, such as colour-blind support or one-tap steering.
