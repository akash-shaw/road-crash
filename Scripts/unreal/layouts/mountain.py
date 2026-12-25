"""Mountains: sections, light and levels 31 to 35. The models are in Scripts/blender/mountain.py. The valley is on the left."""
import importlib.util
import os

from . import HIGH, MEDIUM, Section, mission, way

spec = importlib.util.spec_from_file_location("terrain", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "blender", "terrain.py"))
terrain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(terrain)

ID, NAME, PREFIX, FOLDER = "Mountains", "Mountains", "SM_Mountain", "/Game/Environments/Mountains"
GROUNDS = ["Slope", "Wall", "Yard"]
SWAYING = ("Shrub",)
SCENERY = ["Fir", "Fir_Small", "Larch", "Snag", "Shrub", "Boulders", "Rail", "Net", "Sign", "Cairn", "Lamp", "Viewpoint", "Ibex", "Stream", "Cliff", "Waterfall", "Chalet", "Shelter", "Castle", "Viaduct"]
PLAIN = ("Rail", "Net", "Stream", "Cliff")
GROUND_LOOK = {"DetailTiling": .24, "DetailStrength": .55, "PatchTiling": .034, "PatchStrength": .50, "Specular": .14, "Roughness": .88}
OBSTACLES = {"Van": ("Van", 53), "Pipes": ("Pipes", 56), "Barrier": ("Barrier", 57)}
DUST, PUFF = (.52, .44, .42), (.28, .255, .25)
MATERIALS = {}


def at_height(s, mesh, x, side_, z, **more):
    """Puts something at a height over the road instead of on the slope."""
    return s.put(mesh, x, side_, lift=z - terrain.mountains(x, -side_), **more)


def section(seed, ground="Slope", rail=True):
    s = Section(seed, ground)
    return s.row("Rail", -5.05) if rail else s


def woods(s, right=5, left=5):
    """Firs on the terraces above and on the slope below."""
    s.scatter("Fir", right, 16.5, 34, 1, .85, 1.35).scatter("Fir", left, 9, 26, -1, .9, 1.4).scatter("Larch", 2, 11, 24, -1, .9, 1.3)
    return s.scatter("Fir_Small", 3, 10.2, 13, 1, .8, 1.2).scatter("Fir_Small", 2, 6.4, 8, -1, .7, 1.0).scatter("Shrub", 4, 5.9, 7.4, None, .7, 1.1, preset=MEDIUM)


def sections():
    out = {}
    s = out["Forest"] = woods(section(1), 7, 7)
    s.put("Boulders", 21, 7.0, vary=.6, scale=.8).put("Snag", 9, 11.5)

    s = out["Falls"] = woods(section(2), 4, 4)
    s.put("Waterfall", 17, 8.2).put("Stream", 15, -7.0).put("Fir", 8, 12).put("Fir", 26, 12.5)

    s = out["Cliffs"] = woods(section(3), 3, 5)
    s.put("Cliff", 10, 15.5).put("Cliff", 24, 17, scale=.85).put("Boulders", 17, 7.0, scale=.7).put("Sign", 3, 6.0).put("Net", 25.5, 7.7)

    s = out["Wall"] = woods(section(4, "Wall"), 6, 5)
    s.put("Lamp", 7.5, 5.9).put("Lamp", 22.5, 5.9).put("Snag", 18, -8.2)

    s = out["Chalet"] = woods(section(5, "Yard", False), 6, 4)
    s.row("Rail", -5.05, 0, 6).row("Rail", -5.05, 24, 30)
    at_height(s, "Chalet", 17.5, -11.6, .02)
    at_height(s, "Lamp", 9, -6.0, .02)
    at_height(s, "Lamp", 24, -6.0, .02)
    at_height(s, "Fir_Small", 9.5, -12.5, .02)
    s.put("Ibex", 13, 10.4, 30)

    s = out["Viewpoint"] = woods(section(6, "Yard"), 5, 2)
    at_height(s, "Viewpoint", 15, -7.0, .02)
    at_height(s, "Shelter", 21, -9.6, .02)
    at_height(s, "Cairn", 9.5, -8.4, .02)
    at_height(s, "Viaduct", 27, -19, -3.0)
    s.put("Boulders", 24, 7.0, scale=.75)

    s = out["Castle"] = woods(section(7, "Wall"), 3, 5)
    s.put("Castle", 20, 27).put("Lamp", 7.5, 5.9).put("Lamp", 22.5, 5.9).put("Cliff", 26, 18.5, scale=.7)

    s = out["Nets"] = woods(section(8), 5, 5)
    s.put("Net", 6, 7.7).put("Net", 12.2, 7.7).put("Net", 24, 7.7).put("Sign", 1.5, 6.0).put("Boulders", 18, 7.1, scale=.8).put("Ibex", 19, 11.6, -20).put("Cliff", 8, 18, scale=.8)

    s = out["Viaduct"] = woods(section(9), 5, 2)
    at_height(s, "Viaduct", 16, -13, -2.2)
    s.put("Waterfall", 24, 8.4).put("Snag", 10, 11).put("Cairn", 8, 6.6)
    return out


ENDLESS = ["Forest", "Falls", "Wall", "Chalet", "Cliffs", "Viewpoint", "Nets", "Castle", "Forest", "Viaduct"]
WEATHERS = {
    "MountainMorning": dict(name="Mountain air", sky_top=(.02, .20, .62), horizon=(.40, .61, .75), clouds=(1, 1, 1), sun=(1, .93, .78), sun_intensity=2.9, sun_direction=(-40, -62), ambient=(.86, .94, 1), ambient_intensity=.62),
    "MountainMist": dict(name="Clouds in the pass", sky_top=(.34, .42, .50), horizon=(.54, .60, .62), clouds=(.80, .84, .88), sun=(.94, .97, 1), sun_intensity=1.5, sun_direction=(-58, -44), ambient=(.86, .94, 1), ambient_intensity=.84, lift=.06,
                         dust_brightness=.85),
    "MountainStorm": dict(name="Mountain storm", sky_top=(.018, .030, .066), horizon=(.095, .145, .215), clouds=(.085, .105, .15), sun=(.70, .84, 1), sun_intensity=.95, sun_direction=(-60, -48), ambient=(.60, .76, 1), ambient_intensity=.52, night=.8, lift=.22,
                          dust_brightness=.6, rain=1),
    "MountainGold": dict(name="Golden larches", sky_top=(.08, .16, .46), horizon=(.80, .40, .15), disc=(1.6, .80, .36), disc_size=.5, clouds=(1.0, .66, .46), sun=(1, .62, .32), sun_intensity=3.0, sun_direction=(-21, -128), ambient=(.80, .76, 1),
                         ambient_intensity=.54, night=.35, lift=.10, dust_brightness=.86, particles="Leaf", particle_amount=.5),
    "MountainNight": dict(name="Last light", sky_top=(.004, .010, .050), horizon=(.045, .085, .19), disc=(1.0, 1.05, 1.1), disc_size=.56, stars=1.3, clouds=(.07, .09, .17), sun=(.52, .70, 1), sun_intensity=.64, sun_direction=(-46, -142),
                          ambient=(.38, .54, 1), ambient_intensity=.25, night=1, lift=.44, dust_brightness=.38),
}
ENDLESS_WEATHERS = ["MountainMorning", "MountainGold", "MountainMist", "MountainNight", "MountainStorm"]
LEVELS = [
    dict(id="Mountain1", name="The Climb", hint="Rock on the right, air on the left.", seed=316, length_metres=2800, start_difficulty=.30, end_difficulty=.84, weather="MountainMorning",
         sections=[(.16, "Mixed", None), (.40, "Slalom", "Barrier"), (.52, "Breather", None), (.78, "Weave", None), (1, "Crossing", None)], seconds_between_power_ups=25, seconds_between_toolboxes=40,
         missions=[mission("NoHits"), mission("Stars", 115)], roadside=way(2800, "Chalet Forest", "Forest Forest Falls Forest|Wall Cliffs Forest Wall Viewpoint|Forest Falls Nets Forest", "Viewpoint Chalet")),
    dict(id="Mountain2", name="Timber Trucks", hint="The loggers park on the only straight piece.", seed=327, length_metres=3000, start_difficulty=.36, end_difficulty=.88, weather="MountainGold",
         sections=[(.14, "Mixed", None), (.36, "Corridor", "Van"), (.50, "Slalom", None), (.58, "Breather", None), (.82, "Weave", "Van"), (1, "Corridor", "Van")], seconds_between_power_ups=24, seconds_between_toolboxes=40,
         missions=[mission("Health", .75), mission("Machine", machine="Jackrabbit")], roadside=way(3000, "Forest Chalet", "Forest Forest Forest Falls Forest|Viaduct Forest Wall Forest|Chalet Forest Falls Forest Viewpoint", "Viaduct Chalet")),
    dict(id="Mountain3", name="Rockfall", hint="The nets did not hold everything.", seed=338, length_metres=3250, start_difficulty=.42, end_difficulty=.93, weather="MountainMist",
         sections=[(.14, "Weave", None), (.34, "Crossing", "Pipes"), (.48, "Slalom", "Pothole"), (.56, "Breather", None), (.78, "Crossing", "Pipes"), (1, "Slalom", None)], seconds_between_power_ups=23, seconds_between_toolboxes=40,
         missions=[mission("NoHits"), mission("Water", .30)], roadside=way(3250, "Nets Cliffs", "Nets Nets Cliffs Nets Forest|Falls Cliffs Viewpoint Cliffs|Nets Cliffs Nets Wall Nets", "Falls Viewpoint")),
    dict(id="Mountain4", name="Storm Pass", hint="Thunder ahead. Trust the lines on the road.", seed=349, length_metres=3550, start_difficulty=.48, end_difficulty=.97, weather="MountainStorm",
         sections=[(.12, "Slalom", None), (.30, "Corridor", "Barrier"), (.44, "Crossing", None), (.52, "Breather", None), (.70, "Weave", "Barrier"), (.86, "Corridor", None), (1, "Slalom", "Pothole")], seconds_between_power_ups=22,
         seconds_between_toolboxes=40, missions=[mission("Stars", 160), mission("Machine", machine="Mammoth")], roadside=way(3550, "Wall Viaduct", "Wall Cliffs Wall Falls|Forest Viaduct Nets Forest Cliffs|Wall Falls Cliffs Wall Viaduct", "Chalet Falls")),
    dict(id="Mountain5", name="The Last Road", hint="Everything you learned, one more time, up to the castle.", seed=350, length_metres=4000, start_difficulty=.55, end_difficulty=1, weather="MountainNight",
         sections=[(.10, "Mixed", None), (.22, "Weave", "Barrier"), (.34, "Corridor", "Van"), (.42, "Breather", None), (.56, "Crossing", "Pipes"), (.68, "Slalom", None), (.74, "Breather", None), (.88, "Corridor", None), (1, "Weave", None)],
         seconds_between_power_ups=22, seconds_between_toolboxes=40, missions=[mission("NoHits"), mission("Stars", 180)], roadside=way(4000, "Chalet Wall", "Forest Chalet Forest Falls Forest|Nets Cliffs Wall Cliffs Viaduct|Falls Viewpoint Forest Viaduct Falls|Wall Castle Wall Wall Castle", "Castle Castle")),
]
