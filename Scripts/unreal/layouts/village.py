"""Village: sections, light and levels 16 to 20. The models are in Scripts/blender/village.py."""
from . import HIGH, MEDIUM, Section, mission, way

ID, NAME, PREFIX, FOLDER = "Village", "Village", "SM_Village", "/Game/Environments/Village"
GROUNDS = ["Lane", "Yard", "Paddy"]
SWAYING = ("Tree", "Palmyra", "Banana", "Flowers", "Crop")
SCENERY = ["Banyan", "Tree", "Palmyra", "Banana", "Flowers", "Crop", "Pots", "Wall", "Fence", "Lamp", "Pump", "Well", "Cart", "Haystack", "Bed", "Laundry", "Milestone", "Bullock", "Buffalo", "Goats", "Hens",
           "House", "Hut", "Pukka", "Shop", "Stall", "Tank", "WaterTower"]
PLAIN = ("Wall", "Fence", "Crop", "Laundry", "Milestone")
GROUND_LOOK = {"DetailTiling": .22, "DetailStrength": .55, "PatchTiling": .035, "PatchStrength": .55, "Specular": .12, "Roughness": .90}
OBSTACLES = {"Van": ("Van", 38), "Pipes": ("Pipes", 41), "Barrier": ("Barrier", 42)}
DUST, PUFF = (.66, .40, .22), (.50, .33, .19)
MATERIALS = {}


def section(seed, ground="Lane"):
    return Section(seed, ground)


def far(s, trees=4, palms=3):
    return s.scatter("Tree", trees, 24, 42, None, .9, 1.4).scatter("Palmyra", palms, 22, 40, None, .9, 1.2)


def sections():
    out = {}
    s = out["Street"] = far(section(1, "Yard"), 2, 2)
    s.put("House", 20.5, 14.0).put("Pukka", 21, -14.2).put("Wall", 28.4, 7.4).row("Wall", 7.4, 0, 9).row("Wall", -7.6, 0, 9).put("Lamp", 11, 6.0, 180).put("Flowers", 26, -9.4).put("Bed", 11.5, -10.5, 20)
    s.put("Pots", 12, 9.0, 10).put("Hens", 14, 8.0, vary=.6).put("Banana", 5, 11.5).put("Tree", 5, -12.5).put("Banana", 28.5, -10.5).put("Goats", 13.5, -8.4, -30)

    s = out["Bazaar"] = far(section(2, "Yard"), 2, 2)
    s.put("Shop", 11, 10.6).put("Stall", 20, 9.6).put("Shop", 21.5, -11).put("Stall", 9, -9.8).put("Lamp", 15.5, -6.0).put("Pots", 25, 8.6).put("Cart", 27.5, 11, 65).put("Bullock", 14.6, -8.8, 40).put("House", 26, 22).put("Pukka", 8, -22)
    s.put("Tree", 28, -10.5).put("Tree", 3, 11).put("Milestone", 3.5, -5.7)

    s = out["Banyan"] = far(section(3, "Yard"), 3, 3)
    s.put("Banyan", 16, 13.0).put("Bed", 8.5, 9.6, -30).put("Goats", 23.5, 9.4, 40).put("Hut", 19, -12.8).put("Hut", 27, -17).put("Pots", 14, -9.0).put("Haystack", 9, -13.5).row("Fence", -8.0, 0, 9).row("Fence", -8.0, 21, 30).put("Hens", 12.5, -8.2, vary=.6)

    s = out["Paddies"] = section(4, "Paddy")
    s.put("Buffalo", 8, 12.6, 30).put("Buffalo", 22, -14.4, -60).put("Palmyra", 14.9, 9.5).put("Palmyra", 14.9, -9.7).put("Palmyra", 29.6, 10.5).put("Hut", 9, 30).put("Palmyra", 15, 24.6).put("Palmyra", 15, -24.6).scatter("Tree", 4, 27, 40).scatter("Flowers", 4, 6.6, 7.8, preset=MEDIUM)

    s = out["Well"] = far(section(5, "Yard"), 3, 2)
    s.put("Well", 18, 9.8).put("Pump", 11.5, -9.2, 20).put("Hut", 22, -14).put("Laundry", 10.5, 11.5, 8).put("House", 26.5, 19).put("Banana", 28, 9).put("Banana", 6, -11.5).put("Tree", 4, 12).put("Bullock", 24.5, 8.6, -25).row("Fence", -8.0, 0, 9).put("Flowers", 29, -8.8)

    s = out["Fields"] = far(section(6), 5, 2)
    for x in (3, 6, 9, 12):
        s.put("Crop", x, 10.5).put("Crop", x, 13.6)
    s.put("Cart", 21, 9.6, -20).put("Bullock", 25, 10.6, 10).put("Haystack", 26.5, 15).put("Haystack", 9, -13).put("Haystack", 14, -15.5, scale=.85).put("Milestone", 18, 5.7).row("Fence", -8.0, 18, 30).put("Tree", 24, -13).put("Goats", 17.5, -9.5, 60)

    s = out["Tank"] = far(section(7), 3, 3)
    s.put("Tank", 16, 14.0).put("Palmyra", 9.5, 11).put("Palmyra", 23, 11.5).put("Tree", 27.5, 13).put("Buffalo", 25, 8.6, 50).put("Hut", 20, -13.5).put("Laundry", 11, -11.5, -8).put("Pots", 16.5, -9.2).put("Banana", 27, -10).row("Wall", -7.6, 0, 9)

    s = out["Tower"] = far(section(8, "Yard"), 2, 3)
    s.put("WaterTower", 21, -15.5).put("Pukka", 21, 14.5).put("Wall", 28.4, -7.6).row("Wall", 7.4, 0, 9).put("Stall", 12.5, -9.6).put("Lamp", 10.6, 6.0, 180).put("Flowers", 27, 8.8).put("Banana", 5, 11).put("Tree", 5, -12).put("Cart", 27, -10.4, 30).put("Hens", 13, 8.6)

    s = out["Grove"] = section(9)
    s.scatter("Tree", 3, 9.5, 13, 1).scatter("Tree", 3, 9.5, 13, -1).scatter("Tree", 5, 17, 36, None, 1, 1.5).scatter("Palmyra", 4, 11, 26).scatter("Banana", 4, 7.8, 9.6).scatter("Flowers", 4, 6.8, 8.6, preset=MEDIUM).put("Goats", 16, -8.4, 20).put("Haystack", 25, 17)
    return out


ENDLESS = ["Street", "Fields", "Banyan", "Paddies", "Bazaar", "Grove", "Well", "Tank", "Tower", "Paddies"]
WEATHERS = {
    "VillageMorning": dict(name="Golden fields", sky_top=(.05, .28, .68), horizon=(.78, .56, .21), disc=(1.3, .98, .60), disc_size=.4, clouds=(1, .95, .86), sun=(1, .86, .62), sun_intensity=2.9, sun_direction=(-30, -60),
                           ambient=(.94, .95, 1), ambient_intensity=.58),
    "VillageNoon": dict(name="Bright noon", sky_top=(.02, .24, .70), horizon=(.31, .58, .72), clouds=(1, 1, 1), sun=(1, .95, .82), sun_intensity=3.1, sun_direction=(-52, -38), ambient=(.92, .97, 1), ambient_intensity=.62),
    "Monsoon": dict(name="Monsoon", sky_top=(.10, .18, .28), horizon=(.27, .44, .46), clouds=(.36, .43, .48), sun=(.82, .95, 1), sun_intensity=1.35, sun_direction=(-62, -45), ambient=(.78, .94, 1), ambient_intensity=.80, night=.25, lift=.08,
                    dust_brightness=.7, rain=1),
    "VillageDusk": dict(name="Cow-dust hour", sky_top=(.16, .12, .34), horizon=(.80, .34, .08), disc=(1.7, .66, .22), disc_size=.56, clouds=(1.0, .56, .36), sun=(1, .56, .26), sun_intensity=2.9, sun_direction=(-20, -132),
                        ambient=(.84, .70, .92), ambient_intensity=.52, night=.6, lift=.12, dust_brightness=.84),
    "VillageNight": dict(name="Festival night", sky_top=(.010, .010, .050), horizon=(.10, .060, .16), disc=(1.1, .98, .80), disc_size=.36, stars=1, clouds=(.09, .08, .16), sun=(.62, .66, 1), sun_intensity=.52, sun_direction=(-50, -140),
                         ambient=(.52, .50, 1), ambient_intensity=.25, night=1, lift=.44, dust_brightness=.36),
}
ENDLESS_WEATHERS = ["VillageNoon", "VillageDusk", "Monsoon", "VillageNight", "VillageMorning"]
LEVELS = [
    dict(id="Village1", name="Red Earth", hint="The asphalt ends here. The lanes are the same.", seed=161, length_metres=2200, start_difficulty=.21, end_difficulty=.68, weather="VillageMorning",
         sections=[(.20, "Mixed", None), (.44, "Weave", None), (.56, "Breather", None), (.80, "Slalom", "Barrier"), (1, "Mixed", None)], seconds_between_power_ups=25, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Water", .35)], roadside=way(2200, "Street Banyan", "Fields Fields Grove Fields|Paddies Well Paddies Banyan Fields|Grove Fields Tower Fields", "Well Street")),
    dict(id="Village2", name="Market Morning", hint="Hay trailers line up on their way to the market.", seed=172, length_metres=2350, start_difficulty=.27, end_difficulty=.74, weather="VillageNoon",
         sections=[(.16, "Mixed", None), (.38, "Corridor", "Van"), (.58, "Crossing", None), (.68, "Breather", None), (.88, "Weave", "Van"), (1, "Mixed", "Van")], seconds_between_power_ups=24, seconds_between_toolboxes=60,
         missions=[mission("Stars", 95), mission("Machine", machine="Mammoth")], roadside=way(2350, "Bazaar Bazaar", "Street Bazaar Street Well|Fields Banyan Street Grove Fields|Bazaar Street Bazaar Tower Bazaar", "Tank Bazaar")),
    dict(id="Village3", name="Monsoon Lane", hint="Rain on the paddies. Potholes hide between the puddles.", seed=183, length_metres=2550, start_difficulty=.33, end_difficulty=.83, weather="Monsoon",
         sections=[(.18, "Slalom", "Pothole"), (.38, "Weave", "Pothole"), (.48, "Breather", None), (.70, "Crossing", "Pipes"), (.86, "Slalom", "Pothole"), (1, "Mixed", None)], seconds_between_power_ups=23, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Health", .75)], roadside=way(2550, "Tank Paddies", "Paddies Paddies Grove Paddies|Tank Paddies Fields Paddies Well|Grove Grove Paddies Banyan Paddies", "Banyan Tank")),
    dict(id="Village4", name="Cow-dust Hour", hint="Everyone is on the way home, and so is the bamboo.", seed=194, length_metres=2750, start_difficulty=.41, end_difficulty=.92, weather="VillageDusk",
         sections=[(.16, "Crossing", None), (.36, "Slalom", None), (.52, "Crossing", "Pipes"), (.60, "Breather", None), (.80, "Corridor", "Barrier"), (1, "Weave", None)], seconds_between_power_ups=23, seconds_between_toolboxes=60,
         missions=[mission("Stars", 118), mission("Machine", machine="Jackrabbit")], roadside=way(2750, "Banyan Fields", "Fields Banyan Fields Grove|Well Street Fields Tower Street|Grove Tank Banyan Fields Grove", "Tower Banyan")),
    dict(id="Village5", name="Festival Night", hint="Windows glow and the road fills up. Stay calm.", seed=205, length_metres=3000, start_difficulty=.48, end_difficulty=1, weather="VillageNight",
         sections=[(.14, "Mixed", None), (.30, "Corridor", "Van"), (.44, "Slalom", None), (.52, "Breather", None), (.68, "Weave", "Barrier"), (.84, "Crossing", "Pipes"), (1, "Corridor", None)],
         seconds_between_power_ups=22, seconds_between_toolboxes=60, missions=[mission("NoHits"), mission("Stars", 135)], roadside=way(3000, "Street Bazaar", "Bazaar Street Bazaar Well Bazaar|Grove Paddies Grove Tank|Street Tower Street Bazaar|Banyan Bazaar Bazaar Street", "Tank Bazaar")),
]
