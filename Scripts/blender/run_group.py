"""Reload every kit script and run one group. In Blender's Python console or over MCP:

    import sys; sys.path.insert(0, r"<project>/Scripts/blender")
    import run_group; run_group.go("machine")     # also: road, obstacles, collectibles, fx, scenery, landmarks

Or without a window:  blender --background --python run_group.py -- machine
Every group replaces only its own objects in the .blend it belongs to.
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True

ROWS = {"scenery": 0, "landmarks": 20, "road": 0, "obstacles": 80, "collectibles": 90, "fx": 95}


def go(group, **kw):
    import kit, machine, road, scenery, studio, build_kit, build_machine
    for m in (kit, machine, road, scenery, studio, build_kit, build_machine):
        importlib.reload(m)
    if group == "machine":
        return build_machine.run(**kw)
    if group in road.GROUPS:
        return build_kit.run(group, road.GROUPS[group], "Road/RoadKit.blend", ROWS[group], **kw)
    return build_kit.run(group, scenery.GROUPS[group], "Environments/Countryside.blend", ROWS[group], **kw)


if __name__ == "__main__":
    for g in sys.argv[sys.argv.index("--") + 1:]:
        go(g)
