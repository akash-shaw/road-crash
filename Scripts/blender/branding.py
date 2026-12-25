"""Pictures of the machines on a clear ground, for the icon, the splash screen and the key art. Changes no .blend file.

    blender --background --python Scripts/blender/branding.py

Writes SourceArt/Branding/Machine_<name>.png. Scripts/make_pictures.py puts them together."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import machines
import studio

bpy.ops.wm.open_mainfile(filepath=os.path.join(studio.ROOT, "SourceArt", "Vehicles", "Machines.blend"), load_ui=False)
scene = bpy.context.scene
scene.render.film_transparent = True
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
for light in [o for o in scene.objects if o.type == "LIGHT"]:
    bpy.data.objects.remove(light)
for name, turn, power, color in (("Key", (48, 0, 128), 4.6, (1, .95, .86)), ("Fill", (62, 0, 30), 1.6, (.72, .86, 1)), ("Rim", (55, 0, -70), 3.0, (1, .86, .62))):
    lamp = bpy.data.lights.new(name, "SUN")
    lamp.energy, lamp.color, lamp.angle = power, color, .1
    sun = bpy.data.objects.new(name, lamp)
    sun.rotation_euler = [math.radians(a) for a in turn]
    scene.collection.objects.link(sun)
out = os.path.join(studio.ROOT, "SourceArt", "Branding")
os.makedirs(out, exist_ok=True)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]


def shoot(name, file, eye, at, fov, wide, high):
    show = {o.name for o in bpy.data.collections[name + "_Assembled"].objects}
    for o in meshes:
        o.hide_render = o.name not in show
    y = machines.ROSTER[name][2]
    studio.aim((eye[0], y + eye[1], eye[2]), (at[0], y + at[1], at[2]), fov)
    studio.shoot(os.path.join(out, file), wide, high)


shoot("Badger", "Machine_Icon.png", (5.0, 2.7, 1.9), (.12, .02, .96), 33, 1024, 1024)
for name, zoom in (("Badger", 32), ("Jackrabbit", 32), ("Mammoth", 36), ("Camel", 36), ("Rhino", 34)):
    shoot(name, f"Machine_{name}.png", (5.4, 3.2, 1.9), (.05, 0, .95), zoom, 900, 900)
