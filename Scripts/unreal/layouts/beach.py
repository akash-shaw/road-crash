"""Beachside: sections, light and levels 11 to 15. The models are in Scripts/blender/beach.py. The sea is on the left, 20 m away."""
from . import HIGH, MEDIUM, Section, mission, way

ID, NAME, PREFIX, FOLDER = "Beachside", "Beachside", "SM_Beach", "/Game/Environments/Beachside"
GROUNDS = ["Beach", "Boards", "Yard"]
SWAYING = ("Palm", "Palm_Tall", "Bush", "Grass")
SCENERY = ["Sea", "Palm", "Palm_Tall", "Bush", "Grass", "Rocks", "Rail", "Fence", "Parasol", "Boards", "Boat", "Sailboat", "Castle", "Sign", "Lamp", "Coconuts", "Hut", "Hut_B", "Lifeguard", "Shack", "Villa",
           "Lighthouse", "Jetty"]
PLAIN = ("Sea", "Grass", "Rail", "Fence")
GROUND_LOOK = {"DetailTiling": .30, "DetailStrength": .28, "PatchTiling": .041, "PatchStrength": .30, "Specular": .12, "Roughness": .88}
OBSTACLES = {"Van": ("Van", 33), "Pipes": ("Pipes", 36), "Barrier": ("Barrier", 37)}
DUST, PUFF = (.78, .60, .36), (.52, .40, .25)
MATERIALS = {"Sea": "M_Sea"}


def section(seed, ground="Beach", rail=True):
    s = Section(seed, ground).put("Sea", 0, -30, lift=2.31)      # the seabed there is that much lower than the road
    return s.row("Rail", -5.0) if rail else s


def dunes(s, palms=3, fence=True):
    """The land side: grass on the dunes and palms behind."""
    if fence:
        s.row("Fence", 7.0)
    return s.scatter("Grass", 7, 8, 13, 1, .9, 1.5).scatter("Palm", palms, 11, 16, 1, .85, 1.15).scatter("Palm_Tall", 3, 19, 32, 1, .9, 1.2).scatter("Bush", 3, 9.5, 14, 1, 1, 1.7, preset=MEDIUM)


def sections():
    out = {}
    s = out["Sands"] = dunes(section(1))
    s.put("Parasol", 9, -10.5, 15).put("Parasol", 21, -13, -25).put("Castle", 15.5, -9.2, 20).put("Rocks", 27, -17.5, vary=.5).put("Palm", 3, -8.2, 20)

    s = out["Huts"] = section(2, "Yard")
    for i, x in enumerate((6, 10.6, 15.2, 19.8, 24.4)):
        s.put("Hut" if i % 2 == 0 else "Hut_B", x, -13.0)
    s.put("Lamp", 3, -5.9).put("Lamp", 18, -5.9).put("Shack", 21, 14.5).put("Boards", 11.4, 9.5, -8).put("Palm", 8, 13).put("Palm_Tall", 27, 19).put("Palm", 28.5, 10).put("Coconuts", 9.5, 9.2).scatter("Grass", 3, 8, 11, 1).scatter("Palm_Tall", 3, 24, 34, 1)

    s = out["Watch"] = dunes(section(3, "Boards"), 2)
    s.put("Lifeguard", 20, -11.5).put("Boards", 9.5, -9.2, 6).put("Parasol", 5, -13.5, 30).put("Parasol", 27.5, -14, -10).put("Sign", 12.6, -6.2)

    s = out["Pier"] = section(4, "Boards")
    s.put("Jetty", 15, -15).put("Lamp", 11.5, -5.9).put("Lamp", 18.5, -5.9).put("Boat", 24, -13.5, 60).put("Sign", 9, -6.4).put("Villa", 22, 17).row("Fence", 7.0, 0, 12).scatter("Grass", 3, 8, 11, 1, end=12)
    s.put("Palm_Tall", 9, 11.5).put("Palm", 28.5, 10.5).put("Bush", 14.5, 11, scale=1.4).scatter("Palm_Tall", 3, 24, 34, 1)

    s = out["Bay"] = dunes(section(5), 2)
    s.put("Sailboat", 17, -33, 70, lift=1.75).put("Boat", 9, -13, -35).put("Boat", 13.4, -15, -28).put("Rocks", 23, -19, scale=1.5).put("Rocks", 27, -20.5, scale=1.1).put("Coconuts", 21, -8.2).put("Palm", 22, -9.2, 160)

    s = out["Grove"] = section(6)
    s.scatter("Palm", 4, 7.4, 11, -1, .85, 1.1).scatter("Palm", 5, 8.5, 13, 1, .9, 1.2).scatter("Palm_Tall", 6, 14, 30, 1, .9, 1.25).scatter("Bush", 4, 8.2, 12, 1, 1, 1.6).scatter("Grass", 5, 7.2, 10).scatter("Coconuts", 3, 7, 9.5, preset=MEDIUM)

    s = out["Villas"] = section(7, "Yard")
    s.put("Villa", 21, 16.5).put("Bush", 10.5, 9.2, scale=1.5).put("Palm", 9, 12).put("Palm_Tall", 28.6, 11).put("Lamp", 10, 6.2, 180).put("Lamp", 25, 6.2, 180).put("Parasol", 8, -11.5, 10).put("Parasol", 13, -13, -10).put("Parasol", 18, -11.5, 5).put("Parasol", 23, -13, 12)
    s.put("Villa", 6, 30).scatter("Palm_Tall", 3, 24, 34, 1)

    s = out["Light"] = section(8, "Beach")
    s.put("Lighthouse", 21, 19).put("Rocks", 25, 9.5, scale=1.6, vary=.3).put("Rocks", 12, 11, scale=1.3).put("Rocks", 8, -18.5, scale=1.6).put("Rocks", 12, -20, scale=1.3).row("Fence", 7.0, 0, 9).scatter("Grass", 5, 8, 13, 1).put("Palm", 5, 13).put("Sailboat", 22, -36, 110, lift=1.75).put("Boat", 21, -12, 40)

    s = out["Dunes"] = dunes(section(9, "Beach", False), 1)
    s.row("Fence", -7.2, 0, 12).scatter("Grass", 7, 6.8, 11, -1, 1, 1.6).put("Castle", 21, -10.5, -30).put("Rocks", 26, -9, vary=.4).put("Palm_Tall", 16, -10.5, 30).put("Coconuts", 17.5, -8.8)
    return out


ENDLESS = ["Sands", "Huts", "Grove", "Bay", "Villas", "Watch", "Dunes", "Pier", "Light", "Grove"]
WEATHERS = {
    "BeachNoon": dict(name="Sea breeze", sky_top=(.015, .26, .74), horizon=(.19, .58, .77), clouds=(1, 1, 1), sun=(1, .95, .84), sun_intensity=3.1, sun_direction=(-46, -42), ambient=(.88, .97, 1), ambient_intensity=.62),
    "BeachMorning": dict(name="Morning tide", sky_top=(.04, .30, .74), horizon=(.80, .45, .14), disc=(1.2, .95, .66), disc_size=.4, clouds=(1, .92, .84), sun=(1, .84, .62), sun_intensity=2.7, sun_direction=(-28, -115),
                         ambient=(.86, .92, 1), ambient_intensity=.58, dust_brightness=.96),
    "BeachSunset": dict(name="Coral sunset", sky_top=(.12, .10, .40), horizon=(.80, .22, .09), disc=(1.8, .74, .30), disc_size=.62, clouds=(1.0, .50, .42), sun=(1, .52, .28), sun_intensity=3.0, sun_direction=(-19, -150),
                        ambient=(.78, .66, 1), ambient_intensity=.52, night=.45, lift=.12, dust_brightness=.84),
    "BeachShower": dict(name="Summer shower", sky_top=(.13, .28, .40), horizon=(.31, .57, .64), clouds=(.55, .64, .70), sun=(.86, .96, 1), sun_intensity=1.55, sun_direction=(-55, -50), ambient=(.80, .94, 1),
                        ambient_intensity=.78, lift=.06, dust_brightness=.8, rain=.8),
    "BeachNight": dict(name="Moonlit bay", sky_top=(.003, .014, .050), horizon=(.022, .100, .150), disc=(.95, 1.0, 1.0), disc_size=.42, stars=1, clouds=(.05, .09, .15), sun=(.46, .70, 1), sun_intensity=.55,
                       sun_direction=(-48, -145), ambient=(.34, .58, 1), ambient_intensity=.24, night=1, lift=.42, dust_brightness=.36),
}
ENDLESS_WEATHERS = ["BeachNoon", "BeachSunset", "BeachShower", "BeachNight", "BeachMorning"]
LEVELS = [
    dict(id="Beach1", name="Coast Road", hint="Sea on the left, dunes on the right, and sand on the asphalt.", seed=116, length_metres=2000, start_difficulty=.18, end_difficulty=.64, weather="BeachNoon",
         sections=[(.20, "Mixed", None), (.42, "Slalom", None), (.54, "Breather", None), (.80, "Weave", None), (1, "Mixed", "Barrier")], seconds_between_power_ups=25, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Stars", 75)], roadside=way(2000, "Huts Sands", "Sands Grove Sands Huts|Bay Dunes Sands Dunes Grove|Watch Sands Huts Sands", "Pier Watch")),
    dict(id="Beach2", name="Boat Day", hint="Boats block two lanes. Look for the way round early.", seed=127, length_metres=2150, start_difficulty=.24, end_difficulty=.70, weather="BeachMorning",
         sections=[(.18, "Mixed", None), (.40, "Crossing", "Pipes"), (.60, "Weave", "Pothole"), (.70, "Breather", None), (.88, "Crossing", "Pipes"), (1, "Slalom", None)], seconds_between_power_ups=24, seconds_between_toolboxes=60,
         missions=[mission("Health", .75), mission("Machine", machine="Jackrabbit")], roadside=way(2150, "Pier Bay", "Bay Bay Sands Bay Grove|Dunes Bay Dunes Sands Dunes|Pier Bay Light Bay Sands", "Light Pier")),
    dict(id="Beach3", name="Camper Jam", hint="The campers have parked anywhere they like.", seed=138, length_metres=2350, start_difficulty=.30, end_difficulty=.79, weather="BeachShower",
         sections=[(.16, "Mixed", "Van"), (.38, "Corridor", "Van"), (.50, "Slalom", None), (.60, "Breather", None), (.84, "Corridor", "Van"), (1, "Weave", "Van")], seconds_between_power_ups=24, seconds_between_toolboxes=60,
         missions=[mission("NoHits"), mission("Water", .30)], roadside=way(2350, "Villas Huts", "Huts Watch Huts Huts Sands|Villas Grove Villas Villas Huts|Sands Watch Huts Grove Huts", "Villas Watch")),
    dict(id="Beach4", name="Coral Sunset", hint="A long, fast bend of light along the bay.", seed=149, length_metres=2550, start_difficulty=.38, end_difficulty=.90, weather="BeachSunset",
         sections=[(.18, "Slalom", None), (.36, "Weave", "Barrier"), (.52, "Slalom", "Pothole"), (.62, "Breather", None), (.82, "Weave", None), (1, "Crossing", None)], seconds_between_power_ups=23, seconds_between_toolboxes=60,
         missions=[mission("Stars", 110), mission("Machine", machine="Mammoth")], roadside=way(2550, "Grove Grove", "Grove Grove Sands Grove Bay|Dunes Dunes Villas Dunes Grove|Bay Pier Bay Grove Watch", "Pier Grove")),
    dict(id="Beach5", name="Lighthouse Night", hint="Follow the lamps of the promenade to the lighthouse.", seed=150, length_metres=2800, start_difficulty=.46, end_difficulty=1, weather="BeachNight",
         sections=[(.14, "Mixed", None), (.30, "Crossing", None), (.44, "Corridor", "Van"), (.52, "Breather", None), (.70, "Slalom", "Barrier"), (.86, "Crossing", "Pipes"), (1, "Weave", None)],
         seconds_between_power_ups=22, seconds_between_toolboxes=60, missions=[mission("NoHits"), mission("Stars", 125)], roadside=way(2800, "Huts Villas", "Villas Huts Villas Watch Huts|Pier Bay Bay Pier Sands|Grove Dunes Grove Dunes|Villas Huts Villas Light", "Light Light")),
]
