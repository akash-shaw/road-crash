"""Plays the game in the editor and takes screenshots by itself. Run it inside the Unreal Editor:

  import sys; sys.path.insert(0, unreal.Paths.project_dir() + "Scripts/unreal")
  import capture_play as c; c.run("before", c.TOUR)

A step is a number of seconds to wait, a console command, "shot <name>", or a function that gets the world. Pictures show the scene without the screens,
in Saved/Captures/<name>/. The file done.txt appears there at the end, with the error if there was one.
The best scores and settings of the editor's own save are put back afterwards.
Pausing before a shot freezes the scene, so the same step gives nearly the same picture before and after a change.
"""
import os
import time

import unreal

ROOT = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
SIZE = "864x1920"


def moment(name, start, wait, *before):
    """One picture from a repeatable run."""
    return ["RoadCrash.Do Menu", "RoadCrash.Seed 7", "RoadCrash.Water -1", "RoadCrash.Invulnerable 1", "RoadCrash.Autoplay 1", *before,
            f"RoadCrash.Start {start}", wait, "RoadCrash.Do Pause", .3, f"shot {name}", 1.2]


TOUR = ["RoadCrash.Do Menu", 1.5, "shot menu", 1.2,
        *moment("start", "Level", 2.2),
        *moment("mid", "Level 600", 4.0),
        *moment("fast", "Endless 3000", 4.5),
        *moment("lane", "Endless 3000", 3.0, "RoadCrash.Autoplay 0"),
        *moment("dust", "Endless 3000", 6.0, "RoadCrash.Water 0"),
        "RoadCrash.Do Menu"]


def light(world, sun, sun_color, sky, fog_color, pitch=None):
    """Temporary light for judging assets. Nothing is saved, and the sky material stays as it is."""
    for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        for c in actor.get_components_by_class(unreal.DirectionalLightComponent):
            c.set_intensity(sun)
            c.set_light_color(unreal.LinearColor(*sun_color, 1))
        for c in actor.get_components_by_class(unreal.SkyLightComponent):
            c.set_intensity(sky)
        for c in actor.get_components_by_class(unreal.ExponentialHeightFogComponent):
            c.set_fog_inscattering_color(unreal.LinearColor(*fog_color, 1))


LIGHTS = {"night": (.5, (.45, .6, 1), .28, (.02, .04, .12)), "overcast": (.9, (.8, .88, 1), 1.0, (.42, .47, .52)), "sunset": (3.0, (1, .55, .3), .6, (.8, .4, .25))}


class Player:
    def __init__(self, name, steps):
        self.folder = os.path.join(ROOT, "Saved", "Captures", name)
        os.makedirs(self.folder, exist_ok=True)
        self.done = os.path.join(self.folder, "done.txt")
        if os.path.exists(self.done):
            os.remove(self.done)
        self.steps = list(steps)
        self.until = time.time() + 60
        self.started = False
        self.level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        self.editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        # The editor slows down when another window is in front, which would change the timing.
        self.speed = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")
        self.was = self.speed.get_editor_property("bThrottleCPUWhenNotForeground")
        self.speed.set_editor_property("bThrottleCPUWhenNotForeground", False)
        self.save = os.path.join(ROOT, "Saved", "SaveGames", "RoadCrash.sav")
        self.saved = open(self.save, "rb").read() if os.path.exists(self.save) else None
        self.level.editor_request_begin_play()
        self.handle = unreal.register_slate_post_tick_callback(self.tick)

    def tick(self, _):
        try:
            self.step()
        except Exception as error:   # otherwise it would fail again on every frame
            self.end(f"FAILED: {error}")

    def step(self):
        world = self.editor.get_game_world()
        if not self.started:
            if world:
                self.started, self.until = True, time.time() + 3
            elif time.time() > self.until:
                self.end("FAILED: play did not start")
            return
        if not world:
            self.end("FAILED: play was stopped")
            return
        if time.time() < self.until:
            return
        while self.steps:
            step = self.steps.pop(0)
            if isinstance(step, (int, float)):
                self.until = time.time() + step
                return
            if callable(step):
                step(world)
                continue
            if step.startswith("shot "):
                path = os.path.join(self.folder, step[5:] + ".png").replace("\\", "/")
                step = f'HighResShot {SIZE} filename="{path}"'
            unreal.SystemLibrary.execute_console_command(world, step)
        self.end("finished")

    def end(self, text):
        unreal.unregister_slate_post_tick_callback(self.handle)
        self.speed.set_editor_property("bThrottleCPUWhenNotForeground", self.was)
        world = self.editor.get_game_world()
        for command in ("RoadCrash.Seed 0", "RoadCrash.Water -1", "RoadCrash.Invulnerable 0", "RoadCrash.Autoplay 0"):
            unreal.SystemLibrary.execute_console_command(world or self.editor.get_editor_world(), command)      # also if someone stopped the game
        if world:
            self.level.editor_request_end_play()
        # Finished runs submit their score. Those of a tour are not the player's.
        if self.saved is not None:
            with open(self.save, "wb") as f:
                f.write(self.saved)
        elif os.path.exists(self.save):
            os.remove(self.save)
        with open(self.done, "w") as f:
            f.write(text)
        print(f"CAPTURE {text}")


def run(name, steps):
    global player
    player = Player(name, steps)
    return "started"
