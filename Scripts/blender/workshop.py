"""The garage: a room around the machine, its turntable, and what shows that a power-up is at work.

The camera stands at x = 6.4, 2.5 m high, and looks back at the machine in the origin. Only the back wall, the floor and a
little of the side walls can be seen, so nothing else is made. Lamps paint their light into the vertex colours."""
import math
import random

import bmesh
from kit import *
from pkit import PaletteKit, curve, taper

TAU = 2 * math.pi
BACK, HALF, FLOOR, HIGH = -3.7, 4.25, -.10, 4.7
WALL, WALL_LOW, FRAME = "#3E6A84", "#28405A", "#1E2E42"


def pool(x, y):
    """Light of the lamps on the floor."""
    return .62 + .62 * math.exp(-(x * x * .20 + y * y * .22)) + .10 * math.exp(-((x + 2.6) ** 2 + (abs(y) - 2.7) ** 2) * .8)


def glow(y, z):
    """Light of the lamps on the back wall."""
    return .66 + .55 * math.exp(-((abs(y) - 2.1) ** 2 * .55 + (z - 2.7) ** 2 * .42)) + .22 * math.exp(-(y * y * .5 + (z - 1.6) ** 2 * .5))


def room():
    k = Kit("SM_Garage_Room")
    rnd = random.Random(5)
    bm = bmesh.new()                                      # floor of large slabs
    nx, ny = 15, 14
    xs = [BACK + 11.6 * i / nx for i in range(nx + 1)]
    ys = [-HALF + 2 * HALF * j / ny for j in range(ny + 1)]
    grid = [[bm.verts.new((x, y, FLOOR)) for y in ys] for x in xs]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    k.add(bm, lambda co, nn, f: rgb("#7C889C") * pool(co.x, co.y), outward=False, ao=False)
    joint = "#4E5A6E"
    for x in (-2.2, 0, 2.2, 4.4):
        k.box((.035, 2 * HALF, .004), (x, 0, FLOOR + .004), joint, bevel=0, ao=False)
    for y in (-2.1, 2.1):
        k.box((11.4, .035, .004), (2.0, y, FLOOR + .004), joint, bevel=0, ao=False)
    n = 36                                                # warning ring round the turntable
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + .94) / n
        bm = bmesh.new()
        lean = .055
        f = bm.faces.new([bm.verts.new((r * math.cos(a), r * math.sin(a), FLOOR + .008)) for r, a in ((2.02, a0), (2.02, a1), (2.24, a1 + lean), (2.24, a0 + lean))])
        k.add(bm, "#FFC02E" if i % 2 else "#232B3B", outward=False, ao=False)
    for x, y, r in ((2.6, -1.9, .26), (3.1, 1.7, .18), (-2.3, 1.2, .20)):      # old oil
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((x + r * rnd.uniform(.7, 1.2) * math.cos(TAU * i / 9), y + r * rnd.uniform(.7, 1.3) * math.sin(TAU * i / 9), FLOOR + .006)) for i in range(9)])
        k.add(bm, "#4B5668", outward=False, ao=False)

    # Back wall in two colours
    bm = bmesh.new()
    zs = [FLOOR, .55, 1.15, 1.16, 2.1, 3.0, 3.9, HIGH]
    ys = [-HALF + 2 * HALF * j / 14 for j in range(15)]
    grid = [[bm.verts.new((BACK, y, z)) for y in ys] for z in zs]
    for a, b in zip(grid, grid[1:]):
        for j in range(14):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    k.add(bm, lambda co, nn, f: rgb(WALL_LOW if f < 28 else WALL) * glow(co.y, co.z), outward=False, ao=False)
    k.box((.06, 2 * HALF, .10), (BACK + .03, 0, 1.17), "#FFC02E", bevel=0, ao=False)
    for s in (1, -1):                                     # side walls, seen at a flat angle
        bm = bmesh.new()
        q = [(BACK, FLOOR), (2.4, FLOOR), (2.4, HIGH), (BACK, HIGH)]
        f = bm.faces.new([bm.verts.new((x, s * HALF, z)) for x, z in (q if s < 0 else q[::-1])])
        f.normal_update()
        if f.normal.y * s > 0:
            f.normal_flip()
        k.add(bm, rgb(WALL_LOW) * 1.05, outward=False, ao=False)
        for x in (-3.4, -1.2, 1.0):
            k.box((.22, .16, HIGH), (x, s * (HALF - .08), HIGH / 2), FRAME, bevel=.02)

    # Roller door in the middle, with a window of evening sky
    door = 1.42
    for i in range(12):
        z = FLOOR + .17 + .30 * i
        k.box((.07, 2 * door, .285), (BACK + .05, 0, z), rgb("#E8743A" if i % 2 else "#F08447") * (.80 + .035 * i), bevel=.03, ao=False)
    k.box((.12, 2 * door + .36, .26), (BACK + .08, 0, 3.62), FRAME, bevel=.04)
    for s in (1, -1):
        k.box((.12, .18, 3.7), (BACK + .08, s * (door + .09), 1.75), FRAME, bevel=.03)
        for i in range(7):
            k.box((.13, .19, .22), (BACK + .085, s * (door + .09), .12 + .52 * i), "#FFC02E", bevel=.01, ao=False)
    for y in (-.86, -.29, .29, .86):
        k.box((.05, .44, .24), (BACK + .10, y, 2.27), "#FFD9A0", bevel=.02, ao=False, glow=True, lit=True)

    # Round sign with a star over the door
    k.revolve([(0, 0), (.50, 0), (.50, .07), (.43, .09), (0, .09)], 24, "x", (BACK + .16, 0, 4.03), bands=["#F4E9D2", "#F4E9D2", "#F4E9D2", "#1F9E92"])
    import road
    road.pillow(k, star_outline(.33, .16, 2), [(0, 1.0), (.05, .8)], "#FFC21A", "#FFE98A", xf((BACK + .26, 0, 4.03)))

    # Left: a board with tools. Right in the picture is y < 0 in Unreal, but the room looks good either way.
    y0 = 2.72
    k.box((.06, 1.95, 1.45), (BACK + .04, y0, 2.35), rgb("#C98A4E") * 1.02, bevel=.02)
    k.box((.10, 2.07, .09), (BACK + .05, y0, 3.10), "#8A5A34", bevel=.02)
    k.box((.10, 2.07, .09), (BACK + .05, y0, 1.60), "#8A5A34", bevel=.02)
    steel, red, x = "#D7DEE8", "#EE4B3E", BACK + .11
    for i, (dy, size) in enumerate(((-.78, .50), (-.58, .42), (-.40, .34))):       # spanners, largest first
        k.box((.035, .07, size), (x, y0 + dy, 2.45), steel, bevel=.01)
        for e in (1, -1):
            k.revolve([(.035, -.02), (.085, -.02), (.085, .02), (.035, .02)], 8, "x", (x, y0 + dy, 2.45 + e * size / 2), steel, closed=True)
    k.box((.05, .06, .62), (x, y0 - .10, 2.40), "#B5753C", bevel=.015)                # hammer
    k.box((.09, .30, .13), (x, y0 - .10, 2.72), "#5C6880", bevel=.03)
    k.box((.03, .46, .20), (x, y0 + .36, 2.62), steel, bevel=0, taper=(1, .92))         # saw
    k.box((.06, .16, .22), (x, y0 + .66, 2.62), red, bevel=.03)
    for i, c in enumerate(("#FFC02E", "#1FB5A6", red, "#2E8BE0")):                      # screwdrivers
        k.box((.045, .06, .20), (x, y0 + .22 + .17 * i, 2.20), c, bevel=.015)
        k.box((.02, .022, .22), (x, y0 + .22 + .17 * i, 2.00), steel, bevel=0)
    k.tube([(x, y0 - .75 + .22 * math.cos(TAU * i / 14), 1.88 + .15 * math.sin(TAU * i / 14)) for i in range(14)], .035, 6, "#2B3242", closed=True)
    # Work bench under it, with a vice and a box
    k.box((.75, 2.1, .10), (BACK + .46, y0, .92), "#B5753C", bevel=.02)
    for dy in (-.95, .95):
        k.box((.60, .12, .95), (BACK + .46, y0 + dy, .41), "#46536B", bevel=.02)
    k.box((.55, 1.75, .34), (BACK + .46, y0, .55), "#EE4B3E", bevel=.03)
    for i in range(3):
        k.box((.03, .34, .05), (BACK + .75, y0 - .58 + .58 * i, .60), steel, bevel=.01)
    k.box((.26, .22, .20), (BACK + .55, y0 - .62, 1.07), "#46536B", bevel=.03)
    k.revolve([(.0, 0), (.13, 0), (.13, .30), (.05, .34), (.05, .40), (0, .40)], 10, "z", (BACK + .48, y0 + .30, .97), bands=["#1FB5A6", "#1FB5A6", "#1FB5A6", "#F4E9D2", "#F4E9D2"])
    k.revolve([(.0, 0), (.10, 0), (.10, .22), (0, .22)], 10, "z", (BACK + .44, y0 + .62, .97), "#FFC02E")

    # The other side: shelves with tins of paint in the colours of the skins
    y1 = -2.75
    tins = ["#FFB81C", "#2E7BE0", "#3B4152", "#1FC7AE", "#FF7EA8", "#FFE14A", "#5B4BC4", "#3F8F52", "#DCEBF5", "#F0803C", "#2FA672", "#8A4FC9", "#2F6BE0", "#FF6A2B", "#F4E9DA"]
    for row in range(3):
        z = 1.42 + .62 * row
        k.box((.42, 2.0, .06), (BACK + .24, y1, z), "#8A5A34", bevel=.01)
        for i in range(5):
            c, y = tins[row * 5 + i], y1 - .78 + .39 * i
            k.revolve([(0, 0), (.14, 0), (.14, .30), (.15, .31), (.15, .35), (.11, .36), (0, .35)], 12, "z", (BACK + .26, y, z + .03), bands=[steel, c, steel, steel, steel, c])
    for dy in (-1.0, 1.0):
        k.box((.44, .07, 2.05), (BACK + .24, y1 + dy, 2.05), "#46536B", bevel=.01)
    # Drawers on wheels
    k.box((.70, 1.15, .98), (BACK + .62, y1 + .30, .46), "#1FA598", bevel=.05)
    for i in range(4):
        k.box((.03, 1.02, .19), (BACK + .985, y1 + .30, .13 + .225 * i), "#23B8A9", bevel=.015)
        k.box((.05, .46, .04), (BACK + 1.01, y1 + .30, .17 + .225 * i), steel, bevel=.01)
    # Tyres in the corner, and a cone
    for i in range(3):
        k.revolve([(.20, -.13), (.36, -.13), (.42, -.07), (.42, .07), (.36, .13), (.20, .13)], 18, "z", (BACK + .75 + .03 * i, y1 - .92, FLOOR + .14 + .27 * i), "#2B3242", closed=True)
    for r0, r1, z0, z1, c in ((.20, .155, .05, .20, "#FF7A1A"), (.155, .11, .20, .34, "#FFF8EA"), (.11, .05, .34, .56, "#FF7A1A")):
        k.revolve([(r0, z0), (r1, z1)] + ([(0, z1)] if z1 > .5 else []), 12, "z", (BACK + 1.15, 1.75, FLOOR), c)
    k.box((.46, .46, .05), (BACK + 1.15, 1.75, FLOOR + .03), "#2B3242", bevel=.01)

    # Two spare drills leaning beside the door, and a barrel of water
    for y in (-1.78,):
        k.revolve([(0, .02), (.05, .10), (.06, 1.5), (.13, 1.52), (.13, 1.70), (0, 1.72)], 10, "z", (BACK + .55, y, FLOOR), bands=[steel, steel, "#46536B", "#FFC02E", "#FFC02E"], rot=(0, -10, 0))
        p = [(BACK + .55 + (.05 + .12 * min(1, i / 9)) * math.cos(.7 * i), y + (.05 + .12 * min(1, i / 9)) * math.sin(.7 * i), FLOOR + .15 + .042 * i) for i in range(32)]
        k.tube(p, .035, 5, "#F2711C")

    # Lamps on cables, with their light
    for y in (-2.1, 0, 2.1):
        x, z = (-1.9 if y else -1.2), 3.62
        k.tube([(x, y, HIGH + .5), (x, y, z + .30)], .018, 5, "#1B2433")
        k.revolve([(.07, .30), (.10, .26), (.36, .04), (.38, 0)], 16, "z", (x, y, z), "#FFC02E")
        k.revolve([(0, .03), (.34, .03)], 16, "z", (x, y, z), "#FFF3C8", glow=True, lit=True, ao=False)
        k.revolve([(0, -.10), (.11, -.06), (.13, .03), (0, .08)], 10, "z", (x, y, z), "#FFFBE8", glow=True, lit=True, ao=False)
    for s in (1, -1):                                     # bunting of road pennants
        p = curve([(BACK + .2, s * 4.2, 3.95), (BACK + .2, s * 2.9, 3.62), (BACK + .2, s * 1.6, 3.90)], 6)
        k.tube(p, .012, 4, "#F4E9D2")
        for i, q in enumerate(p[1:-1]):
            k.prism([(-.11, 0), (.11, 0), (0, -.24)], .012, "x", tuple(q), ("#FFC02E", "#1FB5A6", "#EE4B3E", "#F4E9D2")[i % 4])
    return k.finish(ground=False, cull=False, ao=.45, ao_dist=.5, top=.05, grade=0, sharp=40)


def turntable():
    """Its top is the ground on which the machine stands."""
    k = Kit("SM_Garage_Turntable")
    n = 32
    k.revolve([(1.86, FLOOR), (1.86, -.03), (1.80, -.004), (1.60, -.004)], n, "z", bands=["#39455C", "#A9B4C6", "#A9B4C6"])
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), -.004)) for i in range(n)] for r in (1.60, 1.0, .45)]
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[-1])
    k.add(bm, lambda co, nn, f: rgb("#6E7B92") * ((1.0 if f % 2 else 1.07) if f < 64 else 1.12), outward=False, ao=False)
    for i in range(8):
        a = TAU * i / 8
        k.box((.10, .10, .012), (1.70 * math.cos(a), 1.70 * math.sin(a), .0), "#FFC02E", rot=(0, 0, math.degrees(a)), bevel=0, ao=False)
    for i in range(24):                                   # stripes on the rim
        a = TAU * i / 24
        if i % 2 == 0:
            k.box((.012, .24, .055), (1.862 * math.cos(a), 1.862 * math.sin(a), -.065), "#FFC02E", rot=(0, 0, math.degrees(a)), bevel=0, ao=False)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=40)


def guard():
    """Five shields that circle around the machine while a bumper is on board."""
    k = PaletteKit("SM_FX_Guard", 23)
    shape = [(0, .30), (.21, .22), (.21, -.02), (.13, -.18), (0, -.30), (-.13, -.18), (-.21, -.02), (-.21, .22)]
    for i in range(5):
        m = xf(rot=(0, 0, 72 * i)) @ xf((1.48, 0, 0))
        k.prism([(1.0 * y, 1.0 * z) for y, z in shape], .07, "x", (0, 0, 0), "light", bevel=.02, m=m)
        for dx in (.03, -.03):
            k.prism([(.76 * y, .76 * z) for y, z in shape], .03, "x", (dx, 0, 0), "paint1", m=m)
            k.prism([(y, z) for y, z in ((0, .15), (.10, .10), (.10, -.01), (0, -.14), (-.10, -.01), (-.10, .10))], .03, "x", (dx * 1.6, 0, 0), "accent", m=m)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=40)


def jet():
    """Arcs of water to both sides in front of the drills."""
    k = PaletteKit("SM_FX_Jet", 22)
    for s in (1, -1):
        for i, (far, high, ahead) in enumerate(((1.05, .52, .10), (1.35, .70, .42), (1.0, .44, .74))):
            p = curve([(0, s * .30, .42), (ahead * .4, s * (.30 + far * .40), high + .12), (ahead * .8, s * (.30 + far * .80), high * .72), (ahead, s * (.30 + far), .04)], 5)
            k.tube(p, taper(.040, .085, len(p)), 7, "water")
            k.tube([q + (p[0] - p[0]) + (q - p[0]) * .015 for q in p[2:-2]], [.024] * (len(p) - 4), 5, "foam", m=xf((0, 0, .062)))
            e = p[-1]
            for j in range(5):                             # splash where it lands
                a = TAU * j / 5
                k.revolve([(0, 0), (.045, .05), (0, .17)], 5, "z", (e.x + .13 * math.cos(a), e.y + .13 * math.sin(a), 0), "foam", rot=(-25 * math.sin(a), 25 * math.cos(a), 0))
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=70)


GROUPS = {
    "workshop": (lambda: [room(), turntable()], [9000, 700]),
    "powerups": (lambda: [guard(), jet()], [800, 2400]),
}
