---
paths:
  - "Config/**"
  - "*.uproject"
  - "Build/**"
---

# Configuration rules

- Rendering and quality presets: read `Docs/PERFORMANCE.md` first. Android: read `Docs/ANDROID_BUILD.md` first.
- Do not put preset values such as `r.Mobile.AntiAliasing` or any `sg.*` in `DefaultEngine.ini`. They would override every preset.
- In portrait, `r.MobileContentScaleFactor` sets the height, 1280 × the value.
- The editor rewrites these files while it is open, and it reads them only at startup. Close it, or restart it after the edit, then confirm the value in the editor.
- Unreal may add a `SecurityToken` or signing passwords to `DefaultEngine.ini`. Move them to `Config/UserEngine.ini`; never commit them.
- A plugin marked Editor-only in `RoadCrash.uproject` is missing on the phone. Enabling one for the game, or adding a new one, needs the owner's approval and an entry in `Docs/DECISIONS.md`.
- Keep line endings as they are.
