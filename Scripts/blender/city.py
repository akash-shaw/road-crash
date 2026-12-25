"""Modern City: an avenue between shops, brick blocks and glass towers. Cool asphalt and glass, warm brick and awnings.

Buildings show windows to the player (-X) and to the road on both sides, so they fit left and right without a turn. Some of
their windows are lit at night. Red belongs to danger: cars, awnings and signs use other colours.
"""
from env import *
from farm import upright
from foliage import crown, trunk
from pkit import PaletteKit, side
from props import cone

H = terrain.city
PAVING, PAVING_LIGHT, PAVING_DARK = "#B9BEC8", "#CDD1D8", "#9299A8"
ASPHALT, KERB = "#666E80", "#D9DCE0"
STEEL, STEEL_DARK, NAVY = "#8C95A5", "#4B5364", "#33425E"
GLASS, GLASS_LIGHT, GLASS_DARK = "#5E93B5", "#9CC9DD", "#3D6786"
BRICK, BRICK_DARK, CREAM, SANDSTONE = "#C27A5A", "#9A5943", "#F3E7D0", "#DEC39C"
TEAL, MUSTARD, PLUM, LEAF, CORAL = "#2F9E98", "#E0A53A", "#7C5C9E", "#5E9A5C", "#EE8E72"
WOOD = "#A9764C"


# ---- road and ground --------------------------------------------------------
def on_road(k, rnd, style):
    """Zebra crossing, drains and covers. Everything stays flat and grey, so nothing looks like an obstacle."""
    if style == "B":
        for i in range(12):
            y = -3.9 + .71 * i
            quad(k, [(12.6, y, .006), (15.6, y, .006), (15.6, y + .36, .006), (12.6, y + .36, .006)], "#DDE1E6")
        for x in (11.9, 16.3):
            quad(k, [(x - .14, -4.1, .006), (x + .14, -4.1, .006), (x + .14, 4.1, .006), (x - .14, 4.1, .006)], "#DDE1E6")
    for x, y in {"A": ((7, 2.4), (21, -.1)), "B": ((5, -2.5), (23, 2.5)), "C": ((9, 0), (16, -2.6), (25, 2.4))}[style]:
        pts = [(x + .42 * math.cos(TAU * i / 10), y + .42 * math.sin(TAU * i / 10)) for i in range(10)]
        road.decal(k, pts, "#545B6B", .005)
        road.decal(k, [(x + (p - x) * .74, y + (q - y) * .74) for p, q in pts], "#6B7385", .007)
    for x in (3, 18):
        for s in (1, -1):
            quad(k, [(x, s * 4.30, .008), (x + .9, s * 4.30, .008), (x + .9, s * 4.02, .008), (x, s * 4.02, .008)][::-s], "#4C5362")
    if style != "B":
        for s in (1, -1):               # joint in the asphalt
            road.ribbon(k, [(2, s * 3.7), (15, s * 3.72), (28, s * 3.7)], .07, "#596072", .004)


ROAD = dict(asphalt=ASPHALT, line="#F4F4F0", edge="#A7ADBA", gravel="#A9AFBC", gravel_dry="#8E95A5", stones=("#A7ADBA", "#C6CAD2"), wear=.9,
            bed=("#7C6A60", "#6D5C54", "#5B4C48", "#403738", "#26242B", "#B8AFA6", "#7E8391"), bite=("#4C4040", "#8A776A"), slab=("#959CAC", "#6A7284"), clods=("#857266", "#B0A79E"), pebbles=("#C6CAD2", "#8E95A5"),
            rubble=dict(A=("#9AA1B0", "#747C8E", "#586072"), B=("#8A8F9B", "#B5B9C2", "#D3D6DB"), C=("#4C4040", "#7C6A60", "#A39488"), D=("#C27A5A", "#A9604A", "#7F4636")),
            gully=False, extra=on_road)
YS = [4.4, 4.60, 4.76, 6.0, 7.4, 8.8, 14, 24, 40, 60]


def tone(x, y):
    a = abs(y)
    if a < 4.7:
        return KERB
    t = .5 + .25 * math.sin(TAU * x / 30 * 3 + a) + .2 * math.sin(TAU * x / 30 * 7 + a * 2)
    c = mix(PAVING, PAVING_LIGHT, t)
    return c if a < 9 else mix(c, PAVING_DARK, .45)


def slabs(k):
    """Joints of the paving."""
    for s in (1, -1):
        for i in range(12):
            x = 1.25 + 2.5 * i
            quad(k, [(x - .03, s * 4.8, .158), (x + .03, s * 4.8, .158), (x + .03, s * 8.6, .158), (x - .03, s * 8.6, .158)][::s], PAVING_DARK)
        quad(k, [(0, s * 6.55, .157), (30, s * 6.55, .157), (30, s * 6.61, .157), (0, s * 6.61, .157)][::s], PAVING_DARK)


def ground_walk():
    return ground("SM_City_Ground_Walk", H, tone, YS, slabs)


def ground_bay():
    """Parking bays at the kerb."""
    def bays(k):
        for s in (1, -1):
            quad(k, [(1.5, s * 4.80, .160), (28.5, s * 4.80, .160), (27.0, s * 7.15, .160), (3.0, s * 7.15, .160)][::s], "#737B8D")
            for i in range(5):
                x = 3.2 + 5.9 * i
                quad(k, [(x - .06, s * 4.85, .166), (x + .06, s * 4.85, .166), (x + .06, s * 7.1, .166), (x - .06, s * 7.1, .166)][::s], "#E6E8EA")
            for i in range(12):
                x = 1.25 + 2.5 * i
                quad(k, [(x - .03, s * 7.2, .158), (x + .03, s * 7.2, .158), (x + .03, s * 8.8, .158), (x - .03, s * 8.8, .158)][::s], PAVING_DARK)
    return ground("SM_City_Ground_Bay", H, tone, YS, bays)


def ground_park():
    """Lawns behind a low edge, and a path."""
    def lawn(k):
        slabs(k)
        for s in (1, -1):
            for x0, x1 in ((.8, 12.4), (17.6, 29.2)):
                k.box((x1 - x0, 13.4, .30), ((x0 + x1) / 2, s * 15.6, .20), lambda co, nn, f: mix("#6E9E4E", "#9CC466", .5 + .5 * math.sin(co.x + co.y * .4)) if nn.z > .5 else KERB, bevel=0, drop="-z")
                n = 4
                bm = bmesh.new()
                grid = [[bm.verts.new((x0 + .3 + (x1 - x0 - .6) * i / n, s * (9.2 + 12.8 * j / n), .36)) for j in range(n + 1)] for i in range(n + 1)]
                for i in range(n):
                    for j in range(n):
                        q = (grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])
                        bm.faces.new(q if s > 0 else q[::-1])
                k.add(bm, lambda co, nn, f: mix("#6E9E4E", "#A6CB6C", .5 + .28 * math.sin(co.x * 1.1) + .22 * math.sin(co.y * .9 + co.x * .4)), outward=False)
    return ground("SM_City_Ground_Park", H, tone, YS, lawn)


# ---- facades -------------------------------------------------------------------
class Block:
    """A building body whose storeys get windows on the three sides that are seen."""

    def __init__(self, k, D, W, at=(0, 0), seed=1):
        self.k, self.D, self.W, self.at, self.rnd = k, D, W, at, random.Random(seed)

    def body(self, z0, z1, color, grow=0.0, bevel=0.0):
        self.k.box((self.D + 2 * grow, self.W + 2 * grow, z1 - z0), (*self.at, (z0 + z1) / 2), color, bevel=bevel, drop="-z")

    def panel(self, face_, along, z, w, h, color, out=.03, **kw):
        """An upright rectangle on one side: front, left (+y) or right (-y)."""
        x0, y0 = self.at
        a, b = along - w / 2, along + w / 2
        if face_ == "front":
            x = x0 - self.D / 2 - out
            pts = [(x, y0 + a, z), (x, y0 + a, z + h), (x, y0 + b, z + h), (x, y0 + b, z)]
        else:
            s = 1 if face_ == "left" else -1
            y = y0 + s * (self.W / 2 + out)
            pts = [(x0 + a, y, z), (x0 + a, y, z + h), (x0 + b, y, z + h), (x0 + b, y, z)]
            pts = pts if s > 0 else pts[::-1]
        quad(self.k, pts, color, **kw)

    def sides(self):
        return (("front", self.W), ("left", self.D), ("right", self.D))

    def windows(self, z0, floors, fh, every, w, h, frame=CREAM, glass=(GLASS_DARK, GLASS), share=.38, sill=.7, margin=.9):
        for face_, L in self.sides():
            n = max(1, int((L - margin) / every))
            for f in range(floors):
                z = z0 + f * fh + sill
                for i in range(n):
                    a = (i - (n - 1) / 2) * every
                    lit_ = self.rnd.random() < share
                    if frame:
                        self.panel(face_, a, z - .10, w + .22, h + .20, frame, .02)
                    self.panel(face_, a, z, w, h, mix(*glass, self.rnd.random()) if not lit_ else mix(glass[1], "#FFE7B0", .35), .045, lit=lit_, ao=False)

    def bands(self, z0, floors, fh, h, color, glass=(GLASS_DARK, GLASS), cells=1.5, share=.30):
        """Ribbon windows of an office block, cut into cells of which some are lit."""
        for face_, L in self.sides():
            n = max(2, int((L - .5) / cells))
            w = (L - .5) / n
            for f in range(floors):
                z = z0 + f * fh
                for i in range(n):
                    a = (i + .5) * w - (L - .5) / 2
                    lit_ = self.rnd.random() < share
                    self.panel(face_, a, z, w - .10, h, mix(*glass, .15 + .7 * smoothstep(0, floors, f) + .15 * self.rnd.random()) if not lit_ else mix(glass[1], "#FFE7B0", .30), .03, lit=lit_, ao=False)

    def shop(self, h, colors, awnings, frame=NAVY, awning=1.15):
        """Shop windows on the ground floor with striped awnings."""
        for face_, L in self.sides():
            n = 2 if L > 7 else 1
            w = (L - .8) / n
            for i in range(n):
                a = (i + .5) * w - (L - .8) / 2
                self.panel(face_, a, .15, w - .2, h - .5, frame, .03)
                self.panel(face_, a - w * .14, .55, w * .58, h - 1.25, "#FFE3A8", .06, lit=True, ao=False)
                self.panel(face_, a + w * .33, .18, w * .20, h - .95, colors[i % len(colors)], .06)
                self.awning(face_, a, w - .3, h - .42, awning, awnings[i % len(awnings)])

    def awning(self, face_, a, w, z, out, color):
        n = max(4, int(w / .55))
        x0, y0 = self.at
        for i in range(n):
            p, q = a - w / 2 + w * i / n, a - w / 2 + w * (i + 1) / n
            c = color if i % 2 else CREAM
            if face_ == "front":
                x = x0 - self.D / 2
                quads = [[(x - out, y0 + p, z - .50), (x, y0 + p, z), (x, y0 + q, z), (x - out, y0 + q, z - .50)], [(x - out, y0 + p, z - .72), (x - out, y0 + p, z - .50), (x - out, y0 + q, z - .50), (x - out, y0 + q, z - .72)]]
            else:
                s = 1 if face_ == "left" else -1
                y = y0 + s * self.W / 2
                quads = [[(x0 + p, y + s * out, z - .50), (x0 + p, y, z), (x0 + q, y, z), (x0 + q, y + s * out, z - .50)][::-s], [(x0 + p, y + s * out, z - .72), (x0 + p, y + s * out, z - .50), (x0 + q, y + s * out, z - .50), (x0 + q, y + s * out, z - .72)][::s]]
            for pts in quads:
                quad(self.k, pts, c)
            quad(self.k, quads[0][::-1], "#8B8F98")

    def ledge(self, z, h, color, out=.14):
        self.k.box((self.D + 2 * out, self.W + 2 * out, h), (*self.at, z + h / 2), color, bevel=0)


def clutter(k, z, places):
    """Things on a roof: boxes of air conditioning."""
    for x, y, s in places:
        k.box((1.1 * s, 1.4 * s, .8 * s), (x, y, z + .4 * s), "#AEB4BF", bevel=0, drop="-z")
        k.box((.7 * s, .9 * s, .06), (x, y, z + .82 * s), STEEL_DARK, bevel=0, drop="-z")


def wall(low, high, z1=6):
    return lambda co, nn, f: mix(low, high, smoothstep(0, z1, co.z))


def brick():
    """Five storeys of brick, shops below, a water tank on the roof and a fire escape."""
    k = Kit("SM_City_Brick")
    b = Block(k, 10.5, 9.0, seed=3)
    b.body(-.2, 17.4, wall(BRICK_DARK, BRICK))
    b.shop(3.7, (TEAL, WOOD), (TEAL, MUSTARD))
    b.ledge(3.75, .28, CREAM)
    b.windows(4.0, 4, 3.15, 1.75, .95, 1.55)
    b.ledge(16.6, .30, CREAM, .22)
    b.ledge(17.3, .22, CREAM, .30)
    for z in (7.0, 10.15, 13.3):            # fire escape
        k.box((1.0, 3.2, .08), (-5.8, 1.2, z), STEEL_DARK, bevel=0)
        k.box((.05, 3.2, .06), (-6.3, 1.2, z + .9), STEEL_DARK, bevel=0)
        for y in (-.35, 1.2, 2.75):
            k.box((.05, .05, .9), (-6.3, y, z + .45), STEEL_DARK, bevel=0, drop="-z +z")
        k.box((.35, 3.6, .07), (-5.95, 1.2, z - 1.55), STEEL_DARK, (-41, 0, 0), bevel=0)
    for x in (-.7, .7):
        for y in (-.7, .7):
            k.box((.14, .14, 1.4), (2 + x, -1.5 + y, 18.1), STEEL_DARK, bevel=0, drop="-z +z")
    k.revolve([(1.25, 18.8), (1.3, 20.8), (1.45, 20.8), (0, 21.9)], 10, "z", (2, -1.5, 0), bands=["#A9764C", "#7E5638", "#7E5638"])
    clutter(k, 17.5, ((-2.5, 2.2, 1),))
    return done(k, ao_dist=1.1, ao=.35)


def corner():
    """Cream building of the thirties: rounded front, stripes and a tower with a clock."""
    k = Kit("SM_City_Corner")
    b = Block(k, 9.5, 9.0, seed=5)
    b.body(-.2, 13.6, wall("#D9C7A8", CREAM))
    b.shop(3.7, (PLUM, TEAL), (PLUM,), "#4A3A5E")
    b.ledge(3.75, .30, "#C9A86E")
    b.windows(4.1, 3, 3.1, 1.9, 1.05, 1.6, "#C9A86E")
    for z in (7.0, 10.1, 13.2):
        b.ledge(z, .16, "#C9A86E", .12)
    b.ledge(13.6, .5, CREAM, .10)
    k.box((3.2, 3.2, 6.0), (-2.9, 0, 16.4), wall("#D9C7A8", CREAM), bevel=.12, drop="-z")
    k.box((3.6, 3.6, .3), (-2.9, 0, 19.3), "#C9A86E", bevel=0)
    k.revolve([(2.1, 19.45), (1.5, 20.7), (.6, 21.5), (.1, 23.4), (0, 23.5)], 8, "z", (-2.9, 0, 0), TEAL, phase=.5)
    for d, m in (("x", xf((-4.54, 0, 17.6))),):
        k.revolve([(1.12, 0), (1.12, .10), (.96, .12), (0, .12)], 16, "x", (-4.5, 0, 17.6), rot=(0, 0, 180), bands=["#C9A86E", "#C9A86E", "#FFF3D0"], lit=True, ao=False)
        k.box((.04, .09, .62), (-4.65, 0, 17.9), NAVY, bevel=0, ao=False)
        k.box((.04, .50, .09), (-4.65, .22, 17.6), NAVY, bevel=0, ao=False)
    clutter(k, 14.1, ((2.2, 2.2, 1.1), (2.6, -1.8, .9)))
    return done(k, ao_dist=1.1, ao=.35)


def office():
    """Glass tower with a stepped top."""
    k = Kit("SM_City_Office")
    b = Block(k, 10.0, 9.6, seed=7)
    b.body(-.2, 26.0, wall("#7E8CA2", "#B9C6D6", 20))
    b.panel("front", 0, .2, 8.4, 3.2, "#FFE3A8", .05, lit=True, ao=False)
    for s in ("left", "right"):
        b.panel(s, 0, .2, 8.8, 3.2, mix(GLASS, "#FFE7B0", .2), .05, lit=True, ao=False)
    k.box((2.0, 4.2, .28), (-5.7, 0, 3.55), NAVY, bevel=.04)
    b.ledge(3.65, .35, NAVY)
    b.bands(4.5, 8, 2.65, 1.75, None)
    b.ledge(25.8, .35, "#D7DEE8", .10)
    c = Block(k, 6.6, 6.4, seed=8)
    c.body(26.0, 31.4, wall("#7E8CA2", "#C6D2E0", 30))
    c.bands(26.7, 2, 2.4, 1.6, None)
    k.tube([(0, 0, 31.2), (0, 0, 36.5)], [.16, .04], 5, STEEL)
    return done(k, ao_dist=1.0, ao=.22)


def tower():
    """A slim tower with fins of warm stone."""
    k = Kit("SM_City_Tower")
    b = Block(k, 8.4, 8.4, seed=11)
    b.body(-.2, 31.0, wall("#3E5876", "#6E9BBC", 28))
    b.bands(4.3, 10, 2.6, 2.0, None, (GLASS, "#B5D9E6"), 1.9, .33)
    for i in range(5):
        y = -4.15 + 2.075 * i
        k.box((.35, .30, 28), (-4.35, y, 17.6), SANDSTONE, bevel=0, drop="-z")
        for s in (1, -1):
            k.box((.30, .35, 28), (-4.15 + 2.075 * i, s * 4.35, 17.6), SANDSTONE, bevel=0, drop="-z")
    b.ledge(3.4, .5, SANDSTONE, .35)
    b.ledge(31.0, .6, SANDSTONE, .35)
    b.panel("front", 0, .2, 7.0, 3.0, "#FFE3A8", .05, lit=True, ao=False)
    for s in ("left", "right"):
        b.panel(s, 0, .2, 7.0, 3.0, "#FFE3A8", .05, lit=True, ao=False)
    return done(k, ao_dist=1.0, ao=.22)


def flats():
    """Apartments with balconies and plants, in two warm colours."""
    k = Kit("SM_City_Flats")
    b = Block(k, 10.5, 8.8, seed=13)
    b.body(-.2, 19.2, wall("#D98F6E", "#F0B48E", 14))
    k.box((10.7, 3.0, 19.8), (0, 0, 9.7), wall("#C9CED6", "#F2F0EA", 14), bevel=0, drop="-z")
    b.shop(3.5, (LEAF, NAVY), (LEAF, CORAL), "#3E4B5E")
    for f in range(5):
        z = 3.9 + 3.05 * f
        for y in (-3.0, 3.0):
            b.panel("front", y, z + .15, 1.9, 2.2, "#FFF6E6", .02)
            b.panel("front", y, z + .22, 1.65, 2.05, "#FFE1A6" if (f + (y > 0)) % 3 == 0 else GLASS, .05, lit=(f + (y > 0)) % 3 == 0, ao=False)
            k.box((1.15, 2.5, .14), (-5.8, y, z), "#F2F0EA", bevel=0)
            k.box((.05, 2.5, .75), (-6.35, y, z + .50), GLASS_LIGHT, bevel=0, drop="-z")
            if (f + (y > 0)) % 2:
                k.blob((.26, .75, .28), (-6.15, y - .4, z + .45), LEAF, 0, .12, f)
        for face_ in ("left", "right"):
            for a in (-3.2, 0, 3.2):
                on_ = (f * 3 + int(a)) % 4 == 0
                b.panel(face_, a, z + .5, 1.6, 1.6, "#FFF6E6", .02)
                b.panel(face_, a, z + .6, 1.35, 1.4, "#FFE1A6" if on_ else GLASS, .05, lit=on_, ao=False)
    b.ledge(19.2, .35, "#F2F0EA", .20)
    clutter(k, 19.6, ((1.5, 2.4, 1.2), (3.0, -2.2, 1.0)))
    return done(k, ao_dist=1.0, ao=.3)


def cafe():
    """A low house with a roof garden and tables in front."""
    k = Kit("SM_City_Cafe")
    b = Block(k, 7.6, 7.6, seed=17)
    b.body(-.2, 6.6, wall("#2E7F84", "#45A7A4", 5))
    b.shop(3.5, (WOOD, MUSTARD), (CORAL, CORAL), "#2B4A56", 1.5)
    b.ledge(3.5, .25, CREAM)
    b.windows(3.4, 1, 3, 1.9, 1.2, 1.5, CREAM, share=.6, sill=.8)
    b.ledge(6.6, .3, CREAM, .22)
    for i in range(6):
        k.blob((.75, .75, .62), (-3.0 + (i % 2) * .4, -3.0 + 1.2 * i, 7.25), lambda co, nn, f: mix("#4B7F48", "#8FBF62", smoothstep(-.4, .9, nn.z)), 1, .10, i)
    m = xf((1.4, 0, 7.4))
    k.revolve([(1.7, 1.5), (.9, 2.1), (0, 2.35)], 8, "z", (1.4, 0, 6.2), CREAM)
    for x, y in ((-5.2, -2.3), (-5.3, 2.4)):
        k.revolve([(.42, .72), (.42, .78), (0, .79)], 9, "z", (x, y, .1), CREAM)
        k.tube([(x, y, 0), (x, y, .84)], .04, 5, STEEL_DARK, caps=False)
        for s in (1, -1):
            k.box((.42, .42, .06), (x, y + s * .85, .58), MUSTARD, bevel=0)
            k.box((.42, .05, .55), (x, y + s * 1.04, .85), MUSTARD, bevel=0)
            k.box((.34, .34, .5), (x, y + s * .85, .30), STEEL_DARK, bevel=0, drop="-z +z", taper=(.8, .8))
    return done(k, ao_dist=.9)


def cinema():
    """Picture house with a lit sign and an upright board."""
    k = Kit("SM_City_Cinema")
    b = Block(k, 10.0, 10.0, seed=19)
    b.body(-.2, 11.6, wall("#5B4A86", "#8A74B8", 9))
    b.ledge(11.6, .5, "#D9B45E", .2)
    for face_ in ("front", "left", "right"):
        b.panel(face_, 0, .2, 8.4, 3.0, "#33294E", .03)
        for i in range(4):
            b.panel(face_, -3 + 2 * i, .3, 1.6, 2.5, "#FFE3A8" if i in (1, 2) else (TEAL, MUSTARD)[i % 2], .06, lit=i in (1, 2), ao=False)
        for i in range(5):
            b.panel(face_, -3.4 + 1.7 * i, 6.2, .55, 4.4, "#D9B45E", .05)
    k.box((2.4, 9.0, 1.3), (-6.0, 0, 4.1), "#33294E", bevel=.05)
    k.box((.05, 8.4, .85), (-7.23, 0, 4.1), "#FFF0C4", bevel=0, lit=True, ao=False)
    for i in range(7):
        k.box((.04, .62, .30), (-7.27, -3.3 + 1.1 * i, 4.1), (PLUM, TEAL)[i % 2], bevel=0, ao=False)
    for s in (1, -1):
        k.box((2.0, .05, .85), (-6.0, s * 4.53, 4.1), "#FFF0C4", bevel=0, lit=True, ao=False)
    k.box((1.5, .5, 6.6), (-5.9, 0, 9.0), MUSTARD, bevel=.08)
    for i in range(5):
        k.revolve([(.40, 0), (.34, .08), (0, .10)], 8, "x", (-6.66, 0, 6.7 + 1.15 * i), "#FFF6DC", (0, 0, 180), lit=True, ao=False)
    return done(k, ao_dist=1.0, ao=.3)


def site():
    """A building that is still growing: floors, columns, scaffold and a tower crane."""
    k = Kit("SM_City_Site")
    concrete = wall("#9AA0AC", "#C9CDD3", 10)
    for f in range(4):
        k.box((9.6, 8.6, .35), (.4, 0, 3.4 * (f + 1) - .2), concrete, bevel=0)
    for x in (-4, .4, 4.8):
        for y in (-3.9, 0, 3.9):
            k.box((.45, .45, 13.6 + (1.2 if x < 0 else 0)), (x, y, 6.6), concrete, bevel=0, drop="-z")
    k.box((4.0, 8.2, 3.0), (2.8, 0, 1.6), "#7E8694", bevel=0, drop="-z")
    for y in (-4.4, -1.5, 1.5, 4.4):         # scaffold
        k.tube([(-5.6, y, 0), (-5.6, y, 11.4)], .05, 4, MUSTARD, caps=False)
    for z in (2.2, 4.4, 6.6, 8.8, 11.0):
        k.box((1.0, 8.9, .08), (-5.2, 0, z), WOOD, bevel=0)
        k.tube([(-5.65, -4.4, z + .8), (-5.65, 4.4, z + .8)], .04, 4, MUSTARD, caps=False)
    for i in range(3):
        k.tube([(-5.66, -4.4 + 2.95 * i, 2.2 * i), (-5.66, -1.5 + 2.95 * i, 2.2 * (i + 2))], .035, 4, MUSTARD, caps=False)
    quad(k, [(-5.72, -4.3, 4.6), (-5.72, -4.3, 8.6), (-5.72, 1.4, 8.6), (-5.72, 1.4, 4.6)], "#5FB7A5")
    for i in range(3):                       # hoarding
        k.box((.08, 3.1, 1.9), (-6.6, -3.2 + 3.2 * i, .95), ("#3C7FB5", CREAM, "#3C7FB5")[i], bevel=0, drop="-z")
    # crane
    x, y, top = 2.6, 1.6, 27.0
    for dx in (-.6, .6):
        for dy in (-.6, .6):
            k.box((.16, .16, top), (x + dx, y + dy, top / 2), MUSTARD, bevel=0, drop="-z +z")
    for i in range(13):
        z = 2 * i + 1
        for s in (1, -1):
            k.box((.06, 1.7, .10), (x + s * .6, y, z), MUSTARD, (45 * (1 if i % 2 else -1), 0, 0), bevel=0, drop="-x +x")
            k.box((1.7, .06, .10), (x, y + s * .6, z), MUSTARD, (0, 45 * (1 if i % 2 else -1), 0), bevel=0, drop="-y +y")
    k.box((1.5, 1.5, 1.6), (x, y, top + .8), CREAM, bevel=.05)
    k.box((.7, 24, .22), (x, y - 5.5, top + 2.0), MUSTARD, bevel=0)
    k.box((.22, 24, .16), (x, y - 5.5, top + 3.0), MUSTARD, bevel=0)
    for i in range(12):
        k.box((.10, 2.2, .10), (x, y - 16.6 + 2 * i, top + 2.5), MUSTARD, (28 * (1 if i % 2 else -1), 0, 0), bevel=0)
    k.box((1.2, 2.2, 1.7), (x, y + 5.6, top + 1.5), "#8A90A0", bevel=0)
    k.tube([(x, y - 12, top + 1.9), (x, y - 12, 17.6)], .04, 3, STEEL_DARK, caps=False)
    k.box((.5, 3.2, .4), (x, y - 12, 17.4), "#C97B4A", bevel=0)
    k.tube([(x, y, top + 1.6), (x, y, top + 6)], [.3, .08], 4, MUSTARD)
    k.tube([(x, y, top + 5.8), (x, y - 14, top + 3.0)], .04, 3, STEEL_DARK, caps=False)
    k.tube([(x, y, top + 5.8), (x, y + 6, top + 3.0)], .04, 3, STEEL_DARK, caps=False)
    return done(k, cull=False, ao_dist=.9, ao=.25)


# ---- street furniture -------------------------------------------------------------
def lamp():
    """Tall street light that leans over the road."""
    k = Kit("SM_City_Lamp")
    k.revolve([(.20, -.2), (.20, .5), (.10, .62), (.07, 6.4)], 8, "z", bands=[NAVY, NAVY, STEEL])
    k.tube([(0, 0, 6.3), (0, -.35, 6.85), (0, -1.0, 7.1), (0, -2.0, 7.15)], [.07, .065, .06, .05], 6, STEEL, caps=False)
    k.box((.34, 1.0, .12), (0, -2.35, 7.14), STEEL_DARK, bevel=.03)
    k.box((.24, .82, .03), (0, -2.35, 7.06), "#FFF0C8", bevel=0, lit=True, ao=False)
    k.box((.05, .62, 1.5), (0, .42, 4.2), TEAL, bevel=.01)                 # banner
    k.box((.055, .40, .40), (0, .42, 4.4), CREAM, (45, 0, 0), bevel=0, ao=False)
    k.box((.06, .75, .05), (0, .38, 4.98), STEEL_DARK, bevel=0)
    return done(k, grade=0, ao=.2)


def signal():
    """Traffic lights on an arm over the road. High enough for every machine and the camera."""
    k = Kit("SM_City_Signal")
    k.revolve([(.24, -.2), (.24, .45), (.13, .6), (.10, 6.9), (0, 6.95)], 8, "z", bands=[NAVY, NAVY, STEEL_DARK, STEEL_DARK])
    k.tube([(0, 0, 6.6), (0, -4.7, 6.75)], [.09, .06], 6, STEEL_DARK)

    def head(y, z, m=xf()):
        k.box((.26, .52, 1.45), (-.12, y, z), "#2F3646", bevel=.05)
        for i, c in enumerate(("#8A4A4C", "#B58A3C", "#5BE08A")):
            k.revolve([(.16, 0), (.13, .05), (0, .07)], 10, "x", (-.25, y, z + .44 - .44 * i), c, (0, 0, 180), lit=i == 2, ao=False)
    head(-4.3, 6.3)
    head(-1.9, 6.2)
    head(0, 3.1)
    k.box((.05, 1.3, .42), (-.06, -3.1, 7.05), TEAL, bevel=.01)
    for i in range(3):
        k.box((.012, .20, .10), (-.092, -3.5 + .36 * i, 7.05), CREAM, bevel=0, ao=False)
    return done(k, grade=0, ao=.2)


def tree():
    """Street tree in an iron grate."""
    k = Kit("SM_City_Tree")
    k.box((1.7, 1.7, .05), (0, 0, .015), STEEL_DARK, bevel=0, drop="-z")
    k.box((1.3, 1.3, .06), (0, 0, .02), "#7A5C48", bevel=0, drop="-z")
    trunk(k, [(0, 0, SINK), (0, 0, .6), (.03, 0, 2.6)], [.16, .12, .10], 6, "#5E5048", "#8A7668")
    crown(k, [((1.25, 1.3, 1.45), (0, 0, 4.0), 1), ((.85, .85, .8), (-.35, .65, 3.2), 0), ((.85, .85, .8), (-.2, -.7, 3.3), 0)], ("#3F7E4E", "#68A65C", "#A5CC72"), seed=6, marks=6, mark=.28)
    return done(k, sharp=180, ao=.3)


def planter():
    """3 m of hedge in a stone trough."""
    k = Kit("SM_City_Planter")
    k.box((2.9, .85, .62), (0, 0, .28), wall("#A9AEB8", "#D9DBDF", .6), bevel=.04, drop="-z")
    for i in range(4):
        k.blob((.46, .40, .36), (-1.08 + .72 * i, 0, .78), lambda co, nn, f: mix("#4B7F48", "#93C266", smoothstep(-.4, .9, nn.z)), 1, .10, i)
    for i in range(6):
        k.blob(.075, (-1.2 + .48 * i, -.30 + .12 * (i % 3), 1.08), ("#F2A4C0", CREAM, "#B79BE0")[i % 3], 0)
    return done(k, ao_dist=.4)


def bench():
    """Bench and a litter bin."""
    k = Kit("SM_City_Bench")
    for i in range(3):
        k.box((.13, 1.9, .06), (-.18 + .17 * i, 0, .47), WOOD, bevel=.01)
        k.box((.05, 1.9, .13), (.27 + .03 * i, 0, .62 + .17 * i), WOOD, (0, 10, 0), bevel=.01)
    for y in (-.75, .75):
        k.box((.5, .07, .46), (0, y, .22), STEEL_DARK, bevel=0, drop="-z")
        k.box((.07, .07, .65), (.30, y, .72), STEEL_DARK, (0, 10, 0), bevel=0)
    k.revolve([(.24, 0), (.27, .75), (.29, .78), (.24, .88), (0, .92)], 10, "z", (.05, 1.6, 0), bands=[TEAL, STEEL_DARK, STEEL_DARK, STEEL_DARK])
    return done(k, ao_dist=.4)


def hydrant():
    k = Kit("SM_City_Hydrant")
    k.revolve([(.20, 0), (.20, .08), (.14, .10), (.14, .55), (.18, .57), (.18, .63), (.13, .74), (.05, .80), (.05, .86), (0, .87)], 10, "z", bands=[STEEL, STEEL] + [MUSTARD] * 2 + [CREAM] * 2 + [MUSTARD] * 3)
    for r in ((0, 0, 0), (0, 0, 90), (0, 0, 180)):
        k.revolve([(.075, .12), (.075, .21), (.05, .23), (0, .23)], 8, "x", (0, 0, .42), CREAM, (0, 0, r[2] + 90))
    return done(k)


def postbox():
    """Post box, parcel locker and a map stand."""
    k = Kit("SM_City_Kiosk")
    k.box((1.9, 2.4, 2.35), (0, 0, 1.15), wall("#2C6E72", TEAL, 2), bevel=.05, drop="-z")
    k.box((2.5, 3.0, .16), (-.1, 0, 2.45), CREAM, bevel=.03)
    k.box((1.6, 2.0, .35), (0, 0, 2.70), TEAL, bevel=.06, taper=(.5, .5), drop="-z")
    k.box((.05, 1.9, 1.0), (-.97, 0, 1.65), "#FFE3A8", bevel=0, lit=True, ao=False)
    for i in range(6):
        k.box((.04, .26, .36), (-1.0, -.78 + .31 * i, 1.42 + .42 * (i % 2)), (CORAL, NAVY, MUSTARD, PLUM)[i % 4], bevel=0)
    k.box((.5, 2.1, .10), (-1.12, 0, 1.08), WOOD, bevel=.015)
    for i in range(4):
        k.box((.32, .38, .16), (-1.12, -.75 + .5 * i, 1.20), (CREAM, "#8CCBE0", CORAL, CREAM)[i], bevel=0, drop="-z")
    return done(k, ao_dist=.5)


def bus_stop():
    k = Kit("SM_City_BusStop")
    for x in (-1.8, 1.8):
        for y in (-.65, .65):
            k.box((.09, .09, 2.5), (x, y, 1.2), STEEL_DARK, bevel=0, drop="-z")
    k.box((4.1, 1.7, .14), (0, 0, 2.52), TEAL, bevel=.03)
    k.box((3.5, .04, 1.7), (0, .62, 1.35), "#A9D3E0", bevel=0)
    k.box((.05, 1.15, 1.8), (1.8, 0, 1.3), "#FFF0C8", bevel=0, lit=True)
    k.box((.06, .8, 1.2), (1.78, 0, 1.35), CORAL, bevel=0)
    k.box((2.6, .42, .08), (-.3, .30, .52), WOOD, bevel=.01)
    for x in (-1.3, .7):
        k.box((.08, .34, .5), (x, .30, .24), STEEL_DARK, bevel=0, drop="-z")
    k.tube([(-2.6, -.4, 0), (-2.6, -.4, 2.8)], .045, 6, STEEL, caps=False)
    k.box((.05, .62, .62), (-2.62, -.4, 2.75), "#3C7FB5", bevel=.02)
    k.box((.012, .36, .26), (-2.655, -.4, 2.76), CREAM, bevel=0, ao=False)
    return done(k, ao=.25)


def billboard():
    """Advertising board on two posts, with a picture of a drill star. No words."""
    k = Kit("SM_City_Billboard")
    for y in (-2.2, 2.2):
        k.box((.28, .28, 4.4), (.15, y, 2.1), STEEL_DARK, bevel=0, drop="-z")
    k.box((.35, 7.2, 3.6), (0, 0, 5.9), STEEL_DARK, bevel=.04)
    k.box((.03, 6.8, 3.2), (-.19, 0, 5.9), "#3FA9C4", bevel=0, drop="+x")
    k.revolve([(1.15, 0), (0, .01)], 16, "x", (-.215, 1.6, 6.0), "#FFF0C8", (0, 0, 180), ao=False)
    for i in range(6):
        y = -3.0 + .62 * i
        h = (1.0, 1.7, 1.2, 2.1, 1.5, .9)[i]
        quad(k, [(-.22, y, 4.32), (-.22, y, 4.32 + h), (-.22, y + .55, 4.32 + h), (-.22, y + .55, 4.32)], (NAVY, "#2C6E8E")[i % 2], ao=False)
    for y in (-2.4, 0, 2.4):
        k.tube([(-.1, y, 7.75), (-.9, y, 8.05)], .035, 4, STEEL, caps=False)
        k.box((.3, .4, .10), (-.95, y, 8.0), "#FFF0C8", bevel=0, lit=True)
    return done(k, ao=.25)


def car(name, body_, kind):
    """A parked car, 4.1 m long, along the road."""
    k = PlainCar(name)
    return k.build(rgb(body_), kind)


class PlainCar:
    def __init__(self, name):
        self.k = Kit(name)

    def build(self, c, kind):
        k = self.k
        dark, light = c * .72, mix(c, "#FFFFFF", .25)
        roof = {"sedan": ((-1.25, .82), (-.72, 1.40), (.45, 1.42), (1.12, .86)), "hatch": ((-1.92, .86), (-1.62, 1.48), (.42, 1.50), (1.10, .88)), "wagon": ((-1.98, .88), (-1.80, 1.62), (.55, 1.62), (1.18, .92))}[kind]
        low = [(-2.05, .34), (-2.08, .62), (-1.98, .84), (-1.2, .88), (1.15, .88), (1.92, .74), (2.05, .56), (2.02, .34)]
        shade = lambda co, nn, f: light if nn.z > .6 else dark if co.z < .45 else c
        k.prism(low, 1.74, "y", (0, 0, 0), shade, bevel=.05)
        w0, w1 = .80, .64
        pts = [(roof[0][0], -w0, roof[0][1]), (roof[1][0], -w1, roof[1][1]), (roof[2][0], -w1, roof[2][1]), (roof[3][0], -w0, roof[3][1])]
        other = [(x, -y, z) for x, y, z in pts]
        quad(k, [pts[0], other[0], other[1], pts[1]][::-1], "#38526E")          # rear window
        quad(k, [pts[3], other[3], other[2], pts[2]], "#38526E")
        quad(k, [pts[1], pts[2], other[2], other[1]], light)
        for q in (pts, other[::-1]):
            quad(k, q[::-1], "#38526E")
        for s in (1, -1):
            k.box((.10, .06, .62), ((roof[1][0] + roof[2][0]) / 2, s * .735, 1.15), c, (s * 14, 0, 0), bevel=0)
            for x in (-1.28, 1.28):
                k.revolve([(.22, 0), (.34, .02), (.35, .18), (.30, .21), (.20, .21), (0, .19)], 11, "z", (x, s * .70, .35), rot=(-90 * s, 0, 0), bands=["#2C313C"] * 4 + ["#C9CED6"])
            k.box((.05, .30, .15), (-2.07, s * .66, .68), "#E07A5E", bevel=0, lit=True)
            k.box((.05, .30, .15), (2.03, s * .62, .60), "#FFF3D0", bevel=0, lit=True)
            k.box((.12, .10, .12), (.78, s * .90, .98), c, bevel=.02)
        k.box((.06, .46, .14), (-2.08, 0, .56), CREAM, bevel=0)
        k.box((.10, 1.70, .14), (-2.08, 0, .38), "#4B5364", bevel=.02)
        if kind == "wagon":
            for s in (1, -1):
                k.box((1.9, .05, .05), (-.6, s * .56, 1.70), "#4B5364", bevel=0)
            k.box((1.2, .9, .34), (-.7, 0, 1.88), MUSTARD, bevel=.05)
        if kind == "sedan":
            k.box((.30, .62, .18), (-.15, 0, 1.50), "#FFF0C0", bevel=.03, lit=True)
        return done(k, ao=.45, ao_dist=.45, sharp=35)


def scooters():
    """Two scooters on their stands."""
    k = Kit("SM_City_Scooters")
    for y, c in ((-.45, TEAL), (.45, CREAM)):
        k.base = xf((0, y, 0), (0, 0, 8))
        for x in (-.55, .62):
            k.revolve([(.0, -.05), (.20, -.05), (.23, 0), (.20, .05), (0, .05)], 10, "y", (x, 0, .23), "#2C313C")
        k.box((.72, .34, .34), (-.42, 0, .52), c, bevel=.08, seg=2)
        k.box((.62, .26, .12), (-.42, 0, .76), "#5E4638", bevel=.05)
        k.box((.62, .28, .07), (.12, 0, .30), c, bevel=.02)
        k.box((.08, .38, .62), (.48, 0, .58), c, (0, -14, 0), bevel=.03)
        k.tube([(.46, 0, .8), (.40, 0, 1.02)], .03, 4, STEEL)
        k.tube([(.38, -.28, 1.05), (.42, 0, 1.02), (.38, .28, 1.05)], .025, 4, STEEL_DARK)
        k.box((.05, .16, .10), (-.80, 0, .60), "#E07A5E", bevel=0, lit=True)
    k.base = xf()
    return done(k, ao_dist=.35)


# ---- backdrop --------------------------------------------------------------------
def hills():
    """Three rows of towers in the haze, some windows lit, with one needle and one round roof to steer by."""
    k = Kit("SM_City_Hills")
    rnd = random.Random(12)

    def block(a, r, w, h, low, high, windows):
        c, s = math.cos(a), math.sin(a)
        d, t = Vector((c, s, 0)), Vector((-s, c, 0))
        p = d * r - Vector((0, 0, 3))
        deep = w * .5
        front = [p - t * w / 2, p + t * w / 2]
        back = [q + d * deep for q in front]
        up = Vector((0, 0, h + 3))
        g = lambda z: mix(low, high, z)
        for q0, q1, tone_ in ((front[0], front[1], 1.0), (front[1], back[1], .90), (back[0], front[0], .90)):
            bm = bmesh.new()
            f = bm.faces.new([bm.verts.new(v) for v in (q0, q1, q1 + up, q0 + up)])
            f.normal_update()
            if f.normal.dot(-d) < -.01 or (abs(f.normal.dot(d)) < .01 and f.normal.dot(q0 + q1 - 2 * p - d * deep) < 0):
                f.normal_flip()
            k.add(bm, lambda co, nn, f, tone_=tone_: g(smoothstep(0, h, co.z)) * tone_, outward=False)
        if windows:
            rows, cols = max(2, int(h / 4.2)), max(2, int(w / 3.2))
            for i in range(cols):
                for j in range(rows):
                    if rnd.random() < windows:
                        o = p - d * .15 + t * (-w / 2 + w * (i + .5) / cols) + Vector((0, 0, 5.5 + (h - 4) * j / rows))
                        q = [o - t * .75, o - t * .75 + Vector((0, 0, 1.7)), o + t * .75 + Vector((0, 0, 1.7)), o + t * .75]
                        bm = bmesh.new()
                        f = bm.faces.new([bm.verts.new(v) for v in q])
                        f.normal_update()
                        if f.normal.dot(d) > 0:
                            f.normal_flip()
                        k.add(bm, mix(low, "#E9F2F4", .55), outward=False, lit=True)
        return p + d * deep / 2 + Vector((0, 0, h + 3))
    for r, n, h0, h1, low, high, windows, w0, w1 in ((238, 34, 34, 78, "#A9BED0", "#8FACC6", 0, 11, 19), (208, 36, 20, 52, "#93AEC4", "#7597B6", .30, 9, 16), (178, 36, 9, 26, "#8AA3B5", "#6C8CA6", .34, 8, 14)):
        for i in range(n):
            a = A0 + (A1 - A0) * (i + rnd.uniform(.2, .8)) / n
            close = math.exp(-(a / .5) ** 2)               # highest at the end of the road
            h = rnd.uniform(h0, h1) * (.62 + .45 * close) * (1.12, .66, .90, .54, 1.0)[i % 5]      # neighbours never look like twins
            wide = rnd.uniform(w0, w1)
            top = block(a, r, wide, h, low, high, windows)
            if r > 200 and i % 5 != 1:              # a stepped top, off its middle
                top = block(a + rnd.uniform(-.01, .01), r + 1, wide * rnd.uniform(.45, .7), h * rnd.uniform(1.12, 1.3), low, high, 0)
            if r > 230 and i % 5 == 0:
                k.tube([top - Vector((0, 0, 1)), top + Vector((0, 0, 11))], [.8, .12], 4, high, caps=False)
    a = math.radians(-7)
    p = Vector((226 * math.cos(a), 226 * math.sin(a), 0))
    k.tube([p, p + Vector((0, 0, 62)), p + Vector((0, 0, 66)), p + Vector((0, 0, 70)), p + Vector((0, 0, 100))], [3.0, 1.7, 5.6, 2.0, .15], 8, wash("#93AEC4", "#6D90B2", 0, 80), caps=False)
    a = math.radians(9)
    p = block(a, 222, 17, 52, "#93AEC4", "#7294B4", .25)
    k.revolve([(8, -1), (7.6, 2.5), (5.5, 5.5), (2.4, 7.4), (0, 8)], 10, "z", p, "#7FB4BC")
    return finish_hills(k)


# ---- obstacles -------------------------------------------------------------------
TRUCK, FENCE, JERSEY = 43, 46, 47


def obs_truck():
    """A delivery truck with its lift down. Its doors face the player."""
    k = PaletteKit("SM_City_Obs_Van", TRUCK)
    k.box((4.0, 1.30, .20), (0, 0, .50), "dark", bevel=.04)
    k.hull([(-2.0, 1.94, 1.98, 1.62, .08), (.72, 1.94, 1.98, 1.62, .08)], "light", round_end=.05, seg=2)
    k.box((2.60, 1.965, .34), (-.64, 0, 1.18), "paint1", bevel=0)
    k.box((2.60, 1.970, .10), (-.64, 0, 1.44), "accent", bevel=0)
    k.box((.03, 1.70, 1.66), (-2.005, 0, 1.62), "paint1", bevel=.01)
    k.box((.035, .05, 1.60), (-2.02, 0, 1.62), "dark", bevel=0)
    for s in (1, -1):
        k.box((.04, .05, 1.3), (-2.035, s * .28, 1.60), "steel", bevel=.01)
        k.box((.05, .16, .05), (-2.045, s * .28, 1.40), "steel", bevel=.01)
        k.prism(rounded_rect(.46, .46, .10, 2), .02, "x", (-2.03, s * .56, 1.90), "light", bevel=0)
        k.box((.015, .24, .08), (-2.045, s * .56, 1.90), "accent", (45, 0, 0), bevel=0)
        k.box((.015, .24, .08), (-2.045, s * .56, 1.90), "accent", (-45, 0, 0), bevel=0)
        k.lamp((-2.03, s * .82, .66), .085, "red", rim="light", n=12)
        k.lamp((-2.03, s * .82, .88), .065, "amber", rim="light", n=10)
        for x in (-1.15, 1.30):
            k.revolve([(.27, 0), (.40, .03), (.42, .22), (.38, .28), (.25, .28), (.20, .22), (0, .22)], 14, "z", (x, s * .66, .42), rot=(-90 * s, 0, 0), bands=["rubber"] * 4 + ["steel", "light"])
        k.box((.05, .13, .26), (1.72, s * .95, 1.50), "dark", bevel=.02)
        k.prism([(-.32, -.24), (.28, -.24), (.10, .26), (-.32, .26)], .03, "y", (1.30, s * .855, 1.46), "glass", bevel=.01)
    k.hull([(.76, 1.74, 1.46, 1.18, .12), (1.50, 1.74, 1.46, 1.18, .14), (1.86, 1.70, 1.06, .98, .14), (2.12, 1.64, .74, .84, .12)], "paint1", round_end=.05, seg=3)
    k.hull([(.80, 1.5, .22, 2.02, .08), (1.35, 1.44, .10, 1.96, .05)], "accent", round_end=.02, seg=2)
    k.stripes(1.80, .20, .06, 9, .20, ["amber", "dark"], .015, m=xf((-2.08, 0, .46)))
    k.box((.10, 1.7, .05), (-2.06, 0, .60), "steel", bevel=.01)
    for y in (-.8, .8):
        k.box((.10, .22, .07), (-1.96, y, 2.60), "amber", bevel=.02)
    return k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12, sharp=40)


def obs_fence():
    """A trench of the city works behind an orange fence, over two lanes, with pipes and a sign."""
    k = PaletteKit("SM_City_Obs_Pipes", FENCE)
    for s in (1, -1):
        for y in (-2.10, -.70, .70, 2.10):
            k.box((.07, .07, 1.02), (s * .62, y, .54), "dark", bevel=.012, drop="-z")
            k.box((.32, .24, .08), (s * .58, y, .04), "dark", bevel=.02)
        for z, c in ((.94, "light"), (.70, "paint1"), (.46, "light"), (.24, "paint1")):
            k.box((.035, 4.26, .15), (s * .62, 0, z), c, bevel=.01)
    for y in (-2.12, 2.12):
        for z, c in ((.94, "light"), (.70, "paint1"), (.46, "light"), (.24, "paint1")):
            k.box((1.2, .035, .15), (0, y, z), c, bevel=.01)
    for x, z in ((-.22, .17), (.20, .17), (0, .52)):
        k.revolve([(.13, -1.75), (.19, -1.75), (.19, 1.75), (.13, 1.75)], 12, "y", (x, 0, z), "extra", closed=True)
    k.blob((.50, .9, .30), (0, .9, .02), "foam", 1, .10, 3, floor=0, flat=True)
    k.blob((.45, .7, .24), (0, -1.1, .02), "foam", 1, .10, 6, floor=0, flat=True)
    for y in (-1.4, 1.4):
        k.lamp((-.66, y, 1.12), .09, "amber", rim="dark", n=12)
    k.prism([(-.34, -.28), (.34, -.28), (0, .32)], .04, "x", (-.68, 0, .92), "red", bevel=.02)
    k.prism([(-.21, -.19), (.21, -.19), (0, .18)], .02, "x", (-.705, 0, .92), "light", bevel=0)
    k.box((.01, .05, .16), (-.718, 0, .91), "dark", bevel=0)
    for y in (-.95, .95):
        k.stripes(.60, .16, .03, 5, .14, ["red", "light"], .006, m=xf((-.655, y, .70)))
    return k.finish(ao=.45, ao_dist=.45, top=.05, grade=.10, sharp=40)


def obs_barrier():
    """Red and white barriers filled with water, with a lamp and an arrow."""
    k = PaletteKit("SM_City_Obs_Barrier", JERSEY)
    for i, y in enumerate((-.69, 0, .69)):
        c = "paint1" if i != 1 else "light"
        k.loft([[(x, q, z) for x, z in ((-.33, 0), (-.33, .16), (-.17, .40), (-.13, .78), (.13, .78), (.17, .40), (.33, .16), (.33, 0))] for q in (y - .335, y + .335)], c)
        k.box((.10, .36, .12), (-.20, y, .52), "light" if i != 1 else "paint1", (0, 6, 0), bevel=.02)
        k.box((.30, .18, .14), (-.24, y, .07), "dark", bevel=.02)
        k.revolve([(.05, .77), (.05, .81), (0, .82)], 8, "z", (0, y + .18, 0), "dark")
    k.box((.05, .05, .50), (0, -.69, .95), "dark", bevel=0)
    k.box((.05, .05, .50), (0, .69, .95), "dark", bevel=0)
    k.stripes(1.9, .26, .05, 7, .22, ["paint1", "light"], .015, m=xf((-.03, 0, 1.05)))
    for y in (-.69, .69):
        k.lamp((-.04, y, 1.27), .10, "amber", rim="dark", n=12)
        k.revolve([(.10, 0), (.12, .02), (.09, .05), (0, .055)], 10, "x", (0, y, 1.27), "dark")
    return k.finish(ao=.45, ao_dist=.35, top=.05, grade=.12, sharp=42)


GROUPS = {
    "city_road": road_group("SM_City", **ROAD),
    "city_ground": (lambda: [ground_walk(), ground_bay(), ground_park()], [700, 700, 1000]),
    "city_blocks": (lambda: [brick(), corner(), office(), tower(), flats(), cafe(), cinema()], [1500, 1300, 1700, 1700, 1500, 1500, 900]),
    "city_props": (lambda: [lamp(), signal(), tree(), planter(), bench(), hydrant(), postbox(), bus_stop(), billboard(), car("SM_City_Car", "#4F9FB8", "hatch"), car("SM_City_Taxi", "#F3E3B8", "sedan"), car("SM_City_Wagon", "#8C78B8", "wagon"), scooters()],
                   [220, 560, 400, 520, 380, 360, 300, 260, 260, 640, 680, 700, 800]),
    "city_landmarks": (lambda: [site(), hills()], [1500, 3900]),
    "city_obstacles": (lambda: [obs_truck(), obs_fence(), obs_barrier()], [3000, 2000, 1500]),
}
