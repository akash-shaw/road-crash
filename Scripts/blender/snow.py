"""Snow: a mountain road that the plough has just cleared. Warm wood and lit windows against blue-white snow.

Snow is never pure white: its body is a light blue, its shadow sky blue, and only the top edges are nearly white. So the
stars, bottles and red obstacles stay the brightest things. Fronts face -X, towards the player.
"""
from buildings import chimney, door, gable, pane, spot, window
from env import *
from farm import WOOD, WOOD_DARK, WOOD_LIGHT, boulder, upright, wheel
from foliage import three, trunk
from pkit import PaletteKit, side
from props import cone

H = terrain.snow
SHADE, BODY, LIGHT = "#9DBADB", "#D3E2F1", "#F3F6FA"
LOG, LOG_LIGHT, LOG_DARK = "#8A5A3C", "#AC7850", "#5E3C2A"
ICE, ICE_LIGHT, ICE_DARK = "#8FC3DE", "#CBE6F2", "#5E97BC"
BARK = "#6A5348"
SNOW = (SHADE, BODY, LIGHT)
snowy = lit(SHADE, LIGHT, -.5, .95)


def cap(k, size, loc, rot=(0, 0, 0), m=None, seed=0):
    """A soft layer of snow on something flat."""
    k.box(size, (loc[0], loc[1], loc[2] + size[2] / 2), snowy, rot, bevel=min(size[2] * .45, .12), taper=(.88, .88), drop="-z", m=m, ao=False)


def heap(k, r, at, seed=0, sub=1, noise=.06):
    k.blob(r, at, snowy, sub, noise, seed, floor=-.25)


# ---- road and ground --------------------------------------------------------
def on_road(k, rnd, style):
    """Snow that the plough left: a thick uneven edge on both sides, and thin tongues that the wind blew over it."""
    for s in (1, -1):
        bm = bmesh.new()
        rows = []
        for i in range(21):
            w = smoothstep(0, 2.5, 1.5 * i) * smoothstep(0, 2.5, 30 - 1.5 * i)
            inner = 4.22 + rnd.uniform(-.16, .10) * w
            rows.append([bm.verts.new((1.5 * i, s * y, z)) for y, z in ((inner, .003), (inner + .13, .10 + .05 * rnd.random() * w), (4.62, .19 + .06 * rnd.random() * w), (5.1, .06))])
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                q = (a[j], b[j], b[j + 1], a[j + 1])
                bm.faces.new(q if s > 0 else q[::-1])
        k.add(bm, lambda co, nn, f: mix(SHADE, LIGHT, smoothstep(0, .20, co.z)), outward=False)
    count = {"A": 3, "B": 5, "C": 7}[style]
    for i in range(count):
        s = rnd.choice((1, -1))
        x = 3 + 24 * (i + rnd.uniform(.2, .8)) / count
        drift(k, x, s * rnd.uniform(3.75, 4.15), rnd.uniform(.9, 2.0), rnd.uniform(.16, .36), .02, mix(BODY, LIGHT, .3), seed=i * 7 + count)
    if style != "A":            # packed snow between the wheel marks
        for i in range(5):
            x, y = 4 + 5 * i, rnd.choice((-2.5, 0, 2.5)) + rnd.uniform(-.2, .2)
            drift(k, x, y, rnd.uniform(.8, 1.5), rnd.uniform(.05, .11), .008, mix(T_ASPHALT, BODY, .32), seed=i * 13 + count)


T_ASPHALT = "#747C8C"
ROAD = dict(asphalt=T_ASPHALT, line="#F4EBD2", edge="#A4B4CA", gravel=BODY, gravel_dry=SHADE, stones=("#B9CBE0", "#E4ECF5"), wear=1.7,
            bed=("#8A6350", "#7A5443", "#694637", "#46302A", "#2C2224", "#C9DCEB", "#6B7D97"), bite=("#573A30", "#96705A"), slab=("#DDEAF6", "#A2B6D0"), clods=("#94684F", "#EAF1F8"), pebbles=("#DCE8F4", "#A9BFD8"),
            rubble=dict(A=("#C6D6E8", "#8A96AB", "#677289"), B=("#A9BDD6", "#D3E1F0", "#F1F5FA"), C=("#5C4036", "#86604C", "#E3ECF5"), D=("#DDE8F4", "#B2C2D8", "#677289")),
            gully=False, extra=on_road)

YS = [4.4, 4.75, 5.15, 5.6, 6.2, 7.0, 8.2, 10, 12.5, 16.5, 22, 30, 42, 60]


def tone(x, y):
    a = abs(y)
    slope = (H(x + .4, y) - H(x - .4, y)) / .8 - (H(x, y + .4) - H(x, y - .4)) / .8 * (1 if y < 0 else -1) * .6
    t = .55 + .22 * math.sin(TAU * x / 30 * 2 + a * .33 + (0 if y > 0 else 2)) + 1.1 * max(-.35, min(.35, slope))
    return three(SNOW, max(.08, min(.97, t)))


def tufts(k, seed, n=8):
    """Dry grass and stones that look out of the snow."""
    rnd = random.Random(seed)
    for i in range(n):
        x, y = 1.5 + 27 * (i + rnd.random() * .8) / n, rnd.choice((1, -1)) * rnd.uniform(6.6, 9.5)
        z = H(x, y)
        if i % 3 == 0:
            boulder(k, (.28, .24, .20), (x, y, z), i + seed, 0, False)
            continue
        for b in range(3):
            a = TAU * b / 3 + rnd.random()
            d = Vector((math.cos(a), math.sin(a), 0))
            o, s = Vector((x, y, z - .05)) + d * .04, Vector((-d.y, d.x, 0)) * .035
            bm = bmesh.new()
            v = [bm.verts.new(q) for q in (o - s, o + d * .05, o + s, o + d * .16 + Vector((0, 0, rnd.uniform(.28, .46))))]
            for p, q in ((0, 1), (1, 2), (2, 0)):
                bm.faces.new((v[p], v[q], v[3]))
            k.add(bm, lambda co, nn, f, z=z: mix("#8C7A5E", "#D9C79C", smoothstep(0, .4, co.z - z)), outward=False)


def ground_field():
    return ground("SM_Snow_Ground_Field", H, tone, YS, lambda k: tufts(k, 5))


def ground_tracks():
    """Two lines of ski tracks cross the snow beside the road."""
    def ski(k):
        tufts(k, 9, 5)
        for s, y0 in ((1, 9.4), (-1, 11.2)):
            for off in (0, .34):
                pts = [(30 * i / 14, s * (y0 + off + 1.1 * math.sin(TAU * i / 14))) for i in range(15)]
                bm = bmesh.new()
                rows = [[bm.verts.new((x, y + q, H(x, y + q) + .035)) for q in (-.075, .075)] for x, y in pts]
                for a, b in zip(rows, rows[1:]):
                    bm.faces.new((a[0], b[0], b[1], a[1]))
                k.add(bm, "#93B3D6", outward=False)
    return ground("SM_Snow_Ground_Ski", H, tone, YS, ski)


def ground_yard():
    return ground("SM_Snow_Ground_Yard", H, tone, YS, lambda k: (track(k, H, (BODY, "#B9C6D6", "#93A3BA")), tufts(k, 3, 4)))


# ---- trees -------------------------------------------------------------------
def fir(name, tiers, height, seed, trunk_r=.2):
    """Every branch carries snow; the needles show below it."""
    k = Kit(name)
    trunk(k, [(0, 0, SINK - .1), (0, 0, .3), (0, 0, height * .25)], [trunk_r * 1.5, trunk_r, trunk_r * .8], 6)
    rnd = random.Random(seed)
    low, high = "#2F5B52", "#4B8470"
    for t, (z0, z1, r, n) in enumerate(tiers):
        ring = lambda q, z, w=0: [(r * q * (1 + (w if i % 2 else -w)) * math.cos(TAU * (i + .37 * t) / n), r * q * (1 + (w if i % 2 else -w)) * math.sin(TAU * (i + .37 * t) / n), z + (-.14 if i % 2 else .06) * r * (q > .7)) for i in range(n)]
        for rows, color in (((ring(1, z0, .13), ring(.60, z0 + (z1 - z0) * .30, .10)), lambda co, nn, f: mix(low, high, .35 + .12 * t + .4 * smoothstep(-.2, .9, nn.z))),
                            ((ring(.70, z0 + (z1 - z0) * .24, .15), ring(.42, z0 + (z1 - z0) * .52)), lambda co, nn, f: three(SNOW, .30 + .45 * smoothstep(-.5, 1, nn.z) + .06 * t))):
            bm = bmesh.new()
            a, b = ([bm.verts.new(p) for p in row] for row in rows)
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            if rows[1][0][2] > z0 + (z1 - z0) * .3:
                tip = bm.verts.new((rnd.uniform(-.03, .03), 0, z1))
                for i in range(n):
                    bm.faces.new((b[i], b[(i + 1) % n], tip))
            k.add(bm, color, outward=False)
        bm = bmesh.new()
        a, b = [bm.verts.new(p) for p in ring(1, z0, .13)], [bm.verts.new(p) for p in ring(.40, z0 + .2)]
        for i in range(n):
            bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]))
        k.add(bm, "#264A44", outward=False)
    return done(k, ao=.35, ao_dist=.6, sharp=60)


def pine():
    return fir("SM_Snow_Pine", ((.75, 2.6, 1.72, 14), (1.85, 3.8, 1.42, 12), (3.0, 4.9, 1.08, 12), (4.15, 6.3, .72, 10)), 6.3, 3)


def pine_small():
    return fir("SM_Snow_Pine_Small", ((.35, 1.35, .88, 10), (.95, 2.0, .68, 10), (1.5, 2.8, .44, 8)), 2.8, 6, .10)


def birch():
    """Bare, with snow in the forks."""
    k = Kit("SM_Snow_Birch")
    white = lambda co, nn, f: "#55504E" if int(co.z * 3.1) % 3 == 0 and nn.y > .2 else mix("#A9A39E", "#EFEAE2", smoothstep(0, 1.6, co.z))
    k.tube([(0, 0, SINK - .1), (.02, 0, .4), (.10, .05, 2.2), (.02, .12, 4.0), (.08, .10, 5.4)], [.17, .13, .10, .07, .03], 6, white, caps=False)
    rnd = random.Random(8)
    for i in range(11):
        z = 1.7 + .30 * i
        a = i * 2.4
        L = (1.5 - .09 * i) * rnd.uniform(.85, 1.1)
        o = Vector((.07, .08, z))
        d = Vector((math.cos(a), math.sin(a), 0))
        mid, end = o + d * L * .5 + Vector((0, 0, L * .38)), o + d * L + Vector((0, 0, L * .62))
        k.tube([o, mid, end], [.045, .030, .012], 4, "#8B807A", caps=False)
        k.tube([mid + Vector((0, 0, .03)), end + Vector((0, 0, .025))], [.045, .030], 4, snowy, ao=False)
        side_ = Vector((-d.y, d.x, 0)) * (1 if i % 2 else -1)
        k.tube([mid, mid + (d * .4 + side_ * .5) * L * .5 + Vector((0, 0, L * .30))], [.024, .009], 3, "#7C716C", caps=False)
    return done(k, ao=.2, sharp=70)


def bush():
    k = Kit("SM_Snow_Bush")
    rnd = random.Random(4)
    for i in range(9):          # red-brown twigs under a cushion of snow
        a = TAU * i / 9
        k.tube([(.12 * math.cos(a), .12 * math.sin(a), -.1), (.62 * math.cos(a), .62 * math.sin(a), rnd.uniform(.45, .72))], [.026, .010], 3, "#7B4A3E", caps=False)
    heap(k, (.52, .56, .30), (0, .05, .50), 3)
    heap(k, (.32, .30, .20), (-.32, -.45, .34), 8, 0)
    heap(k, (.28, .30, .18), (-.25, .52, .32), 5, 0)
    return done(k, ao=.35)


# ---- small things --------------------------------------------------------------
def rocks():
    k = Kit("SM_Snow_Rocks")
    for r, at, seed, sub in (((.95, .80, .75), (.15, -.10, .30), 3, 1), ((.60, .55, .45), (-.62, .65, .14), 12, 1), ((.45, .42, .34), (-.50, -.85, .10), 7, 0)):
        k.blob(r, at, lambda co, nn, f: mix("#6F7C90", "#A3AFC0", smoothstep(-.6, .7, nn.z)), sub, .12, seed, flat=True, rot=(0, 0, seed * 37))
        heap(k, (r[0] * .92, r[1] * .92, r[2] * .42), (at[0], at[1], at[2] + r[2] * .66), seed + 1)
    return done(k)


def mound():
    """A heap that the plough has pushed together."""
    k = Kit("SM_Snow_Mound")
    for r, at, seed in (((1.5, 1.0, .72), (0, 0, .05), 2), ((.85, .75, .50), (-1.1, .35, .02), 6), ((.7, .7, .42), (1.2, -.30, .02), 9)):
        k.blob(r, at, snowy, 1, .10, seed, floor=-.2)
    for x, y, z, r in ((-.75, -.72, .16, .20), (.35, -.92, .12, .16), (-1.75, -.1, .10, .15), (.2, .2, .74, .17)):
        k.box((r * 1.5, r * 1.3, r * 1.2), (x, y, z), snowy, (12, 20, x * 50), bevel=.04, ao=False)
    return done(k, ao=.25)


def pole():
    """Marks the edge of the road when the snow is deep."""
    k = Kit("SM_Snow_Pole")
    k.tube([(0, 0, -.3), (0, 0, 2.05)], .040, 6, "#4E4A50", caps=True)
    for z in (.85, 1.35, 1.82):
        k.revolve([(.052, z), (.052, z + .20)], 6, "z", color="#E27B3E", lit=z > 1.8, ao=False)
    heap(k, (.22, .22, .16), (0, 0, .0), 2, 0)
    return done(k, ao=.2, grade=0)


def fence():
    """3 m of dark wooden rails, each with its own snow."""
    k = Kit("SM_Snow_Fence")
    for x in (-1.0, .5):
        k.box((.15, .15, 1.35), (x, 0, .45), upright(LOG_DARK, LOG, 0, 1), bevel=0, drop="-z")
        cap(k, (.24, .24, .13), (x, 0, 1.10))
    for z, tilt in ((.38, 1.2), (.80, -1)):
        k.box((3.0, .07, .13), (0, -.02, z), LOG, (0, tilt, 0), bevel=0)
        k.box((2.9, .12, .06), (0, -.02, z + .09), snowy, (0, tilt, 0), bevel=0, taper=(1, .5), drop="-z", ao=False)
    return done(k, ao_dist=.25, grade=0)


def snowman():
    k = Kit("SM_Snow_Snowman")
    for r, z in ((.62, .48), (.45, 1.27), (.31, 1.86)):
        k.revolve([(r * math.sin(math.radians(a)), z - r * .93 * math.cos(math.radians(a))) for a in (20, 48, 75, 100, 125, 150, 180)], 12, "z", color=snowy)
    for y in (-.11, .11):
        k.blob(.042, (-.275, y, 1.95), "#2F3440", 0)
    for z in (1.16, 1.33, 1.50):
        k.blob(.045, (-.44 + (z - 1.3) ** 2 * 1.2, 0, z), "#2F3440", 0)
    k.revolve([(.055, 0), (.03, .16), (0, .34)], 6, "z", (-.29, 0, 1.86), "#E9873C", (0, -86, 0))
    k.revolve([(.33, 1.60), (.37, 1.65), (.35, 1.72), (.30, 1.75)], 10, "z", color="#3F8F8C")       # scarf
    k.box((.07, .15, .52), (-.40, .17, 1.42), "#357A78", (8, -10, 0), bevel=.02)
    k.revolve([(.36, 2.08), (.36, 2.12), (.22, 2.14), (.21, 2.44), (0, 2.46)], 10, "z", color="#4C4662")      # hat
    k.revolve([(.225, 2.15), (.225, 2.23)], 10, "z", color="#D9A94A")
    for s in (1, -1):
        k.tube([(0, s * .40, 1.38), (-.12, s * .82, 1.62), (-.10, s * 1.02, 1.90)], [.035, .028, .012], 4, BARK, caps=False)
        k.tube([(-.12, s * .82, 1.62), (-.25, s * 1.02, 1.70)], [.022, .010], 3, BARK, caps=False)
    return done(k, ao=.3, sharp=60)


def pond():
    """Frozen, with scratches of skates, a rim of snow and a bench."""
    k = Kit("SM_Snow_Pond")
    n = 16
    wob = [1 + .08 * math.sin(TAU * i / n * 2 + .8) + .05 * math.sin(TAU * i / n * 3) for i in range(n)]
    at = lambda i, q, z: (4.6 * .66 * q * wob[i] * math.cos(TAU * i / n), 4.6 * q * wob[i] * math.sin(TAU * i / n), z)
    rings, cols = ((1.22, -.25), (1.10, .20), (.98, .16), (.93, .07), (.5, .07)), (BODY, LIGHT, SHADE, ICE, ICE_LIGHT)
    bm = bmesh.new()
    rows = [[bm.verts.new(at(i, q, z)) for i in range(n)] for q, z in rings]
    look = {tuple(round(c, 4) for c in v.co): cols[j] for j, row in enumerate(rows) for v in row}
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rows[-1])
    k.add(bm, lambda co, nn, f: look[tuple(round(c, 4) for c in co)], outward=False)
    rnd = random.Random(5)
    for i in range(7):
        x, y, a = rnd.uniform(-1.4, 1.4), rnd.uniform(-2.8, 2.8), rnd.uniform(-60, 60)
        path = [(x + .9 * t * math.cos(math.radians(a + 26 * t)), y + 1.0 * t * math.sin(math.radians(a + 26 * t))) for t in (-1, -.4, .3, 1)]
        road.ribbon(k, path, .05, "#EDF6FB", .085)
    k.box((.42, 1.7, .10), (2.2, 5.0, .52), LOG_LIGHT, bevel=.02)           # bench
    for y in (4.4, 5.6):
        k.box((.32, .14, .60), (2.2, y, .20), LOG_DARK, bevel=0, drop="-z")
    cap(k, (.46, 1.5, .10), (2.2, 5.0, .57))
    return done(k, cull=False, ao=.15, sharp=50)


def logs():
    """Firewood under its own roof of snow."""
    k = Kit("SM_Snow_Logs")
    rnd = random.Random(3)
    for row, z in enumerate((.17, .47, .77)):
        for i in range(6 - row % 2):
            y = -.95 + .38 * i + .19 * (row % 2)
            r = rnd.uniform(.155, .185)
            k.revolve([(0, -.55), (r, -.55), (r, .5), (0, .5)], 7, "x", (0, y, z), bands=["#D9AE7C", mix(LOG_DARK, LOG, rnd.random()), "#D9AE7C"], phase=rnd.random())
    for y in (-1.2, 1.2):
        k.box((.12, .12, 1.4), (0, y, .5), LOG_DARK, bevel=0, drop="-z")
    cap(k, (1.25, 2.6, .24), (0, 0, .93))
    return done(k)


def sled():
    k = Kit("SM_Snow_Sled")
    for s in (1, -1):
        k.tube([(-.72, s * .24, .30), (-.66, s * .24, .10), (-.45, s * .24, .04), (.60, s * .24, .04)], .030, 5, "#C98A4B")
        for x in (-.30, .40):
            k.box((.05, .05, .22), (x, s * .24, .15), WOOD, bevel=0)
    for y in (-.2, 0, .2):
        k.box((1.15, .15, .045), (.02, y, .28), "#3F8F8C" if y else "#D9A94A", bevel=.012)
    return done(k, ao_dist=.3)


def sign():
    """A blue board with a snowflake."""
    k = Kit("SM_Snow_Sign")
    k.revolve([(.045, SINK), (.045, 2.2)], 6, "z", (.05, 0, 0), color="#7F8794")
    k.prism(rounded_rect(1.0, 1.0, .14, 2), .05, "x", (0, 0, 1.75), "#EEF1F4")
    k.prism(rounded_rect(.88, .88, .10, 2), .012, "x", (-.030, 0, 1.75), "#3F78B4", drop="+x")
    for i in range(3):
        m = xf((-.040, 0, 1.75), (60 * i, 0, 0))
        k.box((.006, .055, .66), (0, 0, 0), "#EEF4FA", bevel=0, m=m, ao=False)
        for s in (1, -1):
            for t in (1, -1):
                k.box((.006, .04, .17), (0, t * .055, s * .20), "#EEF4FA", (-45 * s * t, 0, 0), bevel=0, m=m, ao=False)
    cap(k, (.18, 1.0, .12), (0, 0, 2.24))
    return done(k, ao=.3)


def lamp():
    """Lantern on a forked trunk."""
    k = Kit("SM_Snow_Lamp")
    k.tube([(0, 0, -.2), (0, .02, 1.6), (0, 0, 3.4)], [.13, .10, .08], 6, upright(LOG_DARK, LOG, 0, 2.5))
    k.tube([(0, .02, 2.4), (0, -.45, 3.05), (0, -.95, 3.25)], [.07, .06, .05], 5, LOG)
    at = (0, -.86, 0)
    k.tube([(0, -.86, 3.2), (0, -.86, 3.02)], .012, 3, "#40444E", caps=False)
    k.revolve([(0, 2.50), (.15, 2.52), (.17, 2.88), (0, 2.90)], 6, "z", at, "#FFE1A0", lit=True, ao=False)
    k.revolve([(.21, 2.86), (.22, 2.92), (.05, 3.04), (0, 3.04)], 6, "z", at, "#40444E")
    k.revolve([(0, 2.44), (.18, 2.47), (.18, 2.52)], 6, "z", at, "#40444E")
    cap(k, (.34, .34, .12), (0, 0, 3.38))
    return done(k, grade=0, sharp=50)


# ---- animals ------------------------------------------------------------------
def deer():
    k = Kit("SM_Snow_Deer")
    fur, belly = "#A5714C", "#E2C6A4"
    skin = lambda co, nn, f: mix(belly, fur, smoothstep(.62, .95, co.z))
    k.blob((.62, .27, .31), (.05, 0, 1.02), skin, 1)
    k.tube([(-.42, 0, 1.12), (-.66, 0, 1.45), (-.74, 0, 1.66)], [.17, .115, .10], 6, fur)
    k.tube([(-.70, 0, 1.70), (-.88, 0, 1.68), (-1.05, 0, 1.61)], [.125, .10, .055], 6, fur)
    k.blob(.045, (-1.09, 0, 1.62), "#3A3034", 0)
    k.blob((.10, .09, .13), (.66, 0, 1.12), "#F3E9DA", 0)
    for x in (-.36, .44):
        for s in (1, -1):
            k.tube([(x, s * .14, .92), (x + (.06 if x > 0 else -.02), s * .15, .50), (x, s * .15, -.08)], [.095, .055, .045], 5, lambda co, nn, f: mix("#4C3A34", fur, smoothstep(.08, .35, co.z)), caps=False)
    for s in (1, -1):
        k.tube([(-.66, s * .06, 1.78), (-.56, s * .26, 2.02), (-.66, s * .36, 2.30)], [.028, .024, .010], 4, "#D8C2A0", caps=False)
        k.tube([(-.57, s * .24, 2.00), (-.76, s * .30, 2.14)], [.020, .008], 3, "#D8C2A0", caps=False)
        k.revolve([(.05, 0), (.04, .10), (0, .18)], 4, "z", (-.62, s * .10, 1.76), fur, (s * -70, 0, 0))
    return done(k, sharp=70)


# ---- buildings -----------------------------------------------------------------
def snow_roof(co, nn, t):
    return "#6B4A38" if t == 91 else LIGHT if t in (90, 92) else three(SNOW, .55 + .4 * smoothstep(2, 6, co.z))


def log_wall(z):
    return lambda co, nn, f: mix(LOG_DARK, LOG_LIGHT, .25 + .5 * smoothstep(0, 2.6, co.z))


def round_logs(k, L, W, eave, at=(0, 0), step=.34):
    """The ends of the logs stick out at the corners, and each log is a soft roll on the front."""
    for i in range(int(eave / step)):
        z = .20 + step * i
        for s in (1, -1):
            k.revolve([(0, -.16), (.15, -.16), (.15, 0), (.15, .05)], 6, "x", (at[0] - L / 2 - .06, at[1] + s * (W / 2 - .02), z), bands=["#D9AE7C", LOG, LOG])
        k.tube([(at[0] - L / 2 - .02, at[1] - W / 2, z), (at[0] - L / 2 - .02, at[1] + W / 2, z)], .15, 5, mix(LOG, LOG_LIGHT, .3 * (i % 2)), caps=False)


def cabin():
    """A small log cabin with smoke-blue shutters, 5 m wide."""
    k = Kit("SM_Snow_Cabin")
    gable(k, 5.2, 4.6, 2.5, 4.5, log_wall(0), snow_roof, over=.55, gap=.75, thick=.42, rows=2)
    round_logs(k, 5.2, 4.6, 2.5)
    for y in (-1.35, 1.35):
        window(k, "-x", 2.74, y, 1.45, .80, .85, "#4F7F96", box=False)
    door(k, "-x", 2.72, 0, .92, 1.95, "#A8553C", .12)
    window(k, "-x", 2.62, 0, 3.35, .62, .62)
    for d in ("+y", "-y"):
        for x in (-1.2, 1.2):
            window(k, d, 2.32, x, 1.45, .80, .85, "#4F7F96")
    chimney(k, (1.0, 1.0, 3.2), 2.0, "#8A8F9B")
    cap(k, (.8, .8, .22), (1.0, 1.0, 5.28))
    heap(k, (.5, 2.2, .55), (-2.7, 2.5, 0), 4)
    heap(k, (2.3, .5, .6), (0, -2.5, 0), 6)
    return done(k, ao_dist=.9)


def lodge():
    """The big house of the ski slope: stone below, wood above, a balcony and many lit windows."""
    k = Kit("SM_Snow_Lodge")
    gable(k, 9.0, 7.4, 5.4, 8.4, lambda co, nn, f: mix("#7B7F89", "#A7A9AF", smoothstep(0, 2, co.z)) if co.z < 2.55 else mix(LOG, LOG_LIGHT, smoothstep(2.5, 7, co.z)), snow_roof, over=.9, gap=1.1, thick=.45, rows=3)
    k.box((9.15, 7.55, 2.6), (0, 0, 1.15), wash("#737884", "#A5A8AF", 0, 2.4), bevel=0, drop="-z +z")
    for y in (-2.5, 0, 2.5):
        window(k, "-x", 4.52, y, 3.95, 1.0, 1.35, "#A8553C")
    for y in (-1.3, 1.3):
        window(k, "-x", 4.52, y, 6.05, .9, .95)
    for y in (-2.5, 2.5):
        window(k, "-x", 4.60, y, 1.35, 1.35, 1.15)
    door(k, "-x", 4.60, 0, 1.5, 2.15, "#6F3E2C", .12)
    k.box((1.3, 7.6, .16), (-5.1, 0, 2.72), LOG_DARK, bevel=0)              # balcony
    for i in range(14):
        k.box((.06, .16, .80), (-5.70, -3.55 + .546 * i, 3.2), LOG_LIGHT, bevel=0, drop="-z")
    k.box((.12, 7.6, .10), (-5.70, 0, 3.66), LOG_DARK, bevel=0)
    cap(k, (.22, 7.6, .12), (-5.70, 0, 3.70))
    for y in (-3.6, 3.6):
        k.box((.20, .20, 2.7), (-5.55, y, 1.3), LOG_DARK, bevel=0, drop="-z")
    for d in ("+y", "-y"):
        for x in (-2.8, 0, 2.8):
            window(k, d, 3.72, x, 3.95, .95, 1.2, "#A8553C")
            window(k, d, 3.80, x, 1.35, 1.0, 1.0, cross=False)
    chimney(k, (1.8, 1.4, 6.6), 2.4, "#8A8F9B")
    cap(k, (.85, .85, .24), (1.8, 1.4, 9.1))
    return done(k, ao_dist=1.1)


def chapel():
    """Dark wood in steps, with a pointed spire: seen from far away."""
    k = Kit("SM_Snow_Chapel")
    wall = wash("#5A4038", "#8C6449", 0, 5)
    gable(k, 6.4, 4.4, 2.6, 5.0, wall, snow_roof, over=.5, gap=.5, thick=.36, rows=2)
    k.box((2.6, 2.6, 6.2), (-2.6, 0, 3.0), wall, bevel=0, drop="-z")
    for z, r, h in ((5.9, 2.35, 1.5), (7.0, 1.55, 3.9)):
        k.revolve([(r, z), (r * .97, z + .22), (0 if h > 2 else r * .52, z + h)], 4, "z", (-2.6, 0, 0), bands=[LIGHT, snow_roof(Vector((0, 0, 5)), None, 0)], phase=.5, flat=True)
    k.tube([(-2.6, 0, 10.8), (-2.6, 0, 11.5)], .04, 4, "#D9B25E", caps=False)
    k.box((.05, .42, .06), (-2.6, 0, 11.25), "#D9B25E", bevel=0)
    door(k, "-x", 3.92, 0, 1.1, 2.2, "#3F2B28", .12)
    for z in (3.35, 5.0):
        window(k, "-x", 3.92, 0, z, .55, .80, cross=False)
    for d in ("+y", "-y"):
        for x in (-.2, 1.6):
            window(k, d, 2.22, x, 1.6, .55, 1.2)
    return done(k, ao_dist=1.0)


def lift():
    """A pylon of the chair lift. Its rope and chairs reach 30 m further, to the next one."""
    k = Kit("SM_Snow_Lift")
    k.revolve([(.55, -.3), (.55, .35), (.30, .42), (.20, 8.2), (0, 8.25)], 8, "z", bands=["#8D95A3", "#8D95A3", "#4F8C94", "#4F8C94"])
    k.box((.35, 3.6, .30), (0, 0, 8.25), "#3E6E78", bevel=.05)
    cap(k, (.45, 3.4, .16), (0, 0, 8.40))
    for s in (1, -1):
        k.revolve([(.26, -.08), (.26, .08), (0, .10)], 8, "y", (0, s * 1.6, 8.50), "#D9A94A")
        sag = lambda x: 8.72 - 1.0 * 4 * (x / 30) * (1 - x / 30)
        k.tube([(30 * i / 8, s * 1.6, sag(30 * i / 8)) for i in range(9)], .028, 3, "#3C414C", caps=False, ao=False)
        for x in ((6, 16, 26) if s > 0 else (1.5, 11, 21)):
            z = sag(x)
            k.tube([(x, s * 1.6, z), (x, s * 1.6, z - 1.25)], .03, 4, "#5C6470", caps=False, ao=False)
            k.box((.55, 1.25, .08), (x, s * 1.6, z - 2.15), "#C96B4A", bevel=0)
            k.box((.08, 1.25, .62), (x + .26, s * 1.6, z - 1.82), "#D98560", bevel=0)
            for y in (-.6, .6):
                k.tube([(x, s * 1.6, z - 1.22), (x + .1, s * 1.6 + y, z - 1.35), (x + .1, s * 1.6 + y, z - 2.12)], .025, 3, "#5C6470", caps=False, ao=False)
    return done(k, ao=.2, grade=0)


def igloo():
    k = Kit("SM_Snow_Igloo")
    rnd = random.Random(2)

    def block(co, nn, f):
        return three(SNOW, .42 + .10 * ((f * 7) % 5) / 4 + .30 * smoothstep(-.1, 1, nn.z))
    rings = [(1.75 * math.cos(math.radians(a)), 1.60 * math.sin(math.radians(a)) - .02) for a in (-4, 16, 34, 52, 70, 90)]
    k.revolve(rings, 14, "z", color=block, flat=True)
    k.prism([(-.72, -.1), (.72, -.1), (.72, .55), (.42, 1.02), (0, 1.16), (-.42, 1.02), (-.72, .55)], 1.2, "x", (-1.75, 0, 0), snowy, flat=True, drop="-z +x")
    k.prism([(-.48, -.1), (.48, -.1), (.48, .48), (.26, .82), (0, .90), (-.26, .82), (-.48, .48)], .02, "x", (-2.36, 0, 0), "#46648C", drop="-z +x", ao=False)
    return done(k, sharp=30)


def hills():
    """High white mountains with blue shadows, in front of them slopes with dark woods."""
    k = Kit("SM_Snow_Hills")
    peaks(k, 240, [(-90, 60, 22), (-58, 76, 21), (-27, 58, 17), (-11, 60, 10), (2, 100, 13), (16, 66, 10), (31, 62, 17), (60, 78, 21), (92, 62, 22)], "#A9C6E4", "#8CB0D8", "#E6EFF8", "#B3CEEA", .42, seed=4)
    peaks(k, 226, [(-74, 38, 17), (-43, 42, 18), (-14, 34, 15), (17, 44, 17), (46, 36, 16), (77, 42, 18)], "#B9D2EA", "#98B9DC", "#F0F5FA", "#C0D7EE", .38, seed=9)
    far, near = roll(24, 7, 1.0), roll(11, 3.4, 3.1)
    band(k, 206, 46, far, "#A9C6E2", "#D5E4F2")
    band(k, 176, 60, near, "#BFD5EB", "#ECF2F8")
    rnd = random.Random(7)
    woods = []
    for c in range(15):
        a = A0 + (A1 - A0) * (c + rnd.random()) / 15
        woods += [on(206, far, a + rnd.uniform(-.045, .045), rnd.uniform(.35, .8)) for _ in range(9)]
    spires(k, woods, "#6F96AE", "#9DBBCB", 3.0, 1)
    woods = []
    for c in range(17):
        a = A0 + (A1 - A0) * (c + rnd.random()) / 17
        woods += [on(176, near, a + rnd.uniform(-.05, .05), rnd.uniform(.3, .95)) for _ in range(10)]
    spires(k, woods, "#46737A", "#84A9A9", 2.5, 2)
    return finish_hills(k)


def flake():
    """One snowflake: a small ball of eight sides."""
    k = Kit("SM_FX_Snow")
    k.blob(.030, (0, 0, 0), "#FFFFFF", 0)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


# ---- obstacles. Their shapes are new, their size and their colours of danger are not. ------
PLOUGH, SIGNS, TIMBER = 28, 31, 32


def obs_plough():
    """A parked snow plough. Its back with the salt spreader faces the player."""
    k = PaletteKit("SM_Snow_Obs_Van", PLOUGH)
    k.box((4.0, 1.30, .20), (0, 0, .52), "dark", bevel=.04)
    k.hull([(.55, 1.70, 1.62, 1.42, .16), (.75, 1.74, 1.72, 1.45, .18), (1.30, 1.72, 1.66, 1.42, .18), (1.62, 1.66, 1.10, 1.12, .16), (1.80, 1.62, .95, 1.05, .14)], "paint1", round_end=.06, seg=3)
    k.prism(rounded_rect(1.46, .62, .10, 3), .03, "x", (.535, 0, 1.86), "glass", drop="+x", bevel=.01)
    # hopper with salt
    k.hull([(.86, .95, 1.5, -.72, .08), (1.80, 1.74, 2.36, -.74, .12), (1.96, 1.76, 2.40, -.74, .12)], "paint2", axis="z", round_end=.03, seg=2)
    k.blob((1.02, .74, .30), (-.74, 0, 1.92), ("foam", 1.05), 1, .06, 4, floor=0)
    hazard = ["accent", "dark"]
    k.stripes(1.70, .24, .04, 9, .24, hazard, .01, m=xf((-1.96, 0, 1.74)))
    k.stripes(1.62, .18, .04, 9, .18, hazard, .01, m=xf((-2.03, 0, .56)))
    k.revolve([(.40, .16), (.42, .22), (.10, .27), (0, .27)], 12, "z", (-1.78, 0, .02), "steel")      # spreader disc
    k.tube([(-1.60, 0, .95), (-1.76, 0, .32)], [.16, .12], 8, "iron")
    for s in (1, -1):
        k.lamp((-1.97, s * .70, 1.30), .10, "red", rim="light", n=12)
        k.lamp((-1.97, s * .70, 1.05), .08, "amber", rim="light", n=10)
        k.tube([(-1.92, s * .44, 1.0), (-1.92, s * .44, .62)], .03, 5, "steel", caps=False)
        for x in (-1.25, 1.12):
            k.revolve([(.30, 0), (.44, .03), (.46, .24), (.42, .30), (.26, .30), (.22, .24), (0, .24)], 14, "z", (x, s * .62, .46), rot=(-90 * s, 0, 0), bands=["rubber"] * 4 + ["accent", "light"])
        k.box((.05, .13, .30), (.70, s * .94, 1.95), "dark", bevel=.02)
    for y in (-.45, .45):
        k.revolve([(.11, 2.26), (.11, 2.32), (.09, 2.33), (.09, 2.42), (.05, 2.48), (0, 2.49)], 10, "z", (.95, y, 0), bands=["dark", "dark", "amber", "amber", "amber"])
    k.hull([(2.0, 1.78, .72, .42, .06), (2.10, 1.82, .84, .46, .06)], "accent", round_end=.02, seg=2)      # blade
    return k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12, sharp=40)


def obs_logs():
    """Snowy trunks that slid across two lanes."""
    k = PaletteKit("SM_Snow_Obs_Pipes", TIMBER)
    half, rnd = 2.18, random.Random(4)
    for i, (x, z, r) in enumerate(((-.33, .32, .32), (.33, .32, .32), (0, .87, .31))):
        ring = lambda q, y, w=.02: [(x + q * (1 + rnd.uniform(-w, w)) * math.cos(TAU * j / 11), y, z + q * (1 + rnd.uniform(-w, w)) * math.sin(TAU * j / 11)) for j in range(11)]
        rows = [ring(.001, -half, 0), ring(.13, -half, 0), ring(.24, -half, 0), ring(r - .02, -half, 0), ring(r, -half + .04)] + [ring(r, y) for y in (-1.1, 0, 1.1)] + [ring(r, half - .04), ring(r - .02, half, 0), ring(.13, half, 0), ring(.001, half, 0)]
        k.loft(rows, lambda co, nn, f: ("light", "extra", "light")[f] if f < 3 else ("light", "extra")[f % 2] if f > 8 else ("paint1", 1 - .10 * (i % 2)) if nn.z < .1 else "paint2", caps=False)
    for y, w in ((-1.45, .5), (-.35, .62), (.9, .75)):                  # snow lies on top in cushions
        k.blob((.27, w, .11), (0, y, 1.17), "foam", 1, .05, int(y * 10), floor=-.2)
    for s in (1, -1):
        for y in (-1.2, 1.0):
            k.blob((.16, .5, .08), (s * .42, y, .60), "foam", 1, .05, int(y * 7) + s, floor=-.2)
        k.prism([(0, 0), (.26, 0), (.02, .24)], .24, "y", (s * .44, 1.45, 0), "accent", (0, 0, 0 if s > 0 else 180), bevel=.012)
        k.prism([(0, 0), (.26, 0), (.02, .24)], .24, "y", (s * .44, -1.45, 0), "accent", (0, 0, 0 if s > 0 else 180), bevel=.012)
    for y in (-.62, .62):
        k.stripes(.62, .24, .03, 5, .18, ["red", "foam"], .006, m=xf((-.665, y, .36)))
    k.tube([(-.60, 1.62, .40), (-.78, 1.72, .58)], [.05, .02], 5, "paint1")
    return k.finish(ao=.5, ao_dist=.5, top=.06, grade=.12, sharp=40)


def obs_barrier():
    """The striped board of the road workers, with snow on it."""
    k = PaletteKit("SM_Snow_Obs_Barrier", SIGNS)
    for z, h in ((.84, .34), (.40, .26)):
        k.stripes(2.06, h, .10, 7, h * .8, ["paint1", "light"], .03, m=xf((0, 0, z)))
        k.blob((.10, .98, .075), (0, 0, z + h / 2 + .01), "foam", 1, .06, int(z * 9), floor=-.1)
    for y in (-.72, .72):
        k.hull([(.02, .13, .10, .09, .03), (.98, .11, .09, .06, .03)], "accent", axis="z", m=xf((0, y, 0)), round_end=0, seg=1)
        k.hull([(-.34, .20, .11, .055, .04), (.30, .20, .11, .055, .04)], "accent", m=xf((0, y, 0)), round_end=.03, seg=1)
        k.blob((.30, .26, .17), (.02, y, .05), "foam", 1, .06, int(y * 9) + 3, floor=-.1)
        k.lamp((-.02, y, 1.20), .10, "amber", rim="dark", n=12)
        k.revolve([(.10, 0), (.12, .02), (.09, .05), (0, .055)], 10, "x", (.02, y, 1.20), "dark")
    cone(k, (-.20, .10, 0), .92)
    return k.finish(ao=.45, ao_dist=.35, top=.05, grade=.12, sharp=42)


GROUPS = {
    "snow_road": road_group("SM_Snow", **ROAD),
    "snow_ground": (lambda: [ground_field(), ground_tracks(), ground_yard()], [1000] * 3),
    "snow_plants": (lambda: [pine(), pine_small(), birch(), bush()], [560, 340, 420, 260]),
    "snow_props": (lambda: [rocks(), mound(), pole(), fence(), snowman(), pond(), logs(), sled(), sign(), lamp(), deer(), igloo()], [420, 340, 110, 160, 720, 420, 560, 260, 300, 240, 520, 220]),
    "snow_landmarks": (lambda: [cabin(), lodge(), chapel(), lift(), hills()], [1000, 1300, 700, 700, 3000]),
    "snow_obstacles": (lambda: [obs_plough(), obs_logs(), obs_barrier(), flake()], [2600, 1500, 1500, 20]),
}
