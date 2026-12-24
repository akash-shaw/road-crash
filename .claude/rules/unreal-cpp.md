---
paths:
  - "Source/**"
  - "Plugins/**/Source/**"
---

# C++ rules

- Read `Docs/ARCHITECTURE.md` before adding a class or module. Build and check with the `unreal-cpp` skill.
- Follow Unreal's naming (`U`, `A`, `F`, `E`, `I`, `b`) and put `.h` and `.cpp` side by side in a folder for each feature.
- Tick is off unless a class needs it. Prefer delegates, timers and one manager that updates many objects.
- Keep every `UObject` reference in a `UPROPERTY` with `TObjectPtr`. Use `TSoftObjectPtr` for assets that should not load at once. Bind delegates with weak or `UObject` bindings.
- No spawning, loading or allocating during a run where it can be avoided. Reuse actors that repeat during a run. Write a shared pool class only when a second system needs it.
- Expose tuning values with `UPROPERTY(EditDefaultsOnly)` or a data asset, with units in the name or metadata. No gameplay numbers in `.cpp` files, and no `/Game/...` paths in code.
- Expose to Blueprint only what Blueprints use.
- Prefer composition to deep inheritance. Add an interface or base class when the second user exists.
- No networking, online subsystem or analytics modules.
- Put logic that can be tested without a world in plain functions or structs, and add an automation test for it.
