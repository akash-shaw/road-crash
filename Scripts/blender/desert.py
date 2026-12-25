"""Desert: a sun-bleached road between red rock and golden dunes. Layered mesas, cacti, bones, a caravan and an oasis.

The land is orange and the shadows violet, so the turquoise of the oasis and of painted doors is the accent. The dust of a dry
drill is thick and grey-brown; the sand in the air is thin and pale. Fronts face -X, towards the player.
"""
from beach import frond
from buildings import door, pane, window
from env import *
from farm import upright
from foliage import three
from pkit import PaletteKit, side
from props import cone

H = terrain.desert
SAND = ("#C98A52", "#E8B878", "#F8DCA6")
ROCK = ("#8E4636", "#C46A46", "#E79A66")
STRATA = ("#A9503A", "#D98658", "#B85E42", "#EDB57E", "#C0664A", "#DE9060", "#9C4A3A", "#E8A873")
CACTUS = ("#3E7A5C", "#5E9F6C", "#97C486")
ADOBE, ADOBE_DARK, TEAL, CREAM, MUSTARD, PLUM = "#E6B486", "#BF845A", "#2FA7A0", "#F8EBD2", "#E0A33A", "#8A5C86"
WOOD, WOOD_LIGHT, WOOD_DARK = "#A27350", "#CBA076", "#6E4C38"
BONE = "#F3E8D4"


# ---- road and ground --------------------------------------------------------
def on_road(k, rnd, style):
    """Tongues of sand that creep over the edge."""
    count = {"A": 5, "B": 8, "C": 11}[style]
    for i in range(count):
        s = 1 if i % 2 else -1
        x = 3 + 24 * (i + rnd.uniform(.2, .8)) / count
        drift(k, x, s * rnd.uniform(3.7, 4.3), rnd.uniform(1.0, 2.2), rnd.uniform(.25, .75), .025, mix(SAND[1], SAND[2], rnd.random() * .5), seed=i * 7 + count)
    if style != "A":
        for i in range(4):
            drift(k, 5 + 6 * i, rnd.choice((-1.25, 1.25)) + rnd.uniform(-.25, .25), rnd.uniform(1.0, 1.7), rnd.uniform(.05, .10), .008, mix("#A58E82", SAND[1], .30), seed=i * 13 + count)      # thin and pale, between the lanes


ROAD = dict(asphalt="#A08A80", line="#FBEBCB", edge="#D9B98A", gravel=SAND[1], gravel_dry=SAND[0], stones=("#D09A66", "#F0CC98"), wear=2.4,
            bed=("#A8674C", "#985A42", "#824B38", "#5D3427", "#3B231C", "#F0C48A", "#96786A"), bite=("#6E3B2B", "#B9785A"), slab=("#CDB4A2", "#9E857A"), clods=("#BE6A42", "#EBB67C"), pebbles=("#F0CC98", "#C49068"),
            rubble=dict(A=("#CDB4A2", "#A08A80", "#7E6A64"), B=("#C46A46", "#E08E5C", "#F0B880"), C=("#7C3A26", "#B5603C", "#DD9058"), D=("#F6D8A4", "#DDAE74", "#A08A80")),
            gully=False, extra=on_road)
YS = [4.4, 4.75, 5.2, 5.9, 7.0, 8.5, 10.5, 13, 16, 20, 25, 30, 40, 60]


def tone(x, y):
    a = abs(y)
    slope = (H(x + .4, y) - H(x - .4, y)) / .8
    t = .56 + .14 * math.sin(TAU * x / 30 * 4 + a * 1.3) + 1.0 * max(-.45, min(.35, slope))
    c = three(SAND, max(.03, min(.97, t)))
    return mix(c, ROCK[1], .28 * smoothstep(.55, .95, .5 + .5 * math.sin(TAU * x / 30 + a * .35)) * smoothstep(5, 8, a) * (1 - smoothstep(16, 26, a)))


def ripples(k, seed, n=16):
    """Wind ripples and small stones."""
    rnd = random.Random(seed)
    for i in range(n):
        s = rnd.choice((1, -1))
        x0, y0 = 2 + 24 * (i + rnd.random()) / n, s * rnd.uniform(6.2, 13)
        pts = [(x0 + .55 * j / 2 + .10 * math.sin(j * 1.7 + i), y0 + s * .62 * j) for j in range(4)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            f = [(xa - .05, ya, H(xa - .05, ya) + .015), (xa + .09, ya, H(xa + .09, ya) + .03), (xb + .09, yb, H(xb + .09, yb) + .03), (xb - .05, yb, H(xb - .05, yb) + .015)]
            quad(k, f if s > 0 else f[::-1], SAND[2])
    for i in range(9):
        x, y = 1.5 + 27 * (i + .8 * rnd.random()) / 9, rnd.choice((1, -1)) * rnd.uniform(5.6, 10)
        k.blob((rnd.uniform(.12, .28), rnd.uniform(.12, .24), rnd.uniform(.08, .18)), (x, y, H(x, y) + .02), mix(ROCK[1], ROCK[2], rnd.random()), 0, .12, i)


def cracks(k):
    """Dry mud plates beside the road."""
    rnd = random.Random(3)
    for s in (1, -1):
        for i in range(6):
            for j in range(3):
                x, y = 9 + 2.2 * i + (j % 2) * 1.1, s * (7.0 + 1.9 * j)
                n = 6
                pts = [(x + 1.0 * rnd.uniform(.85, 1.05) * math.cos(TAU * q / n + .5), y + .92 * rnd.uniform(.85, 1.05) * math.sin(TAU * q / n + .5)) for q in range(n)]
                bm = bmesh.new()
                bm.faces.new([bm.verts.new((p, q, H(p, q) + .05)) for p, q in pts])
                k.add(bm, mix("#DDA06C", "#F0C894", rnd.random()), outward=False)


def ground_sand():
    return ground("SM_Desert_Ground_Sand", H, tone, YS, lambda k: ripples(k, 3))


def ground_cracked():
    return ground("SM_Desert_Ground_Cracked", H, tone, YS, lambda k: (cracks(k), ripples(k, 8, 6)))


def ground_yard():
    return ground("SM_Desert_Ground_Yard", H, tone, YS, lambda k: (track(k, H, (SAND[0], "#DBA468", "#C68E56"), far=20.5), ripples(k, 5, 5)))


# ---- rock ----------------------------------------------------------------------
def layered(k, at, sizes, seed, n=11, flat=True, lean=0.0):
    """A stack of rock layers. sizes: (radius x, radius y, height of the layer); each stands on the last."""
    rnd = random.Random(seed)
    wob = [rnd.uniform(.86, 1.12) for _ in range(n)]
    z = at[2]
    rows, cols = [], []
    for i, (rx, ry, h) in enumerate(sizes):
        w = [wob[j] * rnd.uniform(.96, 1.04) for j in range(n)]
        ring = lambda q, zz: [(at[0] + lean * (zz - at[2]) + rx * q * w[j] * math.cos(TAU * j / n), at[1] + ry * q * w[j] * math.sin(TAU * j / n), zz) for j in range(n)]
        rows += [ring(1.0, z), ring(.96, z + h)]
        cols += [STRATA[(i + seed) % len(STRATA)], None]
        z += h
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    tag = bm.faces.layers.int.new("tag")
    for i, (a, b) in enumerate(zip(vs, vs[1:])):
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))[tag] = i
    bm.faces.new(vs[-1])[tag] = len(rows)
    top = z

    def paint(co, nn, t):
        if t >= len(rows) - 1:
            return "#F2BE86"
        if t % 2:                      # the step between two layers
            return "#F0B47C" if nn.z > 0 else "#8E4636"
        c = STRATA[(t // 2 + seed) % len(STRATA)]
        return mix(c, "#7E4048", .28 * smoothstep(.1, -.8, nn.y * .6 - nn.x * .5))
    k.add(bm, paint, outward=False, flat=flat)
    return top


def rocks():
    k = Kit("SM_Desert_Rocks")
    layered(k, (0, 0, -.25), ((.95, .85, .42), (1.02, .92, .26), (.80, .74, .34), (.55, .5, .24)), 2, 8)
    layered(k, (-.55, 1.15, -.2), ((.55, .5, .36), (.60, .55, .2), (.40, .38, .2)), 4, 7)
    k.blob((.34, .30, .24), (-.9, -.85, .05), ROCK[1], 0, .12, 3)
    return done(k, ao=.35, sharp=30)


def pillar():
    """A balanced rock, 6 m high."""
    k = Kit("SM_Desert_Pillar")
    z = layered(k, (0, 0, -.4), ((1.7, 1.6, .9), (1.25, 1.2, .7), (.95, .9, .9), (.72, .7, .8), (.62, .60, .5)), 1, 10)
    layered(k, (.15, 0, z), ((1.0, 1.1, .35), (1.5, 1.6, .75), (1.35, 1.45, .55), (.85, .9, .4)), 3, 10)
    return done(k, ao=.4, ao_dist=.9, sharp=30)


def arch():
    """A natural arch beside the road, 9 m high."""
    k = Kit("SM_Desert_Arch")
    n, m = 14, 8
    rnd = random.Random(5)
    rows = []
    for i in range(n + 1):
        a = math.pi * i / n
        c = Vector((0, -5.2 * math.cos(a), -1.0 + 7.4 * math.sin(a) ** .85))
        d = Vector((0, -math.cos(a), math.sin(a) * 1.1)).normalized()
        r = 1.15 + .95 * abs(math.cos(a)) ** 1.5 + .25 * math.sin(i * 1.7)
        rows.append([c + d * r * math.cos(TAU * j / m) * rnd.uniform(.9, 1.1) + Vector((1, 0, 0)) * r * .95 * math.sin(TAU * j / m) * rnd.uniform(.9, 1.1) for j in range(m)])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for j in range(m):
            bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
    k.add(bm, lambda co, nn, f: mix(STRATA[int((co.z + 3) * .9 + f % m * .02) % len(STRATA)], "#F2BE86", .55 * smoothstep(.45, .9, nn.z)), flat=True)
    layered(k, (.3, 6.2, -.6), ((1.9, 1.8, .8), (1.4, 1.3, .6)), 6, 9)
    layered(k, (-.2, -6.1, -.6), ((2.1, 1.9, 1.0), (1.5, 1.5, .6)), 7, 9)
    return done(k, ao=.4, ao_dist=1.0, sharp=30)


def mesa():
    """A table mountain in the middle distance, 13 m high."""
    k = Kit("SM_Desert_Mesa")
    layered(k, (0, 0, -1.5), ((10.5, 9.0, 1.7), (8.6, 7.4, 1.5), (7.2, 6.2, 2.2), (6.9, 5.9, 1.2), (6.3, 5.4, 2.6), (6.7, 5.7, .8), (6.2, 5.2, 1.6), (5.6, 4.8, 1.1)), 0, 15)
    layered(k, (-2.0, 8.4, -1.5), ((3.6, 3.2, 1.8), (2.6, 2.3, 2.0), (2.3, 2.0, 1.6), (2.5, 2.2, .6), (1.8, 1.6, .9)), 2, 10)
    return done(k, ao=.35, ao_dist=1.4, sharp=30)


# ---- plants -------------------------------------------------------------------
def rib(k, path, radii, n=8):
    """A ribbed arm of a cactus with a round end."""
    def paint(co, nn, f):
        return three(CACTUS, .30 + .38 * (f % 2) + .22 * smoothstep(-.4, 1, nn.z))
    k.tube(path, radii, n, paint, caps=False)
    a, b = Vector(path[-2]), Vector(path[-1])
    r = radii[-1]
    k.blob((r * .98, r * .98, r * .9), b, CACTUS[1], 1)


def cactus():
    """Saguaro with two arms."""
    k = Kit("SM_Desert_Cactus")
    rib(k, [(0, 0, -.3), (0, 0, 1.2), (0, 0, 2.8), (0, 0, 4.2)], [.36, .40, .42, .36], 10)
    rib(k, [(0, .30, 1.7), (0, .95, 1.75), (0, 1.12, 2.1), (0, 1.12, 3.2)], [.22, .25, .26, .23])
    rib(k, [(0, -.30, 2.2), (0, -.80, 2.25), (0, -.95, 2.55), (0, -.95, 3.35)], [.19, .22, .23, .20])
    for x, y, z in ((-.1, .1, 4.56), (.12, -.12, 4.54), (-.05, 1.12, 3.43), (0, -.95, 3.55)):
        k.revolve([(.05, 0), (.13, .10), (.05, .09), (0, .13)], 6, "z", (x, y, z), "#F7C6D4")
    return done(k, ao=.3, sharp=180, grade=0)


def cactus_small():
    """Prickly pear and a barrel cactus."""
    k = Kit("SM_Desert_Cactus_Small")
    for (x, y, z), (ry, rz), turn in (((0, 0, .40), (.36, .46), 0), ((.02, -.38, .86), (.28, .34), 28), ((-.03, .36, .92), (.30, .36), -22), ((0, .10, 1.20), (.22, .27), 8), ((.0, -.62, 1.28), (.18, .22), 20)):
        k.blob((.10, ry, rz), (x, y, z), lambda co, nn, f: three(CACTUS, .35 + .45 * smoothstep(-.4, 1, nn.z)), 1, 0, 1, rot=(turn, 0, 0))
    for y, z in ((-.62, 1.52), (.10, 1.48), (.52, 1.24), (.28, 1.28), (-.28, 1.20)):
        k.blob((.07, .07, .09), (-.02, y, z), "#E77A9A", 0)
    k.revolve([(.25, -.1), (.36, .15), (.38, .34), (.28, .54), (.08, .62), (0, .60)], 12, "z", (-.25, 1.15, 0), color=lambda co, nn, f: three(CACTUS, .75 if f % 2 else .30))
    k.blob((.13, .13, .06), (-.25, 1.15, .62), "#F2B84C", 0)
    return done(k, ao=.3, sharp=180)


def scrub():
    """Dry bush."""
    k = Kit("SM_Desert_Scrub")
    rnd = random.Random(4)
    for i in range(15):
        a, up = i * 2.4, rnd.uniform(.35, 1.2)
        d = Vector((math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up)))
        L = rnd.uniform(.55, .85)
        s = Vector((-math.sin(a), math.cos(a), 0)) * .035
        m, t = d * L * .55, d * L
        for q0, q1 in ((Vector((0, 0, -.05)), m), (m, t), (m, m + d * L * .3 + s * 7), (m, m + d * L * .3 - s * 7)):
            quad(k, [q0 - s, q0 + s, q1], lambda co, nn, f: mix("#8C6A48", "#DDBE84", smoothstep(0, .7, co.z)))
            quad(k, [q0 + s, q0 - s, q1], "#8C6A48")
    return done(k, cull=False, sharp=180, ao=.15)


def tumbleweed():
    k = Kit("SM_Desert_Tumbleweed")
    rnd = random.Random(2)
    for i in range(12):
        m = xf((0, 0, .42), (rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)))
        pts = [Vector((.42 * math.cos(t), .42 * math.sin(t), .10 * math.sin(3 * t))) for t in [TAU * j / 7 for j in range(7)]]
        k.tube(pts, .018, 3, mix("#9C7850", "#D6B27C", rnd.random()), closed=True, caps=False, m=m)
    return done(k, cull=False, ao=.3, sharp=180)


def palm():
    """Date palm of the oasis with hanging fruit."""
    k = Kit("SM_Desert_Palm")
    rnd = random.Random(12)
    path = [(0, 0, -.3), (.03, .02, .4), (.12, .10, 2.6), (.05, .26, 5.0)]
    k.tube(path, [.36, .27, .21, .24], 8, lambda co, nn, f: mix("#7E5A3E", "#B98F62", .8 if int(co.z * 3) % 2 else .2), caps=False)
    top = Vector(path[-1])
    for i in range(11):
        up = i % 3 == 0
        frond(k, top + Vector((0, 0, .05)), TAU * i / 11 + rnd.uniform(-.12, .12), 2.1 * rnd.uniform(.9, 1.1), .95 if up else .5, .8 if up else 1.6, rnd, "#4B7F50", "#A3BD68")
    for i in range(3):
        a = 2.2 + 1.0 * i
        k.blob((.17, .17, .30), (top.x + .34 * math.cos(a), top.y + .34 * math.sin(a), top.z - .38), "#D98A3C", 1, .08, i)
    return done(k, ao=.3, sharp=60, grade=0)


# ---- small things ---------------------------------------------------------------
def skull():
    """The skull of an ox and some ribs in the sand."""
    k = Kit("SM_Desert_Bones")
    k.blob((.26, .20, .17), (0, 0, .22), BONE, 1)
    k.box((.36, .20, .14), (-.30, 0, .16), BONE, (0, -14, 0), bevel=.03, taper=(.9, .7))
    for s in (1, -1):
        k.blob((.055, .05, .055), (-.17, s * .125, .27), "#6E4C44", 0)
        k.tube([(.05, s * .16, .30), (.02, s * .40, .36), (-.05, s * .55, .56)], [.06, .045, .010], 5, "#D9C6A6", caps=False)
    for i in range(4):
        for s in (1, -1):
            x = .75 + .26 * i
            k.tube([(x, s * .05, .02), (x, s * .34, .30 - .03 * i), (x + .04, s * .20, .56 - .05 * i)], [.035, .035, .015], 4, BONE, caps=False)
    return done(k, ao=.3)


def post():
    """Reflector post of the highway, bent by the wind."""
    k = Kit("SM_Desert_Post")
    k.box((.10, .13, 1.25), (0, 0, .45), CREAM, (4, 2, 0), bevel=.015, drop="-z", taper=(.8, .8))
    k.box((.012, .09, .16), (-.055, -.045, .92), MUSTARD, (4, 2, 0), bevel=0, ao=False)
    k.box((.105, .135, .08), (0, -.05, .70), "#7A6A66", (4, 2, 0), bevel=0, ao=False)
    return done(k, ao=.2)


def fence():
    """3 m of crooked posts and wire."""
    k = Kit("SM_Desert_Fence")
    for x, t in ((-1.1, 5), (.4, -7)):
        k.tube([(x, 0, -.3), (x + t * .008, .02, .5), (x + t * .014, 0, 1.2)], [.075, .06, .05], 5, upright(WOOD_DARK, WOOD, 0, 1))
    for z in (.45, .85):
        k.tube([(-1.5, .06, z), (-.35, .06, z - .05), (.4, .06, z), (1.5, .06, z)], .012, 3, "#8C7A70", caps=False, ao=False)
    return done(k, ao=.2, grade=0)


def sign():
    """Old wooden arrow boards on a post."""
    k = Kit("SM_Desert_Sign")
    k.tube([(.06, 0, -.3), (.06, .04, 2.5)], [.09, .07], 6, upright(WOOD_DARK, WOOD, 0, 2))
    for z, y, L, c, tip in ((2.12, .15, 1.45, WOOD_LIGHT, 1), (1.68, -.10, 1.25, TEAL, -1)):
        k.prism([(-L / 2 * tip, -.17), (L / 2 * tip, -.17), ((L / 2 + .24) * tip, 0), (L / 2 * tip, .17), (-L / 2 * tip, .17)], .06, "x", (-.04, y, z), c, (tip * 4, 0, 0), bevel=.012)
        for i in range(3):
            k.box((.012, .06, .20), (-.076, y - .34 + .24 * i, z), CREAM, (0, 0, 0), bevel=0, ao=False)
    return done(k, ao=.25)


def drums():
    """Oil drums, a crate and a tyre."""
    k = Kit("SM_Desert_Drums")
    for x, y, c in ((0, 0, TEAL), (.15, .72, MUSTARD)):
        k.revolve([(.30, 0), (.30, .28), (.33, .30), (.30, .33), (.30, .60), (.33, .62), (.30, .65), (.30, .90), (.27, .91), (0, .89)], 11, "z", (x, y, 0), c)
    k.box((.72, .72, .62), (.1, -.85, .30), WOOD_LIGHT, bevel=.02, drop="-z")
    for s in (-.27, 0, .27):
        k.box((.74, .10, .64), (.1, -.85 + s, .30), WOOD, bevel=0, drop="-z")
    k.revolve([(.20, -.10), (.36, -.12), (.40, 0), (.36, .12), (.20, .10)], 12, "z", (-.75, .35, .10), "#3A3A42", closed=True)
    return done(k)


# ---- animals ------------------------------------------------------------------
def camel():
    """A camel with a saddle cloth."""
    k = Kit("SM_Desert_Camel")
    fur, belly = "#C99663", "#E8C798"
    skin = lambda co, nn, f: mix(belly, fur, smoothstep(1.25, 1.75, co.z))
    k.blob((.86, .40, .46), (.05, 0, 1.62), skin, 1)
    k.blob((.34, .27, .36), (.10, 0, 2.10), fur, 1)
    k.tube([(-.62, 0, 1.68), (-1.00, 0, 1.52), (-1.22, 0, 1.85), (-1.25, 0, 2.34)], [.26, .19, .14, .12], 7, fur, caps=False)
    k.tube([(-1.18, 0, 2.38), (-1.42, 0, 2.36), (-1.66, 0, 2.24)], [.15, .125, .08], 7, fur)
    k.blob((.055, .08, .05), (-1.70, 0, 2.22), "#7A5640", 0)
    for s in (1, -1):
        k.blob((.03, .03, .035), (-1.33, s * .125, 2.42), "#3A2A28", 0)
        k.revolve([(.045, 0), (.035, .08), (0, .13)], 4, "z", (-1.14, s * .09, 2.48), fur, (s * -30, 0, 0))
        for x in (-.52, .60):
            k.tube([(x, s * .22, 1.45), (x + .02, s * .23, .82), (x, s * .24, .78), (x, s * .24, -.02)], [.15, .075, .09, .055], 5, fur, caps=False)
            k.blob((.11, .09, .05), (x - .02, s * .24, .02), "#A8764A", 0)
    k.tube([(.88, 0, 1.75), (1.02, .02, 1.40), (1.0, .02, 1.05)], [.04, .03, .05], 4, fur, caps=False)
    for z0, z1, c, w in ((1.38, 2.02, PLUM, .43), (1.46, 1.58, MUSTARD, .445), (1.80, 1.88, CREAM, .44)):       # cloth
        for s in (1, -1):
            quad(k, [(-.38, s * w, z0), (-.36, s * w * .80, z1 + .05), (.56, s * w * .80, z1 + .05), (.58, s * w, z0)][::s], c, ao=False)
    k.box((.62, .52, .16), (.10, 0, 2.30), PLUM, bevel=.06)
    k.box((.10, .40, .28), (-.22, 0, 2.42), WOOD_DARK, bevel=.03)
    k.box((.10, .40, .24), (.40, 0, 2.40), WOOD_DARK, bevel=.03)
    return done(k, sharp=70)


# ---- buildings -----------------------------------------------------------------
def house():
    """Adobe house with round corners, beams and a turquoise door."""
    k = Kit("SM_Desert_House")
    clay = lambda co, nn, f: mix(ADOBE_DARK, ADOBE, smoothstep(0, 2.2, co.z)) if nn.z < .7 else "#F2CDA2"
    k.box((5.6, 6.6, 3.6), (0, 0, 1.5), clay, bevel=.22, seg=2, drop="-z")
    k.box((4.9, 5.9, .3), (0, 0, 3.22), "#C9935F", bevel=0, drop="-z")
    k.box((3.4, 3.4, 2.4), (.6, 1.3, 4.3), clay, bevel=.20, seg=2, drop="-z")
    for i in range(6):
        k.tube([(-3.15, -2.6 + 1.04 * i, 2.75), (-2.6, -2.6 + 1.04 * i, 2.75)], .09, 6, WOOD)
    for i in range(4):
        k.tube([(-1.45, .25 + .70 * i, 5.0), (-1.0, .25 + .70 * i, 5.0)], .08, 6, WOOD)
    door(k, "-x", 2.82, -.4, 1.0, 2.05, TEAL, .08, frame=WOOD)
    for y in (-2.2, 1.7):
        window(k, "-x", 2.82, y, 1.7, .75, .85, None, frame=TEAL)
    window(k, "-x", 1.12, 1.3, 4.35, .7, .8, None, frame=TEAL)
    for d in ("+y", "-y"):
        for x in (-1.2, 1.2):
            window(k, d, 3.32, x, 1.7, .7, .8, None, frame=TEAL)
    k.tube([(-2.2, 3.1, -.1), (-1.0, 3.35, 3.9)], .05, 5, WOOD_LIGHT)       # ladder
    k.tube([(-2.2, 3.55, -.1), (-1.0, 3.8, 3.9)], .05, 5, WOOD_LIGHT)
    for i in range(7):
        t = (i + .7) / 7.5
        k.tube([(-2.2 + 1.2 * t, 3.1 + .25 * t, 4 * t), (-2.2 + 1.2 * t, 3.55 + .25 * t, 4 * t)], .03, 4, WOOD)
    for y, r, c in ((-1.35, .26, "#B85E42"), (.55, .22, TEAL)):
        k.revolve([(r * .6, 0), (r, r * 1.1), (r * .7, r * 2), (r * .85, r * 2.2), (0, r * 1.9)], 9, "z", (-3.2, y, 0), c)
    for i in range(6):
        k.blob((.08, .08, .20), (-2.92, 2.35 + .11 * (i % 2), 2.4 - .24 * i), "#C96A3C", 0)
    return done(k, ao_dist=.9, sharp=50)


def station():
    """A lonely filling station: a roof on two posts, two pumps and a shop."""
    k = Kit("SM_Desert_Station")
    k.box((8.0, 9.2, .22), (-1.2, 0, .03), "#CDB8A4", bevel=.02, drop="-z")
    k.box((4.0, 6.0, 3.1), (1.6, 0, 1.6), wash("#D9C4A4", CREAM, 0, 2.6), bevel=.05, drop="-z")
    k.box((4.3, 6.3, .5), (1.6, 0, 3.35), TEAL, bevel=.04)
    k.box((4.35, 6.35, .12), (1.6, 0, 3.30), MUSTARD, bevel=0)
    k.box((4.4, 7.6, .34), (-2.9, 0, 4.1), CREAM, bevel=.05)
    k.box((4.45, 7.65, .12), (-2.9, 0, 4.1), TEAL, bevel=0)
    for y in (-2.4, 2.4):
        k.tube([(-2.9, y, .1), (-2.9, y, 4.0)], .13, 7, CREAM, caps=False)
        k.box((.55, .75, 1.35), (-2.9, y * .42, .80), TEAL if y > 0 else MUSTARD, bevel=.10, drop="-z")
        k.box((.03, .5, .34), (-3.19, y * .42, 1.18), "#FFF2CC", bevel=0, lit=True)
        k.revolve([(.0, 1.50), (.22, 1.56), (.25, 1.74), (.16, 1.92), (0, 1.96)], 9, "z", (-2.9, y * .42, 0), "#FFF2CC", lit=True, ao=False)
        k.tube([(-2.9, y * .42 + .4, 1.1), (-3.1, y * .42 + .58, .6), (-3.0, y * .42 + .45, .9)], .025, 4, "#3A3A42", caps=False)
    door(k, "-x", .42, 1.7, 1.0, 2.1, TEAL, .14, frame=WOOD)
    k.box((.05, 3.0, 1.35), (-.42, -1.1, 1.75), WOOD, bevel=0)
    k.box((.05, 2.8, 1.15), (-.45, -1.1, 1.75), "#FFE3A8", bevel=0, lit=True, ao=False)
    k.tube([(-5.0, 4.2, 0), (-5.0, 4.2, 6.2)], .10, 6, "#8C7A70", caps=False)
    k.revolve([(.0, -.10), (1.0, -.12), (1.05, 0), (1.0, .12), (0, .10)], 14, "x", (-5.0, 4.2, 6.6), CREAM)
    k.revolve([(.75, .125), (0, .13)], 5, "x", (-5.0, 4.2, 6.6), TEAL, (0, 0, 180))
    return done(k, ao_dist=.9)


def ruin():
    """Columns and an arch of an old temple, half buried."""
    k = Kit("SM_Desert_Ruin")
    stone = lit("#B98A62", "#F2D6AA", -.6, .9)
    rnd = random.Random(6)
    for i, (y, h) in enumerate(((-4.4, 3.0), (-2.2, 5.2), (0, 5.2), (2.2, 5.2), (4.4, 1.7))):
        k.box((1.3, 1.3, .5), (0, y, .1), stone, bevel=.05, drop="-z")
        k.revolve([(.55, .3), (.50, .5), (.46, h * .5), (.44, h)] + ([(.42, h), (.62, h + .35), (.62, h + .45), (0, h + .45)] if h > 5 else [(0, h - .3)]), 10, "z", (0, y, 0), stone, flat=True)
    k.box((1.3, 3.5, .7), (0, -1.1, 5.95), stone, bevel=.06)
    k.box((1.3, 2.0, .7), (0, 1.75, 5.95), stone, bevel=.06)
    k.box((1.5, 5.8, .28), (0, .05, 6.42), stone, bevel=.04)
    k.revolve([(0, -1.2), (.44, -1.2), (.46, 1.0), (0, 1.0)], 10, "y", (-2.0, -3.2, .30), stone, (0, 0, 24), flat=True)
    k.box((1.0, .9, .8), (-2.2, 3.4, .2), stone, (8, 14, 20), bevel=.06)
    k.box((.5, 9.6, 2.6), (2.6, 0, .9), stone, bevel=.05, drop="-z", taper=(.9, .92))
    for y in (-3, 0, 3):
        k.box((.05, .9, 1.4), (2.33, y, 1.1), "#A97850", bevel=0)
    drift(k, -1.2, 1.5, 2.6, 2.4, .55, SAND[1], 3, 9)
    return done(k, ao_dist=.9, sharp=35)


def tent():
    """A caravan's tent with carpets."""
    k = Kit("SM_Desert_Tent")
    n = 8
    for i in range(n):
        y0, y1 = -2.6 + 5.2 * i / n, -2.6 + 5.2 * (i + 1) / n
        c = (CREAM, PLUM)[i % 2]
        h = lambda y: 2.95 + .28 * math.cos(y * 2.4)
        for pts, col in (([(-1.9, y0, 1.75), (0, y0, h(y0)), (0, y1, h(y1)), (-1.9, y1, 1.75)], c), ([(0, y0, h(y0)), (2.3, y0, .0), (2.3, y1, .0), (0, y1, h(y1))], c)):
            quad(k, pts, col)
            quad(k, pts[::-1], rgb(col) * .72)
        quad(k, [(-1.9, y0, 1.50), (-1.9, y0, 1.75), (-1.9, y1, 1.75), (-1.9, y1, 1.50)], MUSTARD if i % 2 else TEAL)
    for s in (1, -1):
        quad(k, [(-.2, s * 2.6, 0), (0, s * 2.6, 2.8), (2.3, s * 2.6, 0)][::-s], CREAM)
        quad(k, [(-.2, s * 2.6, 0), (0, s * 2.6, 2.8), (2.3, s * 2.6, 0)][::s], "#B99C86")
        k.tube([(-1.9, s * 2.5, -.2), (-1.9, s * 2.5, 1.95)], .05, 5, WOOD_DARK, caps=False)
        k.tube([(-1.9, s * 2.5, 1.7), (-3.2, s * 3.0, 0)], .015, 3, WOOD_LIGHT, caps=False)
    k.tube([(0, 0, 0), (0, 0, 3.55)], .06, 5, WOOD_DARK, caps=False)
    k.box((2.6, 3.4, .06), (-1.2, 0, .04), "#B8506E", bevel=0, drop="-z")
    k.box((2.2, 3.0, .065), (-1.2, 0, .045), MUSTARD, bevel=0, drop="-z")
    k.box((1.9, 2.7, .07), (-1.2, 0, .05), "#B8506E", bevel=0, drop="-z")
    for x, y, c in ((-.3, -1.1, TEAL), (-.2, -.3, MUSTARD), (-.3, .6, PLUM)):
        k.box((.35, .65, .32), (x, y, .24), c, (0, 0, 12 * y), bevel=.09, seg=2)
    k.revolve([(.16, .06), (.24, .20), (.10, .36), (.13, .44), (0, .42)], 8, "z", (-1.7, 1.0, 0), "#D9B45E")
    return done(k, cull=False, ao=.3)


def oasis():
    """Water, reeds and grass between the dunes. Palms stand round it."""
    k = Kit("SM_Desert_Oasis")
    n = 16
    wob = [1 + .10 * math.sin(TAU * i / n * 2 + .5) + .06 * math.sin(TAU * i / n * 3 + 1) for i in range(n)]
    at = lambda i, q, z: (3.4 * q * wob[i] * math.cos(TAU * i / n), 4.8 * q * wob[i] * math.sin(TAU * i / n), z)
    rings, cols = ((1.42, -.25), (1.24, .16), (1.06, .16), (.98, .06), (.55, .06)), (SAND[1], "#A9B45E", "#7FA84E", "#5CC7BE", "#2A9CA8")
    bm = bmesh.new()
    rows = [[bm.verts.new(at(i, q, z)) for i in range(n)] for q, z in rings]
    look = {tuple(round(c, 4) for c in v.co): cols[j] for j, row in enumerate(rows) for v in row}
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rows[-1])
    k.add(bm, lambda co, nn, f: look[tuple(round(c, 4) for c in co)], outward=False)
    rnd = random.Random(8)
    for i in range(26):
        a = TAU * i / 26 + rnd.uniform(-.1, .1)
        q = rnd.uniform(1.02, 1.2)
        o = Vector((3.4 * q * math.cos(a), 4.8 * q * math.sin(a), .05))
        for b in range(3):
            t = a + b * 2.1
            d, s = Vector((math.cos(t), math.sin(t), 0)), Vector((-math.sin(t), math.cos(t), 0)) * .05
            tip = o + d * .22 + Vector((0, 0, rnd.uniform(.6, 1.15)))
            quad(k, [o - s, o + s, tip], lambda co, nn, f: mix("#4B8A4E", "#B5CF72", smoothstep(.1, 1.1, co.z)))
            quad(k, [o + s, o - s, tip], "#4B8A4E")
    for x, y, r in ((-2.9, 3.9, .45), (-3.3, -3.2, .55), (3.0, -4.0, .5)):
        k.blob((r, r * 1.1, r * .65), (x, y, .15), lambda co, nn, f: mix(ROCK[0], ROCK[2], smoothstep(-.5, .9, nn.z)), 1, .12, int(r * 20), flat=True)
    return done(k, cull=False, ao=.2, sharp=40)


# ---- backdrop --------------------------------------------------------------------
def hills():
    """Table mountains and needles in red layers behind long dunes."""
    k = Kit("SM_Desert_Hills")
    rnd = random.Random(9)
    far_strata = [mix(c, "#D9A07E", .45) for c in STRATA]

    def table(deg, r, h, w, seed, steps=6, n=9):
        a = math.radians(deg)
        c, d, t = Vector((r * math.cos(a), r * math.sin(a), 0)), Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        q = random.Random(seed)
        prof = [(1.55, -5), (1.16, h * .20)] + [(1.0 - .05 * i + (.035 if i % 2 else 0), h * (.20 + .80 * i / steps)) for i in range(steps + 1)]
        wob = [q.uniform(-.10, .10) for _ in range(n + 1)]
        rows = []
        for f, z in prof:
            rows.append([c + t * w * f * (-1 + 2 * i / n) - d * (w * .55 * f * math.sin(math.pi * i / n) * (1 + wob[i] * 1.6) + (w * .10 if i % 2 else 0)) + Vector((0, 0, z + (h * wob[i] * .22 if z >= h * .98 else 0))) for i in range(n + 1)])
        for j, (p, s) in enumerate(zip(rows, rows[1:])):
            for i in range(n):
                bm = bmesh.new()
                face = bm.faces.new([bm.verts.new(v) for v in (p[i], p[i + 1], s[i + 1], s[i])])
                face.normal_update()
                if face.normal.dot(d) > 0:
                    face.normal_flip()
                col = mix("#C97E58", "#E0A06E", rnd.random() * .5) if j == 0 else far_strata[(j + seed) % len(far_strata)]
                k.add(bm, mix(col, "#8E5A70", .04 + .34 * smoothstep(.45, .8, (i + .5) / n + wob[i])), outward=False, flat=True)
    for deg, r, h, w, seed in ((-88, 236, 46, 34, 1), (-54, 240, 58, 40, 2), (-23, 236, 48, 27, 3), (17, 240, 62, 32, 4), (51, 238, 50, 42, 5), (86, 236, 54, 34, 6)):
        table(deg, r, h, w, seed)
    for deg, r, h, w, seed in ((-9, 226, 54, 7, 7), (-37, 222, 40, 6, 8), (4, 230, 38, 6, 9), (34, 222, 46, 7, 10), (68, 224, 38, 7, 11)):       # needles
        table(deg, r, h, w, seed, 5, 5)
    crest = lambda h, amp, ph: (lambda a: h + amp * (abs(math.sin(a * 4.2 + ph)) ** .7 + .4 * math.sin(a * 9 + ph)))
    band(k, 204, 56, crest(9, 8, .4), "#D99A60", "#F2C48A")
    band(k, 176, 56, crest(4.5, 5.5, 2.0), "#E0A468", "#F8D8A0")
    return finish_hills(k)


def grain():
    """One grain of sand in the wind: a flat streak."""
    k = Kit("SM_FX_Sand")
    k.box((.34, .012, .012), (0, 0, 0), "#FFF1D2", bevel=0)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


# ---- obstacles -------------------------------------------------------------------
JEEP, COLUMN, SIGNS = 48, 51, 52


def obs_jeep():
    """A loaded off-road car. Its back with the spare wheel faces the player."""
    k = PaletteKit("SM_Desert_Obs_Van", JEEP)
    k.box((3.9, 1.30, .24), (0, 0, .60), "dark", bevel=.04)
    k.hull([(-2.0, 1.86, .72, 1.08, .10), (.70, 1.86, .72, 1.08, .10)], "paint1", round_end=.05, seg=2)
    k.hull([(.66, 1.72, .60, 1.04, .10), (1.86, 1.60, .56, 1.00, .12), (2.02, 1.52, .46, .98, .12)], "paint1", round_end=.05, seg=2)
    k.hull([(-1.95, 1.70, .86, 1.80, .14), (.52, 1.70, .86, 1.80, .14), (.78, 1.62, .62, 1.70, .12)], "light", round_end=.05, seg=2)
    k.box((2.74, 1.875, .10), (-.65, 0, 1.36), "accent", bevel=0)
    k.prism(rounded_rect(1.10, .46, .08, 2), .03, "x", (-1.965, 0, 1.86), "glass", drop="+x", bevel=.01)
    for s in (1, -1):
        for x in (-1.35, -.45, .35):
            k.prism(rounded_rect(.68, .44, .08, 2), .03, "y", (x, s * .855, 1.84), "glass", bevel=.01)
        for x in (-1.20, 1.25):
            k.revolve([(.26, 0), (.46, .03), (.50, .10), (.50, .24), (.45, .30), (.28, .30), (.22, .24), (0, .24)], 14, "z", (x, s * .64, .50), rot=(-90 * s, 0, 0), bands=["rubber"] * 5 + ["accent", "steel"])
            k.fender((x, .68 if s > 0 else -1.0, .50), .53, .32, 15, 165, "dark", thick=.07, n=8, lip=None)
        k.lamp((-2.02, s * .76, 1.12), .09, "red", rim="light", n=12)
        k.lamp((-2.02, s * .76, .90), .065, "amber", rim="light", n=10)
        k.box((.34, .12, .46), (-1.80, s * .60, 2.50), ("paint2", "accent")[s > 0], bevel=.03)
    k.revolve([(.16, 0), (.40, .03), (.46, .08), (.46, .22), (.40, .27), (.20, .28), (.16, .22), (0, .22)], 16, "z", (-1.98, 0, 1.12), rot=(0, -90, 0), bands=["rubber"] * 5 + ["accent", "steel"])
    k.stripes(1.78, .18, .10, 9, .18, ["amber", "dark"], .02, m=xf((-2.08, 0, .58)))
    k.box((2.5, 1.60, .06), (-.70, 0, 2.28), "steel", bevel=.01)
    for y in (-.80, .80):
        k.box((2.5, .05, .14), (-.70, y, 2.36), "steel", bevel=0)
    for x, y, sx, sy, sz, c in ((-1.05, 0, .8, .85, .34, "extra"), (-.15, .30, .75, .70, .26, "paint2"), (-.15, -.42, .72, .55, .36, "extra")):
        k.box((sx, sy, sz), (x, y, 2.31 + sz / 2), c, bevel=.06)
    k.revolve([(0, -.55), (.15, -.55), (.15, .55), (0, .55)], 8, "y", (.42, 0, 2.46), "accent")
    k.tube([(.95, .80, 1.5), (.95, .95, 1.5), (.95, .95, 2.65)], .045, 6, "dark")
    return k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12, sharp=40)


def obs_column():
    """A stone column that fell over two lanes, with warning boards."""
    k = PaletteKit("SM_Desert_Obs_Pipes", COLUMN)
    n = 14
    cuts = (-2.17, -1.36, -1.28, -.34, -.28, .72, .80, 1.62)
    rows = []
    for i, y in enumerate(cuts):
        r = .56 - .02 * abs(y) - (.045 if i % 2 == 0 and i else 0)
        rows.append([((r * (1 if j % 2 else .94)) * math.cos(TAU * j / n), y, .60 + (r * (1 if j % 2 else .94)) * math.sin(TAU * j / n)) for j in range(n)])
    k.loft(rows, lambda co, nn, f: "paint2" if nn.z > .35 else "paint1" if nn.z > -.4 else "dark")
    k.box((1.22, .34, 1.18), (0, 1.86, .62), lambda co, nn, f: "paint2" if nn.z > .5 else "paint1", (0, 0, 0), bevel=.05)
    k.box((1.36, .14, 1.34), (0, 2.08, .68), "light", bevel=.04)
    for x, y, r in ((-.60, -1.55, .15), (.58, -.4, .17), (-.60, 1.1, .13)):
        k.blob((r, r * 1.3, r), (x, y, r * .6), "paint1", 1, .12, int(y * 9), floor=-r * .6)
    k.blob((.62, 1.6, .14), (.10, -.4, .02), "foam", 1, .06, 3, floor=0)
    for y in (-.80, .80):
        k.stripes(.72, .26, .04, 5, .20, ["red", "light"], .008, m=xf((-.69, y, .44)))
        k.box((.05, .07, .60), (-.66, y, .28), "extra", bevel=0)
    for y in (-1.95, 1.60):
        k.lamp((-.60, y, 1.18), .09, "amber", rim="extra", n=12)
        k.box((.06, .06, 1.1), (-.56, y, .56), "extra", bevel=0)
    return fit_length(k.finish(ao=.5, ao_dist=.5, top=.06, grade=.12, sharp=35))


def obs_barrier():
    """Striped boards on crates, with sand bags."""
    k = PaletteKit("SM_Desert_Obs_Barrier", SIGNS)
    for y in (-.72, .72):
        k.box((.48, .50, .50), (.06, y, .26), "extra", bevel=.025)
        for z in (.10, .42):
            k.box((.50, .52, .07), (.06, y, z), "accent", bevel=.01)
        k.box((.08, .10, .66), (-.08, y, .82), "accent", bevel=.015)
        k.lamp((-.12, y, 1.20), .10, "amber", rim="dark", n=12)
        k.revolve([(.10, 0), (.12, .02), (.09, .05), (0, .055)], 10, "x", (-.08, y, 1.20), "dark")
    for z, h in ((.90, .32), (.52, .24)):
        k.stripes(2.06, h, .07, 7, h * .8, ["paint1", "light"], .02, m=xf((-.24, 0, z)))
    for i, (y, z) in enumerate(((-.22, .09), (.24, .09), (.02, .25))):
        k.blob((.22, .27, .10), (.06, y, z), "foam", 1, .05, i)
    k.revolve([(.0, .74), (.05, .75), (.05, .80), (0, .82)], 6, "z", (.05, .72, -.25), "dark")
    cone(k, (-.20, -.02, 0), .60)
    return k.finish(ao=.45, ao_dist=.35, top=.05, grade=.12, sharp=42)


GROUPS = {
    "desert_road": road_group("SM_Desert", **ROAD),
    "desert_ground": (lambda: [ground_sand(), ground_cracked(), ground_yard()], [1150] * 3),
    "desert_rock": (lambda: [rocks(), pillar(), arch(), mesa()], [320, 360, 560, 660]),
    "desert_plants": (lambda: [cactus(), cactus_small(), scrub(), tumbleweed(), palm()], [620, 620, 200, 560, 720]),
    "desert_props": (lambda: [skull(), post(), fence(), sign(), drums(), camel(), oasis(), tent()], [480, 100, 120, 260, 560, 720, 560, 540]),
    "desert_landmarks": (lambda: [house(), station(), ruin(), hills()], [1300, 1100, 1040, 2600]),
    "desert_obstacles": (lambda: [obs_jeep(), obs_column(), obs_barrier(), grain()], [3050, 1500, 1800, 20]),
}
