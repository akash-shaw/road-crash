---
name: mobile-ui
description: Designs, builds and checks touch controls and UMG screens for portrait phones. Use for any HUD, menu, button, gesture or input mapping work.
---

# Portrait UI and touch input

The game design must already define the screen or control. If it does not, ask.

## Build

- Use UMG, with a Safe Zone at the root of every screen. The camera cutout is at the top and the gesture bar at the bottom.
- Anchor to edges and use boxes and size limits, not fixed positions. Unreal scales UI by the shorter side; 1080 units is the full width of a 1080-wide phone.
- Keep the bottom edge free of swipes, because Android uses it.
- Touch targets are at least 48 dp (about 130 units on a 1080 × 2400 phone), with space between them.
- Show state with shape, icon or text as well as colour. Keep text readable outdoors, and leave room for longer translations.
- Update widgets from events, not from Tick or property bindings. Collapse hidden panels. Avoid large translucent layers and full-screen blur.
- Handle input with Enhanced Input. Gestures raise game actions; the widget does not contain game rules. The mouse acts as a finger in the editor.

**Suggest, then ask.** These are common for portrait games, but the owner has not decided them: controls in the lower half for one thumb, a clear middle of the screen, pausing when the app loses focus, and what Android's back action does.

## Check

Look at a screenshot of each screen at these sizes, with the safe zone shown:

| Shape | Window |
|---|---|
| 16:9 | 540×960 |
| 20:9 | 432×960 |
| 21:9 | 411×960 |

Nothing may be cut off, overlapping or under the cutout. Then try every control in Play In Editor, including fast repeated taps and a press that ends outside the button. A real thumb on a real phone is still a separate test; report it as not done until it is.
