"""Reload every kit script and run one group. In Blender's Python console or over MCP:

    import sys; sys.path.insert(0, r"<project>/Scripts/blender")
    import run_group; run_group.go("Badger")

Or without a window:  blender --background --python run_group.py -- Badger
Groups: Badger, Jackrabbit, Mammoth; road, obstacles, collectibles, pickups, fx, powerups, workshop; ground, scenery, landmarks.
Every group replaces only its own objects in the .blend it belongs to. "preview" renders whole roadside scenes and saves
nothing else.
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True

# One module and one .blend for each environment after the countryside. Their groups start with this name.
ENVIRONMENTS = {"snow": "Snow", "beach": "Beachside", "village": "Village", "city": "ModernCity", "desert": "Desert", "mountain": "Mountains"}
MODULES = ("terrain", "kit", "palette", "pkit", "machines", "road", "props", "ground", "foliage", "farm", "buildings", "backdrop", "scenery",
           "env", *ENVIRONMENTS, "workshop", "studio", "build_kit", "build_machines", "preview")
# Where a group lies in its .blend, along Y
ROWS = {"road": 0, "obstacles": 80, "collectibles": 90, "fx": 95, "pickups": 100, "powerups": 110, "workshop": 130,
        "scenery": 0, "landmarks": 30, "ground": 400}


def go(group, **kw):
    m = {name: importlib.import_module(name) for name in MODULES}
    for name in MODULES:
        importlib.reload(m[name])
    if group.startswith("preview:"):
        return m["preview"].environment(group[8:])
    if group == "preview":
        return m["preview"].run()
    if group in m["machines"].ROSTER:
        return m["build_machines"].run(group, **kw)
    run = m["build_kit"].run
    for groups in (m["road"].GROUPS, m["props"].GROUPS, m["workshop"].GROUPS):
        if group in groups:
            return run(group, groups[group], "Road/RoadKit.blend", ROWS[group], **kw)
    for groups in (m["ground"].GROUPS, m["scenery"].GROUPS):
        if group in groups:
            return run(group, groups[group], "Environments/Countryside.blend", ROWS[group], **kw)
    env = group.partition("_")[0]
    if env in ENVIRONMENTS and group in m[env].GROUPS:
        return run(group, m[env].GROUPS[group], f"Environments/{ENVIRONMENTS[env]}.blend", 60 * list(m[env].GROUPS).index(group), **kw)
    if env in ENVIRONMENTS and group == env:            # all of it
        return [go(g, **kw) for g in m[env].GROUPS]
    raise SystemExit(f"Unknown group {group}")


if __name__ == "__main__":
    for g in sys.argv[sys.argv.index("--") + 1:]:
        go(g)
