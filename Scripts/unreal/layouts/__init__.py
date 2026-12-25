"""What every environment is made of. Only data: build_assets.py makes Unreal assets from it, and preview.py in Blender pictures.

Places are in metres: along the 30 m section, and sideways from the middle of the road, right is positive. The road ends at
4.4 and nothing may stand nearer than 4.5. Buildings look towards the player and must not be turned.
"""
import random

LOW, MEDIUM, HIGH = 0, 1, 2


class Section:
    """Collects the places of one section. The same seed always gives the same section."""

    def __init__(self, seed, ground):
        self.ground, self.places, self.random = ground, [], random.Random(seed)

    def put(self, mesh, x, side, yaw=0, scale=1., lift=0, vary=0, any_yaw=False, preset=LOW):
        self.places.append(dict(mesh=mesh, at=(x, side), yaw=yaw, scale=scale, lift=lift, vary=vary, any_yaw=any_yaw, preset=preset))
        return self

    def row(self, mesh, side, start=0, end=30, step=3, yaw=0, scale=1., preset=LOW):
        x = start + step / 2
        while x < end:
            self.put(mesh, x, side, yaw, scale, preset=preset)
            x += step
        return self

    def both(self, mesh, side, *xs, **more):
        for x in xs:
            self.put(mesh, x, side, **more).put(mesh, x, -side, **{**more, "yaw": more.get("yaw", 0) + 180})
        return self

    def scatter(self, mesh, count, near, far, side=None, low=.85, high=1.25, preset=LOW, vary=.8, any_yaw=True, start=0, end=30):
        """Spread evenly along the section, so that nothing piles up."""
        for i in range(count):
            s = side or self.random.choice((1, -1))
            x = start + (i + self.random.uniform(.15, .85)) * (end - start) / count
            self.put(mesh, x, s * self.random.uniform(near, far), scale=self.random.uniform(low, high), vary=vary, any_yaw=any_yaw, preset=preset)
        return self


def mission(objective, amount=0, machine="", crowns=1):
    return dict(objective=objective, amount=amount, machine=machine, crowns=crowns)


def way(metres, opening, acts, finish):
    """The roadside of a whole level, one section for every 30 m: a place to start from, several acts with a character of
    their own, and a place to arrive at. Names are parted by spaces, acts by a bar."""
    opening, finish, acts = opening.split(), finish.split(), [a.split() for a in acts.split("|")]
    line = -(-metres // 30)                             # the section with the finish line
    middle = line - len(opening) - 1
    out = list(opening)
    for i, act in enumerate(acts):
        until = len(opening) + middle * (i + 1) // len(acts)
        while len(out) < until:
            out.append(act[len(out) % len(act)])
    return out + [finish[i % len(finish)] for i in range(10)]       # what can be seen behind the line too
