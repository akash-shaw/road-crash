# Game design

What the game is. Sections marked **Approved** are the owner's decisions of 2026-12-24. **Provisional** choices were made while building the first playable version; the owner allowed them, and they are easy to change. **Tentative** ideas come from the original concept and are not approved for building. Agents must not fill gaps with guesses.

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
| Player | A stylized road-drilling machine | 2.7 m long. It collides as 2.1 × 1.3 m, smaller than it looks, so near misses are forgiven |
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

The same track number always gives the same track, on every phone and quality preset. Quality presets never change rules, tracks or how far the player can see.

## Levels and modes (approved)

| | Level | Endless |
|---|---|---|
| Goal | Reach the finish | Go as far as possible |
| Prototype | "Country Road", 1500 m (provisional) | One endless countryside road |
| Difficulty | Rises to half of the maximum | Rises to the maximum over 3000 m |
| Ends | At the finish or without health | Without health |

Both use the same rules and systems. The best score of each is saved on the phone.

## Screens

Menu with both modes and the best scores, display during a run (health, water, stars, score, distance or progress, pause), pause, result, and settings (graphics preset, sound, vibration).

## Art direction (approved: polished stylized 3D)

Cheerful, chunky and clean, like a well-made toy.

- **Shapes:** large and simple with rounded edges. Every obstacle has its own outline.
- **The machine:** a small, sturdy road breaker with a hard hat for a roof, two spiral drills in front and a clear water tank on its back. The tank shows how much water is left.
- **Colour:** plain painted colours with soft shading in the paint, not photographs or texture noise. The machine is sunflower yellow and orange. The road is cool blue-grey, so that it stands apart from warm obstacles, gold stars and blue bottles. Broken earth is warm brown.
- **Light:** one warm midday sun, a blue sky and a light haze.
- **Dust:** warm sand colour, never grey.
- **Effects:** solid little shapes such as rubble, round dust balls, drops and stars, instead of glowing or smoky sprites.
- **Avoid:** realism, heavy bloom, clutter beside the lanes, colours used by obstacles in the scenery.

For production, the machine needs a higher-detail model with the same parts, and each environment needs its own scenery set and finish. Interface text needs a typeface with more character than the engine's Roboto.

## Audio direction

Short, friendly, mechanical. A low diesel hum with soft hammering and crumbling stone under a run, and bright sounds for rewards. Stars in a line climb a scale. Warnings play once, not in a loop. There is no music yet.

## Prototype scope

Built: everything above, in one countryside environment. Not included: everything below.

## Future features

Approved in the concept, to be designed later: stars unlock levels, crowns unlock skins, drill skins, more environments (snow, beach road, village, modern city, desert, mountain road) and weather, missions.

**Tentative:** crossing animals, mud and traffic signals as obstacles; the repair toolbox; revival with a water jet; optional bridges; camera variations; tool collectibles; power-ups; lucky draws.

Where they would connect:

| Feature | Connects to |
|---|---|
| New obstacles and collectibles | `ETrackItem` and `URunBalance`, with a mesh in `BP_Road`. Moving obstacles also need the generator to reserve their whole path |
| Repair toolbox | A new collectible that raises health in `FRunSimulation`, as the bottle does for water |
| Revival | A way from `Failed` back to `Running`, in `FRunSimulation` |
| Star currency, crowns, unlocking | `URoadCrashSave`. Runs already report their stars separately from score |
| Skins | Other meshes in a child of `BP_DrillMachine` |
| Environments and weather | A child of `BP_Road` with other meshes, plus light, sky and air colours |

## Open questions

- Does the game feel right to the owner: speed, swipe distance, difficulty, dust?
- What do stars and crowns cost and unlock, and are stars from failed runs kept?
- How many levels, and what makes them different besides length?
- Should Android's back action resume a paused run, or leave to the menu?
- The promised reaction time counts from the safe lane of the last row. A player who passed that row in another free lane can need one more lane change, which leaves about 0.4 s instead of 0.7 s at top speed. Is that a fair penalty?
- Music style. Languages, age rating and accessibility needs, such as colour-blind support or one-tap steering.
