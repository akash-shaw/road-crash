"""Modern City: sections, light and levels 21 to 25. The models are in Scripts/blender/city.py."""
from . import HIGH, MEDIUM, Section, mission, way

ID, NAME, PREFIX, FOLDER = "ModernCity", "Modern City", "SM_City", "/Game/Environments/ModernCity"
GROUNDS = ["Walk", "Bay", "Park"]
SWAYING = ("Tree",)
SCENERY = ["Brick", "Corner", "Office", "Tower", "Flats", "Cafe", "Cinema", "Site", "Lamp", "Signal", "Tree", "Planter", "Bench", "Hydrant", "Kiosk", "BusStop", "Billboard", "Car", "Taxi", "Wagon", "Scooters"]
PLAIN = ("Brick", "Corner", "Office", "Tower", "Flats", "Cafe", "Cinema")          # their triangles are windows: fewer would tear holes
GROUND_LOOK = {"DetailTiling": .40, "DetailStrength": .22, "PatchTiling": .045, "PatchStrength": .22, "Specular": .22, "Roughness": .74}
OBSTACLES = {"Van": ("Van", 43), "Pipes": ("Pipes", 46), "Barrier": ("Barrier", 47)}
DUST, PUFF = (.52, .45, .42), (.27, .25, .245)
MATERIALS = {}


def section(seed, ground="Walk"):
    """Street lights on both sides."""
    s = Section(seed, ground)
    return s.put("Lamp", 1.0, 5.1, 180).put("Lamp", 16.0, -5.1)


def sections():
    out = {}
    s = out["Shops"] = section(1, "Bay")
    s.put("Brick", 7.5, 13.6).put("Flats", 21.5, 13.6).put("Cafe", 6.5, -12.9).put("Corner", 21, -13.6)
    s.put("Car", 6.1, 6.05).put("Wagon", 18, 6.05).put("Taxi", 23.8, 6.05).put("Taxi", 6.2, -6.05).put("Car", 24, -6.05).put("Tree", 13.8, 7.9).put("Tree", 13.6, -7.9).put("Hydrant", 29.2, 5.4).put("Kiosk", 28.4, -8.0)

    s = out["Towers"] = section(2)
    s.put("Office", 8, 13.8).put("Tower", 22.5, 13.4).put("Tower", 7.5, -13.4).put("Office", 21.5, -13.8)
    s.row("Tree", 6.2, 3, 30, 7.5).row("Tree", -6.2, 0, 30, 7.5).put("Bench", 7.2, 7.6).put("Planter", 14.8, 8.2).put("Planter", 29, -8.2).put("Bench", 22.5, -7.6)

    s = out["Crossing"] = section(3)
    s.put("Signal", 17.6, 5.0).put("Signal", 10.4, -5.0, 180).put("Corner", 6.0, 13.6).put("Cinema", 24, 14.2).put("Flats", 6, -13.6).put("Brick", 23.5, -13.6)
    s.put("Kiosk", 4, -7.4).put("Bench", 21, 7.2).put("Hydrant", 21.4, -5.4).put("Tree", 26, 6.4).put("Tree", 3, 6.4).put("Tree", 26, -6.4).put("Scooters", 8.4, 7.4, 90)

    s = out["Park"] = section(4, "Park")
    s.scatter("Tree", 4, 10, 13, 1, 1.0, 1.4, start=1, end=12).scatter("Tree", 3, 10, 13, 1, 1.0, 1.4, start=18, end=29).scatter("Tree", 4, 10, 13, -1, 1.0, 1.4, start=1, end=12).scatter("Tree", 3, 10, 13, -1, 1.0, 1.4, start=18, end=29)
    s.scatter("Tree", 6, 15, 20.5, None, 1.1, 1.5).put("Bench", 7, 7.6).put("Bench", 23, -7.6).put("Planter", 13.2, 7.4, 90).put("Planter", 16.9, -7.4, 90)
    s.put("Office", 7, 29).put("Flats", 23, 29).put("Tower", 8, -29).put("Brick", 23, -29)

    s = out["Works"] = section(5)
    s.put("Site", 9.5, 14.4).put("Flats", 23.5, 13.6).put("Billboard", 6, -9.8).put("Brick", 22, -13.6).put("Wagon", 13.4, -9.4, 90).put("Planter", 23, 7.8).put("Tree", 28.6, 6.3).put("Tree", 12.5, -6.6).put("Hydrant", 18.6, 5.4).put("Corner", 6, -24)

    s = out["Avenue"] = section(6, "Bay")
    s.put("Flats", 7.5, 13.6).put("Office", 21.8, 13.8).put("Brick", 7.5, -13.6).put("Tower", 21.5, -13.4)
    for x, kind in ((6, "Wagon"), (12, "Taxi"), (24, "Car")):
        s.put(kind, x, 6.05)
    for x, kind in ((6, "Car"), (18, "Wagon"), (24, "Taxi")):
        s.put(kind, x, -6.05)
    s.put("BusStop", 29, 8.0, 90).put("Tree", 14.8, 8.0).put("Tree", 14.8, -8.0).put("Scooters", 18, 6.0, 90)

    s = out["Cinema"] = section(7)
    s.put("Cinema", 8.5, -14.2).put("Cafe", 21.5, -12.9).put("Corner", 7, 13.6).put("Cafe", 20.5, 12.9).put("BusStop", 14.4, 6.9, 90).put("Scooters", 26.5, 7.0, 80).put("Tree", 28.6, -6.4).put("Tree", 26, 6.2).put("Bench", 16.8, -7.4)
    s.put("Tower", 8, 25).put("Office", 22, 26).put("Flats", 22, -25).put("Planter", 3, -7.6).put("Kiosk", 2.6, 7.6)

    s = out["Square"] = section(8, "Park")
    s.put("Billboard", 25, 12.5).put("Corner", 8, 27).put("Cinema", 23, 28).put("Office", 8, -28).put("Tower", 23, -28)
    s.row("Tree", 9.6, 0, 14, 4.6).row("Tree", -9.6, 0, 30, 5).put("Kiosk", 15, 8.4).put("Bench", 21, 7.4).put("Bench", 9, -7.4).put("Planter", 6, 7.4).put("Planter", 24, -7.4).put("Scooters", 15, -7.6, 90)
    return out


ENDLESS = ["Shops", "Towers", "Crossing", "Park", "Avenue", "Works", "Cinema", "Towers", "Square", "Avenue"]
WEATHERS = {
    "CityMorning": dict(name="Rush hour", sky_top=(.06, .28, .62), horizon=(.74, .61, .43), disc=(1.2, 1.0, .74), disc_size=.36, clouds=(1, .97, .92), sun=(1, .88, .70), sun_intensity=2.8, sun_direction=(-36, -62),
                        ambient=(.90, .95, 1), ambient_intensity=.62),
    "CityNoon": dict(name="Clear blocks", sky_top=(.02, .22, .66), horizon=(.26, .53, .74), clouds=(1, 1, 1), sun=(1, .96, .88), sun_intensity=2.9, sun_direction=(-54, -40), ambient=(.90, .96, 1), ambient_intensity=.68),
    "CityRain": dict(name="Wet streets", sky_top=(.10, .15, .24), horizon=(.28, .38, .50), clouds=(.38, .43, .52), sun=(.84, .92, 1), sun_intensity=1.25, sun_direction=(-60, -45), ambient=(.80, .90, 1), ambient_intensity=.82, night=.5, lift=.10,
                     dust_brightness=.7, rain=1),
    "CityDusk": dict(name="Violet hour", sky_top=(.07, .06, .32), horizon=(.68, .22, .30), disc=(1.5, .66, .46), disc_size=.46, clouds=(.82, .42, .56), sun=(1, .56, .44), sun_intensity=2.3, sun_direction=(-22, -128),
                     ambient=(.72, .66, 1), ambient_intensity=.58, night=.8, lift=.18, dust_brightness=.80),
    "CityNight": dict(name="City lights", sky_top=(.006, .010, .040), horizon=(.10, .10, .22), disc=(.90, .98, 1.1), disc_size=.28, stars=.35, clouds=(.09, .10, .18), sun=(.54, .66, 1), sun_intensity=.50,
                      sun_direction=(-52, -140), ambient=(.46, .54, 1), ambient_intensity=.27, night=1, lift=.42, dust_brightness=.40),
}
ENDLESS_WEATHERS = ["CityNoon", "CityDusk", "CityRain", "CityNight", "CityMorning"]
LEVELS = [
    dict(id="City1", name="Rush Hour", hint="New town, new rules: barriers at every corner.", seed=216, length_metres=2400, start_difficulty=.24, end_difficulty=.73, weather="CityMorning",
         sections=[(.18, "Mixed", None), (.42, "Slalom", "Barrier"), (.54, "Breather", None), (.80, "Corridor", "Barrier"), (1, "Mixed", None)], seconds_between_power_ups=25, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Stars", 95)], roadside=way(2400, "Shops Shops", "Shops Avenue Shops Crossing|Park Avenue Park Shops Crossing|Towers Avenue Towers Cinema", "Square Towers")),
    dict(id="City2", name="Delivery Lane", hint="Trucks unload wherever they stop.", seed=227, length_metres=2550, start_difficulty=.30, end_difficulty=.78, weather="CityNoon",
         sections=[(.16, "Mixed", None), (.40, "Weave", "Van"), (.52, "Slalom", None), (.62, "Breather", None), (.86, "Corridor", "Van"), (1, "Slalom", "Van")], seconds_between_power_ups=24, seconds_between_toolboxes=60,
         missions=[mission("Health", .75), mission("Machine", machine="Jackrabbit")], roadside=way(2550, "Avenue Towers", "Avenue Avenue Crossing Avenue Towers|Shops Square Shops Crossing|Towers Avenue Towers Towers", "Towers Park")),
    dict(id="City3", name="Road Works", hint="The city works took two lanes. Take the third.", seed=238, length_metres=2750, start_difficulty=.36, end_difficulty=.86, weather="CityRain",
         sections=[(.16, "Weave", None), (.38, "Crossing", "Pipes"), (.54, "Slalom", "Pothole"), (.62, "Breather", None), (.84, "Crossing", "Pipes"), (1, "Mixed", "Pothole")], seconds_between_power_ups=23, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Water", .30)], roadside=way(2750, "Works Works", "Works Shops Works Crossing|Shops Park Shops Avenue Works|Works Works Crossing Works Towers", "Cinema Works")),
    dict(id="City4", name="Violet Hour", hint="The lights come on, and nobody slows down.", seed=249, length_metres=2950, start_difficulty=.43, end_difficulty=.94, weather="CityDusk",
         sections=[(.16, "Slalom", None), (.36, "Weave", "Barrier"), (.50, "Corridor", None), (.58, "Breather", None), (.80, "Slalom", "Van"), (1, "Crossing", None)], seconds_between_power_ups=23, seconds_between_toolboxes=60,
         missions=[mission("Stars", 128), mission("Machine", machine="Mammoth")], roadside=way(2950, "Cinema Square", "Cinema Crossing Shops Cinema|Park Avenue Park Square Park|Towers Cinema Avenue Crossing", "Square Cinema")),
    dict(id="City5", name="City Lights", hint="Straight through the middle at midnight.", seed=250, length_metres=3200, start_difficulty=.50, end_difficulty=1, weather="CityNight",
         sections=[(.12, "Mixed", None), (.30, "Corridor", "Van"), (.44, "Crossing", None), (.52, "Breather", None), (.70, "Weave", "Barrier"), (.86, "Slalom", None), (1, "Corridor", "Barrier")],
         seconds_between_power_ups=22, seconds_between_toolboxes=60, missions=[mission("NoHits"), mission("Stars", 145)], roadside=way(3200, "Towers Crossing", "Towers Towers Crossing Towers Avenue|Cinema Shops Cinema Crossing Cinema|Park Square Park Works|Towers Avenue Towers Crossing", "Square Towers")),
]
