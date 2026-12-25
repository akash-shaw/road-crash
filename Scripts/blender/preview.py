"""Whole roadside scenes from the camera of the game, to judge how the pieces sit together. Saves only pictures.

environment("snow") places the sections of Scripts/unreal/layouts exactly as the game does."""
import math
import os
import random

import bpy

import build_kit
import studio
import terrain
from road import ground_height


def haze():
    """Something like the game's fog, for these pictures only."""
    for m in bpy.data.materials:
        if not m.name.startswith("M_") or "haze" in m:
            continue
        m["haze"] = 1
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        old = out.inputs[0].links[0].from_socket
        cam, ramp, mix, air = (nt.nodes.new(t) for t in ("ShaderNodeCameraData", "ShaderNodeMapRange", "ShaderNodeMixShader", "ShaderNodeEmission"))
        ramp.inputs[1].default_value, ramp.inputs[2].default_value, ramp.inputs[4].default_value = 35, 330, .62
        air.inputs[0].default_value = (.56, .74, .84, 1)
        nt.links.new(cam.outputs["View Distance"], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], mix.inputs[0])
        nt.links.new(old, mix.inputs[1]); nt.links.new(air.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])


def load():
    build_kit.open_target("Environments/Countryside.blend")
    for rel, start in (("Road/RoadKit.blend", ("SM_Road", "SM_Obs", "SM_Star", "SM_Pickup", "SM_FX")), ("Vehicles/Machines.blend", ("SM_Badger",))):
        path = os.path.join(studio.ROOT, "SourceArt", rel)
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith(start + ("Badger_",))]
        if "Machines" in rel:
            for o in dst.objects:
                if o.name.startswith("Badger_"):
                    o["part"] = 1
    haze()


class Scene:
    def __init__(self, seed=1):
        self.objs, self.rnd = [], random.Random(seed)

    def put(self, name, x, y, turn=0, s=1.0, z=None):
        o = bpy.data.objects.new("stage", bpy.data.meshes[name])
        o.location = (x, y, ground_height(x % 30, y) if z is None else z)
        o.rotation_euler = (0, 0, math.radians(turn))
        o.scale = (s,) * 3
        bpy.context.scene.collection.objects.link(o)
        self.objs.append(o)
        return o

    def row(self, name, x0, x1, step, y, **kw):
        x = x0
        while x < x1:
            self.put(name, x, y, **kw)
            x += step

    def scatter(self, name, n, x0, x1, y0, y1, s=(.8, 1.25)):
        r = self.rnd
        for _ in range(n):
            self.put(name, r.uniform(x0, x1), r.choice((1, -1)) * r.uniform(y0, y1), r.uniform(-60, 60), r.uniform(*s))

    def road(self, grounds, roads="ABC"):
        for i in range(9):
            r = roads[i % len(roads)]
            self.put("SM_Road_Segment" + ("" if r == "A" else "_" + r), -30 + 30 * i, 0, z=0)
            self.put("SM_Ground_" + grounds[i % len(grounds)], -30 + 30 * i, 0, z=0)
        for i in range(12):
            self.put("SM_Road_Damage_" + self.rnd.choice("ABCD"), -12 + i, 0, 180 * self.rnd.randrange(2), z=.002)
        self.put("SM_Env_Hills", 0, 0, z=0)
        for n, x, y, z, s in (("SM_Env_Cloud", 170, 34, 46, 3.4), ("SM_Env_Cloud_B", 185, -38, 58, 3.6), ("SM_Env_Cloud_C", 175, -6, 72, 3.0), ("SM_Env_Cloud_B", 190, 62, 74, 3.2), ("SM_Env_Cloud", 190, -72, 40, 3.0)):
            self.put(n, x, y, 0, s, z)

    def machine(self, at=(0, 0, 0)):
        for o in list(bpy.data.objects):
            if o.get("part"):
                q = o.copy()
                q.location = (o.location.x + at[0], o.location.y + at[1], o.location.z + at[2])
                bpy.context.scene.collection.objects.link(q)
                self.objs.append(q)

    def shoot(self, name, w=560, h=1244):
        a = math.radians(22.5)
        eye = (-7.2, 0, 5.2)
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                o.hide_render = o not in self.objs
        studio.aim(eye, (eye[0] + math.cos(a), 0, eye[2] - math.sin(a)), 44)
        studio.shoot(os.path.join(studio.PREV, name), w, h)
        for o in self.objs:
            bpy.data.objects.remove(o)


SKIES = {"day": ((.50, .72, .95), 3.2, (1, .95, .86)), "night": ((.05, .09, .2), .5, (.5, .66, 1))}


def environment(env, order=None, name=None, obstacles=(("Barrier", 30, -2.5), ("Van", 46, 2.5), ("Pipes", 62, -1.25))):
    """Pictures of the sections of one environment, five in each picture."""
    import importlib
    import sys
    sys.path.insert(0, os.path.join(studio.ROOT, "Scripts", "unreal"))
    data = importlib.reload(importlib.import_module("layouts." + env))
    build_kit.open_target(f"Environments/{data.NAME.replace(' ', '')}.blend")
    wanted = {"Vehicles/Machines.blend": lambda n: n.startswith(("SM_Badger", "Badger_")), "Road/RoadKit.blend": lambda n: n.startswith(("SM_Obs", "SM_Star", "SM_Bottle", "SM_Road_Impact")),
              "Environments/Countryside.blend": lambda n: n.startswith("SM_Env")}
    for rel, want in wanted.items():
        with bpy.data.libraries.load(os.path.join(studio.ROOT, "SourceArt", rel)) as (src, dst):
            dst.objects = [n for n in src.objects if want(n)]
        for o in dst.objects:
            if o.name.startswith("Badger_"):
                o["part"] = 1
    haze()
    height, made = terrain.HEIGHTS[data.ID], data.sections()
    full = lambda n: n if n.startswith("SM_") else f"{data.PREFIX}_{n}"
    lists = [order] if order else [list(made)[i:i + 5] for i in range(0, len(made), 5)]
    for number, names in enumerate(lists):
        s = Scene(number)
        for i in range(7):
            x0 = 30 * i - 12
            r = "ABAAC"[i % 5]
            s.put(f"{data.PREFIX}_Road" + ("" if r == "A" else "_" + r), x0, 0, z=0)
            part = made[names[i % len(names)]]
            s.put(f"{data.PREFIX}_Ground_{part.ground}", x0, 0, z=0)
            for p in part.places:
                x, y = p["at"][0], -p["at"][1]
                s.put(full(p["mesh"]), x0 + x, y, -p["yaw"] + (s.rnd.uniform(0, 360) if p["any_yaw"] else 0), p["scale"], height(x, y) + p["lift"])
        for i in range(9):
            s.put(f"{data.PREFIX}_Damage_{s.rnd.choice('ABCD')}", -9 + i, 0, 180 * s.rnd.randrange(2), z=.002)
        s.put(f"{data.PREFIX}_Hills", 0, 0, z=0)
        for n, x, y in obstacles:
            own = f"{data.PREFIX}_Obs_{n}"
            s.put(own if own in bpy.data.meshes else f"SM_Obs_{n}", x, y, z=0)
        for x in (14, 17, 20):
            s.put("SM_Star", x, 2.5, z=1.1)
        s.machine()
        s.shoot(f"{data.ID}_scene_{name or number}.png", 432, 960)


def farm_scene():
    s = Scene(4)
    s.road(["Segment", "Yard", "Wheat", "Green", "Segment", "Plough"])
    s.row("SM_Env_Fence", 1.5, 40, 3, 7.0); s.row("SM_Env_Fence", 49, 80, 3, 7.0)
    s.row("SM_Env_Hedge", 50, 110, 3, -7.4)
    s.row("SM_Env_Pole", -30, 200, 30, -8.6)
    s.row("SM_Env_Post", 0, 200, 15, 5.0); s.row("SM_Env_Post", 0, 200, 15, -5.0)
    s.put("SM_Env_Barn", 47, 19, 0); s.put("SM_Env_Silo", 55, 13.6); s.put("SM_Env_Tractor", 40, 13, -25); s.put("SM_Env_Cart", 39, -13.2, 35)
    s.put("SM_Env_Farmhouse", 49, -18.5); s.put("SM_Env_Haystack", 41, -18); s.put("SM_Env_Lamp", 31, -5.9, 180)
    s.put("SM_Env_Signpost", 25, -6.6); s.put("SM_Env_Tree_Oak", 24, 12.5); s.put("SM_Env_Tree_Round", 21, -11.5, 40); s.put("SM_Env_Tree_Apple", 12, -9.5)
    for x, y in ((27, 17), (30, 13), (22, 18)):
        s.put("SM_Env_Cow", x, y, s.rnd.uniform(-40, 40))
    for x, y in ((25, -15), (28, -13), (30, -17), (33, -14.5)):
        s.put("SM_Env_Sheep", x, y, s.rnd.uniform(-60, 200))
    s.put("SM_Env_Sunflowers", 13, 8.4); s.put("SM_Env_Sunflowers", 16.2, 8.6); s.put("SM_Env_Rocks", 9, 9.6); s.put("SM_Env_Bush", 6, -7.6); s.put("SM_Env_Scarecrow", 74, 12)
    for x in (66, 72, 80):
        s.put("SM_Env_HayBale", x, -14 - (x % 5), 20)
    s.scatter("SM_Env_Flowers", 16, 2, 50, 6.4, 11); s.scatter("SM_Env_Grass", 30, 0, 60, 5.6, 12)
    s.scatter("SM_Env_Tree_Round", 10, 62, 190, 10, 40); s.scatter("SM_Env_Tree_Tall", 9, 70, 190, 9, 40); s.scatter("SM_Env_Tree_Oak", 8, 80, 190, 14, 44); s.scatter("SM_Env_Tree_Birch", 6, 60, 160, 9, 30)
    s.put("SM_Env_Windmill", 118, 24); s.put("SM_Env_Windmill_Blades", 118 - 1.96, 24, z=ground_height(28, 24) + 6.55)
    s.put("SM_Star", 14, 2.5, z=1.1); s.put("SM_Star", 17, 2.5, z=1.1); s.put("SM_Pickup_Jet", 26, 0, z=1.1); s.put("SM_Obs_Barrier", 34, -2.5, z=0)
    s.machine()
    s.shoot("Countryside_scene_farm.png")


def village_scene():
    s = Scene(9)
    s.road(["Segment", "Segment", "Plough", "Segment", "Wheat", "Green"], "CAB")
    s.row("SM_Env_Wall", 1.5, 34, 3, -7.2); s.row("SM_Env_Hedge", 1.5, 28, 3, 7.4)
    for x in (12, 42, 72, 102):
        s.put("SM_Env_Lamp", x, 5.9, 0); s.put("SM_Env_Lamp", x + 15, -5.9, 180)
    s.put("SM_Env_Cottage", 24, 13.5); s.put("SM_Env_Cottage", 58, -14, 0); s.put("SM_Env_Church", 47, -20); s.put("SM_Env_WaterTower", 76, 20)
    s.put("SM_Env_Windmill", 40, 20); s.put("SM_Env_Windmill_Blades", 38.04, 20, z=ground_height(10, 20) + 6.55)
    s.put("SM_Env_Pond", 20, -14.5); s.put("SM_Env_Reeds", 23, -11.4); s.put("SM_Env_Tree_Birch", 16, -10.2); s.put("SM_Env_Tree_Birch", 28, -11, 100)
    s.put("SM_Env_Tree_Apple", 14, 10.5); s.put("SM_Env_Tree_Apple", 33, 10.5, 60); s.put("SM_Env_Sign", 20, -5.7); s.put("SM_Env_Rock", 9, -8.6)
    s.scatter("SM_Env_Flowers", 14, 2, 50, 6, 10); s.scatter("SM_Env_Grass", 26, 0, 60, 5.6, 12); s.scatter("SM_Env_Bush", 14, 10, 120, 9, 24)
    s.scatter("SM_Env_Tree_Pine", 18, 58, 190, 12, 44); s.scatter("SM_Env_Tree_Round", 10, 66, 190, 9, 40); s.scatter("SM_Env_Tree_Oak", 6, 70, 180, 14, 40)
    s.put("SM_Star", 12, -2.5, z=1.1); s.put("SM_Pickup_Bumper", 20, -2.5, z=1.1); s.put("SM_Pickup_Magnet", 28, 2.5, z=1.1); s.put("SM_Obs_Van", 38, 0, z=0)
    s.machine()
    s.shoot("Countryside_scene_village.png")


def run():
    load()
    farm_scene()
    village_scene()
