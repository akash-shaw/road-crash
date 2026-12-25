"""Pictures from the running game for the menu cards, the key art and the store. Run in the editor:

    import store_pictures; store_pictures.cards()      then: python Scripts/make_pictures.py cards
    import store_pictures; store_pictures.store()      then: python Scripts/make_pictures.py store

The game is paused and only its camera is moved, so everything in the pictures is what a player can meet.
The pictures go to Saved/Captures/cards and Saved/Captures/store.
"""
import math
import os

import unreal

import capture_play

QUIET = ["RoadCrash.Give Crowns 99", "RoadCrash.Give Levels", "RoadCrash.Seed 7", "RoadCrash.Water -1", "RoadCrash.Invulnerable 1", "RoadCrash.Autoplay 1"]
CARDS = {"Countryside": "Countryside1 1330", "Snow": "Snow4 2330", "Beachside": "Beach2 1990", "Village": "Village2 2200", "ModernCity": "City4 1800",
         "Desert": "Desert1 2430", "Mountains": "Mountain2 2840", "Journey": "Journey 1425"}

# Camera x y z and the point it looks at, in cm from the machine, and the horizontal angle.
FRONT = (900, 400, 150, 0, 200, 165, 44)
LOW_FRONT = (700, -300, 150, 0, 40, 200, 40)
# name, start, machine, skin, seconds to drive, picture size, camera (None: the camera of the game)
STORE = [
    ("Key", "Beach2 1200", 0, 0, 2.6, "2048x1000", FRONT),
    ("1_Drill", "Countryside1 300", 0, 0, 4.6, "1080x1920", None),
    ("2_Places", "Beach2 1990", 1, 0, 3.4, "1080x1920", None),
    ("3_Machines", "Desert3 900", 2, 0, 3.0, "1080x1920", LOW_FRONT),
    ("4_Storm", "Mountain4 1500", 3, 0, 5.0, "1080x1920", None),
    ("5_Night", "City5 1500", 4, 0, 4.0, "1080x1920", None),
]


def awake(world):
    unreal.GameplayStatics.get_player_pawn(world, 0).set_actor_tick_enabled(True)


def look(x, y, z, to_x, to_y, to_z, angle, from_road=False):
    """A step that places the camera of the paused game."""
    def step(world):
        pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
        pawn.set_actor_tick_enabled(False)       # it would place the camera again on the next frame
        ground = next(c for c in pawn.get_components_by_class(unreal.SceneComponent) if c.get_name() == "Ground")
        side = 0 if from_road else ground.get_world_location().y
        root = pawn.get_actor_location()
        dx, dy, dz = to_x - x, to_y - y, to_z - z
        camera = pawn.get_component_by_class(unreal.CameraComponent)
        camera.set_world_location_and_rotation(unreal.Vector(root.x + x, side + y, root.z + z),
                                               unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx))), False, False)
        camera.set_field_of_view(angle)
    return step


def _picture(folder, name, start, machine, skin, wait, size, camera):
    path = os.path.join(capture_play.ROOT, "Saved", "Captures", folder, name + ".png").replace("\\", "/")
    return [awake, "RoadCrash.Do Menu", f"RoadCrash.Machine {machine} {skin}", f"RoadCrash.Start {start}", wait, "RoadCrash.Do Pause", .15,
            *([camera, .2] if camera else []), f'HighResShot {size} filename="{path}"', .8]


def cards():
    camera = look(-900, -60, 300, 100, -25, 230, 62, from_road=True)
    return capture_play.run("cards", QUIET + [s for name, start in CARDS.items() for s in _picture("cards", name, start, 0, 0, 2.2, "1536x576", camera)])


def store(*names):
    return capture_play.run("store", QUIET + [s for name, start, machine, skin, wait, size, camera in STORE if not names or name in names
                                              for s in _picture("store", name, start, machine, skin, wait, size, look(*camera) if camera else None)])
