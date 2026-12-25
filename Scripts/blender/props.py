"""Obstacles and collectibles, painted with palette slots. Units are metres.

Obstacles face the player, who comes from -X. Their collision sizes are in DA_RunBalance: nothing solid may stick out
far beyond them. Collectibles have their pivot in the middle, because they float.
"""
import math
import random

import bmesh
from mathutils import Vector

from kit import circle, drop_outline, rounded_rect, smoothstep, star_outline, xf
from pkit import TAU, PaletteKit, curve, side
from road import pillow

BOTH = (1, -1)
SIGNS, PIPES, BROKEN, VAN = 13, 14, 15, 10
STAR, BOTTLE, CROWN, TOOLBOX = 18, 19, 20, 21
JET, BUMPER, MAGNET = 22, 23, 24


# ---- obstacles -----------------------------------------------------------
def cone(k, loc, s=1.0, colors=("paint2", "light")):
    k.box((.40 * s, .40 * s, .055 * s), (loc[0], loc[1], .0275 * s), (colors[0], .8), bevel=.018, drop="-z")
    c, w = colors
    k.revolve([(.150 * s, .05 * s), (.145 * s, .08 * s), (.112 * s, .22 * s), (.114 * s, .225 * s), (.082 * s, .36 * s), (.080 * s, .365 * s), (.052 * s, .50 * s), (.042 * s, .545 * s), (.02 * s, .56 * s), (0, .56 * s)],
              14, "z", loc, bands=[c, c, w, w, w, c, c, c, c])


def post(k, loc, h=.62, r=.06):
    """Bollard with red and white bands and a lamp."""
    k.revolve([(.13, 0), (.13, .04), (.10, .065), (r, .08)], 12, "z", loc, "dark")
    n = 4
    k.revolve([(r, .07 + (h - .07) * i / n) for i in range(n + 1)], 10, "z", loc, bands=["paint1", "light"] * 2)
    k.revolve([(r * 1.25, h), (r * 1.3, h + .03), (r * 1.15, h + .035)], 10, "z", loc, "dark")
    k.revolve([(r * 1.2, h + .03), (r * 1.3, h + .08), (r * .9, h + .135), (0, h + .15)], 10, "z", loc, "amber", glow=True)


def pothole():
    """A deep dark hole between heaved slabs, fenced off with two posts and a tape so that it shows from far away."""
    k = PaletteKit("SM_Obs_Pothole", SIGNS)
    asphalt, fresh, earth = Vector((.43, .465, .57)), ("light", .78), ("extra", (.52, .36, .26))
    rnd = random.Random(4)
    n = 11
    cuts = [TAU * (i + rnd.uniform(-.18, .18)) / n for i in range(n)]
    cuts.append(cuts[0] + TAU)
    ex, ey = .80, .72
    at = lambda r, a, z: Vector((r * ex * math.cos(a), r * ey * math.sin(a), z))
    for a, b in zip(cuts, cuts[1:]):                        # slabs lifted around the hole
        g, m, up = .035, (a + b) / 2, rnd.uniform(.10, .19)
        r0, r1 = rnd.uniform(.60, .68), rnd.uniform(.98, 1.10)
        top = [at(r0, a + g, up), at(r0 * .95, m, up * 1.08), at(r0, b - g, up), at(r1, b - g, .012), at(r1, a + g, .012)]
        low = [p - Vector((0, 0, .07)) if p.z > .05 else Vector((p.x, p.y, .002)) for p in top]
        bm = bmesh.new()
        t, l = [bm.verts.new(p) for p in top], [bm.verts.new(p) for p in low]
        bm.faces.new(t)
        for i in range(5):
            bm.faces.new((l[i], l[(i + 1) % 5], t[(i + 1) % 5], t[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        if bm.faces[:][0].normal.z < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        tone = rnd.uniform(.9, 1.12)
        k.add(bm, lambda co, nn, f, tone=tone: ("extra", asphalt * tone) if nn.z > .6 else fresh, outward=False, flat=True)
    ring = lambda r, z, wob=0: [at(r * (1 + rnd.uniform(-wob, wob)), TAU * i / 18, z) for i in range(18)]
    k.loft([ring(1.0, .006), ring(.78, .008)], ("black", 1.2), caps=False, ao=False)         # cracks between the slabs
    rings = [ring(.80, .012), ring(.66, .040, .03), ring(.60, .036, .03), ring(.46, .030, .04), ring(.30, .026)]
    k.loft(rings, lambda co, nn, f: (("black", 1.0), fresh, (earth[0], Vector(earth[1])), ("black", 1.1))[f], caps=False, ao=False)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in ring(.30, .026)])
    k.add(bm, ("black", .5), outward=False, ao=False)
    for s in BOTH:
        post(k, (-.38, s * .66, 0))
        k.blob((.07, .06, .05), (rnd.uniform(-.2, .3), s * .28, .06), ("extra", (.62, .55, .50)), sub=0, noise=.15, seed=s + 3, flat=True)
    # tape between the posts, a little slack
    n = 10
    rings = []
    for i in range(n + 1):
        y = -.62 + 1.24 * i / n
        z = .47 - .07 * (1 - (y / .62) ** 2)
        rings.append([(-.385, y, z - .045), (-.375, y, z - .045), (-.375, y, z + .045), (-.385, y, z + .045)])
    k.loft(rings, lambda co, nn, f: "paint1" if f % 2 == 0 else "light")
    return k.finish(ao=.4, ao_dist=.2, top=.03, grade=0)


def barrier():
    k = PaletteKit("SM_Obs_Barrier", SIGNS)
    for z, h in ((.84, .32), (.42, .24)):
        k.stripes(2.06, h, .10, 7, h * .8, ["paint1", "light"], .03, m=xf((0, 0, z)))
    for y in (-.72, .72):
        k.hull([(.02, .13, .10, .09, .03), (.98, .11, .09, .06, .03)], "accent", axis="z", m=xf((0, y, 0)), round_end=0, seg=1)
        k.hull([(-.34, .20, .11, .055, .04), (.30, .20, .11, .055, .04)], "accent", m=xf((0, y, 0)), round_end=.03, seg=1)
        k.hull([(-.30, .30, .13, .15, .06), (-.10, .32, .16, .16, .07), (.02, .28, .12, .15, .05)], ("extra", (.80, .66, .46)), m=xf((0, y * .98, 0)), round_end=.04, seg=2)   # sandbag
        k.box((.030, .325, .05), (-.13, y * .98, .17), ("extra", (.62, .48, .32)), bevel=.0)
        k.lamp((-.02, y, 1.13), .10, "amber", rim="dark", n=12)
        k.revolve([(.10, 0), (.12, .02), (.09, .05), (0, .055)], 10, "x", (.02, y, 1.13), "dark")
    cone(k, (-.20, .12, 0), .92)
    return k.finish(ao=.45, ao_dist=.35, top=.05, grade=.12, sharp=42)


def pipes():
    """Clay pipes in a pile across two lanes. The straps and wedges show why they stay there."""
    k = PaletteKit("SM_Obs_Pipes", PIPES)
    r, half = .32, 2.18
    top = r + math.sqrt(3) * r
    for i, (x, z, c) in enumerate(((-r, r, "paint1"), (r, r, ("paint1", .90)), (0, top, "paint2"))):
        slot, t = c if isinstance(c, tuple) else (c, 1)
        c, dim = (slot, t), (slot, t * .82)
        p = [(0, -half + .55), (.215, -half + .55), (.235, -half + .015), (.25, -half), (r - .02, -half), (r, -half + .025), (r, -half + .30), (r - .012, -half + .33), (.283, -half + .37),
             (.283, half - .02), (.268, half), (.225, half), (.21, half - .02), (.20, half - .55), (0, half - .55)]
        b = ["black", ("dark", .8), "light", "light", "light", c, dim, dim, c, "light", "light", "light", ("dark", .8), "black"]
        if i == 1:
            p, b = [(q, -y) for q, y in reversed(p)], b[::-1]
        k.revolve(p, 14, "y", (x, 0, z), bands=b)
        for y in (-.75, .45):                               # shallow rings along the pipe
            k.revolve([(.284, y - .035), (.296, y - .02), (.296, y + .02), (.284, y + .035)], 14, "y", (x, 0, z), dim)
    for y in (-1.25, 1.25):
        # steel strap around all three
        pts = []
        for cx, cz, a0, a1 in ((r, r, -90, 30), (0, top, 30, 150), (-r, r, 150, 270)):
            pts += [(cx + (r - .025) * math.cos(math.radians(a0 + (a1 - a0) * j / 4)), y, cz + (r - .025) * math.sin(math.radians(a0 + (a1 - a0) * j / 4))) for j in range(5)]
        rings = [[(x * q + 0, yy, r * .9 + (z - r * .9) * q) for q, yy in ((.985, y - .05), (1.02, y - .05), (1.02, y + .05), (.985, y + .05))] for x, y, z in pts]
        k.loft(rings, ("dark", 1.3), caps=False)
        k.box((.07, .13, .07), (-.30, y, top - .12), "accent", (0, -30, 0), bevel=.012)
        for s in BOTH:                                      # wedges
            k.prism([(0, 0), (.26, 0), (.26, .05), (.02, .24)], .24, "y", (s * .40, y, 0), "extra", (0, 0, 0 if s > 0 else 180), bevel=.012)
    # warning boards on the side that faces the player
    for y in (-.62, .62):
        k.box((.02, .52, .26), (-.655, y, .34), "light", bevel=.02)
        k.stripes(.46, .20, .02, 5, .15, ["accent", "black"], .004, m=xf((-.668, y, .34)))
    return k.finish(ao=.5, ao_dist=.5, top=.06, grade=.12, sharp=40)


def van():
    """A parked road worker's van. Its back faces the player."""
    k = PaletteKit("SM_Obs_Van", VAN)
    k.hull([(-2.05, 1.70, 1.48, 1.12, .17), (-1.7, 1.76, 1.54, 1.13, .19), (.52, 1.76, 1.54, 1.13, .19), (.78, 1.74, 1.46, 1.09, .19), (1.28, 1.72, .84, .78, .17), (1.80, 1.68, .74, .73, .16), (2.05, 1.56, .56, .66, .14)],
           "paint1", round_end=.07, seg=3)
    k.hull([(-1.72, 1.50, .06, 1.905, .03), (.42, 1.50, .06, 1.905, .03)], "light", round_end=.025, seg=2)
    k.box((3.90, 1.66, .16), (0, 0, .36), "dark", bevel=.04)
    # roof rack with a ladder: a shape that only a van has
    for s in BOTH:
        k.tube([(-1.62, s * .60, 2.02), (.32, s * .60, 2.02)], .028, 5, "steel")
        for x in (-1.45, -.65, .15):
            k.tube([(x, s * .60, 1.92), (x, s * .60, 2.02)], .022, 4, "steel", caps=False)
        k.tube([(-1.80, .10 + s * .19, 2.07), (.40, .10 + s * .19, 2.07)], .030, 5, "accent")
    for i in range(7):
        k.tube([(-1.62 + .32 * i, -.09, 2.07), (-1.62 + .32 * i, .29, 2.07)], .020, 4, "accent", caps=False)
    for x in (-1.45, -.65, .15):
        k.tube([(x, -.60, 2.02), (x, .60, 2.02)], .020, 4, "steel", caps=False)
    k.hull([(-1.60, .16, .13, 2.10, .06), (.10, .16, .13, 2.10, .06)], "paint2", m=xf((0, -.36, 0)), round_end=.03, seg=2)      # tube for tools
    # back: doors, windows, warning stripes, lamps, bumper
    for s in BOTH:
        k.prism(rounded_rect(.72, 1.14, .10, 3), .05, "x", (-2.045, s * .375, 1.17), ("paint1", 1.10), rot=(0, 1, 0), bevel=.018, seg=2, drop="+x")
        k.prism(rounded_rect(.54, .42, .09, 3), .035, "x", (-2.070, s * .37, 1.45), "glass", bevel=.010, drop="+x")
        k.prism([(-.10, -.17), (-.01, -.17), (.11, .17), (.02, .17)], .006, "x", (-2.089, s * .37, 1.45), ("paint1", (.55, .85, 1.1)), drop="+x")
        k.prism(rounded_rect(.05, .18, .02, 2), .05, "x", (-2.085, s * .07, 1.05), "steel", bevel=.012, drop="+x")
        k.lamp((-2.045, s * .795, 1.02), .085, "red", rim="light", n=12)
        k.lamp((-2.045, s * .795, .76), .065, "amber", rim="light", n=10)
        k.lamp((2.02, s * .60, .78), .115, "lamp", (0, 0, 0), "light", n=10)
        m = side(s)
        # flank: window, sliding door, stripe, sign
        k.prism([(.18, 1.14), (.98, 1.14), (1.04, 1.18), (.76, 1.62), (.66, 1.68), (.18, 1.68), (.12, 1.62), (.12, 1.20)], .03, "y", (0, .878, 0), "glass", bevel=.010, m=m)
        k.box((3.60, .025, .12), (-.08, .886, .86), "accent", bevel=.010, m=m)
        k.box((3.60, .025, .035), (-.08, .886, .76), "light", bevel=.008, m=m)
        k.prism(rounded_rect(.92, .50, .12, 3), .02, "y", (-.95, .885, 1.36), "light", bevel=.008, m=m)
        k.prism(drop_outline(.13, 12), .02, "y", (-.95, .90, 1.31), "accent", m=m)
        k.hull([(1.10, .12, .10, 0, .03), (1.36, .12, .10, 0, .03)], "dark", axis="z", m=m @ xf((1.00, .95, 0)), round_end=.02, seg=2)
        for x in (-1.26, 1.24):
            k.fender((x, .74, .36), .425, .17, -4, 184, "paint2", .05, 11, lip=None, m=m)
            pts = [(.43 * math.cos(math.pi * i / 10), .43 * math.sin(math.pi * i / 10)) for i in range(11)]
            k.prism(pts, .012, "y", (x, .879, .36), "black", m=m)
            k.revolve([(.30, 0), (.355, .03), (.36, .17), (.33, .205), (.235, .205), (.215, .165), (.10, .16), (.08, .20), (0, .205)], 13, "z", m=m @ xf((x, .72, .36), (-90, 0, 0)),
                      bands=["rubber"] * 4 + ["light", "light", "accent", "accent"])
    hazard = ["accent", "dark"]
    k.stripes(1.50, .20, .03, 9, .20, hazard, .008, m=xf((-2.075, 0, .665)))
    k.hull([(-.86, .17, .22, 0, .06), (.86, .17, .22, 0, .06)], ("light", .92), m=xf((-2.03, 0, .43), (0, 0, 90)), round_end=.04, seg=2)
    k.hull([(-.84, .17, .20, 0, .06), (.84, .17, .20, 0, .06)], ("light", .92), m=xf((2.03, 0, .43), (0, 0, 90)), round_end=.04, seg=2)
    k.box((.02, .42, .12), (-2.125, 0, .45), "amber", bevel=.012)
    k.prism([(-.72, -.29), (.72, -.29), (.64, .29), (-.64, .29)], .03, "x", (1.075, 0, 1.33), "glass", rot=(0, -51, 0), bevel=.012)
    # beacons at the back corners of the roof
    for s in BOTH:
        k.revolve([(.10, 1.88), (.105, 1.92), (.085, 1.94)], 12, "z", (-1.86, s * .58, 0), "dark")
        k.revolve([(.078, 1.93), (.08, 2.00), (.055, 2.045), (0, 2.055)], 12, "z", (-1.86, s * .58, 0), "amber", glow=True)
    return k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12, sharp=40)


# ---- collectibles --------------------------------------------------------
def gem(k, r, color, m, n=6):
    k.revolve([(r, -.01), (r, .01), (r * .62, r * .55), (0, r * .62)], n, "z", m=m, flat=True, bands=[color, color, (color, 1.15)])


def star():
    """Thick star with a raised, lighter star on both faces."""
    k = PaletteKit("SM_Star", STAR)
    pts = [(y, z + .02) for y, z in star_outline(.44, .265, 3)]
    n = len(pts)
    layers = [(-.13, .82), (-.085, .97), (0, 1.0), (.085, .97), (.13, .82)]
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    rings = [[bm.verts.new((x, p[0] * s, p[1] * s)) for p in pts] for x, s in layers]
    for t, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))[tag] = t
    for ring, x, up in ((rings[0], -.125, False), (rings[-1], .125, True)):
        c = bm.verts.new((x, 0, .02))
        for i in range(n):
            q = (ring[i], ring[(i + 1) % n], c)
            bm.faces.new(q if not up else q[::-1])[tag] = 9
    k.add(bm, lambda co, nn, t: "paint2" if t in (1, 2) else "paint1")
    small = [(y * .56, z * .56 + .02) for y, z in star_outline(.44, .265, 3)]
    for s in BOTH:
        k.loft([[(s * .118, y, z) for y, z in small], [(s * .160, y * .88, .02 + (z - .02) * .88) for y, z in small]], "accent")
    return k.finish(ground=False, cull=False, ao=0, top=.06, grade=.10, sharp=35)


def bottle():
    """Sports bottle: a blue body, white cap and a drop on its label."""
    k = PaletteKit("SM_Bottle", BOTTLE)
    k.revolve([(0, -.52), (.17, -.52), (.215, -.485), (.23, -.44), (.23, -.24), (.205, -.20), (.205, -.17), (.23, -.13), (.23, .14), (.215, .21), (.165, .29), (.10, .335), (.10, .36)], 14, "z",
              bands=["paint2", "paint2", "paint2", ("paint1", .92), "paint2", "paint2", "paint2", "light", ("paint1", 1.05), "accent", "accent", "accent"])
    k.revolve([(.125, .345), (.135, .355), (.135, .44), (.115, .465), (.07, .475), (.07, .52), (.055, .545), (0, .55)], 12, "z", bands=["light", "light", "light", "light", "paint2", "light", "light"])
    for i in range(4):
        a = 45 + 90 * i
        k.prism(drop_outline(.082, 8), .03, "x", m=xf(rot=(0, 0, a)) @ xf((.228, 0, -.03)), color="paint1", drop="-x")
        k.box((.02, .035, .15), (0, 0, 0), "accent", bevel=.008, m=xf(rot=(0, 0, a + 45)) @ xf((.227, 0, -.34)))          # painted shine
    return k.finish(ground=False, ao=.25, ao_dist=.1, top=.05, grade=.05, sharp=40)


def crown():
    """Five points with balls, gems on the band, and a dark red cushion. For the later unlocking system; not used yet."""
    k = PaletteKit("SM_Crown", CROWN)
    n, r = 40, .36
    k.revolve([(r - .03, -.27), (r + .035, -.27), (r + .05, -.24), (r + .05, -.13), (r + .035, -.10), (r - .03, -.10)], 30, "z", color="paint2", closed=True)
    k.revolve([(r + .045, -.205), (r + .062, -.20), (r + .062, -.17), (r + .045, -.165)], 30, "z", color="paint1")
    rings = [[], [], [], []]
    for i in range(n):
        a = TAU * i / n
        u = abs(((i / n * 5) % 1) - .5) * 2                 # 1 at a point, 0 between two
        z = .02 + .30 * u ** 1.35
        lean = 1 + .20 * (z + .1)
        for ring, (q, h) in zip(rings, ((r + .02, -.11), ((r + .025) * lean, z), ((r - .025) * lean, z), (r - .025, -.11))):
            ring.append((q * math.cos(a), q * math.sin(a), h))
    k.loft(rings, "paint1", caps=False)
    k.revolve([(r - .02, -.12), (r - .05, .02), (r * .55, .09), (0, .11)], 20, "z", color="extra")
    for i in range(5):
        a = TAU * i / 5
        q = r * (1 + .20 * .42)
        k.blob(.062, (q * math.cos(a), q * math.sin(a), .345), "accent" if i % 2 else "light", sub=1)
        for j, c in ((0, "accent"), (.5, "light")):
            b = 360 * (i + j) / 5
            gem(k, .055 if j == 0 else .036, c, xf(rot=(0, 0, b)) @ xf((r + .052, 0, -.185), (0, 90, 0)))
    return k.finish(ground=False, ao=.35, ao_dist=.2, top=.05, grade=.08, sharp=38)


def toolbox():
    """Red toolbox with a spanner sign, for the revival."""
    k = PaletteKit("SM_Toolbox", TOOLBOX)
    k.hull([(-.42, .40, .30, -.14, .05), (.42, .40, .30, -.14, .05)], "paint1", m=xf(rot=(0, 0, 90)), round_end=.035, seg=1)
    k.box((.43, .88, .055), (0, 0, .015), "light", bevel=.015)
    lid = [(-.205, .04), (.205, .04), (.205, .10), (.12, .215), (-.12, .215), (-.205, .10)]
    k.prism(lid, .86, "y", color="paint1", bevel=.03, drop="-z")
    k.tube([(0, -.24, .20), (0, -.235, .31), (0, -.20, .355), (0, -.13, .372), (0, .13, .372), (0, .20, .355), (0, .235, .31), (0, .24, .20)], .036, 7, "dark", caps=False)
    for s in BOTH:
        k.box((.09, .09, .05), (0, s * .24, .225), "steel", bevel=.015, drop="-z")
        k.box((.42, .05, .30), (0, s * .405, -.14), "paint2", bevel=.02)
        for q in BOTH:
            k.box((.05, .09, .13), (q * .215, s * .30, .01), "steel", bevel=.015)
    # spanner on both sides
    shape = [(.24, .045), (.175, .040), (.175, -.040), (.24, -.045), (.205, -.095), (.13, -.095), (.085, -.045), (-.085, -.045), (-.13, -.095), (-.205, -.095), (-.24, -.045), (-.175, -.040), (-.175, .040),
             (-.24, .045), (-.205, .095), (-.13, .095), (-.085, .045), (.085, .045), (.13, .095), (.205, .095)]
    for s in BOTH:
        k.prism(shape, .022, "x", (s * .205, 0, -.145), "light", rot=(24, 0, 0), bevel=0, drop="-x" if s > 0 else "+x")
    return k.finish(ground=False, ao=.4, ao_dist=.2, top=.05, grade=.10, sharp=40)


# ---- pick-ups --------------------------------------------------------------
def fat_ring(k, big, small, n, m, color, a0=0.0, a1=360.0, bulge=lambda t: 1.0, tilt=None, **kw):
    """Round bar bent round the X axis, from angle a0 to a1. bulge(t) scales it along the way."""
    closed = a1 - a0 >= 360
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    rings = []
    for i in range(n if closed else n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        r = small * bulge(t)
        rings.append([bm.verts.new((r * 1.12 * math.cos(TAU * (j + .5) / m), (big + r * math.sin(TAU * (j + .5) / m)) * math.cos(a), (big + r * math.sin(TAU * (j + .5) / m)) * math.sin(a))) for j in range(m)])
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for j in range(m):
            bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))[tag] = i
    if not closed:
        bm.faces.new(rings[0])[tag] = 0
        bm.faces.new(rings[-1])[tag] = n - 1
    k.add(bm, color, **kw)


def pickup_jet():
    """Water jet: a chunky white nozzle that throws up a fan of water with round drops at its tips."""
    k = PaletteKit("SM_Pickup_Jet", JET)
    k.base = xf((0, 0, -.05), scale=(.90, .92, .88))
    at = (0, 0, -.12)
    k.revolve([(0, -.38), (.10, -.38), (.125, -.35), (.125, -.24), (.175, -.22), (.19, -.19), (.19, -.10), (.165, -.07), (.13, .02), (.155, .05), (.155, .11), (.12, .13), (.06, .10)], 12, "z", at,
              bands=["accent", "accent", "accent", "paint1", "paint1", "paint1", "paint1", "paint2", "paint2", "accent", "accent", "accent"])
    for i in range(6):                              # ribs of the grip ring
        a = 30 + 60 * i
        k.box((.035, .06, .10), (.19, 0, -.145), ("paint1", .82), bevel=.012, m=xf(at, (0, 0, a)), drop="-x")
    for i, (a, far, w) in enumerate(((-52, .40, .066), (-27, .53, .080), (0, .60, .092), (27, .53, .080), (52, .40, .066))):
        m = xf((0, 0, .0), (a, 0, 0))
        prof = [(.028, .0), (w * .62, far * .45), (w, far * .80), (w * .92, far * .93), (w * .5, far * 1.02), (0, far * 1.05)]
        k.revolve(prof, 8, "z", m=m, bands=["foam", "water", "water", ("water", 1.05), "light"], scale=(1.15, 1, 1))
    return k.finish(ground=False, ao=.25, ao_dist=.12, top=.05, grade=.04, sharp=50)


def pickup_bumper():
    """Protection: a fat rubber ring of soft cushions with teal straps."""
    k = PaletteKit("SM_Pickup_Bumper", BUMPER)
    n, parts = 24, 4
    fat_ring(k, .315, .150, n, 9, lambda co, nn, i: "paint1", bulge=lambda t: .90 + .14 * abs(math.sin(math.pi * parts * t)) ** .7)
    for i in range(parts):
        a = 360 * i / parts
        fat_ring(k, .315, .152, 2, 9, "accent", a - 10, a + 10)
        for d in (-12, 12):
            fat_ring(k, .315, .148, 1, 9, "light", a + d - 2.6, a + d + 2.6)
    return k.finish(ground=False, ao=.2, ao_dist=.12, top=.05, grade=.06, sharp=60)


def pickup_magnet():
    """A horseshoe magnet with light tips, and two sparks between them."""
    k = PaletteKit("SM_Pickup_Magnet", MAGNET)
    turn = xf(rot=(-14, 0, 0))
    r_in, r_out, d = .165, .405, .115
    path = [(-1, .44), (-1, .20), (-1, .0)] + [(None, math.radians(a)) for a in range(205, 340, 22)] + [(1, .0), (1, .20), (1, .44)]
    rings = []
    for side_, v in path:
        c = .028
        sec = [(r_in, -d + c), (r_in, d - c), (r_in + c, d), (r_out - c, d), (r_out, d - c), (r_out, -d + c), (r_out - c, -d), (r_in + c, -d)]
        if side_ is None:
            rings.append([(x, r * math.cos(v), r * math.sin(v) - .06) for r, x in sec])
        else:
            rings.append([(x, side_ * r, v - .06) for r, x in sec])
    last = len(rings) - 2
    k.loft(rings, lambda co, nn, i: "light" if i in (0, last) else "paint1" if abs(nn.x) > .5 or nn.z < 0 else "paint2", m=turn)
    for s in BOTH:                                  # a dark-violet band under each tip
        k.box((d * 2 + .03, r_out - r_in + .03, .05), (0, s * (r_in + r_out) / 2, .14), ("paint2", .85), bevel=.012, m=turn)
    bolt = [(-.035, .15), (.055, .15), (.015, .035), (.065, .035), (-.045, -.15), (-.015, -.015), (-.065, -.015)]
    k.prism(bolt, .07, "x", (0, 0, .31), "accent", bevel=.010, m=turn)
    return k.finish(ground=False, ao=.3, ao_dist=.15, top=.05, grade=.05, sharp=40)


GROUPS = {
    "obstacles": (lambda: [pothole(), barrier(), pipes(), van()], [950, 1550, 2100, 4400]),
    "collectibles": (lambda: [star(), bottle(), crown(), toolbox()], [360, 720, 1700, 900]),
    "pickups": (lambda: [pickup_jet(), pickup_bumper(), pickup_magnet()], [900, 900, 900]),
}
