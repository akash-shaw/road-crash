"""Rebuild the machines in SourceArt/Vehicles/Machines.blend, their FBX files and previews. See run_group.py."""
import math
import os

import bpy

import build_kit
import machines
import studio

LIMITS = {"Body": 11000, "Wheel": 1200, "Auger": 1900, "Water": 220, "Hammer": 1200, "Drum": 2600, "Link": 110}
REL = "Vehicles/Machines.blend"


def run(name, export=True, save=True, big=True):
    build_kit.open_target(REL)
    parts, build, line = machines.ROSTER[name]
    for title in (name, name + "_Assembled"):
        old = bpy.data.collections.get(title)
        if old:
            for o in list(old.objects):
                me = o.data
                bpy.data.objects.remove(o)
                if not me.users:
                    bpy.data.meshes.remove(me)
            bpy.data.collections.remove(old)
    obs = build()
    studio.report(obs, {o.name: LIMITS[o.name.split("_")[-1]] for o in obs})
    asm = bpy.data.collections.new(name + "_Assembled")     # what the game puts together, to look at in Blender
    coll = bpy.data.collections.new(name)
    for c in (coll, asm):
        bpy.context.scene.collection.children.link(c)
    for i, o in enumerate(obs):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        o.location = (2.5 * i, line + 3.5, 0)               # export puts them back on the origin
    spots = [("Body", obs[0].name, (0, 0, 0), 0, 1, "")] + parts + machines.belt(name)
    total = 0
    for part, mesh, at, yaw, scale, kind in spots:
        # Positions are written for Unreal, where +Y is on the right. Blender's is on the left.
        o = bpy.data.objects.new(f"{name}_{part}", bpy.data.meshes[mesh])
        o.location = (at[0], line - at[1], at[2])
        o.rotation_euler = (0, math.radians(-machines.pitch_of(part, kind)), math.radians(-yaw))
        o.scale = (scale,) * 3
        asm.objects.link(o)
        total += len(o.data.loop_triangles)
    print(f"{name} assembled: {total} triangles")
    if export:
        for o in obs:
            studio.export(o)
    was = {o: o.hide_render for o in bpy.context.scene.objects if o.type == "MESH"}
    for o in was:
        o.hide_render = o.name not in asm.objects
    y = line
    for view, eye, at, fov, w, h in (("rear", (-5.2, y, 4.1), (.1, y, .75), 26, 520, 520), ("quarter", (-4.2, y - 3.6, 2.6), (0, y, .8), 26, 520, 520),
                                     ("front", (5.6, y + 4.3, 2.7), (.1, y, .8), 25, 520, 520)):
        studio.aim(eye, at, fov)
        studio.shoot(os.path.join(studio.PREV, f"{name}_{view}.png"), w, h)
    for o, v in was.items():
        o.hide_render = v
    if save:
        studio.save(REL)
