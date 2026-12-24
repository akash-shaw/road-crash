"""Rebuild SourceArt/Vehicles/DrillMachine.blend and its FBX files. See build_all.py."""
import os

import bpy

import machine
import studio

LIMITS = {"SM_Drill_Body": 7000, "SM_Drill_Wheel": 700, "SM_Drill_Auger": 900, "SM_Drill_Tank": 200}


def run(export=True, save=True):
    studio.reset()
    obs = machine.build()
    studio.report(obs, LIMITS)
    body, wheel, auger, tank = obs
    asm = bpy.data.collections.new("Assembled_Preview")
    bpy.context.scene.collection.children.link(asm)
    placed = [(body, [(0, 0, 0)]), (wheel, machine.WHEELS), (auger, machine.AUGERS), (tank, [machine.TANK])]
    for src, spots in placed:
        for i, p in enumerate(spots):
            o = bpy.data.objects.new(f"Preview_{src.name[9:]}_{i}", src.data)
            o.location = p
            if src is auger and p[1] < 0:
                o.rotation_euler.z = 1.2
            asm.objects.link(o)
    for i, o in enumerate(obs):
        o.location = (0, 4 + 2 * i, 0)          # export puts them back on the origin
    if export:
        for o in obs:
            studio.export(o)
        studio.sheet(obs, "DrillMachine_sheet.png", cols=4)
    studio.aim((-7, 0, 5), (1.2, 0, .7), 42)
    for o in obs:
        o.hide_render = True
    studio.shoot(os.path.join(studio.PREV, "DrillMachine_gameplay.png"), 300, 660)
    studio.aim((-3.4, 0, 2.9), (0, 0, .95), 42)
    studio.shoot(os.path.join(studio.PREV, "DrillMachine_rear.png"), 480, 480)
    studio.aim((-3.2, -2.6, 2.3), (0, 0, .9), 42)
    studio.shoot(os.path.join(studio.PREV, "DrillMachine_quarter.png"), 480, 480)
    for o in obs:
        o.hide_render = False
    if save:
        studio.save("Vehicles/DrillMachine.blend")
