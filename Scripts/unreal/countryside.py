"""What the countryside is made of: roadside sections, weathers and the five levels. Only data, read by build_assets.py.

Places are in metres: along the 30 m section, and sideways from the middle of the road, right is positive. The road ends at
4.4, its ditch at 6.4, and fields lie between 9.6 and 27.5. Buildings look towards the player and must not be turned.
"""
import random

GROUNDS = ["Segment", "Wheat", "Plough", "Green", "Yard"]
SWAYING = ("Tree_Oak", "Tree_Round", "Tree_Tall", "Tree_Birch", "Tree_Pine", "Tree_Apple", "Bush", "Hedge", "Grass", "Flowers", "Sunflowers", "Reeds")
SCENERY = [*SWAYING, "Rock", "Rocks", "Fence", "Wall", "Pole", "Post", "Sign", "Signpost", "HayBale", "Haystack", "Scarecrow", "Cow", "Sheep", "Tractor",
           "Cart", "Lamp", "Barn", "Farmhouse", "Cottage", "Silo", "Windmill", "Windmill_Blades", "Church", "WaterTower", "Pond"]
LOW, MEDIUM, HIGH = 0, 1, 2


class Section:
    """Collects the places of one section. The same seed always gives the same section."""

    def __init__(self, seed, ground="Segment", posts=True):
        self.ground, self.places, self.random = ground, [], random.Random(seed)
        self.put("Pole", 0, -8.7)       # its wires reach to the next section, so every section has one
        if posts:
            for x in (7.5, 22.5):
                self.put("Post", x, 4.95), self.put("Post", x, -4.95)

    def put(self, mesh, x, side, yaw=0, scale=1., lift=0, vary=0, any_yaw=False, preset=LOW):
        self.places.append(dict(mesh=mesh, at=(x, side), yaw=yaw, scale=scale, lift=lift, vary=vary, any_yaw=any_yaw, preset=preset))
        return self

    def row(self, mesh, side, start=0, end=30, step=3):
        x = start + step / 2
        while x < end:
            self.put(mesh, x, side)
            x += step
        return self

    def scatter(self, mesh, count, near, far, side=None, low=.85, high=1.25, preset=LOW, vary=.8, any_yaw=True):
        """Spread evenly along the section, so that nothing piles up."""
        for i in range(count):
            s = side or self.random.choice((1, -1))
            x = (i + self.random.uniform(.15, .85)) * 30 / count
            self.put(mesh, x, s * self.random.uniform(near, far), scale=self.random.uniform(low, high), vary=vary, any_yaw=any_yaw, preset=preset)
        return self

    def green(self, flowers=4, grass=5):
        """What grows everywhere at the edge of the road."""
        self.scatter("Flowers", flowers, 6.9, 8.6, preset=MEDIUM, vary=.4)
        self.scatter("Grass", grass, 6.6, 9, preset=MEDIUM, vary=.4)
        return self.scatter("Grass", grass, 6.6, 9.5, preset=HIGH, vary=.4)


def sections():
    out = {}

    s = out["Meadow"] = Section(1)
    s.row("Fence", 7.4)
    s.put("Tree_Oak", 9, 13, vary=1).put("Tree_Round", 22, 11.5, vary=1).put("Bush", 24, 9.2, vary=.5)
    s.put("Tree_Tall", 5, -12.5, vary=1).put("Tree_Birch", 20, -13, vary=1).put("Rocks", 13, -9.8, vary=.5).put("Bush", 27, -10.8, vary=.5)
    s.scatter("Tree_Round", 3, 18, 34).scatter("Tree_Oak", 2, 20, 38).green(6)

    s = out["Pasture"] = Section(2, "Green")
    s.row("Fence", 7.4).row("Fence", -7.3)
    s.put("Cow", 8, 13, -25, vary=1).put("Cow", 14, 17, 40, vary=1).put("Cow", 19, 12, 10, vary=1)
    s.put("Sheep", 6, -12, 30, vary=1).put("Sheep", 10, -14.5, -50, vary=1).put("Sheep", 13, -11.5, 100, vary=1).put("Sheep", 22, -16, 0, vary=1)
    s.put("Tree_Oak", 26, 20, vary=1).put("Tree_Oak", 18, -22, vary=1).put("Haystack", 26, -13.5)
    s.scatter("Tree_Tall", 2, 28, 38).green(3)

    s = out["Orchard"] = Section(3, "Green")
    s.row("Fence", -7.3)
    for x in (4, 11.5, 19, 26.5):
        s.put("Tree_Apple", x, 10.5, vary=.4, any_yaw=True).put("Tree_Apple", x + 1.5, 15.5, vary=.4, any_yaw=True)
        s.put("Tree_Apple", x, -11, vary=.4, any_yaw=True).put("Tree_Apple", x + 1.5, -16.5, vary=.4, any_yaw=True, preset=MEDIUM)
    s.put("Cart", 16, 8.6, 12).green(4)

    s = out["WheatField"] = Section(4, "Wheat")
    s.put("Scarecrow", 17, 13.5, 0).put("HayBale", 7, -12, 25).put("HayBale", 14, -15.5, -10).put("HayBale", 23, -12.5, 60)
    s.put("Tree_Oak", 28, 31, vary=1).put("Tree_Tall", 10, 30, vary=1).put("Tree_Tall", 13, 31, vary=1).put("Tree_Round", 20, -30, vary=2)
    s.scatter("Sunflowers", 3, 7.6, 8.4, 1, .85, 1.05, vary=.2, any_yaw=False).green(5)      # sunflowers have no back

    s = out["Sunflowers"] = Section(5, "Plough")
    for x in (3, 9, 15, 21, 27):
        s.put("Sunflowers", x, 8.2, scale=.95).put("Sunflowers", x + 2, 10.6, scale=1.05, preset=MEDIUM).put("Sunflowers", x - 1, -10.4)
    s.put("Tractor", 20, 14.5, 0).put("Scarecrow", 9, -14).put("Tree_Round", 5, 30, vary=2).put("Tree_Birch", 25, -30, vary=2).green(2)

    s = out["Farmyard"] = Section(6, "Yard")
    s.put("Barn", 19, -19).put("Silo", 26.5, -13.6).put("Tractor", 11.5, -13, 25)
    s.put("Farmhouse", 20, 18.5).put("Haystack", 9, 17).put("Cart", 9, 12.8, -35).put("Lamp", 3, 5.9, 180)
    s.put("Tree_Oak", 28, 29, vary=1).put("Tree_Round", 4, -22, vary=1).put("Tree_Apple", 28.5, 11)
    s.row("Fence", -7.3, 18, 30).row("Hedge", 7.6, 15, 30).green(3, 3)

    s = out["Windmill"] = Section(7, "Wheat")
    s.put("Windmill", 18, 20).put("Windmill_Blades", 16.04, 20, lift=6.55)
    s.row("Wall", 7.5).put("HayBale", 8, 11.5, 35).put("HayBale", 26, 12.5, -20)
    s.put("Tree_Birch", 7, -11.5, vary=1).put("Tree_Birch", 12, -13.5, vary=1).put("Bush", 21, -9.5, vary=.5).put("Tree_Tall", 25, -30, vary=1).green(4)

    s = out["Pines"] = Section(8)
    s.scatter("Tree_Pine", 5, 10.5, 15, 1, .8, 1.15).scatter("Tree_Pine", 4, 11.5, 16, -1, .8, 1.15).scatter("Tree_Pine", 6, 18, 34, None, 1, 1.35)
    s.put("Rocks", 8, 9, vary=.5).put("Rock", 19, -9.8, vary=.5).put("Rock", 27, 8.8, vary=.5).put("Bush", 14, -10.2, vary=.5).green(1, 5)

    s = out["Pond"] = Section(9)
    s.put("Pond", 16, 14.5).put("Reeds", 12, 11.2, vary=.2).put("Reeds", 19.5, 11, vary=.2).put("Reeds", 21, 13, vary=.2)
    s.put("Tree_Birch", 7, 11, vary=.5).put("Tree_Birch", 25, 12.5, vary=.5).put("Rocks", 9, 14.5)
    s.row("Hedge", -7.7, 0, 18).put("Tree_Oak", 23, -13.5, vary=1).put("Sign", 26, -5.9).put("Tree_Round", 10, -14, vary=1).put("Tree_Tall", 15, 32, vary=1).green(5)

    s = out["Village"] = Section(10, "Segment", posts=False)
    s.row("Wall", 7.3, 0, 12).row("Hedge", -7.6, 0, 15)
    s.put("Cottage", 13, 14).put("Cottage", 24, -13.5).put("Farmhouse", 11, -19.5).put("Lamp", 6, 5.9, 180).put("Lamp", 21, -5.9)
    s.put("Tree_Apple", 22, 10.5).put("Tree_Round", 26, 19, vary=1).put("Tree_Apple", 17.5, -10.8).put("Signpost", 28, 6.7).put("Cart", 27, 10.8, 20, preset=MEDIUM).green(4, 2)

    s = out["Church"] = Section(11, "Segment", posts=False)
    s.put("Church", 17, -19.5).row("Wall", -7.6).put("Tree_Tall", 8, -13).put("Tree_Tall", 8, -25.5).put("Tree_Tall", 27, -12)
    s.put("Cottage", 21, 14).put("Tree_Oak", 9, 14, vary=.5).put("Lamp", 6, -5.9).put("Lamp", 21, 5.9, 180).row("Hedge", 7.6, 0, 15)
    s.put("Tree_Round", 28.5, 11.5, vary=.5).green(4, 2)

    s = out["WaterTower"] = Section(12, "Plough")
    s.put("WaterTower", 18, -16).put("Silo", 24, -20).put("Tractor", 10, -12.5, 15).row("Hedge", 7.6)
    s.put("Tree_Oak", 22, 30, vary=1).put("Tree_Tall", 6, 29, vary=1).put("Tree_Tall", 9, 30, vary=1).put("Scarecrow", 15, 14).put("Sign", 26, 5.9).green(3)
    return out


ENDLESS = ["Meadow", "Pasture", "WheatField", "Farmyard", "Orchard", "Pines", "Pond", "Sunflowers", "Windmill", "Village", "Church", "Meadow", "WaterTower", "Pines", "Pasture"]

# Colours are linear.
WEATHERS = {
    "Clear": dict(name="Clear"),
    "Cloudy": dict(name="Cloudy", sky_top=(.16, .30, .50), horizon=(.52, .66, .76), clouds=(.80, .85, .92), sun=(1, .96, .90), sun_intensity=2.0, sun_direction=(-58, -40),
                   ambient=(.90, .96, 1), ambient_intensity=.95),
    "Rain": dict(name="Light rain", sky_top=(.10, .16, .25), horizon=(.33, .42, .50), clouds=(.42, .48, .56), sun=(.85, .92, 1), sun_intensity=1.35, sun_direction=(-62, -40),
                 ambient=(.82, .92, 1), ambient_intensity=.95, lift=.10, dust_brightness=.75, rain=1),
    "Sunset": dict(name="Sunset", sky_top=(.13, .14, .42), horizon=(.98, .40, .16), disc=(1.5, .75, .28), disc_size=.55, clouds=(1.0, .55, .42), sun=(1, .60, .32), sun_intensity=3.3,
                   sun_direction=(-24, -125), ambient=(.86, .70, .95), ambient_intensity=.62, night=.35, lift=.08, dust_brightness=.9),
    "Night": dict(name="Night", sky_top=(.004, .010, .045), horizon=(.030, .060, .16), disc=(.85, .95, 1.1), disc_size=.38, stars=1, clouds=(.055, .08, .16), sun=(.50, .66, 1), sun_intensity=.75,
                  sun_direction=(-48, -140), ambient=(.42, .56, 1), ambient_intensity=.34, night=1, lift=.42, dust_brightness=.34),
}
ENDLESS_WEATHERS = ["Clear", "Cloudy", "Sunset", "Night", "Rain"]


def mission(objective, amount=0, machine="", crowns=1):
    return dict(objective=objective, amount=amount, machine=machine, crowns=crowns)


# A section of the track: (part of the level where it ends, pattern, favourite obstacle)
LEVELS = [
    dict(id="Countryside1", name="First Shift", hint="A clear morning and an open road.", seed=7, length_metres=1500, start_difficulty=0, end_difficulty=.5, weather="Clear",
         sections=[], missions=[mission("NoHits"), mission("Water", .4)],
         roadside=["Meadow", "Pasture", "Meadow", "Farmyard", "WheatField", "Orchard", "Pasture", "Windmill"]),
    dict(id="Countryside2", name="Orchard Lane", hint="Swing from side to side between the barriers.", seed=12, length_metres=1700, start_difficulty=.10, end_difficulty=.60, weather="Cloudy",
         sections=[(.25, "Mixed", None), (.50, "Slalom", "Barrier"), (.72, "Mixed", None), (1, "Slalom", "Pothole")], seconds_between_power_ups=26, seconds_between_toolboxes=0,
         missions=[mission("NoHits"), mission("Stars", 70)],
         roadside=["Orchard", "Orchard", "Meadow", "Pond", "Orchard", "Village", "Pasture", "Sunflowers"]),
    dict(id="Countryside3", name="Rainy Harvest", hint="Parked vans leave one narrow way through.", seed=23, length_metres=1900, start_difficulty=.20, end_difficulty=.70, weather="Rain",
         sections=[(.22, "Mixed", None), (.45, "Corridor", "Van"), (.65, "Mixed", "Pothole"), (.88, "Corridor", "Van"), (1, "Mixed", None)], seconds_between_power_ups=25, seconds_between_toolboxes=60,
         missions=[mission("Water", .35), mission("Machine", machine="Jackrabbit")],
         roadside=["WheatField", "Sunflowers", "WaterTower", "WheatField", "Farmyard", "Pines", "Windmill", "Sunflowers"]),
    dict(id="Countryside4", name="Golden Hour", hint="Long pipes block the road. Cross it in time.", seed=34, length_metres=2100, start_difficulty=.30, end_difficulty=.85, weather="Sunset",
         sections=[(.20, "Mixed", None), (.42, "Crossing", "Pipes"), (.60, "Slalom", None), (.82, "Crossing", "Pipes"), (1, "Mixed", None)], seconds_between_power_ups=24, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Machine", machine="Mammoth")],
         roadside=["Windmill", "Pasture", "Pond", "Meadow", "WheatField", "Church", "Village", "Orchard"]),
    dict(id="Countryside5", name="Night Shift", hint="Everything you have learned, in the dark.", seed=45, length_metres=2400, start_difficulty=.40, end_difficulty=1, weather="Night",
         sections=[(.18, "Mixed", None), (.36, "Corridor", "Barrier"), (.52, "Crossing", None), (.70, "Slalom", "Van"), (.85, "Mixed", None), (1, "Corridor", "Pipes")],
         seconds_between_power_ups=22, seconds_between_toolboxes=60, missions=[mission("NoHits"), mission("Stars", 110)],
         roadside=["Village", "Church", "Village", "Farmyard", "Pines", "Pond", "Windmill", "Pines"]),
]
COMING_LATER = ["Snow", "Beachside", "Village", "Modern City", "Desert", "Mountains"]
