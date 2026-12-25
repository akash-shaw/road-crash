"""Height of the land beside the road in every environment, in metres. x runs along a segment of 30 m, y to the left.

Blender builds the ground from it, and Unreal puts the scenery on it, so this file may use only math. Every height repeats
after 30 m. At the edge of the road (4.4 m) all are just below it, because the road has its own shoulder.
"""
import math

TAU = 2 * math.pi


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def wave(x, y, side, n=1):
    """A swell between 0 and 1 that is different on both sides of the road."""
    a = abs(y)
    return .50 + .32 * math.sin(n * TAU * x / 30 + side + a * .11) + .18 * math.sin(2 * n * TAU * x / 30 - a * .17 + side * 2)


def countryside(x, y):
    """A shallow ditch follows the shoulder at 5.9 m; the land rolls behind it."""
    a = abs(y)
    side = 0 if y > 0 else 1.9
    s = smoothstep(8, 48, a)
    w = wave(x, y, side)
    bump = .06 * smoothstep(6.6, 8, a) * (1 + math.sin(TAU * x / 30 * 2 + a + side))
    ditch = .20 * smoothstep(4.9, 5.9, a) * (1 - smoothstep(6.0, 7.4, a))
    return -.05 + 2.45 * s * w + bump - ditch


def snow(x, y):
    """The bank that the plough has thrown up, and soft drifts behind it."""
    a = abs(y)
    side = .6 if y > 0 else 2.7
    lumps = .5 + .3 * math.sin(3 * TAU * x / 30 + side) + .2 * math.sin(5 * TAU * x / 30 + side * 3)
    bank = (.50 + .34 * lumps) * smoothstep(4.55, 5.75, a) * (1 - .62 * smoothstep(6.2, 8.4, a))
    return -.05 + bank + .22 * smoothstep(7, 11, a) * wave(x, y, side, 2) + 3.1 * smoothstep(9, 50, a) * wave(x, y, side)


def beach(x, y):
    """The sea lies to the left, 1.5 m lower, behind a wide beach. To the right are dunes."""
    a = abs(y)
    if y > 0:
        swell = .10 * smoothstep(6, 9, a) * (1 - smoothstep(16, 22, a)) * math.sin(2 * TAU * x / 30 + a * .5)
        return -.05 - 1.75 * smoothstep(5.2, 24, a) - 1.6 * smoothstep(24, 40, a) + swell
    return -.05 + .10 * smoothstep(5, 7, a) + 2.9 * smoothstep(7.5, 34, a) * wave(x, y, 1.3) + .10 * smoothstep(7, 9, a) * math.sin(3 * TAU * x / 30 + a)


def village(x, y):
    """Almost flat, with low terraces. There is no ditch: gardens reach the road."""
    a = abs(y)
    side = .9 if y > 0 else 3.1
    return -.05 + .05 * smoothstep(4.8, 5.6, a) + .55 * smoothstep(13, 16, a) + .75 * smoothstep(25, 29, a) + 1.0 * smoothstep(30, 55, a) * wave(x, y, side)


def city(x, y):
    """Pavement: one step up at the kerb, then flat."""
    a = abs(y)
    return -.05 + .20 * smoothstep(4.62, 4.74, a)


def desert(x, y):
    """Dunes with a long back and a steep front."""
    a = abs(y)
    side = .3 if y > 0 else 2.2
    t = (x / 30 + side + a * .021) % 1.0
    crest = t / .68 if t < .68 else (1 - t) / .32
    crest = crest * crest * (3 - 2 * crest)
    return -.05 + .12 * smoothstep(5, 6.5, a) * wave(x, y, side, 2) + (.4 + 3.3 * crest) * smoothstep(9, 30, a)


def mountains(x, y):
    """The road is cut into a slope: rock rises on the right, and the valley falls away on the left."""
    a = abs(y)
    if y > 0:
        return -.05 + .10 * smoothstep(4.8, 5.4, a) - 2.2 * smoothstep(7.2, 14, a) - 9.0 * smoothstep(13, 46, a) + .5 * smoothstep(9, 14, a) * (wave(x, y, .8) - .5)
    step = 3.1 * smoothstep(8.2, 9.6, a) + 2.4 * smoothstep(13.5, 15.5, a) + 7.0 * smoothstep(17, 40, a)
    return -.05 + .12 * smoothstep(5, 6, a) + step * (.80 + .40 * wave(x, y, 2.4))


HEIGHTS = {"Countryside": countryside, "Snow": snow, "Beachside": beach, "Village": village, "ModernCity": city, "Desert": desert, "Mountains": mountains}
