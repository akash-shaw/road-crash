"""Snow: sections, light and levels 6 to 10. The models are in Scripts/blender/snow.py."""
from . import HIGH, MEDIUM, Section, mission, way

ID, NAME, PREFIX, FOLDER = "Snow", "Snow", "SM_Snow", "/Game/Environments/Snow"
GROUNDS = ["Field", "Ski", "Yard"]
SWAYING = ()
SCENERY = ["Pine", "Pine_Small", "Birch", "Bush", "Rocks", "Mound", "Pole", "Fence", "Snowman", "Pond", "Logs", "Sled", "Sign", "Lamp", "Deer", "Igloo", "Cabin", "Lodge", "Chapel", "Lift"]
GROUND_LOOK = {"DetailTiling": .16, "DetailStrength": .16, "PatchTiling": .037, "PatchStrength": .22, "Specular": .22, "Roughness": .62}
OBSTACLES = {"Van": ("Van", 28), "Pipes": ("Pipes", 32), "Barrier": ("Barrier", 31)}       # item: (mesh after _Obs_, row of the palette)
DUST, PUFF = (.60, .40, .25), (.31, .31, .35)


def section(seed, ground="Field"):
    s = Section(seed, ground)
    return s.both("Pole", 5.05, 7.5, 22.5)


def sections():
    out = {}
    s = out["Slope"] = section(1)
    s.scatter("Pine", 4, 10.5, 15, 1).scatter("Pine", 3, 11.5, 16, -1).scatter("Pine", 6, 18, 38, None, 1, 1.4).scatter("Pine_Small", 4, 8.2, 10, None, .8, 1.2)
    s.put("Mound", 8, 7.2, 0, vary=.4).put("Rocks", 20, -9, vary=.6).scatter("Bush", 3, 7.6, 9.5, preset=MEDIUM)

    s = out["Cabins"] = section(2, "Yard")
    s.put("Cabin", 18, 14.5).put("Cabin", 21, -17).put("Logs", 11.5, 11.5, 90).put("Snowman", 10.5, -11.2, 15).put("Sled", 13, -10.2, 40).put("Lamp", 9.6, 7.6, 180).put("Lamp", 20.5, -7.6)
    s.row("Fence", 8.2, 21, 30).row("Fence", -8.2, 0, 9).put("Pine", 27, 20).put("Pine", 4, -17).put("Pine", 28, -11).put("Pine_Small", 4, 11).scatter("Pine", 3, 27, 40)

    s = out["Pond"] = section(3)
    s.put("Pond", 15, 14.5).put("Birch", 7, 10.5, vary=.4).put("Birch", 24.5, 11, vary=.4).put("Bush", 9.5, 9.4).put("Snowman", 21, 9.6, 25)
    s.scatter("Pine", 4, 10.5, 16, -1).put("Rocks", 9, -8.6, vary=.5).put("Deer", 20, -9.8, 35).scatter("Pine", 4, 24, 40).scatter("Pine_Small", 3, 8.2, 10, -1)

    s = out["Forest"] = section(4)
    s.scatter("Pine", 5, 9.6, 13, 1, .85, 1.2).scatter("Pine", 5, 9.6, 13, -1, .85, 1.2).scatter("Pine", 7, 16, 34, None, 1.1, 1.5).scatter("Pine_Small", 5, 7.8, 9.2)
    s.put("Deer", 14, 9.4, -30, vary=.6).put("Logs", 22, -8.9, 10)

    s = out["Meadow"] = section(5, "Ski")
    s.row("Fence", 7.6).put("Birch", 6, -10, vary=.6).put("Birch", 13, -12.5, vary=.6).put("Birch", 24, -10.5, vary=.6).put("Deer", 17, -13, 60).put("Deer", 20.5, -11.4, -20)
    s.put("Igloo", 20, 14).put("Pine_Small", 10, 12).put("Pine", 27, 21).scatter("Pine", 4, 26, 40).put("Mound", 28, -7.2).put("Bush", 9, -8.4)

    s = out["Lift"] = section(6, "Ski")
    s.put("Lift", 0, 13.5).scatter("Pine", 4, 10, 15, -1).put("Sign", 24, -6.4).put("Mound", 12, 7.3).put("Pine", 14, 21).put("Pine", 23, 20).scatter("Pine", 4, 24, 40).put("Rocks", 27, 8.8).put("Pine_Small", 8, 9)

    s = out["Lodge"] = section(7, "Yard")
    s.put("Lift", 0, 13.5).put("Lodge", 21, -18).put("Lamp", 9.6, -7.6).put("Lamp", 20.4, 7.6, 180).put("Sled", 11, -10.5, 60).put("Snowman", 9.5, -12.6, 20).put("Logs", 26, -9.8, 0)
    s.put("Cabin", 23, 22).row("Fence", 8.2, 0, 9).put("Pine", 27, 10.5).put("Pine", 5, -13).put("Pine_Small", 28, -9)

    s = out["Chapel"] = section(8, "Yard")
    s.put("Chapel", 20, 17.5).put("Pine", 9, 14).put("Pine", 27.5, 11).put("Cabin", 20, -15).put("Lamp", 9.6, 7.6, 180).put("Lamp", 20.5, -7.6).row("Fence", -8.2, 0, 9).row("Fence", 8.2, 21, 30)
    s.put("Snowman", 10, -10.4, -10).put("Birch", 27, -10.5).put("Birch", 5, 10.5).scatter("Pine", 4, 26, 40)

    s = out["Drifts"] = section(9)
    s.put("Mound", 6, 7, vary=.4).put("Mound", 15, -7.1, vary=.4).put("Mound", 24, 7.2, vary=.4).put("Rocks", 11, 10).put("Rocks", 25, -10).put("Sign", 26, -6.4)
    s.put("Birch", 18, 11).put("Bush", 9, -9).put("Bush", 20, -8.6).scatter("Pine", 6, 14, 36).scatter("Pine_Small", 4, 8.8, 12)
    return out


ENDLESS = ["Slope", "Cabins", "Forest", "Pond", "Lift", "Lodge", "Meadow", "Drifts", "Chapel", "Forest"]
MATERIALS = {}
WEATHERS = {
    "SnowMorning": dict(name="Crisp morning", sky_top=(.045, .24, .66), horizon=(.36, .57, .75), clouds=(1, 1, 1), sun=(1, .92, .80), sun_intensity=2.45, sun_direction=(-34, -58),
                        ambient=(.86, .94, 1), ambient_intensity=.60),
    "Snowfall": dict(name="Snowfall", sky_top=(.24, .34, .48), horizon=(.39, .51, .61), clouds=(.72, .78, .86), sun=(.94, .97, 1), sun_intensity=1.45, sun_direction=(-60, -40),
                     ambient=(.86, .94, 1), ambient_intensity=.80, lift=.06, dust_brightness=.9, particles="Snow", particle_amount=1),
    "SnowDawn": dict(name="Pale dawn", sky_top=(.16, .26, .52), horizon=(.77, .46, .32), disc=(1.1, .72, .42), disc_size=.42, clouds=(1, .80, .76), sun=(1, .74, .56), sun_intensity=2.3, sun_direction=(-22, -118),
                     ambient=(.78, .84, 1), ambient_intensity=.62, night=.15, lift=.06, dust_brightness=.92),
    "AlpenGlow": dict(name="Alpenglow", sky_top=(.10, .09, .36), horizon=(.70, .24, .27), disc=(1.3, .70, .56), disc_size=.40, clouds=(.95, .48, .55), sun=(1, .52, .42), sun_intensity=2.7, sun_direction=(-20, -128),
                      ambient=(.70, .64, 1), ambient_intensity=.55, night=.45, lift=.12, dust_brightness=.82),
    "SnowNight": dict(name="Snowy night", sky_top=(.003, .012, .040), horizon=(.030, .085, .150), disc=(.80, .95, 1.1), disc_size=.34, stars=1, clouds=(.05, .085, .15), sun=(.46, .66, 1), sun_intensity=.52,
                      sun_direction=(-50, -140), ambient=(.36, .54, 1), ambient_intensity=.24, night=1, lift=.46, dust_brightness=.34, particles="Snow", particle_amount=.7),
}
ENDLESS_WEATHERS = ["SnowMorning", "Snowfall", "AlpenGlow", "SnowNight", "SnowDawn"]
LEVELS = [
    dict(id="Snow1", name="First Tracks", hint="Fresh snow, clear air, and a road the plough has just left.", seed=61, length_metres=1900, start_difficulty=.15, end_difficulty=.60, weather="SnowMorning",
         sections=[(.22, "Mixed", None), (.45, "Weave", "Barrier"), (.60, "Breather", None), (.82, "Slalom", None), (1, "Mixed", None)], seconds_between_power_ups=25, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Water", .35)], roadside=way(1900, "Cabins Slope", "Slope Meadow Slope Drifts|Pond Forest Slope Cabins Meadow|Drifts Meadow Slope Forest", "Cabins Lodge")),
    dict(id="Snow2", name="Snowplough Pass", hint="The ploughs are parked. Steer between them.", seed=72, length_metres=2050, start_difficulty=.22, end_difficulty=.68, weather="Snowfall",
         sections=[(.18, "Mixed", None), (.42, "Corridor", "Van"), (.55, "Breather", None), (.78, "Weave", "Van"), (1, "Mixed", "Van")], seconds_between_power_ups=24, seconds_between_toolboxes=60,
         missions=[mission("Stars", 80), mission("Machine", machine="Mammoth")], roadside=way(2050, "Drifts Drifts", "Drifts Forest Drifts Slope|Forest Cabins Forest Drifts Forest|Drifts Pond Drifts Slope Drifts", "Lodge Cabins")),
    dict(id="Snow3", name="Timber Run", hint="Fallen timber closes two lanes at once.", seed=83, length_metres=2250, start_difficulty=.28, end_difficulty=.76, weather="SnowDawn",
         sections=[(.20, "Mixed", None), (.40, "Crossing", "Pipes"), (.52, "Breather", None), (.74, "Slalom", "Pipes"), (.90, "Crossing", None), (1, "Mixed", None)], seconds_between_power_ups=24, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Health", .75)], roadside=way(2250, "Forest Cabins", "Forest Forest Slope Forest|Forest Meadow Forest Pond Forest|Forest Forest Cabins Forest Slope", "Chapel Forest")),
    dict(id="Snow4", name="Alpenglow", hint="Swing down past the ski lift before dark.", seed=94, length_metres=2450, start_difficulty=.36, end_difficulty=.88, weather="AlpenGlow",
         sections=[(.18, "Weave", None), (.38, "Slalom", "Barrier"), (.50, "Mixed", None), (.72, "Weave", "Pothole"), (.86, "Crossing", None), (1, "Slalom", None)], seconds_between_power_ups=23, seconds_between_toolboxes=60,
         missions=[mission("Stars", 105), mission("Machine", machine="Jackrabbit")], roadside=way(2450, "Lodge Lift", "Lift Slope Lift Lift Meadow|Lodge Slope Drifts Slope Pond|Lift Lift Lodge Lift Slope", "Lodge Chapel")),
    dict(id="Snow5", name="Midnight Snow", hint="Only your lamps, the moon and falling snow.", seed=105, length_metres=2650, start_difficulty=.44, end_difficulty=1, weather="SnowNight",
         sections=[(.15, "Mixed", None), (.32, "Corridor", "Barrier"), (.46, "Weave", None), (.55, "Breather", None), (.72, "Crossing", "Pipes"), (.88, "Slalom", "Van"), (1, "Corridor", None)],
         seconds_between_power_ups=22, seconds_between_toolboxes=60, missions=[mission("NoHits"), mission("Stars", 120)],
         roadside=way(2650, "Cabins Chapel", "Cabins Forest Cabins Slope|Forest Forest Pond Forest Drifts|Lift Lodge Lift Slope|Cabins Chapel Cabins Forest", "Chapel Lodge")),
]
