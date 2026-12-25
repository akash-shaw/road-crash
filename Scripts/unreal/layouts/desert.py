"""Desert: sections, light and levels 26 to 30. The models are in Scripts/blender/desert.py."""
from . import HIGH, MEDIUM, Section, mission, way

ID, NAME, PREFIX, FOLDER = "Desert", "Desert", "SM_Desert", "/Game/Environments/Desert"
GROUNDS = ["Sand", "Cracked", "Yard"]
SWAYING = ("Palm", "Scrub")
SCENERY = ["Rocks", "Pillar", "Arch", "Mesa", "Cactus", "Cactus_Small", "Scrub", "Tumbleweed", "Palm", "Bones", "Post", "Fence", "Sign", "Drums", "Camel", "Oasis", "Tent", "House", "Station", "Ruin"]
PLAIN = ("Scrub", "Fence", "Post", "Tent", "Tumbleweed")
GROUND_LOOK = {"DetailTiling": .26, "DetailStrength": .26, "PatchTiling": .038, "PatchStrength": .40, "Specular": .10, "Roughness": .92}
OBSTACLES = {"Van": ("Van", 48), "Pipes": ("Pipes", 51), "Barrier": ("Barrier", 52)}
DUST, PUFF = (.62, .36, .22), (.54, .34, .20)
MATERIALS = {}


def section(seed, ground="Sand"):
    s = Section(seed, ground)
    return s.both("Post", 5.0, 15)


def wild(s, cacti=3):
    return s.scatter("Cactus", cacti, 9.5, 17, None, .8, 1.25).scatter("Scrub", 6, 6.6, 11, None, .8, 1.4).scatter("Cactus_Small", 3, 7.2, 10, None, .85, 1.25, preset=MEDIUM).scatter("Rocks", 2, 9, 15, None, .8, 1.7).scatter("Cactus", 3, 20, 36, None, 1, 1.5)


def sections():
    out = {}
    s = out["Cacti"] = wild(section(1), 5)
    s.put("Bones", 14, -7.6, 30).put("Tumbleweed", 22, 6.9, vary=2)

    s = out["Mesa"] = wild(section(2), 2)
    s.put("Mesa", 18, 27).put("Pillar", 8, -13).put("Rocks", 12, -11, scale=1.5).put("Rocks", 24, 13.5, scale=2)

    s = out["Arch"] = section(3)
    s.put("Arch", 17, 15.5).put("Pillar", 9, -16, scale=1.2).put("Pillar", 13.5, -19.5, scale=.85).put("Rocks", 23, -10, scale=1.7).scatter("Scrub", 6, 6.6, 10).scatter("Cactus", 3, 10, 16, -1, start=16).put("Bones", 7, 8, -20).scatter("Cactus_Small", 3, 7.2, 9.5, preset=MEDIUM)

    s = out["Oasis"] = section(4)
    s.put("Oasis", 15, 14.0)
    for x, y in ((8.5, 11), (9, 17), (15.5, 20), (21.4, 17.5), (21.8, 10.8)):
        s.put("Palm", x, y, vary=.4, any_yaw=True, scale=s.random.uniform(.9, 1.2))
    s.put("Camel", 13.2, 8.2, 60).put("Tent", 22, -12.5).put("Camel", 13, -10.5, -35).put("Camel", 9.4, -12.4, 15, scale=.9).put("Palm", 27, -10, any_yaw=True).scatter("Scrub", 4, 6.8, 9, -1).put("Rocks", 4, -11)

    s = out["Station"] = section(5, "Yard")
    s.put("Station", 19, 14.0).put("Drums", 10, 9.0, 15).put("Sign", 6, 6.3).put("House", 19, -14.5).row("Fence", -8, 0, 9).row("Fence", -8, 21, 30).put("Cactus", 28, -10).put("Cactus_Small", 11, -8.8).put("Tumbleweed", 27, 7, vary=1).scatter("Cactus", 3, 22, 36)

    s = out["Pueblo"] = section(6, "Yard")
    s.put("House", 19, 13.5).put("House", 24, -13.8).put("House", 14, -22, scale=1.15).put("House", 27, 25).put("Drums", 12, -10, 40).put("Camel", 10.6, 9.6, 25).put("Cactus", 27.5, 9.5).put("Cactus", 6, -10).put("Palm", 9, 14, any_yaw=True).row("Fence", 8, 0, 9).put("Cactus_Small", 27.5, -9)

    s = out["Ruins"] = section(7)
    s.put("Ruin", 17, -13.5).put("Rocks", 25, -11, scale=1.4).put("Pillar", 9, 14).put("Bones", 13, 7.8).scatter("Scrub", 6, 6.8, 10).scatter("Cactus", 4, 10, 17, 1).put("Mesa", 14, -38).put("Cactus_Small", 6, -8.5)

    s = out["Dunes"] = section(8)
    s.scatter("Scrub", 7, 6.8, 13, None, .8, 1.3).put("Bones", 21, 8, 60).put("Camel", 11, -14, 70).put("Camel", 14.6, -14.8, 74).put("Camel", 18, -14.2, 66, scale=.92).put("Rocks", 8, 11).put("Tumbleweed", 17, 7, vary=2).put("Tumbleweed", 26, -7.4, vary=2)

    s = out["Flats"] = wild(section(9, "Cracked"), 1)
    s.put("Pillar", 23, 16, scale=1.3).put("Mesa", 10, -34).put("Bones", 13, -9.5, 15).put("Bones", 22, 9, -50)
    return out


ENDLESS = ["Cacti", "Dunes", "Station", "Mesa", "Oasis", "Flats", "Pueblo", "Arch", "Ruins", "Cacti"]
WEATHERS = {
    "DesertNoon": dict(name="High noon", sky_top=(.02, .24, .62), horizon=(.61, .61, .55), clouds=(1, 1, 1), sun=(1, .93, .76), sun_intensity=3.3, sun_direction=(-56, -45), ambient=(1, .95, .90), ambient_intensity=.60),
    "DesertMorning": dict(name="Rose morning", sky_top=(.08, .24, .56), horizon=(.80, .41, .25), disc=(1.3, .90, .62), disc_size=.44, clouds=(1, .86, .78), sun=(1, .80, .58), sun_intensity=2.9, sun_direction=(-28, -65),
                          ambient=(.92, .88, 1), ambient_intensity=.54),
    "Sandstorm": dict(name="Sand in the wind", sky_top=(.52, .32, .16), horizon=(.69, .40, .16), clouds=(.86, .64, .44), sun=(1, .84, .60), sun_intensity=1.9, sun_direction=(-48, -50), ambient=(1, .86, .70), ambient_intensity=.72,
                      dust_brightness=.75, particles="Sand", particle_amount=1),
    "DesertSunset": dict(name="Red mesas", sky_top=(.13, .07, .32), horizon=(.80, .22, .06), disc=(1.9, .62, .24), disc_size=.70, clouds=(1.0, .42, .34), sun=(1, .48, .22), sun_intensity=3.1, sun_direction=(-19, -140),
                         ambient=(.80, .62, 1), ambient_intensity=.50, night=.5, lift=.12, dust_brightness=.80),
    "DesertNight": dict(name="Caravan night", sky_top=(.003, .008, .045), horizon=(.055, .065, .17), disc=(.98, .98, 1.0), disc_size=.50, stars=1.4, clouds=(.06, .07, .14), sun=(.54, .68, 1), sun_intensity=.62, sun_direction=(-48, -140),
                        ambient=(.42, .52, 1), ambient_intensity=.24, night=1, lift=.42, dust_brightness=.36),
}
ENDLESS_WEATHERS = ["DesertNoon", "DesertSunset", "Sandstorm", "DesertNight", "DesertMorning"]
LEVELS = [
    dict(id="Desert1", name="Dry Season", hint="Bottles are rare out here. Take every one.", seed=261, length_metres=2600, start_difficulty=.27, end_difficulty=.78, weather="DesertMorning",
         sections=[(.18, "Mixed", None), (.42, "Weave", None), (.54, "Breather", None), (.80, "Slalom", "Pothole"), (1, "Mixed", None)], seconds_between_power_ups=25, seconds_between_toolboxes=60,
         missions=[mission("Water", .30), mission("Stars", 105)], roadside=way(2600, "Station Cacti", "Cacti Cacti Dunes Cacti|Flats Mesa Flats Dunes Mesa|Cacti Ruins Cacti Flats", "Oasis Station")),
    dict(id="Desert2", name="Fallen Columns", hint="The old temple did not stay beside the road.", seed=272, length_metres=2750, start_difficulty=.33, end_difficulty=.82, weather="DesertNoon",
         sections=[(.16, "Mixed", None), (.40, "Crossing", "Pipes"), (.54, "Slalom", None), (.62, "Breather", None), (.86, "Crossing", "Pipes"), (1, "Weave", None)], seconds_between_power_ups=24, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Machine", machine="Mammoth")], roadside=way(2750, "Ruins Ruins", "Ruins Flats Ruins Arch|Dunes Mesa Pueblo Dunes Flats|Ruins Arch Ruins Ruins Mesa", "Pueblo Ruins")),
    dict(id="Desert3", name="Sand in the Wind", hint="Pale streaks are only wind. Grey clouds mean the drill is dry.", seed=283, length_metres=2950, start_difficulty=.39, end_difficulty=.89, weather="Sandstorm",
         sections=[(.16, "Weave", "Barrier"), (.36, "Corridor", None), (.50, "Weave", "Van"), (.58, "Breather", None), (.80, "Slalom", "Barrier"), (1, "Mixed", None)], seconds_between_power_ups=23, seconds_between_toolboxes=60,
         missions=[mission("Health", .75), mission("Stars", 120)], roadside=way(2950, "Dunes Station", "Dunes Dunes Flats Dunes|Cacti Dunes Station Dunes Flats|Dunes Arch Dunes Dunes", "Station Oasis")),
    dict(id="Desert4", name="Red Mesas", hint="Fast road, long shadows.", seed=294, length_metres=3150, start_difficulty=.45, end_difficulty=.96, weather="DesertSunset",
         sections=[(.14, "Slalom", None), (.34, "Crossing", None), (.48, "Slalom", "Van"), (.56, "Breather", None), (.76, "Corridor", "Van"), (1, "Weave", None)], seconds_between_power_ups=23, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Machine", machine="Jackrabbit")], roadside=way(3150, "Mesa Arch", "Mesa Mesa Arch Flats Mesa|Pueblo Cacti Pueblo Pueblo Flats|Arch Mesa Arch Mesa Cacti", "Arch Pueblo")),
    dict(id="Desert5", name="Caravan Night", hint="The caravan rests at the oasis. You do not.", seed=305, length_metres=3400, start_difficulty=.52, end_difficulty=1, weather="DesertNight",
         sections=[(.12, "Mixed", None), (.28, "Weave", "Van"), (.44, "Crossing", "Pipes"), (.52, "Breather", None), (.68, "Corridor", "Barrier"), (.84, "Slalom", None), (1, "Crossing", None)],
         seconds_between_power_ups=22, seconds_between_toolboxes=60, missions=[mission("NoHits"), mission("Stars", 155)], roadside=way(3400, "Oasis Pueblo", "Oasis Dunes Oasis Cacti|Pueblo Station Pueblo Flats Pueblo|Ruins Ruins Dunes Mesa Ruins|Dunes Oasis Dunes Arch", "Oasis Oasis")),
]
