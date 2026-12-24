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
| Movement | Always forward, in three lanes. No jumping, sliding or free steering | Lanes 2.5 m wide. 12.5 m/s, rising to 23 m/s |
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
- Android's back action closes the settings, pauses a run, or resumes a paused one (provisional).
- The run pauses by itself when the player leaves the app (provisional).

### Camera

Raised, behind the machine, tuned for portrait. The horizontal angle is fixed at 44°, and widens by 5° at top speed, so every screen shape shows the same width of road. The camera follows about half of the machine's sideways movement. It shakes briefly after a hit and never otherwise.

### Obstacles and fairness

Four kinds: pothole, barrier with cone, a stack of pipes across two lanes, and a parked van.

Every row of obstacles leaves one safe lane. The gap before a row always gives the player, at the speed of that place, 0.7 s to react **plus** the time to change from the last safe lane to the new one. While difficulty is low, the gap is longer. Even in full dust the next row is visible in time. Automated tests check this on hundreds of tracks.

The same track number always gives the same track for the same machine, on every phone and quality preset. Machines that change lanes more slowly get longer gaps, so their tracks differ. Quality presets never change rules, tracks or how far the player can see.

## Machines

**Approved:** machines may differ in looks and in stats, as different ways to play and not as better and worse ones. Skins change looks only. There is no upgrade system. **Built:** the three below, chosen with a [console command](ARCHITECTURE.md#console-commands-for-testing); there is no screen for it yet. **Provisional:** the roster, the names and every number except Badger's, which are the accepted ones.

| | Badger | Jackrabbit | Mammoth |
|---|---|---|---|
| For | The all-rounder, and the first machine | Quick hands: late dodges, little room for error | Steady driving: forgives hits, must plan ahead |
| Health | 100 | 75 | 150 |
| Changing one lane | 0.2 s | 0.16 s | 0.25 s |
| Water | 100, using 2.6 each second | 80, using 2.34 | 130, using 3.12 |
| Time on a full tank | 38 s | 34 s | 42 s |
| Skins | Sunflower, Polar, Night Shift | Mint, Bubblegum | Amethyst, Jungle |

- Speed, damage, collision size, score and what a bottle gives are the same for all, so scores stay roughly comparable. Best scores are kept for each mode, not for each machine.
- The track leaves time for the chosen machine's own lane change. Tests play every machine on many tracks.

## Levels and modes

| | Level | Endless |
|---|---|---|
| Goal | Reach the finish | Go as far as possible |
| **Built** | "Country Road", 1500 m | One endless countryside road |
| Difficulty | Rises to half of the maximum | Rises to the maximum over 3000 m |
| Ends | At the finish or without health | Without health |

Both use the same rules and systems. The best score of each is saved on the phone.

**Approved for later:** 35 levels in seven environments of five: Countryside, Snow, Beachside, Village, Modern City, Desert and Mountains. Levels get longer as they get harder. Every environment has several kinds of weather, and day and night. Endless can be played in one environment, or travelling through all of them.

## Progression (approved, not built)

- **Stars** unlock levels. **Crowns** unlock machines and skins. **Score** shows performance and personal bests, and buys nothing.
- Each level can have optional missions.
- Removed from the original concept: machine upgrades, and collecting tools such as hammers, screwdrivers, pliers and wrenches. The **repair toolbox** stays, for reviving.
- Power-ups: essential ones only.

### Provisional defaults

These answer the open questions of the prototype, so that later work has something to start from. None is built. All are single numbers or tables that can change without rework.

| Question | Default | Why |
|---|---|---|
| Stars of a level | Up to 3: finish; finish with at least half health; collect 70% of the road stars | Three clear goals that reward different skills |
| Unlocking levels | The next level opens when one is finished. Each new environment also needs 9 of the 15 stars of the one before | Nobody is stuck on one level, but a rush does not skip everything |
| Stars of a failed run | Not kept. A level keeps its best result | Easy to explain; replaying never loses anything |
| Earning crowns | 1 for each mission done for the first time, 3 for all 15 stars of an environment, and 1 for each new 1000 m record in endless, up to 10 | Every mode gives some, and the total is limited, so prices can be fair |
| Prices | Skin 5, Jackrabbit 10, Mammoth 20 crowns | The first skin comes early. The two machines need about a third of the roughly 100 crowns in the game |
| Roster at release | 5 machines with 3 skins each | Enough variety for seven environments, within the memory budget |
| Missions | 2 for each level, such as "no hits" or "never below 30% water" | Uses what the game already counts |
| Power-ups | Three: **Water Jet** (clears the dust and stops water use for 6 s), **Bumper** (the next hit does no damage), **Magnet** (pulls stars from all lanes for 8 s) | One for each of the three pressures: dust, hits, collecting. No boost of speed or score |
| Reviving | Once in a run, with a repair toolbox found in the same run. Back to half health, with 2 s of protection | A second chance that is earned, not bought |
| Weather | Each environment has clear weather and two kinds that suit it. Levels 1 and 2 are clear, 3 and 4 use one each, 5 is mixed | Learn the road first |
| Day and night | Levels 1 to 3 by day, 4 at sunset, 5 at night | Each environment ends on its most striking look |
| Endless journey | A new environment every 1500 m, through a tunnel or bridge of 60 m without obstacles, in the order of the levels | Hides the change of scenery, and gives a moment of rest |

Weather and light may change looks, never rules, grip or how far the player can see, unless the owner decides otherwise.

## Screens

Menu with both modes and the best scores, display during a run (health, water, stars, score, distance or progress, pause), pause, result, and settings (graphics preset, sound, vibration).

## Vibration

Only for moments that matter, never during ordinary driving: one short pulse for a collision, two heavier ones for breaking down, three light ones for finishing a level. Switching vibration on in the settings gives one pulse as a sample.

## Art direction

**Approved:** polished, colourful, stylized 3D with an identity of its own. [ART_DIRECTION.md](ART_DIRECTION.md) is the authority for shapes, colours, materials and effects.

## Audio direction

Short, friendly, mechanical. A low diesel hum with soft hammering and crumbling stone under a run, and bright sounds for rewards. Stars in a line climb a scale. Warnings play once, not in a loop. There is no music yet.

## Scope of what is built

One countryside environment with the rules, screens, sounds and modes above, three machines with seven skins, four obstacles, stars and bottles. The crown and the repair toolbox exist only as models.

Not built: the campaign, unlocking, crowns, a screen for machines or skins, missions, power-ups, reviving, other environments, weather, night, and the final screens and music.

**Tentative, not approved:** crossing animals, mud and traffic signals as obstacles; optional bridges; camera variations; lucky draws.

## Future features

Where they would connect:

| Feature | Connects to |
|---|---|
| New obstacles and collectibles | `ETrackItem` and `URunBalance`, with a mesh in `BP_Road`. Moving obstacles also need the generator to reserve their whole path |
| Power-ups | A new collectible, with a timer in `FRunSimulation` |
| Reviving | A way from `Failed` back to `Running`, in `FRunSimulation` |
| Stars, crowns, unlocking | `URoadCrashSave`. Runs already report their stars separately from score |
| Choosing machines and skins | `ARoadCrashGameMode::ChooseMachine`, a screen, and the choice in `URoadCrashSave` |
| Environments and weather | A child of `BP_Road` with other meshes, plus light, sky and air colours |

## Open questions

- Should each machine have its own best scores?
- Does the owner agree with the [machines](#machines) and the [provisional defaults](#provisional-defaults)?
- What makes the levels of one environment different besides length, weather and light?
- Should Android's back action resume a paused run, or leave to the menu?
- Music style. Languages, age rating and accessibility needs, such as colour-blind support or one-tap steering.
